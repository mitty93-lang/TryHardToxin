import unittest,tempfile,zipfile,subprocess,json
from pathlib import Path
from unittest.mock import patch
import tryhardtoxin as a
class Virtual(a.Adb):
 def __init__(self):
  self.serial='FIXTURE'; self.state='device'; self.managed=False; self.deny=None; self.extra=[]; self.settings={'global:adb_wifi_enabled':'1'}; self.props={'ro.product.manufacturer':'Google','ro.product.model':'Pixel fixture','ro.product.device':'fixture','ro.product.name':'fixture','ro.build.fingerprint':'google/fixture/fixture:17/T/1:user/release-keys','ro.build.version.security_patch':'2026-11-01','ro.build.date.utc':'100','ro.boot.verifiedbootstate':'green','ro.boot.vbmeta.device_state':'locked','sys.boot_completed':'1'}; self.post={'ro.build.fingerprint':'google/fixture/fixture:17/T/2:user/release-keys','ro.build.version.security_patch':'2026-12-05','ro.build.date.utc':'200'}; self.battery=90; self.fail=False
 def cmd(self,*args,**kwargs):
  x=list(args); out=''; code=0
  if x[0]=='devices': out='List of devices attached\n'+'\n'.join([f'FIXTURE {self.state} usb:1-1']+self.extra)
  elif x[0]=='get-devpath': out='usb:1-1'
  elif x==['reboot','recovery']: self.state='sideload'
  elif x[0]=='sideload':
   if self.fail: code=1; out='signature failure'
   else: self.state='device'; self.props.update(self.post)
  elif x[0]=='shell':
   x=x[1:]
   if x==['getprop']: out='\n'.join(f'[{k}]: [{v}]' for k,v in self.props.items())
   elif x[0]=='getprop': out=self.props.get(x[1],'')
   elif x[:2]==['settings','get']: out=self.settings.get(':'.join(x[2:]),'null')
   elif x[:2]==['settings','put']:
    k=':'.join(x[2:4]); code=int(k==self.deny)
    if not code: self.settings[k]=x[4]
   elif x[:2]==['settings','delete']: self.settings.pop(':'.join(x[2:]),None)
   elif x==['dpm','list-owners']: out='1 owner' if self.managed else 'no owners'
   elif x==['dumpsys','battery']: out=f'level: {self.battery}'
   elif x==['getenforce']: out='Enforcing'
   else: out='fixture inventory'
  if code and kwargs.get('check',True): raise a.Stop('fixture failure')
  return subprocess.CompletedProcess(args,code,out,'')
class Tests(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.root=Path(t.name); self.v=Virtual()
 def ota(self,**kw):
  m={'pre-device':'fixture','ota-type':'AB','post-timestamp':'200','post-security-patch-level':'2026-12-05','post-build':self.v.post.get('ro.build.fingerprint','google/fixture/fixture:17/T/2:user/release-keys')}; m.update(kw); f=self.root/'ota.zip'
  with zipfile.ZipFile(f,'w') as z: z.writestr('META-INF/com/android/metadata','\n'.join(f'{k}={v}' for k,v in m.items()))
  return f,a.sha(f)
 def test_audit(self):
  self.v.props['ro.product.manufacturer']='samsung'; self.v.props['ro.product.model']='Galaxy A synthetic'; self.assertTrue(any(x['status']=='potential_patch_gap' for x in a.assess(a.collect(self.v),None)))
 def test_harden_rollback(self):
  old=dict(self.v.settings); a.harden(self.v,self.root); self.assertEqual(self.v.settings['global:adb_wifi_enabled'],'0'); a.rollback(self.v,self.root/'changes.json'); self.assertEqual(self.v.settings,old)
 def test_managed(self):
  self.v.managed=True; self.assertRaises(a.Stop,a.harden,self.v,self.root)
 def test_denied(self):
  self.v.deny='global:adb_wifi_enabled'; self.assertIn('failed_or_overridden',[x['status'] for x in a.harden(self.v,self.root)])
 def test_states(self):
  for state in ('offline','unauthorized','recovery'):
   with self.subTest(state=state): self.v.state=state; self.assertRaises(a.Stop,self.v.select)
 def test_multiple(self):
  self.v.extra=['OTHER device usb:1-2']; self.assertRaises(a.Stop,self.v.select)
 def test_ota_rejections(self):
  for kw in [{'pre-device':'wrong'},{'ota-wipe':'yes'},{'ota-downgrade':'yes'},{'spl-downgrade':'yes'},{'post-timestamp':'99'},{'post-security-patch-level':'2026-01-01'},{'post-build':'wrong'},{'pre-build':'x'}]:
   with self.subTest(kw=kw):
    f,h=self.ota(**kw); self.assertRaises(a.Stop,a.validate_ota,f,h,self.v.props)
  f,h=self.ota(); self.assertRaises(a.Stop,a.validate_ota,f,'0'*64,self.v.props); self.assertRaises(a.Stop,a.validate_ota,f,h,dict(self.v.props,**{'ro.boot.vbmeta.device_state':'unlocked'}))
 def test_ota_success(self):
  f,h=self.ota()
  with patch('builtins.input',return_value='INSTALL'): a.sideload(self.v,f,h,a.collect(self.v),self.root)
  self.assertEqual(json.loads((self.root/'ota-result.json').read_text())['status'],'verified_reported_build')
 def test_ota_fail(self):
  self.v.fail=True; f,h=self.ota()
  with patch('builtins.input',return_value='INSTALL'): self.assertRaises(a.Stop,a.sideload,self.v,f,h,a.collect(self.v),self.root)
  self.assertEqual(self.v.state,'sideload')
 def test_ota_mismatch(self):
  f,h=self.ota(); self.v.post={}
  with patch('builtins.input',return_value='INSTALL'): self.assertRaises(a.Stop,a.sideload,self.v,f,h,a.collect(self.v),self.root)
 def test_battery(self):
  self.v.battery=20; f,h=self.ota(); self.assertRaises(a.Stop,a.sideload,self.v,f,h,a.collect(self.v),self.root); self.assertEqual(self.v.state,'device')
 def test_samsung(self):
  self.v.props['ro.product.manufacturer']='samsung'; f,h=self.ota(); self.assertRaises(a.Stop,a.sideload,self.v,f,h,a.collect(self.v),self.root)
 def test_cancel(self):
  f,h=self.ota()
  with patch('builtins.input',return_value='NO'): self.assertRaises(a.Stop,a.sideload,self.v,f,h,a.collect(self.v),self.root)
 def test_links(self):
  self.assertEqual(len(a.bulletin_links(a.SOURCES['aosp'],'<a href="/docs/security/bulletin/2026/2026-12-01">x</a><a href="https://evil.example/docs/security/bulletin/2026/2026-12-01">y</a>')),1)
 def test_full_guided(self):
  self.v.props['ro.product.manufacturer']='samsung'
  with patch('builtins.input',return_value=''),patch('webbrowser.open'): a.guide(self.v,'samsung')
  a.harden(self.v,self.root); self.assertTrue(a.assess(a.collect(self.v),None))
if __name__=='__main__': unittest.main()
