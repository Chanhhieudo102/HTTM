# Demo suy luận trực tiếp — Nhóm 02

## Mở demo trên máy hiện tại

Nhấp đúp `start_demo.bat`, hoặc truy cập http://127.0.0.1:7860 khi server đang chạy. Demo chỉ mở trên máy này, không công khai Internet.

1. Chọn QED hoặc PubMedQA và một câu hỏi mẫu, hoặc sửa trực tiếp câu hỏi/ngữ cảnh.
2. Bấm **Phân tích câu trả lời** để chạy hai adapter trên cùng đầu vào.
3. Xem hai câu trả lời CE và CE + ULD. Khi sửa đầu vào, các câu trả lời cũ được xóa để tránh nhầm.

Khi bắt đầu một lượt chạy, demo xóa kết quả cũ và tạm khóa bộ mô hình, mẫu, ô nhập và các nút thao tác. Sau khi xử lý xong hoặc gặp lỗi được xử lý, demo mở lại các điều khiển để tiếp tục sử dụng. Nếu đầu vào hiện tại khác đầu vào của lượt vừa hoàn tất, demo bỏ kết quả đó thay vì hiển thị đáp án cũ dưới câu hỏi mới.

Có thể nạp lại mẫu đang chọn để khôi phục câu hỏi/ngữ cảnh sau khi chỉnh sửa, hoặc xóa đầu vào để nhập câu riêng. Bỏ chọn mẫu không gây lỗi và không tự gán đáp án chuẩn cho câu nhập riêng.

Nếu ngữ cảnh vượt giới hạn mô hình, demo thông báo đã rút gọn và cho mở phần văn bản thực sự được đưa vào cả hai nhánh. Phần đối chiếu căn cứ cũng dùng chính phần văn bản này.

## Điểm số trong demo

- **Xác suất token TB:** trung bình hình học của xác suất có điều kiện của các token nội dung thực sự được sinh, không tính EOS. Công thức: `exp(mean(log p(token_t | prompt, token_<t)))`. Không phải xác suất câu trả lời đúng và chưa được hiệu chỉnh độ tin cậy. Không dùng chỉ số này để kết luận mô hình nào chính xác hơn.
- **Token F1, Exact Match:** chấm trực tiếp theo hàm gốc khi mẫu QED có gold. Câu nhập riêng và PubMedQA hiện chưa có điểm chất lượng trực tiếp; giao diện hiển thị “Chưa có”.
- **Chi tiết token:** xác suất mỗi token đã chọn; top 5 ứng viên và entropy ở bước đầu. Đây là dấu vết giải mã, không phải chuỗi lý giải nội bộ hoặc bằng chứng tính đúng của đáp án.
- **Thời gian:** thanh thông tin hiển thị thời gian xử lý engine (`response_seconds`) và số token đầu vào/đầu ra của từng nhánh. Thời gian này gồm nạp mô hình nếu cần, sinh hai câu trả lời và xử lý scores, không gồm chờ hàng đợi hoặc vẽ giao diện trên trình duyệt. Các thẻ CE/ULD có thời gian sinh và phân tích riêng từng nhánh. Các phép đo cũ trước khi bổ sung scores không phải chuẩn tốc độ cho giao diện mới.

`demo_generation.py` dùng cùng prompt, EOS, giới hạn token và cấu hình greedy như `ckp_uld.modeling.generate_batch`, bổ sung `output_scores=True`. Đã kiểm tra hai đường sinh trả cùng prediction, generated_tokens và hit_length_limit trên cả QED/PubMedQA. Không thay đổi mã huấn luyện, checkpoint hoặc kết quả thực nghiệm.

## Tài liệu và kết quả thực nghiệm

Web phục vụ nhập đầu vào, xem câu trả lời và phân tích riêng lượt suy luận hiện tại. Các bảng điểm, biểu đồ thực nghiệm, đường loss và minh họa phương pháp nằm trong [docs/ket_qua_thuc_nghiem.html](docs/ket_qua_thuc_nghiem.html), mở trực tiếp bằng trình duyệt, không cần chạy server. Báo cáo IMRaD vẫn là tài liệu phân tích chính.

`demo_visuals.py` chỉ dùng để tạo biểu đồ tài liệu; giao diện web không import mô-đun này. Log kỹ thuật và đối chiếu Kaggle vẫn lưu trong `evidence/live_demo_history.jsonl`.

## Checkpoint thật đã tải

Nguồn: https://www.kaggle.com/code/tmnguynhu/notebookb5e1035912/output

| Dataset | CE only | CE + ULD | Teacher QLoRA |
|---|---:|---:|---:|
| QED | step 440 | step 550 | step 113 |
| PubMedQA 10k | step 157 | step 157 | step 157 |

Đây là checkpoint được chọn bằng validation trong `students/*/result.json`, không mặc định là bước cuối. Adapter và metadata nằm trong `checkpoints/kaggle_output/`; SHA-256 trong `checkpoints/download_manifest.json`.

GPT-2 Medium dùng revision `6dcaa7a952f72f9298047fd5137cd6e4f05f41da`. Tokenizer Qwen2.5 dùng revision `aa8e72537993ba99e69dfaafa59ed015b17504d1`. Trọng số nền và tokenizer đã tải trong `checkpoints/models/`, có manifest riêng. Với mẫu test, demo dùng đúng `prompt_ids` được lưu từ Kaggle. Với câu nhập mới, demo dùng hàm `fit_prompt` gốc và cả hai tokenizer.

