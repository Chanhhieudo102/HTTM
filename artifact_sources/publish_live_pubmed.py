"""Publish the reviewed scoped Word update; leave shared slide metadata alone."""
from pathlib import Path
from datetime import datetime, timezone
from copy import deepcopy
import hashlib, json, shutil, zipfile
from lxml import etree as E
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / '_build/live_pubmed_report'
PROJECT = ROOT / 'project_ULD_nhom02'
docx = STAGE / 'Bao_cao_ULD_nhom02.docx'
pdf = STAGE / 'render_final/Bao_cao_ULD_nhom02.pdf'
proof_path = PROJECT / 'evidence/live_pubmed_scoring_validation.json'
proof = json.loads(proof_path.read_text(encoding='utf-8'))
assert proof['status'] == 'PASS'
pages = len(PdfReader(pdf).pages)
assert pages == 14
assert (STAGE / 'visual_review_pass.txt').read_text(encoding='utf-8').strip() == 'Reviewed pages 1-14: PASS'
ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
      'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math'}
with zipfile.ZipFile(docx) as current, zipfile.ZipFile(STAGE / 'source.docx') as source:
    assert current.namelist() == source.namelist()
    assert [n for n in current.namelist() if current.read(n) != source.read(n)] == ['word/document.xml']
    d = E.fromstring(current.read('word/document.xml'))
    before = E.fromstring(source.read('word/document.xml'))
    assert len(d.findall('.//m:oMath', ns)) == 7
    assert len(d.findall('w:body/w:tbl', ns)) == 6
    assert len(d.findall('.//w:drawing', ns)) == 2
    assert E.tostring(d.find('w:body/w:sectPr', ns)) == E.tostring(before.find('w:body/w:sectPr', ns))
    after_ps = d.findall('w:body/w:p', ns)
    before_ps = before.findall('w:body/w:p', ns)
    assert len(after_ps) == len(before_ps)
    changed = [(deepcopy(a), deepcopy(b)) for a, b in zip(after_ps, before_ps) if E.tostring(a) != E.tostring(b)]
    assert len(changed) == 1
    after_p, before_p = changed[0]
    for p in [after_p, before_p]:
        for t in p.findall('.//w:t', ns):
            t.text = ''
    assert E.tostring(after_p) == E.tostring(before_p)
    text = ' '.join(d.xpath('//w:t/text()', namespaces=ns))
    for phrase in ['ROUGE-L F1', 'BERTScore F1', 'tham chiếu đầu tiên',
                   'không đưa vào prompt sinh đáp án', 'Khi thiếu tham chiếu']:
        assert phrase in text, phrase
    assert 'Bộ 27 kiểm thử' not in text
    assert 'chưa chấm tự động chất lượng PubMedQA trực tiếp' not in text

for folder in [ROOT / 'san_pham_nop/02', PROJECT / 'deliverables']:
    shutil.copy2(docx, folder / docx.name)
    shutil.copy2(pdf, folder / pdf.name)
for path in [ROOT / '_build/report.txt', ROOT / '_build/eval_update_report/report.txt',
             PROJECT / 'artifact_sources/report.txt']:
    shutil.copy2(STAGE / 'report.txt', path)
for path in [ROOT / '_build/eval_update_report/update_evaluation.py',
             PROJECT / 'artifact_sources/update_evaluation.py']:
    shutil.copy2(STAGE / 'update_evaluation.py', path)
for name in ['update_live_pubmed.py', 'publish_live_pubmed.py']:
    shutil.copy2(STAGE / name, PROJECT / 'artifact_sources' / name)

digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
record = {
    'status': 'PASS', 'recorded_at': datetime.now(timezone.utc).isoformat(),
    'scope': 'Section 3.4 live PubMedQA scoring only; no experimental table or checkpoint changes',
    'source_docx_sha256': digest(STAGE / 'source.docx'),
    'docx_sha256': digest(docx), 'pdf_sha256': digest(pdf),
    'report_pages': pages, 'native_equations': 7, 'tables': 6, 'figures': 2,
    'changed_docx_parts': ['word/document.xml'], 'changed_paragraphs': 1,
    'paragraph_and_run_formatting_preserved': True, 'template_geometry_styles_preserved': True,
    'visual_review_pages': list(range(1, pages + 1)),
    'feature_evidence': str(proof_path.relative_to(PROJECT)).replace('\\', '/'),
    'feature_evidence_sha256': digest(proof_path), 'live_pubmed_metrics': ['rouge_l', 'bertscore_f1'],
    'reference_policy': 'First PubMedQA reference; optional custom reference used only for scoring; no reference means unavailable quality scores',
    'report_test_metrics_unchanged': True, 'training_rerun': False, 'new_full_test_generation': False,
    'canonical_copies_identical': all((ROOT / 'san_pham_nop/02' / p.name).read_bytes()
                                      == (PROJECT / 'deliverables' / p.name).read_bytes() for p in [docx, pdf]),
    'report_source_sha256': digest(STAGE / 'report.txt'),
    'evaluation_updater_sha256': digest(STAGE / 'update_evaluation.py'),
}
(PROJECT / 'evidence/word_live_pubmed_validation.json').write_text(
    json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(record, ensure_ascii=False))
