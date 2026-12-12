"""Download one pinned public RoBERTa model; subsequent demo scoring is offline."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import requests
from demo_metrics import ROOT, METRIC_REPO, METRIC_REVISION, METRIC_FOLDER

FILES = ('config.json', 'merges.txt', 'model.safetensors', 'tokenizer.json',
         'tokenizer_config.json', 'vocab.json')


def fetch(name):
    path = METRIC_FOLDER / name
    if not path.exists():
        partial = path.with_suffix(path.suffix + '.partial')
        with requests.get(f'https://huggingface.co/{METRIC_REPO}/resolve/{METRIC_REVISION}/{name}',
                          stream=True, timeout=(30, 120)) as response:
            response.raise_for_status()
            with partial.open('wb') as handle:
                for chunk in response.iter_content(4 * 1024 * 1024):
                    handle.write(chunk)
            expected = response.headers.get('Content-Length')
            if expected and partial.stat().st_size != int(expected):
                raise IOError(f'Incomplete download: {name}')
        partial.replace(path)
    with path.open('rb') as handle:
        digest = hashlib.file_digest(handle, 'sha256').hexdigest()
    print(f'{name}: {path.stat().st_size} bytes', flush=True)
    return {'repo': METRIC_REPO, 'revision': METRIC_REVISION,
            'path': path.relative_to(ROOT).as_posix(), 'bytes': path.stat().st_size,
            'sha256': digest}


def main():
    METRIC_FOLDER.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        manifest = list(pool.map(fetch, FILES))
    (ROOT / 'checkpoints/metric_model_download_manifest.json').write_text(
        json.dumps(manifest, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
