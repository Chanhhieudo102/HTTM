# Đối chiếu kết quả thực nghiệm

- [Kết quả QED và PubMedQA](evaluation_update_validation.json) ghi điểm trung bình, số mẫu và khoảng tin cậy bootstrap tính từ các tệp `scored.jsonl` của lượt chạy Kaggle. Báo cáo dùng Token F1 cho QED và ROUGE-L F1 × 100 cho PubMedQA. Nhóm chọn checkpoint PubMedQA theo BERTScore trên tập validation.
- [Kiểm tra chấm điểm PubMedQA](live_pubmed_scoring_validation.json) đối chiếu điểm ROUGE-L và BERTScore của 10 cặp dự đoán đã lưu, đồng thời ghi kết quả thử với câu nhập riêng.
- Hai biểu đồ loss của [QED](cell8_1.png) và [PubMedQA](cell8_3.png) lấy từ [notebook thực nghiệm](../notebooks/experiment_with_outputs.ipynb). Chạy `python build_demo_docs.py` ở thư mục gốc để dựng tài liệu HTML.
- [Kiểm tra Word và PDF](word_full_audit_validation.json) ghi nhận số trang, công thức, bảng và hình theo mẫu SPLNPROC.

Lịch sử suy luận của web được lưu cục bộ trong `evidence/live_demo_history.jsonl` và không đưa lên GitHub.
