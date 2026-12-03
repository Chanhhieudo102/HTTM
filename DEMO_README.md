# Demo suy luận trực tiếp — Nhóm 02

## Mở demo trên máy hiện tại

Nhấp đúp `start_demo.bat`, hoặc truy cập http://127.0.0.1:7860 khi server đang chạy. Demo chỉ mở trên máy này, không công khai Internet.

1. Chọn QED hoặc PubMedQA và một mẫu test.
2. Bấm **Sinh câu trả lời mới** để chạy hai adapter thực tế trên cùng prompt.
3. Đọc kết quả CE, ULD và đáp án tham chiếu. Mở **Chi tiết lượt chạy và bản Kaggle** để xem step, thời gian và dự đoán gốc.
4. Có thể sửa câu hỏi/ngữ cảnh rồi sinh lại. Câu nhập mới không được gán gold hoặc điểm của mẫu test cũ.

Lần đầu nạp mô hình mất khoảng 7,5 giây trên máy đã kiểm tra. Các lượt QED đã đo khoảng 1–4 giây cho hai nhánh sau khi nạp. PubMedQA dài có thể mất khoảng 16 giây. Các thời gian này là phép đo trên CPU máy này, không phải thời gian trong báo cáo huấn luyện T4.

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

Đã kiểm tra trên giao diện việc đổi dataset, sinh QED/PubMedQA và nhập ngữ cảnh mới. Log mỗi lượt ở `evidence/live_demo_history.jsonl` có timestamp, checkpoint step, thời gian và nội dung sinh.

QED chấm Token F1/Exact Match trực tiếp nếu có gold. Demo không tính lại BERTScore trực tiếp; BERTScore gốc vẫn nằm trong output Kaggle. Điểm BERTScore không thay thế đánh giá tính đúng y khoa.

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

`requirements-demo-lock.txt` ghi phiên bản môi trường đã chạy. `requirements-demo.txt` là bộ yêu cầu cài đặt cho demo. Mã thực nghiệm huấn luyện gốc và các số liệu báo cáo không bị thay đổi bởi demo CPU này.
