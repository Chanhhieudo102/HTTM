"""Update reporting metrics without changing the retained training artifacts."""
from pathlib import Path
from copy import deepcopy
import hashlib,json,shutil,zipfile
from lxml import etree as E

ROOT=Path(__file__).resolve().parents[2];TMP=ROOT/'_build/eval_update_report';PROJECT=ROOT/'project_ULD_nhom02'
SOURCE=TMP/'source.docx';TEXT=TMP/'source.txt'
if not SOURCE.exists():shutil.copy2(PROJECT/'deliverables/Bao_cao_ULD_nhom02.docx',SOURCE)
if not TEXT.exists():shutil.copy2(PROJECT/'artifact_sources/report.txt',TEXT)
with zipfile.ZipFile(SOURCE) as z:parts={n:z.read(n) for n in z.namelist()}
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
doc=E.fromstring(parts['word/document.xml']);body=doc.find('w:body',ns)
source=TEXT.read_text(encoding='utf-8')
def text(node):return ''.join(node.xpath('.//w:t/text()',namespaces=ns))
def write(node,value):
    nodes=node.findall('.//w:t',ns);assert nodes
    nodes[0].text=value
    for item in nodes[1:]:item.text=''
def find(prefix):
    found=[p for p in body.findall('w:p',ns) if text(p).startswith(prefix)]
    assert len(found)==1,(prefix,len(found))
    return found[0]
def replace(prefix,value):
    global source
    p=find(prefix);old=text(p);assert old in source,prefix
    write(p,value);source=source.replace(old,value,1)
def cell(table,row,col,value):
    node=body.findall('w:tbl',ns)[table].findall('w:tr',ns)[row].findall('w:tc',ns)[col]
    write(node,value)

summary=('Chúng tôi tái lập một phần Universal Logit Distillation (ULD) bằng hai nhánh GPT-2 Medium '
 'học cùng đáp án từ Qwen2.5-3B-Instruct: CE only và CE + ULD. Teacher dùng QLoRA 4-bit, student '
 'dùng LoRA. Lượt chạy Kaggle sử dụng hai GPU Tesla T4, seed 42, với 7.031 đáp án QED và 10.000 '
 'đáp án PubMedQA. Trên 1.355 câu QED, ULD đạt 55,56 Token F1 so với 54,38 của CE, chênh lệch '
 '+1,181 điểm và bootstrap 95% [0,521; 1,857]. Theo cách trình bày đánh giá mới, trên 500 câu '
 'PubMedQA, CE và ULD đạt lần lượt 23,790 và 24,051 ROUGE-L F1 × 100, chênh lệch +0,261 điểm '
 'và khoảng [−0,045; 0,563]. Khoảng này chứa 0, nên chưa đủ bằng chứng về mức cải thiện ROUGE-L '
 'trung bình. Chi phí vòng lặp tối ưu tăng khoảng 2,4 lần. Kết quả hỗ trợ lợi ích ULD trên QED '
 'trong cấu hình đã đo; PubMedQA chưa cho kết luận rõ theo ROUGE-L. Một seed chưa đo được '
 'biến thiên huấn luyện. Đây là tái lập một phần với thiết lập khác bài gốc. Các điểm và khoảng '
 'ước lượng được tính lại từ dự đoán đã lưu; checkpoint, đáp án sinh và quá trình huấn luyện giữ nguyên.')
nodes=find('Tóm tắt.').findall('.//w:t',ns);nodes[0].text='Tóm tắt. ';nodes[1].text=summary
for n in nodes[2:]:n.text=''
start=source.index('# Tóm tắt\n');end=source.index('Từ khóa:',start)
source=source[:start]+'# Tóm tắt\n'+summary+'\n'+source[end:]
replace('Một kết quả dương trên một lượt chạy',
 'Một kết quả dương trên một lượt chạy chỉ hỗ trợ nhận định giới hạn ở cấu hình đã quan sát. '
 'Việc đo độ ổn định qua khởi tạo ngẫu nhiên đòi hỏi nhiều lượt chạy độc lập. Điểm ROUGE-L đo mức '
 'trùng khớp chuỗi từ, còn BERTScore đo tương đồng biểu diễn; cả hai chưa xác nhận tính đúng của '
 'kết luận y khoa. Chúng tôi tách quan sát đã đo khỏi các giả thuyết cơ chế cần thử nghiệm tiếp.')
