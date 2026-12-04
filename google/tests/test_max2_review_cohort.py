"""Offline guards for the explicitly approved Max-2 review cohort."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from apply_max2_review_ad_status import APPROVED_REMOVE,approved_cohort,digest

class CohortTests(unittest.TestCase):
    def setUp(self):
        ids=sorted(APPROVED_REMOVE)+[str(90000000000000+i) for i in range(21)]
        self.evidence={'scope_key':'max2-product-spend-20260904-20261202-v1','products':[
            {'product_id':pid,'subject_id':'gid://shopify/Product/'+pid} for pid in ids]}
        self.feedback=[{'subject_id':p['subject_id'],'decision':'remove' if p['product_id'] in APPROVED_REMOVE else 'keep'} for p in self.evidence['products']]
    def test_exact_approved_split(self):
        _,removed,kept=approved_cohort(self.evidence,self.feedback)
        self.assertEqual((len(removed),len(kept)),(9,21))
    def test_pending_rejected(self):
        self.feedback[0]['decision']='none'
        with self.assertRaises(ValueError):approved_cohort(self.evidence,self.feedback)
    def test_changed_remove_selection_rejected(self):
        self.feedback[0]['decision']='keep';self.feedback[-1]['decision']='remove'
        with self.assertRaises(ValueError):approved_cohort(self.evidence,self.feedback)
    def test_wrong_scope_rejected(self):
        self.evidence['scope_key']='other'
        with self.assertRaises(ValueError):approved_cohort(self.evidence,self.feedback)
    def test_duplicate_subject_rejected(self):
        self.evidence['products'][-1]=copy.deepcopy(self.evidence['products'][0])
        with self.assertRaises(ValueError):approved_cohort(self.evidence,self.feedback)
    def test_inconsistent_identity_rejected(self):
        self.evidence['products'][0]['product_id']='1'
        with self.assertRaises(ValueError):approved_cohort(self.evidence,self.feedback)
    def test_hash_includes_notes(self):
        before=digest(self.feedback);self.feedback[0]['note']='changed'
        self.assertNotEqual(before,digest(self.feedback))

if __name__=='__main__':unittest.main()
