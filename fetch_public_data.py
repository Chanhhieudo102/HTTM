"""Download original public sources; this does not recover the old run's snapshots."""
import concurrent.futures,hashlib,json,pathlib,urllib.request
from ckp_uld.data import SOURCES,PQA_50K_SOURCES,qed_splits
from ckp_uld.common import write_splits

ROOT=pathlib.Path(__file__).resolve().parent
def fetch(pair):
    filename,url=pair
    path=ROOT/'data/raw'/filename
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        request=urllib.request.Request(url,headers={'User-Agent':'ULD-Nhom02-reproduction'})
        with urllib.request.urlopen(request,timeout=45) as response,path.with_suffix(path.suffix+'.partial').open('wb') as f:
            while chunk:=response.read(1024*1024):f.write(chunk)
        path.with_suffix(path.suffix+'.partial').replace(path)
    return filename,{'url':url,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

def main():
    sources={**SOURCES['qed'],**SOURCES['pubmedqa'],'uld_paper_train.parquet':PQA_50K_SOURCES['uld_paper_train.parquet']}
    manifest={}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures={pool.submit(fetch,item):item[0] for item in sources.items()}
        for future in concurrent.futures.as_completed(futures):
            try:
                filename,details=future.result();manifest[filename]=details;print(filename,details['bytes'],flush=True)
            except Exception as exc:manifest[futures[future]]={'error':str(exc)};print(futures[future],type(exc).__name__,flush=True)
    (ROOT/'data/download_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    if all('error' not in manifest[x] for x in SOURCES['qed']):
        def read(name):return [json.loads(line) for line in (ROOT/'data/raw'/name).read_text(encoding='utf-8').splitlines() if line.strip()]
        splits,stats=qed_splits(read('qed-train.jsonlines'),read('qed-dev.jsonlines'),42)
        write_splits(ROOT/'data/prepared_qed_seed42',splits,{'provenance':'Regenerated from public sources during packaging, not old Kaggle output','filtering':stats})
        print('QED prepared:',{k:len(v) for k,v in splits.items()},flush=True)
    if any('error' in x for x in manifest.values()):raise SystemExit('Some downloads failed; inspect data/download_manifest.json')

if __name__=='__main__':main()
