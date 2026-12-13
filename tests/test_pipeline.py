import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from tools.qualification import execute
from tools.retry import retry
from tools.ci_avd import images, sdk_matches
from tools.source_integrity import verify

class PipelineTests(unittest.TestCase):
    def test_independent_stages_preserve_failure_and_continue(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)/'results'
            stages = [('first',[sys.executable,'-c','raise SystemExit(7)'],5),
                      ('second',[sys.executable,'-c','print("done")'],5)]
            r=execute(stages,out)
            self.assertFalse(r['all_required_pass']); self.assertEqual([x['result'] for x in r['stages']],['needs_rework','pass'])
            self.assertEqual(json.loads((out/'qualification.json').read_text()),r)
            self.assertEqual(hashlib.sha256((out/'second.log').read_bytes()).hexdigest(),r['stages'][1]['sha256'])
    def test_timeout_and_missing_command_do_not_cancel_later_stage(self):
        with tempfile.TemporaryDirectory() as td:
            def fake(args, **kwargs):
                if args[0]=='timeout': raise subprocess.TimeoutExpired(args,1)
                if args[0]=='missing': raise FileNotFoundError()
                return subprocess.CompletedProcess(args,0)
            r=execute([('one',['timeout'],1),('two',['missing'],1),('three',['okay'],1)],Path(td)/'results',runner=fake)
            self.assertEqual([x['result'] for x in r['stages']],['incomplete','incomplete','pass'])
    def test_retry_recovers(self):
        codes=iter([2,0]); delays=[]
        self.assertEqual(retry(['build'],runner=lambda *a,**k:subprocess.CompletedProcess(a,next(codes)),sleep=delays.append),0)
        self.assertEqual(delays,[3])
    def test_retry_exhausts_budget(self):
        calls=[]
        def fake(*a,**k): calls.append(a); raise subprocess.TimeoutExpired(a,1)
        self.assertEqual(retry(['build'],attempts=2,runner=fake,sleep=lambda x:None),124)
        self.assertEqual(len(calls),2)
    def test_exact_image_scope(self):
        listing='  system-images;android-35;google_apis;x86_64 | 5 | a\n system-images;android-37.2;default;x86_64 | 1 | b\n system-images;android-37.2;google_apis;arm64-v8a | 1 | c\n'
        self.assertEqual(images(listing,'37.2'),['system-images;android-37.2;default;x86_64'])
        self.assertEqual(images(listing,'36'),[])
        with self.assertRaises(ValueError): images(listing,'35;bad')
    def test_manifest_does_not_accept_bad_digest(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); (root/'file').write_text('one'); (root/'SOURCE-SHA256.json').write_text(json.dumps({'file':'0'*64,'../outside':'0'*64}))
            with self.assertRaises(ValueError):
                verify(root)

    def test_exact_16k_image_scope(self):
        listing = 'system-images;android-37.2;google_apis_ps16k;x86_64 | 7 | Google APIs 16 KB\n' + 'system-images;android-37.2-beta3;google_apis_ps16k;x86_64 | 3 | beta\n'
        self.assertEqual(images(listing, '37.2'), ['system-images;android-37.2;google_apis_ps16k;x86_64'])
        self.assertEqual(images(listing, '37.1'), [])

    def test_runtime_sdk_full_version(self):
        self.assertTrue(sdk_matches('37.2', '37', '37.2', ''))
        self.assertTrue(sdk_matches('35', '35', '', ''))
        self.assertTrue(sdk_matches('36', '36', '36.0', ''))
        self.assertTrue(sdk_matches('37.2', '37', '', '2'))
        for args in [('37.2','37','',''),('37.2','37','37.1',''),('37.2','36','37.2',''),('37.2','37','37.2','1'),('37.2','37','bad','2')]:
            with self.subTest(args=args):
                self.assertFalse(sdk_matches(*args))
