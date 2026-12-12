# Báo cáo và slide hoàn thiện

- `Bao_cao_ULD_nhom02.docx`: báo cáo Word theo template, 14 trang, cấu trúc IMRaD, 7 công thức chính, 6 bảng và 2 hình loss.
- `Bao_cao_ULD_nhom02.pdf`: bản PDF xuất trực tiếp từ Word và đã kiểm tra toàn bộ 14 trang.
- `Slides_ULD_nhom02.pptx`: 16 slide chính được bố trí cho 10 phút và 8 slide dự phòng ẩn.

Giải thích chi tiết trong `../docs/GIAI_THICH_SLIDE.md`; kịch bản trình bày, demo và Q&A trong `../DEMO_VA_QA.txt`.

Kết quả thực nghiệm lấy từ lượt chạy Kaggle đã lưu; đợt hoàn thiện tài liệu không chạy lại huấn luyện GPU. Các khác biệt so với paper và giới hạn bằng chứng đã được nêu trong báo cáo và slide.

Đánh giá PubMedQA đã đồng bộ notebook 155a168: ROUGE-L F1 × 100, CE 23,790 và ULD 24,051, CI của chênh lệch [−0,045;0,563] chứa 0. Checkpoint và dự đoán giữ nguyên; BERTScore còn là metric chọn checkpoint gốc/chỉ số phụ.
