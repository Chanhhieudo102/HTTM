import fs from 'node:fs/promises';
import path from 'node:path';
import {FileBlob,PresentationFile} from 'file:///C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1209-1414-0_26.1209.1414.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
import {makeSpeakerNotesParagraphs} from 'file:///C:/Users/HIEU/.codex/plugins/cache/openai-primary-runtime/presentations/26.1209.12334/skills/presentations/container_tools/artifact_tool_utils.mjs';
import {defineLayoutSlot,fillLayoutSlot,addSlideNumber} from 'file:///C:/Users/HIEU/.codex/plugins/cache/openai-primary-runtime/presentations/26.1209.12334/skills/presentations/container_tools/native_layout_slots.mjs';

const dir='_build/exam_slides';
const p=await PresentationFile.importPptx(await FileBlob.load(`${dir}/source.pptx`));
const old=[...p.slides.items];
const navy='#15293C',teal='#007F78',gray='#536571',family='Calibri';
const fontPolicy={basis:'reference',families:[family]};
function exact(slide,name){const hits=slide.shapes.items.filter(x=>x.name===name);if(hits.length!==1)throw Error(`Expected ${name}, got ${hits.length}`);return hits[0];}
function replace(slide,name,text,size){const t=exact(slide,name);t.text.replace(String(t.text),text);if(size)t.text.style={fontSize:`${size}pt`,typeface:family,bold:false,color:gray,insets:0};return t;}
// Keep evidence and diagrams editable; simplify only the wording whose scope changed.
replace(old[0],'TextBox 3','Thực nghiệm tái lập một phần trên QED và PubMedQA');
replace(old[4],'TextBox 1','Khác tokenizer làm KL theo ID không phù hợp');
replace(old[4],'TextBox 2','Cùng một đoạn văn có thể có số token và ý nghĩa ID khác nhau giữa hai mô hình');
replace(old[4],'KLBody2','1. Khác ý nghĩa ID: cùng tọa độ có thể chỉ token khác nhau. Các tỷ lệ bên trái là ví dụ từ paper, chưa đo cho cặp Qwen/GPT-2.\n\n2. Đệm 0 chỉ đổi chiều vector. KL có thể vô hạn nếu q(v) > 0 nhưng p(v) = 0. Padding không tạo ánh xạ ngữ nghĩa.',15.5);
replace(old[6],'TextBox 1','Rank L1 trong bản triển khai');
replace(old[6],'TextBox 2','Sắp xếp theo hạng giữ hình dạng phân phối, đồng thời bỏ danh tính token');
replace(old[6],'TitleLB4','2. Khoảng cách L1 theo thứ hạng');
replace(old[6],'BodyLT4','OT tổng quát cần xác định chi phí giữa các cặp phần tử.\n\nBản triển khai nhóm sắp xếp các xác suất giảm dần rồi đệm 0 tới cùng chiều dài.\n\nKhông xây dựng ma trận khoảng cách ngữ nghĩa giữa token của hai mô hình.',16.5);
replace(old[6],'BodyR4','Rank L1 so các giá trị đã sắp xếp. CE vẫn hướng student tới token đích.\n\nNếu mọi C_ij = 1, tổng chi phí OT là hằng số 1. Không dùng ma trận này để suy ra một nghiệm OT không tầm thường.\n\nSắp xếp toàn bộ từ vựng có chi phí O(V log V) tại mỗi vị trí.',16.5);
replace(old[7],'TextBox 12','Student được đệm 0 ở hạng 3 (V = max(|Ω_S|, |Ω_T|)).\nULD so hình dạng phân phối. CE hướng tới token đích.');
replace(old[9],'TextBox 22','QED: 7.173 prompt, giữ 7.031 đáp án train.\nPubMedQA ban đầu: 10.000 mẫu công bố, 0 PQA-U. Sau sinh: 9.961 hợp lệ, bù 39 để đủ 10.000. Nguồn 39 mẫu chưa xác minh bằng ID.\nQED: Token F1. PubMedQA: BERTScore F1 × 100, RoBERTa-base, layer 10, rescale=False.',14.5);
replace(old[10],'NoteTxt8','QED: ULD tăng +1,181 điểm Token F1 trên 1.355 câu test.\nPubMedQA: các điểm quan sát tập trung quanh 88–90. GPT-2 + ULD cao hơn Qwen Base trên BERTScore của 500 câu test này, chưa xác nhận năng lực y khoa tổng quát.',14.5);
replace(old[12],'TextBox 1','Diễn biến loss trên dữ liệu huấn luyện');
replace(old[12],'TextBox 2','QED: 7.031 đáp án, 550 bước mỗi nhánh. Loss PubMedQA nằm ở phần dự phòng');
replace(old[12],'TextBox 5','Trên QED, hai đường CE gần trùng nhau và rank L1 giảm từ khoảng 0,85 xuống 0,28. Đây là loss minibatch train, chưa đủ kết luận về overfitting.',14.5);
replace(old[14],'TextBox 2','Có cả mẫu cải thiện và suy giảm. Các ca minh họa không đại diện cho tỷ lệ thắng toàn test');
replace(old[14],'DemoTxt0','QED: Beijing trước đây được gọi là gì?\nĐáp án chuẩn: Peking\nCE: People \'s Republic of China     CE + ULD: Peking',17);
replace(old[14],'DemoTxt1','QED: Ai viết ca khúc I Can Only Imagine?\nĐáp án chuẩn: Bart Millard\nCE: Bart Millard     CE + ULD: Christian rock band MercyMe',17);
replace(old[14],'DemoTxt2','PubMedQA: BERTScore tăng chưa xác nhận đúng y khoa\nULD: “TTN is a risk factor for ADRB2 gene mutations.”\nBERTScore cao hơn CE 6,07 điểm, cần đối chiếu quan hệ với abstract và gold.',17);
replace(old[15],'NoteCost13','Quan sát một lượt: ULD tốn 2,46× trên QED và 2,37× trên PubMedQA. Chưa profile riêng chi phí teacher forward và sort.',14.5);
replace(old[16],'BodyWhy14','Paper, trung bình Bảng 2:\n49,34 lên 51,77 F1 (+2,43 điểm).\n\nNhóm, Qwen / GPT-2 Medium:\n54,38 lên 55,56 F1 (+1,181 điểm).\n\nCả hai cải thiện cùng chiều trong cấu hình riêng. Khác mô hình và giao thức nên chưa xếp hạng chất lượng giữa hai nghiên cứu.',16.5);
replace(old[16],'BodyLim14','Nhóm thay teacher, thích nghi bằng QLoRA và học student bằng LoRA với λ = 0,5.\n\nPubMedQA dùng 10k mẫu. Cần đồng nhất cấu hình BERTScore trước khi so điểm với paper.\n\nMột seed 42. Bootstrap theo câu test chưa đo biến thiên giữa các lần train.',16.5);
replace(old[17],'Summary15','Trong seed 42, ULD tăng điểm trung bình, rõ hơn trên QED. Chi phí loop khoảng 2,4 lần CE.\n\nNhóm tái lập một phần bằng đối chứng CE/ULD, ghi log và phân tích cả ca thành công lẫn sai. Bước tiếp theo là nhiều seed và ablation từng thay đổi.',16);
replace(old[18],'Comparison qualification','Nguồn 39 mẫu bù PubMedQA cần manifest đáp án train để xác minh theo ID.');

