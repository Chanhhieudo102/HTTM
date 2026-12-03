"""Local Gradio app: new generation is distinct from saved Kaggle predictions."""
import argparse,json
from pathlib import Path
import gradio as gr
from demo_inference import DemoData,InferenceEngine

DATA=DemoData();ENGINE=InferenceEngine(DATA)
FIRST=DATA.cases['qed'][0]['id'];ROW=DATA.example('qed',FIRST)

def choose_dataset(dataset):
    choices=DATA.sample_choices(dataset);row=DATA.example(dataset,choices[0][1])
    return gr.Dropdown(choices=choices,value=choices[0][1]),row['question'],row['context'],'','','',{},'','Chưa sinh câu trả lời cho mẫu mới.'

def choose_example(dataset,identifier):
    row=DATA.example(dataset,identifier)
    return row['question'],row['context'],'','','',{},'','Chưa sinh câu trả lời cho mẫu mới.'

def clear_results():
    return '','','',{},'','Đã thay đổi nội dung. Bấm Sinh câu trả lời mới để chạy lại.'

def run_live(dataset,question,context):
    try:result=ENGINE.run(dataset,question,context)
    except (ValueError,FileNotFoundError) as exc:raise gr.Error(str(exc))
    ce=result['outputs']['raw_text']['prediction'];uld=result['outputs']['uld']['prediction']
    reference=' | '.join(result['references']) or 'Câu nhập mới: chưa có đáp án tham chiếu.'
    stats={
        'Chế độ':'Sinh mới từ checkpoint','Thiết bị':result['device'],
        'Step CE':result['checkpoint_steps']['raw_text'],'Step ULD':result['checkpoint_steps']['uld'],
        'Thời gian CE (giây)':round(result['generation_seconds']['raw_text'],2),
        'Thời gian ULD (giây)':round(result['generation_seconds']['uld'],2),
        'Thời gian nạp mô hình (giây)':round(result['load_seconds'],2),
        'Số token prompt':len(DATA.example(dataset,result['id'])['prompt_ids']['student']) if result['id']!='custom' else None,
        'Ngữ cảnh bị cắt':result['context_truncated'],
    }
    if result['scores']:
        stats['Token F1 CE']=round(result['scores']['raw_text']['token_f1'],2)
        stats['Token F1 ULD']=round(result['scores']['uld']['token_f1'],2)
    saved=result['original_kaggle_case']
    saved_text=('Kết quả lưu từ Kaggle, để đối chiếu:\nCE: '+saved['raw_text']+'\nULD: '+saved['uld']) if saved else 'Không có bản kết quả minh họa lưu sẵn cho câu này.'
    message=f"Đã sinh mới trên **{result['device'].upper()}**."
    if dataset=='pubmedqa':message+=' BERTScore không được chấm trực tiếp trong demo này; điểm tương đồng không xác nhận tính đúng y khoa.'
    if result['matches_saved_predictions'] is not None:
        message+=' Khớp bản Kaggle: CE '+('✓' if result['matches_saved_predictions']['raw_text'] else 'khác')+', ULD '+('✓' if result['matches_saved_predictions']['uld'] else 'khác')+'.'
    return ce,uld,reference,stats,saved_text,message

def build_app():
    with gr.Blocks(title='ULD — Demo nhóm 02') as demo:
        gr.Markdown('# So sánh CE only và CE + ULD\n**Nhóm 02 — Đỗ Chánh Hiếu · Nguyễn Hữu Tâm**\nChọn mẫu test hoặc nhập câu hỏi và ngữ cảnh riêng, sau đó bấm **Sinh câu trả lời mới**. Lần chạy đầu cần nạp mô hình vào bộ nhớ.')
        with gr.Row():
            dataset=gr.Dropdown(choices=[('QED','qed'),('PubMedQA','pubmedqa')],value='qed',label='Bài toán')
            sample=gr.Dropdown(choices=DATA.sample_choices('qed'),value=FIRST,label='Mẫu test từ Kaggle',scale=3)
        question=gr.Textbox(value=ROW['question'],label='Câu hỏi',lines=2)
        context=gr.Textbox(value=ROW['context'],label='Ngữ cảnh',lines=8)
        run=gr.Button('Sinh câu trả lời mới',variant='primary')
        status=gr.Markdown('Chưa sinh câu trả lời trong phiên demo này.')
        with gr.Row():
            ce=gr.Textbox(label='CE only — sinh mới',interactive=False,lines=4)
            uld=gr.Textbox(label='CE + ULD — sinh mới',interactive=False,lines=4)
        gold=gr.Textbox(label='Đáp án tham chiếu của mẫu test',interactive=False)
        with gr.Accordion('Chi tiết lượt chạy và bản Kaggle',open=False):
            stats=gr.JSON(label='Lượt suy luận thực tế')
            saved=gr.Textbox(label='Kết quả gốc để đối chiếu',interactive=False,lines=5)
        outputs=[ce,uld,gold,stats,saved,status]
        run.click(run_live,[dataset,question,context],outputs,concurrency_limit=1)
        dataset.change(choose_dataset,[dataset],[sample,question,context,ce,uld,gold,stats,saved,status])
        sample.change(choose_example,[dataset,sample],[question,context,ce,uld,gold,stats,saved,status])
        question.input(clear_results,[],outputs,queue=False)
        context.input(clear_results,[],outputs,queue=False)
        gr.Markdown('Checkpoint chọn bằng validation. Trọng số nền và tokenizer đúng revision của lượt Kaggle. Chỉ kết quả sau khi bấm nút mới là suy luận trong phiên hiện tại. Log lưu trong `evidence/live_demo_history.jsonl`.')
    return demo

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=7860);parser.add_argument('--open-browser',action='store_true');args=parser.parse_args()
    build_app().queue().launch(server_name='127.0.0.1',server_port=args.port,inbrowser=args.open_browser,share=False)
