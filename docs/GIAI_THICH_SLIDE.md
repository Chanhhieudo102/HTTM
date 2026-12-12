# Giải thích chi tiết slide ULD, nhóm 02

Bản hiện tại có **16 slide chính cho 10 phút** và **8 slide dự phòng ẩn (17–24)**. Nội dung dài dưới đây dùng để chuẩn bị hoặc trả lời Q&A, không đọc nguyên văn khi trình bày. Thời lượng là nhịp luyện tập đề xuất, chưa phải số đo thuyết trình.

Đỗ Chánh Hiếu (102220016) trình bày đề xuất slide 1–7. Nguyễn Hữu Tâm (102220040) trình bày đề xuất slide 8–16. Phân công trình bày không xác nhận lịch sử đóng góp. Mỗi người cần trả lời đúng phần việc thực tế mình làm.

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

## Kiến thức nền

**Tokenizer** chia văn bản thành token và gán ID. Một token có thể là cả từ, một phần từ hoặc dấu câu. **Logits** là điểm số trước softmax. **Softmax** đổi chúng thành phân phối xác suất có tổng bằng 1.

**Teacher** cung cấp đáp án hoặc tín hiệu phân phối trong huấn luyện. **Student** học từ các tín hiệu đó. **LoRA/QLoRA** giới hạn phần tham số cập nhật để giảm tài nguyên. Kiến thức đi vào adapter student qua tối ưu loss, không phải sao chép trọng số Qwen vào GPT-2.

**Train** dùng cập nhật tham số, **validation** dùng chọn mô hình/cấu hình, **test** dùng đánh giá sau lựa chọn. **Seed** điều khiển ngẫu nhiên. Một seed chưa phản ánh biến thiên của nhiều lần huấn luyện.

**CE** hướng xác suất về token đích. **ULD theo hạng** so các xác suất sau sort và padding, bỏ danh tính token. Project kết hợp CE với ULD. Các số ở slide 3–4 là giả lập có gắn nhãn, không phải số đo checkpoint.

**ROUGE-L F1 × 100** đo mức trùng khớp chuỗi con chung dài nhất theo thứ tự từ giữa đáp án và tham chiếu. F1 kết hợp precision và recall. Ví dụ giả lập: gold “Paris is the capital of France” có 6 từ, đáp án “Paris is France” có 3 từ, chuỗi chung dài nhất có 3 từ. Precision=1, recall=0,5 nên F1≈0,667, tức 66,7 điểm. Chấm điểm này chưa xác nhận câu trả lời có đúng quan hệ ngữ nghĩa hoặc y khoa hay không.

## Cách đọc kết quả hiện tại

QED dùng Token F1. PubMedQA trong bảng chính dùng ROUGE-L F1 × 100: CE 23,790, ULD 24,051, delta +0,261 với CI95% [−0,045;0,563]. CI chứa 0 nên chưa đủ bằng chứng cải thiện dương theo phép bootstrap này.

Checkpoint PubMedQA vẫn chọn bằng BERTScore validation của lượt gốc. Báo cáo ROUGE-L trên cùng dự đoán không chọn lại checkpoint, không sinh lại test và không phải train mới. BERTScore còn là chỉ số phụ. Delta trong cell 9/demo_cases.jsonl vẫn là BERTScore, không được đổi nhãn thành ROUGE-L.

## Slide 1: Câu hỏi nghiên cứu và phạm vi tái lập

Nhịp đề xuất: **0:00–0:20**, 20 giây. Người trình bày đề xuất: Đỗ Chánh Hiếu.

Nhóm nghiên cứu liệu tín hiệu phân phối của teacher có giúp student khác tokenizer tốt hơn khi tài nguyên hạn chế. Đây là thí nghiệm tái lập một phần trên QED và PubMedQA, không phải giới thiệu lại toàn bộ paper.

Nêu cặp Qwen2.5-3B-Instruct và GPT-2 Medium. Teacher là mô hình sinh đáp án huấn luyện và tín hiệu mềm. Student là mô hình nhỏ được cập nhật adapter và tự trả lời khi suy luận.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, experiment.py và common.py. https://github.com/Chanhhieudo102/HTTM

