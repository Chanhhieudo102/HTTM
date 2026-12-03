"""Rebuild evaluation/training source splits; synthetic teacher answers require GPU."""
import json
from pathlib import Path
from ckp_uld.common import write_splits
from ckp_uld.data import qed_splits,pqa_splits,read_paper_pqa_rows,paper_pqa_splits,overlap_report

ROOT=Path(__file__).resolve().parent
def main():
    raw=ROOT/'data/raw'
    def lines(name): return [json.loads(x) for x in (raw/name).read_text(encoding='utf-8').splitlines() if x.strip()]
    def load(name):return json.loads((raw/name).read_text(encoding='utf-8'))
    qed,stats=qed_splits(lines('qed-train.jsonlines'),lines('qed-dev.jsonlines'),42)
    write_splits(ROOT/'data/prepared_qed_seed42',qed,{'seed':42,'provenance':'Regenerated public-source split, not the old run artifact','filtering':stats,'overlap':overlap_report(qed)})
    labeled,stats=pqa_splits(load('ori_pqal.json'),load('test_ground_truth.json'),42)
    paper=read_paper_pqa_rows(raw/'uld_paper_train.parquet')
    pqa,stats=paper_pqa_splits(labeled,paper,[],stats,train_size=10000,seed=42)
    pqa={k:v for k,v in pqa.items() if k in ['train','validation','test']}
    assert stats['reserve_rows_used_in_train']==0
    write_splits(ROOT/'data/prepared_pubmedqa10k_seed42',pqa,{'seed':42,'provenance':'Regenerated source split, synthetic Qwen answers must be regenerated separately','filtering':stats,'overlap':overlap_report(pqa)})
    for dataset,splits in [('qed',qed),('pubmedqa',pqa)]:
        report=overlap_report(splits)
        assert all(n==0 for pair in report.values() for n in pair.values()),report
        print(dataset,{k:len(v) for k,v in splits.items()},'overlap=0')

if __name__=='__main__':main()
