# Giải thích chi tiết slide ULD, nhóm 02

Bản hiện tại có **16 slide chính cho 10 phút** và **8 slide dự phòng ẩn (17–24)**. Các phần giải thích dài dưới đây dùng để chuẩn bị hoặc trả lời Q&A, không đọc nguyên văn trên sân khấu. Thời lượng trong bảng là nhịp luyện tập, chưa phải thời gian thuyết trình được đo.

Phân công trình bày dưới đây là đề xuất, không xác nhận lịch sử đóng góp. Đỗ Chánh Hiếu (102220016) trình bày slide 1–7, Nguyễn Hữu Tâm (102220040) trình bày slide 8–16. Mỗi thành viên cần chủ động giải thích phần việc thực tế mình đã làm.

| Slide | Nội dung | Thời gian |
|---|---|---|
| 1 | Câu hỏi nghiên cứu và phạm vi tái lập | 0:00–0:20 |
| 2 | Teacher truyền kiến thức cho student thế nào? | 0:20–0:55 |
| 3 | CE: học tạo ra đáp án mẫu | 0:55–1:35 |
| 4 | ULD: học thêm cách phân bố xác suất | 1:35–2:25 |
| 5 | Khác tokenizer làm KL theo ID không phù hợp | 2:25–3:00 |
| 6 | Quy trình chưng cất và hai hàm mục tiêu | 3:00–3:40 |
| 7 | Thiết lập thực nghiệm | 3:40–4:25 |
| 8 | Kết quả đánh giá trên tập test | 4:25–5:10 |
| 9 | Chênh lệch khi bổ sung ULD | 5:10–5:45 |
| 10 | Diễn biến loss trên dữ liệu huấn luyện | 5:45–6:20 |
| 11 | Ví dụ định tính trên tập test | 6:20–7:05 |
| 12 | Chi phí huấn luyện hai nhánh student | 7:05–7:40 |
| 13 | So sánh với paper gốc | 7:40–8:25 |
| 14 | Ưu điểm và giới hạn của project | 8:25–9:00 |
| 15 | Demo suy luận trên checkpoint thật | 9:00–9:30 |
| 16 | Kết luận | 9:30–10:00 |

## Kiến thức nền để đọc các slide

**Tokenizer** chia văn bản thành các token và gán ID. Một token có thể là cả từ, một phần từ hoặc dấu câu. **Logits** là điểm số mô hình sinh trước softmax. **Softmax** đổi chúng thành phân phối xác suất có tổng bằng 1.

**Teacher** là mô hình cung cấp đáp án hoặc tín hiệu phân phối trong huấn luyện. **Student** là mô hình học từ các tín hiệu đó. **LoRA/QLoRA** giới hạn phần tham số được cập nhật để giảm tài nguyên cần dùng. Trong project này, kiến thức đi vào adapter student qua tối ưu loss, không phải sao chép trọng số Qwen vào GPT-2.

**Train** dùng để cập nhật tham số, **validation** dùng để chọn mô hình/cấu hình, **test** dùng để đánh giá sau lựa chọn. **Seed** điều khiển ngẫu nhiên. Một seed chưa phản ánh biến thiên của nhiều lần huấn luyện.

**CE** hướng xác suất về token đích. **ULD theo hạng** so các xác suất sau sort và padding. ULD mất danh tính token, nên project kết hợp CE với ULD. Các ví dụ xác suất ở slide 3–4 là giả lập có gắn nhãn, không phải số đo của checkpoint.

## Slide 1: Câu hỏi nghiên cứu và phạm vi tái lập

Nhịp đề xuất: **0:00–0:20**, 20 giây. Người trình bày đề xuất: Đỗ Chánh Hiếu.

Nhóm nghiên cứu liệu tín hiệu phân phối của teacher có giúp student khác tokenizer tốt hơn khi tài nguyên hạn chế. Đây là thí nghiệm tái lập một phần trên QED và PubMedQA, không phải giới thiệu lại toàn bộ paper.