## Slide 2: Teacher truyền kiến thức cho student thế nào?

Nhịp đề xuất: **0:20–0:55**, 35 giây. Người trình bày đề xuất: Đỗ Chánh Hiếu.

Dùng câu Beijing trước đây được gọi là gì, với ngữ cảnh có cụm formerly romanized as Peking. Teacher đọc câu hỏi/ngữ cảnh rồi sinh đáp án Peking. Student dự đoán từng token của đáp án, tính loss rồi optimizer cập nhật adapter LoRA qua nhiều ví dụ.

CE only đã học kiến thức teacher qua văn bản đáp án. CE + ULD nhận cùng văn bản đó và thêm tín hiệu về hình dạng phân phối xác suất. Không sao chép trực tiếp trọng số Qwen sang GPT-2 và không truyền kiến thức chỉ bằng cách lấy file checkpoint teacher.

Ở demo sau huấn luyện chỉ cần student và adapter đã học. Ba giai đoạn minh họa cơ chế, không hàm ý student sẽ nhớ đúng mọi mẫu hoặc luôn vượt teacher.

Nguồn để kiểm tra:

- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, experiment.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.

## Slide 3: CE: học tạo ra đáp án mẫu

Nhịp đề xuất: **0:55–1:35**, 40 giây. Người trình bày đề xuất: Đỗ Chánh Hiếu.

Mô hình sinh từng token, có thể là cả từ hoặc chỉ một phần của từ. Ở một vị trí, nếu token đích có xác suất p thì CE = −ln(p). Với p = 0,1, loss khoảng 2,303. Với p = 0,9, loss khoảng 0,105. Đây là số giả lập để minh họa, không phải số đo từ checkpoint.

Loss thấp hơn nghĩa student đã gán xác suất cao hơn cho token đích trên dữ liệu đang học. Backpropagation tính gradient của loss, optimizer dùng gradient để chỉnh adapter LoRA. Không khẳng định mỗi bước cập nhật đều làm mọi câu tốt hơn.

Trong thí nghiệm nhóm, teacher sinh văn bản đích. Teacher trả lời sai có thể cung cấp nhãn sai. CE học token đích và EOS, chưa ép toàn bộ phân phối student giống teacher.

Nguồn để kiểm tra:

- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, experiment.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3

## Slide 4: ULD: học thêm cách phân bố xác suất

Nhịp đề xuất: **1:35–2:25**, 50 giây. Người trình bày đề xuất: Đỗ Chánh Hiếu.

Tại một vị trí dự đoán, ví dụ giả lập có teacher [0,65; 0,25; 0,10] và student [0,55; 0,45]. Các vector đã sắp giảm dần. Đệm 0 cho student để cùng ba hạng rồi tính sai khác tuyệt đối: 0,10 + 0,20 + 0,10 = 0,40.

Hạng 1 chỉ nghĩa là xác suất lớn nhất, không bảo đảm teacher và student chọn cùng token. Vì sort bỏ danh tính token, CE vẫn cần hướng student tới đáp án cụ thể. Ví dụ hai mô hình đảo xác suất Paris/London có thể cho cùng vector sau sort và rank loss bằng 0.

Loss nhóm = CE + 0,5 × rank L1. Lambda là hệ số, không phải tỷ lệ đóng góp 50%, vì độ lớn hai thành phần và cách reduction khác nhau. Teacher cố định trong giai đoạn distillation. Demo inference không tính loss ULD để tạo đáp án.

Nguồn để kiểm tra:

- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, experiment.py và common.py. https://github.com/Chanhhieudo102/HTTM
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

- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, experiment.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.

## Slide 7: Thiết lập thực nghiệm

Nhịp đề xuất: **3:40–4:25**, 45 giây. Người trình bày đề xuất: Đỗ Chánh Hiếu.

Đọc số mẫu đúng giai đoạn. QED ban đầu có 7.173 prompt train, sau sinh/kiểm tra giữ 7.031 đáp án cho student. Validation 300 và test 1.355. PubMedQA cuối cùng có 10.000 đáp án train, validation 100, test 500.

