from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from audit_qualification_delivery import BASE, JOBS, WORKFLOW_ID, inspect_jobs


def sample():
    run={'name':'Qualification','id':77,'workflow_id':WORKFLOW_ID,'jobs_url':BASE+'77/jobs',
         'status':'completed','conclusion':'success'}
    jobs=[{'name':n,'id':k,'run_id':77,'status':'completed','conclusion':'success'}
          for k,n in enumerate(JOBS,1)]
    return run,{'jobs':jobs}


class QualificationJobTriage(unittest.TestCase):
    def test_all_jobs_without_artifact_claim(self):
        run,jobs=sample()
        result=inspect_jobs(run,jobs,77)
        self.assertEqual(result['outcome'],'job_roster_matches')
        self.assertFalse(result['artifact_bytes_verified'])
        self.assertFalse(result['production_qualified'])

    def test_missing_pending_and_retry_are_distinct(self):
        run,jobs=sample()
        run['status']='in_progress';run['conclusion']=None
        jobs['jobs'].pop()
        jobs['jobs'][0].update(status='in_progress',conclusion=None)
        jobs['jobs'][1]['conclusion']='cancelled'
        result=inspect_jobs(run,jobs,77)
        self.assertEqual(result['pending_jobs'],[JOBS[0]])
        self.assertEqual(result['retry_candidates'],[JOBS[1]])
        self.assertEqual(result['unreported_jobs'],[JOBS[-1]])
        self.assertEqual(result['outcome'],'review')

    def test_foreign_job_rejected(self):
        run,jobs=sample()
        jobs['jobs'][0]['run_id']=78
        with self.assertRaises(ValueError):
            inspect_jobs(run,jobs,77)