Nêu cặp Qwen2.5-3B-Instruct và GPT-2 Medium. Teacher là mô hình sinh đáp án huấn luyện và tín hiệu mềm. Student là mô hình nhỏ được cập nhật adapter và tự trả lời khi suy luận.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, pipeline.py và common.py. https://github.com/Chanhhieudo102/HTTM

## Slide 2: Teacher truyền kiến thức cho student thế nào?

Nhịp đề xuất: **0:20–0:55**, 35 giây. Người trình bày đề xuất: Đỗ Chánh Hiếu.

Dùng câu Beijing trước đây được gọi là gì, với ngữ cảnh có cụm formerly romanized as Peking. Teacher đọc câu hỏi/ngữ cảnh rồi sinh đáp án Peking. Student dự đoán từng token của đáp án, tính loss rồi optimizer cập nhật adapter LoRA qua nhiều ví dụ.

CE only đã học kiến thức teacher qua văn bản đáp án. CE + ULD nhận cùng văn bản đó và thêm tín hiệu về hình dạng phân phối xác suất. Không sao chép trực tiếp trọng số Qwen sang GPT-2 và không truyền kiến thức chỉ bằng cách lấy file checkpoint teacher.

Ở demo sau huấn luyện chỉ cần student và adapter đã học. Ba giai đoạn minh họa cơ chế, không hàm ý student sẽ nhớ đúng mọi mẫu hoặc luôn vượt teacher.

Nguồn để kiểm tra:

- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, pipeline.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.

## Slide 3: CE: học tạo ra đáp án mẫu

Nhịp đề xuất: **0:55–1:35**, 40 giây. Người trình bày đề xuất: Đỗ Chánh Hiếu.

Mô hình sinh từng token, có thể là cả từ hoặc chỉ một phần của từ. Ở một vị trí, nếu token đích có xác suất p thì CE = −ln(p). Với p = 0,1, loss khoảng 2,303. Với p = 0,9, loss khoảng 0,105. Đây là số giả lập để minh họa, không phải số đo từ checkpoint.

Loss thấp hơn nghĩa student đã gán xác suất cao hơn cho token đích trên dữ liệu đang học. Backpropagation tính gradient của loss, optimizer dùng gradient để chỉnh adapter LoRA. Không khẳng định mỗi bước cập nhật đều làm mọi câu tốt hơn.

Trong thí nghiệm nhóm, teacher sinh văn bản đích. Teacher trả lời sai có thể cung cấp nhãn sai. CE học token đích và EOS, chưa ép toàn bộ phân phối student giống teacher.

Nguồn để kiểm tra:

- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, pipeline.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3

## Slide 4: ULD: học thêm cách phân bố xác suất

Nhịp đề xuất: **1:35–2:25**, 50 giây. Người trình bày đề xuất: Đỗ Chánh Hiếu.

Tại một vị trí dự đoán, ví dụ giả lập có teacher [0,65; 0,25; 0,10] và student [0,55; 0,45]. Các vector đã sắp giảm dần. Đệm 0 cho student để cùng ba hạng rồi tính sai khác tuyệt đối: 0,10 + 0,20 + 0,10 = 0,40.

Hạng 1 chỉ nghĩa là xác suất lớn nhất, không bảo đảm teacher và student chọn cùng token. Vì sort bỏ danh tính token, CE vẫn cần hướng student tới đáp án cụ thể. Ví dụ hai mô hình đảo xác suất Paris/London có thể cho cùng vector sau sort và rank loss bằng 0.

Loss nhóm = CE + 0,5 × rank L1. Lambda là hệ số, không phải tỷ lệ đóng góp 50%, vì độ lớn hai thành phần và cách reduction khác nhau. Teacher cố định trong giai đoạn distillation. Demo inference không tính loss ULD để tạo đáp án.

