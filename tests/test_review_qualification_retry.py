from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from review_qualification_retry import JOBS, compare

HEAD = "a"*40
MAC = "host (macos-latest)"


def snapshot(names, attempt, gaps=False):
    rows = [dict(id=100*attempt+i, name=name, run_id=123, head_sha=HEAD,
                 run_attempt=attempt, status="completed",
                 conclusion="cancelled" if name==MAC and (attempt==1 or gaps) else "success")
            for i,name in enumerate(names)]
    return dict(total_count=len(rows), jobs=rows)


class RetryReview(unittest.TestCase):
    def test_success_recovers_exact_failed_job(self):
        report = compare(snapshot(JOBS,1),snapshot([MAC],2),123,HEAD,2)
        self.assertEqual(report["recovered"],[MAC])
        self.assertEqual(len(report["retained_previous_success"]),8)
        self.assertFalse(report["workflow_conclusion_verified"])

    def test_missing_or_failed_retry_not_green(self):
        for second in [snapshot(["aggregate"],2),snapshot([MAC],2,True)]:
            self.assertFalse(compare(snapshot(JOBS,1),second,123,HEAD,2)["roster_recovered"])

    def test_wrong_identity_or_pagination_rejected(self):
        a,b=snapshot(JOBS,1),snapshot([MAC],2)
        with self.assertRaises(ValueError):
            compare(a,b,345,HEAD,2)
        b["total_count"]+=1
        with self.assertRaises(ValueError):
            compare(a,b,123,HEAD,2)
