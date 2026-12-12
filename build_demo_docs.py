"""Export experiment charts to offline documentation, separate from the web demo."""
from pathlib import Path
import json
import math
from html import escape
from demo_inference import DemoData, ROOT, read_jsonl

COLORS = ['#64748b', '#8b5cf6', '#0284c7', '#059669']
NAMES = {'teacher_base': 'Teacher gốc', 'teacher_qlora': 'Teacher QLoRA',
         'raw_text': 'Student CE', 'uld': 'Student CE + ULD'}


def bars(title, rows, maximum=None, unit=''):
    """Horizontal bars with zero baseline, numeric labels and accessible text."""
    maximum = maximum or max((value for _, value in rows), default=1) or 1
    items = []
    for i, (label, value) in enumerate(rows):
        width = max(0, min(100, value / maximum * 100))
        items.append(f'<div style="margin:14px 0"><div>{escape(label)} '
                     f'<b style="float:right">{value:.3f} {escape(unit)}</b></div>'
                     f'<div style="height:16px;background:#e2e8f0;border-radius:5px">'
                     f'<div style="height:100%;width:{width:.4f}%;background:{COLORS[i % 4]};'
                     f'border-radius:5px"></div></div></div>')
    return '<section style="padding:16px;border:1px solid #94a3b8;border-radius:12px">' + \
        f'<h3>{escape(title)}</h3>' + ''.join(items) + \
        f'<small>Trục bắt đầu từ 0; giới hạn {maximum:.3f} {escape(unit)}.</small></section>'


def paired_deltas(ce_rows, uld_rows, metric):
    ce = {str(row['id']): row[metric] for row in ce_rows}
    uld = {str(row['id']): row[metric] for row in uld_rows}
    if len(ce) != len(ce_rows) or len(uld) != len(uld_rows) or ce.keys() != uld.keys():
        raise ValueError('Hai tập điểm phải có cùng ID duy nhất.')
    return [uld[key] - value for key, value in ce.items()]


