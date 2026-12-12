"""Offline PubMedQA answer metrics with the notebook's evaluation settings."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
METRIC_REPO = 'FacebookAI/roberta-base'
METRIC_REVISION = 'e2da8e2f811d1448a5b465c236feacd80ffbac7b'
METRIC_FOLDER = ROOT / 'checkpoints/models/bertscore' / METRIC_REVISION


class PubMedScorer:
    """Lazy, reusable scorer. References never participate in generation."""
    def __init__(self):
        self.bert = None
        self.rouge = None

    @property
    def settings(self):
        return {'reference': 'first', 'scale': 'F1 x 100',
                'rouge': {'metric': 'rougeL', 'use_stemmer': True},
                'bert': {'model': METRIC_REPO, 'revision': METRIC_REVISION,
                         'num_layers': 10, 'idf': False, 'rescale_with_baseline': False,
                         'use_fast_tokenizer': False, 'device': 'cpu', 'batch_size': 2}}

    def load(self):
        if self.bert is not None:
            return
        required = ['config.json', 'model.safetensors', 'vocab.json', 'merges.txt',
                    'tokenizer_config.json']
        if any(not (METRIC_FOLDER / name).is_file() for name in required):
            raise FileNotFoundError('Run python download_demo_assets.py scorer before scoring PubMedQA.')
        from bert_score import BERTScorer
        from rouge_score.rouge_scorer import RougeScorer
        # A local directory ensures that inference never downloads models implicitly.
        bert = BERTScorer(model_type=str(METRIC_FOLDER), num_layers=10, lang='en',
                          idf=False, rescale_with_baseline=False, batch_size=2,
                          device='cpu', use_fast_tokenizer=False)
        self.rouge = RougeScorer(['rougeL'], use_stemmer=True)
        self.bert = bert

    def score(self, predictions, references):
        if not references or not references[0].strip():
            return None
        self.load()
        reference = references[0]
        scores = {method: {'rouge_l': self.rouge.score(reference, text)['rougeL'].fmeasure * 100,
                           'bertscore_f1': 0.0}
                  for method, text in predictions.items()}
        nonempty = [(method, text) for method, text in predictions.items() if text.strip()]
        if nonempty:
            # score() has a separate batch_size argument; the constructor alone is insufficient.
            _, _, f1 = self.bert.score([text for _, text in nonempty],
                                       [reference] * len(nonempty), batch_size=2)
            for (method, _), value in zip(nonempty, f1):
                scores[method]['bertscore_f1'] = float(value) * 100
        return scores
