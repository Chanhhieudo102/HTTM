from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[2]
project=ROOT/'project_ULD_nhom02'
meta=json.loads((ROOT/'_build/exam_slides/narrative.json').read_text(encoding='utf-8'))
slides=meta['slides']
guide=['# Giải thích chi tiết slide ULD, nhóm 02','',
       'Bản hiện tại có **16 slide chính cho 10 phút** và **8 slide dự phòng ẩn (17–24)**. '+
       'Các phần giải thích dài dưới đây dùng để chuẩn bị hoặc trả lời Q&A, không đọc nguyên văn trên sân khấu. '+
       'Thời lượng trong bảng là nhịp luyện tập, chưa phải thời gian thuyết trình được đo.', '',
       'Phân công trình bày dưới đây là đề xuất, không xác nhận lịch sử đóng góp. '+
       'Đỗ Chánh Hiếu (102220016) trình bày slide 1–7, Nguyễn Hữu Tâm (102220040) trình bày slide 8–16. '+
       'Mỗi thành viên cần chủ động giải thích phần việc thực tế mình đã làm.', '',
       '| Slide | Nội dung | Thời gian |', '|---|---|---|']
guide += [f"| {s['slide']} | {s['topic']} | {s['time_span']} |" for s in slides[:16]]
guide += ['', '## Kiến thức nền để đọc các slide', '',
          '**Tokenizer** chia văn bản thành các token và gán ID. Một token có thể là cả từ, một phần từ hoặc dấu câu. '+
          '**Logits** là điểm số mô hình sinh trước softmax. **Softmax** đổi chúng thành phân phối xác suất có tổng bằng 1.', '',
          '**Teacher** là mô hình cung cấp đáp án hoặc tín hiệu phân phối trong huấn luyện. **Student** là mô hình học từ các tín hiệu đó. '+
          '**LoRA/QLoRA** giới hạn phần tham số được cập nhật để giảm tài nguyên cần dùng. Trong project này, kiến thức đi vào adapter student qua tối ưu loss, không phải sao chép trọng số Qwen vào GPT-2.', '',
          '**Train** dùng để cập nhật tham số, **validation** dùng để chọn mô hình/cấu hình, **test** dùng để đánh giá sau lựa chọn. '+
          '**Seed** điều khiển ngẫu nhiên. Một seed chưa phản ánh biến thiên của nhiều lần huấn luyện.', '',
          '**CE** hướng xác suất về token đích. **ULD theo hạng** so các xác suất sau sort và padding. '+
          'ULD mất danh tính token, nên project kết hợp CE với ULD. Các ví dụ xác suất ở slide 3–4 là giả lập có gắn nhãn, không phải số đo của checkpoint.', '']
for s in slides:
    guide += [f"## Slide {s['slide']}: {s['topic']}", '',
              ('Dự phòng, chỉ mở khi câu hỏi cần đến.' if s['hidden'] else f"Nhịp đề xuất: **{s['time_span']}**, {s['duration_seconds']} giây. Người trình bày đề xuất: {s['presenter']}."), '']
    for cue in s['cues']:
        guide += [cue,'']
    guide += ['Nguồn để kiểm tra:', '']
    guide += [f'- {source}' for source in s['sources']]
    guide += ['']
guide += ['## Demo và Q&A trong 5 phút', '',
          'Dành khoảng 90 giây chạy demo, giữ khoảng 210 giây cho câu hỏi. Trước buổi trình bày cần chạy một lượt nạp model để tránh đưa thời gian cold start vào nhịp demo.', '',
          '1. Mở http://127.0.0.1:7860 hoặc chạy `start_demo.bat`.',
          '2. Chọn mẫu QED Beijing, bấm **Phân tích câu trả lời**. Đọc CE và ULD, đối chiếu đáp án Peking.',
          '3. Mở phần token, chỉ một token có xác suất thấp/cao và top-5 bước đầu. Phân biệt xác suất token với xác suất đáp án đúng.',
          '4. Nếu còn thời gian, chọn ca tác giả I Can Only Imagine để cho thấy ULD có thể sai. Có thể dùng input mới về thủ đô Pháp với ngữ cảnh Paris để chứng minh sinh mới.',
          '5. Nếu dùng PubMedQA, giữ kết luận ở mức tương đồng văn bản; không nhận định y khoa từ điểm token hay BERTScore.', '',
          '`demo.py` chỉ đọc bằng chứng lưu. Giao diện suy luận trực tiếp là `demo_app.py`. '+
          'Nếu có sự cố runtime, nói rõ demo trực tiếp chưa chạy được và dùng bằng chứng lưu như phương án dự phòng, không gọi kết quả lưu là lượt sinh mới.', '']
