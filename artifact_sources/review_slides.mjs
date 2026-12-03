import fs from 'node:fs/promises';
import {FileBlob,PresentationFile} from 'file:///C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-1169-0_26.1130.1169.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
import {makeSpeakerNotesParagraphs} from 'file:///C:/Users/HIEU/.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.11929/skills/presentations/container_tools/artifact_tool_utils.mjs';
await fs.mkdir('_build/slide_review',{recursive:true});
const p=await PresentationFile.importPptx(await FileBlob.load('san_pham_nop/02/Slides_ULD_nhom02.pptx'));
const s=p.slides.items[1].shapes.items.find(x=>x.name==='KLBody2');
if(!s)throw Error('Missing KLBody2');
s.text.replace('tỷ lệ trùng lặp từ vựng giữa các họ LLM phổ biến chỉ đạt ~23%–31%, nên chỉ số v trong tổng không cùng ý nghĩa token.','ví dụ Llama-2/Mistral với Pythia, OPT và Bloomz trùng khoảng 23%–31%; cùng ID chưa chắc cùng token.');
s.text.replace('2. Vi phạm liên tục tuyệt đối (','2. Điều kiện để KL hữu hạn (');
s.text.replace('nếu đệm 0 vào phân phối ngắn hơn để ép cùng chiều, thương số q_T(v) / p_S(v) trong hàm log trở nên vô nghĩa.','nếu q_T(v) > 0 nhưng p_S(v) = 0, KL(q_T || p_S) là vô hạn. Đệm 0 không tạo ánh xạ ngữ nghĩa giữa token.');
const cues=[
 ['0:00–0:30. Đặt câu hỏi: tín hiệu logits có giúp mô hình nhỏ khi tokenizer khác nhau và tài nguyên hạn chế không? Đây là nghiên cứu tái lập một phần của nhóm 02.'],
 ['0:30–1:15. Với KL(q_T || p_S), điều kiện hữu hạn là q_T tuyệt đối liên tục đối với p_S. Trước hết phải có không gian sự kiện chung; padding chỉ đổi chiều vector, không ánh xạ ngữ nghĩa token.','Heatmap là ví dụ các họ mô hình trong bài gốc, không phải tỷ lệ đo cho cặp Qwen/GPT-2 của nhóm.'],
 ['1:15–1:35. Trình bày ngắn ý tưởng vận chuyển khối lượng và ràng buộc tổng theo hàng/cột. Cần định nghĩa chi phí giữa các điểm hỗ trợ để có một bài toán OT cụ thể.'],
 ['1:35–2:00. Tách động lực OT khỏi loss đang chạy. Rank L1 so sánh vector xác suất đã sắp xếp. Nếu mọi C_ij bằng 1, chi phí của mọi kế hoạch là hằng số 1. Không khẳng định công thức rank L1 là nghiệm không tầm thường của ma trận này.','Chi phí sort theo từ vựng là O(V log V) ở mỗi vị trí; không dùng điều đó thay cho số đo thời gian thực tế.'],
 ['2:00–2:45. Đây là ví dụ số minh họa: sai khác 0,10 + 0,20 + 0,10 = 0,40. Các giá trị theo hạng không xác định token nào đúng; CE vẫn cần neo vào đáp án đích.'],
 ['2:45–3:20. Hai nhánh học cùng văn bản teacher sinh. CE tính nội dung và EOS; rank L1 chỉ tính token nội dung tới min độ dài, không tính EOS.','Mỗi loss lấy trung bình theo token trong từng ví dụ, sau đó trung bình các ví dụ. Ghép theo chỉ số không bảo đảm hai token cùng ngữ nghĩa.'],
 ['3:20–4:00. Nêu các thay đổi chính: Qwen2.5 teacher QLoRA, GPT-2 Medium student LoRA, lambda 0,5 và PubMedQA 10k. Không đọc hết bảng cấu hình.','7.173 là số prompt train QED; 7.031 là đáp án sử dụng được để học student. PubMedQA train split ghi 10.000 mẫu công bố và 0 PQA-U theo log.'],
 ['4:00–4:40. Chỉ so các hàng trong cùng cột. Điểm student vượt teacher base trên BERTScore không chứng minh năng lực y khoa tổng quát cao hơn. Teacher QLoRA mới là nguồn chưng cất đã chọn.'],
 ['4:40–5:15. Delta lấy trước làm tròn nên PubMedQA +0,072 khác phép trừ 88,99 − 88,91. CI bootstrap phản ánh lấy lại câu hỏi test ở seed 42, không đo biến thiên huấn luyện qua seed.','Cận dưới PubMedQA 0,003 rất gần 0; mức tăng có độ lớn nhỏ trên metric này.'],
 ['5:15–5:45. Đây là train minibatch loss. Thành phần rank giảm trên dữ liệu huấn luyện; chưa đủ bằng chứng rằng mô hình chống overfitting. Cần validation loss và nhiều lượt chạy.'],
 ['5:45–6:15. Rank loss PubMedQA giảm sớm rồi dao động. Độ dài và lệch tokenizer là giả thuyết cần ablation, không trình bày như nguyên nhân đã được chứng minh.'],
 ['6:15–7:15. Dùng ca Peking và ca tác giả/ban nhạc để cho thấy có cả cải thiện lẫn suy giảm. Các mẫu được chọn để minh họa, không ước lượng tỷ lệ thắng trên toàn test.','PMID 18540901 chỉ có BERTScore tăng. Không nói ULD giữ đúng kết luận y khoa; câu nêu quan hệ nguy cơ cần đọc abstract và gold đầy đủ để kiểm tra.'],
 ['7:15–8:00. Tách thời gian loop và toàn pipeline. Tỷ số 2,46 và 2,37 là quan sát một lượt chạy, chưa phải benchmark nhiều lần hoặc phân rã thời gian bằng profiler.'],
 ['8:00–9:15. Đối chiếu xu hướng QED với Bảng 2 bài gốc. Nhóm thay teacher, student, thích nghi teacher, split sau lọc và lambda nên không kết luận vượt bài gốc.','PubMedQA chưa thống nhất phép chấm để trừ điểm tuyệt đối. Hướng tiếp theo: nhiều seed, chọn lambda trên validation và kiểm tra căn chỉnh token. Cache top-k làm thay đổi loss, phải đo lại.'],
 ['9:15–10:00. Kết luận trong phạm vi seed 42: ULD tăng trung bình, rõ hơn ở QED và tốn khoảng 2,4 lần thời gian loop. Chưa tái lập toàn bộ bài gốc.','Sau slide chuyển sang demo. demo.py chỉ xem bằng chứng lưu; chỉ gọi là inference trực tiếp nếu đã chạy model với checkpoint. Phân công trình bày theo đóng góp thực tế của mỗi thành viên.']
];
for(let i=0;i<p.slides.items.length;i++){
 const sources=i<5?['Boizard et al., TMLR 2025. https://arxiv.org/abs/2402.12030v3. Xem Sections 3–5.']:['Notebook nhóm: notebooks/experiment_with_outputs.ipynb; mã ckp_uld/; báo cáo nhóm 02 theo template LNCS.'];
 if(i===13)sources.push('Bài gốc, Bảng 2: LLama/OPT-350m trên QED 48,64 và 49,06.');
 p.slides.items[i].speakerNotes.text=makeSpeakerNotesParagraphs({cues:cues[i],sources});
}
for(const i of [1]){
 const png=await p.export({slide:p.slides.items[i],format:'png',scale:1.25});
 await fs.writeFile(`_build/slide_review/slide_${i+1}.png`,new Uint8Array(await png.arrayBuffer()));
}
await (await PresentationFile.exportPptx(p)).save('_build/slide_review/candidate.pptx');
console.log('Updated KL wording and speaker notes on 15 slides.');
