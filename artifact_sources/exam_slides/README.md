# Nguồn chỉnh sửa slide cuối kỳ

`source.pptx` là bản nền trước đợt hoàn thiện cuối. File slide hoàn thiện để sử dụng nằm tại `../../deliverables/Slides_ULD_nhom02.pptx`.

- `build.mjs`: nhập bản nền bằng Artifact Tool, sửa nội dung, thêm hai slide thảo luận/demo, sắp xếp 16 slide chính và 8 dự phòng, cập nhật speaker notes rồi xuất bản nháp.
- `narrative.json`: nội dung, nguồn, phân công trình bày đề xuất và nhịp thời gian của 24 slide.
- `build_docs.py`: tạo giải thích từng slide và kịch bản thuyết trình.
- `inspect.mjs`, `finalize.mjs`: kiểm tra bản nhập/xuất và hoàn thiện PPTX.

Các script được lưu nguyên bản để truy vết. Khi chạy trên máy khác, cần chỉnh đường dẫn runtime Artifact Tool và skill helpers, cùng đường dẫn `_build/exam_slides` và workspace trong script. Không cần các công cụ dựng slide để chạy demo hoặc đọc Word/PowerPoint.
