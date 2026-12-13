"""Prepare pinned weights and tokenizers used by the ULD demo."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
import time

import requests

from demo_metrics import ROOT, METRIC_REPO, METRIC_REVISION, METRIC_FOLDER


def file_details(path):
    with path.open('rb') as handle:
        size = os.fstat(handle.fileno()).st_size
        digest = hashlib.file_digest(handle, 'sha256').hexdigest()
    return {'bytes': size, 'sha256': digest}


def fetch_file(url, path, *, timeout=(30, 120)):
    """Reuse a cached file or publish a complete download, then return its size and hash."""
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(3):
            partial = None
            try:
                with requests.get(url, stream=True, timeout=timeout) as response:
                    response.raise_for_status()
                    with NamedTemporaryFile(dir=path.parent, suffix='.partial', delete=False) as output:
                        partial = Path(output.name)
                        for chunk in response.iter_content(4 * 1024 * 1024):
                            output.write(chunk)
                        expected = response.headers.get('Content-Length')
                        if expected and not response.headers.get('Content-Encoding') and output.tell() != int(expected):
                            raise OSError(f'Incomplete download: {path.name}')
                partial.replace(path)
                break
            except (requests.RequestException, OSError):
                if attempt == 2:
                    raise
                time.sleep(1)
            finally:
                if partial is not None:
                    partial.unlink(missing_ok=True)

    details = file_details(path)
    print(f"{path.name}: {details['bytes']} bytes", flush=True)
    return details


def write_manifest(path, entries):
    with NamedTemporaryFile(dir=path.parent, suffix='.partial', delete=False) as output:
        partial = Path(output.name)
    try:
        partial.write_text(json.dumps(entries, indent=2) + '\n', encoding='utf-8')
        partial.replace(path)
    finally:
        partial.unlink(missing_ok=True)


TOKENIZER_FILES = {
    'config.json', 'generation_config.json', 'tokenizer.json', 'tokenizer_config.json',
    'special_tokens_map.json', 'vocab.json', 'merges.txt', 'added_tokens.json', 'chat_template.jinja',
}


def model_files(role, model):
    repo, revision = model['repo'], model['revision']
    with requests.get(f'https://huggingface.co/api/models/{repo}/revision/{revision}', timeout=45) as response:
        response.raise_for_status()
        available = {item['rfilename'] for item in response.json()['siblings']}
    wanted = TOKENIZER_FILES
    if role == 'student':
        if 'model.safetensors' not in available:
            raise RuntimeError('Pinned student has no safe tensor weights.')
        wanted = wanted | {'model.safetensors'}
    return [(role, repo, revision, name) for name in sorted(available & wanted)]


def download_model_file(target):
    role, repo, revision, name = target
    path = ROOT / 'checkpoints/models' / role / revision / name
    details = fetch_file(f'https://huggingface.co/{repo}/resolve/{revision}/{name}', path)
    return {'role': role, 'repo': repo, 'revision': revision, 'path': str(path.relative_to(ROOT)), **details}


def download_models():
    config = next((ROOT / 'checkpoints/kaggle_output').rglob('models.json'), None)
    if config is None:
        raise FileNotFoundError('Kaggle models.json is required.')
    models = json.loads(config.read_text(encoding='utf-8'))
    targets = [target for role, model in models.items() for target in model_files(role, model)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        manifest = list(pool.map(download_model_file, targets))
    write_manifest(ROOT / 'checkpoints/model_download_manifest.json', manifest)


METRIC_FILES = ('config.json', 'merges.txt', 'model.safetensors', 'tokenizer.json',
         'tokenizer_config.json', 'vocab.json')


def download_metric_file(name):
    path = METRIC_FOLDER / name
    url = f'https://huggingface.co/{METRIC_REPO}/resolve/{METRIC_REVISION}/{name}'
    details = fetch_file(url, path)
    return {'repo': METRIC_REPO, 'revision': METRIC_REVISION,
            'path': path.relative_to(ROOT).as_posix(), **details}


def download_scorer():
    with ThreadPoolExecutor(max_workers=3) as pool:
        manifest = list(pool.map(download_metric_file, METRIC_FILES))
    write_manifest(ROOT / 'checkpoints/metric_model_download_manifest.json', manifest)


OUTPUT = ROOT / 'checkpoints/kaggle_output'
KERNEL = 'tmnguynhu/notebookb5e1035912'


def selected_files():
    datasets = set()
    files = {}
    for metadata in sorted(OUTPUT.rglob('models.json')):
        run = metadata.parent
        if not (run / 'run.json').is_file():
            continue
        datasets.add(json.loads((run / 'run.json').read_text(encoding='utf-8'))['dataset'])
        for folder, selection in [('students/raw_text', 'best'), ('students/uld', 'best'), ('teacher', 'selection')]:
            result = json.loads((run / folder / 'result.json').read_text(encoding='utf-8'))
            adapter = run / result[selection]['adapter']
            for name in ('adapter_config.json', 'adapter_model.safetensors'):
                path = (adapter / name).resolve()
                files[path.relative_to(OUTPUT.resolve()).as_posix()] = path
    if datasets != {'qed', 'pubmedqa'}:
        raise RuntimeError('Download run metadata for both datasets first.')
    return files


def kernel_urls():
    from kaggle import api
    from kaggle.api.kaggle_api_extended import ApiListKernelSessionOutputRequest

    urls = {}
    token = None
    with api.build_kaggle_client() as client:
        while True:
            request = ApiListKernelSessionOutputRequest()
            request.user_name, request.kernel_slug = KERNEL.split('/')
            request.page_size = 200
            if token:
                request.page_token = token
            response = client.kernels.kernels_api_client.list_kernel_session_output(request)
            urls.update({item.file_name.replace('\\', '/'): item.url for item in response.files or []})
            token = response.next_page_token
            if not token:
                return urls


def matches_adapter(path, expected):
    if not path.is_file():
        return False
    if file_details(path) == expected:
        return True
    if path.name != 'adapter_config.json':
        return False
    # A Windows checkout can convert the archived JSON to CRLF.
    normalized = path.read_bytes().replace(b'\r\n', b'\n')
    return len(normalized) == expected['bytes'] and hashlib.sha256(normalized).hexdigest() == expected['sha256']


def restore_adapter(url, path, expected):
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as directory:
        staged = Path(directory) / path.name
        if fetch_file(url, staged, timeout=(20, 60)) != expected:
            raise OSError(f'Downloaded adapter differs from the recorded size or SHA-256: {path}')
        staged.replace(path)


def download_adapters():
    selected = selected_files()
    manifest = json.loads((ROOT / 'checkpoints/download_manifest.json').read_text(encoding='utf-8'))
    expected = {
        entry['path']: {'bytes': entry['bytes'], 'sha256': entry['sha256']}
        for entry in manifest['files']
    }
    missing = selected.keys() - expected.keys()
    if missing:
        raise ValueError(f'Adapter files missing from the recorded manifest: {sorted(missing)}')
    pending = [name for name, path in selected.items() if not matches_adapter(path, expected[name])]
    if pending:
        urls = kernel_urls()
        missing = set(pending) - urls.keys()
        if missing:
            raise FileNotFoundError(f'Missing adapter files: {sorted(missing)}')

        def download(name):
            restore_adapter(urls[name], selected[name], expected[name])

        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(download, pending))
    print('Selected checkpoint files verified:', len(selected), flush=True)


def main():
    commands = {'models': download_models, 'scorer': download_scorer, 'adapters': download_adapters}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('asset', choices=commands, help='models: backbone and tokenizers; scorer: RoBERTa; adapters: Kaggle checkpoints')
    commands[parser.parse_args().asset]()


if __name__ == '__main__':
    main()
