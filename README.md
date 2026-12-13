# Universal Logit Distillation — Nhóm 02

Đỗ Chánh Hiếu — 102220016; Nguyễn Hữu Tâm — 102220040.

Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs. Bài gốc: https://arxiv.org/abs/2402.12030v3.

## Báo cáo và slide mới nhất

- [Báo cáo Word](deliverables/Bao_cao_ULD_nhom02.docx) và [PDF](deliverables/Bao_cao_ULD_nhom02.pdf): 14 trang theo template, cấu trúc IMRaD, 7 công thức chính trong Methods.
- [Slide PowerPoint](deliverables/Slides_ULD_nhom02.pptx): 24 slide 
## Chạy từ terminal

Mở terminal tại thư mục chứa `demo_app.py`. Trên máy Windows đã chuẩn bị sẵn môi trường và model, chạy:

```powershell
.\.venv\Scripts\python.exe demo_app.py --open-browser
```

Web mở tại http://127.0.0.1:7860. Chọn QED hoặc PubMedQA, nhập câu hỏi và đoạn văn, rồi bấm **Phân tích câu trả lời** để xem đáp án CE và CE + ULD. Với đáp án tham chiếu, QED chấm Token F1/Exact Match và PubMedQA chấm ROUGE-L/BERTScore. Điểm xác suất token thể hiện mức tin cậy của mô hình khi chọn từng token. Nhấn `Ctrl+C` trong terminal để dừng web.

### Cài trên máy mới