Log split PubMedQA ban đầu ghi 10.000 mẫu công bố và 0 PQA-U. Sau lượt sinh đầu có 9.961 đáp án hợp lệ, code bù 39 để đủ 10.000. Code ưu tiên reserve published trước PQA-U, nhưng chưa có manifest đáp án train cuối để xác minh nguồn 39 mẫu theo ID. Không khẳng định 39 mẫu là PQA-U.

Teacher QLoRA r=8 học hai epoch, student LoRA r=16 học năm epoch, global batch hiệu dụng 64, learning rate teacher/student 1e−4/4e−5, λ=0,5, seed 42. QED seq/answer cap 384/24 và PubMedQA 512/96. Cấu hình chạy trên hai T4.

Metric báo cáo hiện tại là Token F1 cho QED và ROUGE-L F1 × 100 cho PubMedQA, với rouge_score và use_stemmer=True. ROUGE-L đo trùng khớp chuỗi con chung dài nhất theo thứ tự từ, không xác nhận đúng ngữ nghĩa hay y khoa.

Lựa chọn checkpoint PubMedQA vẫn theo BERTScore validation trong lượt chạy gốc. Đổi metric báo cáo sang ROUGE-L không chọn lại checkpoint, không sinh lại đáp án và không phải lượt train mới. BERTScore RoBERTa-base layer 10, IDF=False, rescale=False vẫn là chỉ số phụ được lưu.

Nguồn để kiểm tra:

- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, experiment.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- Log evidence/cell_5.txt; ckp_uld/experiment.py và data.py, logic lock_teacher_answers và logic bổ sung reserve.
- Notebook commit 155a168, cell 6; evidence/evaluation_update_validation.json, thống kê lại từ scored.jsonl, bootstrap paired 1.000 lần, seed 42.

## Slide 8: Kết quả đánh giá trên tập test

Nhịp đề xuất: **4:25–5:10**, 45 giây. Người trình bày đề xuất: Nguyễn Hữu Tâm.

Chỉ so trong từng cột metric. QED: CE 54,38 và ULD 55,56, teacher QLoRA 74,60. PubMedQA ROUGE-L: teacher base 23,128, teacher QLoRA 27,591, CE 23,790 và ULD 24,051 trên 500 câu test.

Những số ROUGE-L đã có trong các scored.jsonl của cùng đầu ra và checkpoint. Notebook cập nhật chỉ đưa ROUGE-L lên bảng báo cáo, không tạo thêm một lượt huấn luyện hoặc thay trọng số.

Student ULD có ROUGE-L cao hơn student CE trung bình 0,261 điểm, nhưng mức tăng có CI chứa 0 ở slide sau. Chưa kết luận ULD cải thiện rõ trên PubMedQA. Không lấy kết quả trùng từ để xác nhận đáp án y khoa đúng.

Nguồn để kiểm tra:

- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- PubMedQA evaluation/summary.json, metric_settings: roberta-base_L10_no-idf, rescale=False, F1 × 100.
- Notebook commit 155a168, cell 6; evidence/evaluation_update_validation.json, thống kê lại từ scored.jsonl, bootstrap paired 1.000 lần, seed 42.

## Slide 9: Chênh lệch khi bổ sung ULD

Nhịp đề xuất: **5:10–5:45**, 35 giây. Người trình bày đề xuất: Nguyễn Hữu Tâm.

Ghép dự đoán CE/ULD theo cùng ID câu hỏi test rồi bootstrap theo cặp 1.000 lần, seed 42. QED tăng +1,181 điểm Token F1, CI95% [0,521;1,857]. PubMedQA tăng +0,261 điểm ROUGE-L F1, CI95% [−0,045;0,563]. Delta tính trước khi làm tròn.

CI QED nằm hoàn toàn phía dương. CI ROUGE-L của PubMedQA chứa 0, nên chưa đủ bằng chứng cho mức cải thiện dương theo phép bootstrap này. Mức tăng trung bình dương không đồng nghĩa hiệu quả chắc chắn dương.

Hai biểu đồ dùng thang riêng vì Token F1 và ROUGE-L là hai phép chấm khác nhau. Bootstrap phản ánh lấy lại câu hỏi test trong một seed, chưa đo biến thiên giữa các lần train.

