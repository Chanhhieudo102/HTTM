"""Simple local question-answering demo with CE/ULD checkpoints."""
import argparse
import gradio as gr
from demo_inference import DemoData, InferenceEngine
from demo_ui import CSS, HERO, EMPTY, render_result

DATA = DemoData()
ENGINE = InferenceEngine(DATA)
FIRST = DATA.cases['qed'][0]['id']
ROW = DATA.example('qed', FIRST)


def sample_choices(dataset):
    return [(case['question'], case['id']) for case in DATA.cases[dataset]]


def choose_dataset(dataset):
    choices = sample_choices(dataset)
    row = DATA.example(dataset, choices[0][1])
    return (gr.Dropdown(choices=choices, value=choices[0][1]),
            row['question'], row['context'], EMPTY, EMPTY, '', '', '', 'Sẵn sàng.')


def choose_example(dataset, identifier):
    row = DATA.example(dataset, identifier)
    return row['question'], row['context'], EMPTY, EMPTY, '', '', '', 'Sẵn sàng.'


def clear_results():
    return EMPTY, EMPTY, '', '', '', 'Bấm Phân tích câu trả lời để chạy với nội dung mới.'


def run_live(dataset, question, context):
    try:
        result = ENGINE.run(dataset, question, context)
    except (ValueError, FileNotFoundError) as exc:
        raise gr.Error(str(exc)) from exc
    return (*render_result(result), 'Đã tạo câu trả lời và phân tích token.')


def build_app():
    with gr.Blocks(title='ULD — Demo nhóm 02') as demo:
        gr.HTML(HERO)
        with gr.Row(elem_id='input-panel'):
            dataset = gr.Dropdown(choices=[('QED', 'qed'), ('PubMedQA', 'pubmedqa')],
                                  value='qed', label='Bộ mô hình')
            sample = gr.Dropdown(choices=sample_choices('qed'), value=FIRST,
                                 label='Câu hỏi mẫu', scale=3)
        question = gr.Textbox(value=ROW['question'], label='Câu hỏi', lines=2)
        context = gr.Textbox(value=ROW['context'], label='Ngữ cảnh', lines=8)
        run = gr.Button('Phân tích câu trả lời', variant='primary', elem_id='run-button')
        status = gr.Markdown('Sẵn sàng. Lần chạy đầu cần thêm thời gian để nạp mô hình.')
        summary = gr.HTML()
        with gr.Row(equal_height=True):
            ce = gr.HTML(EMPTY)
            uld = gr.HTML(EMPTY)
        note = gr.HTML()
        with gr.Accordion('Khám phá quá trình sinh token', open=False):
            gr.Markdown('Màu đậm hơn biểu thị xác suất token cao hơn. Xác suất được tính theo câu hỏi, ngữ cảnh và các token đã sinh trước đó. Đây là dấu vết giải mã, không phải lời giải thích vì sao câu trả lời đúng.')
            analysis = gr.HTML()
        outputs = [ce, uld, summary, analysis, note, status]
        run.click(run_live, [dataset, question, context], outputs, concurrency_limit=1)
        dataset.change(choose_dataset, [dataset], [sample, question, context, *outputs])
        sample.change(choose_example, [dataset, sample], [question, context, *outputs])
        question.input(clear_results, [], outputs, queue=False)
        context.input(clear_results, [], outputs, queue=False)
    return demo


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=7860)
    parser.add_argument('--open-browser', action='store_true')
    args = parser.parse_args()
    build_app().queue().launch(server_name='127.0.0.1', server_port=args.port,
                               inbrowser=args.open_browser, share=False, css=CSS,
                               theme=gr.themes.Soft(primary_hue='teal', secondary_hue='sky'),
                               footer_links=[])