Dùng Python 3.11. Tạo môi trường, kích hoạt rồi cài các thư viện trong [requirement.txt](requirement.txt). Ví dụ PowerShell cho demo CPU:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install torch==2.9.1 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirement.txt
```

Repo có sẵn sáu adapter được chọn từ Kaggle. Tải backbone, tokenizer và mô hình chấm BERTScore một lần trước khi mở web trên máy mới:

```sh
python download_demo_assets.py models
python download_demo_assets.py scorer
python demo_app.py --open-browser
```

Chạy `python download_demo_assets.py adapters` để đối chiếu sáu adapter với manifest SHA-256 của lượt Kaggle. Lệnh dùng lại các file đã xác minh và chỉ cần tài khoản Kaggle có quyền đọc notebook khi phải tải lại file thiếu hoặc sai hash. Khi đã có đủ model và checkpoint trên máy, demo có thể chạy offline.

### Suy luận trực tiếp trong terminal

```sh
python demo_inference.py --dataset qed --id 595996307760943345
python demo_inference.py --dataset pubmedqa --id 23806388
```

Để dùng câu hỏi riêng, truyền `--question "…"` và `--context-file doan_van.txt`. PubMedQA nhận thêm `--reference-file dap_an.txt` để chấm hai đáp án sau khi sinh. Dùng `--output ket_qua.json` để lưu kết quả.

## Dataset và mã thực nghiệm

- [Dataset và nguồn dữ liệu](data/README.md) gồm dữ liệu gốc, các split seed 42 và manifest SHA-256. Có thể dựng lại bằng `python fetch_public_data.py` rồi `python prepare_dataset.py`.
- [Mã huấn luyện và đánh giá](ckp_uld/) chạy với các cấu hình trong [configs/](configs/). [Notebook thực nghiệm](notebooks/experiment_with_outputs.ipynb) chứa mã và log của lượt chạy.
- Chạy `python build_demo_docs.py` để dựng biểu đồ từ kết quả Kaggle rồi mở `docs/ket_qua_thuc_nghiem.html` trên máy.

### Kiểm tra kết quả đã lưu

Chạy từ thư mục gốc của repo với Python 3.11 trở lên.

```sh
python verify_experiment.py
```

Lệnh đối chiếu mã huấn luyện trong notebook với `ckp_uld/`, kiểm tra tập câu hỏi và đáp án tham chiếu, rồi tính lại điểm trung bình và khoảng tin cậy bootstrap từ `scored.jsonl`. Các kiểm tra dùng thư viện chuẩn Python và chạy offline trên bản đã lưu của [lượt Kaggle gốc](https://www.kaggle.com/code/tmnguynhu/notebookb5e1035912/output).

### Huấn luyện trên Linux/Kaggle

Cấu hình full của nhóm dùng hai GPU Tesla T4. Kích hoạt môi trường có PyTorch CUDA phù hợp, sau đó chạy:

```sh
python -m pip install -r requirement.txt
python -m torch.distributed.run --standalone --nnodes=1 --nproc-per-node=2 --module ckp_uld.kaggle_worker --config configs/qed_full.json
python -m torch.distributed.run --standalone --nnodes=1 --nproc-per-node=2 --module ckp_uld.kaggle_worker --config configs/pubmedqa_full.json
```

Cấu hình ngắn sau kiểm tra pipeline và resume trên hai GPU.

```sh
python -m torch.distributed.run --standalone --nnodes=1 --nproc-per-node=2 --module ckp_uld.kaggle_worker --config configs/qed_smoke.json
```

Mỗi lượt chạy lưu cấu hình, checkpoint và điểm đánh giá dưới `runs/<name>/<dataset>/`. Dùng lại cùng cấu hình để tiếp tục từ checkpoint của lượt đang chạy. Sáu adapter phát hành trong repo phục vụ suy luận. Để tiếp tục nguyên lượt huấn luyện cũ cần cả trạng thái optimizer và scheduler.

## Kết quả báo cáo theo notebook cập nhật

Điểm được tổng hợp lại từ dự đoán và `scored.jsonl` đã lưu, không huấn luyện lại hoặc đổi checkpoint. Notebook cập nhật ở commit `155a168` dùng ROUGE-L F1 × 100 để báo cáo PubMedQA; QED vẫn dùng Token F1. Đối chiếu số liệu, ID và bootstrap nằm trong [evidence/evaluation_update_validation.json](evidence/evaluation_update_validation.json).

|Dataset / metric báo cáo|CE|CE + ULD|Δ ULD − CE (điểm)|CI bootstrap 95%|
|---|---:|---:|---:|---|
|QED Token F1|54.381|55.562|+1.181|[0.521, 1.857]|
|PubMedQA ROUGE-L F1 × 100|23.790|24.051|+0.261|[-0.045, 0.563]|

PubMedQA tăng nhẹ về điểm trung bình ROUGE-L, nhưng CI chứa 0 nên chưa đủ bằng chứng kết luận ULD cải thiện ổn định theo metric này. ROUGE-L dùng `rouge-score` 0.1.2, stemming, F1 × 100. Bootstrap ghép cặp theo mẫu test, 1.000 lần lấy mẫu lại, seed 42; có 1.355 mẫu QED và 500 mẫu PubMedQA. CI chỉ phản ánh biến thiên theo câu test trên một seed huấn luyện, không thay thế nhiều seed.

BERTScore của PubMedQA được giữ như kết quả phụ từ bản đánh giá cũ: CE 88.913, ULD 88.985, Δ +0.072, CI [0.003, 0.149] (roberta-base, layer 10, idf=False, rescale=False, F1 × 100). Đây là metric khác với ROUGE-L. `summary.json` gốc vẫn ghi `primary_metric=bertscore_f1`; metric chọn checkpoint và các adapter không thay đổi. Demo chỉ sinh mới các câu kiểm tra và câu nhập mới, không thay thế một lượt đánh giá lại toàn bộ test hoặc huấn luyện mới.

## Lưu ý khi đối chiếu bài gốc
Nhóm đổi teacher/student, thích nghi teacher bằng QLoRA, giới hạn context và độ dài đáp án, huấn luyện student bằng LoRA và dùng lambda = 0,5. Bảng 2 của bài gốc báo cáo BERTScore cho PubMedQA. Bảng chính của nhóm dùng ROUGE-L F1 × 100, còn checkpoint PubMedQA được chọn theo BERTScore trên validation. Để so sánh điểm tuyệt đối giữa hai nghiên cứu, cần dùng chung tập test, đáp án tham chiếu và cấu hình chấm. Nhóm dùng khoảng cách L1 giữa hai phân phối xác suất đã sắp xếp theo hạng.
Log nguồn ghi **split prompt train ban đầu** của PubMedQA gồm 10.000 mẫu công bố và 0 mẫu PQA-U. Sau khi teacher sinh và lọc đáp án, log còn 9.961 đích hợp lệ, rồi sinh mẫu dự phòng để bù 39 đích và giữ đủ 10.000 mẫu student. Đây là hai giai đoạn khác nhau. Mã ưu tiên các mẫu công bố còn lại trong nguồn dự phòng trước PQA-U; do chưa khôi phục `synthetic_manifest.json`, `teacher_answers.jsonl` và `reserve_prompts.jsonl` của lượt chạy gốc, hiện chưa xác minh trực tiếp ID và nguồn của 39 mẫu bù cuối cùng. Không suy từ split ban đầu rằng tập student cuối không có bù mẫu, cũng không coi bước bù là bằng chứng đã dùng PQA-U. Ví dụ BERTScore tăng ở PMID 18540901 chưa chứng minh câu trả lời đúng y khoa.
