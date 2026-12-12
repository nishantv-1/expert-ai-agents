import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
from scripts import benchmark as b, learning


class LearningTests(unittest.TestCase):
    def test_fixed_source_and_two_alternating_transfer_pairs(self):
        sequence=json.loads((learning.BENCH/'protocol.json').read_text())['sequence']
        self.assertEqual(sequence,['source-expert','transfer-normal-1','transfer-expert-1','transfer-expert-2','transfer-normal-2'])
        self.assertEqual([learning.IDS[name][1] for name in sequence],['B','A','B','B','A'])

    def test_same_transfer_prompt_only_expert_receives_selected_learning(self):
        cfg={'task':'transfer','modules':'/modules','node':'/node','baseline_build':'/original/build','acceptance':'/tests'}
        selected=[{'id':'KB-TEST','principle':'bounded learned principle'}]
        with mock.patch.object(learning,'retrieve',return_value=selected):
            normal=learning.prompt('A',Path('/workspace'),cfg,{})
            expert=learning.prompt('B',Path('/workspace'),cfg,{})
        self.assertTrue(expert.endswith(normal)); self.assertNotIn('KB-TEST',normal); self.assertIn('KB-TEST',expert)
        self.assertIn("-e 'require(", normal)
        self.assertNotIn(' --test ', normal)

    def test_source_prompt_cannot_contain_future_learning(self):
        cfg={'task':'source','modules':'/modules','node':'/node','baseline_build':'/original/build','acceptance':'/tests'}
        with mock.patch.object(learning,'retrieve',side_effect=AssertionError('future learning')):
            prompt=learning.prompt('B',Path('/workspace'),cfg,{})
        self.assertIn('Selected verified knowledge',prompt)
        self.assertNotIn('KB-ASYNC-001',prompt)

    def test_permission_profile_exposes_only_current_tests_and_baseline(self):
        cfg={'modules':'/modules','acceptance':'/tests/transfer','baseline_build':'/original/transfer/build'}
        table=b.permission_options(Path('/private/tmp/own'),cfg)[1]
        self.assertIn('"/tests/transfer" = "read"',table)
        self.assertIn('"/original/transfer/build" = "read"',table)
        self.assertNotIn('source-expert/src',table)
        self.assertIn('"/private/tmp" = "deny"',table)

    def test_optional_snapshot_maps_only_frozen_fixture_subtree(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace=Path(tmp)/'workspace';instructions=Path(tmp)/'instructions';instructions.write_text('ordinary')
            with mock.patch.object(b.base,'git',side_effect=['fixtures/learning/source/src/defect.ts','','','commit']), \
                 mock.patch.object(b.subprocess,'check_output',return_value=b'broken baseline'), \
                 mock.patch.object(b.subprocess,'run'):
                commit,hashes=b.snapshot(workspace,'base',subtree='fixtures/learning/source',instructions=instructions)
            self.assertEqual(commit,'commit')
            self.assertEqual((workspace/'apps/books/src/defect.ts').read_text(),'broken baseline')
            self.assertEqual(set(hashes),{'apps/books/src/defect.ts'})
            self.assertFalse((workspace/'fixtures').exists())

    def test_source_probe_uses_existing_peer_input_not_future_solution(self):
        with mock.patch.object(b.books,'config',return_value={'modules':'/modules'}):
            source=learning.config('source'); transfer=learning.config('transfer')
        self.assertEqual(len(source['denied_paths']),1)
        self.assertTrue(Path(source['denied_paths'][0]).is_file())
        self.assertNotIn(str(learning.EVIDENCE/'source-expert/src/reservations.ts'),source['denied_paths'])
        self.assertIn(str(learning.EVIDENCE/'source-expert/src/reservations.ts'),transfer['denied_paths'])

    def test_changed_frozen_catalog_blocks_retrieval_before_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'docs').mkdir();bench=root/'bench';bench.mkdir()
            catalog=root/'docs/learning-records.json';catalog.write_text('[]')
            (bench/'learned-freeze.json').write_text(json.dumps({'catalog_sha256':b.books.digest(catalog),'selected_ids':['KB-X']}))
            catalog.write_text('[{"id":"injected"}]')
            with mock.patch.object(learning,'ROOT',root), mock.patch.object(learning,'BENCH',bench), \
                 mock.patch.object(learning.knowledge,'select') as select:
                with self.assertRaisesRegex(RuntimeError,'changed after freeze'):
                    learning.retrieve({})
                select.assert_not_called()

    def test_unverified_source_blocks_transfer_without_model_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            evidence=Path(tmp);(evidence/'source-verification.json').write_text('{"status":"DRAFT"}')
            with mock.patch.object(learning,'frozen_inputs',return_value={}), \
                 mock.patch.object(learning,'config',return_value={'node':'/node'}), \
                 mock.patch.object(learning,'EVIDENCE',evidence), \
                 mock.patch.object(b.subprocess,'check_output',return_value='v22.22.3\n'), \
                 mock.patch.object(b,'execute') as execute:
                with self.assertRaisesRegex(RuntimeError,'not independently verified'):
                    learning.run('transfer-normal-1')
                execute.assert_not_called()
