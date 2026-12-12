"""Request isolation, recoverable failures and offline preflight for the live demo."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import gradio as gr
import demo_app as app
import demo_inference
from demo_inference import InferenceEngine


class DemoRequestTests(unittest.TestCase):
    def setUp(self):
        self.engine = Mock()
        self.runner = app.DemoRunner(self.engine)
        self.request = app.make_request('qed', 'Question?', 'Context.')

    def assert_empty(self, values):
        self.assertEqual(len(values), 6)
        self.assertEqual(values[:5], app.empty_results()[:5])

    def test_compute_and_present_current_result(self):
        self.engine.run.return_value = {'prediction': 'new answer'}
        payload = self.runner.compute(self.request)
        self.engine.run.assert_called_once_with(**self.request)
        with patch.object(app, 'render_result', return_value=('ce', 'uld', 'stats', 'tokens', 'note')) as render:
            values = self.runner.present(payload, **self.request)
        render.assert_called_once_with({'prediction': 'new answer'})
        self.assertEqual(values[:5], ('ce', 'uld', 'stats', 'tokens', 'note'))
        self.assertEqual(len(values), 6)

    def test_changed_inputs_discard_result_without_rendering(self):
        payload = {'request': self.request, 'result': {'old': True}}
        for field, changed in [('dataset', 'pubmedqa'), ('question', 'Other?'), ('context', 'Changed.')]:
            with self.subTest(field=field):
                current = dict(self.request, **{field: changed})
                with patch.object(app, 'render_result') as render:
                    values = self.runner.present(payload, **current)
                render.assert_not_called()
                self.assert_empty(values)
                self.assertIn('bỏ kết quả cũ', values[-1])

    def test_changed_reference_discards_previous_pubmed_scores(self):
        request = app.make_request('pubmedqa', 'Question?', 'Context.', 'Original gold')
        payload = {'request': request, 'result': {'old_scores': True}}
        for reference in ['', 'Revised gold']:
            with self.subTest(reference=reference), patch.object(app, 'render_result') as render:
                values = self.runner.present(payload, 'pubmedqa', 'Question?', 'Context.', reference)
                render.assert_not_called()
                self.assert_empty(values)
                self.assertIn('bỏ kết quả cũ', values[-1])

    def test_reference_is_forwarded_only_for_pubmed_and_empty_stays_explicit(self):
        self.assertNotIn('reference', app.make_request('qed', 'q', 'c', 'hidden stale gold'))
        self.assertEqual(app.make_request('pubmedqa', 'q', 'c')['reference'], '')
        self.assertEqual(app.make_request('pubmedqa', 'q', 'c', '')['reference'], '')
        request = app.make_request('pubmedqa', 'q', 'c', '  Gold text  ')
        self.assertEqual(request['reference'], '  Gold text  ')
        # Validation is tested separately; this checks that the request reaches the engine intact.
        with patch.object(InferenceEngine, 'validate_input'):
            self.runner.compute(request)
        self.engine.run.assert_called_once_with(**request)

    def test_invalid_input_does_not_call_engine(self):
        request = app.make_request('qed', '   ', 'Context.')
        payload = self.runner.compute(request)
        self.engine.run.assert_not_called()
        self.assertIn('error', payload)
        self.assert_empty(self.runner.present(payload, **request))

    def test_engine_errors_become_recoverable_empty_outputs(self):
        for error in [ValueError('Question budget exceeded'), FileNotFoundError('missing model'),
                      OSError('bad model file'), RuntimeError('out of memory')]:
            with self.subTest(error=type(error).__name__):
                self.engine.run.side_effect = error
                if isinstance(error, ValueError):
                    payload = self.runner.compute(self.request)
                else:
                    with self.assertLogs(app.LOGGER, level='ERROR'):
                        payload = self.runner.compute(self.request)
                self.assertIn('error', payload)
                self.assert_empty(self.runner.present(payload, **self.request))

    def test_render_failure_is_recoverable(self):
        payload = {'request': self.request, 'result': {}}
        with patch.object(app, 'render_result', side_effect=KeyError('broken')), \
                self.assertLogs(app.LOGGER, level='ERROR'):
            values = self.runner.present(payload, **self.request)
        self.assert_empty(values)

    def test_scoring_failure_publishes_generated_answers_with_a_clear_status(self):
        result = {'score_error': 'Missing scorer', 'outputs': {'raw_text': 'Answer'}}
        payload = {'request': self.request, 'result': result}
        with patch.object(app, 'render_result', return_value=('ce answer', 'uld answer', '', '', 'warning')):
            values = self.runner.present(payload, **self.request)
        self.assertEqual(values[:2], ('ce answer', 'uld answer'))
        self.assertIn('Đã tạo câu trả lời', values[-1])
        self.assertIn('Chấm điểm chưa thành công', values[-1])

    def test_error_text_is_escaped(self):
        payload = {'request': self.request, 'error': '<script>bad</script>'}
        values = self.runner.present(payload, **self.request)
        self.assertNotIn('<script>', values[-1])
        self.assertIn('&lt;script&gt;', values[-1])


class DemoInputTests(unittest.TestCase):
    def test_empty_or_invalid_selector_preserves_custom_text(self):
        for identifier in [None, 'does-not-exist']:
            with self.subTest(identifier=identifier):
                values = app.choose_example('qed', identifier)
                self.assertEqual(values[0], gr.skip())
                self.assertEqual(values[1], gr.skip())
                self.assertEqual(values[2], gr.skip())
                self.assertEqual(values[3:8], app.empty_results()[:5])

    def test_empty_dataset_clears_samples_safely(self):
        values = app.choose_dataset(None)
        self.assertEqual(values[0]['choices'], [])
        self.assertIsNone(values[0]['value'])
        self.assertEqual(values[1:3], ('', ''))
        self.assertEqual(values[3]['value'], '')
        self.assertFalse(values[3]['visible'])

    def test_reset_clears_sample_and_inputs(self):
        values = app.reset_inputs()
        self.assertIsNone(values[0]['value'])
        self.assertEqual(values[1:4], ('', '', ''))
        self.assertEqual(values[4:9], app.empty_results()[:5])

    def test_sample_loading_updates_reference_and_dataset_visibility(self):
        pub = app.choose_dataset('pubmedqa')
        row = app.DATA.example('pubmedqa', pub[0]['value'])
        self.assertEqual(pub[3]['value'], row['references'][0])
        self.assertTrue(pub[3]['visible'])
        example = app.choose_example('pubmedqa', pub[0]['value'])
        self.assertEqual(example[2]['value'], row['references'][0])
        qed = app.choose_dataset('qed')
        self.assertEqual(qed[3]['value'], '')
        self.assertFalse(qed[3]['visible'])

    def test_editing_question_or_context_clears_reference_and_old_results(self):
        values = app.clear_results()
        self.assertEqual(values[0], '')
        self.assertEqual(values[1:6], app.empty_results()[:5])
        demo = app.build_app(Mock())
        clear_events = [fn for fn in demo.fns.values() if fn.fn is app.clear_results]
        self.assertEqual(len(clear_events), 2)
        # Both user-edit handlers clear the reference, not just the visible result cards.
        for fn in clear_events:
            self.assertEqual(fn.outputs[0].label, 'Đáp án chuẩn để chấm điểm (tùy chọn)')
        reference_event = next(fn for fn in demo.fns.values() if fn.fn is app.clear_reference_results)
        self.assertEqual(len(reference_event.outputs), 6)

    def test_validation_normalizes_and_rejects_bad_inputs(self):
        self.assertEqual(InferenceEngine.validate_input('qed', ' q ', ' c '), ('q', 'c'))
        invalid = [(None, 'q', 'c'), ('qed', None, 'c'), ('qed', 'q', 42),
                   ('qed', 'q', ' '), ('qed', 'x' * 4001, 'c'), ('qed', 'q', 'x' * 100001)]
        for args in invalid:
            with self.subTest(args=(args[0], type(args[1]).__name__, type(args[2]).__name__)), \
                    self.assertRaises(ValueError):
                InferenceEngine.validate_input(*args)

    def test_controls_lock_then_unlock_even_after_failure(self):
        engine = Mock()
        demo = app.build_app(engine)
        functions = {fn.fn.__name__: fn.fn for fn in demo.fns.values()}
        prepared = functions['prepare']('qed', 'Question?', 'Context.')
        # The beginning clears old results and locks every editable control.
        self.assertEqual(prepared[1], {})  # No previous payload survives a new request.
        locked = [value for value in prepared if isinstance(value, dict) and 'interactive' in value]
        self.assertEqual(len(locked), 8)
        self.assertTrue(all(value['interactive'] is False for value in locked))
        request = prepared[0]
        published = functions['publish']({'request': request, 'error': 'Recoverable'},
                                         'qed', 'Question?', 'Context.')
        unlocked = [value for value in published if isinstance(value, dict) and 'interactive' in value]
        self.assertEqual(len(unlocked), 8)
        self.assertTrue(all(value['interactive'] is True for value in unlocked))
        self.assertEqual(published[-6:-1], app.empty_results()[:5])

    def test_framework_failure_unlocks_without_using_an_old_payload(self):
        demo = app.build_app(Mock())
        functions = {fn.fn.__name__: fn.fn for fn in demo.fns.values()}
        functions['prepare']('qed', 'Question?', 'Context.')
        recovered = functions['recover']()
        self.assertEqual(len(recovered), 14)
        self.assertTrue(all(value['interactive'] is True for value in recovered[:8]))
        self.assertEqual(recovered[5]['value'], 'Phân tích câu trả lời')
        self.assertEqual(recovered[8:13], app.empty_results()[:5])
        self.assertIn('thử lại', recovered[-1])

    def test_compute_success_and_failure_have_separate_private_callbacks(self):
        demo = app.build_app(Mock())
        fn_ids = {fn.fn.__name__: index for index, fn in demo.fns.items()}
        dependencies = {item['id']: item for item in demo.config['dependencies']}
        prepare = dependencies[fn_ids['prepare']]
        compute = dependencies[fn_ids['compute']]
        success = dependencies[fn_ids['publish']]
        failure = dependencies[fn_ids['recover']]
        # prepare clears exactly the private state consumed by the success callback.
        self.assertEqual(prepare['outputs'][1], compute['outputs'][0])
        self.assertEqual(compute['trigger_after'], fn_ids['prepare'])
        self.assertEqual(success['trigger_after'], fn_ids['compute'])
        self.assertEqual(failure['trigger_after'], fn_ids['compute'])
        self.assertTrue(success['trigger_only_on_success'])
        self.assertFalse(success['trigger_only_on_failure'])
        self.assertTrue(failure['trigger_only_on_failure'])
        self.assertFalse(failure['trigger_only_on_success'])
        self.assertFalse(failure['queue'])
        self.assertEqual(success['outputs'], failure['outputs'])
        reference_input = demo.fns[fn_ids['prepare']].inputs[-1]
        self.assertEqual(reference_input.label, 'Đáp án chuẩn để chấm điểm (tùy chọn)')
        self.assertIs(demo.fns[fn_ids['publish']].inputs[-1], reference_input)
        for name in ['prepare', 'compute', 'publish', 'recover']:
            self.assertEqual(demo.fns[fn_ids[name]].api_visibility, 'private')
        self.assertEqual(demo.fns[fn_ids['compute']].concurrency_limit, 1)
        self.assertEqual(demo.fns[fn_ids['compute']].concurrency_id, 'demo-inference')


class ReferenceScoringFlowTests(unittest.TestCase):
    """Exercise the real engine flow with generation and metric models replaced."""

    def run_fake(self, reference=None, custom=False, scoring_error=False):
        stored = {'id': 'pmid', 'question': 'Stored question?', 'context': 'Stored context.',
                  'references': ['Stored gold'], 'prompt_ids': {'student': [11, 22], 'teacher': [33]}}
        data = SimpleNamespace(tests={'pubmedqa': {'pmid': stored}}, cases={'pubmedqa': []},
                               results={'pubmedqa': {method: {'best': {'step': 157}}
                                                     for method in ['raw_text', 'uld']}})
        engine = InferenceEngine(data)
        engine.model = Mock()
        engine.device = SimpleNamespace(type='cpu')
        engine.models = {'student': {'revision': 'test-revision'}}
        engine.tokenizers = {'student': object(), 'teacher': object()}
        engine.load = Mock()
        engine.pubmed_scorer = Mock(settings={'stub': True})
        engine.pubmed_scorer.score.return_value = {
            method: {'rouge_l': 25.0, 'bertscore_f1': 88.0} for method in ['raw_text', 'uld']}
        if scoring_error:
            engine.pubmed_scorer.score.side_effect = RuntimeError('Scorer unavailable')
        question, context = ('New question?', 'New context.') if custom else (stored['question'], stored['context'])
        fitted = dict(stored, id='custom', question=question, context=context, references=[])
        with TemporaryDirectory() as tmp, patch.object(demo_inference, 'ROOT', Path(tmp)), \
                patch('ckp_uld.modeling.fit_prompt', return_value=fitted) as fit, \
                patch('demo_generation.generate_with_scores',
                      side_effect=[{'prediction': 'CE answer'}, {'prediction': 'ULD answer'}]) as generate:
            if scoring_error:
                with self.assertLogs('demo_inference', level='ERROR'):
                    result = engine.run('pubmedqa', question, context, reference)
            else:
                result = engine.run('pubmedqa', question, context, reference)
        return engine, result, fit, generate

    def test_explicit_empty_reference_does_not_reuse_stored_gold(self):
        engine, result, fit, _ = self.run_fake(reference='')
        fit.assert_not_called()
        engine.pubmed_scorer.score.assert_not_called()
        self.assertEqual(result['references'], [])
        self.assertIsNone(result['scores'])
        self.assertIsNone(result['score_error'])
        self.assertEqual(result['outputs']['uld']['prediction'], 'ULD answer')

    def test_cli_without_override_can_score_against_the_stored_reference(self):
        engine, result, _, _ = self.run_fake()
        engine.pubmed_scorer.score.assert_called_once_with(
            {'raw_text': 'CE answer', 'uld': 'ULD answer'}, ['Stored gold'])
        self.assertEqual(result['reference_source'], 'stored test reference')
        self.assertIsNotNone(result['scores'])

    def test_custom_input_without_reference_skips_scoring(self):
        engine, result, fit, _ = self.run_fake(custom=True)
        fit.assert_called_once()
        engine.pubmed_scorer.score.assert_not_called()
        self.assertEqual(result['references'], [])
        self.assertIsNone(result['scores'])

    def test_user_reference_is_only_sent_to_scorer_not_generation(self):
        secret = 'Reference used exclusively for scoring'
        engine, result, fit, generate = self.run_fake(reference='  ' + secret + '  ', custom=True)
        self.assertEqual(fit.call_args.args[0]['references'], [])
        self.assertNotIn(secret, json.dumps(fit.call_args.args[0]))
        for call in generate.call_args_list:
            self.assertNotIn(secret, json.dumps(call.args[2]))
        engine.pubmed_scorer.score.assert_called_once_with(
            {'raw_text': 'CE answer', 'uld': 'ULD answer'}, [secret])
        self.assertEqual(result['references'], [secret])
        self.assertEqual(result['reference_source'], 'user scoring reference')

    def test_scoring_error_keeps_generated_answers_and_reference(self):
        _, result, _, _ = self.run_fake(reference='Gold', scoring_error=True)
        self.assertIsNone(result['scores'])
        self.assertTrue(result['score_error'])
        self.assertEqual(result['references'], ['Gold'])
        self.assertEqual(result['outputs']['raw_text']['prediction'], 'CE answer')
        self.assertEqual(result['outputs']['uld']['prediction'], 'ULD answer')
        self.assertGreaterEqual(result['response_seconds'], result['score_seconds'])


class OfflinePreflightTests(unittest.TestCase):
    def test_missing_backbone_fails_before_model_load(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            run = root / 'run'
            run.mkdir()
            models = {'teacher': {'repo': 'teacher', 'revision': 't-rev'},
                      'student': {'repo': 'student', 'revision': 's-rev'}}
            (run / 'models.json').write_text(json.dumps(models), encoding='utf-8')
            for role, info in models.items():
                folder = root / 'checkpoints/models' / role / info['revision']
                folder.mkdir(parents=True)
                for name in ['config.json', 'tokenizer.json', 'tokenizer_config.json']:
                    (folder / name).write_text('{}', encoding='utf-8')
            data = SimpleNamespace(runs={'qed': run}, results={'qed': {
                'raw_text': {'best': {'adapter': 'ce'}}, 'uld': {'best': {'adapter': 'uld'}}}})
            engine = InferenceEngine(data)
            with patch.object(demo_inference, 'ROOT', root), self.assertRaises(FileNotFoundError) as exc:
                engine.check_assets()
            self.assertTrue(str(exc.exception).endswith('model.safetensors'))
            self.assertIsNone(engine.model)


if __name__ == '__main__':
    unittest.main()
