import json, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import autonomous as auto
import tryhardtoxin as a
from test_core import Virtual

class Autonomous(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name);self.v=Virtual();self.v.props.update(auto.TRUST)
 def run_cycle(self):return auto.cycle(self.v,self.root)
 def test_happy_path_no_prompt(self):
  with patch('builtins.input',side_effect=AssertionError('interactive')):r=self.run_cycle()
  self.assertTrue(r['controls_verified']);self.assertEqual(len(r['controls']),4)
  manifest=a.read(self.root/'manifest.sha256.json');self.assertTrue(all(a.sha(self.root/k)==v for k,v in manifest.items()))
 def test_idempotent(self):
  self.run_cycle();r=auto.cycle(self.v,self.root/'second');self.assertTrue(all(x['status']=='unchanged' for x in r['controls']))
 def test_managed_no_writes(self):
  self.v.managed=True;old=dict(self.v.settings);r=self.run_cycle();self.assertFalse(r['controls_verified']);self.assertEqual(old,self.v.settings)
 def test_untrusted_boot_no_writes(self):
  self.v.props['ro.boot.verifiedbootstate']='orange';old=dict(self.v.settings);r=self.run_cycle();self.assertFalse(r['controls_verified']);self.assertEqual(old,self.v.settings)
 def test_missing_trust_no_writes(self):
  del self.v.props['ro.crypto.state'];old=dict(self.v.settings);r=self.run_cycle();self.assertFalse(r['controls_verified']);self.assertEqual(old,self.v.settings)
 def test_deny_write(self):
  self.v.deny='global:adb_wifi_enabled';r=self.run_cycle();self.assertFalse(r['controls_verified']);self.assertIn('failed_or_overridden',[e['status'] for e in r['controls']])
 def test_unusual_value_preserved(self):
  self.v.settings['global:adb_wifi_enabled']='unexpected';r=self.run_cycle();self.assertFalse(r['controls_verified']);self.assertEqual('unexpected',self.v.settings['global:adb_wifi_enabled'])
 def test_identity_changes(self):
  original=self.v.cmd
  def changed(*args,**kwargs):
   r=original(*args,**kwargs)
   if args[:3]==('shell','settings','put'):self.v.props['ro.build.fingerprint']='changed'
   return r
  with patch.object(self.v,'cmd',side_effect=changed):r=self.run_cycle()
  self.assertFalse(r['controls_verified']);self.assertEqual(len(r['controls']),1);self.assertEqual(r['controls'][0]['status'],'pending')
 def test_disconnected_mid_write(self):
  original=self.v.cmd
  def changed(*args,**kwargs):
   r=original(*args,**kwargs)
   if args[:3]==('shell','settings','put'):self.v.state='offline'
   return r
  with patch.object(self.v,'cmd',side_effect=changed):r=self.run_cycle()
  self.assertFalse(r['controls_verified']);self.assertEqual(len(r['controls']),1);self.assertTrue((self.root/'changes.json').exists())
 def test_replacement_not_collected(self):
  original=self.v.cmd
  def changed(*args,**kwargs):
   r=original(*args,**kwargs)
   if args[:3]==('shell','settings','put'):
    self.v.state='offline';self.v.extra=['OTHER device usb:1-2']
   return r
  with patch.object(self.v,'cmd',side_effect=changed):r=self.run_cycle()
  self.assertFalse(r['controls_verified']);self.assertFalse((self.root/'after.json').exists());self.assertEqual(a.read(self.root/'changes.json')['device'],'FIXTURE')
 def test_cli_default_no_prompt(self):
  with patch.object(a,'Adb',return_value=self.v),patch.object(a,'adb_path',return_value='fixture'),patch.object(sys,'argv',['tryhardtoxin','--offline','--out',str(self.root)]),patch('builtins.input',side_effect=AssertionError('interactive')):self.assertEqual(a.main(),0)
 def test_remote_rejected(self):
  self.v.state='offline';self.v.extra=['10.0.0.3:5555 device'];self.assertRaises(a.Stop,self.run_cycle)
 def test_unresolved_not_claimed(self):
  r=self.run_cycle();self.assertIn('firmware',r['unresolved']);self.assertIn('mainline_and_apps',r['unresolved']);self.assertNotIn('fully_secure',r)
if __name__=='__main__':unittest.main()
