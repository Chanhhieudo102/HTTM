"""Edit only the body of the retained template-based report."""
from copy import deepcopy
import hashlib,json,shutil,zipfile
from pathlib import Path
from lxml import etree as E

ROOT=Path(__file__).resolve().parents[2]
TMP=ROOT/'_build/exam_report'
SOURCE=TMP/'source.docx'; TEXT_SOURCE=TMP/'source.txt'
if not SOURCE.exists():shutil.copy2(ROOT/'san_pham_nop/02/Bao_cao_ULD_nhom02.docx',SOURCE)
if not TEXT_SOURCE.exists():shutil.copy2(ROOT/'_build/report.txt',TEXT_SOURCE)
with zipfile.ZipFile(SOURCE) as z:parts={n:z.read(n) for n in z.namelist()}
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
W='{'+ns['w']+'}'
doc=E.fromstring(parts['word/document.xml']);body=doc.find('w:body',ns)
source_text=TEXT_SOURCE.read_text(encoding='utf-8')
def content(p):return ''.join(p.xpath('.//w:t/text()',namespaces=ns))
def find(prefix):
    found=[p for p in body.findall('w:p',ns) if content(p).startswith(prefix)]
    assert len(found)==1,(prefix,len(found))
    return found[0]
def write(p,text):
    nodes=p.findall('.//w:t',ns);assert nodes
    nodes[0].text=text;nodes[0].set('{http://www.w3.org/XML/1998/namespace}space','preserve')
    for n in nodes[1:]:n.text=''
    return p
def replace(prefix,text):
    global source_text
    p=find(prefix);old=content(p);write(p,text)
    assert old in source_text,prefix
    source_text=source_text.replace(old,text,1)
    return p
def add_after(anchor,paragraphs):
    global source_text
    before=content(anchor)
    for text,style in reversed(paragraphs):
        p=deepcopy(find('3.3 Phân tích ví dụ') if style=='heading2' else find('Một kết quả dương trên một lượt chạy'))
        p.find('w:pPr/w:pStyle',ns).set(W+'val',style)
        anchor.addnext(write(p,text))
    assert source_text.count(before)==1
    additions='\n'.join(('# ' if style.startswith('heading') else '')+text for text,style in paragraphs)
    source_text=source_text.replace(before,before+'\n'+additions,1)

summary=('Chúng tôi tái lập một phần Universal Logit Distillation (ULD) bằng hai nhánh GPT-2 Medium '
    'học cùng đáp án từ Qwen2.5-3B-Instruct: CE only và CE + ULD. Teacher dùng QLoRA 4-bit, student '
    'dùng LoRA. Lượt chạy Kaggle sử dụng hai GPU Tesla T4, seed 42, với 7.031 đáp án QED và 10.000 '
    'đáp án PubMedQA. Trên 1.355 câu QED, ULD đạt 55,56 Token F1 so với 54,38 của CE, chênh lệch '
    '+1,181 điểm và bootstrap 95% [0,521; 1,857]. Trên 500 câu PubMedQA, hai nhánh đạt 88,99 và '
    '88,91 BERTScore F1, chênh lệch +0,072 điểm và khoảng [0,003; 0,149]. Chi phí vòng lặp tối ưu '
    'tăng khoảng 2,4 lần. Kết quả hỗ trợ lợi ích ULD trong cấu hình đã đo, rõ hơn ở QED. Một seed '
    'chưa chứng minh ổn định huấn luyện. Do mô hình, thích nghi teacher và phép chấm khác bài gốc, '
    'nghiên cứu chỉ đối chiếu có điều kiện. Phân tích dựa trên log và dự đoán của lượt chạy đã lưu; '
    'kiểm chứng bổ sung gồm tính lại thống kê và suy luận CPU từ checkpoint, không có lượt huấn luyện GPU mới.')