replace('QED được chấm Token F1',
 'QED được chấm Token F1 sau chuẩn hóa chữ thường, dấu câu, mạo từ và khoảng trắng; nếu có nhiều '
 'tham chiếu hợp lệ, mã lấy điểm tốt nhất. Theo cell 6 của notebook cập nhật, báo cáo trình bày '
 'PubMedQA bằng ROUGE-L F1 nhân 100. Mã dùng rouge_score, RougeScorer(["rougeL"], use_stemmer=True), '
 'so câu sinh với tham chiếu đầu tiên. ROUGE-L dựa trên dãy con chung dài nhất giữa hai chuỗi token, '
 'kết hợp precision và recall bằng F1. Đáp án rỗng nhận 0. Điểm này phản ánh trùng khớp văn bản, '
 'chưa kiểm tra tính đúng y khoa [4].')
replace('Nhóm chọn teacher và checkpoint student',
 'Teacher và checkpoint student vẫn được chọn bằng metric validation của lượt chạy gốc: Token F1 '
 'cho QED và BERTScore F1 cho PubMedQA. Adapter CE/ULD QED ở step 440/550; hai nhánh PubMedQA ở '
 'step 157. Việc trình bày lại ROUGE-L trên test không chọn lại checkpoint, không sinh đáp án mới và '
 'không thay đổi trọng số. summary.json vẫn ghi primary_metric=bertscore_f1 cho PubMedQA; đây là '
 'metadata của giao thức gốc, khác với metric trình bày trong bảng cập nhật [4].')
replace('Ngoài điểm chính, mã còn hỗ trợ',
 'BERTScore được giữ như chỉ số bổ sung của PubMedQA. Cấu hình gốc là RoBERTa-base, layer 10, '
 'idf=False và rescale_with_baseline=False, F1 nhân 100. QED còn có Exact Match. Các chỉ số đã được '
 'lưu trên cùng dự đoán và ID test trong evaluation/summary.json và scored.jsonl. Báo cáo không '
 'thay nhãn các giá trị BERTScore thành ROUGE-L, vì hai phép chấm có ý nghĩa và thang phân bố khác nhau.')
replace('Sau khi khôi phục scored.jsonl',
 'Chúng tôi đối chiếu đủ 500 ID PubMedQA giữa CE, ULD và test, rồi tính lại trung bình, chênh lệch '
 'và bootstrap theo khóa rouge_l của scored.jsonl. Hàm paired_interval dùng seed 42 và 1.000 lần '
 'lấy mẫu có hoàn lại. Kết quả khớp cell 6 của notebook cập nhật tại commit 155a168; bằng chứng '
 'ở evidence/evaluation_update_validation.json. Khoảng ROUGE-L được tính riêng, không lấy từ '
 'paired_bootstrap_95ci_primary vốn thuộc BERTScore trong summary gốc. Đây là tổng hợp lại điểm '
 'của dự đoán cũ, không phải một lượt huấn luyện hay suy luận toàn bộ test mới [4].')
cell(0,0,2,'PubMedQA ROUGE-L F1 × 100')
for row,value in enumerate(['23,128','27,591','23,790','24,051'],1):cell(0,row,2,value)
old='|Mô hình / phương pháp|QED Token F1|PubMedQA BERTScore F1\n|Qwen2.5 base|64,96|88,13\n|Qwen2.5 QLoRA|74,60|89,66\n|GPT-2 Medium CE only|54,38|88,91\n|GPT-2 Medium CE + ULD|55,56|88,99'
new='|Mô hình / phương pháp|QED Token F1|PubMedQA ROUGE-L F1 × 100\n|Qwen2.5 base|64,96|23,128\n|Qwen2.5 QLoRA|74,60|27,591\n|GPT-2 Medium CE only|54,38|23,790\n|GPT-2 Medium CE + ULD|55,56|24,051'
assert old in source;source=source.replace(old,new,1)
cell(1,2,2,'+0,261');cell(1,2,3,'[−0,045; 0,563]')
assert '|PubMedQA|500|+0,072|[0,003; 0,149]' in source
source=source.replace('|PubMedQA|500|+0,072|[0,003; 0,149]','|PubMedQA|500|+0,261|[−0,045; 0,563]',1)
replace('Nguồn: bảng HTML lưu',
 'Nguồn: cell 6 của notebook cập nhật [4], kiểm tra lại từ scored.jsonl. Các điểm trong mỗi cột dùng '
 'cùng tập test; QED và PubMedQA dùng hai metric khác nhau. Bảng 2 lấy chênh lệch trước làm tròn. '
 'Kết quả PubMedQA ở đây là ROUGE-L F1 × 100; bảng đánh giá trước dùng BERTScore.')
