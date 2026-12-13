# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from check_requirements_parity import compare, verify_docs


def doc():
    return {"schema":1,"tracks":[{"id":"THT-R01","title":"Routine defense","requirement":"Keep records",
            "acceptance":"Review proof", "status":"open","paths":["doc.txt","docs/guide.md"]}]}


def md():
    return ("## THT-R01 — Routine defense\n\n**Requirement:** Keep records\n\n"
            "**Acceptance:** Review proof\n\n**Current planning status:** open.\n\n"
            "**Traceability:** [guide](guide.md) · [doc](../doc.txt)\n")


class Parity(unittest.TestCase):
    def test_current_actual_docs(self):
        result=verify_docs(ROOT)
        self.assertTrue(result["documentation_parity_valid"])
        self.assertEqual(result["requirements"],17)
        self.assertFalse(result["production_qualified"])

    def test_small_model_valid(self):
        self.assertTrue(compare(doc(),md())["documentation_parity_valid"])

    def test_missing_tool_path_and_unlisted_path(self):
        r=compare(doc(),md().replace("../doc.txt","../legacy.txt"))
        diff=r["differences"]["THT-R01"]
        self.assertEqual(diff["missing_source_paths"],["doc.txt"])
        self.assertEqual(diff["extra_source_paths"],["legacy.txt"])

    def test_title_requirement_acceptance_and_status_drift(self):
        s=md().replace("Routine defense","Another title").replace("Review proof","Some proof")
        s=s.replace("Keep records","Store records").replace("open.","qualified.")
        r=compare(doc(),s)
        self.assertEqual(r["differences"]["THT-R01"]["field_drift"],["title","requirement","acceptance","status"])

    def test_missing_and_extra_sections(self):
        r=compare(doc(),md().replace("THT-R01","THT-R02"))
        self.assertEqual(r["missing_sections"],["THT-R01"])
        self.assertEqual(r["extra_sections"],["THT-R02"])

    def test_repeated_markdown_record(self):
        with self.assertRaises(ValueError):
            compare(doc(),md()+md())

    def test_repeated_field(self):
        with self.assertRaises(ValueError):
            compare(doc(),md()+"**Requirement:** A second value\n")

    def test_duplicate_alias_targets(self):
        with self.assertRaises(ValueError):
            compare(doc(),md().replace("[doc](../doc.txt)","[also guide](../docs/guide.md)"))

    def test_external_trace_link_rejected(self):
        with self.assertRaises(ValueError):
            compare(doc(),md().replace("../doc.txt","https://example.com/doc"))

    def test_escaping_path_rejected(self):
        with self.assertRaises(ValueError):
            compare(doc(),md().replace("../doc.txt","../../doc.txt"))

    def test_cli_flags_real_format_drift(self):
        with tempfile.TemporaryDirectory() as root:
            d=Path(root)
            (d/"docs").mkdir()
            (d/"requirements.json").write_text(json.dumps(doc()),encoding="utf-8")
            (d/"docs/REQUIREMENTS.md").write_text(md().replace("open.","partial."),encoding="utf-8")
            result=subprocess.run([sys.executable,"-B",str(ROOT/"tools/check_requirements_parity.py"),
                                   "--root",root],capture_output=True,check=False)
            self.assertEqual(result.returncode,2)
            self.assertEqual(json.loads(result.stdout)["differences"]["THT-R01"]["field_drift"],["status"])
