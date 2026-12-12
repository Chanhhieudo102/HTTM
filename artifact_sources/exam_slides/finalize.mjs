import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {finalizePresentation} from 'file:///C:/Users/HIEU/.codex/plugins/cache/openai-primary-runtime/presentations/26.1210.11222/skills/presentations/container_tools/artifact_tool_utils.mjs';
const work=process.cwd();
const skill='C:/Users/HIEU/.codex/plugins/cache/openai-primary-runtime/presentations/26.1210.11222/skills/presentations';
const source=path.join(work,'_build/eval_update_slides/source.pptx');
process.env.RUNTIME_NODE_MODULES='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1210-742-0_26.1210.742.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules';
process.env.RUNTIME_NODE=process.execPath;
await fs.mkdir(path.join(work,'_build/eval_update_slides/final_v2'),{recursive:true});
const tables=[3,4,21,23,24];
const result=await finalizePresentation({
 workspaceDir:work,candidatePath:path.join(work,'_build/eval_update_slides/candidate.pptx'),
 finalPath:path.join(work,'_build/eval_update_slides/final_v2/Slides_ULD_nhom02.pptx'),
 pythonExecutable:'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1210-742-0_26.1210.742.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe',
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 sourcePresentationPath:source,sourceTemplatePath:source,
 requestedSlideCount:24,requiredNativeTableOwnerSlides:tables,requiredNativeChartOwnerSlides:[9],
 materializeLiteralChartWorkbooks:true,
 chartSources:{
  'ppt/slides/charts/chart1.xml':'QED Token F1 paired test differences, ULD minus CE, n=1355. Source: project_ULD_nhom02/evidence/evaluation_update_validation.json, datasets.qed.delta_uld_minus_ce and paired_bootstrap_95ci. Percentile bootstrap, seed 42, 1000 repeats. Horizontal coordinates are metric-point differences rounded to six decimal places for Excel portability; vertical coordinates position the interval and caps.',
  'ppt/slides/charts/chart2.xml':'PubMedQA ROUGE-L F1 x 100 paired test differences, ULD minus CE, n=500. Source: project_ULD_nhom02/evidence/evaluation_update_validation.json, datasets.pubmedqa.delta_uld_minus_ce and paired_bootstrap_95ci. Percentile bootstrap, seed 42, 1000 repeats. Same saved predictions and checkpoints; CI contains zero. Horizontal coordinates are metric-point differences rounded to six decimal places for Excel portability; vertical coordinates position the interval and caps.'
 },
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--cover-role','preserve','--validate-bullet-geometry',...tables.flatMap(n=>['--require-native-table-slide',String(n)])],
 fontPolicy:{basis:'reference',families:['Calibri'],referencePath:source,referenceSha256:crypto.createHash('sha256').update(await fs.readFile(source)).digest('hex')},
 verifyArtifactToolImport:true,receiptPath:path.join(work,'_build/eval_update_slides/validation_v2.json')
});
console.log(JSON.stringify({finalPath:result.finalPath,sha256:result.finalSha256,package:result.packageIntegrity.status,layoutFindings:result.presentationLayout.finding_count,nativeCharts:result.nativeChartValidation}));
