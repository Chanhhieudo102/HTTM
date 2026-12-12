"""Transparent context/reference checks, not a generated model rationale."""
import re
from html import escape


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
            parts.append('<p><b>Đối chiếu:</b> khớp đáp án chuẩn của mẫu test.</p>')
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
