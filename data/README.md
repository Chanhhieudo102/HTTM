# Dữ liệu
Đã kèm dữ liệu công khai trong `raw/`: QED train/dev, PQA-L, ground truth test và Parquet train 50k của ULD. `download_manifest.json` ghi nguồn và SHA-256.
Đã dựng lại split seed 42: `prepared_qed_seed42` gồm 7.173/300/1.355 mẫu; `prepared_pubmedqa10k_seed42` gồm 10.000/100/500 mẫu. Kiểm tra trùng ID/câu hỏi/ngữ cảnh giữa các split đều bằng 0 theo phép chuẩn hóa của mã.
Đây là các split prompt dựng lại khi đóng gói, chưa phải snapshot đáp án Qwen tổng hợp cuối cùng của lượt Kaggle cũ. Train PubMedQA nguồn công bố có nhãn của nguồn; pipeline thích nghi Qwen rồi sinh đáp án riêng cho hai student.

Với PubMedQA, log ghi split prompt train ban đầu gồm 10.000 mẫu công bố và 0 PQA-U. Sau sinh và lọc đáp án, còn 9.961 đích hợp lệ; pipeline sinh mẫu dự phòng để bù 39 đích và giữ đủ 10.000 mẫu cho student. Mã `data.py` xếp các mẫu công bố còn lại trước PQA-U trong nguồn dự phòng. Tuy nhiên, chưa có các snapshot synthetic/reserve gốc để xác minh trực tiếp ID và nguồn của 39 đích bù cuối cùng. Số liệu split ban đầu và số liệu tập đích student cuối cùng cần được trình bày riêng.
Để tải lại: `python fetch_public_data.py`. Để dựng lại split: cài thư viện từ requirement.txt rồi chạy `python prepare_dataset.py`.

Mã `ckp_uld/data.py` tải QED và PubMedQA khi chạy pipeline, lọc trùng và lưu JSONL cùng manifest SHA-256 trong `runs/`.
Nguồn QED: https://github.com/google-research-datasets/QED
Nguồn PQA-L: https://github.com/pubmedqa/pubmedqa
Nguồn train 50k và PQA-U được pin revision trong `PQA_50K_SOURCES` của data.py. Config chỉ dùng 10.000 mẫu train.

Đã khôi phục metadata của lượt Kaggle, manifest prompt, prompt test kèm token ID, dự đoán và điểm từng mẫu, bảng tổng hợp, cùng 6 adapter được chọn bằng validation trong `checkpoints/kaggle_output/`. Backbone/tokenizer đúng revision và môi trường suy luận hiện có trên máy; backbone và `.venv` không nằm trong GitHub/ZIP nguồn.

Chưa khôi phục snapshot đáp án tổng hợp train gốc (`teacher_answers.jsonl`, `synthetic_manifest.json`, `reserve_prompts.jsonl`), toàn bộ checkpoint ứng viên và trạng thái optimizer/scheduler/scaler của lượt train gốc. Các adapter đã chọn phục vụ suy luận, không thay thế trạng thái cần để resume nguyên lượt huấn luyện. Khi bổ sung dữ liệu tái lập, giữ nguyên ID, revision và hash, phân biệt snapshot gốc với split dựng lại; loader không thay thế snapshot dữ liệu thực sự đã dùng.
Kiểm tra quyền phân phối/điều kiện nguồn trước khi phát hành. Giữ nguyên ID, revision và SHA-256 để đối chiếu.
