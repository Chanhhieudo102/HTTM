"""CPU audit of packaging and source provenance, not a training validation."""
import ast,base64,hashlib,io,json,pathlib,zipfile

ROOT=pathlib.Path(__file__).resolve().parent
def verify():
    n=json.loads((ROOT/'notebooks/experiment_with_outputs.ipynb').read_text(encoding='utf-8'))
    tree=ast.parse(''.join(n['cells'][1]['source']))
    assignment=next(x for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='source_bundle' for t in x.targets))
    bundle=zipfile.ZipFile(io.BytesIO(base64.b64decode(ast.literal_eval(assignment.value))))
    for name in bundle.namelist():
        if name.startswith('ckp_uld/') and name.endswith('.py'):
            assert (ROOT/name).read_bytes()==bundle.read(name),f'Source differs: {name}'
            ast.parse((ROOT/name).read_text(encoding='utf-8'))
    m=json.loads((ROOT/'evidence/reported_metrics.json').read_text(encoding='utf-8'))
    for d,steps in [('qed',550),('pubmedqa',785)]:
        c=json.loads((ROOT/f'configs/{d}_full.json').read_text())['run']
        assert (c['seed'],c['uld_weight'],c['student_lr'],c['student_epochs'],c['global_batch_size'])==(42,.5,4e-5,5,64)
        assert m[d]['optimizer_steps']==steps
        assert m[d]['ci95'][0] < m[d]['delta_unrounded'] < m[d]['ci95'][1]
    log=(ROOT/'evidence/cell_5.txt').read_text(encoding='utf-8')
    assert '10,000 published ULD rows + 0 PQA-U rows' in log
    assert '7031 usable answers' in log
    output=(ROOT/'evidence/cell_6.txt').read_text(encoding='utf-8')
    assert '+1.181' in output and '+0.072' in output
    for dataset,expected in [('qed',{'train':7173,'validation':300,'test':1355}),('pubmedqa10k',{'train':10000,'validation':100,'test':500})]:
        folder=ROOT/f'data/prepared_{dataset}_seed42'
        manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
        for split,count in expected.items():
            entry=manifest['splits'][split]
            assert entry['count']==count
            assert hashlib.sha256((folder/f'{split}.jsonl').read_bytes()).hexdigest()==entry['sha256']
        assert all(n==0 for pair in manifest['overlap'].values() for n in pair.values())
    for filename,entry in json.loads((ROOT/'data/download_manifest.json').read_text()).items():
        assert 'error' not in entry
        assert hashlib.sha256((ROOT/'data/raw'/filename).read_bytes()).hexdigest()==entry['sha256']
    return {'status':'PASS','scope':'source bundle equality, syntax, run configs, notebook evidence, raw data SHA-256, regenerated splits counts/hashes/overlap; GPU training not rerun'}

if __name__=='__main__':print(json.dumps(verify(),ensure_ascii=False,indent=2))
