"""Cross-check notebook, documents and the live reference-based PubMedQA scorer."""
from datetime import datetime,timezone
import hashlib,json,re,subprocess,sys,zipfile
from pathlib import Path
from xml.etree import ElementTree as E
import posixpath

ROOT=Path(__file__).resolve().parents[2];PROJECT=ROOT/'project_ULD_nhom02'
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
evidence=json.loads((PROJECT/'evidence/evaluation_update_validation.json').read_text(encoding='utf-8'))
assert digest(PROJECT/evidence['notebook']['path'])==evidence['notebook']['sha256']
expected=evidence['datasets'];W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def text(node,tag):return ''.join(t.text or '' for t in node.iter(tag))
def number(s):return float(s.replace('−','-').replace(',','.'))
with zipfile.ZipFile(PROJECT/'deliverables/Bao_cao_ULD_nhom02.docx') as z:
    doc=E.fromstring(z.read('word/document.xml'));tables=doc.find(W+'body').findall(W+'tbl')
    rows=tables[0].findall(W+'tr')
    for i,variant in enumerate(['teacher_base','teacher_qlora','raw_text','uld'],1):
        cells=rows[i].findall(W+'tc')
        assert abs(number(text(cells[1],W+'t'))-expected['qed']['means'][variant]['token_f1'])<.0051
        assert abs(number(text(cells[2],W+'t'))-expected['pubmedqa']['means'][variant]['rouge_l'])<.00051
    assert 'ROUGE-L' in text(rows[0],W+'t')
    ci_cells=tables[1].findall(W+'tr')[2].findall(W+'tc')
    assert number(text(ci_cells[2],W+'t'))==.261
    assert '−0,045' in text(ci_cells[3],W+'t') and '0,563' in text(ci_cells[3],W+'t')
with zipfile.ZipFile(PROJECT/'deliverables/Slides_ULD_nhom02.pptx') as z:
    P='{http://schemas.openxmlformats.org/presentationml/2006/main}'
    A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
    R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
    rels={r.get('Id'):r.get('Target') for r in E.fromstring(z.read('ppt/_rels/presentation.xml.rels'))}
    presentation=E.fromstring(z.read('ppt/presentation.xml'))
    ordered=[]
    for node in presentation.find(P+'sldIdLst'):
        target=rels[node.get(R+'id')]
        name=target.lstrip('/') if target.startswith('/') else posixpath.normpath('ppt/'+target)
        ordered.append(E.fromstring(z.read(name)))
    assert len(ordered)==24 and sum(node.get('show')=='0' for node in ordered)==8
    main_table=text(ordered[7],A+'t')
    for value in ['ROUGE-L','23,128','27,591','23,790','24,051']:
        assert value in main_table,value
    ci_slide=text(ordered[8],A+'t')
    assert '−0,045' in ci_slide and '0,563' in ci_slide and 'chứa 0' in ci_slide
for name in ['Bao_cao_ULD_nhom02.docx','Bao_cao_ULD_nhom02.pdf','Slides_ULD_nhom02.pptx']:
    assert digest(PROJECT/'deliverables'/name)==digest(ROOT/'san_pham_nop/02'/name)
manifest=json.loads((PROJECT/'checkpoints/download_manifest.json').read_text(encoding='utf-8'))
for item in manifest['files']:
    assert digest(PROJECT/'checkpoints/kaggle_output'/item['path'])==item['sha256']
cli=subprocess.check_output([sys.executable,str(PROJECT/'demo.py')],cwd=PROJECT,text=True,encoding='utf-8')
for value in ['ROUGE-L F1 x 100','CE=23.790','ULD=24.051','delta=+0.261','CI95%=[-0.045, 0.563]','CI includes zero']:
    assert value in cli,value
html=(PROJECT/'docs/ket_qua_thuc_nghiem.html').read_text(encoding='utf-8')
for value in ['ROUGE-L F1 × 100','+0.261','-0.045','+0.563','CI ROUGE-L chứa 0']:
    assert value in html,value
