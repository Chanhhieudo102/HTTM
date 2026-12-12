"""Simple local question-answering demo with CE/ULD checkpoints."""
import argparse
import logging
from html import escape
import gradio as gr
from demo_inference import DemoData, InferenceEngine
from demo_ui import CSS, HERO, EMPTY, render_result

DATA = DemoData()
ENGINE = InferenceEngine(DATA)
FIRST = DATA.cases['qed'][0]['id']
ROW = DATA.example('qed', FIRST)


LOGGER = logging.getLogger(__name__)


def empty_results(message='Sẵn sàng.'):
    return EMPTY, EMPTY, '', '', '', message


def sample_choices(dataset):
    return [(case['question'], case['id']) for case in DATA.cases.get(dataset, [])]


def reference_update(dataset, row=None):
    refs = row.get('references', []) if row else []
    return gr.update(value=refs[0] if dataset == 'pubmedqa' and refs else '',
                     visible=dataset == 'pubmedqa')


def choose_dataset(dataset):
    choices = sample_choices(dataset)
    if not choices:
        return (gr.update(choices=[], value=None), '', '', reference_update(dataset),
                *empty_results('Hãy chọn bộ mô hình QED hoặc PubMedQA.'))
    row = DATA.example(dataset, choices[0][1])
    return (gr.update(choices=choices, value=choices[0][1]),
            row['question'], row['context'], reference_update(dataset, row), *empty_results())


def choose_example(dataset, identifier):
    if identifier is None:
        return gr.skip(), gr.skip(), gr.skip(), *empty_results('Đã bỏ chọn mẫu. Bạn có thể nhập nội dung riêng.')
    try:
        row = DATA.example(dataset, identifier)
    except ValueError as exc:
        return gr.skip(), gr.skip(), gr.skip(), *empty_results(str(exc))
    return row['question'], row['context'], reference_update(dataset, row), *empty_results()


def clear_results():
    return '', *clear_reference_results()


def clear_reference_results():
    return empty_results('Nội dung đã thay đổi. Bấm Phân tích câu trả lời để chạy lại.')


def reset_inputs():
    return gr.update(value=None), '', '', '', *empty_results('Đã xóa. Nhập câu hỏi và ngữ cảnh mới.')


def make_request(dataset, question, context, reference=None):
    # Keep raw inputs so the final check can detect changes made during generation.
    request = {'dataset': dataset, 'question': question, 'context': context}
    if dataset == 'pubmedqa':
        # Empty explicitly disables scoring; never silently reuse a stored reference.
        request['reference'] = reference if reference is not None else ''
    return request


class DemoRunner:
    """Compute privately, then publish only if the current inputs still match."""
    def __init__(self, engine):
        self.engine = engine

    def compute(self, request):
        try:
            InferenceEngine.validate_input(**request)
            result = self.engine.run(**request)
            return {'request': request, 'result': result}
        except ValueError as exc:
            return {'request': request, 'error': str(exc)}
        except (FileNotFoundError, OSError):
            LOGGER.exception('Offline demo assets could not be loaded')
            return {'request': request, 'error': 'Chưa tải đủ model/tokenizer hoặc checkpoint. '
                    'Hãy làm theo mục Mang demo sang máy khác trong DEMO_README.md rồi thử lại.'}
        except Exception:
            LOGGER.exception('Demo inference failed')
            return {'request': request, 'error': 'Chưa thể hoàn tất lượt chạy. Hãy thử lại; '
                    'nếu máy thiếu bộ nhớ, đóng bớt ứng dụng đang dùng nhiều RAM.'}

    def present(self, payload, dataset, question, context, reference=None):
        if payload.get('request') != make_request(dataset, question, context, reference):
            return empty_results('Đầu vào đã thay đổi. Đã bỏ kết quả cũ; hãy bấm chạy lại.')
        if payload.get('error'):
            return empty_results('⚠ ' + escape(payload['error']))
        try:
            result = payload['result']
            status = ('Đã tạo câu trả lời. Chấm điểm chưa thành công; hãy thử lại.'
                      if result.get('score_error') else 'Đã tạo câu trả lời và phân tích token.')
            return (*render_result(result), status)
        except Exception:
            LOGGER.exception('Demo result rendering failed')
            return empty_results('⚠ Không thể hiển thị kết quả lượt này. Hãy thử lại.')


