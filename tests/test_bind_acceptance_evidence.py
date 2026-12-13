# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from bind_acceptance_evidence import bind, planned

BUILD="9"*64


class EvidenceBinding(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.file=self.root/"local-evidence.txt"
        self.file.write_bytes(b"private benign evidence content")
        self.sha=hashlib.sha256(self.file.read_bytes()).hexdigest()
        self.row={"id":"THT-001","stage":"synthetic","artifact":self.file.name,
                  "sha256":self.sha,"result":"pass"}

    def doc(self,rows):
        return {"schema":1,"build":BUILD,"entries":rows}

    def test_actual_catalogue_unassessed(self):
        r=bind(self.doc([]),BUILD,self.root)
        self.assertEqual(r["case_count"],24)
        self.assertEqual(r["stage_count"],62)
        self.assertEqual(r["counts"]["missing"],62)
        self.assertFalse(r["production_qualified"])

    def test_correct_byte_binding(self):
        r=bind(self.doc([self.row]),BUILD,self.root)
        self.assertEqual(r["counts"]["recorded_pass"],1)
        self.assertEqual(r["distinct_files_verified"],1)
        self.assertNotIn("private benign",json.dumps(r))
        self.assertNotIn("local-evidence",json.dumps(r))

    def test_digest_mismatch(self):
        self.file.write_bytes(b"changed")
        r=bind(self.doc([self.row]),BUILD,self.root)
        self.assertEqual(r["case_evidence"]["THT-001"]["synthetic"],"unverified_artifact")

    def test_missing_artifact(self):
        self.file.unlink()
        r=bind(self.doc([self.row]),BUILD,self.root)
        self.assertEqual(r["counts"]["unverified_artifact"],1)

    def test_evidenced_failure_is_not_pass(self):
        self.row["result"]="fail"
        r=bind(self.doc([self.row]),BUILD,self.root)
        self.assertEqual(r["counts"]["recorded_fail"],1)
        self.assertEqual(r["counts"]["recorded_pass"],0)

    def test_wrong_build(self):
        with self.assertRaises(ValueError):
            bind(self.doc([self.row]),"8"*64,self.root)

    def test_duplicate_slot_or_unknown_stage(self):
        with self.assertRaises(ValueError):
            bind(self.doc([self.row,self.row]),BUILD,self.root)
        with self.assertRaises(ValueError):
            bind(self.doc([dict(self.row,stage="undocumented")]),BUILD,self.root)

    def test_path_confinement(self):
        with self.assertRaises(ValueError):
            bind(self.doc([dict(self.row,artifact="../elsewhere")]),BUILD,self.root)

    def test_conflicting_file_hashes(self):
        two=dict(self.row,stage="emulator",sha256="a"*64)
        with self.assertRaises(ValueError):
            bind(self.doc([self.row,two]),BUILD,self.root)

    def test_full_fixture_records_not_certification(self):
        rows=[]
        for case, stages in planned().items():
            for stage in stages:
                file=self.root/f"{case}-{stage}.txt"
                file.write_bytes(f"benign recorded {case} {stage}".encode())
                rows.append(dict(self.row,id=case,stage=stage,artifact=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
        r=bind(self.doc(rows),BUILD,self.root)
        self.assertEqual(r["outcome"],"recorded_evidence_present")
        self.assertEqual(r["distinct_files_verified"],62)
        self.assertFalse(r["production_qualified"])

    def test_actual_cli_reports_review_for_missing(self):
        p=self.root/"ledger.json"
        p.write_text(json.dumps(self.doc([])))
        proc=subprocess.run([sys.executable,"-B",str(ROOT/"tools/bind_acceptance_evidence.py"),"--ledger",str(p),
                             "--expected-build-sha256",BUILD,"--evidence-root",str(self.root)],capture_output=True,check=False)
        self.assertEqual(proc.returncode,1)
        self.assertEqual(json.loads(proc.stdout)["counts"]["missing"],62)
