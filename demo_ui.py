"""Presentation of live predictions and measured token probabilities."""
import re
from html import escape

CSS = """
.gradio-container, .gradio-container * {font-family:Arial, sans-serif!important}
.gradio-container {max-width:1240px!important;margin:auto!important}
#hero {padding:28px 30px;border-radius:22px;background:linear-gradient(120deg,#102a43,#154e75 65%,#0f766e);color:white;margin-bottom:20px}
#hero h1 {color:white;font-size:32px;margin:8px 0} #hero p {color:#dbeafe;margin:0}
.eyebrow {font-size:12px;letter-spacing:2px;font-weight:700;color:#99f6e4}
#input-panel {border-radius:18px;border:1px solid var(--border-color-primary);padding:18px}
#run-button {border-radius:12px;min-height:48px;font-weight:700}
.result-card {border:1px solid var(--border-color-primary,#cbd5e1);border-top:4px solid var(--accent);border-radius:16px;padding:22px;height:100%;box-sizing:border-box}
.result-card h2 {font-size:20px;margin:0 0 14px}.answer {font-size:19px;line-height:1.65;white-space:pre-wrap;overflow-wrap:anywhere;min-height:74px}
.metric-grid {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:20px 0 12px}
.metric {padding:12px;border-radius:10px;background:var(--background-fill-secondary,#f1f5f9)}
.metric b {display:block;font-size:23px;color:var(--accent)}.metric small {font-size:12px}
.prob-track {height:7px;background:#cbd5e1;border-radius:6px;overflow:hidden;margin:8px 0}
.prob-track span {display:block;height:100%;background:var(--accent)}
.notice {padding:12px 16px;border-radius:12px;background:var(--background-fill-secondary,#f1f5f9);font-size:13px;line-height:1.6}
.token {display:inline-block;padding:5px 7px;margin:3px;border-radius:6px;border:1px solid var(--border-color-primary,#94a3b8);white-space:pre-wrap}
.token small {display:block;font-size:10px;opacity:.8}
.run-strip {display:flex;gap:12px;flex-wrap:wrap;padding:14px 18px;border-radius:12px;background:var(--background-fill-secondary,#f1f5f9);margin-bottom:14px}
.run-strip span {padding-right:16px}.analysis-grid {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}
.explanation {margin-top:22px;padding-top:16px;border-top:1px solid var(--border-color-primary,#cbd5e1);font-size:14px;line-height:1.65}
.explanation h3 {font-size:16px;margin:0 0 10px}.explanation p {margin:10px 0}
.explanation blockquote {margin:10px 0;padding:12px 15px;border-left:3px solid var(--accent);background:var(--background-fill-secondary,#f1f5f9);border-radius:0 8px 8px 0;overflow-wrap:anywhere}
.explanation mark {background:#fef08a;color:#172033;padding:1px 3px;border-radius:3px}
.context-used {white-space:pre-wrap;overflow-wrap:anywhere;max-height:260px;overflow:auto;padding:12px 0}
@media(max-width:700px){.analysis-grid{grid-template-columns:1fr}#hero{padding:22px}#hero h1{font-size:26px}.result-card{padding:16px}}
"""
HERO = '''<div id="hero"><div class="eyebrow">NHÓM 02 · UNIVERSAL LOGIT DISTILLATION</div>
<h1>Hỏi đáp theo ngữ cảnh</h1><p>Nhập đoạn văn, đặt câu hỏi và khám phá cách hai mô hình tạo câu trả lời.</p></div>'''
EMPTY = '<div class="notice">Kết quả và điểm phân tích sẽ xuất hiện sau khi chạy.</div>'


def metric(label, value):
    return f'<div class="metric"><b>{escape(str(value))}</b><small>{escape(label)}</small></div>'


def answer_span(context, answer):
    """Locate a complete word sequence, ignoring case and punctuation spacing."""
    words = re.findall(r'\w+', answer.casefold())
    source = list(re.finditer(r'\w+', context))
    if not words:
        return None
    for i in range(len(source) - len(words) + 1):
        if [m.group().casefold() for m in source[i:i+len(words)]] == words:
            return source[i].start(), source[i+len(words)-1].end()
    return None


