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
