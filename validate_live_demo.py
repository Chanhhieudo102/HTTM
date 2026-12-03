"""Run actual inference on success/failure examples and one custom prompt."""
import json
from pathlib import Path
from demo_inference import InferenceEngine,ROOT

def main():
    engine=InferenceEngine();results=[]
    for dataset,identifier in [('qed','595996307760943345'),('qed','-3259277719781782681'),('pubmedqa','23806388')]:
        row=engine.data.example(dataset,identifier)
        result=engine.run(dataset,row['question'],row['context']);results.append(result)
        assert all(x['prediction'] for x in result['outputs'].values())
        print(dataset,identifier,{m:x['prediction'] for m,x in result['outputs'].items()},result['matches_saved_predictions'],flush=True)
    result=engine.run('qed','What city is the capital of France?','Paris is the capital of France. Lyon is another city in France.')
    assert result['id']=='custom' and result['references']==[] and result['scores'] is None
    assert all(x['prediction'] for x in result['outputs'].values());results.append(result)
    print('custom',{m:x['prediction'] for m,x in result['outputs'].items()},flush=True)
    path=ROOT/'evidence/live_demo_validation.json';path.write_text(json.dumps({'status':'PASS','results':results},ensure_ascii=False,indent=2),encoding='utf-8')
    print('Validation written:',path,flush=True)

if __name__=='__main__':main()
