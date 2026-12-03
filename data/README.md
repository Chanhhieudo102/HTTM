# Dữ liệu
Đã kèm dữ liệu công khai trong `raw/`: QED train/dev, PQA-L, ground truth test và Parquet train 50k của ULD. `download_manifest.json` ghi nguồn và SHA-256.
Đã dựng lại split seed 42: `prepared_qed_seed42` gồm 7.173/300/1.355 mẫu; `prepared_pubmedqa10k_seed42` gồm 10.000/100/500 mẫu. Kiểm tra trùng ID/câu hỏi/ngữ cảnh giữa các split đều bằng 0 theo phép chuẩn hóa của mã.
Đây là dữ liệu dựng lại khi đóng gói, chưa phải bản đáp án Qwen sinh từ checkpoint Kaggle cũ. Train PubMedQA nguồn công bố có nhãn của nguồn; pipeline sẽ thích nghi Qwen rồi sinh đáp án riêng cho hai student.
Để tải lại: `python fetch_public_data.py`. Để dựng lại split: cài pyarrow từ requirements rồi chạy `python prepare_dataset.py`.

Mã `ckp_uld/data.py` tải QED và PubMedQA khi chạy pipeline, lọc trùng và lưu JSONL cùng manifest SHA-256 trong `runs/`.
Nguồn QED: https://github.com/google-research-datasets/QED
Nguồn PQA-L: https://github.com/pubmedqa/pubmedqa
Nguồn train 50k và PQA-U được pin revision trong `PQA_50K_SOURCES` của data.py. Config chỉ dùng 10.000 mẫu train.

Chưa có bản dataset sau xử lý và checkpoint của lượt Kaggle gốc trong đầu vào. Để đáp ứng yêu cầu GV có dataset, sau khi chạy hoặc tải lại output Kaggle, đưa các thư mục `splits/`, `prompts/`, `synthetic/` (theo tên thực tế trong output), manifest và hướng dẫn truy cập vào release GitHub hoặc Git LFS. Không commit model backbone và không coi loader là thay thế bản snapshot dữ liệu đã dùng.
Kiểm tra quyền phân phối/điều kiện nguồn trước khi phát hành. Giữ nguyên ID, revision và SHA-256 để đối chiếu.