Nguồn để kiểm tra:

- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, pipeline.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3

## Slide 5: Khác tokenizer làm KL theo ID không phù hợp

Nhịp đề xuất: **2:25–3:00**, 35 giây. Người trình bày đề xuất: Đỗ Chánh Hiếu.

Tokenizer biến văn bản thành ID token. Hai tokenizer có thể tách abc thành một token hoặc hai token ab và c. Cùng ID không bảo đảm cùng chuỗi ký tự hay cùng ý nghĩa, nên không thể ghép logits theo ID rồi gọi là so cùng sự kiện.

KL theo từng tọa độ cần một không gian sự kiện chung. Ngoài ra, nếu q(v)>0 nhưng p(v)=0, KL(q||p) vô hạn. Padding chỉ làm hai vector cùng kích thước, không tạo ánh xạ ngữ nghĩa.

Heatmap là tỷ lệ giao từ vựng của các cặp mô hình được paper nêu. Chưa đo tỷ lệ giao từ vựng cho Qwen/GPT-2 trong lượt chạy nhóm. Phần OT tổng quát nằm ở dự phòng để giữ thời lượng.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Paper, Section 3 và phần phân tích tỷ lệ giao từ vựng.

## Slide 6: Quy trình chưng cất và hai hàm mục tiêu

Nhịp đề xuất: **3:00–3:40**, 40 giây. Người trình bày đề xuất: Đỗ Chánh Hiếu.

Teacher QLoRA được chọn bằng validation rồi sinh tập đáp án chung. Hai nhánh GPT-2 bắt đầu cùng cấu hình và học cùng các đáp án, cùng split và lịch học. Khác biệt chính trong phép đối chứng này là thêm thành phần rank L1 có trọng số 0,5.

CE dùng token nội dung đáp án và EOS. Rank loss dùng token nội dung tới min(n_S,n_T), không dùng EOS. Code lấy trung bình theo token trong từng ví dụ rồi trung bình các ví dụ. Căn chỉnh theo chỉ số là quy ước triển khai, chưa bảo đảm các vị trí tương ứng có cùng ngữ nghĩa.

Khi trả lời vì sao cần CE, nhắc lại sort làm mất danh tính token. Khi trả lời vì sao không chỉ train student bằng nhãn thật, giải thích mục tiêu là đo thêm tín hiệu teacher trong một thiết lập distillation có đối chứng.

Nguồn để kiểm tra:

- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, pipeline.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.

## Slide 7: Thiết lập thực nghiệm

Nhịp đề xuất: **3:40–4:25**, 45 giây. Người trình bày đề xuất: Đỗ Chánh Hiếu.

Đọc số mẫu đúng giai đoạn. QED ban đầu có 7.173 prompt train, sau sinh/kiểm tra giữ 7.031 đáp án cho student. Validation 300 và test 1.355. PubMedQA cuối cùng có 10.000 đáp án train, validation 100, test 500.

Log split PubMedQA ban đầu ghi 10.000 mẫu công bố và 0 PQA-U. Sau lượt sinh đầu có 9.961 đáp án hợp lệ, code bù 39 để đủ 10.000. Code ưu tiên reserve published trước PQA-U, nhưng chưa có manifest đáp án train cuối để xác minh nguồn 39 mẫu theo ID. Không khẳng định 39 mẫu là PQA-U.

Teacher QLoRA r=8 học hai epoch, student LoRA r=16 học năm epoch, global batch hiệu dụng 64, learning rate teacher/student 1e−4/4e−5, λ=0,5, seed 42. QED seq/answer cap 384/24 và PubMedQA 512/96. Thay đổi thiết lập nhằm chạy trên hai T4.

QED chấm Token F1. PubMedQA dùng BERTScore F1 × 100, RoBERTa-base layer 10, IDF=False, rescale=False. Không đọc toàn bộ cấu hình trên slide, ưu tiên những gì ảnh hưởng khả năng so paper.