(project/'docs/GIAI_THICH_SLIDE.md').write_text('\n'.join(guide),encoding='utf-8')

qa=[
 ('Teacher chuyển kiến thức cho student bằng cách nào?', 'Teacher sinh đáp án và phân phối dự đoán. Student dự đoán token, tính CE/rank L1, backpropagation tính gradient và optimizer cập nhật adapter LoRA. Không sao chép trực tiếp trọng số giữa hai kiến trúc.'),
 ('CE only có phải hoàn toàn không học teacher không?', 'Có học teacher qua văn bản đáp án teacher sinh. CE + ULD nhận cùng văn bản và thêm tín hiệu phân phối. Đây là phép đối chứng giữa hai mức tín hiệu teacher.'),
 ('CE tính thế nào?', 'Tại một token đích, CE = −ln p. Ví dụ giả lập p=0,1 cho loss 2,303, p=0,9 cho loss 0,105. Code tính cả token nội dung và EOS rồi lấy trung bình.'),
 ('ULD so cái gì sau khi sort?', 'So hình dạng phân phối theo hạng, bỏ danh tính token. Rank L1 thấp chưa chứng minh đáp án đúng; CE vẫn hướng tới token đích.'),
 ('Tại sao không dùng KL theo ID?', 'Hai vocabulary không có cùng ý nghĩa ở từng tọa độ. Padding chỉ đổi kích thước, không tạo ánh xạ ngữ nghĩa. KL còn có thể vô hạn nếu teacher có khối lượng ở chỗ student bằng 0.'),
 ('Ma trận mọi C_ij=1 có dẫn tới rank L1 không?', 'Với phân phối chuẩn hóa, mọi kế hoạch hợp lệ có tổng chi phí bằng 1. Không dùng ma trận đó để suy ra một nghiệm OT không tầm thường. Mô tả phép tính đang chạy đúng là rank L1 sau softmax/sort/pad.'),
 ('Ghép token teacher/student ra sao?', 'Theo thứ tự vị trí token nội dung tới min(n_S,n_T). Chưa căn chỉnh ngữ nghĩa và không đưa EOS vào rank loss.'),
 ('Tại sao chọn lambda=0,5?', 'Đó là cấu hình của lượt chạy. Chưa có ablation chọn lambda. Reduction khác paper nên lambda không biểu thị tỷ lệ đóng góp 50% hoặc đúng một phần ba tác động của lambda=1,5.'),
 ('Tại sao QED tăng rõ hơn PubMedQA?', 'QED tăng +1,181 Token F1, PubMedQA tăng +0,072 BERTScore. Hai metric khác nhau. Độ dài, dữ liệu, teacher, LoRA và lambda có thể liên quan nhưng chưa có ablation xác nhận từng nguyên nhân.'),
 ('CI dương chứng minh được gì?', 'Bootstrap theo cặp câu hỏi test trong seed 42 cho delta trung bình dương. Nó chưa phản ánh biến thiên giữa nhiều seed hoặc bảo đảm mọi câu đều cải thiện.'),
 ('BERTScore nhóm 88–90 sao paper khoảng 30?', 'Cấu hình metric, dữ liệu và generation chưa đồng nhất. Chưa trừ/xếp hạng điểm tuyệt đối và chưa quy chênh lệch cho riêng rescaling khi chưa làm thí nghiệm kiểm tra.'),
 ('GPT-2 vượt Qwen Base nghĩa là mạnh hơn không?', 'Chỉ có điểm BERTScore cao hơn trên 500 câu test trong cấu hình này. Chưa chứng minh năng lực y khoa tổng quát hay đúng mọi quan hệ. Teacher QLoRA vẫn có BERTScore cao hơn hai student.'),
 ('Vì sao ULD chậm khoảng 2,4 lần?', 'Đây là tỷ số loop quan sát trong một lượt: 2,46× QED và 2,37× PubMedQA. Code có thêm teacher forward và sort nhưng chưa profile để tách chi phí từng phần.'),
 ('39 mẫu PubMedQA bù lấy từ đâu?', 'Ban đầu 10.000 published, 0 PQA-U. Sau lượt sinh đầu giữ 9.961, code bù 39 và ưu tiên reserve published trước PQA-U. Thiếu manifest đáp án train cuối nên chưa xác minh nguồn 39 mẫu theo ID, không khẳng định chúng là PQA-U.'),
 ('Loss giảm có chứng minh chống overfitting không?', 'Chưa. Đó là train minibatch loss. Cần validation loss theo thời gian và nhiều lần chạy để đánh giá tổng quát hóa.'),
 ('Demo có teacher đang chạy không?', 'Giao diện chạy hai student adapter CE và ULD trên GPT-2 Medium. Teacher đã tạo tín hiệu trong huấn luyện, không chạy trực tiếp ở giao diện hiện tại.'),
 ('Phần giải thích demo có phải reasoning nội bộ không?', 'Phần đó tìm cụm từ trong context và đối chiếu nhãn nếu có. Chưa kiểm chứng ngữ nghĩa và chưa phải chuỗi suy nghĩ nội bộ.'),
 ('Điểm phần trăm xác suất token có phải độ đúng của đáp án không?', 'Không. Là trung bình hình học xác suất có điều kiện của token nội dung, loại EOS. Chưa hiệu chỉnh thành xác suất đáp án đúng; mô hình có thể tự tin khi sai.'),
 ('Đã train lại khi hoàn thiện demo, Word và slide chưa?', 'Không có lượt huấn luyện GPU mới trong phiên hoàn thiện. Kết quả huấn luyện lấy từ notebook/log/checkpoint đã lưu. Đã chạy suy luận mới trên CPU và kiểm thử demo.'),
 ('Nên cải thiện project theo hướng nào?', 'Ưu tiên nhiều seed, đồng nhất metric với paper, lưu manifest train đầy đủ, rồi ablation lambda/căn chỉnh token/thích nghi teacher từng yếu tố một. Mỗi thay đổi loss hoặc cache top-k cần đánh giá lại vì có thể đổi mục tiêu tối ưu.')]