Demo nạp một backbone GPT-2 và chuyển giữa bốn adapter bằng PEFT. Teacher adapter đã tải để lưu chứng cứ và dùng khi cần môi trường teacher, nhưng giao diện hiện tại chỉ chạy trực tiếp hai student. Kết quả teacher trong file Kaggle là kết quả lưu, không phải một teacher đang chạy trên CPU.

## Kiểm tra đã thực hiện

`evidence/live_demo_validation.json` ghi các kết quả **sinh mới** trên CPU:

- QED, Beijing: CE trả `People 's Republic of China`, ULD trả `Peking`, khớp Kaggle cả hai nhánh.
- QED, tác giả *I Can Only Imagine*: CE trả `Bart Millard`, ULD trả `Christian rock band MercyMe`, khớp Kaggle cả hai nhánh. Đây là ca ULD sai.
- PubMedQA PMID 23806388: cả hai dự đoán sinh mới khớp bản Kaggle.
- Câu nhập mới về thủ đô nước Pháp: cả hai nhánh trả `Paris`; không lấy câu trả lời từ file kết quả lưu.

Engine đã được kiểm tra với QED/PubMedQA và ngữ cảnh nhập mới. Log mỗi lượt ở `evidence/live_demo_history.jsonl` có timestamp, checkpoint step, thời gian và nội dung sinh.

Kiểm tra độ ổn định của phiên bản hiện tại được ghi tại `evidence/demo_robustness_validation.json`: xóa kết quả cũ, khóa/mở lại điều khiển, đầu vào rỗng, chọn/xóa/nạp lại mẫu và khôi phục sau lỗi. Chạy kiểm thử bằng `.venv/Scripts/python.exe -m unittest discover -s tests -v`; kiểm tra tính toàn vẹn dữ liệu và mã thực nghiệm bằng `.venv/Scripts/python.exe verify_project.py`.

Engine lưu Token F1/Exact Match trong log nếu QED có gold; web hiển thị các điểm này cùng câu trả lời, xác suất token và phần đối chiếu căn cứ. Câu nhập riêng không có gold được ghi “Chưa có” ở điểm chất lượng. Demo không tính lại BERTScore trực tiếp; BERTScore gốc vẫn nằm trong output Kaggle. Điểm BERTScore không thay thế đánh giá tính đúng y khoa.

## Chạy bằng terminal

```powershell
.venv/Scripts/python.exe demo_inference.py --dataset qed --id 595996307760943345
.venv/Scripts/python.exe validate_live_demo.py
.venv/Scripts/python.exe demo_app.py --open-browser
```

Mặc định CPU dùng 4 thread; có thể đặt biến `DEMO_THREADS` trước khi chạy. Nếu PyTorch hỗ trợ CUDA và máy có GPU, engine dùng CUDA. Môi trường cài sẵn trên máy hiện tại là PyTorch CPU, vì vậy chuyển sang GPU cần cài đúng bản PyTorch CUDA.

## Mang demo sang máy khác

Project ZIP chứa source, metadata và adapter đã chọn; không chứa `.venv` và backbone 1,52 GB.

1. Dùng Python 3.11 và chạy `setup_demo.ps1` để tạo môi trường riêng.
2. Sao chép thư mục `checkpoints/models/` từ máy hiện tại để dùng offline, hoặc cài `requests` rồi chạy `download_demo_models.py` để tải lại đúng revision.
3. Chạy `start_demo.bat`. Sau khi cài đủ thư viện và tải đủ model/tokenizer, suy luận không cần Internet.

Nếu cần tải lại adapter, cài Kaggle CLI và dùng tài khoản có quyền đọc notebook rồi chạy `download_demo_checkpoints.py`. Script không nhúng API key; tuyệt đối không đưa thông tin đăng nhập Kaggle vào repo.

`requirements-demo-lock.txt` ghi phiên bản môi trường đã chạy. `requirements-demo.txt` cố định Gradio 6.17.3 đã kiểm tra để khớp API giao diện hiện tại; không dùng Gradio 5 với mã demo này. Mã thực nghiệm huấn luyện gốc và các số liệu báo cáo không bị thay đổi bởi demo CPU này.

Kiểm chứng giao diện có scores: `evidence/scored_demo_validation.json`. Mã giao diện và thẻ kết quả: `demo_ui.py`; không thêm thư viện mới.

## Giải thích và căn cứ của đáp án

Mỗi thẻ kết quả có phần đối chiếu ngữ cảnh: tìm nguyên chuỗi từ của đáp án, bỏ qua chữ hoa và dấu câu, trích đoạn xung quanh rồi tô nổi cụm từ tìm được. Với QED có gold, phần này chỉ rõ đáp án khớp/chưa khớp nhãn chuẩn và trích thêm vị trí nhãn chuẩn nếu có. Không tìm thấy chuỗi từ không đồng nghĩa mô hình sai: câu trả lời có thể là diễn đạt lại.

Đây là đối chiếu từ văn bản bằng `demo_explanation.py`, không phải một mô hình sinh lý giải mới, chuỗi suy nghĩ nội bộ hoặc kiểm chứng ngữ nghĩa. Cụm đáp án xuất hiện trong ngữ cảnh chưa đủ chứng minh nó đáp ứng đúng quan hệ được hỏi. Phân tích dùng đúng `context_used` của engine và không thay đổi câu trả lời hay điểm số.
