import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from check_workflow_step_parity import compare, inventory


def specimen(run):
    return {'total_count':1,'jobs':[{'id':run+7,'run_id':run,'run_attempt':1,
            'name':'host','status':'completed','conclusion':'success',
            'steps':[{'number':1,'name':'Checkout','status':'completed','conclusion':'success'},
                     {'number':4,'name':'Test','status':'completed','conclusion':'success'}]}]}


class WorkflowStepParity(unittest.TestCase):
    def test_ids_ignored_after_run_binding(self):
        r=compare(inventory(specimen(11),11,1),inventory(specimen(12),12,1))
        self.assertTrue(r['parity'])
        self.assertEqual(r['baseline_steps'],2)

    def test_step_status_or_name_drift(self):
        base=specimen(11)
        for mutation in ({'name':'Other'}, {'conclusion':'skipped'}):
            new=copy.deepcopy(base);new['jobs'][0]['steps'][1].update(mutation)
            r=compare(inventory(base,11,1),inventory(new,11,1))
            self.assertFalse(r['parity'])
            self.assertEqual(r['changed_jobs']['host']['changed_steps'][0]['step_number'],4)

    def test_missing_step(self):
        base=specimen(11);new=copy.deepcopy(base);new['jobs'][0]['steps'].pop()
        r=compare(inventory(base,11,1),inventory(new,11,1))
        self.assertEqual(r['changed_jobs']['host']['missing_steps'],[4])

    def test_duplicate_step(self):
        x=specimen(11);x['jobs'][0]['steps'][1]['number']=1
        with self.assertRaises(ValueError): inventory(x,11,1)

    def test_foreign_run_or_attempt(self):
        for run,attempt in ((11,2),(12,1)):
            with self.assertRaises(ValueError): inventory(specimen(11),run,attempt)

    def test_incomplete_api_page(self):
        x=specimen(11);x['total_count']=2
        with self.assertRaises(ValueError): inventory(x,11,1)

    def test_nonterminal_step(self):
        x=specimen(11);x['jobs'][0]['steps'][1]['status']='in_progress'
        with self.assertRaises(ValueError): inventory(x,11,1)