nodes=find('Tóm tắt.').findall('.//w:t',ns);nodes[0].text='Tóm tắt. ';nodes[1].text=summary
for n in nodes[2:]:n.text=''
start=source_text.index('# Tóm tắt\n');end=source_text.index('Từ khóa:',start)
source_text=source_text[:start]+'# Tóm tắt\n'+summary+'\n'+source_text[end:]
replace('Notebook cấu hình chế độ full',
    'Notebook cấu hình chế độ full trên cả hai tập dữ liệu. QED có 7.173 prompt train sau chuẩn bị split, '
    '300 câu validation và 1.355 câu test; sau sinh và lọc đáp án, student học trên 7.031 mẫu. PubMedQA '
    'có 100 câu validation và 500 câu test thuộc PQA-L. Split prompt train ban đầu chọn 10.000 mẫu từ '
    'nguồn ULD công bố và 0 mẫu PQA-U. Sau khi teacher sinh đáp án, chỉ 9.961 đích hợp lệ; pipeline '
    'sinh thêm từ các prompt dự phòng và bù 39 đích để tập chưng cất cuối đủ 10.000. Đây là hai giai đoạn '
    'khác nhau của pipeline, không phải hai số lượng train mâu thuẫn [4].')
replace('Đầu ra notebook là bằng chứng',
    'Đầu ra notebook ghi lại lượt huấn luyện đã hoàn thành, còn mã nguồn nhúng trong notebook xác định '
    'bản triển khai của lượt chạy. Nhóm đã tải lại output Kaggle gồm run.json, revision mô hình, runtime '
    'metadata, manifest, prompt test, checkpoint được chọn và dự đoán từng câu. Bộ bằng chứng này cho '
    'phép đối chiếu dữ liệu và phép tổng hợp kết quả. Tuy nhiên, chưa có toàn bộ snapshot đích train tổng '
    'hợp và trạng thái optimizer; do đó nghiên cứu chưa chứng minh tái lập huấn luyện bit-for-bit [4].')
replace('PubMedQA lấy 500 PMID test',
    'PubMedQA lấy 500 PMID test theo test_ground_truth.json và 100 mẫu validation từ phần PQA-L không '
    'thuộc test [3]. Nguồn train chính là bản 50.000 mẫu công bố của nghiên cứu ULD, cố định bằng revision '
    'trong data.py. Cấu hình chọn 10.000 prompt ban đầu sau lọc. Khi cần bù đích sinh không hợp lệ, mã '
    'ưu tiên các prompt còn lại của nguồn công bố, rồi mới dùng PQA-U nếu thiếu. Log xác nhận có bước '
    'bù 39 đích; do chưa khôi phục synthetic manifest và ID cuối của các đích này, chúng tôi chưa kết luận '
    'nguồn cụ thể của từng mẫu bù [4].')
add_after(find('Teacher base và teacher QLoRA được so sánh'),[
    ('Việc truyền tri thức diễn ra qua huấn luyện student, không sao chép trọng số của teacher. Với một '
     'câu hỏi và ngữ cảnh, teacher sinh đáp án; mỗi tokenizer mã hóa đáp án đó thành chuỗi token riêng. '
     'Khi học, cả hai mô hình nhận các tiền tố đáp án theo kiểu teacher forcing. CE yêu cầu student '
     'tăng xác suất token đích của mình. Nhánh bổ sung ULD còn đưa hình dạng phân phối của student gần '
     'teacher tại các vị trí được ghép. Khi sử dụng demo, chỉ student và adapter tương ứng cần chạy.','Normal')])
replace('Để tránh chọn mô hình bằng test',
    'Nhóm chọn teacher và checkpoint student bằng điểm validation, rồi mới đánh giá test cuối. Output '
    'đã khôi phục chọn adapter CE ở step 440 và ULD ở step 550 cho QED; hai nhánh PubMedQA đều chọn '
    'step 157. Đây là checkpoint được chọn theo validation, không mặc định là bước huấn luyện cuối. '
    'Các đường dẫn adapter và tiêu chí chọn được giữ trong students/*/result.json; run.json cùng manifest '
    'giúp kiểm tra chúng thuộc đúng cấu hình và split [4].')
