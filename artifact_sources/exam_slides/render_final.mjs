import fs from 'node:fs/promises';
import {FileBlob,PresentationFile} from 'file:///C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1210-742-0_26.1210.742.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
const dir='_build/eval_update_slides/final_render';await fs.mkdir(dir,{recursive:true});
const p=await PresentationFile.importPptx(await FileBlob.load('_build/eval_update_slides/final_v2/Slides_ULD_nhom02.pptx'));
for(let i=0;i<p.slides.items.length;i++){
 const image=await p.export({slide:p.slides.items[i],format:'png',scale:1});
 await fs.writeFile(`${dir}/slide_${String(i+1).padStart(2,'0')}.png`,new Uint8Array(await image.arrayBuffer()));
}
await fs.writeFile(`${dir}/montage.webp`,new Uint8Array(await (await p.export({format:'webp',montage:true})).arrayBuffer()));
console.log('Rendered the final workbook-backed PPTX, all 24 slides.');
