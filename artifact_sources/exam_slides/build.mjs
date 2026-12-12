import fs from 'node:fs/promises';
import {FileBlob,PresentationFile} from 'file:///C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1210-742-0_26.1210.742.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
import {makeSpeakerNotesParagraphs,applyPresentationChartFont} from 'file:///C:/Users/HIEU/.codex/plugins/cache/openai-primary-runtime/presentations/26.1210.11222/skills/presentations/container_tools/artifact_tool_utils.mjs';
const dir='_build/eval_update_slides';
const p=await PresentationFile.importPptx(await FileBlob.load(`${dir}/source.pptx`));
if(p.slides.items.length!==24)throw Error('Expected current 24-slide deck');
const slides=[...p.slides.items],family='Calibri',navy='#15293C',gray='#536571',teal='#007F78';
const evidence=JSON.parse(await fs.readFile('project_ULD_nhom02/evidence/evaluation_update_validation.json','utf8'));
const meta=JSON.parse(await fs.readFile(`${dir}/narrative.json`,'utf8'));
const q=evidence.datasets.qed, pub=evidence.datasets.pubmedqa;
function exact(s,name){const a=s.shapes.items.filter(t=>t.name===name);if(a.length!==1)throw Error(`${name}: ${a.length}`);return a[0];}
function edit(n,name,text){const t=exact(slides[n-1],name);t.text.replace(String(t.text),text);return t;}
function box(s,name,value,x,y,w,h,size=20,bold=false,color=navy){const t=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',fill:'none',width:0}});t.text=value;t.text.style={typeface:family,fontSize:`${size}pt`,bold,color,insets:0,verticalAlignment:'top',autoFit:'none',alignment:'left'};return t;}
const before=await p.inspect({select:'$.slides[*]',include:['id','index','elements.id','elements.kind','elements.name','elements.text','elements.position','notes.text']});
await fs.writeFile(`${dir}/source_inspect.json`,JSON.stringify(before.records,null,2));
await fs.writeFile(`${dir}/before.webp`,new Uint8Array(await (await p.export({format:'webp',montage:true})).arrayBuffer()));

edit(7,'TextBox 22','QED: 7.173 prompt, giữ 7.031 đáp án train.\nPubMedQA: 10.000 mẫu ban đầu, 9.961 đáp án hợp lệ và 39 mẫu bù chưa xác minh nguồn theo ID.\nMetric báo cáo: Token F1 và ROUGE-L F1 × 100 (stemmer=True). Chọn checkpoint PubMedQA vẫn theo BERTScore gốc.');
edit(8,'TextBox 2','Metric báo cáo mới trên cùng dự đoán test đã lưu, giữ nguyên checkpoint và thiết lập huấn luyện');
edit(8,'TextBox 7','PubMedQA 10k\nROUGE-L F1 × 100');
for(const [name,value] of [['TextBox 12','23,128'],['TextBox 17','27,591'],['TextBox 22','23,790'],['TextBox 27','24,051']])edit(8,name,value);
edit(8,'TextBox 30','Notebook cập nhật, cell 6; ROUGE-L F1 × 100, rouge_score, use_stemmer=True');
edit(8,'NoteTxt8','QED: ULD tăng +1,181 điểm Token F1 trên 1.355 câu test.\nPubMedQA: ROUGE-L tăng trung bình +0,261 điểm trên 500 câu, nhưng CI95% chứa 0. Chưa đủ bằng chứng cải thiện dương.');

// Replace the obsolete BERTScore CI image with two independent native scatter charts.
const obsolete=before.records[8].elements.filter(e=>e.position&&e.position.top>=175&&e.position.top<660);
p.delete(obsolete.map(e=>e.id));
edit(9,'TextBox 2','Bootstrap theo cặp 1.000 lần, seed 42. Hai metric dùng trục riêng');
edit(9,'TextBox 14','Notebook cập nhật, cell 6; thống kê lại từ scored.jsonl, không sinh lại dự đoán');
const chartData=[];
function ciChart(name,label,metric,at,min,max,majorUnit,color){
 const d=at==='qed'?q:pub;
 // Six decimal places exceed the displayed precision while remaining portable in Excel.
 const portable=x=>Number(x.toFixed(6));
 const mean=portable(d.delta_uld_minus_ce[metric]), [lower,upper]=d.paired_bootstrap_95ci[metric].map(portable);
 const left=at==='qed'?62.4:660;
 box(slides[8],`Panel heading ${name}`,label,left,190,550,40,22,true);
 const chart=slides[8].charts.add('scatter',{
   position:{left,top:250,width:555,height:263},hasLegend:false,
   scatterOptions:{style:'lineWithMarkers',varyColors:false},
   series:[
     {name:'Khoảng tin cậy 95%',xValues:[lower,upper],values:[1,1],line:{style:'solid',fill:color,width:3},marker:{symbol:'none'}},
     {name:'Cận dưới CI',xValues:[lower,lower],values:[.94,1.06],line:{style:'solid',fill:color,width:2},marker:{symbol:'none'}},
     {name:'Cận trên CI',xValues:[upper,upper],values:[.94,1.06],line:{style:'solid',fill:color,width:2},marker:{symbol:'none'}},
     {name:'Chênh lệch trung bình',xValues:[mean],values:[1],line:{style:'solid',fill:'none',width:0},marker:{symbol:'circle',size:10,fill:color,line:{style:'solid',fill:color,width:1}}},
     {name:'Mốc không chênh lệch',xValues:[0,0],values:[.55,1.45],line:{style:'dashed',fill:gray,width:1.5},marker:{symbol:'none'}}
   ],
   xAxis:{min,max,majorUnit,position:'bottom',numberFormatCode:'0.0',textStyle:{typeface:family,fontSize:'15pt',fill:gray},majorGridlines:{style:'solid',fill:'#D6E0E4',width:1},line:{style:'solid',fill:'#A8B8C2',width:1}},
   yAxis:{visible:false,min:0.5,max:1.5,majorGridlines:null,line:{style:'solid',fill:'none',width:0}},
   dataLabels:{showValue:false},chartFill:'none',plotAreaFill:'none',chartLine:{style:'solid',fill:'none',width:0},plotAreaLine:{style:'solid',fill:'none',width:0}
 });
 applyPresentationChartFont(chart,{fontFamily:family});
 chartData.push({name,label,metric,lower,upper,mean});
 return chart;
}
ciChart('QED','QED, Δ Token F1','token_f1','qed',0,2,.5,teal);
ciChart('PubMedQA','PubMedQA, Δ ROUGE-L F1','rouge_l','pubmedqa',-.2,.8,.2,'#A66000');
box(slides[8],'QED interval label','+1,181 điểm     CI95% [0,521; 1,857]',62.4,535,555,36,19.5,true,teal);
box(slides[8],'PubMedQA interval label','+0,261 điểm     CI95% [−0,045; 0,563]',660,535,555,36,19.5,true,'#A66000');
box(slides[8],'Inference scope','QED có CI dương. CI ROUGE-L của PubMedQA chứa 0, chưa đủ bằng chứng cải thiện dương.\nBootstrap theo câu hỏi test trong một seed, chưa đo biến thiên giữa các lần train.',62.4,595,1154.88,63,17,false,gray);

edit(11,'DemoTxt2','PubMedQA: trùng chuỗi từ tăng chưa xác nhận đúng y khoa\nULD: “TTN is a risk factor for ADRB2 gene mutations.”\nROUGE-L cao hơn CE 8,070 điểm ở PMID 18540901, cần đối chiếu quan hệ với abstract và gold.');
edit(11,'FooterText','Ca minh họa từ cell 9; delta ROUGE-L tính lại từ scored.jsonl theo đúng ID');
edit(13,'BodyLim14','Nhóm thay teacher, thích nghi bằng QLoRA và học student bằng LoRA với λ = 0,5.\n\nPubMedQA: paper dùng BERTScore, nhóm hiện báo ROUGE-L. Không so điểm tuyệt đối giữa hai phép chấm.\n\nMột seed 42. CI ROUGE-L chứa 0, chưa đủ bằng chứng cải thiện dương.');
edit(14,'Limits body','Một seed 42, chưa ablation. CI ROUGE-L PubMedQA chứa 0.\n\nULD tốn khoảng 2,4 lần thời gian loop và bỏ danh tính token khi sort.\n\nThiếu manifest đáp án train để kiểm tra nguồn 39 mẫu bù PubMedQA.');
edit(15,"Input instructions","Chọn bộ mô hình và câu hỏi mẫu, hoặc nhập câu hỏi/ngữ cảnh riêng.\n\nPubMedQA: thêm đáp án tham chiếu nếu muốn chấm điểm.");
edit(15,"Output details","Đáp án, xác suất token, top-5 và entropy.\n\nCó nhãn: QED chấm F1/EM. PubMedQA chấm ROUGE-L và BERTScore.\n\nKhông có nhãn: chưa đánh giá chất lượng.");
edit(15,"Explanation scope","Đáp án tham chiếu chỉ chấm sau khi sinh, không đưa vào prompt.\nCăn cứ đối chiếu văn bản, xác suất token chưa phải xác suất đáp án đúng.");
edit(15,"Demo validation","Chấm cả CE và CE + ULD trên cùng một đáp án tham chiếu");
edit(16,'TextBox 10','+0,261');
edit(16,'TextBox 11','điểm ROUGE-L F1');
edit(16,'Summary15','QED tăng +1,181 Token F1. PubMedQA tăng +0,261 ROUGE-L F1 nhưng CI chứa 0, chưa đủ bằng chứng cải thiện dương.\n\nCùng checkpoint và dự đoán test đã lưu, không train mới. Thời gian loop ULD khoảng 2,4 lần CE. Cần nhiều seed và ablation.');

edit(24,'Title','Dự phòng: PubMedQA dùng hai thước đo khác nhau');
edit(24,'Subtitle','ROUGE-L cho báo cáo hiện tại, BERTScore cho lựa chọn checkpoint trong lượt chạy gốc');
edit(24,'Source footnote','Nguồn: Boizard et al., Bảng 2; notebook cập nhật cell 6 và scored.jsonl của nhóm');
const oldTable=before.records[23].elements.filter(e=>e.kind==='table');
if(oldTable.length!==1)throw Error('Expected original comparison table');
p.delete(oldTable.map(e=>e.id));
const values=[['Nghiên cứu','Thước đo','CE','ULD','Δ nội bộ'],['Paper, Bảng 2','BERTScore F1','28,67','30,06','+1,39'],['Nhóm, seed 42','ROUGE-L F1 × 100','23,790','24,051','+0,261']];
const table=slides[23].tables.add({rows:3,columns:5,left:62.4,top:183,width:1154.88,height:163,columnWidths:[310,345,162,162,175.88],values});
table.borders.assign({style:'solid',fill:'#D6E0E4',width:.7});
for(let r=0;r<3;r++)for(let c=0;c<5;c++){
 const cell=table.getCell(r,c);cell.fill=r===0?navy:(r%2?'#E6F3F1':'#FFFFFF');
 cell.text.style={typeface:family,fontSize:'18pt',color:r===0?'#FFFFFF':navy,bold:r===0,alignment:c<2?'left':'right',verticalAlignment:'middle',insets:{top:9,bottom:9,left:10,right:10}};
}
edit(24,'Panel heading metric','Phép chấm ROUGE-L của nhóm');
edit(24,'Metric settings','rouge_score, use_stemmer=True\nF1 × 100, test: 500 mẫu\nBootstrap 95%: [−0,045; 0,563]\nCI chứa 0, chưa đủ bằng chứng tăng');
edit(24,'Panel heading limits','Checkpoint giữ nguyên');
edit(24,'Scope','Chọn theo BERTScore validation gốc\nChưa chọn lại checkpoint hay train mới\nMột seed, chưa đo biến thiên train\nTrùng từ chưa xác nhận đúng y khoa');
edit(24,'Next experiments','Khác thước đo: không trừ hoặc xếp hạng điểm tuyệt đối giữa hai hàng');

for(let i=0;i<24;i++){
 const s=meta.slides[i];if(s.slide!==i+1)throw Error('Narrative order differs');
 slides[i].hidden=s.hidden;
 slides[i].speakerNotes.text=makeSpeakerNotesParagraphs({cues:[`${s.time_span}. ${s.presenter} (phân công trình bày đề xuất).`,...s.cues],sources:s.sources});
}
if(meta.main_seconds!==600||meta.main_slides!==16||meta.backup_slides!==8)throw Error('Timing/order changed');
await fs.writeFile(`${dir}/native_chart_data.json`,JSON.stringify(chartData,null,2));
await fs.writeFile(`${dir}/after_inspect.json`,JSON.stringify((await p.inspect({select:'$.slides[*]',include:['id','index','elements.id','elements.kind','elements.name','elements.text','notes.text']})).records,null,2));
for(let i=0;i<24;i++){
 const image=await p.export({slide:slides[i],format:'png',scale:1});
 await fs.writeFile(`${dir}/slide_${String(i+1).padStart(2,'0')}.png`,new Uint8Array(await image.arrayBuffer()));
}
await fs.writeFile(`${dir}/montage.webp`,new Uint8Array(await (await p.export({format:'webp',montage:true})).arrayBuffer()));
await (await PresentationFile.exportPptx(p)).save(`${dir}/candidate.pptx`);
console.log('Updated PubMedQA to ROUGE-L reporting, 2 native CI charts; 16 main and 8 hidden backup unchanged.');
