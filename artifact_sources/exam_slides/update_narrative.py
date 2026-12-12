from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[2]
target=ROOT/'_build/eval_update_slides'
data=json.loads((ROOT/'project_ULD_nhom02/artifact_sources/exam_slides/narrative.json').read_text(encoding='utf-8'))
evidence=json.loads((ROOT/'project_ULD_nhom02/evidence/evaluation_update_validation.json').read_text(encoding='utf-8'))
pub=evidence['datasets']['pubmedqa']
assert round(pub['means']['raw_text']['rouge_l'],3)==23.790
assert round(pub['means']['uld']['rouge_l'],3)==24.051
assert round(pub['delta_uld_minus_ce']['rouge_l'],3)==.261
assert pub['paired_bootstrap_95ci']['rouge_l'][0]<0<pub['paired_bootstrap_95ci']['rouge_l'][1]
source='Notebook commit 155a168, cell 6; evidence/evaluation_update_validation.json, thống kê lại từ scored.jsonl, bootstrap paired 1.000 lần, seed 42.'

revisions={
7:[
 'Đọc số mẫu đúng giai đoạn. QED ban đầu có 7.173 prompt train, sau sinh/kiểm tra giữ 7.031 đáp án cho student. Validation 300 và test 1.355. PubMedQA cuối cùng có 10.000 đáp án train, validation 100, test 500.',
 'Log split PubMedQA ban đầu ghi 10.000 mẫu công bố và 0 PQA-U. Sau lượt sinh đầu có 9.961 đáp án hợp lệ, code bù 39 để đủ 10.000. Code ưu tiên reserve published trước PQA-U, nhưng chưa có manifest đáp án train cuối để xác minh nguồn 39 mẫu theo ID. Không khẳng định 39 mẫu là PQA-U.',
 'Teacher QLoRA r=8 học hai epoch, student LoRA r=16 học năm epoch, global batch hiệu dụng 64, learning rate teacher/student 1e−4/4e−5, λ=0,5, seed 42. QED seq/answer cap 384/24 và PubMedQA 512/96. Cấu hình chạy trên hai T4.',
 'Metric báo cáo hiện tại là Token F1 cho QED và ROUGE-L F1 × 100 cho PubMedQA, với rouge_score và use_stemmer=True. ROUGE-L đo trùng khớp chuỗi con chung dài nhất theo thứ tự từ, không xác nhận đúng ngữ nghĩa hay y khoa.',
 'Lựa chọn checkpoint PubMedQA vẫn theo BERTScore validation trong lượt chạy gốc. Đổi metric báo cáo sang ROUGE-L không chọn lại checkpoint, không sinh lại đáp án và không phải lượt train mới. BERTScore RoBERTa-base layer 10, IDF=False, rescale=False vẫn là chỉ số phụ được lưu.'
],
8:[
 'Chỉ so trong từng cột metric. QED: CE 54,38 và ULD 55,56, teacher QLoRA 74,60. PubMedQA ROUGE-L: teacher base 23,128, teacher QLoRA 27,591, CE 23,790 và ULD 24,051 trên 500 câu test.',
 'Những số ROUGE-L đã có trong các scored.jsonl của cùng đầu ra và checkpoint. Notebook cập nhật chỉ đưa ROUGE-L lên bảng báo cáo, không tạo thêm một lượt huấn luyện hoặc thay trọng số.',
 'Student ULD có ROUGE-L cao hơn student CE trung bình 0,261 điểm, nhưng mức tăng có CI chứa 0 ở slide sau. Chưa kết luận ULD cải thiện rõ trên PubMedQA. Không lấy kết quả trùng từ để xác nhận đáp án y khoa đúng.'
],
9:[
 'Ghép dự đoán CE/ULD theo cùng ID câu hỏi test rồi bootstrap theo cặp 1.000 lần, seed 42. QED tăng +1,181 điểm Token F1, CI95% [0,521;1,857]. PubMedQA tăng +0,261 điểm ROUGE-L F1, CI95% [−0,045;0,563]. Delta tính trước khi làm tròn.',
 'CI QED nằm hoàn toàn phía dương. CI ROUGE-L của PubMedQA chứa 0, nên chưa đủ bằng chứng cho mức cải thiện dương theo phép bootstrap này. Mức tăng trung bình dương không đồng nghĩa hiệu quả chắc chắn dương.',
 'Hai biểu đồ dùng thang riêng vì Token F1 và ROUGE-L là hai phép chấm khác nhau. Bootstrap phản ánh lấy lại câu hỏi test trong một seed, chưa đo biến thiên giữa các lần train.',
 'BERTScore phụ vẫn có delta +0,0717 và CI khoảng [0,0031;0,1485], nhưng kết luận theo metric báo cáo chính hiện tại phải dùng ROUGE-L với CI chứa 0. Không chuyển nguyên kết luận BERTScore sang ROUGE-L.'
],
11:[
 'Ca Beijing/Peking: CE trả People’s Republic of China, chọn nhầm thực thể trong ngữ cảnh. ULD trả Peking khớp gold, tăng 100 điểm Token F1 ở câu này. ID 595996307760943345.',
 'Ca tác giả I Can Only Imagine: CE trả Bart Millard khớp gold, ULD trả Christian rock band MercyMe, chọn tên ban nhạc thay vì người viết. ID -3259277719781782681. Dùng cả ca tốt và ca sai để tránh coi distillation là luôn có lợi.',
 'Ca PubMedQA PMID 18540901 có ROUGE-L của ULD tăng +8,070 điểm so với CE khi đối chiếu trực tiếp scored.jsonl. Câu TTN is a risk factor for ADRB2 gene mutations vẫn cần kiểm tra quan hệ với abstract và gold. Trùng chuỗi từ cao chưa chứng minh đúng y khoa.',
 'Giá trị delta +6,073 trong demo_cases.jsonl và cell 9 vẫn là BERTScore phụ. Slide này dùng delta ROUGE-L +8,070 tính từ đúng ID, không đổi nhãn của delta đã lưu. Các ca minh họa không đại diện cho tỷ lệ thắng toàn test.'
],
13:[
 'Bảng 2 paper: trung bình QED CE 49,34 lên ULD 51,77, tăng 2,43 điểm. Nhóm: CE 54,38 lên ULD 55,56, tăng 1,181 điểm. Cả hai cùng chiều trong thiết lập riêng, nhưng giá trị tuyệt đối không tạo ra một bảng xếp hạng chung.',
 'Nhóm thay teacher Llama/Mistral bằng Qwen2.5, dùng GPT-2 Medium, thích nghi teacher QLoRA, học student bằng LoRA, đổi lambda, batch, scheduler và giới hạn dữ liệu. Mỗi thay đổi có thể ảnh hưởng kết quả, chưa có ablation để gán nguyên nhân riêng.',
 'PubMedQA trong paper dùng BERTScore, còn bảng báo cáo hiện tại của nhóm dùng ROUGE-L F1 × 100. Hai phép chấm khác nhau, không trừ hoặc so trực tiếp mức điểm giữa hai nghiên cứu. Checkpoint PubMedQA của nhóm vẫn được chọn bằng BERTScore validation gốc.',
 'Kết luận phù hợp đề thi: tái lập một phần phép đối chứng CE với ULD dưới tài nguyên nhóm. QED có bằng chứng tăng điểm trong seed 42, PubMedQA ROUGE-L mới cho mức tăng trung bình nhỏ với CI chứa 0.'
],
14:[
 'Điểm mạnh là hai nhánh chia sẻ dữ liệu teacher và lịch học, có log/dự đoán/checkpoint để kiểm tra, cùng một demo sinh mới trên CPU. Kiểm tra source_bundle xác nhận các module source khớp bản notebook đã lưu.',
 'Giới hạn chính là một seed, chưa ablation lambda hoặc căn chỉnh token, ULD tốn thêm thời gian và rank loss mất danh tính token. ROUGE-L PubMedQA có CI chứa 0. Còn thiếu manifest đáp án train để xác minh nguồn 39 mẫu bù theo ID.',
 'Đổi metric báo cáo chưa làm thay đổi tiêu chí chọn checkpoint gốc. Cần công bố điều này để người đọc phân biệt hiệu quả theo phép chấm mới với một thí nghiệm lựa chọn mô hình mới.',
 'Ưu tiên tiếp theo là nhiều seed, thống nhất phép chấm với paper rồi thay từng yếu tố một. Không liệt kê các thí nghiệm chưa chạy như kết quả đã có.'
],
16:[
 'Trả lời câu hỏi nghiên cứu trong phạm vi lượt seed 42: QED tăng +1,181 Token F1 với CI dương. PubMedQA tăng trung bình +0,261 ROUGE-L F1 nhưng CI [−0,045;0,563] chứa 0, nên chưa đủ bằng chứng cho cải thiện dương theo phép chấm này.',
 'Cái giá quan sát là thời gian loop khoảng 2,4 lần CE. Đây là tái lập một phần với các thay đổi phù hợp tài nguyên, chưa khái quát sang mọi mô hình hoặc mọi seed.',
 'Báo cáo dùng lại cùng checkpoint và các dự đoán đã lưu. Việc cập nhật ROUGE-L không phải train mới hoặc sinh mới toàn bộ test. BERTScore phụ và tiêu chí chọn checkpoint gốc được giữ riêng để truy vết.',
 'Chuyển sang demo và Q&A. Phân công thuyết trình là đề xuất theo đoạn, mỗi thành viên cần trả lời đúng phần việc thực tế của mình.'
],
24:[
 'Paper có CE 28,67 và ULD 30,06 theo BERTScore trong Bảng 2. Nhóm hiện báo CE 23,790 và ULD 24,051 theo ROUGE-L F1 × 100. Hai hàng dùng metric khác nhau nên không so điểm tuyệt đối và không lấy hiệu giữa hai nghiên cứu.',
 'ROUGE-L của nhóm dùng rouge_score, use_stemmer=True trên 500 câu. Delta +0,26053 điểm, CI95% [−0,04468;0,56262] từ 1.000 bootstrap paired theo câu test, seed 42. CI chứa 0 nên chưa đủ bằng chứng cho cải thiện dương.',
 'Checkpoint PubMedQA vẫn được lựa chọn bằng BERTScore validation của lượt gốc. Không chọn lại checkpoint hoặc train lại khi đổi bảng báo cáo. BERTScore phụ vẫn là CE 88,9134 và ULD 88,9851, delta +0,0717, CI [0,0031;0,1485] trong cấu hình RoBERTa-base layer 10, IDF=False, rescale=False.',
 'Cell 9 và demo_cases.jsonl vẫn có delta BERTScore phụ. Muốn báo một ca theo ROUGE-L phải lấy đúng scored.jsonl theo ID. Không gọi trùng từ hoặc điểm tương đồng là kiểm chứng y khoa.'
]
}
for number,cues in revisions.items():
    s=data['slides'][number-1]
    s['cues']=cues
    if source not in s['sources']:s['sources'].append(source)
data['slides'][23]['topic']='Dự phòng: PubMedQA dùng hai thước đo khác nhau'
data['reporting_update']={'git_head':evidence['git_head'],'checkpoint_unchanged':True,
 'pubmedqa_reporting_metric':'rouge_l','pubmedqa_checkpoint_selection_metric':'bertscore_f1',
 'source':'evidence/evaluation_update_validation.json'}
def fix_source_paths(value):
 if isinstance(value,str):return value.replace('pipeline.py','experiment.py').replace('synthetic_distillation/bổ sung reserve','lock_teacher_answers và logic bổ sung reserve')
 if isinstance(value,list):return [fix_source_paths(x) for x in value]
 if isinstance(value,dict):return {k:fix_source_paths(v) for k,v in value.items()}
 return value
(target/'narrative.json').write_text(json.dumps(fix_source_paths(data),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Narrative updated for metric change; timing and main/backup order retained.')