Nguồn để kiểm tra:

- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, pipeline.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- Log evidence/cell_5.txt; ckp_uld/pipeline.py và data.py, logic synthetic_distillation/bổ sung reserve.

## Slide 8: Kết quả đánh giá trên tập test

Nhịp đề xuất: **4:25–5:10**, 45 giây. Người trình bày đề xuất: Nguyễn Hữu Tâm.

Chỉ so trong từng cột metric. QED: CE 54,38 và ULD 55,56, teacher QLoRA 74,60. PubMedQA: CE 88,91 và ULD 88,99, teacher QLoRA 89,66. Teacher QLoRA là nguồn chưng cất được validation chọn.

Trong cấu hình BERTScore hiện tại, các điểm quan sát tập trung quanh 88–90. Chưa làm ablation rescaling nên không quy nguyên nhân nén dải điểm cho riêng rescale=False.

GPT-2 + ULD 88,99 cao hơn Qwen Base 88,13 trên BERTScore của 500 câu test này. Điều đó chưa xác nhận GPT-2 có năng lực y khoa tổng quát cao hơn Qwen và chưa thay thế đánh giá tính đúng của quan hệ trong abstract.

Nguồn để kiểm tra:

- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- PubMedQA evaluation/summary.json, metric_settings: roberta-base_L10_no-idf, rescale=False, F1 × 100.

## Slide 9: Chênh lệch khi bổ sung ULD

Nhịp đề xuất: **5:10–5:45**, 35 giây. Người trình bày đề xuất: Nguyễn Hữu Tâm.

Ghép dự đoán CE/ULD theo cùng ID câu hỏi test rồi bootstrap theo cặp 1.000 lần. QED tăng +1,181 điểm, CI95% [0,521; 1,857]. PubMedQA tăng +0,072 điểm, CI95% [0,003; 0,149]. Delta tính trước khi làm tròn nên không bắt buộc bằng phép trừ hai số đã làm tròn trên slide trước.

Cả hai khoảng đều ở phía dương trong lượt seed 42. Cận dưới PubMedQA rất gần 0 và độ lớn mức tăng nhỏ. Hai thước đo khác nhau nên không so +1,181 và +0,072 như cùng đơn vị đo chất lượng.

Bootstrap này phản ánh biến thiên khi lấy lại các câu hỏi test từ cùng lượt huấn luyện. Nó chưa đo độ ổn định qua nhiều seed hoặc nhiều lần train.

Nguồn để kiểm tra:

- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- Mã bootstrap trong ckp_uld/evaluation.py; paired predictions và evaluation/summary.json.

## Slide 10: Diễn biến loss trên dữ liệu huấn luyện

Nhịp đề xuất: **5:45–6:20**, 35 giây. Người trình bày đề xuất: Nguyễn Hữu Tâm.

Hình là loss minibatch train QED được lưu từ notebook. Hai đường CE gần như trùng nhau, đường cam có thể che đường xanh. Rank L1 giảm từ khoảng 0,85 xuống khoảng 0,28, cho thấy student khớp hình dạng phân phối teacher hơn trên các minibatch đang học.

Không so loss tổng CE+ULD trực tiếp với CE để kết luận nhánh nào tốt hơn, vì hai mục tiêu có thành phần khác nhau. Cũng không dùng train loss để kết luận chống overfitting. Cần validation loss theo thời gian hoặc thí nghiệm bổ sung.

PubMedQA có 785 optimizer step và rank loss dao động sau khi giảm sớm. Hình chi tiết nằm ở slide dự phòng 20 để tránh kéo dài phần trình bày chính.

Nguồn để kiểm tra:

- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- Notebook, cell 8 (đánh số từ 0), biểu đồ QED loss minibatch.

## Slide 11: Ví dụ định tính trên tập test

Nhịp đề xuất: **6:20–7:05**, 45 giây. Người trình bày đề xuất: Nguyễn Hữu Tâm.

