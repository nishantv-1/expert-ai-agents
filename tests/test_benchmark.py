import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts import benchmark as b
from scripts import poc_runner as runner


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_fixed_balanced_order_and_repair_budget(self):
        protocol = json.loads((b.BENCH / 'protocol.json').read_text())
        self.assertEqual([(x['pair'], x['arm']) for x in protocol['order']],
                         [(1, 'A'), (1, 'B'), (2, 'B'), (2, 'A'), (3, 'A'), (3, 'B')])
        self.assertEqual(protocol['max_model_calls'], 2)
        self.assertEqual(protocol['timeout_seconds'], 900)

    def test_unknown_tokens_are_not_zero_and_uncached_is_derived(self):
        log = self.root / 'events.jsonl'
        log.write_text(json.dumps({'type': 'turn.completed', 'usage': {'input_tokens': 15, 'cached_input_tokens': 10, 'output_tokens': 3}}))
        usage, stop = b.metrics(log)
        self.assertEqual(usage['uncached_input_tokens'], 5)
        self.assertFalse(stop)
        log.write_text('{"type":"turn.completed","usage":{"input_tokens":15}}')
        self.assertIsNone(b.metrics(log)[0]['uncached_input_tokens'])
        log.write_text('{"type":"turn.started"}')
        self.assertIsNone(b.metrics(log)[0])

    def test_quota_errors_stop_but_model_or_tool_text_does_not(self):
        log = self.root / 'events.jsonl'
        for event in [{'type':'error','message':'usage limit reached'},
                      {'type':'turn.failed','error':{'message':'model unavailable'}}]:
            log.write_text(json.dumps(event))
            self.assertTrue(b.metrics(log)[1])
        log.write_text(json.dumps({'type':'item.completed','item':{'text':'usage limit reached'}}))
        self.assertFalse(b.metrics(log)[1])

    def test_duplicate_or_uncertain_run_never_invokes_model(self):
        state, evidence = self.root / 'state', self.root / 'evidence'
        (evidence / 'R01').mkdir(parents=True)
        with mock.patch.object(b, 'STATE', state), mock.patch.object(b, 'EVIDENCE', evidence), mock.patch.object(runner, 'run_codex') as run:
            with self.assertRaisesRegex(RuntimeError, 'duplicate or uncertain'):
                b.execute({'id':'R01'}, {}, {}, '/codex', 0)
            run.assert_not_called()

    def test_only_expert_arm_receives_frozen_augmentation(self):
        frozen = json.loads((b.ROOT / b.books.BENCH / 'inputs.json').read_text())
        cfg = {'node':'/node', 'modules':'/modules'}
        normal = b.prompt('A', Path('/workspace'), cfg, frozen)
        expert = b.prompt('B', Path('/workspace'), cfg, frozen)
        self.assertTrue(expert.endswith(normal))
        self.assertNotIn('Frozen pre-task context', normal)
        self.assertIn((b.ROOT / b.books.BENCH / 'profile.md').read_text(), expert)
        self.assertNotIn('max_model_calls": 3', expert)
        self.assertNotIn('docs/knowledge-base.md', normal)

    def test_profile_denies_history_and_other_worktrees(self):
        options = b.permission_options(Path('/private/tmp/own'), {'modules':'/private/tmp/deps'})
        table = options[1]
        for name in ('/Users/nishant/projects', '/private/tmp', str(Path.home() / '.codex')):
            self.assertIn(json.dumps(name) + ' = "deny"', table)
        self.assertIn('"/private/tmp/own/apps/books/src" = "write"', table)
        self.assertIn('"/private/tmp/deps" = "read"', table)

    def test_runner_optional_guard_and_configuration_preserve_default_path(self):
        with mock.patch.object(runner.subprocess, 'Popen', side_effect=OSError()) as popen:
            with self.assertRaises(OSError):
                runner.run_codex('/codex', self.root, 1, 0, 'task', extra_args=b.OPTIONS, execution_home=Path('/fresh/home'), permission_profile='benchmark')
        argv = popen.call_args.args[0]
        self.assertEqual(argv[0], '/codex')
        self.assertNotIn('--sandbox', argv)
        self.assertIn('default_permissions="benchmark"', argv)
        self.assertIn('--ignore-user-config', argv)
        self.assertEqual(argv[-1], 'task')
        self.assertEqual(popen.call_args.kwargs['env']['CODEX_HOME'], '/fresh/home')

    def test_collects_all_checks_and_blocks_runtime_checks_after_failed_build(self):
        folder = self.root / 'attempt'
        folder.mkdir()
        commands = {name:[name] for name in b.books.CHECKS}
        with mock.patch.object(b.books, 'scope', return_value=['apps/books/src/main.ts']), \
             mock.patch.object(b.books, 'commands', return_value=commands), \
             mock.patch.object(b.base, 'command', return_value=(1, b'actual failure')) as command:
            checks, feedback, changed = b.verify(self.root, 'base', {'modules':'/modules'}, folder, 9999999999)
        self.assertEqual(len(checks), 8)
        self.assertEqual(command.call_count, 5)
        self.assertEqual([c['name'] for c in checks if c['status']=='BLOCKED'], ['unit','integration','api'])
        self.assertIn('actual failure', feedback)
        self.assertTrue(changed)

    def test_exit_zero_with_wrong_test_count_fails(self):
        folder = self.root / 'attempt'
        folder.mkdir()
        with mock.patch.object(b.books, 'scope', return_value=['apps/books/src/main.ts']), \
             mock.patch.object(b.books, 'commands', return_value={'build':['build'], 'unit':['unit']}), \
             mock.patch.object(b.base, 'command', return_value=(0, b'# pass 0\n')):
            checks, _, _ = b.verify(self.root, 'base', {'modules':'/modules'}, folder, 9999999999)
        self.assertEqual([c['status'] for c in checks], ['PASS', 'FAIL'])

    def test_host_failure_still_preserves_record_without_claiming_success(self):
        with mock.patch.object(b, 'STATE', self.root / 'state'), mock.patch.object(b, 'EVIDENCE', self.root / 'evidence'), \
             mock.patch.object(b, 'snapshot', side_effect=RuntimeError('failure')):
            result = b.execute({'id':'R01','arm':'A','pair':1}, {}, {'starter_commit':'base'}, '/codex', 0)
        self.assertFalse(result['final_success'])
        self.assertEqual(result['host_error'], 'RuntimeError')
        self.assertTrue((self.root / 'evidence/R01/result.json').is_file())

    def test_native_tool_sandbox_failure_blocks_before_generation(self):
        workspace = self.root / 'workspace'
        workspace.mkdir()
        with mock.patch.object(b.subprocess, 'run', return_value=mock.Mock(returncode=71)), \
             mock.patch.object(runner, 'run_codex') as run:
            with self.assertRaisesRegex(RuntimeError, 'no model call permitted'):
                b.probe(workspace, {'modules':'/modules', 'node':'/node'}, self.root / 'events')
            run.assert_not_called()

    def test_successful_native_probe_uses_cli_profile_without_model(self):
        workspace = self.root / 'workspace'
        workspace.mkdir()
        with mock.patch.object(b.subprocess, 'run', return_value=mock.Mock(returncode=0)) as command:
            result = b.probe(workspace, {'modules':'/modules', 'node':'/node'}, self.root / 'events')
        self.assertTrue(result['external_network_denied'])
        self.assertEqual(command.call_count, 1)
        self.assertEqual(command.call_args.args[0][1:4], ['sandbox','-P','benchmark'])
