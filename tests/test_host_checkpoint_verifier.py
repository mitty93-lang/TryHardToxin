# SPDX-License-Identifier: MIT
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"tools"))
from verify_host_qualification import STAGES, inspect

def archive(state="completed", count=5, active=None, reason=None, **kwargs):
    buf=io.BytesIO()
    rows=[]
    with ZipFile(buf,"w") as z:
        for name in STAGES[:count]:
            payload=b"benign diagnostic"
            row={"stage":name,"result":"pass","exit_code":0,"log":name+".log",
                 "sha256":hashlib.sha256(payload).hexdigest()}
            if reason and name==STAGES[count-1]:
                row.update(reason=reason,result="incomplete",exit_code=None)
            rows.append(row)
            z.writestr(row["log"],payload)
        doc={"stages":rows,"all_required_pass":count==5 and not reason}
        if state is not None:
            doc.update(planned_stages=list(STAGES),active_stage=active,state=state)
        doc.update(kwargs)
        z.writestr("qualification.json",json.dumps(doc))
    return buf.getvalue()

class CheckpointVerifier(unittest.TestCase):
    def test_completed(self):
        self.assertEqual(inspect(archive())["checkpoint_state"],"completed")
    def test_legacy(self):
        self.assertEqual(inspect(archive(None))["outcome"],"verified_pass")
    def test_running(self):
        self.assertEqual(inspect(archive("running",1,STAGES[1]))["outcome"],"verified_review")
    def test_interrupted(self):
        self.assertEqual(inspect(archive("interrupted",1,reason="KeyboardInterrupt"))["outcome"],"verified_review")
    def test_forged_completion(self):
        with self.assertRaises(ValueError):
            inspect(archive("completed",1))
    def test_wrong_active(self):
        with self.assertRaises(ValueError):
            inspect(archive("running",1,STAGES[2]))
    def test_wrong_plan(self):
        with self.assertRaises(ValueError):
            inspect(archive(planned_stages=list(reversed(STAGES))))
    def test_wrong_interrupt_reason(self):
        with self.assertRaises(ValueError):
            inspect(archive("interrupted",1,reason="TimeoutExpired"))
    def test_marker_without_full_schema(self):
        with self.assertRaises(ValueError):
            inspect(archive(None,active_stage=None))
    def test_running_accepts_no_complete_receipt(self):
        with self.assertRaises(ValueError):
            inspect(archive("running",5))
