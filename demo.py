"""Offline evidence demonstration; never claims live model inference."""
import json
from pathlib import Path

def main():
    root=Path(__file__).resolve().parent
    data=json.loads((root/'evidence/reported_metrics.json').read_text(encoding='utf-8'))
    print('NHOM 02 — OFFLINE NOTEBOOK EVIDENCE (not live inference)')
    print(data['provenance'])
    for dataset in ['qed','pubmedqa']:
        m=data[dataset]
        print(f"{dataset}: test n={m['n']}; CE={m['ce']:.2f}; ULD={m['uld']:.2f}; delta={m['delta_unrounded']:+.3f}; CI={m['ci95']}")
        print(f"  Optimizer-loop cost ratio: {m['uld_loop_seconds']/m['ce_loop_seconds']:.2f}x")
    print('QED: previous name of Beijing: CE=People\'s Republic of China; ULD=Peking; gold=Peking')
    print('Counterexample: author of I Can Only Imagine: CE=Bart Millard; ULD=Christian rock band MercyMe; gold=Bart Millard')
    print('PubMedQA: higher BERTScore does not independently validate medical correctness.')
    print('For original outputs, open notebooks/experiment_with_outputs.ipynb or evidence/.')

if __name__=='__main__':main()
