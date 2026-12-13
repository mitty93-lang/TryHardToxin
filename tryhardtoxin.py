#!/usr/bin/env python3
"""TryHardToxin: authorized USB Android security maintenance. Python 3.10+."""
import argparse, datetime as dt, hashlib, json, os, re, shutil, subprocess, sys, time, urllib.request, urllib.parse, zipfile, webbrowser
from pathlib import Path
from html.parser import HTMLParser
VERSION='0.5.1'
ROOT=Path(__file__).resolve().parent
SOURCES={
 'aosp':'https://source.android.com/docs/security/bulletin/asb-overview',
 'pixel':'https://source.android.com/docs/security/bulletin/pixel',
 'kev':'https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.json',
 'mitre':'https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master/mobile-attack/mobile-attack.json',
 'samsung':'https://security.samsungmobile.com/securityUpdate.smsb',
 'samsung_scope':'https://security.samsungmobile.com/workScope.smsb',
 'android17qpr2':'https://source.android.com/docs/security/bulletin/android-17-qpr2',
}
OEM={ 'google':'https://developers.google.com/android/ota','samsung':'https://www.samsung.com/us/support/owners/app/smart-switch','motorola':'https://support.lenovo.com/us/en/solutions/ht102605','lenovo':'https://support.lenovo.com/us/en/solutions/ht102605'}
PROPS='ro.product.manufacturer ro.product.model ro.product.device ro.product.name ro.build.fingerprint ro.build.version.release ro.build.version.sdk ro.build.version.security_patch ro.vendor.build.security_patch ro.bootimage.build.version.security_patch ro.build.date.utc ro.boot.verifiedbootstate ro.boot.vbmeta.device_state ro.boot.flash.locked ro.boot.veritymode ro.build.type ro.build.tags ro.debuggable ro.secure ro.crypto.state ro.crypto.type ro.bootloader gsm.version.baseband ro.boot.slot_suffix ro.build.version.incremental sys.boot_completed'.split()
# Only AOSP settings with narrowly scoped, reversible effects. No policy bypass.
RULES=[('global','package_verifier_enable','1'),('global','verifier_verify_adb_installs','1'),('global','ota_disable_automatic_update','0'),('global','adb_wifi_enabled','0')]
AUDIT_SETTINGS=RULES+[('global','adb_enabled',None),('global','http_proxy',None),('global','global_http_proxy_host',None),('global','global_http_proxy_port',None),('global','global_proxy_pac_url',None),('global','private_dns_mode',None),('global','private_dns_specifier',None),('secure','enabled_accessibility_services',None),('secure','enabled_notification_listeners',None),('secure','install_non_market_apps',None),('secure','lock_screen_lock_after_timeout',None),('system','screen_off_timeout',None)]
SCREENS={'system':'android.settings.SYSTEM_UPDATE_SETTINGS','security':'android.settings.SECURITY_SETTINGS','apps':'android.settings.APPLICATION_SETTINGS','accessibility':'android.settings.ACCESSIBILITY_SETTINGS','vpn':'android.settings.VPN_SETTINGS','network':'android.settings.WIRELESS_SETTINGS','bluetooth':'android.settings.BLUETOOTH_SETTINGS','developer':'android.settings.APPLICATION_DEVELOPMENT_SETTINGS','unknown':'android.settings.MANAGE_UNKNOWN_APP_SOURCES'}
class Stop(Exception): pass