BERTScore phụ vẫn có delta +0,0717 và CI khoảng [0,0031;0,1485], nhưng kết luận theo metric báo cáo chính hiện tại phải dùng ROUGE-L với CI chứa 0. Không chuyển nguyên kết luận BERTScore sang ROUGE-L.

Nguồn để kiểm tra:

- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- Mã bootstrap trong ckp_uld/evaluation.py; paired predictions và evaluation/summary.json.
- Notebook commit 155a168, cell 6; evidence/evaluation_update_validation.json, thống kê lại từ scored.jsonl, bootstrap paired 1.000 lần, seed 42.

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

Ca Beijing/Peking: CE trả People’s Republic of China, chọn nhầm thực thể trong ngữ cảnh. ULD trả Peking khớp gold, tăng 100 điểm Token F1 ở câu này. ID 595996307760943345.

Ca tác giả I Can Only Imagine: CE trả Bart Millard khớp gold, ULD trả Christian rock band MercyMe, chọn tên ban nhạc thay vì người viết. ID -3259277719781782681. Dùng cả ca tốt và ca sai để tránh coi distillation là luôn có lợi.

Ca PubMedQA PMID 18540901 có ROUGE-L của ULD tăng +8,070 điểm so với CE khi đối chiếu trực tiếp scored.jsonl. Câu TTN is a risk factor for ADRB2 gene mutations vẫn cần kiểm tra quan hệ với abstract và gold. Trùng chuỗi từ cao chưa chứng minh đúng y khoa.

Giá trị delta +6,073 trong demo_cases.jsonl và cell 9 vẫn là BERTScore phụ. Slide này dùng delta ROUGE-L +8,070 tính từ đúng ID, không đổi nhãn của delta đã lưu. Các ca minh họa không đại diện cho tỷ lệ thắng toàn test.

Nguồn để kiểm tra:

- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- evaluation/demo_cases.jsonl, QED IDs 595996307760943345 và -3259277719781782681; PubMedQA PMID 18540901.
- Notebook commit 155a168, cell 6; evidence/evaluation_update_validation.json, thống kê lại từ scored.jsonl, bootstrap paired 1.000 lần, seed 42.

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

PubMedQA trong paper dùng BERTScore, còn bảng báo cáo hiện tại của nhóm dùng ROUGE-L F1 × 100. Hai phép chấm khác nhau, không trừ hoặc so trực tiếp mức điểm giữa hai nghiên cứu. Checkpoint PubMedQA của nhóm vẫn được chọn bằng BERTScore validation gốc.

Kết luận phù hợp đề thi: tái lập một phần phép đối chứng CE với ULD dưới tài nguyên nhóm. QED có bằng chứng tăng điểm trong seed 42, PubMedQA ROUGE-L mới cho mức tăng trung bình nhỏ với CI chứa 0.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Paper, Bảng 2 trang 8 và Phụ lục G về training settings.
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- Notebook commit 155a168, cell 6; evidence/evaluation_update_validation.json, thống kê lại từ scored.jsonl, bootstrap paired 1.000 lần, seed 42.

## Slide 14: Ưu điểm và giới hạn của project

Nhịp đề xuất: **8:25–9:00**, 35 giây. Người trình bày đề xuất: Nguyễn Hữu Tâm.

Điểm mạnh là hai nhánh chia sẻ dữ liệu teacher và lịch học, có log/dự đoán/checkpoint để kiểm tra, cùng một demo sinh mới trên CPU. Kiểm tra source_bundle xác nhận các module source khớp bản notebook đã lưu.

Giới hạn chính là một seed, chưa ablation lambda hoặc căn chỉnh token, ULD tốn thêm thời gian và rank loss mất danh tính token. ROUGE-L PubMedQA có CI chứa 0. Còn thiếu manifest đáp án train để xác minh nguồn 39 mẫu bù theo ID.

Đổi metric báo cáo chưa làm thay đổi tiêu chí chọn checkpoint gốc. Cần công bố điều này để người đọc phân biệt hiệu quả theo phép chấm mới với một thí nghiệm lựa chọn mô hình mới.

Ưu tiên tiếp theo là nhiều seed, thống nhất phép chấm với paper rồi thay từng yếu tố một. Không liệt kê các thí nghiệm chưa chạy như kết quả đã có.