Ca Beijing/Peking: CE trả People’s Republic of China, chọn nhầm thực thể trong ngữ cảnh. ULD trả Peking, khớp gold, tăng 100 điểm Token F1 ở câu này. ID 595996307760943345.

Ca tác giả I Can Only Imagine: CE trả Bart Millard khớp gold, ULD trả Christian rock band MercyMe, chọn tên ban nhạc thay vì người viết. ID -3259277719781782681. Dùng cả ca tốt và ca sai để tránh coi distillation là luôn có lợi.

Ca PubMedQA PMID 18540901 có BERTScore của ULD tăng 6,07 nhưng câu TTN is a risk factor for ADRB2 gene mutations vẫn cần kiểm quan hệ với abstract và gold. Không kết luận đúng y khoa chỉ từ điểm tương đồng cao. Các ca đã chọn không ước lượng tỷ lệ thắng toàn test.

Nguồn để kiểm tra:

- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- evaluation/demo_cases.jsonl, QED IDs 595996307760943345 và -3259277719781782681; PubMedQA PMID 18540901.

## Slide 12: Chi phí huấn luyện hai nhánh student

Nhịp đề xuất: **7:05–7:40**, 35 giây. Người trình bày đề xuất: Nguyễn Hữu Tâm.

QED có CE loop khoảng 30,8 phút và ULD loop 75,8 phút, tỷ số 2,46. PubMedQA có CE 64,4 phút và ULD 152,7 phút, tỷ số 2,37. Thời gian cả pipeline là khoảng 3 giờ 14 phút và 7 giờ 03 phút, bao gồm các giai đoạn ngoài student loop.

Mỗi dataset dùng cùng số optimizer step giữa hai nhánh. Đây là thời gian quan sát của một lượt Kaggle, chưa phải benchmark lặp lại trên nhiều lần chạy.

Trong code ULD có thêm teacher forward và sort toàn bộ từ vựng. Đây là các thành phần có thể góp phần tăng thời gian, nhưng chưa profile để tách phần chi phí của từng thành phần. Không quy tỷ số 2,4 lần hoàn toàn cho riêng một thao tác.

Nguồn để kiểm tra:

- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- students/raw_text/fit/ và students/uld/fit/ train summary; evidence/cell_7.txt.

## Slide 13: So sánh với paper gốc

Nhịp đề xuất: **7:40–8:25**, 45 giây. Người trình bày đề xuất: Nguyễn Hữu Tâm.

Bảng 2 paper: trung bình QED CE 49,34 lên ULD 51,77, tăng 2,43 điểm. Nhóm: CE 54,38 lên ULD 55,56, tăng 1,181 điểm. Cả hai cùng chiều trong thiết lập riêng, nhưng giá trị tuyệt đối không tạo ra một bảng xếp hạng chung.

Nhóm thay teacher Llama/Mistral bằng Qwen2.5, dùng GPT-2 Medium, thích nghi teacher QLoRA, học student bằng LoRA, đổi lambda, batch, scheduler và giới hạn dữ liệu. Mỗi thay đổi có thể ảnh hưởng kết quả, chưa có ablation để gán nguyên nhân riêng.

PubMedQA paper khoảng 28,67 lên 30,06 trong Bảng 2, nhóm khoảng 88,91 lên 88,99 theo metric cài đặt riêng. Cần đồng nhất metric và protocol trước khi trừ hoặc so điểm tuyệt đối. Các bảng chi tiết ở dự phòng 21–24.

Kết luận phù hợp đề thi: tái lập một phần phép đối chứng CE với ULD dưới tài nguyên nhóm, báo cáo kết quả và giải thích những khác biệt có bằng chứng hoặc giả thuyết rõ ràng.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Paper, Bảng 2 trang 8 và Phụ lục G về training settings.
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.

## Slide 14: Ưu điểm và giới hạn của project