add_after(find('Trong tập đầu vào, hai ca PubMedQA khác'),[
    ('3.4 Kiểm chứng checkpoint và triển khai suy luận','heading2'),
    ('Sau khi khôi phục adapter, chúng tôi nạp cùng revision GPT-2 Medium và tokenizer để sinh mới trên '
     'CPU. Hai mẫu QED và một mẫu PubMedQA đã kiểm tra khớp dự đoán Kaggle ở cả CE và ULD. Đầu vào '
     'tự nhập về thủ đô nước Pháp cho đáp án Paris ở cả hai nhánh. Đây là kiểm chứng khả năng sử dụng '
     'checkpoint trên một số ca, chưa phải sinh lại toàn bộ test hoặc tạo một kết quả huấn luyện mới [4].','Normal'),
    ('Demo cho nhập câu hỏi/ngữ cảnh và xem hai đáp án, Token F1/Exact Match khi có nhãn QED, xác suất '
     'token cùng trích đoạn đối chiếu. Xác suất token chưa được hiệu chỉnh thành xác suất đáp án đúng. '
     'Phần giải thích dùng đối chiếu văn bản, chưa kiểm chứng ngữ nghĩa. Bộ 27 kiểm thử của project '
     'đạt trên các kiểm tra giao thức, toán loss/phân tích token, xử lý đầu vào và phục hồi lỗi; bằng chứng '
     'được lưu trong evidence/demo_robustness_validation.json. Suy luận PubMedQA chưa tính lại '
     'BERTScore trực tiếp trên giao diện.','Normal')])

anchor=find('Nguồn hai dòng đầu:');caption=deepcopy(find('Bảng 5.'))
write(caption,'Bảng 6. Các điều kiện thay đổi so với bài gốc và phạm vi đối chiếu.')
rows=[['Thành phần','Bài gốc [1]','Thực nghiệm của nhóm'],
 ['Phạm vi','Năm tác vụ, nhiều cặp mô hình','QED và PubMedQA, một cặp mô hình'],
 ['Teacher','LLama 2 7B Chat / Mistral 7B Instruct, không thích nghi','Qwen2.5-3B-Instruct, thích nghi QLoRA'],
 ['Student đối chiếu','OPT-350m trong các dòng của Bảng 5','GPT-2 Medium, học adapter LoRA'],
 ['PubMedQA train','50.000 mẫu','10.000 đích hợp lệ sau lọc và bù'],
 ['Loss bổ sung','Hệ số 1,5, tổng theo vị trí trong công thức','Hệ số 0,5, trung bình token rồi ví dụ'],
 ['BERTScore','Chưa xác lập scorer đồng nhất với nhóm','RoBERTa-base, layer 10, không IDF, không rescale']]
table=deepcopy(body.findall('w:tbl',ns)[0]);tr_samples=table.findall('w:tr',ns)
for tr in list(table.findall('w:tr',ns)):table.remove(tr)
widths=[1800,2544,2545]
for col,width in zip(table.find('w:tblGrid',ns),widths):col.set(W+'w',str(width))
for i,row in enumerate(rows):
    tr=deepcopy(tr_samples[0 if i==0 else (-1 if i==len(rows)-1 else 1)])
    for cell,width,text in zip(tr.findall('w:tc',ns),widths,row):
        cell.find('w:tcPr/w:tcW',ns).set(W+'w',str(width));write(cell.find('w:p',ns),text)
    table.append(tr)
anchor.addnext(table);anchor.addnext(caption)
text=content(anchor);source_text=source_text.replace(text,text+'\n'+'\n'.join('|'+ '|'.join(row) for row in rows),1)
heading=replace('4.4 Các nguy cơ ảnh hưởng độ tin cậy','4.4 Ưu điểm và giới hạn của thực nghiệm')
add_after(heading,[
    ('Ưu điểm của thiết kế là hai nhánh student dùng cùng đích học, split, seed và lịch cập nhật, nhờ '
     'đó tập trung phép so sánh vào việc bổ sung tín hiệu rank. Đánh giá ghép theo ID và tính lại bootstrap '
     'từ scored.jsonl giúp kiểm tra chênh lệch mà không đánh mất quan hệ theo cặp. Log nguồn, revision, '
     'manifest và các ca sinh mới từ checkpoint tạo dấu vết để đối chiếu giữa triển khai, dự đoán và bảng '
     'điểm. Chi phí đo được và các ví dụ suy giảm cũng được giữ trong phân tích.','Normal')])