replace('QED cho thấy mức tăng rõ hơn',
 'Trên QED, khoảng bootstrap của chênh lệch ULD trừ CE nằm hoàn toàn trên 0 trong lượt chạy đã '
 'cố định. Student ULD vẫn thấp hơn teacher QLoRA 19,04 điểm Token F1 từ các giá trị hiển thị. '
 'Bổ sung logits chưa xóa khoảng cách chất lượng giữa hai mô hình trong cấu hình LoRA và ngân '
 'sách hiện tại. Chưng cất chưa sao chép đầy đủ năng lực teacher.')
replace('Trên PubMedQA, CE only đã ở gần',
 'Trên PubMedQA theo ROUGE-L, teacher QLoRA đạt 27,591, CE đạt 23,790 và ULD đạt 24,051. Student '
 'ULD còn thấp hơn teacher QLoRA khoảng 3,541 điểm. Mức tăng ULD so với CE chỉ 0,261 điểm và '
 'khoảng bootstrap [−0,045; 0,563] chứa 0. Do đó, dữ liệu hiện tại chưa tách rõ mức thay đổi trung '
 'bình khỏi 0 theo việc lấy lại các câu test. Student cao hơn teacher base trên ROUGE-L của tập '
 'test này chưa chứng minh năng lực y khoa tổng quát cao hơn.')
replace('Hai khoảng bootstrap đều có cận dưới dương',
 'Hai tập dữ liệu dẫn đến kết luận khác nhau: QED có khoảng [0,521; 1,857] dương, còn PubMedQA '
 'có khoảng [−0,045; 0,563] chứa 0. Không mô tả cả hai là đã xác lập lợi ích dương. Những khoảng '
 'này điều kiện theo các mô hình đã học và tập test hiện có; chúng không đo dao động do seed '
 'huấn luyện, lựa chọn split hoặc phiên bản mô hình.')
replace('Các giá trị điểm làm tròn có thể khiến',
 'Báo cáo hiển thị hai chữ số thập phân cho QED và ba chữ số cho ROUGE-L PubMedQA, đúng cách '
 'trình bày mới trong notebook. Trung bình PubMedQA chưa làm tròn là 23,7903589 cho CE và '
 '24,0508890 cho ULD; chênh lệch 0,2605301 được hiển thị thành 0,261. Bootstrap dùng điểm từng '
 'câu trước làm tròn, không lấy lại các giá trị đã làm tròn trong bảng.')
replace('Ở PubMedQA, trường hợp PMID 18540901',
 'Ở PubMedQA, trường hợp PMID 18540901 có câu trả lời ULD “TTN is a risk factor for ADRB2 gene '
 'mutations.” Tính lại từ scored.jsonl, ROUGE-L của ULD tăng 8,070 điểm so với CE. Cell 9 và '
 'demo_cases.jsonl gốc vẫn ghi chênh lệch BERTScore +6,073 cho chính ca này; hai số thuộc hai '
 'metric khác nhau. Điểm trùng khớp cao hơn chưa xác nhận chiều quan hệ nguy cơ trong câu '
 'trả lời đúng về y khoa; cần đối chiếu abstract và gold [4].')
replace('Các output PubMedQA dài',
 'Các output PubMedQA dài trong bảng notebook từng bị rút gọn bằng dấu ba chấm; project đã khôi '
 'phục dự đoán nguyên văn và tham chiếu từ Kaggle để đối chiếu. Chúng tôi chưa thực hiện đánh '
 'giá y khoa độc lập. Gán nhãn lỗi như đảo quan hệ, phủ định sai hay bổ sung thông tin cần đọc '
 'đủ abstract và gold, bên cạnh ROUGE-L hoặc BERTScore phụ.')
