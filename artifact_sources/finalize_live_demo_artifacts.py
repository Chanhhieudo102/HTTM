"""Verify and record distributed documents after adding live PubMedQA scoring."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parent
EVIDENCE = PROJECT / 'evidence'


def read(name):
    return json.loads((EVIDENCE/name).read_text(encoding='utf-8'))


def write(name, value):
    (EVIDENCE/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    word = read('word_live_pubmed_validation.json')
    slides = read('slides_live_metrics_update_validation.json')
    live = read('live_pubmed_scoring_validation.json')
    hashes = {}
    for name in ['Bao_cao_ULD_nhom02.docx', 'Bao_cao_ULD_nhom02.pdf', 'Slides_ULD_nhom02.pptx']:
        path = PROJECT/'deliverables'/name
        assert path.read_bytes() == (ROOT/'san_pham_nop/02'/name).read_bytes()
        hashes[name] = digest(path)
    assert hashes['Bao_cao_ULD_nhom02.docx'] == word['docx_sha256']
    assert hashes['Bao_cao_ULD_nhom02.pdf'] == word['pdf_sha256']
    assert hashes['Slides_ULD_nhom02.pptx'] == slides['finalSha256']
    assert word['report_pages'] == 14 and word['native_equations'] == 7
    assert live['status'] == 'PASS' and live['unit_tests']['passed'] == 42
    assert digest(EVIDENCE/'live_pubmed_scoring_validation.json') == word['feature_evidence_sha256']
    for path, expected in live['source_sha256'].items():
        assert digest(PROJECT/path) == expected, path
    stamp = datetime.now(timezone.utc).isoformat()
    doc = read('evaluation_documents_validation.json')
    # Keep the earlier rendering/evaluation snapshot available for provenance.
    archive = EVIDENCE/'evaluation_documents_before_live_metrics.json'
    if not archive.exists():
        write(archive.name, doc)
    doc.update(recorded_at=stamp, docx_sha256=word['docx_sha256'], pdf_sha256=word['pdf_sha256'],
               presentation_sha256=slides['finalSha256'], unit_tests_passed=42,
               presentation_validation='slides_live_metrics_update_validation.json',
               word_validation='word_live_pubmed_validation.json',
               live_scoring_validation='live_pubmed_scoring_validation.json')
    write('evaluation_documents_validation.json', doc)
    package = read('packaging_validation.json')
    package.update(updated_at=stamp, slides_sha256=slides['finalSha256'],
                   report_docx_sha256=word['docx_sha256'], report_pdf_sha256=word['pdf_sha256'],
                   pdf_visual_review='All 14 pages inspected after scoped live-metric paragraph update',
                   slides_visual_review='Slide 15 inspected; remaining 23 slides and native charts unchanged',
                   slides_notes_review='Live-scoring notes updated; all 24 notes retained',
                   live_pubmed_scoring='PASS: fresh sample and custom reference, 10 saved metric pairs',
                   live_pubmed_scoring_validation='live_pubmed_scoring_validation.json',
                   demo_unit_tests_passed=42, metric_backbone_in_source_zip=False)
    write('packaging_validation.json', package)
    exam = read('exam_artifacts_validation.json')
    exam['report'].update(sha256=word['docx_sha256'], pdf_sha256=word['pdf_sha256'],
                          validation_record='word_live_pubmed_validation.json')
    exam['presentation'].update(sha256=slides['finalSha256'],
                                validation_record='slides_live_metrics_update_validation.json')
    exam.update(updated_at=stamp, live_scoring_validation='live_pubmed_scoring_validation.json')
    write('exam_artifacts_validation.json', exam)
    print(json.dumps({'status': 'PASS', 'copies_identical': True, 'sha256': hashes}))


if __name__ == '__main__':
    main()