Nguồn để kiểm tra:

- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, experiment.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- verify_project.py; evidence/demo_robustness_validation.json.
- Notebook commit 155a168, cell 6; evidence/evaluation_update_validation.json, thống kê lại từ scored.jsonl, bootstrap paired 1.000 lần, seed 42.

## Slide 15: Demo suy luận trên checkpoint thật

Nhịp đề xuất: **9:00–9:30**, 30 giây. Người trình bày đề xuất: Nguyễn Hữu Tâm.

Sau phần slide, dùng giao diện tại http://127.0.0.1:7860. QED có nhãn chuẩn thì chấm Token F1/Exact Match. PubMedQA có thể tự nạp tham chiếu của mẫu hoặc nhập đáp án tham chiếu để chấm cả ROUGE-L và BERTScore cho từng nhánh CE/ULD.

Đáp án tham chiếu chỉ dùng sau khi hai student đã sinh câu trả lời, không đưa vào prompt và không đổi việc sinh. Với PubMedQA, dùng tham chiếu đầu tiên, ROUGE-L F1 × 100 với use_stemmer=True và BERTScore RoBERTa-base layer10, IDF=False, rescale=False, F1 × 100. Đây là các quy ước phép chấm đã định nghĩa cho thực nghiệm.

Nếu không có tham chiếu thì chưa đánh giá chất lượng. Khi sửa câu hỏi hoặc ngữ cảnh, demo xóa tham chiếu của mẫu để tránh chấm nhầm nhãn cũ. Với input PubMedQA riêng, chỉ nhập tham chiếu phù hợp nếu muốn xem hai điểm số. Chạy trước một lượt có tham chiếu để nạp mô hình chấm BERTScore trước buổi trình bày.

Chỉ hai student adapter sinh đáp án trên backbone GPT-2. RoBERTa phục vụ BERTScore sau sinh, không phải teacher tạo đáp án. Phần căn cứ đối chiếu từ trong context và nhãn, chưa kiểm chứng ngữ nghĩa. Điểm tương đồng và xác suất token chưa chứng minh đáp án đúng y khoa.

Nguồn để kiểm tra:

- DEMO_README.md; demo_app.py, demo_inference.py, demo_generation.py, demo_metrics.py và demo_explanation.py.
- ckp_uld/evaluation.py, các quy ước ROUGE-L và BERTScore; đáp án tham chiếu chỉ chấm sau khi sinh.
- evidence/live_pubmed_scoring_validation.json, kiểm tra chấm trực tiếp có/không có tham chiếu.

## Slide 16: Kết luận

Nhịp đề xuất: **9:30–10:00**, 30 giây. Người trình bày đề xuất: Nguyễn Hữu Tâm.

Trả lời câu hỏi nghiên cứu trong phạm vi lượt seed 42: QED tăng +1,181 Token F1 với CI dương. PubMedQA tăng trung bình +0,261 ROUGE-L F1 nhưng CI [−0,045;0,563] chứa 0, nên chưa đủ bằng chứng cho cải thiện dương theo phép chấm này.

Cái giá quan sát là thời gian loop khoảng 2,4 lần CE. Đây là tái lập một phần với các thay đổi phù hợp tài nguyên, chưa khái quát sang mọi mô hình hoặc mọi seed.

Báo cáo dùng lại cùng checkpoint và các dự đoán đã lưu. Việc cập nhật ROUGE-L không phải train mới hoặc sinh mới toàn bộ test. BERTScore phụ và tiêu chí chọn checkpoint gốc được giữ riêng để truy vết.

Chuyển sang demo và Q&A. Phân công thuyết trình là đề xuất theo đoạn, mỗi thành viên cần trả lời đúng phần việc thực tế của mình.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- Notebook commit 155a168, cell 6; evidence/evaluation_update_validation.json, thống kê lại từ scored.jsonl, bootstrap paired 1.000 lần, seed 42.

## Slide 17: Dự phòng: Optimal Transport tổng quát

Dự phòng, chỉ mở khi Q&A cần đến.

OT phân bổ khối lượng xác suất qua một kế hoạch π, thỏa tổng theo hàng/cột bằng hai phân phối biên. Mục tiêu tối thiểu hóa tổng π_ij C_ij. Cần chọn chi phí C cụ thể để xác định bài toán.

