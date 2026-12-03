"""Download pinned public backbone/tokenizers for an offline student demo."""
from pathlib import Path
import concurrent.futures,hashlib,json,time
import requests

ROOT=Path(__file__).resolve().parent
def main():
    configs=list((ROOT/'checkpoints/kaggle_output').rglob('models.json'))
    if not configs:raise FileNotFoundError('Kaggle models.json is required.')
    models=json.loads(configs[0].read_text(encoding='utf-8'))
    targets=[]
    for role,model in models.items():
        repo=model['repo'];revision=model['revision']
        response=requests.get(f'https://huggingface.co/api/models/{repo}/revision/{revision}',timeout=45);response.raise_for_status()
        names={x['rfilename'] for x in response.json()['siblings']}
        wanted={'config.json','generation_config.json','tokenizer.json','tokenizer_config.json','special_tokens_map.json','vocab.json','merges.txt','added_tokens.json','chat_template.jinja'}
        if role=='student':wanted.add('model.safetensors')
        if role=='student' and 'model.safetensors' not in names:raise RuntimeError('Pinned student has no safe tensor weights.')
        folder=ROOT/'checkpoints/models'/role/revision;folder.mkdir(parents=True,exist_ok=True)
        for name in sorted(names & wanted):targets.append((role,repo,revision,name,folder/name))
    def fetch(target):
        role,repo,revision,name,path=target
        if not path.exists():
            temp=path.with_suffix(path.suffix+'.partial')
            for attempt in range(3):
                try:
                    with requests.get(f'https://huggingface.co/{repo}/resolve/{revision}/{name}',stream=True,timeout=(30,90)) as response:
                        response.raise_for_status();size=0;last=0
                        with temp.open('wb') as f:
                            for chunk in response.iter_content(4*1024*1024):
                                f.write(chunk);size+=len(chunk)
                                if size-last>=256*1024*1024:print(role,name,f'{size/1024**2:.0f} MiB',flush=True);last=size
                        total=response.headers.get('Content-Length')
                        if total and size!=int(total):raise IOError('Incomplete model download.')
                    temp.replace(path);break
                except (requests.RequestException,OSError):
                    if attempt==2:raise
                    time.sleep(1)
        with path.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
        print(role,name,path.stat().st_size,flush=True)
        return {'role':role,'repo':repo,'revision':revision,'path':str(path.relative_to(ROOT)),'bytes':path.stat().st_size,'sha256':digest}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:manifest=list(pool.map(fetch,targets))
    (ROOT/'checkpoints/model_download_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')

if __name__=='__main__':main()
