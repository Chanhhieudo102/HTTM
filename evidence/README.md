# Bằng chứng thực nghiệm và cập nhật đánh giá

`evaluation_update_validation.json` là đối chiếu số liệu cho báo cáo hiện tại theo notebook commit `155a168`: QED dùng Token F1; PubMedQA dùng ROUGE-L F1 × 100. Các trung bình và khoảng bootstrap được tính lại từ cùng các file `scored.jsonl` đã lưu. Checkpoint, quá trình train và dự đoán không thay đổi.

`reported_metrics.json`, `cell_6.txt` và các validation cũ giữ số liệu gốc trước khi đổi cách trình bày PubMedQA sang ROUGE-L. Trong các file này, điểm PubMedQA khoảng 88–90 và delta khoảng +0.072 thuộc BERTScore. Không đổi nhãn chúng thành ROUGE-L hoặc dùng khoảng bootstrap BERTScore cho ROUGE-L.

Metadata `summary.json` và metric chọn checkpoint PubMedQA vẫn là BERTScore F1. Các file gốc được giữ nguyên để truy vết. `evaluation_documents_validation.json` ghi kiểm tra Word/PDF đã cập nhật; bản slide được kiểm tra trong `slides_evaluation_update_validation.json`.

`word_full_audit_validation.json` là bản kiểm tra Word/PDF mới nhất theo SPLNPROC 2510 và yêu cầu thi CK. Bản này có 14 trang, 7 Equation native và 8 tài liệu tham khảo; PDF xuất trực tiếp bằng Microsoft Word để hiển thị đầy đủ công thức. Styles/geometry giữ đúng template; toàn bộ bảng số liệu không đổi. `word_live_pubmed_validation.json` giữ bằng chứng của phiên sửa riêng đoạn demo trước đó, theo đúng hash tại thời điểm ấy.

`live_pubmed_scoring_validation.json` kiểm tra tính năng chấm PubMedQA mới: 10 cặp dự đoán đã lưu khớp ROUGE-L/BERTScore trong ngưỡng CPU/GPU, chạy sinh mới cả mẫu test và câu nhập riêng có tham chiếu, xác nhận bỏ trống không dùng lại gold ẩn và reference không ảnh hưởng prompt/dự đoán. Bản này ghi 42 kiểm thử đạt và quan sát giao diện hiển thị điểm thật. Cả hai điểm dùng F1 × 100; không xác nhận tính đúng y khoa.

`synchronization_validation.json` đối chiếu notebook, Word/PDF, slide, CLI/tài liệu và các lượt chạy QED/PubMedQA có chấm trực tiếp. `synchronization_before_live_pubmed_scoring.json` giữ snapshot của phiên trước khi có bộ chấm; giới hạn “chưa chấm” trong snapshot này là lịch sử. Các validation demo cũ giữ hash và phạm vi kiểm tra của phiên trước.
