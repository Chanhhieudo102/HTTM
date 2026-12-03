import fs from 'node:fs/promises';
import crypto from 'node:crypto';
import path from 'node:path';
import {finalizePresentation} from 'file:///C:/Users/HIEU/.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.11929/skills/presentations/container_tools/artifact_tool_utils.mjs';
const workspaceDir=process.cwd();
const skill='C:/Users/HIEU/.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.11929/skills/presentations';
const src=path.join(workspaceDir,'ULD_Paper_va_Ket_qua_Training.pptx');
const result=await finalizePresentation({workspaceDir,candidatePath:path.join(workspaceDir,'_build/Slides_ULD_nhom02_candidate.pptx'),finalPath:path.join(workspaceDir,'san_pham_nop/02/Slides_ULD_nhom02.pptx'),pythonExecutable:'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-1169-0_26.1130.1169.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe',integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),sourcePresentationPath:src,layoutArgs:['--expected-slide-size-emu','12192000,6858000','--cover-role','preserve'],fontPolicy:{basis:'reference',families:['Calibri'],referencePath:src,referenceSha256:crypto.createHash('sha256').update(await fs.readFile(src)).digest('hex')},verifyArtifactToolImport:true,receiptPath:path.join(workspaceDir,'_build/slides_validation.json')});
console.log(JSON.stringify(result));


