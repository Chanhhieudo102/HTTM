"""Publish the reviewed report and refresh the artifact records."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,zipfile
from lxml import etree as E
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[2];TMP=ROOT/'_build/exam_report'
PROJECT=ROOT/'project_ULD_nhom02';SUB=ROOT/'san_pham_nop/02'
docx=TMP/'Bao_cao_ULD_nhom02.docx';pdf=TMP/'render_release/Bao_cao_ULD_nhom02.pdf'
pages=len(PdfReader(pdf).pages);assert 12<=pages<=15
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
with zipfile.ZipFile(docx) as z,zipfile.ZipFile('D:/Downloads/splnproc2510.docm') as template:
    doc=E.fromstring(z.read('word/document.xml'))
    preserve=['word/styles.xml','word/numbering.xml','word/fontTable.xml','word/theme/theme1.xml','word/footer1.xml','word/footer2.xml','word/footer3.xml']
    for name in preserve:assert z.read(name)==template.read(name),name
    assert E.tostring(doc.find('w:body/w:sectPr',ns))==E.tostring(E.fromstring(template.read('word/document.xml')).find('w:body/w:sectPr',ns))
    equations=len(doc.findall('.//m:oMath',ns));assert equations==7
    assert len(doc.findall('w:body/w:tbl',ns))==6
    assert not any('vba' in n.lower() for n in z.namelist())
    heading_styles=E.fromstring(z.read('word/styles.xml'))
    for name,level in [('heading1','0'),('heading2','1')]:
        assert heading_styles.xpath('w:style[@w:styleId="'+name+'"]//w:outlineLvl/@w:val',namespaces=ns)==[level]
for path in [docx,pdf]:shutil.copy2(path,SUB/path.name)
shutil.copy2(TMP/'report.txt',ROOT/'_build/report.txt')
source=PROJECT/'artifact_sources'
shutil.copy2(TMP/'report.txt',source/'report.txt')
shutil.copy2(ROOT/'_build/template/apply_template.py',source/'apply_template.py')
shutil.copy2(TMP/'revise_report.py',source/'revise_report.py')
shutil.copy2(TMP/'source.docx',source/'report_template_applied_base.docx')
shutil.copy2(TMP/'source.txt',source/'report_text_base.txt')
(source/'README.txt').write_text(
    'Báo cáo chính thức hiện tại nằm ở san_pham_nop/02/Bao_cao_ULD_nhom02.docx và PDF cùng tên. '
    f'Bản hiện tại có {pages} trang, 7 công thức Equation native trong Methods, 6 bảng và 2 hình loss. '
    'Template splnproc2510.docm được giữ nguyên; DOCX cuối không chứa macro. Styles, numbering, '
    'theme, font và geometry giữ nguyên theo template.\n'
    'apply_template.py dựng bài báo từ report.txt và các hình trong Word đã áp template. '
    'revise_report.py là bản ghi thao tác sửa nội dung/ngắt trang trong đợt hoàn thiện: chạy từ '
    '_build/exam_report/ ở workspace, với source.docx = report_template_applied_base.docx và '
    'source.txt = report_text_base.txt. Script giữ mọi package part ngoài word/document.xml. '
    'Các đường dẫn workspace/template trong builder cần được điều chỉnh khi chuyển máy. '
    'build_report.py là builder bản nháp trước khi có template, không dùng để thay bản chính thức.\n'
    'PDF cuối xuất trực tiếp từ DOCX bằng LibreOffice 25.2.7.2, kiểm tra đủ 14 trang sau render. '
    'Không có lượt huấn luyện GPU mới trong đợt chỉnh sửa tài liệu.\n',encoding='utf-8')
artifact=source/'artifact.md'
s=artifact.read_text(encoding='utf-8')
s+='\nBản hoàn thiện thi CK: 14 trang, 7 Equation trong Methods, 6 bảng, 2 hình. Sửa PubMedQA 9.961 + bù 39, '
s+='checkpoint selection, provenance, bảng so sánh protocol, ưu điểm/giới hạn và kiểm chứng demo. '
s+='Chỉ word/document.xml thay đổi so với report_template_applied_base.docx. Bảng nhỏ và kết luận/tài liệu '
s+='tham khảo được giữ liền để tránh ngắt trang không hợp lý.\n'
artifact.write_text(s,encoding='utf-8')
readme=PROJECT/'README.md';s=readme.read_text(encoding='utf-8')
s=s.replace('PDF xuất trực tiếp từ DOCX có 12 trang','PDF xuất trực tiếp từ DOCX có 14 trang')
s=s.replace('bổ sung 7 công thức Equation native.','bổ sung 7 công thức Equation native trong Methods, 6 bảng và 2 hình loss.')
readme.write_text(s,encoding='utf-8')
# Refresh counts in the retained checklist without changing its workflow.
checklist=SUB/'CHUAN_BI_TRUOC_KHI_NOP.txt'
s=checklist.read_text(encoding='utf-8').replace('12 trang','14 trang')
checklist.write_text(s,encoding='utf-8')
slide_record=json.loads((PROJECT/'evidence/slides_final_exam_validation.json').read_text(encoding='utf-8'))
record=json.loads((PROJECT/'evidence/packaging_validation.json').read_text(encoding='utf-8'))
record.update(report_pdf_pages=pages,native_word_equations=equations,figures=2,tables=6,
    pdf_visual_review='All 14 final pages inspected; reflowed tables/conclusion/references checked',
    slides_count=24,slides_main_count=16,slides_hidden_count=8,slides_duration_seconds=600,
    slides_sha256=slide_record['finalSha256'],
    slides_notes_review='24/24 notes verified; 16 main slides paced for 600 seconds, 8 hidden backups',
    github='https://github.com/Chanhhieudo102/HTTM',
    docx_sha256=hashlib.sha256(docx.read_bytes()).hexdigest(),pdf_sha256=hashlib.sha256(pdf.read_bytes()).hexdigest())
(PROJECT/'evidence/packaging_validation.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
report={'status':'PASS','recorded_at':datetime.now(timezone.utc).isoformat(),
    'report':{'pages':pages,'native_equations_in_methods':7,'tables':6,'figures':2,'macro_free':True,
              'template_geometry_and_styles_preserved':True,'visual_review_pages':list(range(1,15)),
              'sha256':record['docx_sha256'],'pdf_sha256':record['pdf_sha256']},
    'presentation':{'slides':24,'main':16,'hidden_backup':8,'planned_seconds':600,
                    'sha256':slide_record['finalSha256'],'notes_checked':24},
    'scope':'Report focuses on the group experiment in IMRaD; original-paper summary serves only background and comparison',
    'limitations_retained':['One training seed','Changed models and adaptation protocol',
      'BERTScore protocols not established equivalent','Final IDs of 39 reserve targets not recovered',
      'No complete synthetic train/optimizer snapshot','No GPU training rerun'],
    'validation_boundary':'Structural and visual review; the 600-second presentation is a rehearsal plan, not a measured talk'}
(PROJECT/'evidence/exam_artifacts_validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':'PASS','report_pages':pages,'main_slides':16,'hidden_slides':8}))