replace('Trong tập đầu vào, hai ca PubMedQA khác',
 'Hai ca PubMedQA PMID 22668712 và 28707539 có chênh lệch ROUGE-L lần lượt −13,579 và −26,497 '
 'điểm khi tính lại trên dự đoán đã lưu. Các ca này cho thấy ULD có thể suy giảm ở từng câu. '
 'Chúng được chọn để minh họa, không phải mẫu ngẫu nhiên đại diện cho tỷ lệ lỗi và chưa xác '
 'định một nhóm bệnh hoặc loại câu hỏi bị ảnh hưởng [4].')
replace('Demo cho nhập câu hỏi/ngữ cảnh',
 'Demo cho nhập câu hỏi/ngữ cảnh và xem hai đáp án, xác suất token cùng trích đoạn đối chiếu. QED có tham chiếu được chấm Token F1/Exact Match. PubMedQA có tham chiếu được chấm ROUGE-L F1 và BERTScore F1, đều nhân 100 và dùng tham chiếu đầu tiên theo cấu hình ở mục 2.6. Mẫu PubMedQA có sẵn dùng tham chiếu đã lưu; câu PubMedQA tự nhập có thể bổ sung tham chiếu tùy chọn. Tham chiếu chỉ dùng để chấm, không đưa vào prompt sinh đáp án. Khi thiếu tham chiếu, giao diện không hiển thị điểm chất lượng. Điểm trực tiếp phản ánh từng câu vừa sinh, không thay thế bảng đánh giá toàn bộ test hoặc thay đổi checkpoint đã chọn. Xác suất token chưa được hiệu chỉnh thành xác suất đáp án đúng; phần giải thích chỉ đối chiếu văn bản. Kiểm chứng giao thức, phân tích token, đầu vào và phục hồi lỗi được ghi trong evidence/; không suy ra tính đúng y khoa từ các điểm tự động.')

cell(5,6,0,'Metric PubMedQA');cell(5,6,1,'BERTScore trong Bảng 2');cell(5,6,2,'ROUGE-L F1 × 100, có stemming; BERTScore là chỉ số phụ')
old='|BERTScore|Chưa xác lập scorer đồng nhất với nhóm|RoBERTa-base, layer 10, không IDF, không rescale'
assert old in source;source=source.replace(old,'|Metric PubMedQA|BERTScore trong Bảng 2|ROUGE-L F1 × 100, có stemming; BERTScore là chỉ số phụ',1)
replace('Bảng 2 của [1] ghi LLama/OPT-350m',
 'Bảng 2 của [1] ghi LLama/OPT-350m tăng từ 27,99 lên 30,01 BERTScore trên PubMedQA. Báo cáo '
 'hiện tại của nhóm dùng ROUGE-L F1 × 100, từ 23,790 lên 24,051. Dù đều nhân 100, ROUGE-L dựa '
 'trên dãy con chung của chuỗi từ, còn BERTScore dùng biểu diễn ngữ cảnh. Vì khác metric, không '
 'trừ trực tiếp, so dải điểm hoặc xếp hạng chất lượng giữa hai nghiên cứu. Các giá trị BERTScore '
 'phụ của nhóm cũng chưa được xác lập đồng nhất scorer với bài gốc.')
replace('Một đối chiếu chặt chẽ hơn cần chấm lại',
 'Một đối chiếu chặt chẽ cần chấm dự đoán của cả hai nghiên cứu bằng cùng metric, cấu hình scorer '
 'và tập test. Với dữ liệu hiện có, QED cho xu hướng cải thiện cùng chiều; PubMedQA chỉ ghi nhận '
 'trung bình ROUGE-L cao hơn 0,261 điểm với khoảng 95% chứa 0. Chưa đủ bằng chứng để nói nhóm '
 'tái lập được một cải thiện rõ trên PubMedQA theo cách đánh giá mới.')
replace('Một giả thuyết khác liên quan đến trọng số',
 'Trọng số ULD và không gian cập nhật LoRA là các giả thuyết có thể ảnh hưởng kết quả. Lambda '
 '0,5 điều chỉnh thành phần rank theo cách lấy trung bình của mã; adapter student chỉ cập nhật '
 'một phần tham số. Chưa có ablation lambda hay full fine-tuning. Vì vậy chưa xác định nguyên '
 'nhân mức thay đổi ROUGE-L PubMedQA nhỏ và khoảng ước lượng chứa 0. Khác biệt giữa ROUGE-L '
 'và BERTScore phụ cho thấy kết luận còn phụ thuộc thước đo.')
