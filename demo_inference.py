"""Live CE/ULD inference from pinned backbone and Kaggle-selected LoRA adapters."""
from __future__ import annotations
import argparse,json,os,threading,time
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUTPUT=ROOT/'checkpoints/kaggle_output'

# Handwritten examples for the demo only. Keep them out of the Kaggle test split.
QED_VI_EXAMPLES = {
    'VI02': {
        'question': 'Thủ đô của Pháp là thành phố nào?',
        'context': 'Pháp có nhiều thành phố lớn. Paris là thủ đô của Pháp.',
        'references': ['Paris'],
    },
    'VI04': {
        'question': 'Câu lạc bộ được thành lập vào năm nào?',
        'context': 'Câu lạc bộ được thành lập vào năm 2018. Đến năm 2022, câu lạc bộ có 50 thành viên.',
        'references': ['2018'],
    },
}

def read_json(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def read_jsonl(path):return [json.loads(line) for line in Path(path).read_text(encoding='utf-8').splitlines() if line.strip()]

class DemoData:
    def __init__(self):
        self.runs={};self.tests={};self.cases={};self.results={};self.summaries={}
        for path in sorted(OUTPUT.rglob('run.json')):
            config=read_json(path);dataset=config['dataset'];run=path.parent
            if dataset in self.runs:raise ValueError(f'Multiple runs for {dataset}; select a single run.')
            self.runs[dataset]=run
            self.tests[dataset]={row['id']:row for row in read_jsonl(run/'prompts/test.jsonl')}
            self.cases[dataset]=read_jsonl(run/'evaluation/demo_cases.jsonl')
            self.results[dataset]={method:read_json(run/f'students/{method}/result.json') for method in ['raw_text','uld']}
            self.summaries[dataset]=read_json(run/'evaluation/summary.json')
        if set(self.runs)!={'qed','pubmedqa'}:raise FileNotFoundError('Missing downloaded Kaggle run metadata.')

    def sample_choices(self, dataset):
        choices = [(case['question'], case['id']) for case in self.cases.get(dataset, [])]
        if dataset == 'qed':
            choices.extend((f"[Tiếng Việt] {row['question']}", key)
                           for key, row in QED_VI_EXAMPLES.items())
        return choices

    def example(self,dataset,identifier):
        if dataset not in self.tests:raise ValueError('Hãy chọn bộ mô hình QED hoặc PubMedQA.')
        if dataset == 'qed' and identifier in QED_VI_EXAMPLES:
            return {'id': identifier, **QED_VI_EXAMPLES[identifier]}
        if identifier is None or str(identifier) not in self.tests[dataset]:
            raise ValueError('Mẫu không còn hợp lệ. Hãy chọn lại một câu hỏi mẫu.')
        return self.tests[dataset][str(identifier)]

class InferenceEngine:
    def __init__(self,data=None):
        self.data=data or DemoData();self.lock=threading.RLock();self.model=None;self.tokenizers={};self.device=None
        from demo_metrics import PubMedScorer
        self.pubmed_scorer=PubMedScorer()

    def check_assets(self):
        """Fail before allocating the backbone if an offline dependency is missing."""
        models=read_json(next(iter(self.data.runs.values()))/'models.json')
        for run in self.data.runs.values():
            if read_json(run/'models.json')!=models:raise ValueError('Run model revisions differ.')
        required=[]
        for role,info in models.items():
            folder=ROOT/'checkpoints/models'/role/info['revision']
            required.extend([folder/'config.json',folder/'tokenizer.json',folder/'tokenizer_config.json'])
        student_folder=ROOT/'checkpoints/models/student'/models['student']['revision']
        required.extend([student_folder/'model.safetensors',student_folder/'generation_config.json'])
        for dataset,run in self.data.runs.items():
            for method in ['raw_text','uld']:
                adapter=run/self.data.results[dataset][method]['best']['adapter']
                required.extend([adapter/'adapter_config.json',adapter/'adapter_model.safetensors'])
        for path in required:
            if not path.is_file():raise FileNotFoundError(path)
        for dataset,run in self.data.runs.items():
            for method in ['raw_text','uld']:
                adapter=run/self.data.results[dataset][method]['best']['adapter']
                if read_json(adapter/'adapter_config.json')['base_model_name_or_path']!=models['student']['repo']:
                    raise ValueError('Adapter backbone does not match run metadata.')
        return models

    @staticmethod
    def validate_input(dataset,question,context,reference=None):
        if dataset not in ['qed','pubmedqa']:raise ValueError('Hãy chọn bộ mô hình QED hoặc PubMedQA.')
        if not isinstance(question,str) or not isinstance(context,str):
            raise ValueError('Cần nhập cả câu hỏi và ngữ cảnh bằng văn bản.')
        question,context=question.strip(),context.strip()
        if not question or not context:raise ValueError('Cần nhập cả câu hỏi và ngữ cảnh.')
        if len(question)>4000 or len(context)>100000:raise ValueError('Câu hỏi hoặc ngữ cảnh vượt giới hạn demo.')
        if reference is not None and (not isinstance(reference,str) or len(reference)>100000):
            raise ValueError('Đáp án chuẩn phải là văn bản không quá 100.000 ký tự.')
        return question,context

    def load(self):
        if self.model is not None:return
        self.models=self.check_assets()
        import torch
        from transformers import AutoTokenizer,AutoModelForCausalLM
        from peft import PeftModel
        torch.set_num_threads(max(1,min(int(os.environ.get('DEMO_THREADS','4')),os.cpu_count() or 4)))
        self.device=torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        for role,info in self.models.items():
            folder=ROOT/'checkpoints/models'/role/info['revision']
            self.tokenizers[role]=AutoTokenizer.from_pretrained(folder,local_files_only=True,trust_remote_code=False)
        backbone=ROOT/'checkpoints/models/student'/self.models['student']['revision']
        model=AutoModelForCausalLM.from_pretrained(backbone,local_files_only=True,trust_remote_code=False,use_safetensors=True,
            dtype=torch.float16 if self.device.type=='cuda' else torch.float32,attn_implementation='sdpa')
        first=True
        for dataset in ['qed','pubmedqa']:
            run=self.data.runs[dataset]
            for method in ['raw_text','uld']:
                result=self.data.results[dataset][method];adapter=run/result['best']['adapter']
                cfg=read_json(adapter/'adapter_config.json')
                if cfg['base_model_name_or_path']!=self.models['student']['repo']:raise ValueError('Adapter backbone does not match run metadata.')
                if not (adapter/'adapter_model.safetensors').exists():raise FileNotFoundError(adapter/'adapter_model.safetensors')
                name=f'{dataset}_{method}'
                if first:model=PeftModel.from_pretrained(model,adapter,adapter_name=name,is_trainable=False,local_files_only=True);first=False
                else:model.load_adapter(adapter,adapter_name=name,is_trainable=False,local_files_only=True)
        self.model=model.to(self.device).eval()

    def run(self,dataset,question,context,reference=None):
        question,context=self.validate_input(dataset,question,context,reference)
        with self.lock:
            start=time.perf_counter();self.load();load_seconds=time.perf_counter()-start
            import torch
            from ckp_uld.common import Run
            from ckp_uld.modeling import fit_prompt
            from demo_generation import generate_with_scores
            stored=next((r for r in self.data.tests[dataset].values() if r['question']==question and r['context']==context),None)
            if stored is not None:
                row=stored;prompt_source='stored Kaggle prompt_ids';refs=stored['references']
            else:
                run=Run(ROOT/'runs',dataset=dataset,mode='full')
                row=fit_prompt({'id':'custom','question':question,'context':context,'references':[],
                    'reference_parts':[]},run,self.tokenizers)
                prompt_source='original fit_prompt with both pinned tokenizers';refs=[]
            reference_source='stored test reference' if refs else 'none'
            if dataset=='pubmedqa' and reference is not None:
                refs=[reference.strip()] if reference.strip() else []
                reference_source='user scoring reference' if refs else 'none'
            outputs={};times={};cap=24 if dataset=='qed' else 96
            for method in ['raw_text','uld']:
                self.model.set_adapter(f'{dataset}_{method}');self.model.eval()
                begin=time.perf_counter()
                with torch.inference_mode():
                    result=generate_with_scores(self.model,self.tokenizers['student'],row,cap,self.device)
                if self.device.type=='cuda':torch.cuda.synchronize()
                times[method]=time.perf_counter()-begin;outputs[method]=result
            original=None
            if stored:
                original=next((x for x in self.data.cases[dataset] if x['id']==stored['id']),None)
            elif dataset == 'qed':
                # Look up the label only after generation and only for unedited inputs.
                for identifier, example in QED_VI_EXAMPLES.items():
                    if question == example['question'] and context == example['context']:
                        row['id'] = identifier
                        refs = example['references']
                        reference_source = 'Vietnamese demo example'
                        break
            scores=None;score_error=None;score_start=time.perf_counter()
            if dataset=='qed' and refs:
                from ckp_uld.evaluation import qed_scores
                scores={method:{'token_f1':qed_scores(out['prediction'],refs)[0],
                    'exact_match':qed_scores(out['prediction'],refs)[1]} for method,out in outputs.items()}
            if dataset=='pubmedqa' and refs:
                try:
                    scores=self.pubmed_scorer.score({m:o['prediction'] for m,o in outputs.items()},refs)
                except Exception:
                    import logging
                    logging.getLogger(__name__).exception('PubMedQA scoring failed')
                    score_error='Chưa chấm được điểm. Hãy tải bộ chấm bằng python download_demo_assets.py scorer và kiểm tra bộ nhớ.'
            score_seconds=time.perf_counter()-score_start
            result={'mode':'LIVE_INFERENCE','generated_at':datetime.now(timezone.utc).isoformat(),
                'dataset':dataset,'id':row['id'],'question':question,'context_used':row['context'],
                'context_truncated':row.get('context_truncated',False),'references':refs,'device':str(self.device),
                'prompt_tokens':len(row['prompt_ids']['student']),
                'load_seconds':load_seconds,'generation_seconds':times,'outputs':outputs,'scores':scores,
                'score_seconds':score_seconds,'score_error':score_error,'reference_source':reference_source,
                'metric_settings':self.pubmed_scorer.settings if dataset=='pubmedqa' and refs else None,
                'response_seconds':time.perf_counter()-start,
                'checkpoint_steps':{m:self.data.results[dataset][m]['best']['step'] for m in outputs},
                'backbone_revision':self.models['student']['revision'],'prompt_source':prompt_source,
                'original_kaggle_case':original,
                'matches_saved_predictions':({m:outputs[m]['prediction']==original[m] for m in outputs} if original else None)}
            log=ROOT/'evidence/live_demo_history.jsonl';log.parent.mkdir(exist_ok=True)
            with log.open('a',encoding='utf-8') as f:f.write(json.dumps(result,ensure_ascii=False)+'\n')
            return result

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--dataset',choices=['qed','pubmedqa'],default='qed')
    parser.add_argument('--id');parser.add_argument('--question');parser.add_argument('--context-file',type=Path)
    parser.add_argument('--reference-file',type=Path,help='Optional PubMedQA gold answer, used only for scoring.')
    parser.add_argument('--output',type=Path);args=parser.parse_args()
    engine=InferenceEngine();data=engine.data
    if args.question:
        if not args.context_file:parser.error('--question requires --context-file')
        question,context=args.question,args.context_file.read_text(encoding='utf-8')
    else:
        row=data.example(args.dataset,args.id or data.cases[args.dataset][0]['id']);question,context=row['question'],row['context']
    reference=args.reference_file.read_text(encoding='utf-8') if args.reference_file else None
    result=engine.run(args.dataset,question,context,reference)
    if args.output:args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
