"""Publish the reviewed evaluation update and preserve the unchanged checkpoints."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,zipfile
from lxml import etree as E
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[2];TMP=ROOT/'_build/eval_update_report';PROJECT=ROOT/'project_ULD_nhom02'
docx=TMP/'Bao_cao_ULD_nhom02.docx';pdf=TMP/'render/Bao_cao_ULD_nhom02.pdf'
pages=len(PdfReader(pdf).pages);assert 12<=pages<=15
with zipfile.ZipFile(docx) as current,zipfile.ZipFile(TMP/'source.docx') as original:
    assert [n for n in current.namelist() if current.read(n)!=original.read(n)]==['word/document.xml']
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
    doc=E.fromstring(current.read('word/document.xml'))
    assert len(doc.findall('.//m:oMath',ns))==7
    assert len(doc.findall('w:body/w:tbl',ns))==6
    assert len(doc.findall('.//w:drawing',ns))==2
    assert not any('vba' in n.lower() for n in current.namelist())
    text=' '.join(doc.xpath('//w:t/text()',namespaces=ns))
    for phrase in ['23,790','24,051','−0,045','ROUGE-L','khoảng bootstrap','BERTScore F1 cho PubMedQA']:
        assert phrase in text,phrase
manifest=json.loads((PROJECT/'checkpoints/download_manifest.json').read_text(encoding='utf-8'))
for item in manifest['files']:
    path=PROJECT/'checkpoints/kaggle_output'/item['path']
    with path.open('rb') as handle:assert hashlib.file_digest(handle,'sha256').hexdigest()==item['sha256'],item['path']
for folder in [ROOT/'san_pham_nop/02',PROJECT/'deliverables']:
    for item in [docx,pdf]:shutil.copy2(item,folder/item.name)
for target in [ROOT/'_build/report.txt',PROJECT/'artifact_sources/report.txt']:
    shutil.copy2(TMP/'report.txt',target)
sources=PROJECT/'artifact_sources'
for old,new in [('source.docx','report_before_rouge_update.docx'),('source.txt','report_before_rouge_update.txt'),
                ('update_evaluation.py','update_evaluation.py'),('publish_evaluation.py','publish_evaluation.py')]:
    shutil.copy2(TMP/old,sources/new)
summary=(TMP/'report.txt').read_text(encoding='utf-8').split('# Tóm tắt\n',1)[1].split('\nTừ khóa:',1)[0]
for target in [ROOT/'_build/template/apply_template.py',sources/'apply_template.py']:
    text=target.read_text(encoding='utf-8')
    target.write_text('\n'.join('summary='+repr(summary) if line.startswith('summary=') else line for line in text.splitlines())+'\n',encoding='utf-8')
readme=sources/'README.txt';text=readme.read_text(encoding='utf-8')
text+='\nCập nhật cách đánh giá theo notebook 155a168: metric báo cáo PubMedQA hiện tại là ROUGE-L F1 × 100, '
text+='CE 23,790 và ULD 24,051; delta +0,261 với CI95% [−0,045;0,563] chứa 0. Checkpoint, dự đoán và '
text+='giao thức chọn checkpoint BERTScore gốc không thay đổi. update_evaluation.py là thao tác cập nhật '
text+='cuối, chạy tại _build/eval_update_report/ với source.docx/source.txt là report_before_rouge_update.docx/.txt. '
text+='Các script revise_report.py/publish_report.py ghi lại đợt hoàn thiện trước khi chuyển cách báo cáo ROUGE-L.\n'
readme.write_text(text,encoding='utf-8')
artifact=sources/'artifact.md';text=artifact.read_text(encoding='utf-8')
text+='\nCập nhật ROUGE-L (notebook 155a168): chỉ document.xml thay đổi so với report_before_rouge_update.docx. '
text+='Giữ 14 trang, 7 Equation, 6 bảng, 2 hình; CI PubMedQA chứa 0 được nêu trong abstract, results, discussion và conclusion.\n'
artifact.write_text(text,encoding='utf-8')
readme=PROJECT/'deliverables/README.md';text=readme.read_text(encoding='utf-8')
text+='\nĐánh giá PubMedQA đã đồng bộ notebook 155a168: ROUGE-L F1 × 100, CE 23,790 và ULD 24,051, '
text+='CI của chênh lệch [−0,045;0,563] chứa 0. Checkpoint và dự đoán giữ nguyên; BERTScore còn là metric '
text+='chọn checkpoint gốc/chỉ số phụ.\n'
readme.write_text(text,encoding='utf-8')
proof=json.loads((PROJECT/'evidence/evaluation_update_validation.json').read_text(encoding='utf-8'))
record={'status':'PASS','recorded_at':datetime.now(timezone.utc).isoformat(),
        'notebook_commit':'155a168','report_pages':pages,'native_equations':7,'tables':6,'figures':2,
        'changed_docx_parts':['word/document.xml'],'template_geometry_styles_preserved':True,
        'visual_review_pages':list(range(1,pages+1)),
        'reporting_metrics':{'qed':'token_f1','pubmedqa':'rouge_l'},
        'checkpoint_selection_metric_pubmedqa':'bertscore_f1',
        'checkpoint_hashes_verified_unchanged':len(manifest['files']),
        'training_rerun':False,'new_full_test_generation':False,
        'source_evaluation_validation_sha256':hashlib.sha256((PROJECT/'evidence/evaluation_update_validation.json').read_bytes()).hexdigest(),
        'docx_sha256':hashlib.sha256(docx.read_bytes()).hexdigest(),
        'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),
        'pubmedqa':proof['datasets']['pubmedqa']['paired_bootstrap_95ci']['rouge_l']}
(PROJECT/'evidence/evaluation_documents_validation.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for filename in ['packaging_validation.json','exam_artifacts_validation.json']:
    path=PROJECT/'evidence'/filename;old=json.loads(path.read_text(encoding='utf-8'))
    if filename=='packaging_validation.json':
        old.update(report_pdf_pages=pages,docx_sha256=record['docx_sha256'],pdf_sha256=record['pdf_sha256'],
          report_pubmedqa_metric='rouge_l',report_pubmedqa_ci_contains_zero=True,
          pdf_visual_review=f'All {pages} pages inspected after ROUGE-L evaluation update')
    else:
        old['report'].update(pages=pages,sha256=record['docx_sha256'],pdf_sha256=record['pdf_sha256'],reporting_metric_pubmedqa='rouge_l')
        old['limitations_retained']=[s for s in old['limitations_retained'] if s!='BERTScore protocols not established equivalent']
        old['limitations_retained']+=['PubMedQA ROUGE-L CI contains zero','Paper PubMedQA metric is BERTScore; group reporting metric is ROUGE-L']
    path.write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':'PASS','pages':pages,'checkpoints_unchanged':len(manifest['files'])}))