def now(): return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(p):
 with open(p,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest() if hasattr(hashlib,'file_digest') else _sha(f)
def _sha(f):
 h=hashlib.sha256()
 for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
def save(p,x):
 p=Path(p); p.parent.mkdir(parents=True,exist_ok=True); tmp=p.with_suffix(p.suffix+'.tmp'); tmp.write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf-8'); tmp.replace(p)
def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def valid_date(s):
 try: return dt.date.fromisoformat(s) if re.fullmatch(r'\d{4}-\d{2}-\d{2}',s or '') else None
 except ValueError: return None

def adb_path(explicit=None):
 candidates=[explicit,ROOT/'platform-tools'/('adb.exe' if os.name=='nt' else 'adb'),shutil.which('adb')]
 for p in candidates:
  if p and Path(p).is_file(): return str(Path(p).resolve())
 raise Stop('ADB not found. Run Run-TryHardToxin.ps1 or install Google Platform Tools.')

class Adb:
 def __init__(self,path): self.path=path; self.serial=None
 def cmd(self,*args,timeout=45,check=True,target=True):
  argv=[self.path]+(['-s',self.serial] if target and self.serial else [])+list(args)
  r=subprocess.run(argv,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout)
  if check and r.returncode: raise Stop(f'ADB {args[0]} failed: {r.stderr.strip()[:500]}')
  return r
 def devices(self):
  return [x.split() for x in self.cmd('devices','-l',target=False).stdout.splitlines() if x.strip() and not x.startswith(('List of','*')) and len(x.split())>=2]
 def select(self,wanted=None,states=('device',),emulator=False):
  rows=self.devices(); matches=[]
  for row in rows:
   if wanted and row[0]!=wanted: continue
   if row[1] not in states or ':' in row[0]: continue
   if emulator:
    if row[0].startswith('emulator-') and row[1]=='device': matches.append(row[0])
    continue
   if row[0].startswith('emulator-'): continue
   if not re.fullmatch(r'[A-Za-z0-9_.-]+',row[0]): continue
   self.serial=row[0]
   path=self.cmd('get-devpath',check=False).stdout.strip()
   if any(x.startswith('usb:') for x in row[2:]) or path.startswith('usb:'): matches.append(row[0])
  if len(matches)!=1: self.serial=None; raise Stop('Exactly one authorized USB device is required (or specify --serial). Detected states: '+str([r[1] for r in rows]))
  self.serial=matches[0]; return self.serial
 def sh(self,*args,check=True): return self.cmd('shell',*args,check=check).stdout.strip()
 def prop(self,k): return self.sh('getprop',k)
 def setting(self,ns,k): return self.sh('settings','get',ns,k)
 def screen(self,action):
  r=self.cmd('shell','am','start','-a',action,check=False)
  return r.returncode==0 and not re.search(r'error|unable to resolve|exception',r.stdout+r.stderr,re.I)

def get(url,limit=64*1024*1024):
 if urllib.parse.urlsplit(url).scheme!='https': raise Stop('HTTPS required')
 req=urllib.request.Request(url,headers={'User-Agent':'TryHardToxin/1.0 (security maintenance)'})
 with urllib.request.urlopen(req,timeout=40) as r:
  if urllib.parse.urlsplit(r.geturl()).scheme!='https' or urllib.parse.urlsplit(r.geturl()).hostname!=urllib.parse.urlsplit(url).hostname: raise Stop('Unexpected feed redirect rejected')
  data=r.read(limit+1)
  if len(data)>limit: raise Stop('Feed exceeds size limit')
  return data
class Links(HTMLParser):
 def __init__(self): super().__init__(); self.links=[]
 def handle_starttag(self,tag,attrs):
  if tag=='a': self.links.extend(v for k,v in attrs if k=='href' and v)
def bulletin_links(url,html):
 parser=Links(); parser.feed(html); out={}
 for x in parser.links:
  full=urllib.parse.urljoin(url,x); p=urllib.parse.urlsplit(full)
  m=re.fullmatch(r'/docs/security/bulletin/(?:pixel/)?(\d{4})/(\d{4}-\d{2}-\d{2})/?',p.path)
  if p.scheme=='https' and p.hostname=='source.android.com' and m and valid_date(m[2]): out[m[2]]=urllib.parse.urlunsplit((p.scheme,p.netloc,p.path,'',''))
 return sorted(out.items(),reverse=True)

def sync(folder,months):
 folder=Path(folder); folder.mkdir(parents=True,exist_ok=True); result={'time':now(),'sources':{},'bulletins':[],'kev':[],'mobile_techniques':[],'mobile_records':[]}
 for name,url in SOURCES.items():
  try:
   data=get(url); (folder/(name+'.raw')).write_bytes(data); status={'status':'ok','url':url,'sha256':hashlib.sha256(data).hexdigest()}
   if name in ('aosp','pixel'):
    links=bulletin_links(url,data.decode('utf-8','replace'))
    if not links: raise Stop('No bulletin links parsed')
    for date,link in links[:months]:
     try:
      b=get(link); (folder/f'{name}-{date}.html').write_bytes(b)
      text=b.decode('utf-8','replace'); ids=sorted(set(re.findall(r'\bCVE-\d{4}-\d{4,}\b',text)))
      if not ids: raise Stop('No CVEs parsed; manual review required')
      result['bulletins'].append({'source':name,'month':date,'url':link,'cves':ids,'sha256':hashlib.sha256(b).hexdigest()})
     except Exception as e: result['bulletins'].append({'source':name,'month':date,'url':link,'error':str(e)})
   elif name=='kev':
    obj=json.loads(data); rows=obj['vulnerabilities']; result['kev']=[{'id':x['cveID'],'vendor':x.get('vendorProject'),'product':x.get('product'),'action':x.get('requiredAction')} for x in rows]; status['catalog_version']=obj.get('catalogVersion')
   elif name=='mitre':
    obj=json.loads(data); result['mobile_techniques']=[{'id':r.get('external_id'),'name':x.get('name'),'url':r.get('url')} for x in obj['objects'] if x.get('type')=='attack-pattern' and not x.get('revoked') and not x.get('x_mitre_deprecated') and 'Android' in x.get('x_mitre_platforms',[]) for r in x.get('external_references',[]) if r.get('source_name')=='mitre-mobile-attack']
    from intel_index import mobile_records
    result['mobile_records']=mobile_records(obj)
    if not result['mobile_techniques']: raise Stop('No Android techniques parsed')
   else:
    ids=sorted(set(re.findall(r'\bCVE-\d{4}-\d{4,}\b',data.decode('utf-8','replace')))); status['cve_count']=len(ids); status['review']='OEM release applicability requires manual verification'; status['cves']=ids
   result['sources'][name]=status
  except Exception as e: result['sources'][name]={'status':'error','url':url,'error':str(e)}
 from intel_index import public_index
 save(folder/'public-threat-index.json',public_index(result))
 save(folder/'index.json',result); return result

def collect(a):
 raw=a.sh('getprop'); found=dict(re.findall(r'(?m)^\[([^\]]+)\]: \[([^\r\n]*)\][ \t]*$',raw)); props={k:found.get(k,'') for k in PROPS}
 if not props['ro.product.device'] or not props['ro.build.fingerprint']: raise Stop('Incomplete device identity')
 settings={f'{ns}:{k}':a.setting(ns,k) for ns,k,_ in AUDIT_SETTINGS}
 commands={'battery':('dumpsys','battery'),'selinux':('getenforce',),'packages':('pm','list','packages','-3','-i'),'all_packages':('pm','list','packages','--show-versioncode','-i'),'apex':('pm','list','packages','--apex-only','--show-versioncode'),'device_policy':('dumpsys','device_policy'),'users':('pm','list','users'),'overlays':('cmd','overlay','list'),'unknown_sources':('cmd','appops','query-op','REQUEST_INSTALL_PACKAGES','allow'),'overlay_access':('cmd','appops','query-op','SYSTEM_ALERT_WINDOW','allow'),'webview':('dumpsys','webviewupdate'),'owners':('dpm','list-owners'),'vpn':('dumpsys','vpn_management'),'network':('dumpsys','connectivity'),'update_engine':('dumpsys','update_engine'),'security_providers':('cmd','package','list','packages','--apex-only','--show-versioncode')}
 observations={}
 for k,args in commands.items():
  r=a.cmd('shell',*args,check=False,timeout=90); observations[k]={'status':'ok' if r.returncode==0 and not re.search(r'permission denial|unknown command|exception|unknown option',r.stdout+r.stderr,re.I) else 'unavailable','output':r.stdout.strip()[:500000],'error':r.stderr.strip()[:1000]}
 return {'time':now(),'properties':props,'settings':settings,'observations':observations}

def assess(snapshot,intel):
 p=snapshot['properties']; s=snapshot['settings']; o=snapshot['observations']; findings=[]
 def add(id,status,detail): findings.append({'id':id,'status':status,'detail':detail})
 for key,want in [('ro.boot.verifiedbootstate','green'),('ro.boot.vbmeta.device_state','locked'),('ro.boot.flash.locked','1'),('ro.boot.veritymode','enforcing'),('ro.build.type','user'),('ro.debuggable','0'),('ro.crypto.state','encrypted')]:
  v=p.get(key); add(key,'pass' if v==want else 'review' if v else 'unknown',f'{v or "not exposed"}; expected {want}')
 v=o['selinux']['output']; add('selinux','pass' if v=='Enforcing' else 'review' if v=='Permissive' else 'unknown',v or 'not exposed')
 for ns,k,want in RULES:
  v=s.get(f'{ns}:{k}'); add(k,'configured' if v==want else 'review',f'{v}; desired {want}; not proof of enforcement')
 for k in ('http_proxy','global_http_proxy_host','private_dns_specifier'):
  v=s.get('global:'+k); add(k,'review' if v not in ('null','',None,':0') else 'not_configured','Inspect unexpected network configuration: '+str(v))
 for k in ('enabled_accessibility_services','enabled_notification_listeners'):
  v=s.get('secure:'+k); add(k,'review' if v not in ('null','',None) else 'not_configured',str(v))
 for k in ('device_policy','users','overlays','unknown_sources','overlay_access','packages','apex','webview','owners','vpn','network','update_engine','security_providers','all_packages'):
  add(k,'manual_review' if o[k]['status']=='ok' else 'unknown','Inspect corresponding inventory; presence alone is not compromise')
 spl=valid_date(p.get('ro.build.version.security_patch'))
 baseline=dt.date(2026,12,5)
 add('reference_patch_floor','potential_patch_gap' if spl and spl<baseline else 'reported' if spl else 'unknown',{'reference':str(baseline),'reported':str(spl) if spl else None,'note':'December 2026 reference; refresh official sources for newer releases and OEM applicability.'})
 if intel:
  kev={x['id'] for x in intel.get('kev',[])}
  for field in ('ro.build.version.security_patch','ro.vendor.build.security_patch','ro.bootimage.build.version.security_patch'):
   date=valid_date(p.get(field)); add(field,'reported' if date else 'unknown',str(date or 'not exposed'))
  spl=valid_date(p.get('ro.build.version.security_patch'))
  for b in intel.get('bulletins',[]):
   if b['source']=='pixel' and p.get('ro.product.manufacturer','').lower()!='google': continue
   if 'error' in b: continue
   d=valid_date(b['month']); cutoff=d.replace(day=5) if d else None
   # Conservative month-end patch tier; no claim that each CVE applies.
   if not spl or (cutoff and spl<cutoff):
    ids=b['cves']; add('bulletin:'+b['source']+':'+b['month'],'potential_patch_gap' if spl else 'unknown',{'candidates':ids,'known_exploited_overlap':sorted(kev.intersection(ids)),'url':b['url'],'note':'Candidate CVEs only; applicability and backports require OEM evidence.'})
 return findings

def unmanaged(a):
 r=a.cmd('shell','dpm','list-owners',check=False); text=(r.stdout+' '+r.stderr).strip()
 if r.returncode or not re.fullmatch(r'(?:no owners(?: found)?\.?|0 owners:?)',text,re.I): raise Stop('Cannot establish unmanaged device status; no configuration writes')

def harden(a,folder):
 unmanaged(a)
 journal=Path(folder)/'changes.json'; entries=[]; save(journal,{'device':a.serial,'entries':entries})
 for ns,k,want in RULES:
  a.select(a.serial); unmanaged(a); before=a.setting(ns,k); item={'namespace':ns,'key':k,'before':before,'desired':want,'status':'unchanged' if before==want else 'pending'}; entries.append(item); save(journal,{'device':a.serial,'entries':entries})
  if before==want: continue
  if before not in ('0','1','null'): item['status']='unsupported_existing_value'; save(journal,{'device':a.serial,'entries':entries}); continue
  # Avoid altering an existing managed device policy; no claim of enforcement.
  r=a.cmd('shell','settings','put',ns,k,want,check=False); after=a.setting(ns,k); item.update(after=after,status='configured' if r.returncode==0 and after==want and not r.stderr.strip() else 'failed_or_overridden'); save(journal,{'device':a.serial,'entries':entries})
 return entries

def rollback(a,journal):
 unmanaged(a)
 data=read(journal)
 if data['device']!=a.serial: raise Stop('Journal belongs to another device')
 allowed={(ns,k):v for ns,k,v in RULES}; results=[]
 for e in reversed(data['entries']):
  ns,k,before=e['namespace'],e['key'],e['before']; desired=e['desired']
  if (ns,k) not in allowed or before not in ('0','1','null') or desired!=allowed.get((ns,k)): raise Stop('Invalid rollback journal')
  a.select(a.serial)
  unmanaged(a)
  if e['status'] not in ('configured','pending','failed_or_overridden') or a.setting(ns,k)!=desired: continue
  args=('settings','delete',ns,k) if before=='null' else ('settings','put',ns,k,before)
  a.sh(*args); results.append({'key':k,'restored':a.setting(ns,k)==before})
 return results

def ota_metadata(path):
 with zipfile.ZipFile(path) as z:
  name='META-INF/com/android/metadata'; entries=[i for i in z.infolist() if i.filename==name]
  if len(entries)!=1 or entries[0].file_size>65536: raise Stop('Missing or invalid OTA metadata')
  text=z.read(entries[0]).decode('utf-8'); result={}
  for line in text.splitlines():
   if '=' in line:
    k,v=line.split('=',1)
    if k in result: raise Stop('Duplicate OTA metadata key')
    result[k]=v
  return result

def validate_ota(path,expected,p):
 if not re.fullmatch(r'[0-9a-fA-F]{64}',expected or '') or sha(path)!=expected.lower(): raise Stop('OTA SHA-256 mismatch; use the manufacturer-published checksum')
 m=ota_metadata(path); device=p.get('ro.product.device','')
 if not device or device not in m.get('pre-device','').split('|'): raise Stop('OTA device codename mismatch')
 if m.get('ota-type') not in ('AB','BLOCK') or m.get('ota-wipe')=='yes' or m.get('ota-downgrade')=='yes' or m.get('spl-downgrade')=='yes': raise Stop('Unsupported, destructive or downgrade OTA')
 if m.get('pre-build') or m.get('pre-build-incremental'): raise Stop('Incremental OTA not accepted; use full OTA')
 if p.get('ro.boot.verifiedbootstate')!='green' or p.get('ro.boot.vbmeta.device_state')!='locked': raise Stop('Verified locked boot state required for this update path')
 try: newer=int(m['post-timestamp'])>int(p['ro.build.date.utc'])
 except (KeyError,ValueError): newer=False
 if not newer: raise Stop('OTA build is not demonstrably newer')
 old=valid_date(p.get('ro.build.version.security_patch')); new=valid_date(m.get('post-security-patch-level'))
 if not old or not new or new<old: raise Stop('Unknown or decreasing patch level')
 if not m.get('post-build') or not all(x.startswith('google/'+p.get('ro.product.name','')+'/'+device+':') for x in m['post-build'].split('|')): raise Stop('Missing or incompatible target fingerprint')
 return m

def wait_state(a,serial,states,seconds):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  try: a.select(serial,states); return
  except Stop: time.sleep(3)
 raise Stop('Device did not return in required USB state: '+str(states))

def sideload(a,path,checksum,snapshot,folder):
 p=snapshot['properties']; serial=a.serial; unmanaged(a); m=validate_ota(path,checksum,p)
 if p.get('ro.product.manufacturer','').lower()!='google' or not p.get('ro.product.model','').startswith('Pixel'): raise Stop('This direct full-OTA adapter is qualified for Google Pixel only; use OEM updater for other models')
 b=snapshot['observations']['battery']['output']; level=re.search(r'(?m)^\s*level:\s*(\d+)\s*$',b)
 if not level or int(level[1])<60: raise Stop('Battery must be at least 60%')
 print('Target:',m['post-build'],'Patch:',m['post-security-patch-level']); print('Confirm you obtained the full stable OTA and SHA-256 from Google, for your exact model/carrier, and have backed up your data.')
 if input('Type INSTALL to reboot into recovery: ').strip()!='INSTALL': raise Stop('OTA canceled')
 save(Path(folder)/'ota-plan.json',{'time':now(),'serial':serial,'sha256':checksum.lower(),'target':m,'status':'recovery_requested'})
 a.select(serial)
 if a.prop('ro.build.fingerprint')!=p['ro.build.fingerprint'] or sha(path)!=checksum.lower(): raise Stop('Device or OTA changed after planning')
 a.cmd('reboot','recovery'); print('On the phone, choose Apply update from ADB (stock recovery). Do not disconnect.')
 wait_state(a,serial,('sideload',),300)
 r=a.cmd('sideload',str(Path(path).resolve()),timeout=3600,check=False); (Path(folder)/'sideload.log').write_text(r.stdout+'\n'+r.stderr,encoding='utf-8')
 if r.returncode: raise Stop('Sideload failed; inspect recovery and log. No automatic retry.')
 print('Check recovery says installation succeeded, then select Reboot system now.')
 wait_state(a,serial,('device',),900)
 for _ in range(100):
  if a.prop('sys.boot_completed')=='1': break
  time.sleep(3)
 else: raise Stop('Android boot did not complete')
 post=collect(a); save(Path(folder)/'after-ota.json',post)
 pp=post['properties']; ok=pp.get('ro.build.fingerprint') in m['post-build'].split('|') and pp.get('ro.build.version.security_patch')==m['post-security-patch-level'] and pp.get('ro.boot.verifiedbootstate')=='green' and pp.get('ro.boot.vbmeta.device_state')=='locked'
 save(Path(folder)/'ota-result.json',{'status':'verified_reported_build' if ok else 'verification_failed','expected':m,'actual':pp})
 if not ok: raise Stop('Post-install build/patch/boot-state verification failed')
 return post

def guide(a,manufacturer):
 print('Official update workflow. Complete each screen on the phone; then return to the host.')
 a.screen(SCREENS['system']); input('Complete system update checks and reboot if required; press Enter when ready. ')
 wait_state(a,a.serial,('device',),900)
 a.screen(SCREENS['security']); input('Complete Google Play system update (if present), Play Protect scan and restart if needed; press Enter. ')
 wait_state(a,a.serial,('device',),900)
 r=a.cmd('shell','am','start','-a','android.intent.action.VIEW','-d','market://search?q=updates','-p','com.android.vending',check=False)
 print('In your app store: profile > Manage apps & device > Update all. Use trusted original stores for other apps.'); input('Press Enter once app updates are complete. ')
 print('OEM firmware/service route:',OEM.get(manufacturer,'Use your manufacturer official support site; no generic firmware is safe.'))
 if manufacturer in OEM: webbrowser.open(OEM[manufacturer])

def main():
 ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('action',choices=['auto','audit','sync','harden','maintain','ota','rollback','screen','finish','catalog'],nargs='?',default='auto'); ap.add_argument('--adb'); ap.add_argument('--serial'); ap.add_argument('--out',type=Path,default=ROOT/'reports'); ap.add_argument('--months',type=int,default=12); ap.add_argument('--ota-file',type=Path); ap.add_argument('--sha256'); ap.add_argument('--journal',type=Path); ap.add_argument('--screen',choices=SCREENS,default='security'); ap.add_argument('--offline',action='store_true'); ap.add_argument('--emulator-audit',action='store_true',help='Read-only emulator qualification'); args=ap.parse_args()
 if args.emulator_audit and args.action!='audit': raise Stop('Emulator mode is audit-only')
 if not 1<=args.months<=120: raise Stop('Months must be 1–120')
 cache=args.out/'intelligence'; run=args.out/dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'); run.mkdir(parents=True,exist_ok=True)
 if args.action=='catalog':
  import threat_catalog
  print(json.dumps(threat_catalog.evaluate([],[]),indent=2)); return 0
 if args.action=='sync':
  intel=sync(cache,args.months); print(cache/'index.json'); return 0 if all(x['status']=='ok' for x in intel['sources'].values()) and not any('error' in b for b in intel['bulletins']) else 2
 a=Adb(adb_path(args.adb)); a.select(args.serial,emulator=args.emulator_audit)
 if args.action=='auto':
  # Launch authorizes only the documented, non-destructive settings transaction.
  import autonomous
  intel=None
  if not args.offline:
   try: intel=sync(cache,args.months)
   except (OSError,ValueError) as e: print('Intelligence unavailable:',e,file=sys.stderr)
  elif (cache/'index.json').exists():
   try: intel=read(cache/'index.json')
   except (OSError,ValueError): pass
  result=autonomous.cycle(a,run,intel)
  print('Autonomous result:',result['status'],'| Reports:',run)
  print('OEM/store update availability and unresolved threats remain separately reported.')
  return 0 if result['controls_verified'] else 2
 if args.action=='screen': return 0 if a.screen(SCREENS[args.screen]) else 2
 if args.action=='finish':
  print('On the phone: revoke USB debugging authorizations, turn off USB debugging, disable wireless debugging and select charging-only USB.'); return 0 if a.screen(SCREENS['developer']) else 2
 if args.action=='rollback':
  if not args.journal: raise Stop('--journal is required')
  results=rollback(a,args.journal); save(run/'rollback.json',results); print(run); return 0 if all(x['restored'] for x in results) else 2
 before=collect(a); save(run/'before.json',before); print('Device:',before['properties']['ro.product.model'],'Patch:',before['properties']['ro.build.version.security_patch'])
 intel=None
 if args.action=='maintain' and not args.offline: intel=sync(cache,args.months)
 elif (cache/'index.json').exists(): intel=read(cache/'index.json')
 if args.action=='ota' or (args.action=='maintain' and args.ota_file):
  if not args.ota_file or not args.sha256: raise Stop('--ota-file and --sha256 are both required')
  sideload(a,args.ota_file,args.sha256,before,run)
 if args.action=='maintain':
  unmanaged(a); guide(a,before['properties']['ro.product.manufacturer'].lower())
 if args.action in ('harden','maintain'):
  print('Apply four reversible Android configuration settings?');
  if input('Type HARDEN to authorize changes: ').strip()!='HARDEN': raise Stop('Hardening canceled')
  changes=harden(a,run)
 after=collect(a) if args.action!='audit' else before; save(run/'after.json',after); findings=assess(after,intel); save(run/'findings.json',{'findings':findings,'intelligence_timestamp':intel.get('time') if intel else None,'intel_sources':intel.get('sources') if intel else None})
 manifest={p.name:sha(p) for p in run.iterdir() if p.is_file()}; save(run/'manifest.sha256.json',manifest)
 print('Reports:',run); print('Review/unknown findings:',sum(f['status'] in ('review','unknown','potential_patch_gap','manual_review') for f in findings)); print('Run finish after all checks to close USB debugging.'); return 2 if args.action in ('harden','maintain') and any(x['status'] not in ('configured','unchanged') for x in changes) else 0
if __name__=='__main__':
 try: sys.exit(main())
 except (Stop, OSError, ValueError, subprocess.TimeoutExpired, EOFError, zipfile.BadZipFile) as e: print('STOP:',e,file=sys.stderr); sys.exit(2)
 except KeyboardInterrupt: print('Canceled. Check device state before retrying.',file=sys.stderr); sys.exit(130)
