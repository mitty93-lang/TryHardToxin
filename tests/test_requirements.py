import json
import shutil
import tempfile
import unittest
from pathlib import Path
from tools.check_requirements import ROOT, verify

class RequirementsTests(unittest.TestCase):
    def test_repository_traceability(self):
        self.assertTrue(verify()["traceability_valid"])
        self.assertFalse(verify()["production_qualified"])

    def test_missing_track_is_not_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = json.loads((ROOT / "requirements.json").read_text(encoding="utf-8"))
            data["tracks"] = data["tracks"][1:]
            (root / "requirements.json").write_text(json.dumps(data), encoding="utf-8")
            self.assertIn("missing baseline: THT-R01", verify(root)["errors"])

    def test_unsubstantiated_qualification_is_not_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = json.loads((ROOT / "requirements.json").read_text(encoding="utf-8"))
            data["tracks"][0]["status"] = "qualified"
            (root / "requirements.json").write_text(json.dumps(data), encoding="utf-8")
            self.assertIn("THT-R01: qualification evidence absent", verify(root)["errors"])
