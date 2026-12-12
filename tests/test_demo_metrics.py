import unittest
from unittest.mock import Mock
from demo_metrics import PubMedScorer


class MetricTests(unittest.TestCase):
    def test_no_reference_does_not_load_scorer(self):
        scorer = PubMedScorer()
        scorer.load = Mock(side_effect=AssertionError('should not load'))
        self.assertIsNone(scorer.score({'ce': 'answer'}, []))

    def test_first_reference_and_empty_prediction_match_notebook(self):
        scorer = PubMedScorer()
        from rouge_score.rouge_scorer import RougeScorer
        scorer.rouge = RougeScorer(['rougeL'], use_stemmer=True)
        scorer.bert = Mock()
        scorer.bert.score.return_value = (None, None, [0.9])
        scores = scorer.score({'ce': '', 'uld': 'Cells are growing.'},
                              ['The cells grow.', 'A different reference'])
        self.assertEqual(scores['ce'], {'rouge_l': 0.0, 'bertscore_f1': 0.0})
        self.assertAlmostEqual(scores['uld']['rouge_l'], 200 / 3)
        self.assertAlmostEqual(scores['uld']['bertscore_f1'], 90)
        scorer.bert.score.assert_called_once_with(['Cells are growing.'], ['The cells grow.'], batch_size=2)


if __name__ == '__main__':
    unittest.main()