def excerpt(context, span):
    start, end = span
    left, right = max(0, start-160), min(len(context), end+160)
    if left:
        boundary = context.find(' ', left, start)
        if boundary != -1:
            left = boundary + 1
    if right < len(context):
        boundary = context.rfind(' ', end, right)
        if boundary != -1:
            right = boundary
    return ('… ' if left else '') + escape(context[left:start]) + \
        '<mark>' + escape(context[start:end]) + '</mark>' + escape(context[end:right]) + \
        (' …' if right < len(context) else '')


def explanation(result, method):
    answer = result['outputs'][method]['prediction']
    context = result['context_used']
    span = answer_span(context, answer)
    parts = ['<div class="explanation"><h3>Giải thích &amp; căn cứ</h3>']
    if span:
        parts.append('<p>Cụm đáp án xuất hiện trong ngữ cảnh tại đoạn sau:</p>'
                     '<blockquote>' + excerpt(context, span) + '</blockquote>')
    else:
        parts.append('<p>Không tìm thấy nguyên cụm đáp án trong ngữ cảnh sau khi bỏ qua '
                     'khác biệt chữ hoa và dấu câu. Câu trả lời có thể là diễn đạt lại; '
                     'demo chưa xác minh được căn cứ ngữ nghĩa cho câu này.</p>')
    scores = result.get('scores')
    if scores and result.get('dataset', 'qed') == 'qed':
        score = scores[method]
        if score['exact_match'] == 100:
            parts.append('<p><b>Đối chiếu:</b> khớp đáp án tham chiếu.</p>')
        else:
            refs = ' | '.join(result['references'])
            parts.append('<p><b>Đối chiếu:</b> chưa khớp hoàn toàn đáp án chuẩn: '
                         + escape(refs) + f'. Token F1 = {score["token_f1"]:.1f}/100.</p>')
            gold_span = next((s for ref in result['references']
                              if (s := answer_span(context, ref)) is not None), None)
            if gold_span and gold_span != span:
                parts.append('<p>Vị trí đáp án chuẩn trong ngữ cảnh:</p><blockquote>'
                             + excerpt(context, gold_span) + '</blockquote>')
    elif scores and result.get('dataset') == 'pubmedqa':
        score = scores[method]
        parts.append('<p><b>Đối chiếu với đáp án chuẩn:</b> ROUGE-L = '
                     + f'{score["rouge_l"]:.3f}/100; BERTScore = {score["bertscore_f1"]:.3f}/100.'
                     + ' Đây là độ tương đồng văn bản, không phải xác suất đáp án đúng.</p>')
    elif not result['references']:
        parts.append('<p>Chưa có đáp án chuẩn để xác nhận câu trả lời.</p>')
    else:
        parts.append('<p>Đáp án tham chiếu:</p><blockquote>'
                     + escape(' | '.join(result['references'])) + '</blockquote>')
    parts.append('<small>Đối chiếu từ văn bản và nhãn tham chiếu; việc một cụm xuất hiện '
                 'trong ngữ cảnh chưa đủ chứng minh nó trả lời đúng câu hỏi.</small></div>')
    return ''.join(parts)


def answer_card(result, method):
    output = result['outputs'][method]
    color = '#0284c7' if method == 'raw_text' else '#0d9488'
    title = 'CE · Baseline' if method == 'raw_text' else 'CE + ULD · Distilled'
    probability = output['mean_token_probability']
    display = f'{probability*100:.1f}%' if probability is not None else '—'
    score = result['scores'][method] if result['scores'] else None
    missing_score = ('Chấm điểm gặp lỗi' if result.get('score_error') and result['references']
                     else 'Chưa có điểm' if result['references'] else 'Chưa có đáp án chuẩn')
    tiles = metric('Xác suất token TB (hình học)', display)
    tiles += metric('Thời gian sinh + phân tích', f"{result['generation_seconds'][method]:.2f} s")
    if result['dataset'] == 'qed':
        tiles += metric('Token F1 / 100', f"{score['token_f1']:.1f}" if score else missing_score)
        tiles += metric('Exact Match / 100', f"{score['exact_match']:.0f}" if score else missing_score)
    else:
        tiles += metric('ROUGE-L F1 × 100', f"{score['rouge_l']:.3f}" if score else missing_score)
        tiles += metric('BERTScore F1 × 100 (phụ)', f"{score['bertscore_f1']:.3f}" if score else missing_score)
    note = 'Đã đạt giới hạn sinh; câu trả lời có thể chưa hoàn tất.' if output['hit_length_limit'] else f"{output['generated_tokens']} token sinh ra (gồm token kết thúc nếu có)."
    return (f'<article class="result-card" style="--accent:{color}"><h2>{title}</h2>'
            f'<div class="answer">{escape(output["prediction"]) or "(Câu trả lời rỗng)"}</div>'
            f'<div class="metric-grid">{tiles}</div><div class="prob-track"><span style="width:{(probability or 0)*100:.2f}%"></span></div>'
            f'<small>{escape(note)}</small>' + explanation(result, method) + '</article>')