text=['NHÓM 02: KỊCH BẢN 10 PHÚT SLIDE + 5 PHÚT DEMO/Q&A', '',
      'Bản hiện tại: 16 slide chính, 8 slide dự phòng ẩn ở vị trí 17–24. Thời gian trong kịch bản là đề xuất luyện tập, chưa phải số đo trình bày.', '',
      'PHÂN CÔNG TRÌNH BÀY ĐỀ XUẤT',
      'Đỗ Chánh Hiếu (102220016): slide 1–7, 0:00–4:25.',
      'Nguyễn Hữu Tâm (102220040): slide 8–16, 4:25–10:00.',
      'Phân công này không xác nhận lịch sử đóng góp. Mỗi người cần trình bày và trả lời đúng phần việc thực tế mình làm.', '',
      'NHỊP TRÌNH BÀY']
text += [f"{s['time_span']}  Slide {s['slide']}: {s['topic']}." for s in slides[:16]]
text += ['', 'SLIDE DỰ PHÒNG']+[f"Slide {s['slide']}: {s['topic']}." for s in slides[16:]]
text += ['', 'DEMO 90 GIÂY, CÒN KHOẢNG 210 GIÂY Q&A',
         'Mở start_demo.bat hoặc http://127.0.0.1:7860. Chạy trước một lượt để nạp model.',
         '0–30 giây: chọn QED Beijing và bấm Phân tích câu trả lời. CE trả People’s Republic of China, ULD trả Peking. Cả hai là đầu ra sinh mới, không lấy đáp án từ file lưu.',
         '30–55 giây: đối chiếu F1/EM và mở xác suất token/top-5. Nói rõ xác suất token chưa phải xác suất đáp án đúng; căn cứ là đối chiếu từ trong ngữ cảnh.',
         '55–90 giây: có thể chọn ca tác giả I Can Only Imagine (CE đúng, ULD sai) hoặc nhập câu hỏi thủ đô Pháp với context có Paris. Input riêng không có nhãn chuẩn để chấm chất lượng.',
         'PubMedQA là lựa chọn bổ sung nếu còn thời gian, không kết luận đúng y khoa từ điểm tương đồng.',
         '27 kiểm thử demo đạt. Checkpoint, backbone và tokenizer đã có trên máy hiện tại; không cần Internet sau khi cài đủ môi trường và model.',
         'demo.py chỉ xem bằng chứng lưu. Giao diện suy luận trực tiếp là demo_app.py. Nếu dùng kết quả lưu khi sự cố, phải nói rõ đây là bằng chứng của lượt trước.', '',
         'GIẢI THÍCH CHI TIẾT TỪNG SLIDE', 'Xem docs/GIAI_THICH_SLIDE.md và Speaker Notes trong PPTX.', '', 'CÂU HỎI DỰ KIẾN']
for i,(q,a) in enumerate(qa,1):
    text += [f'{i}. {q}',a,'']
(project/'DEMO_VA_QA.txt').write_text('\n'.join(text),encoding='utf-8')
print('Updated DEMO_VA_QA.txt and docs/GIAI_THICH_SLIDE.md for 16 main + 8 backup slides.')
