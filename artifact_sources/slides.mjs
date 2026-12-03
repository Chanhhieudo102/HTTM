import fs from 'node:fs/promises';
import { FileBlob, PresentationFile } from 'file:///C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-1169-0_26.1130.1169.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
const p=await PresentationFile.importPptx(await FileBlob.load('ULD_Paper_va_Ket_qua_Training.pptx'));
const inspection=await p.inspect({select:'$.slides[*]',include:['id','elements.id','elements.kind','elements.text']});
await fs.writeFile('_build/slides_inspect.json',JSON.stringify(inspection,null,2));
console.log('Imported',p.slides.items.length);
await fs.writeFile('_build/shape_text.json',JSON.stringify(p.slides.items.map((s,i)=>({slide:i+1,shapes:s.shapes.items.map(x=>({name:x.name,id:x.id,text:String(x.text)}))})),null,2));
const montage=await p.export({format:'webp',montage:true});
await fs.writeFile('_build/slides_original.webp',new Uint8Array(await montage.arrayBuffer()));
function change(page,name,text){const s=p.slides.items[page-1].shapes.items.filter(x=>x.name===name);if(s.length!==1)throw Error('Shape '+page+'/'+name);s[0].text.replace(String(s[0].text),text);}
change(1,'TextBox 10','Nhóm 02: Đỗ Chánh Hiếu 102220016, Nguyễn Hữu Tâm 102220040');
const author=p.slides.items[0].shapes.items.find(x=>x.name==='TextBox 10');
author.text.get(String(author.text)).link=undefined;
author.text.style={fontSize:'12pt',color:'#D5E7ED',bold:false,underline:'none'};
for(const slide of p.slides.items.slice(1,3))for(const shape of slide.shapes.items){
 const text=String(shape.text);if(text.includes('p_S ≪ q_T'))shape.text.replace('p_S ≪ q_T','q_T ≪ p_S');
}
change(4,'BodyR4','Cơ chế triển khai: rank L1 so sánh xác suất đã sắp xếp, bỏ danh tính token. CE neo vào đáp án đích.\nLưu ý toán học: nếu mọi C_ij = 1 thì chi phí OT bằng hằng số 1. Không đồng nhất rank L1 với nghiệm OT không tầm thường của ma trận này.\nĐánh đổi: sort toàn bộ từ vựng làm tăng chi phí. Độ phức tạp sort là O(V log V) tại mỗi vị trí.');
change(7,'TextBox 22','Teacher QLoRA được chọn trên validation và sinh tập đáp án chung. QED: 7.173 prompt còn 7.031 đáp án. PubMedQA: train split gồm 10.000 mẫu công bố, 0 PQA-U theo log.\nQED dùng Token F1. PubMedQA dùng BERTScore F1 (RoBERTa-base, layer 10, rescale=False, nhân 100).');
change(11,'TextBox 5','CE giảm nhanh rồi bão hòa. Rank L1 giảm sớm rồi dao động. Ghép token theo vị trí có thể ảnh hưởng đáp án dài, nhưng chưa có ablation xác nhận nguyên nhân.');
change(12,'DemoTxt2','PubMedQA: điểm tương đồng tăng, chưa xác nhận đúng y khoa (PMID 18540901)\nULD: “TTN is a risk factor for ADRB2 gene mutations.” BERTScore tăng +6,07 điểm so với CE.\nCần đọc abstract và gold đầy đủ để kiểm tra quan hệ được khẳng định.');
change(14,'TextBox 1','Đối chiếu bài gốc và giới hạn tái lập');
change(14,'TextBox 2','Tái lập một phần với mô hình và settings thay đổi theo tài nguyên');
change(14,'TitleWhy14','QED: xu hướng tăng cùng chiều');
change(14,'BodyWhy14','Bài gốc, LLama / OPT-350m: 48,64 lên 49,06 (+0,42 F1).\nNhóm, Qwen2.5 / GPT-2 Medium: 54,38 lên 55,56 (+1,181 trước làm tròn).\nKhác teacher, student, split sau lọc, QLoRA/LoRA và lambda. Không kết luận nhóm vượt phương pháp gốc.\nPubMedQA: chưa đồng nhất BERTScore, không trừ điểm tuyệt đối giữa hai nghiên cứu.');
change(14,'BodyLim14','Một seed 42. Bootstrap chỉ phản ánh lấy lại câu test.\nTrain loss chưa chứng minh giảm overfitting. BERTScore chưa kiểm tra tính đúng y khoa.\nCần nhiều seed, ablation lambda và so sánh cách ghép token. Cache top-k là biến thể cần đo lại chất lượng.');
change(14,'FooterText','Boizard et al., TMLR 2025, Bảng 2; notebook nhóm, output kết quả test');
change(15,'Summary15','ULD tăng điểm trung bình trong lượt seed 42. QED tăng rõ hơn, PubMedQA tăng nhỏ. Chi phí loop tối ưu khoảng 2,4 lần CE.\nĐóng góp thực nghiệm: triển khai, kiểm tra hai nhánh học trên cùng dữ liệu, ghi log và phân tích ca thành công lẫn sai. Chưa tái lập toàn bộ bài gốc.');
for(const [index,slide] of p.slides.items.entries()){
 for(const shape of slide.shapes.items){
  const old=String(shape.text);let updated=old.replaceAll('00_run_all_with_results.ipynb','Notebook nhóm');
  updated=updated.replace(/Cell (8|9|10|11)\b/g,(_,n)=>`cell ${Number(n)-2} (từ 0)`);
  if(updated!==old)shape.text.replace(old,updated);
 }
 const png=await p.export({slide,format:'png',scale:1.25});
 await fs.writeFile(`_build/slide_final_${index+1}.png`,new Uint8Array(await png.arrayBuffer()));
}
await (await PresentationFile.exportPptx(p)).save('_build/Slides_ULD_nhom02_candidate.pptx');
await fs.writeFile('_build/slides_final.webp',new Uint8Array(await (await p.export({format:'webp',montage:true})).arrayBuffer()));
console.log('Edited, rendered, exported draft');

