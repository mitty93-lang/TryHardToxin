#!/usr/bin/env python3
"""Run a read-only audit against a fresh official Android 17 QPR2 AVD. SDK license acceptance remains interactive."""
import os, sys, subprocess as sp, time, pathlib, argparse, json
P=pathlib.Path
ap=argparse.ArgumentParser(); ap.add_argument('--sdk',required=True,type=P); ap.add_argument('--software',action='store_true'); ap.add_argument('--image',default='system-images;android-37.2;google_apis;x86_64'); args=ap.parse_args()
sdk=args.sdk.resolve(); win=os.name=='nt'; ext='.bat' if win else ''; exe='.exe' if win else ''
manager=sdk/'cmdline-tools'/'latest'/'bin'/('sdkmanager'+ext); avdm=manager.with_name('avdmanager'+ext); adb=sdk/'platform-tools'/('adb'+exe); emulator=sdk/'emulator'/('emulator'+exe)
for tool in (manager,avdm):
 if not tool.is_file(): sys.exit(f'Missing {tool}; install official command-line tools first.')
def run(cmd,**kw): return sp.run([str(x) for x in cmd],check=True,text=True,**kw)
run([manager,'--sdk_root='+str(sdk),'--licenses']); run([manager,'--sdk_root='+str(sdk),'platform-tools','emulator',args.image]); name='toxin_qualification_'+str(int(time.time())); run([avdm,'create','avd','-n',name,'-k',args.image],input='no\n')
port='5580'; serial='emulator-'+port
if serial in run([adb,'devices'],capture_output=True).stdout: sys.exit('Emulator port already in use')
cmd=[emulator,'-avd',name,'-port',port,'-no-window','-no-audio','-no-snapshot','-no-boot-anim','-memory','4096','-gpu','software','-accel','off' if args.software else 'auto']
root=P(__file__).resolve().parent.parent; out=root/'avd-results'; out.mkdir(exist_ok=True)
with (out/(name+'.log')).open('w') as log:
 proc=sp.Popen([str(x) for x in cmd],stdout=log,stderr=sp.STDOUT)
 try:
  for _ in range(180):
   if proc.poll() is not None: raise RuntimeError('Emulator exited; inspect log')
   r=sp.run([str(adb),'-s',serial,'shell','getprop','sys.boot_completed'],capture_output=True,text=True,timeout=15)
   if r.returncode==0 and r.stdout.strip()=='1': break
   time.sleep(5)
  else: raise RuntimeError('AVD boot timeout')
  run([sys.executable,root/'tryhardtoxin.py','audit','--emulator-audit','--serial',serial,'--adb',adb,'--offline','--out',out]); (out/(name+'.json')).write_text(json.dumps({'result':'audit_pass','image':args.image,'serial':serial,'scope':'read-only actual AVD audit'},indent=2))
 finally:
  if proc.poll() is None:
   sp.run([str(adb),'-s',serial,'emu','kill'],capture_output=True,timeout=15); proc.terminate(); proc.wait(timeout=30)
  run([avdm,'delete','avd','-n',name])