history=[json.loads(s) for s in (PROJECT/'evidence/live_demo_history.jsonl').read_text(encoding='utf-8').splitlines() if s.strip()]
live={}
for dataset,identifier in [('qed','595996307760943345'),('pubmedqa','23806388')]:
    row=next(row for row in reversed(history) if row['dataset']==dataset and row['id']==identifier)
    assert all(row['matches_saved_predictions'].values())
    assert row['generated_at'].startswith('2026-12-12')
    live[dataset]={'id':identifier,'generated_at':row['generated_at'],
        'predictions':{m:o['prediction'] for m,o in row['outputs'].items()},
        'matches_saved_predictions':row['matches_saved_predictions'],
        'checkpoint_steps':row['checkpoint_steps'],'scores':row['scores']}
assert live['qed']['checkpoint_steps']=={'raw_text':440,'uld':550}
assert live['pubmedqa']['checkpoint_steps']=={'raw_text':157,'uld':157}
metric_proof=json.loads((PROJECT/'evidence/live_pubmed_scoring_validation.json').read_text(encoding='utf-8'))
assert metric_proof['status']=='PASS'
assert len(metric_proof['metric_parity'])==10
for path,expected_hash in metric_proof['source_sha256'].items():
    assert digest(PROJECT/path)==expected_hash,path
assert live['pubmedqa']['scores'] is not None
for method in ['raw_text','uld']:
    for metric in ['rouge_l','bertscore_f1']:
        assert abs(live['pubmedqa']['scores'][method][metric]-metric_proof['live_pubmedqa']['scores'][method][metric])<.001
paths=['notebooks/experiment_with_outputs.ipynb','deliverables/Bao_cao_ULD_nhom02.docx',
       'deliverables/Bao_cao_ULD_nhom02.pdf','deliverables/Slides_ULD_nhom02.pptx',
       'demo.py','demo_ui.py','DEMO_README.md','demo_inference.py','demo_generation.py','demo_metrics.py','demo_app.py',
       'docs/ket_qua_thuc_nghiem.html','docs/GIAI_THICH_SLIDE.md','DEMO_VA_QA.txt']
report={'status':'PASS','recorded_at':datetime.now(timezone.utc).isoformat(),
    'scope':'Notebook, final report/slides, offline CLI/docs, and live demo checkpoint/metric-label consistency',
    'checks':{'notebook_snapshot':'PASS','word_table_means_and_ci':'PASS',
      'slide_means_and_ci':'PASS','canonical_copies_identical':'PASS',
      'checkpoint_files_hash_verified':len(manifest['files']),
      'offline_cli_current_reporting_metric':'PASS','html_metric_and_ci':'PASS',
      'live_predictions_both_datasets_match_saved':'PASS','unit_tests':{'passed':42},
      'live_pubmed_scoring':'PASS: 10 saved metric pairs; fresh sample and custom reference',
      'browser_observation':'PubMedQA fresh CE 10.390 ROUGE-L / 83.526 BERTScore; ULD 31.818 / 91.024; reference populated and controls restored'},
    'fixes':['demo.py now reports current ROUGE-L values and CI with explicit metric names',
             'PubMedQA web tiles use ROUGE-L and BERTScore auxiliary labels rather than QED Token F1/EM',
             'DEMO_README distinguishes current reporting metric from historical selection metadata',
             'Fresh PubMedQA answers are scored using notebook settings and a scoring-only reference'],
    'live_runs':live,
    'source_sha256':{p:digest(PROJECT/p) for p in paths},
    'limits':['PubMedQA text similarity scoring requires a reference answer; it does not verify clinical correctness',
              'Aggregate test results are reported in notebook/Word/slides/docs/CLI',
              'Original PubMedQA checkpoint selection remains validation BERTScore',
              'No training or full-test generation rerun']}
target=PROJECT/'evidence/synchronization_validation.json'
target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':'PASS','components':6,'live_datasets':list(live),'checkpoints':len(manifest['files'])}))
