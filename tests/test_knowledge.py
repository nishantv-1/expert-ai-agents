import datetime
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from scripts import knowledge


class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(); self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name); (self.root / 'docs').mkdir()
        evidence = self.root / 'verified.json'; evidence.write_text('{"passed":true}')
        self.record = {'id':'KB-ASYNC-001','status':'VERIFIED','component':'backend','node_major':22,
            'expires_on':'2027-06-12','keywords':['async','concurrent','duplicate'],
            'principle':'Publish ownership before yielding; bounded single-process claim.',
            'constraints':['single process'],'prevention':['controlled concurrent regression'],
            'evidence':[{'path':'verified.json','sha256':hashlib.sha256(evidence.read_bytes()).hexdigest()}]}
        self.write([self.record])

    def write(self, records):
        (self.root / 'docs/learning-records.json').write_text(json.dumps(records))

    def select(self, query='ASYNC concurrent duplicate'):
        return knowledge.select(self.root, query, component='backend', node_major=22, today=datetime.date(2026,12,12))

    def test_relevant_verified_record_with_traceable_keyword_rationale(self):
        selected = self.select()
        self.assertEqual([r['id'] for r in selected], ['KB-ASYNC-001'])
        self.assertEqual(selected[0]['matched_keywords'], ['async','concurrent','duplicate'])
        self.assertIn('VERIFIED'.lower(), selected[0]['rationale'])
        self.assertTrue(selected[0]['record_sha256'])

    def test_irrelevant_and_single_keyword_queries_are_excluded(self):
        self.assertEqual(self.select('schema postgres migration'), [])
        self.assertEqual(self.select('async schema postgres'), [])

    def test_unverified_stale_component_and_runtime_mismatch_are_excluded(self):
        for change in [{'status':'DRAFT'},{'expires_on':'2026-12-11'},{'component':'frontend'},{'node_major':20}]:
            with self.subTest(change=change):
                self.write([self.record | change]); self.assertEqual(self.select(), [])

    def test_missing_changed_or_unlinked_evidence_is_excluded(self):
        for evidence in [[],[{'path':'missing','sha256':'0'*64}],[{'path':'verified.json','sha256':'0'*64}]]:
            self.write([self.record | {'evidence':evidence}]); self.assertEqual(self.select(), [])

    def test_identical_duplicates_deduplicate_and_conflicting_ids_fail_closed(self):
        self.write([self.record,self.record]); self.assertEqual(len(self.select()),1)
        self.write([self.record,self.record | {'principle':'conflicting record'}]); self.assertEqual(self.select(),[])

    def test_evidence_path_cannot_escape_repository_or_follow_external_symlink(self):
        with tempfile.TemporaryDirectory() as outside:
            file = Path(outside) / 'secret'; file.write_text('outside')
            for path in [str(file),'../outside','link']:
                if path=='link': (self.root / path).symlink_to(file)
                self.write([self.record | {'evidence':[{'path':path,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}]}])
                self.assertEqual(self.select(),[])

    def test_selected_material_excludes_context_patch_and_commands(self):
        self.write([self.record | {'source_patch':'answer','commands':['shell authority'],'context':'source implementation'}])
        result = self.select()[0]
        self.assertNotIn('source_patch', result); self.assertNotIn('commands', result); self.assertNotIn('context',result)

    def test_deterministic_ranking_is_bounded_to_one(self):
        self.write([self.record | {'id':'KB-Z'},self.record | {'id':'KB-A'}])
        self.assertEqual([r['id'] for r in self.select()],['KB-A'])