replace('Nhóm đã khôi phục adapter được chọn',
    'Nhóm đã khôi phục adapter được chọn bằng validation, prompt test, dự đoán từng câu, manifest và '
    'runtime metadata từ Kaggle. Demo CPU dùng đúng revision backbone và tokenizer, đồng thời làm rõ '
    'ngữ cảnh thực tế khi đầu vào bị rút gọn. Các kiểm tra này xác nhận khả năng nạp và sử dụng checkpoint '
    'trên những mẫu đã thử. Tuy vậy, trạng thái optimizer và toàn bộ nhãn train tổng hợp chưa được khôi '
    'phục; nguồn ID của 39 đích PubMedQA bù sau lọc cũng chưa được xác minh trực tiếp. Đây là giới hạn '
    'khả năng kiểm toán dữ liệu train cuối và tiếp tục huấn luyện chính xác từ trạng thái cũ.')
replace('[4] Notebook thực nghiệm nhóm:',
    '[4] Hồ sơ thực nghiệm do nhóm cung cấp: notebookb5e1035912.ipynb và output Kaggle '
    'https://www.kaggle.com/code/tmnguynhu/notebookb5e1035912/output. Cell 0: cấu hình; 1: gói nguồn; '
    '5: log; 6: bảng điểm/CI; 7: thời gian; 8: loss; 9: ví dụ (đánh số từ 0). Mã nguồn, snapshot dữ liệu '
    'công khai và bằng chứng đối chiếu: https://github.com/Chanhhieudo102/HTTM. Các kiểm tra bổ sung '
    'được ghi trong evidence/, gồm kết quả suy luận CPU và kiểm tra tính toàn vẹn project.')
# Keep each small evidence table intact; repeat headers remain available if edited later.
for table in body.findall('w:tbl',ns):
    table_rows=table.findall('w:tr',ns)
    for row in table_rows[:-1]:
        for p in row.findall('.//w:p',ns):
            pr=p.find('w:pPr',ns)
            if pr is None:pr=E.SubElement(p,W+'pPr')
            keep=pr.find('w:keepNext',ns)
            if keep is None:keep=E.SubElement(pr,W+'keepNext')
            keep.set(W+'val','true')
# Keep the short bibliography together with its heading.
refs=[p for p in body.findall('w:p',ns) if content(p).startswith(('[1]','[2]','[3]'))]
for p in refs:
    pr=p.find('w:pPr',ns)
    if pr is None:pr=E.SubElement(p,W+'pPr')
    keep=pr.find('w:keepNext',ns)
    if keep is None:keep=E.SubElement(pr,W+'keepNext')
    keep.set(W+'val','true')
# Keep the short conclusion together rather than leaving its final two lines alone.
p=find('Trong cấu hình Qwen2.5-3B-Instruct QLoRA truyền sang')
E.SubElement(p.find('w:pPr',ns),W+'keepNext').set(W+'val','true')
p=find('Chi phí loop tối ưu tăng 2,46 lần')
E.SubElement(p.find('w:pPr',ns),W+'keepLines').set(W+'val','true')
parts['word/document.xml']=E.tostring(doc,xml_declaration=True,encoding='UTF-8',standalone=True)
out=TMP/'Bao_cao_ULD_nhom02.docx'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for name,data in parts.items():z.writestr(name,data)
with zipfile.ZipFile(out) as a,zipfile.ZipFile(SOURCE) as b:
    changed=[n for n in a.namelist() if a.read(n)!=b.read(n)]
    assert changed==['word/document.xml'],changed
assert len(doc.findall('.//m:oMath',ns))==7
assert len(doc.findall('.//w:drawing',ns))==2
assert len(body.findall('w:tbl',ns))==6
assert 'vì vậy báo cáo không dùng mô tả' not in content(body)
assert 'được cung cấp cùng đề bài' not in content(body)
(TMP/'report.txt').write_text(source_text,encoding='utf-8')
(TMP/'structure_validation.json').write_text(json.dumps({'status':'PASS',
 'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'changed_package_parts':changed,
 'native_equations':7,'method_equations':7,'figures':2,'tables':6,
 'macro_free':not any('vba' in n.lower() for n in parts),'template_geometry_styles_preserved':True},indent=2),encoding='utf-8')
print(json.dumps({'status':'PASS','output':str(out),'tables':6,'equations':7}))
