"""Make input truncation visible without treating user text as HTML."""
import unittest
from demo_ui import render_result


class TruncatedContextTests(unittest.TestCase):
    def result(self, truncated):
        output = {'prediction': 'Paris', 'mean_token_probability': .5,
                  'generated_tokens': 1, 'hit_length_limit': False,
                  'token_analysis': [], 'first_token_top5': [],
                  'first_token_entropy_bits': 0.0}
        return {'dataset': 'qed', 'outputs': {'raw_text': output, 'uld': output},
                'scores': None, 'references': [], 'generation_seconds': {'raw_text': 0, 'uld': 0},
                'load_seconds': 0, 'response_seconds': 0, 'prompt_tokens': 1,
                'context_used': 'Paris <script>alert(1)</script>\nUsed passage.',
                'context_truncated': truncated}

    def test_truncated_context_is_disclosed_and_escaped(self):
        note = render_result(self.result(True))[-1]
        self.assertIn('đã được rút gọn', note)
        self.assertIn('Xem ngữ cảnh mô hình đã nhận', note)
        self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;\nUsed passage.', note)
        self.assertNotIn('<script>', note)

    def test_full_context_has_no_truncation_notice(self):
        note = render_result(self.result(False))[-1]
        self.assertNotIn('đã được rút gọn', note)
        self.assertNotIn('<details>', note)

    def test_pubmed_renders_actual_metrics_without_inferred_correctness(self):
        result = self.result(False)
        result.update(dataset='pubmedqa', references=['Reference <script>unsafe</script>'],
                      scores={'raw_text': {'rouge_l': 23.790358, 'bertscore_f1': 88.913406},
                              'uld': {'rouge_l': 24.050889, 'bertscore_f1': 88.985061}})
        ce, uld, strip, _, note = render_result(result)
        for card, rouge, bert in [(ce, '23.790', '88.913'), (uld, '24.051', '88.985')]:
            self.assertIn('ROUGE-L F1 × 100', card)
            self.assertIn('BERTScore F1 × 100 (phụ)', card)
            self.assertIn(rouge, card)
            self.assertIn(bert, card)
            self.assertNotIn('Token F1 / 100', card)
            self.assertNotIn('Exact Match', card)
            self.assertNotIn('Chưa chấm', card)
            self.assertNotIn('khớp đáp án chuẩn của mẫu test', card)
        self.assertIn('không xác nhận tính đúng y khoa', note)
        self.assertIn('không phải xác suất câu trả lời đúng', note)
        self.assertIn('&lt;script&gt;unsafe&lt;/script&gt;', note)
        self.assertNotIn('<script>', note)
        self.assertNotIn('ROUGE', strip)
        self.assertNotIn('BERTScore', strip)
        self.assertIn('Thời gian phản hồi', strip)

    def test_pubmed_without_reference_does_not_show_a_quality_score(self):
        result = self.result(False)
        result['dataset'] = 'pubmedqa'
        ce, uld, _, _, note = render_result(result)
        for card in [ce, uld]:
            self.assertIn('ROUGE-L F1 × 100', card)
            self.assertIn('BERTScore F1 × 100 (phụ)', card)
            self.assertEqual(card.count('<b>Chưa có đáp án chuẩn</b>'), 2)
            self.assertNotIn('Chưa chấm', card)
        self.assertIn('Chưa có đáp án chuẩn', note)

    def test_scoring_failure_preserves_answer_and_discloses_escaped_error(self):
        result = self.result(False)
        result.update(dataset='pubmedqa', references=['Gold answer'],
                      score_error='Scorer failed <script>unsafe</script>')
        ce, uld, _, _, note = render_result(result)
        for card in [ce, uld]:
            self.assertIn('Paris', card)
            self.assertEqual(card.count('<b>Chấm điểm gặp lỗi</b>'), 2)
            self.assertNotIn('Chưa có đáp án chuẩn', card)
        self.assertIn('Đã tạo câu trả lời; chấm điểm gặp lỗi.', note)
        self.assertIn('&lt;script&gt;unsafe&lt;/script&gt;', note)
        self.assertNotIn('<script>', note)
