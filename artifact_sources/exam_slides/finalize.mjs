import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {finalizePresentation} from 'file:///C:/Users/HIEU/.codex/plugins/cache/openai-primary-runtime/presentations/26.1209.12334/skills/presentations/container_tools/artifact_tool_utils.mjs';
const work=process.cwd();
const skill='C:/Users/HIEU/.codex/plugins/cache/openai-primary-runtime/presentations/26.1209.12334/skills/presentations';
const source=path.join(work,'_build/exam_slides/source.pptx');
process.env.RUNTIME_NODE_MODULES='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1209-1414-0_26.1209.1414.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules';
process.env.RUNTIME_NODE=process.execPath;
await fs.mkdir(path.join(work,'_build/exam_slides/final'),{recursive:true});
const tables=[3,4,21,23,24];
const result=await finalizePresentation({
 workspaceDir:work,candidatePath:path.join(work,'_build/exam_slides/candidate.pptx'),
 finalPath:path.join(work,'_build/exam_slides/final/Slides_ULD_nhom02.pptx'),
 pythonExecutable:'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1209-1414-0_26.1209.1414.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe',
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 sourcePresentationPath:source,sourceTemplatePath:source,
 requestedSlideCount:24,requiredNativeTableOwnerSlides:tables,
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--cover-role','preserve','--validate-bullet-geometry',...tables.flatMap(n=>['--require-native-table-slide',String(n)])],
 fontPolicy:{basis:'reference',families:['Calibri'],referencePath:source,referenceSha256:crypto.createHash('sha256').update(await fs.readFile(source)).digest('hex')},
 verifyArtifactToolImport:true,receiptPath:path.join(work,'_build/exam_slides/validation.json')
});
console.log(JSON.stringify(result));
