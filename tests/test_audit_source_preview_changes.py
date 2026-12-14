# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import warnings
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from audit_source_preview_changes import archive_path, check_archive, compare, MANIFEST


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(files, manifest=None, extras=()):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as z:
        z.writestr(MANIFEST, json.dumps(manifest if manifest is not None else
                                       {name: digest(value) for name, value in files.items()}))
        for name, payload in list(files.items()) + list(extras):
            z.writestr(name, payload)
    return stream.getvalue()


def decision(added=(), removed=(), modified=()):
    return {"schema": 1, "added": list(added), "removed": list(removed), "modified": list(modified)}


class PreviewDiff(unittest.TestCase):
    def setUp(self):
        self.old = check_archive(encode({"doc/keep.md": b"same", "old.py": b"old", "edit.py": b"a"}))
        self.new = check_archive(encode({"doc/keep.md": b"same", "new.py": b"new", "edit.py": b"b"}))

    def test_exact(self):
        p = compare(self.old, self.new, decision(["new.py"], ["old.py"], ["edit.py"]))
        self.assertEqual(p["outcome"], "matches_approved")
        self.assertFalse(p["production_qualified"])

    def test_unexpected(self):
        p = compare(self.old, self.new, decision(removed=["old.py"]))
        self.assertEqual(p["unexpected"], {"added": ["new.py"], "removed": [], "modified": ["edit.py"]})

    def test_missing_reviewed_path(self):
        p = compare(self.old, self.new, decision(["new.py", "nothere.py"], ["old.py"], ["edit.py"]))
        self.assertEqual(p["approved_but_unseen"]["added"], ["nothere.py"])
        self.assertEqual(p["outcome"], "review")

    def test_unchanged(self):
        self.assertEqual(compare(self.old, self.old, decision())["outcome"], "matches_approved")

    def test_duplicate_approvals(self):
        with self.assertRaises(ValueError):
            compare(self.old, self.new, decision(["New.py"], ["new.py"]))

    def test_wrong_member_hash(self):
        with self.assertRaises(ValueError):
            check_archive(encode({"test.py": b"changed"}, {"test.py": "a"*64}))

    def test_hidden_member(self):
        with self.assertRaises(ValueError):
            check_archive(encode({"test.py": b"a"}, extras=(("hidden.py", b"b"),)))

    def test_windows_and_parent_paths(self):
        for name in ("../other.py", "CON.txt", "c:/a"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                check_archive(encode({name: b"x"}))

    def test_parent_file_alias(self):
        with self.assertRaises(ValueError):
            check_archive(encode({"file": b"a", "file/other.py": b"b"}))

    def test_casefold_and_duplicate_members(self):
        with self.assertRaises(ValueError):
            check_archive(encode({"a.py": b"a", "A.py": b"b"}))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            with self.assertRaises(ValueError):
                check_archive(encode({"a.py": b"a"}, extras=(("a.py", b"b"),)))

    def test_archive_transport_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "archive.zip"
            raw = encode({"one.py": b"1"})
            p.write_bytes(raw)
            self.assertEqual(archive_path(p, digest(raw)), raw)
            with self.assertRaises(ValueError):
                archive_path(p, "a"*64)


class PairBoundApprovals(unittest.TestCase):
    def admission(self):
        return {'schema':2,'added':[],'removed':[],'modified':['demo.txt'],
                'base_sha256':'1'*64,'candidate_sha256':'2'*64}

    def test_exact_pair_and_legacy_have_distinct_evidence(self):
        old,new={'demo.txt':'a'},{'demo.txt':'b'}
        bound=compare(old,new,self.admission(),archive_hashes=('1'*64,'2'*64))
        self.assertEqual(bound['outcome'],'matches_approved')
        self.assertTrue(bound['approval_archive_bound'])
        self.assertFalse(compare(old,new,decision(modified=['demo.txt']))['approval_archive_bound'])

    def test_different_bytes_same_path_cannot_reuse_approval(self):
        with self.assertRaises(ValueError):
            compare({'demo.txt':'a'},{'demo.txt':'c'},self.admission(),archive_hashes=('1'*64,'3'*64))

    def test_reversed_or_unverified_pair_does_not_match(self):
        for pair in (('2'*64,'1'*64),None):
            with self.assertRaises(ValueError):
                compare({'demo.txt':'a'},{'demo.txt':'b'},self.admission(),archive_hashes=pair)
