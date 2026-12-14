from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from review_qualification_runner import review


class RunnerEvidence(unittest.TestCase):
    def run_review(self, commit="a"*40, **fields):
        job=dict(id=9,run_id=5,head_sha="a"*40,run_attempt=1,
                 name="host (macos-latest)",status="completed",conclusion="cancelled")
        job.update(fields)
        return review({"jobs":[job],"total_count":1},5,commit,1)

    def test_no_runner_is_distinct_from_missing_evidence(self):
        self.assertEqual(self.run_review(steps=[],runner_id=0)["non_success"][0]["evidence"],
                         "no_runner_or_steps_recorded")
        self.assertEqual(self.run_review()["non_success"][0]["evidence"],
                         "runner_or_step_metadata_missing")

    def test_failure_does_not_echo_names_or_runner_values(self):
        report=self.run_review(steps=[{"conclusion":"failure","name":"private step"}],runner_id=8)
        self.assertEqual(report["non_success"][0]["evidence"],"failed_step_reported")
        self.assertNotIn("private step",str(report))
        self.assertFalse(report["root_cause_inferred"])

    def test_foreign_head_rejected(self):
        with self.assertRaises(ValueError):
            self.run_review(commit="b"*40)
