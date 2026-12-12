from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[2]
project=ROOT/'project_ULD_nhom02'
meta=json.loads((ROOT/'_build/eval_update_slides/narrative.json').read_text(encoding='utf-8'))
slides=meta['slides']
guide=['# Giải thích chi tiết slide ULD, nhóm 02','',
 'Bản hiện tại có **16 slide chính cho 10 phút** và **8 slide dự phòng ẩn (17–24)**. Nội dung dài dưới đây dùng để chuẩn bị hoặc trả lời Q&A, không đọc nguyên văn khi trình bày. Thời lượng là nhịp luyện tập đề xuất, chưa phải số đo thuyết trình.','',
 'Đỗ Chánh Hiếu (102220016) trình bày đề xuất slide 1–7. Nguyễn Hữu Tâm (102220040) trình bày đề xuất slide 8–16. Phân công trình bày không xác nhận lịch sử đóng góp. Mỗi người cần trả lời đúng phần việc thực tế mình làm.','',
 '| Slide | Nội dung | Thời gian |','|---|---|---|']
guide += [f"| {s['slide']} | {s['topic']} | {s['time_span']} |" for s in slides[:16]]
guide += ['', '## Kiến thức nền','',
 '**Tokenizer** chia văn bản thành token và gán ID. Một token có thể là cả từ, một phần từ hoặc dấu câu. **Logits** là điểm số trước softmax. **Softmax** đổi chúng thành phân phối xác suất có tổng bằng 1.','',
 '**Teacher** cung cấp đáp án hoặc tín hiệu phân phối trong huấn luyện. **Student** học từ các tín hiệu đó. **LoRA/QLoRA** giới hạn phần tham số cập nhật để giảm tài nguyên. Kiến thức đi vào adapter student qua tối ưu loss, không phải sao chép trọng số Qwen vào GPT-2.','',
 '**Train** dùng cập nhật tham số, **validation** dùng chọn mô hình/cấu hình, **test** dùng đánh giá sau lựa chọn. **Seed** điều khiển ngẫu nhiên. Một seed chưa phản ánh biến thiên của nhiều lần huấn luyện.','',
 '**CE** hướng xác suất về token đích. **ULD theo hạng** so các xác suất sau sort và padding, bỏ danh tính token. Project kết hợp CE với ULD. Các số ở slide 3–4 là giả lập có gắn nhãn, không phải số đo checkpoint.','',
 '**ROUGE-L F1 × 100** đo mức trùng khớp chuỗi con chung dài nhất theo thứ tự từ giữa đáp án và tham chiếu. F1 kết hợp precision và recall. Ví dụ giả lập: gold “Paris is the capital of France” có 6 từ, đáp án “Paris is France” có 3 từ, chuỗi chung dài nhất có 3 từ. Precision=1, recall=0,5 nên F1≈0,667, tức 66,7 điểm. Chấm điểm này chưa xác nhận câu trả lời có đúng quan hệ ngữ nghĩa hoặc y khoa hay không.','',
 '## Cách đọc kết quả hiện tại','',
 'QED dùng Token F1. PubMedQA trong bảng chính dùng ROUGE-L F1 × 100: CE 23,790, ULD 24,051, delta +0,261 với CI95% [−0,045;0,563]. CI chứa 0 nên chưa đủ bằng chứng cải thiện dương theo phép bootstrap này.','',
 'Checkpoint PubMedQA vẫn chọn bằng BERTScore validation của lượt gốc. Báo cáo ROUGE-L trên cùng dự đoán không chọn lại checkpoint, không sinh lại test và không phải train mới. BERTScore còn là chỉ số phụ. Delta trong cell 9/demo_cases.jsonl vẫn là BERTScore, không được đổi nhãn thành ROUGE-L.','']
for s in slides:
 guide += [f"## Slide {s['slide']}: {s['topic']}",'',
  'Dự phòng, chỉ mở khi Q&A cần đến.' if s['hidden'] else f"Nhịp đề xuất: **{s['time_span']}**, {s['duration_seconds']} giây. Người trình bày đề xuất: {s['presenter']}.",'']
 for cue in s['cues']:guide += [cue,'']
 guide += ['Nguồn để kiểm tra:','']+[f'- {x}' for x in s['sources']]+['']