def experiment_charts(data, dataset):
    summary = data.summaries[dataset]
    # Reporting changed in notebook 155a168; historical selection metadata stays intact.
    primary = 'rouge_l' if dataset == 'pubmedqa' else summary['primary_metric']
    secondary = 'bertscore_f1' if dataset == 'pubmedqa' else summary['secondary_metric']
    labels = {'token_f1': 'Token F1', 'exact_match': 'Exact Match',
              'rouge_l': 'ROUGE-L F1 × 100', 'bertscore_f1': 'BERTScore F1 × 100'}
    secondary_label = 'metric phụ (bản đánh giá cũ)' if dataset == 'pubmedqa' else 'metric phụ'
    models = list(NAMES)
    charts = [bars(f'{dataset.upper()} — {labels[metric]} — '
                   f'{"metric báo cáo" if metric == primary else secondary_label} (0–100)',
                   [(NAMES[m], summary['metrics'][m][metric]) for m in models], 100)
              for metric in [primary, secondary]]
    run = data.runs[dataset]
    deltas = paired_deltas(read_jsonl(run/'evaluation/raw_text/scored.jsonl'),
                          read_jsonl(run/'evaluation/uld/scored.jsonl'), primary)
    wins = sum(d > 1e-8 for d in deltas)
    losses = sum(d < -1e-8 for d in deltas)
    ties = len(deltas) - wins - losses
    charts.append(bars(f'So sánh từng mẫu test theo {labels[primary]}',
                       [('ULD tăng điểm', wins), ('Đồng điểm (sai số ≤ 1e-8)', ties),
                        ('ULD giảm điểm', losses)], len(deltas), 'mẫu'))
    delta = summary['delta_uld'][primary]
    if dataset == 'pubmedqa':
        report = json.loads((ROOT/'evidence/evaluation_update_validation.json').read_text(encoding='utf-8'))['datasets'][dataset]
        if (report['reporting_metric_latest_notebook_cell_6'] != primary or
                report['n'] != len(deltas) or
                not math.isclose(report['delta_uld_minus_ce'][primary], delta, abs_tol=1e-9) or
                any(not math.isclose(report['means'][model][primary],
                                     summary['metrics'][model][primary], abs_tol=1e-9)
                    for model in models)):
            raise ValueError('Bằng chứng ROUGE-L không khớp output đánh giá đang đọc.')
        low, high = report['paired_bootstrap_95ci'][primary]
    else:
        low, high = summary['paired_bootstrap_95ci_primary']
    note = (f'<p><b>{labels[primary]}: Δ ULD − CE = {delta:+.3f} điểm</b> · Khoảng bootstrap 95% '
            f'[{low:+.3f}; {high:+.3f}] · {len(deltas):,} mẫu test · 1.000 lần bootstrap, seed 42.</p>'
            '<p>Đây là kết quả đã lưu từ Kaggle, không phải điểm suy luận vừa chạy. '
            'Khoảng bootstrap phản ánh biến thiên trên tập test; chưa đánh giá biến thiên qua nhiều seed huấn luyện.</p>')
    if dataset == 'pubmedqa':
        legacy_low, legacy_high = summary['paired_bootstrap_95ci_primary']
        note += ('<p><b>CI ROUGE-L chứa 0:</b> điểm trung bình tăng nhẹ nhưng chưa đủ bằng chứng '
                 'kết luận ULD cải thiện ổn định theo metric báo cáo này. ROUGE-L dùng rouge-score 0.1.2, '
                 'stemming, F1 × 100; notebook cập nhật không đổi checkpoint hay chạy lại huấn luyện.</p>'
                 f'<p>BERTScore là metric phụ từ bản đánh giá cũ: Δ {summary["delta_uld"][secondary]:+.3f}, '
                 f'CI 95% [{legacy_low:+.3f}; {legacy_high:+.3f}]. '
                 'roberta-base, layer 10, không IDF, không rescale, F1 × 100. '
                 'summary.json gốc và metric chọn checkpoint vẫn ghi bertscore_f1. '
                 'Không dùng CI BERTScore để kết luận về ROUGE-L. Điểm tương đồng không xác nhận tính đúng y khoa.</p>')
    chart_html = '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px">' + ''.join(charts) + '</div>'
    image = ROOT/'evidence'/('cell8_1.png' if dataset == 'qed' else 'cell8_3.png')
    return chart_html + note, str(image)


def normalized_probabilities(text):
    values = json.loads(text)
    if not isinstance(values, list) or not 1 <= len(values) <= 32:
        raise ValueError('Nhập mảng JSON gồm 1–32 số không âm.')
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or
           not math.isfinite(v) or v < 0 for v in values):
        raise ValueError('Mỗi giá trị phải là số hữu hạn không âm.')
    total = sum(values)
    if not math.isfinite(total) or total <= 0:
        raise ValueError('Tổng các giá trị phải hữu hạn và lớn hơn 0.')
    return [v / total for v in values]


def rank_distance(teacher, student):
    size = max(len(teacher), len(student))
    teacher = sorted(teacher, reverse=True) + [0.] * (size - len(teacher))
    student = sorted(student, reverse=True) + [0.] * (size - len(student))
    return teacher, student, sum(abs(t - s) for t, s in zip(teacher, student))