Nhịp đề xuất: **8:25–9:00**, 35 giây. Người trình bày đề xuất: Nguyễn Hữu Tâm.

Điểm mạnh là hai nhánh chia sẻ dữ liệu teacher và lịch học, có log/dự đoán/checkpoint để kiểm tra, cùng một demo sinh mới trên CPU. Kiểm tra source_bundle xác nhận các module source khớp bản notebook đã lưu.

Giới hạn chính là một seed, chưa ablation lambda hoặc căn chỉnh token, ULD tốn thêm thời gian và rank loss mất danh tính token. Còn thiếu synthetic train manifest/optimizer state để kiểm tra lại đầy đủ toàn bộ quá trình từ đầu; riêng 39 mẫu bù PubMedQA chưa xác minh nguồn bằng ID.

Ưu tiên tiếp theo là nhiều seed, thống nhất phép chấm với paper, rồi thay từng yếu tố một. Không liệt kê các thí nghiệm chưa chạy như kết quả đã có.

Nguồn để kiểm tra:

- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, pipeline.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- verify_project.py; evidence/demo_robustness_validation.json.

## Slide 15: Demo suy luận trên checkpoint thật

Nhịp đề xuất: **9:00–9:30**, 30 giây. Người trình bày đề xuất: Nguyễn Hữu Tâm.

Sau phần slide sẽ dành khoảng 90 giây trong slot demo/Q&A để chạy giao diện tại http://127.0.0.1:7860. Chọn Beijing, bấm đúng nút Phân tích câu trả lời, so CE và ULD. Nếu còn thời gian, nạp ca tác giả bài hát để thấy ULD vẫn có thể sai.

Chỉ hai student adapter chạy trực tiếp trên cùng backbone GPT-2. Teacher adapter không chạy trên giao diện. Input riêng như câu hỏi thủ đô nước Pháp tạo câu trả lời mới và không tự có nhãn chuẩn để chấm F1/EM.

Xác suất token là xác suất có điều kiện từ model; trung bình hình học loại EOS, chưa hiệu chỉnh thành xác suất cả đáp án đúng. Phần căn cứ tìm chuỗi từ trong context và đối chiếu nhãn nếu có, chưa phải kiểm chứng ngữ nghĩa hay chuỗi suy nghĩ nội bộ.

27 tests đạt. Đã kiểm giao diện với QED, PubMedQA, input tự nhập, lỗi và ngữ cảnh dài. Đây là kiểm tra demo/inference, không phải một lượt huấn luyện GPU mới.

Nguồn để kiểm tra:

- DEMO_README.md; demo_app.py, demo_inference.py, demo_generation.py và demo_explanation.py.
- evidence/demo_robustness_validation.json; evidence/live_demo_history.jsonl.

## Slide 16: Kết luận

Nhịp đề xuất: **9:30–10:00**, 30 giây. Người trình bày đề xuất: Nguyễn Hữu Tâm.

Trả lời câu hỏi nghiên cứu trong phạm vi một lượt seed 42: ULD tăng điểm trung bình trên cả hai bộ, rõ hơn ở QED và nhỏ ở PubMedQA. Cái giá quan sát là thời gian loop khoảng 2,4 lần CE.

Kết quả là tái lập một phần với các thay đổi phù hợp tài nguyên. Nhóm giữ bằng chứng thí nghiệm và phân tích cả ca tăng lẫn giảm. Chưa khẳng định tái lập toàn bộ paper, chưa gán cải thiện cho một nguyên nhân riêng, chưa khái quát sang mọi mô hình hay mọi seed.

Chuyển sang demo và Q&A. Phân công thuyết trình là đề xuất theo đoạn, mỗi thành viên cần trả lời đúng phần việc thực tế của mình, không dùng phân công trình bày để xác nhận lịch sử đóng góp.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.

## Slide 17: Dự phòng: Optimal Transport tổng quát

