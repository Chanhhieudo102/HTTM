# Universal Logit Distillation — Nhóm 02

Đỗ Chánh Hiếu — 102220016; Nguyễn Hữu Tâm — 102220040.

Tái lập một phần ULD: Qwen2.5-3B-Instruct QLoRA → GPT-2 Medium LoRA, QED và PubMedQA 10k. Bài gốc: https://arxiv.org/abs/2402.12030v3.

## Báo cáo và slide mới nhất

- [Báo cáo Word](deliverables/Bao_cao_ULD_nhom02.docx) và [PDF](deliverables/Bao_cao_ULD_nhom02.pdf): 14 trang theo template, cấu trúc IMRaD, 7 công thức chính trong Methods.
- [Slide PowerPoint](deliverables/Slides_ULD_nhom02.pptx): 16 slide chính cho 10 phút và 8 slide dự phòng ẩn.
- [Giải thích từng slide](docs/GIAI_THICH_SLIDE.md) và [kịch bản demo/Q&A](DEMO_VA_QA.txt).

Các file trong `deliverables/` là bản hoàn thiện hiện tại. `artifact_sources/` chứa nguồn dựng và các bản nền phục vụ truy vết, không thay thế bản hoàn thiện.

## Mở demo suy luận trực tiếp
Trên máy đã chuẩn bị, nhấp đúp `start_demo.bat` và mở http://127.0.0.1:7860. Demo nạp checkpoint thật, cho nhập câu hỏi/ngữ cảnh và sinh mới hai nhánh CE/ULD. Hướng dẫn đầy đủ trong [DEMO_README.md](DEMO_README.md).

QED có gold được chấm Token F1/Exact Match. PubMedQA có đáp án tham chiếu được chấm trực tiếp ROUGE-L và BERTScore trên hai câu trả lời vừa sinh; có thể nhập tham chiếu cho câu riêng. Tham chiếu chỉ phục vụ chấm điểm sau sinh, không đưa vào prompt. Thiếu tham chiếu vẫn chạy suy luận nhưng không đo được độ đúng theo đáp án chuẩn; xác suất token không phải xác suất câu trả lời đúng.

Đã tải adapter được chọn bằng validation: QED CE step 440, ULD step 550; PubMedQA CE/ULD step 157. Backbone và tokenizer đúng revision đã có trên máy. Ba mẫu test sinh mới trên CPU khớp Kaggle ở cả hai nhánh; câu hỏi mới về thủ đô Pháp sinh `Paris`. Bằng chứng ở `evidence/live_demo_validation.json`.

## Những gì có trong project
- `ckp_uld/`: nguồn nguyên bản giải nén từ notebook thực nghiệm của project, không thay thuật toán đã tạo kết quả.
- `notebooks/experiment_with_outputs.ipynb`: notebook gốc, có log và kết quả.
- `configs/`: cấu hình khớp lượt seed 42, lambda 0.5, LR student 4e-5, 5 epoch, batch hiệu dụng 64.
- `evidence/`: số liệu trích từ notebook, log, bảng HTML và hai đồ thị.
- `data/raw/`: dữ liệu công khai đã tải, có SHA-256. `data/prepared_*`: split dựng lại seed 42 với số lượng khớp giao thức, kiểm tra overlap bằng 0.
- `demo.py`: xem số liệu lưu, không chạy inference.
- `demo_app.py`, `demo_inference.py`: giao diện và CLI suy luận thật; `start_demo.bat` mở giao diện.
- `checkpoints/kaggle_output/`: metadata, prompt test, dự đoán gốc và 6 adapter đã chọn từ Kaggle. `checkpoints/models/`: model nền/tokenizer và RoBERTa chấm BERTScore dùng offline, không đưa vào GitHub/ZIP source. Tải lại mô hình chấm điểm bằng `download_demo_metric_model.py`; xem hướng dẫn chuyển máy trong [DEMO_README.md](DEMO_README.md).
- `verify_project.py`: kiểm tra cấu hình, nguồn bundle và bằng chứng, không cần GPU.

## Chạy xem bằng chứng ngay trên CPU
Từ thư mục gốc project, dùng Python 3.11 trở lên:
```sh
python verify_project.py
python demo.py
python -m unittest discover -s tests -v
```
Riêng `demo.py` in kết quả đã lưu. Để suy luận trực tiếp, chạy `demo_app.py` bằng môi trường `.venv` đã cài hoặc dùng `start_demo.bat`. Checkpoint đã chọn, model và output test gốc hiện đã tải; chưa tải toàn bộ trạng thái optimizer hoặc nhãn tổng hợp train của lượt Kaggle cũ.
Project đã có dữ liệu nguồn và split dựng lại. Xem `data/README.md` để phân biệt dữ liệu nguồn này với đáp án tổng hợp Qwen của lượt chạy gốc. Có thể chạy `python fetch_public_data.py` và `python prepare_dataset.py` để tải/dựng lại (bước thứ hai cần pyarrow).

