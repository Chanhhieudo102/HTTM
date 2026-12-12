"""Recheck local metrics against saved notebook scores and run fresh inference."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from demo_inference import InferenceEngine, read_jsonl, ROOT


def main():
    engine = InferenceEngine()
    import torch
    torch.set_num_threads(4)
    parity = []
    # Include wins/losses, short/long outputs and both CE/ULD methods.
    for identifier in ['10135926', '18540901', '23806388', '22668712', '28707539']:
        saved = {}
        for method in ['raw_text', 'uld']:
            rows = read_jsonl(engine.data.runs['pubmedqa'] / f'evaluation/{method}/scored.jsonl')
            saved[method] = next(row for row in rows if row['id'] == identifier)
        reference = saved['raw_text']['references']
        actual = engine.pubmed_scorer.score({m:r['prediction'] for m,r in saved.items()}, reference)
        for method in saved:
            errors = {metric: abs(actual[method][metric] - saved[method][metric])
                      for metric in ['rouge_l', 'bertscore_f1']}
            assert errors['rouge_l'] < 1e-9, (identifier, method, errors)
            assert errors['bertscore_f1'] < .001, (identifier, method, errors)
            parity.append({'id': identifier, 'method': method, 'actual': actual[method],
                           'saved': {m:saved[method][m] for m in errors}, 'absolute_error': errors})
        print(f'Metric parity PASS: {identifier}', flush=True)
    row = engine.data.example('pubmedqa', '23806388')
    live = engine.run('pubmedqa', row['question'], row['context'], row['references'][0])
    assert all(live['matches_saved_predictions'].values())
    assert live['scores'] is not None and live['score_error'] is None
    # Explicit blank must not silently score against a stored gold answer.
    no_ref = engine.run('pubmedqa', row['question'], row['context'], '')
    assert no_ref['references'] == [] and no_ref['scores'] is None
    assert live['prompt_tokens'] == no_ref['prompt_tokens']
    assert all(live['outputs'][m]['prediction'] == no_ref['outputs'][m]['prediction'] for m in live['outputs'])
    custom = engine.run('pubmedqa', 'What is the capital of France?',
                        'Paris is the capital of France.', 'Paris is the capital of France.')
    assert custom['id'] == 'custom' and custom['scores'] is not None
    assert custom['reference_source'] == 'user scoring reference'
    assert custom['score_error'] is None
    qrow = engine.data.example('qed', '595996307760943345')
    qed = engine.run('qed', qrow['question'], qrow['context'])
    assert all(qed['matches_saved_predictions'].values()) and qed['scores'] is not None
    paths = ['demo_inference.py', 'demo_metrics.py', 'demo_app.py', 'demo_ui.py', 'demo_explanation.py',
             'download_demo_metric_model.py', 'requirements-demo.txt']
    manifest = json.loads((ROOT/'checkpoints/metric_model_download_manifest.json').read_text())
    for item in manifest:
        with (ROOT/item['path']).open('rb') as handle:
            assert hashlib.file_digest(handle, 'sha256').hexdigest() == item['sha256']
    proof = {'status': 'PASS', 'recorded_at': datetime.now(timezone.utc).isoformat(),
             'scope': 'Fresh demo inference and reference-only PubMedQA scoring; no training or full-test rerun',
             'metric_parity': parity, 'metric_settings': engine.pubmed_scorer.settings,
             'metric_model_manifest': 'checkpoints/metric_model_download_manifest.json',
             'checks': {'saved_prediction_metric_pairs': len(parity), 'empty_explicit_reference': 'PASS',
                        'reference_not_in_prompt_or_predictions': 'PASS: matched prompt tokens and both predictions',
                        'custom_reference_live': 'PASS', 'qed_regression_live': 'PASS'},
             'live_pubmedqa': live, 'custom_pubmedqa': custom, 'qed': qed,
             'source_sha256': {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},
             'limits': ['Original run did not record RoBERTa revision; saved scores provide empirical parity.',
                        'CPU and GPU BERTScore may differ slightly.',
                        'Text similarity metrics do not verify clinical correctness.']}
    target = ROOT/'evidence/live_pubmed_scoring_validation.json'
    target.write_text(json.dumps(proof, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'status': 'PASS', 'saved_pairs': len(parity), 'live_scores': live['scores'],
                      'custom_scores': custom['scores']}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