Dự phòng, chỉ mở khi câu hỏi cần đến.

OT phân bổ khối lượng xác suất qua một kế hoạch π, thỏa tổng theo hàng/cột bằng hai phân phối biên. Mục tiêu tối thiểu hóa tổng π_ij C_ij. Cần chọn chi phí C cụ thể để xác định bài toán.

OT tổng quát có thể đặt hai hỗ trợ khác nhau vào một bài toán vận chuyển, nhưng điều này không tự tạo ánh xạ ngữ nghĩa tốt. Rank L1 đang chạy trong nhóm cần được mô tả đúng theo code và không đồng nhất với một bài toán OT có ma trận mọi chi phí bằng 1.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Paper, Section 3; ckp_uld/modeling.py, uld_loss.

## Slide 18: Dự phòng: rank L1 trong bản triển khai

Dự phòng, chỉ mở khi câu hỏi cần đến.

Code áp dụng softmax, sort giảm dần theo từng vocabulary, pad 0 cho vector ngắn hơn và tính tổng sai khác tuyệt đối. Sort là O(V log V) cho mỗi vị trí, còn các thao tác sau có chi phí tuyến tính theo V.

Nếu mọi C_ij=1 thì tổng π_ij C_ij=1 với các phân phối đã chuẩn hóa. Vì vậy không dùng ma trận này để suy ra một nghiệm OT không tầm thường. Đây là điểm cần tách rõ giữa động lực OT, công thức paper trình bày và phép tính đang được kiểm chứng trong code.

Rank L1 giữ thông tin mức tập trung và độ phẳng của phân phối theo hạng nhưng bỏ token identity. CE cung cấp ràng buộc về token đích.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, pipeline.py và common.py. https://github.com/Chanhhieudo102/HTTM

## Slide 19: Dự phòng: ví dụ rank theo hạng

Dự phòng, chỉ mở khi câu hỏi cần đến.

Hình là ví dụ số giả lập: sau sort teacher [0,65;0,25;0,10], student [0,55;0,45;0]. Tổng L1 bằng 0,40. Có thể minh họa như hai cột xác suất có chiều cao gần nhau hơn sau huấn luyện.

Các cột cùng hạng không nhất thiết là cùng token. Cùng vector sau sort chưa đủ chứng minh hai câu trả lời giống nhau. Phân biệt logits trước softmax với xác suất sau softmax.

Nguồn để kiểm tra:

- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, pipeline.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3

## Slide 20: Dự phòng: loss PubMedQA

Dự phòng, chỉ mở khi câu hỏi cần đến.

Đồ thị loss minibatch của 10.000 đáp án train, 785 optimizer step mỗi nhánh. CE giảm sớm rồi bão hòa, rank L1 giảm sớm và dao động sau đó.

Đáp án dài hơn và lệch token theo vị trí là các giả thuyết có thể kiểm tra bằng ablation. Chưa có kết quả xác nhận đó là nguyên nhân. Không dùng riêng train loss để kết luận tổng quát hóa hay chống overfitting.

Nguồn để kiểm tra:

- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- Notebook cell 8, PubMedQA loss minibatch.

## Slide 21: Dự phòng: cấu hình paper và nhóm

Dự phòng, chỉ mở khi câu hỏi cần đến.

Bảng ghi các thay đổi về teacher/student, dữ liệu, thích nghi teacher, lambda, scheduler, batch và tài nguyên. Các thay đổi cùng xảy ra nên chưa tách được đóng góp từng yếu tố.

PubMedQA train split ban đầu có 10.000 published và 0 PQA-U. 9.961 đáp án đầu hợp lệ, bù 39. Code ưu tiên reserve published trước PQA-U; cần synthetic train manifest cuối để xác minh nguồn 39 mẫu theo ID. Vì vậy chỉ báo số đếm quan sát được và giới hạn kiểm chứng, không gán nguồn cụ thể khi thiếu bằng chứng.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Paper trang 7 và Phụ lục G.
- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, pipeline.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.

