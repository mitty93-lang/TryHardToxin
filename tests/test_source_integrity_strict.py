# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
import source_integrity as integrity


class SourceIntegrityTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        (self.root/"note.txt").write_text("ordinary checked-in data")
        self.sha=hashlib.sha256((self.root/"note.txt").read_bytes()).hexdigest()

    def manifest(self, values):
        (self.root/integrity.MANIFEST).write_text(json.dumps(values),encoding="utf-8")

    def test_actual_project(self):
        n, bad=integrity.verify(ROOT)
        self.assertGreater(n,100)
        self.assertEqual(bad,[])

    def test_valid_small_manifest(self):
        self.manifest({"note.txt":self.sha})
        self.assertEqual(integrity.verify(self.root),(1,[]))

    def test_modified_or_missing_file(self):
        (self.root/"note.txt").write_text("changed")
        self.manifest({"note.txt":self.sha,"missing.txt":self.sha})
        self.assertEqual(integrity.verify(self.root),(2,["missing.txt","note.txt"]))

    def test_duplicate_manifest_keys(self):
        s=f'{{"note.txt":"{self.sha}","note.txt":"{self.sha}"}}'
        (self.root/integrity.MANIFEST).write_text(s)
        with self.assertRaises(ValueError):
            integrity.verify(self.root)

    def test_portable_names_and_self_reference(self):
        for n in ("dir/../file", "C:/file", "foo\\bar", "NUL.txt", "x.", "source-sha256.json"):
            with self.subTest(n=n), self.assertRaises(ValueError):
                integrity.parse(json.dumps({n:self.sha}).encode())

    def test_case_alias(self):
        self.manifest({"note.txt":self.sha,"NOTE.TXT":self.sha})
        with self.assertRaises(ValueError):
            integrity.verify(self.root)

    def test_file_parent_alias(self):
        self.manifest({"note.txt":self.sha,"NOTE.TXT/sub.txt":self.sha})
        with self.assertRaises(ValueError):
            integrity.verify(self.root)

    @unittest.skipUnless(hasattr(os,"symlink"),"symlinks unavailable")
    def test_internal_symlink_rejected(self):
        touch=self.root/"alias.txt"
        try:
            touch.symlink_to(self.root/"note.txt")
        except OSError:
            self.skipTest("local symlinks unavailable")
        self.manifest({"alias.txt":self.sha})
        self.assertEqual(integrity.verify(self.root),(1,["alias.txt"]))

    def test_nonregular_directory_rejected(self):
        (self.root/"folder").mkdir()
        self.manifest({"folder":self.sha})
        self.assertEqual(integrity.verify(self.root),(1,["folder"]))

    def test_resource_limits(self):
        self.manifest({"note.txt":self.sha})
        with patch.object(integrity,"MAX_FILE",1):
            self.assertEqual(integrity.verify(self.root),(1,["note.txt"]))
        with patch.object(integrity,"MAX_MANIFEST",2):
            with self.assertRaises(ValueError):
                integrity.verify(self.root)

    def test_malformed_cli_fails_closed(self):
        tools=self.root/"tools"
        tools.mkdir()
        script=tools/"source_integrity.py"
        script.write_bytes((ROOT/"tools/source_integrity.py").read_bytes())
        (self.root/integrity.MANIFEST).write_text('{"novalue":')
        proc=subprocess.run([sys.executable,"-B",str(script)],capture_output=True,check=False)
        self.assertEqual(proc.returncode,2)
        self.assertNotIn(b"Traceback",proc.stderr)
        self.assertEqual(proc.stdout,b"")
