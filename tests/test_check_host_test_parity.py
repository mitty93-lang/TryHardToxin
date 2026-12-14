from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import check_host_test_parity as tool

CASE = 'test_one (test_module.Example.test_one) ... ok'
TAIL = '\n\nRan 1 test in 0.008s\n\nOK\n'


class HostTestParity(unittest.TestCase):
    def test_crlf_and_output_after_summary(self):
        self.assertEqual(tool.cases((CASE+TAIL+'additional fixture output\n').replace('\n','\r\n').encode()),
                         {'test_module.Example.test_one':'ok'})

    def test_duplicate_roster(self):
        with self.assertRaises(ValueError):
            tool.cases((CASE+'\n'+CASE+TAIL.replace('1 test','2 tests')).encode())

    def test_failed_result(self):
        with self.assertRaises(ValueError):
            tool.cases((CASE+TAIL.replace('OK','FAILED (failures=1)')).encode())

    def test_skip_reason_omitted_but_status_retained(self):
        log=CASE.replace('ok',"skipped 'local fixture path'")+TAIL.replace('OK','OK (skipped=1)')
        self.assertEqual(tool.cases(log.encode()), {'test_module.Example.test_one':'skipped'})

    def test_inconsistent_skip_total(self):
        with self.assertRaises(ValueError):
            tool.cases((CASE+TAIL.replace('OK','OK (skipped=1)')).encode())

    def test_detect_same_count_different_identity(self):
        with patch.object(tool,'archived',side_effect=[{'m.A.test_a':'ok'},{'m.A.test_b':'ok'}]):
            r=tool.compare([('one','one.zip','a'),('two','two.zip','b')])
        self.assertFalse(r['parity'])
        self.assertEqual(r['hosts']['two']['missing'], ['m.A.test_a'])
        self.assertEqual(r['hosts']['two']['extra'], ['m.A.test_b'])

    def test_detect_same_identity_different_status(self):
        with patch.object(tool,'archived',side_effect=[{'m.A.test_a':'ok'},{'m.A.test_a':'skipped'}]):
            r=tool.compare([('one','one.zip','a'),('two','two.zip','b')])
        self.assertFalse(r['parity'])
        self.assertEqual(r['hosts']['two']['outcome_drift'], ['m.A.test_a'])

    def test_duplicate_host_labels(self):
        with self.assertRaises(ValueError):
            tool.compare([('one','one.zip','a'),('one','two.zip','b')])