guide += ['## Demo và Q&A trong 5 phút','',
 'Dành khoảng 90 giây chạy demo, giữ khoảng 210 giây cho câu hỏi. Chạy trước một lượt để nạp model.','',
 '1. Mở http://127.0.0.1:7860 hoặc chạy `start_demo.bat`.',
 '2. Chọn mẫu QED Beijing, bấm **Phân tích câu trả lời**. Đọc CE và ULD rồi đối chiếu đáp án Peking.',
 '3. Mở phần token, chỉ một xác suất và top-5 bước đầu. Phân biệt xác suất token với xác suất đáp án đúng.',
 '4. Nếu còn thời gian, chọn ca tác giả I Can Only Imagine để thấy ULD có thể sai. Có thể nhập câu mới về thủ đô Pháp với ngữ cảnh Paris để chứng minh sinh mới.',
 '5. Với PubMedQA, dùng tham chiếu của mẫu hoặc nhập tham chiếu phù hợp để chấm ROUGE-L/BERTScore sau sinh cho cả CE/ULD. Không có tham chiếu thì chưa đánh giá chất lượng. Tham chiếu không đưa vào prompt; căn cứ và tương đồng văn bản chưa phải kiểm chứng y khoa.','',
 '`demo.py` chỉ đọc bằng chứng lưu. Giao diện inference là `demo_app.py`. Nếu có sự cố và dùng kết quả lưu, nói rõ đó là bằng chứng của lượt trước, không gọi là sinh mới.','']
def readable(value):
 for old,new in {'CI95%[':'CI 95% [','F1×100':'F1 × 100','seed42':'seed 42',
                 'chứa0':'chứa 0','slide1–7,0:00':'slide 1–7, 0:00',
                 'slide8–16,4:25':'slide 8–16, 4:25','khoảng2,4':'khoảng 2,4',
                 'lượt:2,46×QED và2,37×PubMedQA':'lượt: 2,46× QED và 2,37× PubMedQA',
                 'Ban đầu10.000published,0PQA-U':'Ban đầu 10.000 published, 0 PQA-U',
                 'giữ9.961, code bù39':'giữ 9.961, code bù 39','nguồn39 theoID':'nguồn 39 theo ID',
                 'chúng làPQA-U':'chúng là PQA-U','CE54,38':'CE 54,38','ULD55,56':'ULD 55,56',
                 'CE23,790':'CE 23,790','ULD24,051':'ULD 24,051','delta+':'delta +',
                 'KHOẢNG210':'KHOẢNG 210','0–30giây':'0–30 giây','30–55giây':'30–55 giây',
                 '55–90giây':'55–90 giây','đúng,ULD sai':'đúng, ULD sai','contextParis':'context Paris'}.items():
  value=value.replace(old,new)
 return value
