import fs from 'node:fs/promises';
import {FileBlob,PresentationFile} from 'file:///C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1209-1414-0_26.1209.1414.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
const p=await PresentationFile.importPptx(await FileBlob.load('_build/exam_slides/source.pptx'));
const out=await p.inspect({select:'$.slides[*]',include:['id','index','layout','elements.id','elements.kind','elements.name','elements.text','elements.position','elements.style','notes.text']});
await fs.writeFile('_build/exam_slides/source_inspect.json',JSON.stringify(out.records,null,2));
console.log(JSON.stringify(out.records.map(s=>({index:s.index,layout:s.layout,names:(s.elements||[]).filter(e=>['TextBox 22','NoteTxt8','NoteCost13','DemoTxt0','DemoTxt1','DemoTxt2','Summary15','KLBody2'].includes(e.name)).map(e=>({name:e.name,position:e.position,style:e.style,text:e.text}))})),null,2));
