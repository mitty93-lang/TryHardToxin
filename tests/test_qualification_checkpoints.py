# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.qualification import checkpoint, execute, hash_log, main


class QualificationCheckpoints(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.out = Path(work.name) / "results"

    def read(self):
        return json.loads((self.out/"qualification.json").read_text(encoding="utf-8"))

    def test_checkpoint_visible_before_first_command(self):
        def run(argv, **kw):
            before = self.read()
            self.assertEqual(before["stages"],[])
            self.assertEqual(before["planned_stages"],["first"])
            self.assertEqual(before["active_stage"],"first")
            self.assertEqual(before["state"],"running")
            self.assertFalse(before["all_required_pass"])
            return subprocess.CompletedProcess(argv,0)
        self.assertTrue(execute([("first",["benign"],1)],self.out,runner=run)["all_required_pass"])

    def test_interrupt_retains_prior_and_partial_log(self):
        def run(argv, **kw):
            if argv[0]=="second":
                self.assertEqual(self.read()["stages"][0]["result"],"pass")
                self.assertEqual(self.read()["active_stage"],"second")
                kw["stdout"].write(b"partial yet diagnostic")
                raise KeyboardInterrupt
            if argv[0]=="third":
                self.fail("third stage must not run after operator interruption")
            return subprocess.CompletedProcess(argv,0)
        result=execute([(n,[n],1) for n in ("first","second","third")],self.out,runner=run)
        self.assertEqual(result["state"],"interrupted")
        self.assertIsNone(result["active_stage"])
        self.assertFalse(result["all_required_pass"])
        self.assertEqual(result["stages"][1]["reason"],"KeyboardInterrupt")
        self.assertEqual(result["stages"][1]["result"],"incomplete")
        raw=(self.out/"second.log").read_bytes()
        self.assertIn(b"partial yet diagnostic",raw)
        self.assertEqual(result["stages"][1]["sha256"],hashlib.sha256(raw).hexdigest())
        self.assertEqual(self.read(),result)

    def test_interrupt_during_first_stage_has_receipt(self):
        def run(*a, **k):
            raise KeyboardInterrupt
        result=execute([("only",["only"],1)],self.out,runner=run)
        self.assertEqual(self.read(),result)
        self.assertEqual(result["stages"][0]["result"],"incomplete")

    def test_ordinary_failure_still_continues(self):
        codes=iter((4,0))
        result=execute([(n,[n],1) for n in ("first","second")],self.out,
                       runner=lambda argv,**k:subprocess.CompletedProcess(argv,next(codes)))
        self.assertEqual(result["state"],"completed")
        self.assertFalse(result["all_required_pass"])
        self.assertEqual([r["result"] for r in result["stages"]],["needs_rework","pass"])

    def test_timeout_still_continues(self):
        def run(argv, **kw):
            if argv[0]=="timed":
                raise subprocess.TimeoutExpired(argv,0.1)
            return subprocess.CompletedProcess(argv,0)
        result=execute([(n,[n],1) for n in ("timed","second")],self.out,runner=run)
        self.assertEqual(result["stages"][0]["reason"],"TimeoutExpired")
        self.assertEqual(result["stages"][1]["result"],"pass")
        self.assertEqual(result["state"],"completed")

    def test_duplicate_plan_rejected_before_output_open(self):
        with self.assertRaises(ValueError):
            execute([("first",["first"],1),("first",["second"],1)],self.out)
        self.assertFalse(self.out.exists())

    def test_bad_or_empty_plan_rejected(self):
        for plan in ([],[("../elsewhere",["benign"],1)]):
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                execute(plan,self.out)

    def test_hash_across_chunks(self):
        path=self.out.parent/"plain.log"
        text=b"benign diagnostics\n"*10099
        path.write_bytes(text)
        self.assertEqual(hash_log(path),hashlib.sha256(text).hexdigest())

    def test_checkpoint_replacement(self):
        self.out.mkdir()
        checkpoint(self.out,[],["first"],active="first")
        self.assertEqual(self.read()["active_stage"],"first")
        result=checkpoint(self.out,[{"result":"pass"}],["first"],state="completed")
        self.assertEqual(self.read(),result)
        self.assertFalse((self.out/"qualification.tmp").exists())

    def test_interrupted_cli_exit(self):
        with patch("tools.qualification.execute",return_value={"stages":[],"state":"interrupted"}), patch.object(
                sys,"argv",["qualification.py","--out",str(self.out)]):
            self.assertEqual(main(),130)


class QualificationCacheIsolation(unittest.TestCase):
    def test_actual_compile_uses_external_cache(self):
        import os
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            src=root/'source'
            src.mkdir()
            (src/'benign.py').write_text('answer = 42\n',encoding='ascii')
            env=dict(os.environ,PYTHONPYCACHEPREFIX=str(root/'scratch-cache'))
            result=execute([('compile',[sys.executable,'-m','compileall','-q','benign.py'],30)],
                           root/'evidence',cwd=src,env=env)
            self.assertTrue(result['all_required_pass'])
            self.assertEqual([p.name for p in src.iterdir()],['benign.py'])
            self.assertTrue(any((root/'scratch-cache').rglob('benign*.pyc')))

    def test_cli_cache_removed_after_stages(self):
        captured=[]
        def run(stages,out,*,env):
            cache=Path(env['PYTHONPYCACHEPREFIX'])
            self.assertTrue(cache.is_dir())
            captured.append(cache)
            return {'stages':[],'state':'completed','all_required_pass':True}
        with tempfile.TemporaryDirectory() as temp, patch('tools.qualification.execute',side_effect=run), patch.object(
                sys,'argv',['qualification.py','--out',str(Path(temp)/'evidence')]):
            self.assertEqual(main(),0)
        self.assertFalse(captured[0].exists())


class QualificationManifestPreflight(unittest.TestCase):
    def test_bad_anchor_makes_no_output_or_execution(self):
        with tempfile.TemporaryDirectory() as temp:
            dest=Path(temp)/'evidence'
            with patch('tools.qualification.execute') as execute_mock, patch.object(
                    sys,'argv',['qualification.py','--out',str(dest),'--manifest-sha256','0'*64]):
                self.assertEqual(main(),2)
                execute_mock.assert_not_called()
            self.assertFalse(dest.exists())

    def test_undeclared_paths_block_stage_execution(self):
        from tools import qualification
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'source'
            root.mkdir()
            data=b'unchanged'
            (root/'declared.txt').write_bytes(data)
            (root/'unexpected.txt').write_bytes(b'inert')
            raw=json.dumps({'declared.txt':hashlib.sha256(data).hexdigest()}).encode()
            (root/'SOURCE-SHA256.json').write_bytes(raw)
            dest=Path(temp)/'evidence'
            with patch.object(qualification,'ROOT',root), patch('tools.qualification.execute') as execute_mock, patch.object(
                    sys,'argv',['qualification.py','--out',str(dest),'--manifest-sha256',hashlib.sha256(raw).hexdigest()]):
                self.assertEqual(main(),2)
                execute_mock.assert_not_called()

    def test_same_anchor_attached_to_final_stage(self):
        from tools import qualification
        with tempfile.TemporaryDirectory() as temp:
            dest=Path(temp)/'evidence'
            with patch('tools.source_integrity.inspect',return_value={'outcome':'verified'}) as inspect_mock, patch(
                    'tools.qualification.execute',return_value={'stages':[],'state':'completed','all_required_pass':True}) as execute_mock, patch.object(
                    sys,'argv',['qualification.py','--out',str(dest),'--manifest-sha256','1'*64]):
                self.assertEqual(main(),0)
                inspect_mock.assert_called_once_with(qualification.ROOT,'1'*64,strict_tree=True)
                self.assertEqual(execute_mock.call_args.args[0][-1][1][-3:],['--manifest-sha256','1'*64,'--strict-tree'])


class AnchoredCheckpointEvidence(unittest.TestCase):
    def test_all_checkpoint_states_keep_the_exact_anchor(self):
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/'evidence'
            anchor='a'*64
            def runner(argv,**kw):
                active=json.loads((out/'qualification.json').read_text(encoding='utf-8'))
                self.assertEqual(active['source_manifest_sha256'],anchor)
                return subprocess.CompletedProcess(argv,0)
            result=execute([('one',['benign'],5)],out,runner=runner,manifest_sha256=anchor)
            self.assertEqual(result['source_manifest_sha256'],anchor)
