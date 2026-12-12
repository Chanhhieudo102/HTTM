# Nguồn cập nhật slide theo metric báo cáo

Slide sử dụng là `../../deliverables/Slides_ULD_nhom02.pptx`. Bản hiện tại có 16 slide chính cho 600 giây và 8 slide dự phòng ẩn.

`source.pptx` là bản nền 24 slide **trước khi cập nhật báo cáo PubMedQA sang ROUGE-L**, được giữ để truy vết. Không dùng bản nền này thay cho slide hoàn thiện trong `deliverables/`.

- `build.mjs`: sửa bản nền, cập nhật bảng, hai biểu đồ CI native, ví dụ định tính, kết luận và Speaker Notes. Biểu đồ có tọa độ làm tròn 6 chữ số thập phân để lưu được vào Excel, nhiều hơn độ chính xác hiển thị trên slide.
- `narrative.json`: nội dung giải thích, nguồn và nhịp trình bày của cả 24 slide, khớp bản ROUGE-L.
- `build_docs.py`: tạo `DEMO_VA_QA.txt` và `docs/GIAI_THICH_SLIDE.md`.
- `finalize.mjs`: kiểm tra PPTX, bổ sung workbook dữ liệu và Source note cho hai biểu đồ CI rồi xuất bản cuối.
- `inspect.mjs`, `render_final.mjs`: đọc nội dung và render bản cuối để kiểm tra.
- `update_narrative.py`: ghi lại cách chuyển narrative từ bản BERTScore trước đó, không cần chạy nếu đã dùng `narrative.json` hiện tại.

Số liệu đến từ `evidence/evaluation_update_validation.json` và notebook ở commit `155a168`. Chỉ thay metric báo cáo, giữ nguyên checkpoint, tiêu chí chọn checkpoint PubMedQA bằng BERTScore và các dự đoán test. CI ROUGE-L PubMedQA chứa 0, vì vậy bản slide không kết luận đã chứng minh cải thiện dương.

Các script lưu đường dẫn runtime máy thực hiện và dùng workspace có `project_ULD_nhom02/`. Muốn dựng lại trong workspace hiện tại, sao chép thư mục này vào `_build/eval_update_slides/` ở thư mục cha của project, chỉnh đường dẫn runtime nếu cần, rồi chạy `build.mjs`, `build_docs.py`, `finalize.mjs` và `render_final.mjs`. Không cần chạy công cụ dựng slide để sử dụng demo hoặc mở Word/PowerPoint.

Slide 15 và hướng dẫn demo mô tả chấm trực tiếp PubMedQA khi có đáp án tham chiếu: ROUGE-L F1 và BERTScore F1 × 100 cho cả CE/ULD. Tham chiếu chỉ dùng sau sinh, không vào prompt; thiếu tham chiếu thì chưa đánh giá chất lượng. Không dùng số kiểm thử của phiên demo cũ để xác nhận tính năng này.
