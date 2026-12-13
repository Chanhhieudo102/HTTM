# Báo cáo và slide hoàn thiện

- `Bao_cao_ULD_nhom02.docx`: báo cáo Word theo template, 14 trang, cấu trúc IMRaD, 7 công thức chính, 6 bảng và 2 hình loss.
- `Bao_cao_ULD_nhom02.pdf`: bản PDF xuất từ LibreOffice, đã kiểm tra đủ 14 trang.
- `Slides_ULD_nhom02.pptx`: 24 slide theo mạch báo cáo IMRaD, thời lượng dự kiến 10 phút.

Kịch bản trình bày từng slide, demo và Q&A nằm trong [hướng dẫn của nhóm](../DEMO_VA_QA.txt).

Kết quả thực nghiệm lấy từ lượt chạy Kaggle đã lưu; đợt hoàn thiện tài liệu không chạy lại huấn luyện GPU. Các khác biệt so với paper và giới hạn bằng chứng đã được nêu trong báo cáo và slide.

Đánh giá PubMedQA đã đồng bộ notebook 155a168: ROUGE-L F1 × 100, CE 23,790 và ULD 24,051, CI của chênh lệch [−0,045;0,563] chứa 0. Checkpoint và dự đoán giữ nguyên; BERTScore còn là metric chọn checkpoint gốc/chỉ số phụ.

Báo cáo đã rà toàn bộ theo SPLNPROC 2510 và yêu cầu thi CK: 14 trang, 7 công thức native, 8 nguồn tham khảo; đã sửa caption/callout và làm rõ Methods, thêm khai báo lợi ích theo tác giả. Microsoft Word xác nhận 14 trang, 7 công thức, 15 trường đánh số và 16 tham chiếu nội bộ. Vị trí ngắt trang trong PDF có thể khác Word. Bằng chứng: `../evidence/word_full_audit_validation.json`.

## Hoạt ảnh Manim

Slide 6 minh họa ghép token khi tính KL. Slide 14 minh họa sắp xếp, đệm 0 và tính ULD. Hai video MP4 đã nhúng trong PowerPoint và được đặt tự phát khi trình chiếu. Mỗi đoạn dài khoảng 16,5 giây và không có âm thanh. Khi trình chiếu không cần cài Python hay Manim.

Để dựng lại video từ [mã Python](minh_hoa_manim.py), dùng môi trường Python 3.11 riêng trong thư mục này. Manim chỉ phục vụ dựng phim. Các lệnh sau dùng PowerShell trên Windows với phông Calibri.

    py -3.11 -m venv .venv-manim
    .\.venv-manim\Scripts\python.exe -m pip install manim==0.19.0
    .\.venv-manim\Scripts\python.exe -m manim -r 1920,600 --fps 30 minh_hoa_manim.py GhepToken XepHangULD

Hai tệp MP4 xuất hiện trong thư mục con media/videos. Các xác suất A/B và ví dụ ba hạng dùng số liệu minh họa.
