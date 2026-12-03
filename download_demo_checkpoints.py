"""Download validation-selected adapters. Credentials are read by Kaggle SDK only."""
import concurrent.futures,hashlib,json
from pathlib import Path
import requests

ROOT=Path(__file__).resolve().parent
OUTPUT=ROOT/'checkpoints/kaggle_output'
KERNEL='tmnguynhu/notebookb5e1035912'

def main():
    from kaggle import api
    from kaggle.api.kaggle_api_extended import ApiListKernelSessionOutputRequest
    selected={};runs={}
    for path in sorted(OUTPUT.rglob('models.json')):
        run=path.parent
        if not (run/'run.json').exists():continue
        config=json.loads((run/'run.json').read_text(encoding='utf-8'))
        dataset=config['dataset'];runs[dataset]=run
        for method in ['raw_text','uld']:
            result=json.loads((run/f'students/{method}/result.json').read_text(encoding='utf-8'))
            adapter=run/result['best']['adapter']
            for name in ['adapter_config.json','adapter_model.safetensors']:
                target=adapter/name;selected[target.relative_to(OUTPUT).as_posix()]=target
        teacher=json.loads((run/'teacher/result.json').read_text(encoding='utf-8'))
        adapter=run/teacher['selection']['adapter']
        for name in ['adapter_config.json','adapter_model.safetensors']:
            target=adapter/name;selected[target.relative_to(OUTPUT).as_posix()]=target
    if set(runs)!={'qed','pubmedqa'}:raise RuntimeError('Download run metadata for both datasets first.')
    files={};token=None
    with api.build_kaggle_client() as client:
        while True:
            req=ApiListKernelSessionOutputRequest();req.user_name='tmnguynhu';req.kernel_slug='notebookb5e1035912';req.page_size=200
            if token:req.page_token=token
            response=client.kernels.kernels_api_client.list_kernel_session_output(req)
            files.update({f.file_name.replace('\\','/'):f for f in response.files or []})
            token=response.next_page_token
            if not token:break
    missing=set(selected)-files.keys()
    if missing:raise FileNotFoundError(f'Missing adapter files: {sorted(missing)}')
    def fetch(name):
        path=selected[name].resolve();path.relative_to(OUTPUT.resolve());path.parent.mkdir(parents=True,exist_ok=True)
        if not path.exists():
            temp=path.with_suffix(path.suffix+'.partial')
            with requests.get(files[name].url,stream=True,timeout=(20,60)) as response:
                response.raise_for_status()
                with temp.open('wb') as f:
                    for chunk in response.iter_content(1024*1024):f.write(chunk)
            temp.replace(path)
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        print(name,path.stat().st_size,flush=True)
        return {'path':name,'bytes':path.stat().st_size,'sha256':digest}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:manifest=list(pool.map(fetch,selected))
    (ROOT/'checkpoints/download_manifest.json').write_text(json.dumps({'source':f'https://www.kaggle.com/code/{KERNEL}/output','files':manifest},indent=2),encoding='utf-8')
    print('Selected checkpoint files verified:',len(manifest),flush=True)

if __name__=='__main__':main()
