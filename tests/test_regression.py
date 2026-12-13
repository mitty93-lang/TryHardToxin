import json, subprocess, tempfile, unittest, sys, zipfile
from pathlib import Path
from unittest.mock import patch
import tryhardtoxin as a
from test_core import Virtual

class Regression(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name);self.v=Virtual()
 def test_wireless_rejected(self):
  self.v.extra=['10.0.0.2:5555 device product:test'];self.v.state='offline'
  with self.assertRaises(a.Stop):self.v.select()
 def test_no_emulator_write(self):
  r=subprocess.run([sys.executable,str(a.ROOT/'tryhardtoxin.py'),'harden','--emulator-audit','--out',str(self.root)],capture_output=True,text=True)
  self.assertEqual(r.returncode,2);self.assertIn('audit-only',r.stderr)
 def test_cli_audit_report(self):
  with patch.object(a,'Adb',return_value=self.v),patch.object(a,'adb_path',return_value='fixture'),patch.object(sys,'argv',['tryhardtoxin','audit','--offline','--out',str(self.root)]):self.assertEqual(a.main(),0)
  run=next(self.root.iterdir());manifest=json.loads((run/'manifest.sha256.json').read_text())
  self.assertEqual(set(manifest),{'before.json','after.json','findings.json'});self.assertTrue(all(a.sha(run/k)==v for k,v in manifest.items()))
 def test_rollback_conflict(self):
  a.harden(self.v,self.root);self.v.settings['global:adb_wifi_enabled']='1';a.rollback(self.v,self.root/'changes.json');self.assertEqual(self.v.settings['global:adb_wifi_enabled'],'1')
 def test_rollback_wrong_device(self):
  a.harden(self.v,self.root);self.v.serial='OTHER'
  with self.assertRaises(a.Stop):a.rollback(self.v,self.root/'changes.json')
 def test_metadata_duplicate_key(self):
  f=self.root/'bad.zip'
  with zipfile.ZipFile(f,'w') as z:z.writestr('META-INF/com/android/metadata','pre-device=x\npre-device=y\n')
  with self.assertRaises(a.Stop):a.ota_metadata(f)
 def test_unknown_patch(self):
  self.v.props['ro.build.version.security_patch']='unknown';f=a.assess(a.collect(self.v),None)
  self.assertEqual(next(x['status'] for x in f if x['id']=='reference_patch_floor'),'unknown')
 def test_offline_feeds(self):
  with patch.object(a,'get',side_effect=OSError('offline')):r=a.sync(self.root,1)
  self.assertTrue(all(x['status']=='error' for x in r['sources'].values()));self.assertTrue((self.root/'index.json').is_file())
 def test_hardening_idempotent(self):
  a.harden(self.v,self.root);r=a.harden(self.v,self.root);self.assertTrue(all(x['status']=='unchanged' for x in r))
 def test_stale_rollback_journal(self):
  a.harden(self.v,self.root);self.v.managed=True
  with self.assertRaises(a.Stop):a.rollback(self.v,self.root/'changes.json')
 def test_missing_metadata(self):
  f=self.root/'empty.zip'
  with zipfile.ZipFile(f,'w') as z:z.writestr('payload.bin','x')
  with self.assertRaises(a.Stop):a.ota_metadata(f)
 def test_invalid_dates(self):
  for s in ('2026-99-99','2026-1-1','',None,'20261201'):self.assertIsNone(a.valid_date(s))
 def test_feed_cve_mapping(self):
  intel={'bulletins':[{'source':'aosp','month':'2026-12-01','cves':['CVE-2026-1234','CVE-2026-2345'],'url':'https://source.android.com/'},{'source':'pixel','month':'2026-12-01','cves':['CVE-2026-3456'],'url':'https://source.android.com/'}],'kev':[{'id':'CVE-2026-1234'}]}
  self.v.props['ro.product.manufacturer']='samsung';r=a.assess(a.collect(self.v),intel);f=next(x for x in r if x['id'].startswith('bulletin:'));self.assertEqual(f['detail']['known_exploited_overlap'],['CVE-2026-1234']);self.assertFalse(any(x['id'].startswith('bulletin:pixel') for x in r))
if __name__=='__main__':unittest.main()