## Slide 22: Dự phòng: loss paper và code nhóm

Dự phòng, chỉ mở khi câu hỏi cần đến.

Paper trình bày tổng CE và tổng sai khác theo hạng, λ=1,5 trong kết quả chính. Code nhóm lấy mean(CE + 0,5 × rank L1), trung bình token trong mẫu rồi trung bình mẫu. CE có EOS, rank L1 không có EOS.

Reduction và độ dài chuỗi làm đổi thang loss, nên không thể nói lambda 0,5 tương đương đúng một phần ba tác động của lambda 1,5. Căn chỉnh tới min độ dài theo vị trí chưa phải căn chỉnh ngữ nghĩa.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Paper Eq. 4–5, trang 5–6.
- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, pipeline.py và common.py. https://github.com/Chanhhieudo102/HTTM

## Slide 23: Dự phòng: đối chiếu QED

Dự phòng, chỉ mở khi câu hỏi cần đến.

Các cặp teacher/student trong Bảng 2 đều có mức thay đổi riêng. Trung bình sáu cặp CE 49,34 và ULD 51,77 là phép tóm tắt của paper. Nhóm dùng cặp Qwen/GPT-2 Medium và protocol riêng.

Có thể so hướng cải thiện trong từng cấu hình. Chưa lấy điểm 55,56 của nhóm cao hơn 51,77 để kết luận phương pháp nhóm vượt paper.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Paper Bảng 2, trang 8.
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.

## Slide 24: Dự phòng: đối chiếu PubMedQA

Dự phòng, chỉ mở khi câu hỏi cần đến.

Paper có trung bình CE 28,67 và ULD 30,06 trong Bảng 2. Nhóm có CE 88,9134 và ULD 88,9851 với BERTScore RoBERTa-base layer 10, IDF=False, rescale=False, F1 × 100 trên 500 câu.

Chênh lệch dải điểm có thể chịu ảnh hưởng của cấu hình metric, dữ liệu và generation. Chưa có thí nghiệm đồng nhất để xác định riêng nguyên nhân. Không trừ/xếp hạng các điểm tuyệt đối giữa hai nghiên cứu.

CI95% của delta nhóm [0,0031;0,1485] là bootstrap theo câu test trong một seed. BERTScore không thay thế kiểm tra tính đúng y khoa. Hướng tiếp theo là thống nhất metric, chạy nhiều seed và ablation từng thay đổi.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Paper Bảng 2, trang 8.
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.

## Demo và Q&A trong 5 phút

Dành khoảng 90 giây chạy demo, giữ khoảng 210 giây cho câu hỏi. Trước buổi trình bày cần chạy một lượt nạp model để tránh đưa thời gian cold start vào nhịp demo.

1. Mở http://127.0.0.1:7860 hoặc chạy `start_demo.bat`.
2. Chọn mẫu QED Beijing, bấm **Phân tích câu trả lời**. Đọc CE và ULD, đối chiếu đáp án Peking.
3. Mở phần token, chỉ một token có xác suất thấp/cao và top-5 bước đầu. Phân biệt xác suất token với xác suất đáp án đúng.
4. Nếu còn thời gian, chọn ca tác giả I Can Only Imagine để cho thấy ULD có thể sai. Có thể dùng input mới về thủ đô Pháp với ngữ cảnh Paris để chứng minh sinh mới.
5. Nếu dùng PubMedQA, giữ kết luận ở mức tương đồng văn bản; không nhận định y khoa từ điểm token hay BERTScore.

`demo.py` chỉ đọc bằng chứng lưu. Giao diện suy luận trực tiếp là `demo_app.py`. Nếu có sự cố runtime, nói rõ demo trực tiếp chưa chạy được và dùng bằng chứng lưu như phương án dự phòng, không gọi kết quả lưu là lượt sinh mới.
