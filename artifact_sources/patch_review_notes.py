from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
import json,re

root=Path(__file__).resolve().parents[1]
builder=(root/'_build/review_slides.mjs').read_text(encoding='utf-8')
cue_source=builder.split('const cues=')[1].split('\n];')[0]+'\n]'
# The cue array is JSON-compatible after converting JS single quoted strings.
strings=re.findall(r"'((?:[^'\\]|\\.)*)'",cue_source)
cues=[]
for row in re.findall(r'\[(.*?)\](?:,|\s*$)',cue_source,re.S):
    vals=re.findall(r"'((?:[^'\\]|\\.)*)'",row)
    if vals:cues.append(vals)
assert len(cues)==15,len(cues)
src=ZipFile(root/'san_pham_nop/02/Slides_ULD_nhom02.pptx')
parts={n:src.read(n) for n in src.namelist()}
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','p':'http://schemas.openxmlformats.org/presentationml/2006/main'}
A='{'+ns['a']+'}'
r=E.fromstring(parts['ppt/slides/slide2.xml'])
shape=next(s for s in r.findall('.//p:sp',ns) if s.find('p:nvSpPr/p:cNvPr',ns).get('name')=='KLBody2')
replacements={
'tỷ lệ trùng lặp từ vựng giữa các họ LLM phổ biến chỉ đạt ~23%–31%, nên chỉ số v trong tổng không cùng ý nghĩa token.':'ví dụ Llama-2/Mistral với Pythia, OPT và Bloomz trùng khoảng 23%–31%; cùng ID chưa chắc cùng token.',
'2. Vi phạm liên tục tuyệt đối (':'2. Điều kiện để KL hữu hạn (',
'nếu đệm 0 vào phân phối ngắn hơn để ép cùng chiều, thương số q_T(v) / p_S(v) trong hàm log trở nên vô nghĩa.':'nếu q_T(v) > 0 nhưng p_S(v) = 0, KL(q_T || p_S) là vô hạn. Đệm 0 không tạo ánh xạ ngữ nghĩa giữa token.'}
for old,new in replacements.items():
    matched=0
    for t in shape.findall('.//a:t',ns):
        if old in (t.text or ''):t.text=t.text.replace(old,new);matched+=1
    assert matched==1,(old,matched)
parts['ppt/slides/slide2.xml']=E.tostring(r,encoding='UTF-8',xml_declaration=True,standalone=True)
for i,cue in enumerate(cues,1):
    name=f'ppt/notesSlides/notesSlide{i}.xml';r=E.fromstring(parts[name])
    shape=next(s for s in r.findall('.//p:sp',ns) if (s.find('p:nvSpPr/p:nvPr/p:ph',ns) is not None and s.find('p:nvSpPr/p:nvPr/p:ph',ns).get('type')=='body'))
    tx=shape.find('p:txBody',ns)
    for p in tx.findall('a:p',ns):tx.remove(p)
    source=['Boizard et al., TMLR 2025: https://arxiv.org/abs/2402.12030v3, Sections 3–5.'] if i<=5 else ['Notebook nhóm: notebooks/experiment_with_outputs.ipynb; ckp_uld/; báo cáo nhóm 02 theo LNCS.']
    if i==14:source.append('Bài gốc, Bảng 2: LLama/OPT-350m, QED 48,64 và 49,06.')
    def paragraph(text=None,heading=False,bullet=False):
        p=E.SubElement(tx,A+'p');pr=E.SubElement(p,A+'pPr')
        if bullet:
            pr.set('marL','228600');pr.set('indent','-114300');E.SubElement(pr,A+'buChar').set('char','•')
        else:E.SubElement(pr,A+'buNone')
        if text is not None:
            run=E.SubElement(p,A+'r');rp=E.SubElement(run,A+'rPr');rp.set('lang','vi-VN');rp.set('sz','1200')
            if heading:rp.set('b','1')
            E.SubElement(rp,A+'latin').set('typeface','Calibri');E.SubElement(run,A+'t').text=text
        return p
    paragraph('Notes',heading=True)
    for text in cue:paragraph(text,bullet=True)
    paragraph();paragraph();paragraph('Sources',heading=True)
    for text in source:paragraph(text,bullet=True)
    parts[name]=E.tostring(r,encoding='UTF-8',xml_declaration=True,standalone=True)
dest=root/'_build/slide_review/candidate_v2.pptx'
with ZipFile(dest,'w',ZIP_DEFLATED) as z:
    for name,data in parts.items():z.writestr(name,data)
print('Patched 15 native notes bodies and KL wording, preserving all other parts.')
