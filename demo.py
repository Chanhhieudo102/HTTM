"""Offline evidence demonstration; never claims live model inference."""
import json
from pathlib import Path

def main():
    root=Path(__file__).resolve().parent
    data=json.loads((root/'evidence/evaluation_update_validation.json').read_text(encoding='utf-8'))
    costs=json.loads((root/'evidence/reported_metrics.json').read_text(encoding='utf-8'))
    labels={'token_f1':'Token F1','rouge_l':'ROUGE-L F1 x 100'}
    print('NHOM 02 - OFFLINE NOTEBOOK EVIDENCE (not live inference)')
    print(f"Reporting update: notebook commit {data['git_head'][:7]}; same saved predictions and checkpoints.")
    for dataset in ['qed','pubmedqa']:
        m=data['datasets'][dataset];metric=m['reporting_metric_latest_notebook_cell_6']
        ce=m['means']['raw_text'][metric];uld=m['means']['uld'][metric]
        delta=m['delta_uld_minus_ce'][metric];low,high=m['paired_bootstrap_95ci'][metric]
        precision=3 if dataset=='pubmedqa' else 2
        print(f"{dataset}: {labels[metric]}; test n={m['n']}; CE={ce:.{precision}f}; "
              f"ULD={uld:.{precision}f}; delta={delta:+.3f}; CI95%=[{low:.3f}, {high:.3f}]")
        cost=costs[dataset]
        print(f"  Optimizer-loop cost ratio: {cost['uld_loop_seconds']/cost['ce_loop_seconds']:.2f}x")
    print('PubMedQA: ROUGE-L CI includes zero; a positive improvement is not established.')
    print('PubMedQA checkpoint selection still uses the original validation BERTScore F1.')
    print('QED: previous name of Beijing: CE=People \'s Republic of China; ULD=Peking; gold=Peking')
    print('Counterexample: author of I Can Only Imagine: CE=Bart Millard; ULD=Christian rock band MercyMe; gold=Bart Millard')
    print('PubMedQA: ROUGE-L text overlap does not independently validate medical correctness.')
    print('For original outputs, open notebooks/experiment_with_outputs.ipynb or evidence/.')

if __name__=='__main__':main()