## Chạy thực nghiệm CUDA
Dùng Linux/Kaggle, bật Internet và accelerator **2 GPU Tesla T4**. Để kiểm tra đúng giao thức đã lưu, ưu tiên Kaggle với notebook gốc. Không chạy NCCL hai GPU trên Windows.
1. Tạo môi trường Python tương thích và cài PyTorch CUDA theo GPU đang dùng (Kaggle thường có sẵn).
2. Cài thư viện và kiểm tra accelerator:
```sh
python -m pip install -r requirements.txt
python -c "import torch; print(torch.__version__, torch.cuda.is_available(), torch.cuda.device_count())"
```
3. Kiểm tra toàn pipeline ngắn, gồm pause/resume:
```sh
python -m torch.distributed.run --standalone --nnodes=1 --nproc-per-node=2 --module ckp_uld.kaggle_worker --config configs/qed_smoke.json
```
4. Chạy full lần lượt:
```sh
python -m torch.distributed.run --standalone --nnodes=1 --nproc-per-node=2 --module ckp_uld.kaggle_worker --config configs/qed_full.json
python -m torch.distributed.run --standalone --nnodes=1 --nproc-per-node=2 --module ckp_uld.kaggle_worker --config configs/pubmedqa_full.json
```
Nếu chỉ có một GPU, sao chép config, đặt num_gpus=1 và global_batch_size chia hết cho batch cố định (hoặc dùng auto), rồi dùng `python -m ckp_uld.kaggle_worker --config ...`. Đây là settings khác, cần lưu run name mới và đo lại kết quả.

## Đọc đầu ra / tiếp tục chạy
Mỗi run lưu dưới `runs/<name>/<dataset>/.../<mode>/`; PubMedQA thêm `paper_10k/`. Có `run.json`, revision model, split manifest, checkpoint, kết quả teacher/student và `evaluation/summary.json`. Đọc `evaluation/demo_cases.jsonl` và các file dự đoán để demo inference đã lưu, hoặc dùng notebook để sinh mới.
Chạy lại cùng config để tiếp tục checkpoint; dùng tên run mới khi đổi settings. Không xóa khóa hoặc sửa manifest để ép ghép dữ liệu khác. Smoke đánh giá validation, không được trộn điểm smoke vào bảng full test.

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

## Môi trường và khả năng tái lập

Demo PubMedQA đã chấm ROUGE-L và BERTScore trực tiếp với đáp án tham chiếu. Bộ chấm offline dùng model đã ghim revision, tách khỏi prompt sinh đáp án. [Kiểm chứng tính năng mới](evidence/live_pubmed_scoring_validation.json) gồm 10 cặp điểm notebook, câu trả lời sinh mới, kiểm tra reference và 42 tests đạt; hướng dẫn tải model ở [DEMO_README.md](DEMO_README.md).
Nguồn requirements gốc không pin PyTorch; các thư viện phụ được bổ sung có khoảng phiên bản. Khi chạy thực tế, lưu `python -m pip freeze > environment.lock.txt`, `nvidia-smi`, cùng toàn bộ runtime/model metadata. Không gọi requirements này là lockfile tái lập bit-for-bit.
Nếu cài trên Kaggle có xung đột gradio/diffusers, dùng kernel sạch cho pipeline này và kiểm tra import sau cài. Không dùng kết quả kernel cũ để khẳng định môi trường mới đã chạy đạt.

## Nộp bài
Thư mục `san_pham_nop/02` dành cho báo cáo, slide và github.txt. Nguồn project nằm riêng để đưa lên GitHub. Bổ sung URL repo thật và share cho GV trước hạn 20:00 ngày 13/12/2026 (giờ Việt Nam). Lịch sử commit từ thời điểm này cần phản ánh công việc thực tế; không dựng lại lịch sử giả.

## Báo cáo theo template chính thức
Báo cáo đã áp dụng splnproc2510.docm do nhóm cung cấp. DOCX không chứa macro; PDF xuất trực tiếp từ DOCX có 14 trang. Giữ nguyên styles và khổ/lề của template, bổ sung 7 công thức Equation native trong Methods, 6 bảng và 2 hình loss. Nguồn dựng và bản mẫu gốc ở artifact_sources/. Các script build_report.py cũ chỉ mô tả bản nháp trước khi có template.

## Demo và tài liệu thực nghiệm

Web `demo_app.py` phục vụ nhập câu hỏi/ngữ cảnh và xem hai câu trả lời CE/ULD cùng điểm chất lượng khi có tham chiếu: Token F1/Exact Match cho QED, ROUGE-L/BERTScore cho PubMedQA, cùng xác suất token và thời gian xử lý. Điểm một lượt suy luận không thay thế điểm trung bình toàn test hoặc đánh giá đúng y khoa. Bảng điểm, biểu đồ và giải thích phương pháp nằm trong [tài liệu thực nghiệm offline](docs/ket_qua_thuc_nghiem.html). Chạy `python build_demo_docs.py` để tạo lại tài liệu từ output Kaggle.