(project/'docs/GIAI_THICH_SLIDE.md').write_text(readable('\n'.join(guide)),encoding='utf-8')
qa=[
 ('Teacher chuyển kiến thức cho student thế nào?','Teacher sinh đáp án và phân phối dự đoán. Student tính CE/rank L1, backpropagation tính gradient và optimizer cập nhật adapter LoRA. Không sao chép trực tiếp trọng số giữa hai kiến trúc.'),
 ('CE only có học teacher không?','Có, qua văn bản đáp án teacher sinh. CE + ULD nhận cùng văn bản và thêm tín hiệu phân phối.'),
 ('CE tính thế nào?','Một token đích có CE = −ln p. Ví dụ giả lập p=0,1 cho loss 2,303, p=0,9 cho loss 0,105. Code tính cả nội dung và EOS rồi lấy trung bình.'),
 ('ULD so cái gì sau sort?','Hình dạng phân phối theo hạng, bỏ danh tính token. Rank loss thấp chưa chứng minh đáp án đúng. CE vẫn hướng tới token đích.'),
 ('Tại sao không dùng KL theo ID?','Hai vocabulary không có cùng ý nghĩa ở từng tọa độ. Padding chỉ đổi chiều, không tạo ánh xạ ngữ nghĩa. KL còn có thể vô hạn nếu q(v)>0 nhưng p(v)=0.'),
 ('Mọi C_ij=1 có dẫn tới rank L1 không?','Với phân phối chuẩn hóa, mọi kế hoạch hợp lệ có tổng chi phí 1. Không dùng ma trận đó để suy ra nghiệm OT không tầm thường. Code đang tính rank L1 sau softmax/sort/pad.'),
 ('Ghép token ra sao?','Theo vị trí token nội dung tới min(n_S,n_T), chưa căn chỉnh ngữ nghĩa và không dùng EOS cho rank loss.'),
 ('Vì sao lambda=0,5?','Đó là cấu hình lượt chạy, chưa có ablation. Lambda không biểu thị đóng góp 50%, và reduction khác paper nên chưa tương đương đúng một phần ba tác động của lambda=1,5.'),
 ('ROUGE-L khác BERTScore thế nào?','ROUGE-L dùng chuỗi con chung dài nhất theo thứ tự từ, F1 kết hợp precision/recall. BERTScore dùng tương đồng biểu diễn từ mô hình ngôn ngữ. Hai phép chấm khác nhau, không được chỉ đổi nhãn một con số.'),
 ('Kết quả chính hiện tại là gì?','QED CE54,38 lên ULD55,56, delta+1,181 Token F1 và CI95%[0,521;1,857]. PubMedQA CE23,790 lên ULD24,051, delta+0,261 ROUGE-L F1 và CI95%[−0,045;0,563].'),
 ('CI PubMedQA chứa 0 nghĩa là gì?','Theo bootstrap paired đang dùng, chưa đủ bằng chứng cho cải thiện dương. Trung bình quan sát dương chưa có nghĩa hiệu quả chắc chắn dương. Bootstrap chỉ theo câu test trong seed42, chưa đo biến thiên qua train seeds.'),
 ('Tại sao BERTScore phụ có CI dương mà ROUGE-L chứa 0?','Hai metric phản ánh các khía cạnh khác nhau của tương đồng đáp án. Không chuyển kết luận của BERTScore sang ROUGE-L. Báo cáo chính hiện tại theo ROUGE-L phải giữ giới hạn CI chứa0.'),
 ('Có đổi checkpoint hoặc train lại khi báo ROUGE-L không?','Không. Chỉ đưa ROUGE-L đã lưu lên bảng báo cáo và tính lại thống kê paired. Checkpoint vẫn chọn theo BERTScore validation gốc. Muốn chọn checkpoint theo ROUGE-L cần quy trình đánh giá validation và lựa chọn riêng, chưa thực hiện ở đây.'),
 ('Delta +6,073 ở PMID18540901 là ROUGE-L à?','Đó vẫn là BERTScore trong demo_cases.jsonl/cell9. Delta ROUGE-L tính từ scored.jsonl đúng ID là +8,070 điểm. Slide dùng số ROUGE-L này, không đổi nhãn số BERTScore.'),
 ('Có so PubMedQA nhóm với paper bằng điểm tuyệt đối không?','Không. Paper trình bày BERTScore, bảng nhóm hiện báo ROUGE-L. Khác thước đo nên không lấy 24,051 so với30,06 hoặc trừ hai số. QED có thể so hướng cải thiện nội bộ từng cấu hình nhưng vẫn khác mô hình/protocol.'),
 ('Vì sao ULD chậm khoảng2,4 lần?','Đó là tỷ số loop quan sát trong một lượt:2,46×QED và2,37×PubMedQA. Code có thêm teacher forward và sort, nhưng chưa profile chi phí từng phần.'),
 ('39 mẫu PubMedQA bù từ đâu?','Ban đầu10.000published,0PQA-U. Sau sinh đầu giữ9.961, code bù39 và ưu tiên reserve published trước PQA-U. Thiếu manifest cuối nên chưa xác minh nguồn39 theoID, không khẳng định chúng làPQA-U.'),
 ('Loss giảm có chứng minh chống overfitting không?','Chưa. Đó là train minibatch loss. Cần validation loss theo thời gian và nhiều lần chạy.'),
 ('Demo có teacher đang chạy không?','Giao diện chạy hai student adapter CE/ULD trên GPT-2 Medium. Teacher cung cấp tín hiệu trong huấn luyện, không chạy trực tiếp trong giao diện.'),
 ('Giải thích demo và xác suất token nói được gì?','Phần căn cứ tìm chuỗi từ trong context và đối chiếu nhãn nếu có, chưa kiểm chứng ngữ nghĩa. Điểm phần trăm là trung bình hình học xác suất token nội dung, loại EOS, chưa hiệu chỉnh thành xác suất đáp án đúng.'),
 ('PubMedQA trên web chấm như thế nào?','Có tham chiếu thì chấm cả ROUGE-L F1 và BERTScore F1 × 100 cho từng nhánh CE/ULD sau khi sinh. Dùng tham chiếu đầu tiên, ROUGE-L stemmer=True, BERTScore RoBERTa-base layer10, no-IDF, no-rescale. Không có tham chiếu thì chưa đánh giá chất lượng. Tham chiếu không nằm trong prompt và sửa câu hỏi/ngữ cảnh sẽ xóa nhãn mẫu cũ.'),
 ('Hướng cải thiện tiếp theo?','Nhiều seed, đồng nhất metric với paper, lưu manifest train đầy đủ rồi ablation lambda/căn chỉnh token/thích nghi teacher từng yếu tố. Không trình bày thí nghiệm chưa chạy như kết quả đã có.')]