// Two reference-derived body slides with native shared layout slots.
const layout=p.layouts.add('Thảo luận và demo nhóm 02');
layout.setParentLayoutId(p.masters.items[0].id);
const slot=(name,type,index,pos,size,bold,color)=>defineLayoutSlot(layout,{name,type,index,position:pos,style:{typeface:family,fontSize:`${size}pt`,bold,color,alignment:'left',insets:0}});
const title=slot('Title','title',0,{left:62.4,top:40.32,width:1154.88,height:55.68},33,true,navy);
const subtitle=slot('Subtitle','subtitle',1,{left:62.4,top:108.48,width:1154.88,height:44},16.5,false,gray);
const footer=slot('Source footnote','body',2,{left:62.4,top:684,width:1075,height:22},10.5,false,gray);
addSlideNumber(layout,{position:{left:1163.52,top:684,width:53.76,height:24},style:{typeface:family,fontSize:'11pt',color:gray,alignment:'right',insets:0}});
function shape(s,name,geometry,x,y,w,h,fill='none'){return s.shapes.add({name,geometry,position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:'none',width:0}});}
function text(s,name,value,x,y,w,h,size=20,bold=false,color=navy){const t=shape(s,name,'textbox',x,y,w,h);t.text=value;t.text.style={typeface:family,fontSize:`${size}pt`,bold,color,insets:0,verticalAlignment:'top',autoFit:'none'};return t;}
function add(titleText,subtitleText,source){const s=p.slides.add({layoutId:layout.id});s.background.fill='#FFFFFF';for(const [which,value,size,bold,color] of [[title,titleText,33,true,navy],[subtitle,subtitleText,16.5,false,gray],[footer,source,10.5,false,gray]]){const t=fillLayoutSlot(s,which,value);t.text.style={typeface:family,fontSize:`${size}pt`,bold,color,alignment:'left',insets:0};}shape(s,'Footer line','rect',62.4,675.84,1154.88,.96,'#D6E0E4');return s;}
const strengths=add('Ưu điểm và giới hạn của project','Đối chứng có thể kiểm tra, kết luận còn phụ thuộc phạm vi dữ liệu và một seed','Nguồn: mã triển khai, log huấn luyện và checkpoint nhóm kiểm tra');
text(strengths,'Panel heading strengths','Ưu điểm',62.4,191,540,40,24,true);
text(strengths,'Strengths body','Hai student học cùng đáp án teacher, cùng split và lịch học.\n\nCó log, dự đoán từng mẫu, checkpoint và kiểm tra tính toàn vẹn.\n\nDemo sinh mới trên CPU, cho xem xác suất token và căn cứ văn bản.',62.4,250,535,310,20);
text(strengths,'Panel heading limits','Giới hạn',685,191,530,40,24,true);
text(strengths,'Limits body','Mới một seed 42, chưa ablation λ hay căn chỉnh token.\n\nULD tốn khoảng 2,4 lần thời gian loop và bỏ danh tính token khi sort.\n\nThiếu manifest đáp án train để kiểm tra nguồn 39 mẫu bù PubMedQA.',685,250,530,310,20);
text(strengths,'Next research','Ưu tiên tiếp theo: nhiều seed, đồng nhất metric và ablation từng thay đổi',62.4,604,1154.88,48,21,true,teal);
const demo=add('Demo suy luận trên checkpoint thật','Nhập câu hỏi và ngữ cảnh, so hai câu trả lời sinh mới trên cùng đầu vào','Nguồn: checkpoint Kaggle và các lượt suy luận trực tiếp nhóm kiểm tra');
text(demo,'Panel heading input','Đầu vào',62.4,191,540,40,24,true);
text(demo,'Input instructions','Chọn QED/PubMedQA và một mẫu có sẵn, hoặc nhập câu hỏi riêng.\n\nBấm “Phân tích câu trả lời” để chạy CE và CE + ULD.',62.4,250,535,225,21);
text(demo,'Panel heading output','Đầu ra',685,191,530,40,24,true);
text(demo,'Output details','Đáp án, xác suất từng token, top-5 và entropy.\n\nQED có nhãn: Token F1/Exact Match. Câu tự nhập: chưa chấm chất lượng.',685,250,530,225,21);
text(demo,'Explanation scope','Căn cứ là đối chiếu từ trong ngữ cảnh. Xác suất token chưa được hiệu chỉnh thành xác suất đáp án đúng.',62.4,500,1154.88,70,20,false,gray);
text(demo,'Demo validation','27 kiểm thử đạt, đã chạy thật QED/PubMedQA và câu tự nhập trên CPU',62.4,608,1154.88,43,21,true,teal);

