# Universal Logit Distillation — Nhóm 02

Đỗ Chánh Hiếu (102220016) và Nguyễn Hữu Tâm (102220040)

Trường Đại học Bách khoa Đà Nẵng, Việt Nam · Học phần Các hệ thống thông minh

Nhóm tái lập một phần bài báo [Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs](https://arxiv.org/abs/2402.12030v3). Hai phiên bản GPT-2 Medium học từ cùng đáp án do Qwen2.5-3B-Instruct sinh trên QED và PubMedQA. Nhóm so sánh CE với CE + ULD để đo ảnh hưởng của ULD đến chất lượng câu trả lời và thời gian huấn luyện.

## Báo cáo và slide mới nhất

- [Báo cáo Word](deliverables/Bao_cao_ULD_nhom02.docx) và [bản PDF](deliverables/Bao_cao_ULD_nhom02.pdf) gồm 14 trang theo cấu trúc IMRaD và mẫu SPLNPROC.
- [Bài trình chiếu PowerPoint](deliverables/Slides_ULD_nhom02.pptx) gồm 24 slide. Hoạt ảnh minh họa KL và ULD đã được nhúng ở slide 6 và 14. [Mã nguồn Manim](deliverables/minh_hoa_manim.py) dùng để dựng lại hai hoạt ảnh.

## Chạy từ terminal

Mở terminal tại thư mục chứa `demo_app.py`. Trên máy Windows đã chuẩn bị sẵn môi trường và model, chạy:

```powershell
.\.venv\Scripts\python.exe demo_app.py --open-browser
```

Web mở tại http://127.0.0.1:7860. Nếu cổng 7860 đang được dùng, thêm `--port 7861` vào lệnh trên. Nhấn `Ctrl+C` trong terminal để dừng web.

1. Chọn **QED** hoặc **PubMedQA**, sau đó chọn câu mẫu hoặc nhập câu hỏi và ngữ cảnh.
2. Bấm **Phân tích câu trả lời** để so sánh đáp án của CE và CE + ULD. Xác suất của từng token cho biết mô hình ưu tiên token đó đến mức nào. Xác suất cao chưa đảm bảo câu trả lời đúng.
3. Khi có đáp án tham chiếu, demo chấm Token F1 và Exact Match cho QED, ROUGE-L và BERTScore cho PubMedQA.

**Thử tiếng Việt.** Cuối danh sách QED có hai câu gắn nhãn `[Tiếng Việt]` về thủ đô của Pháp và năm thành lập câu lạc bộ. Nhóm chọn hai câu mà cả hai mô hình trả lời đúng trong 10 câu tự soạn. Các ví dụ này nằm ngoài tập kiểm thử QED. Nếu sửa câu hỏi hoặc ngữ cảnh, demo sẽ bỏ đáp án tham chiếu của mẫu cũ.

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

Nếu cần khôi phục adapter, dùng tài khoản Kaggle có quyền đọc notebook và chạy `python download_demo_assets.py adapters`. Khi đã có đủ model và checkpoint trên máy, demo có thể chạy offline.

### Suy luận trực tiếp trong terminal

```sh
python demo_inference.py --dataset qed --id 595996307760943345
python demo_inference.py --dataset qed --id VI02
python demo_inference.py --dataset qed --id VI04
python demo_inference.py --dataset pubmedqa --id 23806388
```

Để dùng câu hỏi riêng, truyền `--question "…"` và `--context-file doan_van.txt`. PubMedQA nhận thêm `--reference-file dap_an.txt` để chấm hai đáp án sau khi sinh. Dùng `--output ket_qua.json` để lưu kết quả.

## Dataset và mã thực nghiệm

- [Dataset và nguồn dữ liệu](data/README.md) gồm dữ liệu gốc, các split seed 42 và manifest SHA-256. Có thể dựng lại bằng `python fetch_public_data.py` rồi `python prepare_dataset.py`.
- [Mã huấn luyện và đánh giá](ckp_uld/) chạy với các cấu hình trong [configs/](configs/). [Notebook thực nghiệm](notebooks/experiment_with_outputs.ipynb) chứa mã và log của lượt chạy.
- Chạy `python build_demo_docs.py` để dựng biểu đồ từ kết quả Kaggle rồi mở `docs/ket_qua_thuc_nghiem.html` trên máy.

### Huấn luyện trên Linux/Kaggle

Cấu hình full của nhóm dùng hai GPU Tesla T4. Kích hoạt môi trường có PyTorch CUDA phù hợp, sau đó chạy:

```sh
python -m pip install -r requirement.txt
python -m torch.distributed.run --standalone --nnodes=1 --nproc-per-node=2 --module ckp_uld.kaggle_worker --config configs/qed_full.json
python -m torch.distributed.run --standalone --nnodes=1 --nproc-per-node=2 --module ckp_uld.kaggle_worker --config configs/pubmedqa_full.json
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
Nhóm đổi teacher/student, thích nghi teacher bằng QLoRA, giới hạn context/answer, LoRA student và lambda=0.5. Khi đối chiếu PubMedQA với bài gốc, dùng ROUGE-L và kiểm tra cả giao thức dữ liệu, sinh đáp án và cấu hình metric; BERTScore 88.xx là số liệu phụ với thang đo khác. Không gọi rank L1 là nghiệm OT với ma trận mọi chi phí đều bằng 1.
Log nguồn ghi **split prompt train ban đầu** của PubMedQA gồm 10.000 mẫu công bố và 0 mẫu PQA-U. Sau khi teacher sinh và lọc đáp án, log còn 9.961 đích hợp lệ, rồi sinh mẫu dự phòng để bù 39 đích và giữ đủ 10.000 mẫu student. Đây là hai giai đoạn khác nhau. Mã ưu tiên các mẫu công bố còn lại trong nguồn dự phòng trước PQA-U; do chưa khôi phục `synthetic_manifest.json`, `teacher_answers.jsonl` và `reserve_prompts.jsonl` của lượt chạy gốc, hiện chưa xác minh trực tiếp ID và nguồn của 39 mẫu bù cuối cùng. Không suy từ split ban đầu rằng tập student cuối không có bù mẫu, cũng không coi bước bù là bằng chứng đã dùng PQA-U. Ví dụ BERTScore tăng ở PMID 18540901 chưa chứng minh câu trả lời đúng y khoa.
