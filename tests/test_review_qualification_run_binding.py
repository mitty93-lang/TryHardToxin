import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from review_qualification_run_binding import APIS, EXPECTED_REPO, PREFIX, assess, bind, metadata
from review_android_qualification_matrix import REQUIRED

RUN = 37
HEAD = "c" * 40


class RunBindingTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.paths = {}
        self.records = []
        for i, api in enumerate(APIS, 1):
            body = {"requested_api": api, "reported_sdk": api.split(".")[0],
                    "reported_full_sdk": api if api == "37.2" else "",
                    "reported_minor_sdk": "", "result": "pass",
                    "image": f"system-images;android-{api};google_apis;x86_64",
                    "apk_sha256": "a" * 64, "test_apk_sha256": "e" * 64,
                    "checks": dict.fromkeys(REQUIRED, "pass"),
                    "build_fingerprint": "SHOULD_NOT_APPEAR"}
            path = self.root / ("api-" + api + ".zip")
            fixtures = dict.fromkeys(("before.json", "after.json", "findings.json"), b"{}")
            with zipfile.ZipFile(path, "w") as z:
                for k, v in fixtures.items():
                    z.writestr("audit/one/" + k, v)
                z.writestr("audit/one/manifest.sha256.json", json.dumps({
                    k: hashlib.sha256(v).hexdigest() for k, v in fixtures.items()
                }))
                z.writestr("result.json", json.dumps(body))
            self.paths[api] = path
            n = 100 + i
            self.records.append({"name": "emulator-evidence-" + api, "id": n,
                                 "size_in_bytes": path.stat().st_size, "url": PREFIX + str(n),
                                 "archive_download_url": PREFIX + str(n) + "/zip",
                                 "digest": "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest(),
                                 "workflow_run": {"id": RUN, "head_sha": HEAD, "head_branch": "main",
                                                  "repository_id": EXPECTED_REPO,
                                                  "head_repository_id": EXPECTED_REPO}})
        self.data = {"total_count": len(self.records), "artifacts": self.records}

    def cli(self, data=None, sha=HEAD, api_override=None):
        doc = self.root / "response.json"
        doc.write_text(json.dumps(self.data if data is None else data), encoding="utf-8")
        args = [sys.executable, "-B", str(ROOT / "tools/review_qualification_run_binding.py"),
                "--metadata", str(doc), "--run-id", str(RUN), "--head-sha", sha]
        for api, path in (self.paths if api_override is None else api_override).items():
            args.extend(["--bundle", api, str(path)])
        return subprocess.run(args, text=True, capture_output=True, check=False)

    def test_cli_exact_run_and_privacy(self):
        p = self.cli()
        self.assertEqual(p.returncode, 0, p.stderr)
        r = json.loads(p.stdout)
        self.assertEqual((r["workflow_run"], r["head_sha"]), (RUN, HEAD))
        self.assertEqual(r["archive_ids"], {"35": 101, "36": 102, "37.2": 103})
        self.assertTrue(r["matrix"]["shared_app_and_test_apk_digests"])
        self.assertFalse(r["production_qualified"])
        for private in ("SHOULD_NOT_APPEAR", str(self.root), "apk_sha256"):
            self.assertNotIn(private, p.stdout + p.stderr)

    def test_wrong_run_head_or_branch_is_not_accepted(self):
        for key, value in (("id", RUN+1), ("head_sha", "d"*40), ("head_branch", "feature"),
                           ("repository_id", EXPECTED_REPO+1), ("head_repository_id", EXPECTED_REPO+1)):
            d = copy.deepcopy(self.data)
            d["artifacts"][1]["workflow_run"][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "canonical run"):
                bind(d, RUN, HEAD)

    def test_wrong_url_and_archive_url(self):
        for key in ("url", "archive_download_url"):
            data = copy.deepcopy(self.data)
            data["artifacts"][0][key] = "https://example.invalid/101"
            with self.assertRaisesRegex(ValueError, "API repository"):
                bind(data, RUN, HEAD)

    def test_pagination_or_missing_scope_is_not_ignored(self):
        for data in (dict(self.data, total_count=5),
                     {"total_count": 3, "artifacts": [*self.records[:2], {"name": "host-evidence"}]}):
            p = self.cli(data)
            self.assertEqual(p.returncode, 2)
            self.assertFalse(p.stdout)

    def test_duplicate_metadata_scope_and_digests(self):
        data = copy.deepcopy(self.data)
        data["artifacts"].append(data["artifacts"][0])
        data["total_count"] += 1
        with self.assertRaisesRegex(ValueError, "duplicate"):
            bind(data, RUN, HEAD)
        d = copy.deepcopy(self.data)
        d["artifacts"][0]["digest"] = d["artifacts"][1]["digest"]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            bind(d, RUN, HEAD)

    def test_size_confirmed_before_archive_structure(self):
        path = self.paths["37.2"]
        path.write_bytes(path.read_bytes() + b"X")
        with self.assertRaisesRegex(ValueError, "size"):
            assess(self.data, RUN, HEAD, self.paths)

    def test_bytes_not_labels_bind_archives(self):
        orig = self.paths["36"]
        initial = orig.read_bytes()
        orig.write_bytes(initial[:-1] + bytes([initial[-1] ^ 1]))
        p = self.cli()
        self.assertEqual(p.returncode, 2)
        self.assertFalse(p.stdout)

    def test_matrix_review_retains_nonpassing_result(self):
        path = self.paths["37.2"]
        changed = self.root / "new.zip"
        with zipfile.ZipFile(path) as source, zipfile.ZipFile(changed, "w") as dest:
            for name in source.namelist():
                data = source.read(name)
                if name == "result.json":
                    value = json.loads(data)
                    value["checks"]["instrumentation"] = "failed"
                    data = json.dumps(value).encode()
                dest.writestr(name, data)
        self.paths["37.2"] = changed
        self.records[2]["size_in_bytes"] = changed.stat().st_size
        self.records[2]["digest"] = "sha256:" + hashlib.sha256(changed.read_bytes()).hexdigest()
        p = self.cli()
        self.assertEqual(p.returncode, 1, p.stderr)
        self.assertEqual(json.loads(p.stdout)["outcome"], "review")

    def test_duplicate_json_and_size(self):
        target = self.root / "ambiguous.json"
        target.write_text('{"artifacts":[],"artifacts":[]}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "repeated key"):
            metadata(target)
        target.write_bytes(b" " * (1024 * 1024 + 1))
        with self.assertRaisesRegex(ValueError, "size"):
            metadata(target)

    def test_bad_commit_cannot_supply_implicit_identity(self):
        p = self.cli(sha="main")
        self.assertEqual(p.returncode, 2)
        self.assertFalse(p.stdout)

