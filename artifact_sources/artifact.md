# Hợp đồng áp dụng template
Reference: D:/Downloads/splnproc2510.docm
SHA-256: 257ec3d1c458f8b8c7438edb35ff3ace39d62bece9aad3009f272782902005bb
Một section A4 11906 × 16838 twips. Lề trên/dưới 2948, trái/phải 2494; khối chữ 6918 × 10942 twips. Header 2381, footer 2324. Trang đầu riêng, header chẵn/lẻ theo settings gốc. Page count sẽ xác minh sau render.
Normal: Times New Roman 10pt, justified, ít nhất 12pt dòng, thụt đầu 227 twips, sau 0. p1a bỏ thụt đầu. Title papertitle 14pt bold centered, dòng ít nhất 18pt, sau 24pt. Author 10pt centered; address 9pt centered. Abstract 9pt, dòng ít nhất11pt, trái/phải567twips; Keywords kế thừa. Heading1 12pt bold, trước18/sau12pt; Heading2 10pt bold trước18/sau8pt. Figure/table caption9pt. Equation style giữ tab giữa/phải. Referenceitem9pt. Chỉ dùng hai cấp heading.
Slots: word/document.xml body p[0] title; p[1] authors; p[2] metadata nhóm thay địa chỉ minh họa; p[3] địa chỉ giả thứ hai bỏ; p[4] abstract thay bằng tóm tắt ngắn; p[5] keywords. Nội dung mẫu heading/body/table/equation/image/caption/reference được clone theo style và thay bằng báo cáo. Toàn bộ sample prose, ORCID giả và khai báo tài trợ/competing interests ví dụ được bỏ, không phải thông tin tác giả.
Tables: clone tblPr, cell properties và kiểu đường ngang đen của bảng gốc; fixed width6889twips, không nền màu. Thêm cột theo dữ liệu. Hình loss inline rộng tối đa12.2cm, caption bên dưới; tablecaption bên trên. Body liên tục, bỏ các page break từng trang bản cũ.
Headers: giữ PAGE field và paragraph formatting, thay tên tác giả rút gọn và tên báo cáo. Footer, style, theme, numbering, fontTable, footnote/endnotes, customXml giữ nguyên bytes. Settings chỉ thêm updateFields=true. Không có control/comment cần điền trong body. Inventory từng part tại package_inventory.json.
DOCM->DOCX: chỉ trong bản sao, bỏ VBA/customUI và relationships liên quan, đổi main content type thành DOCX. Không chạy macro; giữ nguyên file tham chiếu. chart minh họa không còn trong body; part không sử dụng giữ nguyên để tránh sửa ngoài phạm vi. Tất cả part preserve-only phải byte-identical.
Fidelity: kiểm tra sectPr và styles nguyên bản; không placeholder; không macro trong DOCX; không quan hệ lỗi; render reference và final nếu có renderer; kiểm tra mọi trang và tổng12–15 trang. Nếu thiếu renderer thì phải ghi rõ chưa xác minh.

Kết quả: reference 2 trang; final12 trang xuất trực tiếp bằng LibreOffice25.2.7.2. Đã kiểm tra12 trang,5bảng,2hình,7EquationOMML. Source styles/numbering/theme/font/footer bytes giữ nguyên; geometry không đổi. Template gốc không đổi.

Bản hoàn thiện thi CK: 14 trang, 7 Equation trong Methods, 6 bảng, 2 hình. Sửa PubMedQA 9.961 + bù 39, checkpoint selection, provenance, bảng so sánh protocol, ưu điểm/giới hạn và kiểm chứng demo. Chỉ word/document.xml thay đổi so với report_template_applied_base.docx. Bảng nhỏ và kết luận/tài liệu tham khảo được giữ liền để tránh ngắt trang không hợp lý.

Cập nhật ROUGE-L (notebook 155a168): chỉ document.xml thay đổi so với report_before_rouge_update.docx. Giữ 14 trang, 7 Equation, 6 bảng, 2 hình; CI PubMedQA chứa 0 được nêu trong abstract, results, discussion và conclusion.
