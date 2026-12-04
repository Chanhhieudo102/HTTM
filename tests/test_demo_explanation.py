import unittest
from demo_explanation import answer_span, explanation


class ExplanationTests(unittest.TestCase):
    def test_match_full_words_and_punctuation(self):
        text = "The People 's Republic of China; Peking."
        span = answer_span(text, "people's republic of china")
        self.assertEqual(text[slice(*span)], "People 's Republic of China")
        self.assertIsNone(answer_span('Parisian', 'Paris'))
        self.assertIsNone(answer_span('Paris', ''))

    def test_wrong_answer_has_reference_and_escaped_evidence(self):
        result = {'outputs': {'raw_text': {'prediction': 'China'}},
                  'context_used': '<script> Peking was a name for Beijing in China.',
                  'scores': {'raw_text': {'exact_match': 0, 'token_f1': 0}},
                  'references': ['Peking']}
        html = explanation(result, 'raw_text')
        self.assertNotIn('<script>', html)
        self.assertIn('<mark>China</mark>', html)
        self.assertIn('<mark>Peking</mark>', html)
        self.assertIn('chưa khớp', html)

    def test_no_matching_phrase_is_not_presented_as_supported(self):
        result = {'outputs': {'uld': {'prediction': 'London'}},
                  'context_used': 'Paris is in France.', 'scores': None, 'references': []}
        html = explanation(result, 'uld')
        self.assertIn('chưa xác minh', html)
        self.assertNotIn('<mark>', html)


if __name__ == '__main__':
    unittest.main()