text=['NHÓM 02: 10 PHÚT SLIDE + 5 PHÚT DEMO/Q&A','',
 '16 slide chính và 8 slide dự phòng ẩn (17–24). Nhịp là đề xuất luyện tập, chưa phải số đo thuyết trình.','',
 'PHÂN CÔNG TRÌNH BÀY ĐỀ XUẤT',
 'Đỗ Chánh Hiếu (102220016): slide1–7,0:00–4:25.',
 'Nguyễn Hữu Tâm (102220040): slide8–16,4:25–10:00.',
 'Phân công này không xác nhận lịch sử đóng góp. Mỗi người trả lời đúng phần việc thực tế mình làm.','',
 'KẾT QUẢ CẦN NHỚ',
 'QED: +1,181 Token F1, CI95%[0,521;1,857].',
 'PubMedQA: +0,261 ROUGE-L F1×100, CI95%[−0,045;0,563] chứa0, chưa đủ bằng chứng cải thiện dương.',
 'Checkpoint PubMedQA vẫn chọn bằng BERTScore validation gốc. Không chọn lại checkpoint, không train hay sinh lại test khi đổi metric báo cáo.','',
 'NHỊP TRÌNH BÀY']
text += [f"{s['time_span']}  Slide {s['slide']}: {s['topic']}." for s in slides[:16]]
text += ['', 'SLIDE DỰ PHÒNG']+[f"Slide {s['slide']}: {s['topic']}." for s in slides[16:]]
text += ['', 'DEMO 90 GIÂY, GIỮ KHOẢNG210 GIÂY CHO Q&A',
 'Mở start_demo.bat hoặc http://127.0.0.1:7860. Chạy trước một lượt để nạp model.',
 '0–30giây: chọn QED Beijing, bấm Phân tích câu trả lời. CE trả People’s Republic of China, ULD trả Peking. Đây là đầu ra sinh mới.',
 '30–55giây: đối chiếu F1/EM, mở token/top-5. Xác suất token chưa phải xác suất đáp án đúng, căn cứ là đối chiếu từ trong ngữ cảnh.',
 '55–90giây: nếu còn thời gian dùng ca tác giả I Can Only Imagine (CE đúng,ULD sai), hoặc input riêng thủ đô Pháp với contextParis. Input riêng không tự có nhãn chuẩn.',
 'PubMedQA có tham chiếu thì chấm ROUGE-L/BERTScore cho cả CE và ULD sau sinh; không có tham chiếu thì chưa đánh giá chất lượng. Tham chiếu không đưa vào prompt. demo.py chỉ đọc bằng chứng lưu; giao diện inference là demo_app.py. Nếu dùng kết quả lưu khi sự cố, phải nói rõ là lượt trước.','',
 'TÀI LIỆU CHUẨN BỊ','Xem docs/GIAI_THICH_SLIDE.md và Speaker Notes trong PPTX.','',
 'CÂU HỎI DỰ KIẾN']
for i,(question,answer) in enumerate(qa,1):text += [f'{i}. {question}',answer,'']
(project/'DEMO_VA_QA.txt').write_text(readable('\n'.join(text)),encoding='utf-8')
print('Updated slide study guide and Q&A to primary ROUGE-L, unchanged checkpoint selection.')
