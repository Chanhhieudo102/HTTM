"""Check the meaning of confidence scores independently of real model weights."""
import math
from types import SimpleNamespace
import unittest
import torch
from demo_generation import generate_with_scores


class Tokenizer:
    eos_token_id = 4
    pad_token_id = None

    def decode(self, ids, skip_special_tokens=False, **kwargs):
        return ''.join(str(t) for t in ids if not (skip_special_tokens and t == 4))


class Model:
    generation_config = SimpleNamespace(eos_token_id=4)

    def generate(self, **kwargs):
        # Two generated content tokens with probabilities .8 and .6, then EOS.
        scores = [torch.tensor([[.05, .8, .05, .05, .05]]).log(),
                  torch.tensor([[.1, .1, .6, .1, .1]]).log(),
                  torch.tensor([[.025, .025, .025, .025, .9]]).log()]
        return SimpleNamespace(sequences=torch.tensor([[0, 1, 2, 4]]), scores=scores)


class GenerationScoresTests(unittest.TestCase):
    def test_geometric_mean_excludes_eos(self):
        result = generate_with_scores(Model(), Tokenizer(),
                                      {'prompt_ids': {'student': [0]}}, 24, 'cpu')
        self.assertAlmostEqual(result['mean_token_probability'], math.sqrt(.8 * .6), places=6)
        self.assertEqual(result['prediction'], '12')
        self.assertEqual(result['generated_tokens'], 3)
        self.assertTrue(result['token_analysis'][-1]['is_end'])
        self.assertFalse(result['hit_length_limit'])
        self.assertAlmostEqual(sum(t['probability'] for t in result['first_token_top5']), 1, places=6)


if __name__ == '__main__':
    unittest.main()