OT tổng quát có thể đặt hai hỗ trợ khác nhau vào một bài toán vận chuyển, nhưng điều này không tự tạo ánh xạ ngữ nghĩa tốt. Rank L1 đang chạy trong nhóm cần được mô tả đúng theo code và không đồng nhất với một bài toán OT có ma trận mọi chi phí bằng 1.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Paper, Section 3; ckp_uld/modeling.py, uld_loss.

## Slide 18: Dự phòng: rank L1 trong bản triển khai

Dự phòng, chỉ mở khi Q&A cần đến.

Code áp dụng softmax, sort giảm dần theo từng vocabulary, pad 0 cho vector ngắn hơn và tính tổng sai khác tuyệt đối. Sort là O(V log V) cho mỗi vị trí, còn các thao tác sau có chi phí tuyến tính theo V.

Nếu mọi C_ij=1 thì tổng π_ij C_ij=1 với các phân phối đã chuẩn hóa. Vì vậy không dùng ma trận này để suy ra một nghiệm OT không tầm thường. Đây là điểm cần tách rõ giữa động lực OT, công thức paper trình bày và phép tính đang được kiểm chứng trong code.

Rank L1 giữ thông tin mức tập trung và độ phẳng của phân phối theo hạng nhưng bỏ token identity. CE cung cấp ràng buộc về token đích.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, experiment.py và common.py. https://github.com/Chanhhieudo102/HTTM

## Slide 19: Dự phòng: ví dụ rank theo hạng

Dự phòng, chỉ mở khi Q&A cần đến.

Hình là ví dụ số giả lập: sau sort teacher [0,65;0,25;0,10], student [0,55;0,45;0]. Tổng L1 bằng 0,40. Có thể minh họa như hai cột xác suất có chiều cao gần nhau hơn sau huấn luyện.

Các cột cùng hạng không nhất thiết là cùng token. Cùng vector sau sort chưa đủ chứng minh hai câu trả lời giống nhau. Phân biệt logits trước softmax với xác suất sau softmax.

Nguồn để kiểm tra:

- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, experiment.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3

## Slide 20: Dự phòng: loss PubMedQA

Dự phòng, chỉ mở khi Q&A cần đến.

Đồ thị loss minibatch của 10.000 đáp án train, 785 optimizer step mỗi nhánh. CE giảm sớm rồi bão hòa, rank L1 giảm sớm và dao động sau đó.

Đáp án dài hơn và lệch token theo vị trí là các giả thuyết có thể kiểm tra bằng ablation. Chưa có kết quả xác nhận đó là nguyên nhân. Không dùng riêng train loss để kết luận tổng quát hóa hay chống overfitting.

Nguồn để kiểm tra:

- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- Notebook cell 8, PubMedQA loss minibatch.

## Slide 21: Dự phòng: cấu hình paper và nhóm

Dự phòng, chỉ mở khi Q&A cần đến.

Bảng ghi các thay đổi về teacher/student, dữ liệu, thích nghi teacher, lambda, scheduler, batch và tài nguyên. Các thay đổi cùng xảy ra nên chưa tách được đóng góp từng yếu tố.

PubMedQA train split ban đầu có 10.000 published và 0 PQA-U. 9.961 đáp án đầu hợp lệ, bù 39. Code ưu tiên reserve published trước PQA-U; cần synthetic train manifest cuối để xác minh nguồn 39 mẫu theo ID. Vì vậy chỉ báo số đếm quan sát được và giới hạn kiểm chứng, không gán nguồn cụ thể khi thiếu bằng chứng.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Paper trang 7 và Phụ lục G.
- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, experiment.py và common.py. https://github.com/Chanhhieudo102/HTTM
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.

## Slide 22: Dự phòng: loss paper và code nhóm

Dự phòng, chỉ mở khi Q&A cần đến.

Paper trình bày tổng CE và tổng sai khác theo hạng, λ=1,5 trong kết quả chính. Code nhóm lấy mean(CE + 0,5 × rank L1), trung bình token trong mẫu rồi trung bình mẫu. CE có EOS, rank L1 không có EOS.

