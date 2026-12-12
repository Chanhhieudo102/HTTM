import fs from 'node:fs/promises';
import {FileBlob,PresentationFile} from 'file:///C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1210-742-0_26.1210.742.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
const dir='_build/eval_update_slides';
const p=await PresentationFile.importPptx(await FileBlob.load(`${dir}/source.pptx`));
const result=await p.inspect({select:'$.slides[*]',include:['id','index','elements.id','elements.kind','elements.name','elements.text','elements.position','notes.text']});
await fs.writeFile(`${dir}/source_inspect.json`,JSON.stringify(result.records,null,2));
console.log(`Inspected ${p.slides.items.length} source slides without editing.`);