const main=[old[0],old[1],old[2],old[3],old[4],old[8],old[9],old[10],old[11],old[12],old[14],old[15],old[16],strengths,demo,old[17]];
const backup=[old[5],old[6],old[7],old[13],old[18],old[19],old[20],old[21]];
const order=[...main,...backup];
p.slides.reorder(order.map(s=>s.id));
for(let i=0;i<order.length;i++){
 const s=order[i];s.hidden=i>=main.length;
 for(const t of s.shapes.items){
  const value=String(t.text).trim();
  if(/^\d{1,2}$/.test(value)&&t.position.top>620)t.text.replace(String(t.text),String(i+1).padStart(2,'0'));
 }
}
const durations=[20,35,40,50,35,40,45,45,35,35,45,35,45,35,30,30];
if(durations.reduce((a,b)=>a+b,0)!==600)throw Error('Main presentation must total 600 seconds');
const paper='Boizard et al., Towards Cross-Tokenizer Distillation: the Universal Logit Distillation Loss for LLMs, TMLR 2025. https://arxiv.org/abs/2402.12030v3';
const code='Mã triển khai nhóm: project_ULD_nhom02/ckp_uld/modeling.py, data.py, pipeline.py và common.py. https://github.com/Chanhhieudo102/HTTM';
const evidence='Notebook experiment_with_outputs.ipynb và checkpoints/kaggle_output/CKP_ULD_runs/; evaluation/summary.json, students/*/result.json và dự đoán test.';
const narratives=[
 ['Câu hỏi nghiên cứu và phạm vi tái lập',[
  'Nhóm nghiên cứu liệu tín hiệu phân phối của teacher có giúp student khác tokenizer tốt hơn khi tài nguyên hạn chế. Đây là thí nghiệm tái lập một phần trên QED và PubMedQA, không phải giới thiệu lại toàn bộ paper.',
  'Nêu cặp Qwen2.5-3B-Instruct và GPT-2 Medium. Teacher là mô hình sinh đáp án huấn luyện và tín hiệu mềm. Student là mô hình nhỏ được cập nhật adapter và tự trả lời khi suy luận.'
 ],[paper,code]],
 ['Teacher truyền kiến thức cho student thế nào?',[
  'Dùng câu Beijing trước đây được gọi là gì, với ngữ cảnh có cụm formerly romanized as Peking. Teacher đọc câu hỏi/ngữ cảnh rồi sinh đáp án Peking. Student dự đoán từng token của đáp án, tính loss rồi optimizer cập nhật adapter LoRA qua nhiều ví dụ.',
  'CE only đã học kiến thức teacher qua văn bản đáp án. CE + ULD nhận cùng văn bản đó và thêm tín hiệu về hình dạng phân phối xác suất. Không sao chép trực tiếp trọng số Qwen sang GPT-2 và không truyền kiến thức chỉ bằng cách lấy file checkpoint teacher.',
  'Ở demo sau huấn luyện chỉ cần student và adapter đã học. Ba giai đoạn minh họa cơ chế, không hàm ý student sẽ nhớ đúng mọi mẫu hoặc luôn vượt teacher.'
 ],[code,evidence]],
 ['CE: học tạo ra đáp án mẫu',[
  'Mô hình sinh từng token, có thể là cả từ hoặc chỉ một phần của từ. Ở một vị trí, nếu token đích có xác suất p thì CE = −ln(p). Với p = 0,1, loss khoảng 2,303. Với p = 0,9, loss khoảng 0,105. Đây là số giả lập để minh họa, không phải số đo từ checkpoint.',
  'Loss thấp hơn nghĩa student đã gán xác suất cao hơn cho token đích trên dữ liệu đang học. Backpropagation tính gradient của loss, optimizer dùng gradient để chỉnh adapter LoRA. Không khẳng định mỗi bước cập nhật đều làm mọi câu tốt hơn.',
  'Trong thí nghiệm nhóm, teacher sinh văn bản đích. Teacher trả lời sai có thể cung cấp nhãn sai. CE học token đích và EOS, chưa ép toàn bộ phân phối student giống teacher.'
 ],[code,paper]],
 ['ULD: học thêm cách phân bố xác suất',[
  'Tại một vị trí dự đoán, ví dụ giả lập có teacher [0,65; 0,25; 0,10] và student [0,55; 0,45]. Các vector đã sắp giảm dần. Đệm 0 cho student để cùng ba hạng rồi tính sai khác tuyệt đối: 0,10 + 0,20 + 0,10 = 0,40.',
  'Hạng 1 chỉ nghĩa là xác suất lớn nhất, không bảo đảm teacher và student chọn cùng token. Vì sort bỏ danh tính token, CE vẫn cần hướng student tới đáp án cụ thể. Ví dụ hai mô hình đảo xác suất Paris/London có thể cho cùng vector sau sort và rank loss bằng 0.',
  'Loss nhóm = CE + 0,5 × rank L1. Lambda là hệ số, không phải tỷ lệ đóng góp 50%, vì độ lớn hai thành phần và cách reduction khác nhau. Teacher cố định trong giai đoạn distillation. Demo inference không tính loss ULD để tạo đáp án.'
 ],[code,paper]],
 ['Khác tokenizer làm KL theo ID không phù hợp',[
  'Tokenizer biến văn bản thành ID token. Hai tokenizer có thể tách abc thành một token hoặc hai token ab và c. Cùng ID không bảo đảm cùng chuỗi ký tự hay cùng ý nghĩa, nên không thể ghép logits theo ID rồi gọi là so cùng sự kiện.',
  'KL theo từng tọa độ cần một không gian sự kiện chung. Ngoài ra, nếu q(v)>0 nhưng p(v)=0, KL(q||p) vô hạn. Padding chỉ làm hai vector cùng kích thước, không tạo ánh xạ ngữ nghĩa.',
  'Heatmap là tỷ lệ giao từ vựng của các cặp mô hình được paper nêu. Chưa đo tỷ lệ giao từ vựng cho Qwen/GPT-2 trong lượt chạy nhóm. Phần OT tổng quát nằm ở dự phòng để giữ thời lượng.'
 ],[paper,'Paper, Section 3 và phần phân tích tỷ lệ giao từ vựng.']],
 ['Quy trình chưng cất và hai hàm mục tiêu',[
  'Teacher QLoRA được chọn bằng validation rồi sinh tập đáp án chung. Hai nhánh GPT-2 bắt đầu cùng cấu hình và học cùng các đáp án, cùng split và lịch học. Khác biệt chính trong phép đối chứng này là thêm thành phần rank L1 có trọng số 0,5.',
  'CE dùng token nội dung đáp án và EOS. Rank loss dùng token nội dung tới min(n_S,n_T), không dùng EOS. Code lấy trung bình theo token trong từng ví dụ rồi trung bình các ví dụ. Căn chỉnh theo chỉ số là quy ước triển khai, chưa bảo đảm các vị trí tương ứng có cùng ngữ nghĩa.',
  'Khi trả lời vì sao cần CE, nhắc lại sort làm mất danh tính token. Khi trả lời vì sao không chỉ train student bằng nhãn thật, giải thích mục tiêu là đo thêm tín hiệu teacher trong một thiết lập distillation có đối chứng.'
 ],[code,evidence]],
 ['Thiết lập thực nghiệm',[
  'Đọc số mẫu đúng giai đoạn. QED ban đầu có 7.173 prompt train, sau sinh/kiểm tra giữ 7.031 đáp án cho student. Validation 300 và test 1.355. PubMedQA cuối cùng có 10.000 đáp án train, validation 100, test 500.',
  'Log split PubMedQA ban đầu ghi 10.000 mẫu công bố và 0 PQA-U. Sau lượt sinh đầu có 9.961 đáp án hợp lệ, code bù 39 để đủ 10.000. Code ưu tiên reserve published trước PQA-U, nhưng chưa có manifest đáp án train cuối để xác minh nguồn 39 mẫu theo ID. Không khẳng định 39 mẫu là PQA-U.',
  'Teacher QLoRA r=8 học hai epoch, student LoRA r=16 học năm epoch, global batch hiệu dụng 64, learning rate teacher/student 1e−4/4e−5, λ=0,5, seed 42. QED seq/answer cap 384/24 và PubMedQA 512/96. Thay đổi thiết lập nhằm chạy trên hai T4.',
  'QED chấm Token F1. PubMedQA dùng BERTScore F1 × 100, RoBERTa-base layer 10, IDF=False, rescale=False. Không đọc toàn bộ cấu hình trên slide, ưu tiên những gì ảnh hưởng khả năng so paper.'
 ],[code,evidence,'Log evidence/cell_5.txt; ckp_uld/pipeline.py và data.py, logic synthetic_distillation/bổ sung reserve.']],
 ['Kết quả đánh giá trên tập test',[
  'Chỉ so trong từng cột metric. QED: CE 54,38 và ULD 55,56, teacher QLoRA 74,60. PubMedQA: CE 88,91 và ULD 88,99, teacher QLoRA 89,66. Teacher QLoRA là nguồn chưng cất được validation chọn.',
  'Trong cấu hình BERTScore hiện tại, các điểm quan sát tập trung quanh 88–90. Chưa làm ablation rescaling nên không quy nguyên nhân nén dải điểm cho riêng rescale=False.',
  'GPT-2 + ULD 88,99 cao hơn Qwen Base 88,13 trên BERTScore của 500 câu test này. Điều đó chưa xác nhận GPT-2 có năng lực y khoa tổng quát cao hơn Qwen và chưa thay thế đánh giá tính đúng của quan hệ trong abstract.'
 ],[evidence,'PubMedQA evaluation/summary.json, metric_settings: roberta-base_L10_no-idf, rescale=False, F1 × 100.']],
 ['Chênh lệch khi bổ sung ULD',[
  'Ghép dự đoán CE/ULD theo cùng ID câu hỏi test rồi bootstrap theo cặp 1.000 lần. QED tăng +1,181 điểm, CI95% [0,521; 1,857]. PubMedQA tăng +0,072 điểm, CI95% [0,003; 0,149]. Delta tính trước khi làm tròn nên không bắt buộc bằng phép trừ hai số đã làm tròn trên slide trước.',
  'Cả hai khoảng đều ở phía dương trong lượt seed 42. Cận dưới PubMedQA rất gần 0 và độ lớn mức tăng nhỏ. Hai thước đo khác nhau nên không so +1,181 và +0,072 như cùng đơn vị đo chất lượng.',
  'Bootstrap này phản ánh biến thiên khi lấy lại các câu hỏi test từ cùng lượt huấn luyện. Nó chưa đo độ ổn định qua nhiều seed hoặc nhiều lần train.'
 ],[evidence,'Mã bootstrap trong ckp_uld/evaluation.py; paired predictions và evaluation/summary.json.']],
 ['Diễn biến loss trên dữ liệu huấn luyện',[
  'Hình là loss minibatch train QED được lưu từ notebook. Hai đường CE gần như trùng nhau, đường cam có thể che đường xanh. Rank L1 giảm từ khoảng 0,85 xuống khoảng 0,28, cho thấy student khớp hình dạng phân phối teacher hơn trên các minibatch đang học.',
  'Không so loss tổng CE+ULD trực tiếp với CE để kết luận nhánh nào tốt hơn, vì hai mục tiêu có thành phần khác nhau. Cũng không dùng train loss để kết luận chống overfitting. Cần validation loss theo thời gian hoặc thí nghiệm bổ sung.',
  'PubMedQA có 785 optimizer step và rank loss dao động sau khi giảm sớm. Hình chi tiết nằm ở slide dự phòng 20 để tránh kéo dài phần trình bày chính.'
 ],[evidence,'Notebook, cell 8 (đánh số từ 0), biểu đồ QED loss minibatch.']],
 ['Ví dụ định tính trên tập test',[
  'Ca Beijing/Peking: CE trả People’s Republic of China, chọn nhầm thực thể trong ngữ cảnh. ULD trả Peking, khớp gold, tăng 100 điểm Token F1 ở câu này. ID 595996307760943345.',
  'Ca tác giả I Can Only Imagine: CE trả Bart Millard khớp gold, ULD trả Christian rock band MercyMe, chọn tên ban nhạc thay vì người viết. ID -3259277719781782681. Dùng cả ca tốt và ca sai để tránh coi distillation là luôn có lợi.',
  'Ca PubMedQA PMID 18540901 có BERTScore của ULD tăng 6,07 nhưng câu TTN is a risk factor for ADRB2 gene mutations vẫn cần kiểm quan hệ với abstract và gold. Không kết luận đúng y khoa chỉ từ điểm tương đồng cao. Các ca đã chọn không ước lượng tỷ lệ thắng toàn test.'
 ],[evidence,'evaluation/demo_cases.jsonl, QED IDs 595996307760943345 và -3259277719781782681; PubMedQA PMID 18540901.']],
 ['Chi phí huấn luyện hai nhánh student',[
  'QED có CE loop khoảng 30,8 phút và ULD loop 75,8 phút, tỷ số 2,46. PubMedQA có CE 64,4 phút và ULD 152,7 phút, tỷ số 2,37. Thời gian cả pipeline là khoảng 3 giờ 14 phút và 7 giờ 03 phút, bao gồm các giai đoạn ngoài student loop.',
  'Mỗi dataset dùng cùng số optimizer step giữa hai nhánh. Đây là thời gian quan sát của một lượt Kaggle, chưa phải benchmark lặp lại trên nhiều lần chạy.',
  'Trong code ULD có thêm teacher forward và sort toàn bộ từ vựng. Đây là các thành phần có thể góp phần tăng thời gian, nhưng chưa profile để tách phần chi phí của từng thành phần. Không quy tỷ số 2,4 lần hoàn toàn cho riêng một thao tác.'
 ],[evidence,'students/raw_text/fit/ và students/uld/fit/ train summary; evidence/cell_7.txt.']],
 ['So sánh với paper gốc',[
  'Bảng 2 paper: trung bình QED CE 49,34 lên ULD 51,77, tăng 2,43 điểm. Nhóm: CE 54,38 lên ULD 55,56, tăng 1,181 điểm. Cả hai cùng chiều trong thiết lập riêng, nhưng giá trị tuyệt đối không tạo ra một bảng xếp hạng chung.',
  'Nhóm thay teacher Llama/Mistral bằng Qwen2.5, dùng GPT-2 Medium, thích nghi teacher QLoRA, học student bằng LoRA, đổi lambda, batch, scheduler và giới hạn dữ liệu. Mỗi thay đổi có thể ảnh hưởng kết quả, chưa có ablation để gán nguyên nhân riêng.',
  'PubMedQA paper khoảng 28,67 lên 30,06 trong Bảng 2, nhóm khoảng 88,91 lên 88,99 theo metric cài đặt riêng. Cần đồng nhất metric và protocol trước khi trừ hoặc so điểm tuyệt đối. Các bảng chi tiết ở dự phòng 21–24.',
  'Kết luận phù hợp đề thi: tái lập một phần phép đối chứng CE với ULD dưới tài nguyên nhóm, báo cáo kết quả và giải thích những khác biệt có bằng chứng hoặc giả thuyết rõ ràng.'
 ],[paper,'Paper, Bảng 2 trang 8 và Phụ lục G về training settings.',evidence]],
 ['Ưu điểm và giới hạn của project',[
  'Điểm mạnh là hai nhánh chia sẻ dữ liệu teacher và lịch học, có log/dự đoán/checkpoint để kiểm tra, cùng một demo sinh mới trên CPU. Kiểm tra source_bundle xác nhận các module source khớp bản notebook đã lưu.',
  'Giới hạn chính là một seed, chưa ablation lambda hoặc căn chỉnh token, ULD tốn thêm thời gian và rank loss mất danh tính token. Còn thiếu synthetic train manifest/optimizer state để kiểm tra lại đầy đủ toàn bộ quá trình từ đầu; riêng 39 mẫu bù PubMedQA chưa xác minh nguồn bằng ID.',
  'Ưu tiên tiếp theo là nhiều seed, thống nhất phép chấm với paper, rồi thay từng yếu tố một. Không liệt kê các thí nghiệm chưa chạy như kết quả đã có.'
 ],[code,evidence,'verify_project.py; evidence/demo_robustness_validation.json.']],
 ['Demo suy luận trên checkpoint thật',[
  'Sau phần slide sẽ dành khoảng 90 giây trong slot demo/Q&A để chạy giao diện tại http://127.0.0.1:7860. Chọn Beijing, bấm đúng nút Phân tích câu trả lời, so CE và ULD. Nếu còn thời gian, nạp ca tác giả bài hát để thấy ULD vẫn có thể sai.',
  'Chỉ hai student adapter chạy trực tiếp trên cùng backbone GPT-2. Teacher adapter không chạy trên giao diện. Input riêng như câu hỏi thủ đô nước Pháp tạo câu trả lời mới và không tự có nhãn chuẩn để chấm F1/EM.',
  'Xác suất token là xác suất có điều kiện từ model; trung bình hình học loại EOS, chưa hiệu chỉnh thành xác suất cả đáp án đúng. Phần căn cứ tìm chuỗi từ trong context và đối chiếu nhãn nếu có, chưa phải kiểm chứng ngữ nghĩa hay chuỗi suy nghĩ nội bộ.',
  '27 tests đạt. Đã kiểm giao diện với QED, PubMedQA, input tự nhập, lỗi và ngữ cảnh dài. Đây là kiểm tra demo/inference, không phải một lượt huấn luyện GPU mới.'
 ],['DEMO_README.md; demo_app.py, demo_inference.py, demo_generation.py và demo_explanation.py.','evidence/demo_robustness_validation.json; evidence/live_demo_history.jsonl.']],
 ['Kết luận',[
  'Trả lời câu hỏi nghiên cứu trong phạm vi một lượt seed 42: ULD tăng điểm trung bình trên cả hai bộ, rõ hơn ở QED và nhỏ ở PubMedQA. Cái giá quan sát là thời gian loop khoảng 2,4 lần CE.',
  'Kết quả là tái lập một phần với các thay đổi phù hợp tài nguyên. Nhóm giữ bằng chứng thí nghiệm và phân tích cả ca tăng lẫn giảm. Chưa khẳng định tái lập toàn bộ paper, chưa gán cải thiện cho một nguyên nhân riêng, chưa khái quát sang mọi mô hình hay mọi seed.',
  'Chuyển sang demo và Q&A. Phân công thuyết trình là đề xuất theo đoạn, mỗi thành viên cần trả lời đúng phần việc thực tế của mình, không dùng phân công trình bày để xác nhận lịch sử đóng góp.'
 ],[paper,evidence]],
 ['Dự phòng: Optimal Transport tổng quát',[
  'OT phân bổ khối lượng xác suất qua một kế hoạch π, thỏa tổng theo hàng/cột bằng hai phân phối biên. Mục tiêu tối thiểu hóa tổng π_ij C_ij. Cần chọn chi phí C cụ thể để xác định bài toán.',
  'OT tổng quát có thể đặt hai hỗ trợ khác nhau vào một bài toán vận chuyển, nhưng điều này không tự tạo ánh xạ ngữ nghĩa tốt. Rank L1 đang chạy trong nhóm cần được mô tả đúng theo code và không đồng nhất với một bài toán OT có ma trận mọi chi phí bằng 1.'
 ],[paper,'Paper, Section 3; ckp_uld/modeling.py, uld_loss.']],
 ['Dự phòng: rank L1 trong bản triển khai',[
  'Code áp dụng softmax, sort giảm dần theo từng vocabulary, pad 0 cho vector ngắn hơn và tính tổng sai khác tuyệt đối. Sort là O(V log V) cho mỗi vị trí, còn các thao tác sau có chi phí tuyến tính theo V.',
  'Nếu mọi C_ij=1 thì tổng π_ij C_ij=1 với các phân phối đã chuẩn hóa. Vì vậy không dùng ma trận này để suy ra một nghiệm OT không tầm thường. Đây là điểm cần tách rõ giữa động lực OT, công thức paper trình bày và phép tính đang được kiểm chứng trong code.',
  'Rank L1 giữ thông tin mức tập trung và độ phẳng của phân phối theo hạng nhưng bỏ token identity. CE cung cấp ràng buộc về token đích.'
 ],[paper,code]],
 ['Dự phòng: ví dụ rank theo hạng',[
  'Hình là ví dụ số giả lập: sau sort teacher [0,65;0,25;0,10], student [0,55;0,45;0]. Tổng L1 bằng 0,40. Có thể minh họa như hai cột xác suất có chiều cao gần nhau hơn sau huấn luyện.',
  'Các cột cùng hạng không nhất thiết là cùng token. Cùng vector sau sort chưa đủ chứng minh hai câu trả lời giống nhau. Phân biệt logits trước softmax với xác suất sau softmax.'
 ],[code,paper]],
 ['Dự phòng: loss PubMedQA',[
  'Đồ thị loss minibatch của 10.000 đáp án train, 785 optimizer step mỗi nhánh. CE giảm sớm rồi bão hòa, rank L1 giảm sớm và dao động sau đó.',
  'Đáp án dài hơn và lệch token theo vị trí là các giả thuyết có thể kiểm tra bằng ablation. Chưa có kết quả xác nhận đó là nguyên nhân. Không dùng riêng train loss để kết luận tổng quát hóa hay chống overfitting.'
 ],[evidence,'Notebook cell 8, PubMedQA loss minibatch.']],
 ['Dự phòng: cấu hình paper và nhóm',[
  'Bảng ghi các thay đổi về teacher/student, dữ liệu, thích nghi teacher, lambda, scheduler, batch và tài nguyên. Các thay đổi cùng xảy ra nên chưa tách được đóng góp từng yếu tố.',
  'PubMedQA train split ban đầu có 10.000 published và 0 PQA-U. 9.961 đáp án đầu hợp lệ, bù 39. Code ưu tiên reserve published trước PQA-U; cần synthetic train manifest cuối để xác minh nguồn 39 mẫu theo ID. Vì vậy chỉ báo số đếm quan sát được và giới hạn kiểm chứng, không gán nguồn cụ thể khi thiếu bằng chứng.'
 ],[paper,'Paper trang 7 và Phụ lục G.',code,evidence]],
 ['Dự phòng: loss paper và code nhóm',[
  'Paper trình bày tổng CE và tổng sai khác theo hạng, λ=1,5 trong kết quả chính. Code nhóm lấy mean(CE + 0,5 × rank L1), trung bình token trong mẫu rồi trung bình mẫu. CE có EOS, rank L1 không có EOS.',
  'Reduction và độ dài chuỗi làm đổi thang loss, nên không thể nói lambda 0,5 tương đương đúng một phần ba tác động của lambda 1,5. Căn chỉnh tới min độ dài theo vị trí chưa phải căn chỉnh ngữ nghĩa.'
 ],[paper,'Paper Eq. 4–5, trang 5–6.',code]],
 ['Dự phòng: đối chiếu QED',[
  'Các cặp teacher/student trong Bảng 2 đều có mức thay đổi riêng. Trung bình sáu cặp CE 49,34 và ULD 51,77 là phép tóm tắt của paper. Nhóm dùng cặp Qwen/GPT-2 Medium và protocol riêng.',
  'Có thể so hướng cải thiện trong từng cấu hình. Chưa lấy điểm 55,56 của nhóm cao hơn 51,77 để kết luận phương pháp nhóm vượt paper.'
 ],[paper,'Paper Bảng 2, trang 8.',evidence]],
 ['Dự phòng: đối chiếu PubMedQA',[
  'Paper có trung bình CE 28,67 và ULD 30,06 trong Bảng 2. Nhóm có CE 88,9134 và ULD 88,9851 với BERTScore RoBERTa-base layer 10, IDF=False, rescale=False, F1 × 100 trên 500 câu.',
  'Chênh lệch dải điểm có thể chịu ảnh hưởng của cấu hình metric, dữ liệu và generation. Chưa có thí nghiệm đồng nhất để xác định riêng nguyên nhân. Không trừ/xếp hạng các điểm tuyệt đối giữa hai nghiên cứu.',
  'CI95% của delta nhóm [0,0031;0,1485] là bootstrap theo câu test trong một seed. BERTScore không thay thế kiểm tra tính đúng y khoa. Hướng tiếp theo là thống nhất metric, chạy nhiều seed và ablation từng thay đổi.'
 ],[paper,'Paper Bảng 2, trang 8.',evidence]]
];
if(narratives.length!==24)throw Error('Missing slide notes');
let at=0;
const stamp=s=>`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`;
const manifest=[];
for(let i=0;i<24;i++){
 const [topic,cues,sources]=narratives[i];
 const span=i<16?`${stamp(at)}–${stamp(at+durations[i])}`:'Dự phòng, chỉ mở khi Q&A';
 const presenter=i<7?'Đỗ Chánh Hiếu':i<16?'Nguyễn Hữu Tâm':'Theo phần việc thực tế';
 order[i].speakerNotes.text=makeSpeakerNotesParagraphs({cues:[`${span}. ${presenter} (phân công trình bày đề xuất).`,...cues],sources});
 manifest.push({slide:i+1,hidden:i>=16,topic,duration_seconds:i<16?durations[i]:0,time_span:span,presenter,cues,sources});
 if(i<16)at+=durations[i];
}
await fs.writeFile(`${dir}/narrative.json`,JSON.stringify({main_slides:16,backup_slides:8,main_seconds:at,slides:manifest},null,2));
await fs.writeFile(`${dir}/after_inspect.json`,JSON.stringify((await p.inspect({select:'$.slides[*]',include:['id','index','elements.id','elements.kind','elements.name','elements.text','notes.text']})).records,null,2));
for(let i=0;i<order.length;i++){
 const png=await p.export({slide:order[i],format:'png',scale:1});
 await fs.writeFile(`${dir}/slide_${String(i+1).padStart(2,'0')}.png`,new Uint8Array(await png.arrayBuffer()));
}
await fs.writeFile(`${dir}/montage.webp`,new Uint8Array(await (await p.export({format:'webp',montage:true})).arrayBuffer()));
await (await PresentationFile.exportPptx(p)).save(`${dir}/candidate.pptx`);
console.log('24 slides: 16 main / 600 seconds, 8 hidden backup; updated scope, notes and demo');
