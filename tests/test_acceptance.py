import unittest
from acceptance import specification,evaluate,Triage,default_triage
B='a'*64
H='b'*64
class AcceptanceTests(unittest.TestCase):
 def evidence(self):return [{'id':r['id'],'stage':s,'build':B,'artifact_sha256':H,'environment':'fixture','result':'pass'} for r in specification() for s in r['required']]
 def test_all_families(self):self.assertEqual(len(specification()),24);self.assertEqual(len({r['id'] for r in specification()}),24)
 def test_empty_blocks(self):self.assertFalse(evaluate([],B)['evidence_complete'])
 def test_complete_never_claims_release(self):
  r=evaluate(self.evidence(),B);self.assertTrue(r['evidence_complete']);self.assertFalse(r['production_qualified'])
 def test_missing_hardware(self):self.assertFalse(evaluate([x for x in self.evidence() if x['stage']!='hardware'],B)['evidence_complete'])
 def test_mismatched_build(self):self.assertFalse(evaluate(self.evidence(),'c'*64)['evidence_complete'])
 def test_duplicate_conflicts(self):
  x=self.evidence();x.append(dict(x[0],result='fail'));self.assertFalse(evaluate(x,B)['evidence_complete'])
 def test_invalid_digest(self):
  x=self.evidence();x[0]['artifact_sha256']='';self.assertFalse(evaluate(x,B)['evidence_complete'])
 def test_failed_evidence(self):
  x=self.evidence();x[0]['result']='fail';self.assertFalse(evaluate(x,B)['evidence_complete'])
 def test_invalid_build(self):
  with self.assertRaises(ValueError):evaluate([],'abc')
 def test_classifier_unknown(self):self.assertEqual(default_triage().suggest('zzzzzzzzzzzz'),[])
 def test_classifier_review(self):self.assertTrue(all(x['status']=='review_required' for x in default_triage().suggest('unauthorized debugging')))
 def test_classifier_fit(self):
  t=Triage([('THT-001','boot boot integrity'),('THT-014','proxy dns network')]);self.assertEqual(t.suggest('proxy dns')[0]['family'],'THT-014')
