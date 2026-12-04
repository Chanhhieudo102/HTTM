import unittest
from demo_visuals import normalized_probabilities, rank_distance, paired_deltas, bars


class VisualizationMathTests(unittest.TestCase):
    def test_rank_distance_padding_and_permutation(self):
        a = normalized_probabilities('[65,25,10]')
        b = normalized_probabilities('[55,45]')
        teacher, student, distance = rank_distance(a, b)
        self.assertEqual(student[-1], 0)
        self.assertAlmostEqual(distance, .4)
        self.assertEqual(rank_distance(a[::-1], b[::-1]), (teacher, student, distance))
        self.assertAlmostEqual(rank_distance(a, a[::-1])[2], 0)

    def test_invalid_distributions(self):
        for text in ['[]', '[0,0]', '[-1,2]', '[NaN,1]', '[true,1]', '"oops"', '[1e309]']:
            with self.subTest(text=text), self.assertRaises(ValueError):
                normalized_probabilities(text)

    def test_pair_by_id_not_order_and_reject_missing(self):
        ce = [{'id':'a','f1':20}, {'id':'b','f1':40}]
        uld = [{'id':'b','f1':30}, {'id':'a','f1':50}]
        self.assertEqual(paired_deltas(ce, uld, 'f1'), [30,-10])
        with self.assertRaises(ValueError):
            paired_deltas(ce, uld[:1], 'f1')
        with self.assertRaises(ValueError):
            paired_deltas(ce, [uld[0],uld[0]], 'f1')

    def test_chart_escapes_labels(self):
        markup = bars('<script>', [('<img>', 10)], 100)
        self.assertNotIn('<script>', markup)
        self.assertNotIn('<img>', markup)
        self.assertIn('&lt;img&gt;', markup)


if __name__ == '__main__':
    unittest.main()