def build_app(engine=None):
    runner = DemoRunner(engine or ENGINE)
    with gr.Blocks(title='ULD — Demo nhóm 02') as demo:
        request_state = gr.State({})
        pending_state = gr.State({})
        gr.HTML(HERO)
        with gr.Row(elem_id='input-panel'):
            dataset = gr.Dropdown(choices=[('QED', 'qed'), ('PubMedQA', 'pubmedqa')],
                                  value='qed', label='Bộ mô hình')
            sample = gr.Dropdown(choices=sample_choices('qed'), value=FIRST,
                                 label='Câu hỏi mẫu', scale=3)
        question = gr.Textbox(value=ROW['question'], label='Câu hỏi', lines=2)
        context = gr.Textbox(value=ROW['context'], label='Ngữ cảnh', lines=8)
        reference = gr.Textbox(value='', label='Đáp án chuẩn để chấm điểm (tùy chọn)',
                               lines=3, visible=False,
                               info='Chỉ dùng để chấm câu trả lời PubMedQA, không đưa vào mô hình. Để trống nếu chưa có đáp án chuẩn.')
        with gr.Row():
            reload_sample = gr.Button('Nạp lại mẫu đã chọn', size='sm')
            clear = gr.Button('Xóa nội dung', size='sm')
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
        controls = [dataset, sample, question, context, reference, run, reload_sample, clear]

        def prepare(dataset_value, question_value, context_value, reference_value=None):
            return (make_request(dataset_value, question_value, context_value, reference_value),
                    {},
                    *[gr.update(interactive=False, **({'value': 'Đang xử lý…'} if item is run else {}))
                      for item in controls],
                    *empty_results('Đang tạo câu trả lời và chấm điểm. Vui lòng chờ, lần đầu có thể cần nạp mô hình.'))

        def publish(payload, dataset_value, question_value, context_value, reference_value=None):
            values = runner.present(payload, dataset_value, question_value, context_value, reference_value)
            return (*[gr.update(interactive=True, **({'value': 'Phân tích câu trả lời'} if item is run else {}))
                      for item in controls], *values)

        def recover():
            return (*[gr.update(interactive=True, **({'value': 'Phân tích câu trả lời'} if item is run else {}))
                      for item in controls],
                    *empty_results('⚠ Lượt chạy bị gián đoạn. Hãy bấm Phân tích câu trả lời để thử lại.'))

        start = run.click(prepare, [dataset, question, context, reference],
                          [request_state, pending_state, *controls, *outputs], queue=False,
                          trigger_mode='once', api_visibility='private')
        compute = start.then(runner.compute, [request_state], [pending_state],
                             concurrency_limit=1, concurrency_id='demo-inference',
                             show_progress='minimal', api_visibility='private')
        compute.success(publish, [pending_state, dataset, question, context, reference],
                        [*controls, *outputs], queue=False, api_visibility='private')
        compute.failure(recover, [], [*controls, *outputs],
                        queue=False, api_visibility='private')
        dataset.change(choose_dataset, [dataset], [sample, question, context, reference, *outputs], queue=False)
        sample.change(choose_example, [dataset, sample], [question, context, reference, *outputs], queue=False)
        reload_sample.click(choose_example, [dataset, sample], [question, context, reference, *outputs], queue=False)
        clear.click(reset_inputs, [], [sample, question, context, reference, *outputs], queue=False)
        question.input(clear_results, [], [reference, *outputs], queue=False)
        context.input(clear_results, [], [reference, *outputs], queue=False)
        reference.input(clear_reference_results, [], outputs, queue=False)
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
