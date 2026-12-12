from pathlib import Path
from copy import deepcopy
import zipfile,hashlib,json,re
from lxml import etree as E

ROOT=Path(__file__).resolve().parents[2]
TMP=ROOT/'_build/template'
REF=Path('D:/Downloads/splnproc2510.docm')
OUT=TMP/'Bao_cao_ULD_nhom02.docx'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
P='http://schemas.openxmlformats.org/package/2006/relationships'
CT='http://schemas.openxmlformats.org/package/2006/content-types'
ns={'w':W,'r':R}
def tag(n):return '{'+W+'}'+n
z=zipfile.ZipFile(REF);parts={n:z.read(n) for n in z.namelist() if not n.endswith('/')}
doc=E.fromstring(parts['word/document.xml']);body=doc.find('w:body',ns)
samples=body.findall('w:p',ns);sect=deepcopy(body.find('w:sectPr',ns))
styles=E.fromstring(parts['word/styles.xml'])
inventory={n:{'bytes':len(v),'sha256':hashlib.sha256(v).hexdigest()} for n,v in parts.items()}
(TMP/'package_inventory.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
(TMP/'artifact.md').write_text('''# Hợp đồng áp dụng template
Reference: D:/Downloads/splnproc2510.docm
SHA-256: 257ec3d1c458f8b8c7438edb35ff3ace39d62bece9aad3009f272782902005bb
Một section A4 11906 × 16838 twips. Lề trên/dưới 2948, trái/phải 2494; khối chữ 6918 × 10942 twips. Header 2381, footer 2324. Trang đầu riêng, header chẵn/lẻ theo settings gốc. Page count sẽ xác minh sau render.
Normal: Times New Roman 10pt, justified, ít nhất 12pt dòng, thụt đầu 227 twips, sau 0. p1a bỏ thụt đầu. Title papertitle 14pt bold centered, dòng ít nhất 18pt, sau 24pt. Author 10pt centered; address 9pt centered. Abstract 9pt, dòng ít nhất11pt, trái/phải567twips; Keywords kế thừa. Heading1 12pt bold, trước18/sau12pt; Heading2 10pt bold trước18/sau8pt. Figure/table caption9pt. Equation style giữ tab giữa/phải. Referenceitem9pt. Chỉ dùng hai cấp heading.
Slots: word/document.xml body p[0] title; p[1] authors; p[2] metadata nhóm thay địa chỉ minh họa; p[3] địa chỉ giả thứ hai bỏ; p[4] abstract thay bằng tóm tắt ngắn; p[5] keywords. Nội dung mẫu heading/body/table/equation/image/caption/reference được clone theo style và thay bằng báo cáo. Toàn bộ sample prose, ORCID giả và khai báo tài trợ/competing interests ví dụ được bỏ, không phải thông tin tác giả.
Tables: clone tblPr, cell properties và kiểu đường ngang đen của bảng gốc; fixed width6889twips, không nền màu. Thêm cột theo dữ liệu. Hình loss inline rộng tối đa12.2cm, caption bên dưới; tablecaption bên trên. Body liên tục, bỏ các page break từng trang bản cũ.
Headers: giữ PAGE field và paragraph formatting, thay tên tác giả rút gọn và tên báo cáo. Footer, style, theme, numbering, fontTable, footnote/endnotes, customXml giữ nguyên bytes. Settings chỉ thêm updateFields=true. Không có control/comment cần điền trong body. Inventory từng part tại package_inventory.json.
DOCM->DOCX: chỉ trong bản sao, bỏ VBA/customUI và relationships liên quan, đổi main content type thành DOCX. Không chạy macro; giữ nguyên file tham chiếu. chart minh họa không còn trong body; part không sử dụng giữ nguyên để tránh sửa ngoài phạm vi. Tất cả part preserve-only phải byte-identical.
Fidelity: kiểm tra sectPr và styles nguyên bản; không placeholder; không macro trong DOCX; không quan hệ lỗi; render reference và final nếu có renderer; kiểm tra mọi trang và tổng12–15 trang. Nếu thiếu renderer thì phải ghi rõ chưa xác minh.
''',encoding='utf-8')

def replace(p,text):
    ts=p.findall('.//w:t',ns)
    if not ts:
        r=E.SubElement(p,tag('r'));ts=[E.SubElement(r,tag('t'))]
    ts[0].text=text
    ts[0].set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    for t in ts[1:]:t.text=''
    return p

def para(text,style='Normal',sample=None,no_number=False):
    p=deepcopy(samples[sample]) if sample is not None else E.Element(tag('p'))
    if sample is not None:return replace(p,text)
    pr=E.SubElement(p,tag('pPr'));E.SubElement(pr,tag('pStyle')).set(tag('val'),style)
    if no_number:
        num=E.SubElement(pr,tag('numPr'));E.SubElement(num,tag('numId')).set(tag('val'),'0')
    r=E.SubElement(p,tag('r'));E.SubElement(r,tag('t')).text=text
    return p

# Reuse section and source components, replacing the sample article content.
for child in list(body):body.remove(child)
body.append(para('Tái lập một phần Universal Logit Distillation trong điều kiện giới hạn tài nguyên',sample=0))
body.append(para('Đỗ Chánh Hiếu (102220016), Nguyễn Hữu Tâm (102220040)',sample=1))
body.append(para('Nhóm 02 — Học phần Các hệ thống thông minh',sample=2))
for r in body[-1].findall('w:r',ns):
    for a in r.findall('w:rPr/w:vertAlign',ns):a.getparent().remove(a)
summary='Chúng tôi tái lập một phần Universal Logit Distillation (ULD) bằng hai nhánh GPT-2 Medium học cùng đáp án từ Qwen2.5-3B-Instruct: CE only và CE + ULD. Teacher dùng QLoRA 4-bit, student dùng LoRA. Lượt chạy Kaggle sử dụng hai GPU Tesla T4, seed 42, với 7.031 đáp án QED và 10.000 đáp án PubMedQA. Trên 1.355 câu QED, ULD đạt 55,56 Token F1 so với 54,38 của CE, chênh lệch +1,181 điểm và bootstrap 95% [0,521; 1,857]. Theo cách trình bày đánh giá mới, trên 500 câu PubMedQA, CE và ULD đạt lần lượt 23,790 và 24,051 ROUGE-L F1 × 100, chênh lệch +0,261 điểm và khoảng [−0,045; 0,563]. Khoảng này chứa 0, nên chưa đủ bằng chứng về mức cải thiện ROUGE-L trung bình. Chi phí vòng lặp tối ưu tăng khoảng 2,4 lần. Kết quả hỗ trợ lợi ích ULD trên QED trong cấu hình đã đo; PubMedQA chưa cho kết luận rõ theo ROUGE-L. Một seed chưa đo được biến thiên huấn luyện. Đây là tái lập một phần với thiết lập khác bài gốc. Các điểm và khoảng ước lượng được tính lại từ dự đoán đã lưu; checkpoint, đáp án sinh và quá trình huấn luyện giữ nguyên.'
p=deepcopy(samples[4]);ts=p.findall('.//w:t',ns);ts[0].text='Tóm tắt. ';ts[1].text=summary;body.append(p)
p=deepcopy(samples[5]);ts=p.findall('.//w:t',ns);ts[0].text='Từ khóa:';ts[1].text=' ULD, chưng cất tri thức, khác tokenizer, QED, PubMedQA.'
for t in ts[2:]:t.text=''
body.append(p)
source=(ROOT/'_build/report.txt').read_text(encoding='utf-8')
lines=source[source.index('# 1. Introduction'):].replace('\n===\n','\n').splitlines()
rels=E.fromstring(parts['word/_rels/document.xml.rels'])
old=zipfile.ZipFile(ROOT/'san_pham_nop/02/Bao_cao_ULD_nhom02.docx')
olddoc=E.fromstring(old.read('word/document.xml'))
oldpics=olddoc.xpath('//w:drawing/ancestor::w:p[1]',namespaces=ns)
oldrels=E.fromstring(old.read('word/_rels/document.xml.rels'))
picmap={x.get('Id'):x.get('Target') for x in oldrels}
piccount=0;tablecount=0;first=True;inrefs=False
template_table=E.fromstring(parts['word/document.xml']).find('w:body/w:tbl',ns)
def table(rows):
    count=len(rows[0]); widths=[6889//count]*count;widths[-1]=6889-sum(widths[:-1])
    if count==3:widths=[3300,1750,1839]
    if count==4:widths=[1700,1600,1700,1889]
    if count==5:widths=[850,1550,1550,1300,1639]
    if tablecount==5:widths=[2600,1429,1430,1430]
    tbl=E.Element(tag('tbl'));tbl.append(deepcopy(template_table.find('w:tblPr',ns)))
    grid=E.SubElement(tbl,tag('tblGrid'))
    for width in widths:E.SubElement(grid,tag('gridCol')).set(tag('w'),str(width))
    for i,row in enumerate(rows):
        tr=E.SubElement(tbl,tag('tr'));trPr=E.SubElement(tr,tag('trPr'));E.SubElement(trPr,tag('cantSplit'))
        if i==0:E.SubElement(trPr,tag('tblHeader'))
        for width,text in zip(widths,row):
            tc=E.SubElement(tr,tag('tc'));pr=E.SubElement(tc,tag('tcPr'))
            tw=E.SubElement(pr,tag('tcW'));tw.set(tag('w'),str(width));tw.set(tag('type'),'dxa')
            if i==0 or i==len(rows)-1:
                b=E.SubElement(pr,tag('tcBorders'))
                for side,size in ([('top','12'),('bottom','6')] if i==0 else [('bottom','12')]):
                    el=E.SubElement(b,tag(side));el.set(tag('val'),'single');el.set(tag('sz'),size);el.set(tag('color'),'000000')
            p=para(text,'p1a');ppr=p.find('w:pPr',ns);jc=E.SubElement(ppr,tag('jc'));jc.set(tag('val'),'left')
            rpr=E.Element(tag('rPr'));p.find('w:r',ns).insert(0,rpr);E.SubElement(rpr,tag('sz')).set(tag('val'),'18')
            tc.append(p)
    return tbl

M='http://schemas.openxmlformats.org/officeDocument/2006/math'
def mathrun(text):
    r=E.Element('{'+M+'}r');E.SubElement(r,'{'+M+'}t').text=text;return r
def expr(*items):
    e=E.Element('{'+M+'}e')
    for item in items:e.append(mathrun(item) if isinstance(item,str) else item)
    return e
def sub(base,index):
    e=E.Element('{'+M+'}sSub');e.append(expr(base));d=E.SubElement(e,'{'+M+'}sub');d.append(mathrun(index));return e
def frac(a,b):
    e=E.Element('{'+M+'}f')
    for name,val in [('num',a),('den',b)]:E.SubElement(e,'{'+M+'}'+name).append(mathrun(val))
    return e
def summation(lower,upper,*items):
    e=E.Element('{'+M+'}nary');pr=E.SubElement(e,'{'+M+'}naryPr');E.SubElement(pr,'{'+M+'}chr').set('{'+M+'}val','∑')
    for name,val in [('sub',lower),('sup',upper)]:E.SubElement(e,'{'+M+'}'+name).append(mathrun(val))
    e.append(expr(*items));return e
def absolute(*items):
    d=E.Element('{'+M+'}d');pr=E.SubElement(d,'{'+M+'}dPr')
    for name in ['begChr','endChr']:E.SubElement(pr,'{'+M+'}'+name).set('{'+M+'}val','|')
    d.append(expr(*items));return d
forms=[
 [sub('p','t'),' = softmax(',sub('z','S,t'),'),  ',sub('q','t'),' = softmax(',sub('z','T,t'),')'],
 ['V = max(',sub('V','S'),', ',sub('V','T'),'),  m = min(',sub('n','S'),', ',sub('n','T'),')'],
 [sub('d','t'),' = ',summation('r=1','V',absolute(sub('p','sorted,t,r'),' − ',sub('q','sorted,t,r')))],
 [sub('L','rank'),' = ',frac('1','m'),summation('t=1','m',sub('d','t'))],
 [sub('L','CE'),' = −',frac('1','nS+1'),summation('t=1','nS+1','log ',sub('p','t'),'(',sub('y','t'),')')],
 [sub('L','student'),' = ',sub('L','CE'),' + 0,5 ',sub('L','rank')],
 ['Δ = ',frac('1','N'),summation('i=1','N','[',sub('score','ULD,i'),' − ',sub('score','CE,i'),']')]
]
def equation(number):
    p=para('','equation');r=p.find('w:r',ns)
    for child in list(r):r.remove(child)
    E.SubElement(r,tag('tab'))
    math=E.SubElement(p,'{'+M+'}oMath')
    for item in forms[number-1]:math.append(mathrun(item) if isinstance(item,str) else item)
    r=E.SubElement(p,tag('r'));E.SubElement(r,tag('tab'));E.SubElement(r,tag('t')).text=f'({number})'
    return p

caps=['Điểm test của teacher và hai nhánh student.','Chênh lệch trước làm tròn và bootstrap 95% theo cặp.','Thời gian vòng lặp tối ưu và toàn pipeline.','Ví dụ đúng và sai trên QED.','Đối chiếu QED với Bảng 2 bài gốc trong các thiết lập khác nhau.','Các điều kiện thay đổi so với bài gốc và phạm vi đối chiếu.']
i=0
while i<len(lines):
    line=lines[i].strip();i+=1
    if not line:continue
    if line.startswith('# '):
        text=line[2:];level='heading2' if re.match(r'\d+\.\d+',text) else 'heading1'
        if text.startswith('Tài liệu'):inrefs=True
        body.append(para(text,level,no_number=True));first=True
    elif line.startswith('|'):
        rows=[line[1:].split('|')]
        while i<len(lines) and lines[i].startswith('|'):rows.append(lines[i][1:].split('|'));i+=1
        body.append(para(f'Bảng {tablecount+1}. '+caps[tablecount],'tablecaption'));tablecount+=1
        body.append(table(rows));first=True
    elif line.startswith('%'):
        p=deepcopy(oldpics[piccount]);piccount+=1
        pr=p.find('w:pPr',ns)
        if pr is None:pr=E.Element(tag('pPr'));p.insert(0,pr)
        for x in list(pr):pr.remove(x)
        E.SubElement(pr,tag('pStyle')).set(tag('val'),'image')
        E.SubElement(pr,tag('keepNext'))
        blip=p.find('.//{http://schemas.openxmlformats.org/drawingml/2006/main}blip')
        rid=blip.get('{'+R+'}embed');target=picmap[rid];newrid=f'rIdULDImage{piccount}'
        name=f'media/uld_loss_{piccount}.png';parts['word/'+name]=old.read('word/'+target)
        blip.set('{'+R+'}embed',newrid)
        rel=E.SubElement(rels,'{'+P+'}Relationship');rel.set('Id',newrid);rel.set('Type',R+'/image');rel.set('Target',name)
        for el in p.iter():
            if el.tag.endswith('}extent') or el.tag.endswith('}ext'):
                if el.get('cx') and el.get('cy'):
                    ratio=int(el.get('cy'))/int(el.get('cx'));el.set('cx','4394200');el.set('cy',str(round(4394200*ratio)))
        body.append(p);first=True
    elif line.startswith('Hình '):body.append(para(line,'figurecaption'));first=True
    elif line.startswith('!'):
        text=re.sub(r'\s+',' ',line[1:]).strip()
        number=int(re.search(r'\((\d+)\)\s*$',text).group(1))
        body.append(equation(number));first=True
    elif inrefs:body.append(para(line,'referenceitem',no_number=True))
    else:
        body.append(para(line,'p1a' if first else 'Normal'));first=False
body.append(sect)
parts['word/document.xml']=E.tostring(doc,xml_declaration=True,encoding='UTF-8',standalone=True)
for name,oldtext,newtext in [('word/header1.xml','F. Author and S. Author','Đ. C. Hiếu và N. H. Tâm'),('word/header2.xml','Contribution Title (shortened if too long) ','Tái lập một phần ULD ' )]:
    r=E.fromstring(parts[name])
    for t in r.findall('.//w:t',ns):
        if t.text==oldtext:t.text=newtext
    parts[name]=E.tostring(r,xml_declaration=True,encoding='UTF-8',standalone=True)
settings=E.fromstring(parts['word/settings.xml']);update=settings.find('w:updateFields',ns)
if update is None:update=E.SubElement(settings,tag('updateFields'))
update.set(tag('val'),'true');parts['word/settings.xml']=E.tostring(settings,xml_declaration=True,encoding='UTF-8',standalone=True)
for el in list(rels):
    if 'vbaProject' in el.get('Type',''):rels.remove(el)
parts['word/_rels/document.xml.rels']=E.tostring(rels,xml_declaration=True,encoding='UTF-8',standalone=True)
rootrels=E.fromstring(parts['_rels/.rels'])
for el in list(rootrels):
    if 'ui/extensibility' in el.get('Type',''):rootrels.remove(el)
parts['_rels/.rels']=E.tostring(rootrels,xml_declaration=True,encoding='UTF-8',standalone=True)
types=E.fromstring(parts['[Content_Types].xml'])
for el in list(types):
    if 'macroEnabled.main+xml' in el.get('ContentType',''):el.set('ContentType','application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml')
    if 'vba' in el.get('PartName','').lower() or el.get('PartName','').startswith('/customUI/'):types.remove(el)
if not any(x.get('Extension')=='png' for x in types):
    el=E.SubElement(types,'{'+CT+'}Default');el.set('Extension','png');el.set('ContentType','image/png')
parts['[Content_Types].xml']=E.tostring(types,xml_declaration=True,encoding='UTF-8',standalone=True)
for name in list(parts):
    if name.startswith('customUI/') or 'vba' in name.lower():del parts[name]
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as dest:
    for name,data in parts.items():dest.writestr(name,data)
for name in ['word/styles.xml','word/numbering.xml','word/fontTable.xml','word/theme/theme1.xml','word/footer1.xml','word/footer2.xml','word/footer3.xml','word/footnotes.xml','word/endnotes.xml','customXml/item1.xml']:
    assert parts[name]==z.read(name),name
assert E.tostring(sect)==E.tostring(E.fromstring(z.read('word/document.xml')).find('w:body/w:sectPr',ns))
assert hashlib.sha256(REF.read_bytes()).hexdigest()=='257ec3d1c458f8b8c7438edb35ff3ace39d62bece9aad3009f272782902005bb'
print(OUT,'paragraphs',len(body.findall('w:p',ns)),'tables',tablecount,'pictures',piccount)