def toy_chart(teacher_text, student_text, weight):
    try:
        teacher = normalized_probabilities(teacher_text)
        student = normalized_probabilities(student_text)
        t, s, distance = rank_distance(teacher, student)
    except (ValueError, TypeError) as exc:
        return '<p role="alert">' + escape(str(exc)) + '</p>'
    rows = []
    for rank, (a, b) in enumerate(zip(t, s), 1):
        rows.append(f'<tr><td>{rank}</td><td>{a:.4f}</td><td>{b:.4f}</td><td>{abs(a-b):.4f}</td></tr>')
    chart = '<svg viewBox="0 0 760 270" role="img" aria-label="Xác suất teacher và student theo thứ hạng" style="width:100%;max-width:900px;background:#f8fafc;color:#0f172a;border-radius:12px">'
    chart += '<text x="12" y="22" fill="#0f172a">Xác suất (0–1): teacher tím · student xanh</text>'
    for tick in [0, .25, .5, .75, 1]:
        y = 230 - tick * 180
        chart += f'<line x1="44" x2="748" y1="{y}" y2="{y}" stroke="#cbd5e1"/><text x="5" y="{y+4}" fill="#334155" font-size="12">{tick:g}</text>'
    slot = 700 / len(t)
    for i, (a, b) in enumerate(zip(t, s)):
        x = 46 + i * slot
        for offset, value, color in [(0, a, '#8b5cf6'), (slot*.4, b, '#0284c7')]:
            chart += f'<rect x="{x+offset}" y="{230-value*180}" width="{slot*.35}" height="{value*180}" fill="{color}"><title>Hạng {i+1}: {value:.4f}</title></rect>'
        chart += f'<text x="{x}" y="250" fill="#334155" font-size="12">{i+1}</text>'
    chart += '</svg>'
    return (f'<p><b>Rank L1 = {distance:.4f}</b> · λ × L1 = {float(weight)*distance:.4f}. '
            'Loss huấn luyện = CE + λ × L1 (chưa có giá trị CE trong minh họa).</p>' + chart +
            '<table style="width:100%;text-align:left"><thead><tr><th>Hạng</th><th>Teacher</th><th>Student</th><th>|Chênh lệch|</th></tr></thead><tbody>' +
            ''.join(rows) + '</tbody></table>')


PIPELINE = '''<div style="padding:20px;border:1px solid #94a3b8;border-radius:12px;font-size:16px;line-height:2">
<b>Luồng thực nghiệm</b><br>
① data.py: chia dữ liệu, tạo prompt → ② Teacher QLoRA: sinh nhãn tổng hợp<br>
→ ③ training.py + modeling.py: huấn luyện student CE hoặc CE + rank L1<br>
→ ④ evaluation.py: chấm điểm, bootstrap → ⑤ checkpoint tốt nhất theo validation<br>
<b>Luồng demo hiện tại</b><br>
Câu hỏi + ngữ cảnh → tokenizer → GPT-2 Medium + adapter CE / ULD → hai câu trả lời + biểu đồ<br>
Demo chạy suy luận từ checkpoint; không cần huấn luyện lại để xem các biểu đồ.
</div>'''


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
thiết kế, so sánh với bài báo gốc và thảo luận giới hạn. Web demo phục vụ suy luận từng câu
và xem hai câu trả lời CE/ULD.</p>'''
    html += '''<p>Web chấm trực tiếp Token F1/Exact Match cho QED có gold, ROUGE-L/BERTScore cho PubMedQA
có đáp án tham chiếu. Tham chiếu chỉ dùng chấm điểm sau sinh, không đưa vào prompt. Thiếu tham chiếu vẫn
suy luận được nhưng không có điểm chất lượng theo gold. Điểm tương đồng một câu không thay thế điểm trung bình
toàn test dưới đây và không xác nhận đáp án đúng y khoa.</p>'''
    html += '''<p>Metric báo cáo theo notebook cập nhật ở commit <code>155a168</code>:
QED dùng Token F1, PubMedQA dùng ROUGE-L F1 × 100. BERTScore của PubMedQA được giữ làm số liệu phụ
từ bản đánh giá cũ. Các checkpoint và metric chọn checkpoint không thay đổi.</p>'''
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
CI ROUGE-L và đối chiếu notebook cập nhật: <a href="../evidence/evaluation_update_validation.json">evidence/evaluation_update_validation.json</a>.
Kiểm chứng chấm trực tiếp PubMedQA: <a href="../evidence/live_pubmed_scoring_validation.json">live_pubmed_scoring_validation.json</a> (10 cặp điểm notebook, suy luận mới và kiểm tra reference).
Tệp summary gốc vẫn giữ primary_metric cũ để truy vết; không dùng trường này thay cho metric báo cáo mới của PubMedQA.
Hình loss: evidence/cell8_1.png và cell8_3.png, trích từ notebook đã chạy.
Chạy <code>python build_demo_docs.py</code> tại thư mục project để tạo lại tài liệu.</p></main></html>'''
    target = ROOT/'docs/ket_qua_thuc_nghiem.html'
    target.parent.mkdir(exist_ok=True)
    target.write_text(html, encoding='utf-8')
    print(target)


if __name__ == '__main__':
    main()