def token_panel(result):
    panels = []
    for method, title in [('raw_text', 'CE'), ('uld', 'CE + ULD')]:
        output = result['outputs'][method]
        chips = []
        for token in output['token_analysis']:
            p = token['probability']
            text = '⏹ EOS' if token['is_end'] else token['text'].replace('\n', '↵')
            chips.append(f'<span class="token" style="background:rgba(13,148,136,{.06+.25*p:.3f})" '
                         f'title="Token ID {token["id"]}; xác suất có điều kiện {p:.6f}">{escape(text)}<small>{p*100:.1f}%</small></span>')
        alternatives = []
        for item in output['first_token_top5']:
            p = item['probability']
            alternatives.append(f'<div>{escape(repr(item["token"]))} <b>{p*100:.2f}%</b>'
                                f'<div class="prob-track"><span style="width:{p*100:.3f}%;background:#0284c7"></span></div></div>')
        panels.append(f'<section><h3>{title} · Xác suất từng token</h3>{"".join(chips)}'
                      f'<h3>5 ứng viên ở bước đầu tiên</h3>{"".join(alternatives)}'
                      f'<small>Entropy bước đầu: {output["first_token_entropy_bits"]:.2f} bit. '
                      '5 ứng viên chỉ là một phần phân phối nên tổng có thể nhỏ hơn 100%.</small></section>')
    return '<div class="analysis-grid">' + ''.join(panels) + '</div>'


def render_result(result):
    response_seconds = result.get('response_seconds', result['load_seconds'] + sum(result['generation_seconds'].values()))
    strip = (f'<div class="run-strip"><span>Thời gian phản hồi: {response_seconds:.2f} s</span>'
             f'<span>Đầu vào: {result["prompt_tokens"]} token</span>'
             f'<span>Đầu ra CE: {result["outputs"]["raw_text"]["generated_tokens"]} token</span>'
             f'<span>Đầu ra ULD: {result["outputs"]["uld"]["generated_tokens"]} token</span></div>')
    refs = ' | '.join(result['references'])
    note = ('Đáp án chuẩn để chấm điểm: ' + escape(refs)) if refs else 'Chưa có đáp án chuẩn để chấm điểm chất lượng cho đầu vào này.'
    if result.get('reference_source') == 'Vietnamese demo example':
        note += ' Đây là ví dụ tiếng Việt do nhóm tự soạn và chọn sau khi chạy thử, ngoài tập kiểm thử QED.'
    if result['dataset'] == 'pubmedqa':
        note += ' ROUGE-L đo trùng khớp theo thứ tự từ; BERTScore đo tương đồng văn bản. Các điểm này không xác nhận tính đúng y khoa.'
    if result.get('score_error'):
        note += '<p><b>Đã tạo câu trả lời; chấm điểm gặp lỗi.</b> ' + escape(result['score_error']) + '</p>'
    note += ' Xác suất token TB không phải xác suất câu trả lời đúng; hai mô hình có thể tự tin khi trả lời sai.'
    if result.get('context_truncated'):
        note += ('<p><b>Ngữ cảnh dài đã được rút gọn để vừa giới hạn mô hình.</b> '
                 'Hai nhánh chỉ nhận phần văn bản dưới đây.</p>'
                 '<details><summary>Xem ngữ cảnh mô hình đã nhận</summary>'
                 '<div class="context-used">' + escape(result['context_used']) + '</div></details>')
    return (answer_card(result, 'raw_text'), answer_card(result, 'uld'), strip,
            token_panel(result), '<div class="notice">' + note + '</div>')
