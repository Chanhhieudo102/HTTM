"""Patch only the demo paragraph of the retained Word report."""
from pathlib import Path
import hashlib, json, shutil, zipfile
from lxml import etree as E

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / '_build/live_pubmed_report'
PROJECT = ROOT / 'project_ULD_nhom02'
SOURCE = STAGE / 'source.docx'
SOURCE_TEXT = STAGE / 'source.txt'
if not SOURCE.exists():
    shutil.copy2(PROJECT / 'deliverables/Bao_cao_ULD_nhom02.docx', SOURCE)
if not SOURCE_TEXT.exists():
    shutil.copy2(PROJECT / 'artifact_sources/report.txt', SOURCE_TEXT)

REPLACEMENT = (
    'Demo cho nhập câu hỏi/ngữ cảnh và xem hai đáp án, xác suất token cùng trích đoạn đối chiếu. '
    'QED có tham chiếu được chấm Token F1/Exact Match. PubMedQA có tham chiếu được chấm ROUGE-L F1 '
    'và BERTScore F1, đều nhân 100 và dùng tham chiếu đầu tiên theo cấu hình ở mục 2.6. '
    'Mẫu PubMedQA có sẵn dùng tham chiếu đã lưu; câu PubMedQA tự nhập có thể bổ sung tham chiếu '
    'tùy chọn. Tham chiếu '
    'chỉ dùng để chấm, không đưa vào prompt sinh đáp án. Khi thiếu tham chiếu, giao diện không '
    'hiển thị điểm chất lượng. Điểm trực tiếp phản ánh từng câu vừa sinh, không thay thế bảng '
    'đánh giá toàn bộ test hoặc thay đổi checkpoint đã chọn. Xác suất token chưa được hiệu chỉnh '
    'thành xác suất đáp án đúng; phần giải thích chỉ đối chiếu văn bản. Kiểm chứng giao thức, '
    'phân tích token, đầu vào và phục hồi lỗi được ghi trong evidence/; không suy ra tính đúng '
    'y khoa từ các điểm tự động.'
)

ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
      'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math'}
with zipfile.ZipFile(SOURCE) as z:
    parts = {n: z.read(n) for n in z.namelist()}
doc = E.fromstring(parts['word/document.xml'])
paragraphs = [p for p in doc.findall('w:body/w:p', ns)
              if ''.join(p.xpath('.//w:t/text()', namespaces=ns)).startswith('Demo cho nhập câu hỏi/ngữ cảnh')]
assert len(paragraphs) == 1
paragraph = paragraphs[0]
old = ''.join(paragraph.xpath('.//w:t/text()', namespaces=ns))
nodes = paragraph.findall('.//w:t', ns)
assert nodes
assert not paragraph.findall('.//w:fldChar', ns)
assert not paragraph.findall('.//w:hyperlink', ns)
nodes[0].text = REPLACEMENT
for item in nodes[1:]:
    item.text = ''
source_text = SOURCE_TEXT.read_text(encoding='utf-8')
assert source_text.count(old) == 1
source_text = source_text.replace(old, REPLACEMENT, 1)
parts['word/document.xml'] = E.tostring(doc, xml_declaration=True, encoding='UTF-8', standalone=True)
output = STAGE / 'Bao_cao_ULD_nhom02.docx'
with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as z:
    for n, data in parts.items():
        z.writestr(n, data)
with zipfile.ZipFile(SOURCE) as z:
    assert [n for n in parts if parts[n] != z.read(n)] == ['word/document.xml']
assert len(doc.findall('.//m:oMath', ns)) == 7
assert len(doc.findall('w:body/w:tbl', ns)) == 6
assert len(doc.findall('.//w:drawing', ns)) == 2
assert 'Bộ 27 kiểm thử' not in source_text
assert 'chưa chấm tự động chất lượng PubMedQA trực tiếp' not in source_text
(STAGE / 'report.txt').write_text(source_text, encoding='utf-8')

# Keep the older evaluation updater reproducible with the same final paragraph.
builder = (ROOT / '_build/eval_update_report/update_evaluation.py').read_text(encoding='utf-8')
start = builder.index("replace('Demo cho nhập câu hỏi/ngữ cảnh',")
end = builder.index('\ncell(5,6,0,', start)
builder = builder[:start] + "replace('Demo cho nhập câu hỏi/ngữ cảnh',\n " + repr(REPLACEMENT) + ')\n' + builder[end:]
(STAGE / 'update_evaluation.py').write_text(builder, encoding='utf-8')
(STAGE / 'artifact.md').write_text(
    '# Scoped Word demo update\n'
    + 'Reference: ' + str(SOURCE) + '\n'
    + 'Reference SHA256: ' + hashlib.sha256(SOURCE.read_bytes()).hexdigest() + '\n'
    + 'Change: section 3.4 demo paragraph only. Preserve all paragraph/run formatting, '
      'styles, section geometry, headers/footers and every package part except document.xml. '
      'Retain seven OMML equations, six tables, two drawings, fourteen pages. '
      'No experimental table, checkpoint or prediction changes.\n', encoding='utf-8')
print(json.dumps({'status': 'PASS', 'output': str(output), 'changed_paragraphs': 1,
                  'equations': 7, 'tables': 6, 'figures': 2}))