Reduction và độ dài chuỗi làm đổi thang loss, nên không thể nói lambda 0,5 tương đương đúng một phần ba tác động của lambda 1,5. Căn chỉnh tới min độ dài theo vị trí chưa phải căn chỉnh ngữ nghĩa.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Paper Eq. 4–5, trang 5–6.
- Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, experiment.py và common.py. https://github.com/Chanhhieudo102/HTTM

## Slide 23: Dự phòng: đối chiếu QED

Dự phòng, chỉ mở khi Q&A cần đến.

Các cặp teacher/student trong Bảng 2 đều có mức thay đổi riêng. Trung bình sáu cặp CE 49,34 và ULD 51,77 là phép tóm tắt của paper. Nhóm dùng cặp Qwen/GPT-2 Medium và protocol riêng.

Có thể so hướng cải thiện trong từng cấu hình. Chưa lấy điểm 55,56 của nhóm cao hơn 51,77 để kết luận phương pháp nhóm vượt paper.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Paper Bảng 2, trang 8.
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.

## Slide 24: Dự phòng: PubMedQA dùng hai thước đo khác nhau

Dự phòng, chỉ mở khi Q&A cần đến.

Paper có CE 28,67 và ULD 30,06 theo BERTScore trong Bảng 2. Nhóm hiện báo CE 23,790 và ULD 24,051 theo ROUGE-L F1 × 100. Hai hàng dùng metric khác nhau nên không so điểm tuyệt đối và không lấy hiệu giữa hai nghiên cứu.

ROUGE-L của nhóm dùng rouge_score, use_stemmer=True trên 500 câu. Delta +0,26053 điểm, CI95% [−0,04468;0,56262] từ 1.000 bootstrap paired theo câu test, seed 42. CI chứa 0 nên chưa đủ bằng chứng cho cải thiện dương.

Checkpoint PubMedQA vẫn được lựa chọn bằng BERTScore validation của lượt gốc. Không chọn lại checkpoint hoặc train lại khi đổi bảng báo cáo. BERTScore phụ vẫn là CE 88,9134 và ULD 88,9851, delta +0,0717, CI [0,0031;0,1485] trong cấu hình RoBERTa-base layer 10, IDF=False, rescale=False.

Cell 9 và demo_cases.jsonl vẫn có delta BERTScore phụ. Muốn báo một ca theo ROUGE-L phải lấy đúng scored.jsonl theo ID. Không gọi trùng từ hoặc điểm tương đồng là kiểm chứng y khoa.

Nguồn để kiểm tra:

- Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3
- Paper Bảng 2, trang 8.
- Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.
- Notebook commit 155a168, cell 6; evidence/evaluation_update_validation.json, thống kê lại từ scored.jsonl, bootstrap paired 1.000 lần, seed 42.

## Demo và Q&A trong 5 phút

Dành khoảng 90 giây chạy demo, giữ khoảng 210 giây cho câu hỏi. Chạy trước một lượt để nạp model.

1. Mở http://127.0.0.1:7860 hoặc chạy `start_demo.bat`.
2. Chọn mẫu QED Beijing, bấm **Phân tích câu trả lời**. Đọc CE và ULD rồi đối chiếu đáp án Peking.
3. Mở phần token, chỉ một xác suất và top-5 bước đầu. Phân biệt xác suất token với xác suất đáp án đúng.
4. Nếu còn thời gian, chọn ca tác giả I Can Only Imagine để thấy ULD có thể sai. Có thể nhập câu mới về thủ đô Pháp với ngữ cảnh Paris để chứng minh sinh mới.
5. Với PubMedQA, dùng tham chiếu của mẫu hoặc nhập tham chiếu phù hợp để chấm ROUGE-L/BERTScore sau sinh cho cả CE/ULD. Không có tham chiếu thì chưa đánh giá chất lượng. Tham chiếu không đưa vào prompt; căn cứ và tương đồng văn bản chưa phải kiểm chứng y khoa.

`demo.py` chỉ đọc bằng chứng lưu. Giao diện inference là `demo_app.py`. Nếu có sự cố và dùng kết quả lưu, nói rõ đó là bằng chứng của lượt trước, không gọi là sinh mới.
