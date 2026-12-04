"""Export experiment charts to offline documentation, separate from the web demo."""
from pathlib import Path
from demo_inference import DemoData, ROOT
from demo_visuals import experiment_charts, toy_chart, PIPELINE


def main():
    data = DemoData()
    sections = []
    for dataset in ['qed', 'pubmedqa']:
        charts, image = experiment_charts(data, dataset)
        source = '../' + Path(image).relative_to(ROOT).as_posix()
        sections.append(f'<h2>{dataset.upper()}</h2>{charts}'
                        f'<h3>Đường loss từ notebook gốc</h3><img src="{source}" '
                        f'alt="Đường loss huấn luyện {dataset}" style="width:100%">')
    html = '''<!doctype html><html lang="vi"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ULD — Tài liệu thực nghiệm nhóm 02</title>
<style>body{font:16px/1.7 system-ui,sans-serif;color:#172033;background:#f1f5f9;margin:0}
main{max-width:1150px;margin:auto;padding:32px;background:white}h1,h2,h3{line-height:1.3}
h2{margin-top:48px}td,th{padding:8px;border-bottom:1px solid #cbd5e1}img{margin:20px 0}
@media print{body,main{background:white}section,img{break-inside:avoid}}</style><main>
<h1>Tài liệu thực nghiệm ULD — Nhóm 02</h1>
<p>Đỗ Chánh Hiếu · Nguyễn Hữu Tâm</p>
<p>Tài liệu này tập hợp biểu đồ từ output Kaggle đã tải. Báo cáo IMRaD trình bày đầy đủ
thiết kế, so sánh với bài báo gốc và thảo luận giới hạn. Web demo chỉ nhận câu hỏi/ngữ cảnh
và sinh hai câu trả lời CE/ULD.</p>'''
    html += ''.join(sections)
    html += '''<p>Không so sánh trực tiếp độ lớn hai loss có mục tiêu hoặc thang đo khác nhau.
Đường loss không thay thế điểm đánh giá trên tập test.</p>
<h2>Minh họa rank L1</h2><p>Ví dụ giả lập cho một vị trí token, không phải logits checkpoint:
teacher [0.65, 0.25, 0.10], student [0.55, 0.45], λ = 0.5.
Chuẩn hóa → sắp xếp giảm dần → đệm 0 → cộng chênh lệch tuyệt đối.</p>'''
    html += toy_chart('[0.65,0.25,0.10]', '[0.55,0.45]', .5)
    html += '<h2>Luồng mã nguồn</h2>' + PIPELINE
    html += '''<h2>Nguồn và cách tạo lại</h2><p>Số liệu đọc từ
checkpoints/kaggle_output/**/evaluation/summary.json và scored.jsonl, ghép theo ID mẫu.
Hình loss: evidence/cell8_1.png và cell8_3.png, trích từ notebook đã chạy.
Chạy <code>python build_demo_docs.py</code> tại thư mục project để tạo lại tài liệu.</p></main></html>'''
    target = ROOT/'docs/ket_qua_thuc_nghiem.html'
    target.parent.mkdir(exist_ok=True)
    target.write_text(html, encoding='utf-8')
    print(target)


if __name__ == '__main__':
    main()
