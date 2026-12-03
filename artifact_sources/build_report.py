import pathlib, re, json, html
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Table, TableStyle, Image, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from PIL import Image as PILImage
import pypdfium2 as pdfium

ROOT=pathlib.Path(__file__).resolve().parents[1]
SUB=ROOT/'san_pham_nop/02'
BUILD=ROOT/'_build'
for name,file in [('TNR','times.ttf'),('TNRB','timesbd.ttf'),('TNRI','timesi.ttf')]:
    pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+file))
pdfmetrics.registerFontFamily('TNR',normal='TNR',bold='TNRB',italic='TNRI',boldItalic='TNRB')
source=(BUILD/'report.txt').read_text(encoding='utf-8')
pages=source.split('\n===\n')
doc=Document()
sec=doc.sections[0]
sec.page_width=Inches(8.5);sec.page_height=Inches(11)
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
for style in ['Normal','Title','Heading 1','Heading 2','Caption']:
    s=doc.styles[style];s.font.name='Times New Roman';s.font.color.rgb=RGBColor(0,0,0)
doc.styles['Normal'].font.size=Pt(12)
doc.styles['Normal'].paragraph_format.line_spacing=1.3
doc.styles['Normal'].paragraph_format.space_after=Pt(6)
doc.styles['Title'].font.size=Pt(18)
doc.styles['Heading 1'].font.size=Pt(14)
doc.styles['Heading 1'].paragraph_format.space_before=Pt(8)
doc.styles['Heading 1'].paragraph_format.space_after=Pt(6)
doc.styles['Caption'].font.size=Pt(10)
footer=sec.footer.paragraphs[0];footer.alignment=1
footer.add_run('Nhóm 02 — ')
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
doc.core_properties.author='Đỗ Chánh Hiếu; Nguyễn Hữu Tâm'
doc.core_properties.title='Tái lập một phần Universal Logit Distillation'
styles={
    'body':ParagraphStyle('body',fontName='TNR',fontSize=12,leading=15.6,spaceAfter=6),
    'heading':ParagraphStyle('heading',fontName='TNRB',fontSize=14,leading=16,spaceBefore=8,spaceAfter=6),
    'title':ParagraphStyle('title',fontName='TNRB',fontSize=18,leading=20,spaceAfter=12),
    'equation':ParagraphStyle('equation',fontName='TNR',fontSize=10.5,leading=13,spaceAfter=8),
    'table':ParagraphStyle('table',fontName='TNR',fontSize=10,leading=12),
    'caption':ParagraphStyle('caption',fontName='TNRI',fontSize=10,leading=12,spaceAfter=6),
}
def parse_page(page):
    lines=page.strip().splitlines();blocks=[];i=0
    while i<len(lines):
        line=lines[i]
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                rows.append(lines[i][1:].split('|'));i+=1
            blocks.append(('table',rows));continue
        kind='body'
        if line.startswith('@'):kind='title';line=line[1:]
        elif line.startswith('# '):kind='heading';line=line[2:]
        elif line.startswith('!'):kind='equation';line=line[1:]
        elif line.startswith('%'):kind='image';line=line[1:]
        elif line.startswith('Hình '):kind='caption'
        blocks.append((kind,line));i+=1
    return blocks

pdf=canvas.Canvas(str(SUB/'Bao_cao_ULD_nhom02.pdf'),pagesize=(612,792))
measure=[]
for index,page in enumerate(pages):
    if index:doc.add_page_break()
    styles['body'].leading=13.2 if index==7 else 15.6
    blocks=parse_page(page);flow=[]
    for kind,value in blocks:
        if kind=='image':
            img=BUILD/value
            width,height=PILImage.open(img).size
            flow.append(Image(str(img),width=468,height=468*height/width))
            doc.add_picture(str(img),width=Inches(6.5))
        elif kind=='table':
            count=len(value[0]);widths=[468/count]*count
            if count==4:widths=[110,110,110,138]
            if count==5:widths=[62,105,105,90,106]
            tab=Table([[Paragraph(html.escape(c),styles['table']) for c in row] for row in value],colWidths=widths)
            tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#e8edf3')),('GRID',(0,0),(-1,-1),.4,HexColor('#c7ccd1')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
            flow.extend([tab,Spacer(1,8)])
            t=doc.add_table(rows=0,cols=count);t.style='Table Grid'
            for row in value:
                cells=t.add_row().cells
                for c,v in zip(cells,row):
                    c.text=v
                    for p in c.paragraphs:
                        p.paragraph_format.space_after=Pt(3)
                        p.paragraph_format.line_spacing=1
                        for r in p.runs:r.font.size=Pt(10)
            for r in t.rows[0].cells:
                for p in r.paragraphs:
                    for run in p.runs:run.bold=True
            h=t.rows[0]._tr.get_or_add_trPr();repeat=OxmlElement('w:tblHeader');h.append(repeat)
            doc.add_paragraph().paragraph_format.space_after=Pt(0)
        else:
            flow.append(Paragraph(html.escape(value),styles[kind]))
            p=doc.add_paragraph(value,style={'title':'Title','heading':'Heading 1','caption':'Caption'}.get(kind,'Normal'))
            if index==7:p.paragraph_format.line_spacing=1.1
            if kind=='equation':
                for r in p.runs:r.font.size=Pt(10.5)
    y=720;total=0
    for item in flow:
        w,h=item.wrap(468,10000)
        before=getattr(item,'spaceBefore',0);after=getattr(item,'spaceAfter',0)
        y-=before+h;item.drawOn(pdf,72,y);y-=after;total+=before+h+after
    measure.append({'page':index+1,'height':round(total,1),'limit':648,'remaining':round(y-72,1)})
    pdf.setFont('TNR',9);pdf.drawCentredString(306,40,f'Nhóm 02 — {index+1}')
    pdf.showPage()
pdf.save();doc.save(SUB/'Bao_cao_ULD_nhom02.docx')
(BUILD/'report_layout.json').write_text(json.dumps(measure,indent=2))
print(json.dumps(measure,indent=2))
pdfdoc=pdfium.PdfDocument(SUB/'Bao_cao_ULD_nhom02.pdf')
imgs=[]
for i in range(len(pdfdoc)):
    im=pdfdoc[i].render(scale=1.35).to_pil();im.save(BUILD/f'report_page_{i+1}.png')
    thumb=im.copy();thumb.thumbnail((306,396));imgs.append(thumb)
sheet=PILImage.new('RGB',(4*326,3*426),'#cbd0d7')
for i,im in enumerate(imgs):sheet.paste(im,((i%4)*326+10,(i//4)*426+10))
sheet.save(BUILD/'report_contact.png')
print('PDF pages:',len(pdfdoc),'DOCX explicit pages:',len(pages))