replace('Thứ ba, chỉ có loss huấn luyện',
 'Thứ ba, các đồ thị đính kèm chỉ là loss huấn luyện; nhóm chưa tái lập bằng chứng validation '
 'loss cho kết luận chống overfitting của bài gốc. Thứ tư, ROUGE-L thưởng sự trùng khớp chuỗi '
 'từ và BERTScore phụ phản ánh tương đồng biểu diễn; cả hai có thể bỏ sót sai quan hệ hoặc phủ '
 'định. Thay đổi metric báo cáo là tổng hợp lại cùng dự đoán, chưa phải một thí nghiệm huấn '
 'luyện độc lập hoặc xác nhận độ chính xác y khoa.')
replace('Ưu tiên đầu là chạy ít nhất ba seed',
 'Ưu tiên đầu là chạy ít nhất ba seed với cùng split và cấu hình cố định, báo cáo từng lượt, '
 'trung bình và độ lệch chuẩn bên cạnh bootstrap theo câu. PubMedQA ROUGE-L hiện có khoảng '
 '95% chứa 0; cần thêm bằng chứng thay vì diễn giải chênh lệch dương nhỏ như một lợi ích chắc '
 'chắn. Các lượt chạy mới nên xác định metric lựa chọn và metric báo cáo trước khi xem test.')
replace('Trong cấu hình Qwen2.5-3B-Instruct QLoRA truyền sang',
 'Trong cấu hình Qwen2.5-3B-Instruct QLoRA truyền sang GPT-2 Medium LoRA trên hai GPU T4, ULD '
 'cải thiện QED +1,181 điểm Token F1 với khoảng bootstrap [0,521; 1,857]. Theo cách đánh giá '
 'PubMedQA mới, ROUGE-L F1 × 100 tăng từ 23,790 lên 24,051, chênh lệch +0,261 điểm và khoảng '
 '[−0,045; 0,563]. Khoảng này chứa 0, nên nghiên cứu chưa xác lập mức cải thiện ROUGE-L trung '
 'bình trên PubMedQA. Các kết quả đều từ cùng checkpoint và dự đoán đã lưu, không có lượt train mới.')
replace('Chi phí loop tối ưu tăng 2,46 lần',
 'Chi phí loop tối ưu tăng 2,46 lần ở QED và 2,37 lần ở PubMedQA. Nghiên cứu tái lập một phần '
 'phép đối chứng CE/ULD và hỗ trợ lợi ích trên QED trong điều kiện đã đổi. Kết quả PubMedQA phụ '
 'thuộc thước đo và cần thêm seed cùng đối chứng trước khi khái quát. Khác biệt thiết lập và '
 'metric so với paper ngăn việc khẳng định tái lập toàn bộ hoặc ưu thế chung của phương pháp.')
replace('[4] Hồ sơ thực nghiệm do nhóm cung cấp:',
 '[4] Hồ sơ thực nghiệm do nhóm cung cấp: notebookb5e1035912.ipynb và output Kaggle '
 'https://www.kaggle.com/code/tmnguynhu/notebookb5e1035912/output. Notebook trong repo '
 'https://github.com/Chanhhieudo102/HTTM, commit 155a168: cell 6 trình bày ROUGE-L PubMedQA; '
 'cell 9 còn dùng delta BERTScore. Cell 0: cấu hình; 1: gói nguồn; 5: log; 7: thời gian; 8: loss '
 '(đánh số từ 0). Số liệu cập nhật được kiểm tra từ scored.jsonl trong '
 'evidence/evaluation_update_validation.json. Checkpoint và log huấn luyện không đổi.')
parts['word/document.xml']=E.tostring(doc,xml_declaration=True,encoding='UTF-8',standalone=True)
out=TMP/'Bao_cao_ULD_nhom02.docx'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for n,data in parts.items():z.writestr(n,data)
with zipfile.ZipFile(SOURCE) as original:
 assert [n for n in parts if parts[n]!=original.read(n)]==['word/document.xml']
assert len(doc.findall('.//m:oMath',ns))==7
assert len(doc.findall('w:body/w:tbl',ns))==6
assert len(doc.findall('.//w:drawing',ns))==2
(TMP/'report.txt').write_text(source,encoding='utf-8')
print(json.dumps({'status':'PASS','output':str(out),'equations':7,'tables':6,'changed_parts':['word/document.xml']}))
