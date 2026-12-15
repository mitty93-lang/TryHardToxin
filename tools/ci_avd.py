#!/usr/bin/env python3
"""Disposable CI emulator qualification; exact API scope, no physical-device writes."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import time
from tools.retry import retry

ROOT = Path(__file__).resolve().parents[1]


def images(listing, api):
    # Discover package IDs from official SDK inventory, never interpolate arbitrary commands.
    if not re.fullmatch(r'\d+(?:\.\d+)?', api): raise ValueError('invalid API')
    candidates = set(re.findall(r'(?m)^\s*(system-images;android-[^;\s|]+;[^;\s|]+;x86_64)\s*\|', listing))
    return [x for tag in ('google_apis', 'google_apis_ps16k', 'google_apis_playstore', 'google_apis_playstore_ps16k', 'default')
            for x in [f'system-images;android-{api};{tag};x86_64'] if x in candidates]


def sdk_matches(requested, major, full, legacy_minor):
    """Check observed runtime version, never infer it from the image package name."""
    if not re.fullmatch(r'\d+(?:\.\d+)?', requested):
        return False
    parts = requested.split('.')
    if major != parts[0]:
        return False
    if full:
        if not re.fullmatch(r'\d+\.\d+', full) or full.split('.')[0] != major:
            return False
        if legacy_minor and legacy_minor != full.split('.')[1]:
            return False
        return len(parts) == 1 or full == requested
    if len(parts) == 1:
        return True
    return legacy_minor == parts[1]


def update_assurance(audit_manifest, fingerprint, as_of, runner):
    """Require honest review from the real read-only export, never an update pass."""
    fingerprint_hash = hashlib.sha256(fingerprint.encode()).hexdigest()
    audit_hash = hashlib.sha256(audit_manifest.read_bytes()).hexdigest()
    invocation = [sys.executable, ROOT/'tools'/'update_assurance.py', audit_manifest.parent,
                  '--manifest-sha256',audit_hash,'--as-of',as_of,
                  '--expected-fingerprint-sha256',fingerprint_hash]
    observed = runner(invocation,timeout=60,check=False)
    if observed.returncode != 1:
        raise ValueError('expected an explicit review exit from the real audit')
    data = json.loads(observed.stdout)
    layers = data['layers']
    if (data['schema']!=1 or data['binding']!='unresolved_no_pinned_oem_advisory'
        or data['outcome']!='review_required' or data['as_of']!=as_of
        or data['audit_input_sha256']!=audit_hash or data['build_fingerprint_sha256']!=fingerprint_hash
        or set(layers)!={'os','vendor','boot','webview','google_play_system'}
        or any(not row['state'].startswith('unresolved_') for row in layers.values())
        or not 0<=data['audit_age_days']<=7):
        raise ValueError('unexpected audit scope, identity, age or layer outcome')
    return data


def run(api, sdk, apk, test_apk, out):
    out.mkdir(parents=True, exist_ok=False)
    serial = 'emulator-5580'
    name = 'toxin_ci_' + api.replace('.', '_')
    sdk = sdk.resolve()
    manager = sdk/'cmdline-tools/latest/bin/sdkmanager'
    avdm = manager.with_name('avdmanager')
    adb = sdk/'platform-tools/adb'
    emulator = sdk/'emulator/emulator'
    evidence = {'requested_api': api, 'result': 'incomplete', 'image': None, 'checks': {},
                'apk_sha256': None, 'test_apk_sha256': None}
    proc = None
    created = False
    # AVD creation and emulator launch must share one explicit, disposable registry.
    avd_home = out / 'avd-registry'
    avd_home.mkdir()
    env = dict(os.environ, ANDROID_AVD_HOME=str(avd_home), ANDROID_HOME=str(sdk), ANDROID_SDK_ROOT=str(sdk))
    def call(argv, timeout=90, check=True, **kw):
        return sp.run([str(x) for x in argv], text=True, capture_output=True, timeout=timeout, check=check, env=env, **kw)
    try:
        evidence['apk_sha256'] = hashlib.sha256(apk.read_bytes()).hexdigest()
        evidence['test_apk_sha256'] = hashlib.sha256(test_apk.read_bytes()).hexdigest()
        listing = call([manager, '--list'], timeout=180).stdout
        (out/'sdk-inventory.log').write_text(listing, encoding='utf-8')
        for image in images(listing, api):
            if retry([str(manager), image], attempts=2, timeout=900) == 0:
                evidence['image'] = image; break
        if not evidence['image']: raise RuntimeError('Exact API image not available in SDK inventory')
        if any(line.split()[:1] == [serial] for line in call([adb, 'devices']).stdout.splitlines()):
            raise RuntimeError('Requested emulator serial already occupied')
        r = call([avdm, 'create', 'avd', '-n', name, '-k', evidence['image'], '-p', avd_home / (name + '.avd')], input='no\n', check=False)
        (out/'avd-create.log').write_text(r.stdout+'\n'+r.stderr, encoding='utf-8')
        created = (avd_home / (name + '.ini')).is_file()
        if r.returncode or not created:
            raise RuntimeError('AVD creation did not produce registry entry')
        listed = call([emulator, '-list-avds'], check=False)
        (out/'avd-list.log').write_text(listed.stdout+'\n'+listed.stderr, encoding='utf-8')
        if listed.returncode or name not in listed.stdout.splitlines():
            raise RuntimeError('Emulator cannot see created AVD registry entry')
        with (out/'emulator.log').open('wb') as log:
            proc = sp.Popen([str(emulator), '-avd', name, '-port', '5580', '-no-window', '-no-audio',
                             '-no-snapshot', '-no-boot-anim', '-memory', '4096', '-gpu', 'swiftshader_indirect',
                             '-accel', 'on' if os.access('/dev/kvm', os.R_OK | os.W_OK) else 'off'], stdout=log, stderr=sp.STDOUT, env=env)
            deadline = time.monotonic() + 900
            while time.monotonic() < deadline:
                if proc.poll() is not None: raise RuntimeError(f'AVD process exited ({proc.returncode})')
                try:
                    if call([adb, '-s', serial, 'shell', 'getprop', 'sys.boot_completed'], timeout=15, check=False).stdout.strip() == '1': break
                except sp.TimeoutExpired: pass
                time.sleep(5)
            else: raise RuntimeError('AVD boot did not complete')
            evidence['build_fingerprint'] = call([adb, '-s', serial, 'shell', 'getprop', 'ro.build.fingerprint']).stdout.strip()
            evidence['reported_sdk'] = call([adb, '-s', serial, 'shell', 'getprop', 'ro.build.version.sdk']).stdout.strip()
            evidence['reported_minor_sdk'] = call([adb, '-s', serial, 'shell', 'getprop', 'ro.build.version.sdk_minor']).stdout.strip()
            evidence['reported_full_sdk'] = call([adb, '-s', serial, 'shell', 'getprop', 'ro.build.version.sdk_full']).stdout.strip()
            if not sdk_matches(api, evidence['reported_sdk'], evidence['reported_full_sdk'], evidence['reported_minor_sdk']):
                raise RuntimeError('Runtime SDK evidence differs from requested API scope')
            evidence['checks']['boot'] = 'pass'
            for artifact in (apk, test_apk):
                r = call([adb, '-s', serial, 'install', artifact.resolve()], timeout=120)
                if 'Success' not in r.stdout: raise RuntimeError('APK install not verified')
            evidence['checks']['install'] = 'pass'
            try:
                r = call([adb, '-s', serial, 'shell', 'am', 'instrument', '-w', 'com.synthicsoft.tryhardtoxin.test/androidx.test.runner.AndroidJUnitRunner'], timeout=180, check=False)
                (out/'instrumentation.log').write_text(r.stdout+'\n'+r.stderr, encoding='utf-8')
                evidence['checks']['instrumentation'] = 'pass' if r.returncode == 0 and re.search(r'^OK \(10 tests\)\r?$', r.stdout, re.MULTILINE) and 'FAILURES!!!' not in r.stdout else 'needs_rework'
            except (OSError, sp.SubprocessError) as exc:
                (out/'instrumentation.log').write_text(type(exc).__name__, encoding='utf-8')
                evidence['checks']['instrumentation'] = 'incomplete'
            # Independent audit still runs if the instrumentation assertions did not pass.
            r = call([sys.executable, ROOT/'tryhardtoxin.py', 'audit', '--emulator-audit', '--serial', serial, '--adb', adb, '--offline', '--out', out/'audit'], timeout=600, check=False)
            (out/'audit.log').write_text(r.stdout+'\n'+r.stderr, encoding='utf-8')
            evidence['checks']['audit'] = 'pass' if r.returncode == 0 else 'needs_rework'
            # Verify the postcondition reporter on genuine, read-only audit output.
            # Legitimate emulator settings can require review; this job never mutates
            # them or claims they match a production hardening policy.
            reports = sorted((out/'audit').glob('*/manifest.sha256.json'))
            if len(reports) != 1:
                evidence['checks']['postcondition_report'] = 'incomplete'
            else:
                review = call([sys.executable, ROOT/'tools'/'check_hardening.py', reports[0].parent, '--include-trust'],
                              timeout=60, check=False)
                (out/'postcondition-review.log').write_text(review.stdout+'\n'+review.stderr, encoding='utf-8')
                try:
                    result = json.loads(review.stdout)
                    checks = result['counts']
                    if (result['schema'] != 1 or sum(checks.values()) != 10 or review.returncode not in (0, 1)
                            or result['outcome'] != ('matches' if review.returncode == 0 else 'review')):
                        raise ValueError('inconsistent review result')
                    evidence['postcondition_review'] = result
                    evidence['checks']['postcondition_report'] = 'pass'
                except (ValueError, TypeError, KeyError, AttributeError):
                    evidence['checks']['postcondition_report'] = 'needs_rework'
            # Exercise installer evidence on the same real read-only audit.
            # A debug image can legitimately contain app installs with no
            # installer of record; valid review output is not a policy pass.
            if len(reports) != 1:
                evidence['checks']['installer_report'] = 'incomplete'
            else:
                installers = call([sys.executable, ROOT/'tools'/'review_installers.py', reports[0].parent,
                                   '--allow-installer', 'com.android.vending'], timeout=60, check=False)
                (out/'installer-review.log').write_text(installers.stdout+'\n'+installers.stderr, encoding='utf-8')
                try:
                    summary = json.loads(installers.stdout)
                    counts = summary['counts']
                    schema_ok = (summary['schema']==1 and summary['scope']=='third_party_apps_reported_by_audit'
                                 and set(counts)=={'approved_installer','installer_not_approved','installer_unverified'}
                                 and all(type(n) is int and n>=0 for n in counts.values())
                                 and 'packages' not in summary)
                    expected = ('review' if counts['installer_not_approved'] or counts['installer_unverified']
                                else 'matches_policy' if counts['approved_installer'] else 'no_apps_reported')
                    if not schema_ok or summary['result'] != expected or installers.returncode != (1 if expected=='review' else 0):
                        raise ValueError('inconsistent installer report')
                    evidence['installer_review'] = summary
                    evidence['checks']['installer_report'] = 'pass'
                except (ValueError, TypeError, KeyError, AttributeError):
                    evidence['checks']['installer_report'] = 'needs_rework'
            # Verify a redacted policy report on the genuine audit. CI's
            # example expectations do not configure or enforce network policy.
            if len(reports) != 1:
                evidence['checks']['network_policy_report'] = 'incomplete'
            else:
                net = call([sys.executable, ROOT/'tools'/'review_network_policy.py', reports[0].parent,
                            '--expect-proxy', 'none', '--expect-private-dns', 'opportunistic'], timeout=60, check=False)
                (out/'network-policy-review.log').write_text(net.stdout+'\n'+net.stderr, encoding='utf-8')
                try:
                    report = json.loads(net.stdout)
                    counts = report['counts']
                    shape = (report['schema']==1 and report['scope']=='reported_global_network_settings'
                             and set(counts)=={'matches','not_matching','unverified','conflicting'}
                             and all(type(n) is int and n>=0 for n in counts.values())
                             and sum(counts.values())==2)
                    expected = 'matches_policy' if counts['matches']==2 else 'review'
                    if not shape or report['result'] != expected or net.returncode != (1 if expected=='review' else 0):
                        raise ValueError('inconsistent network policy report')
                    evidence['network_policy_review'] = report
                    evidence['checks']['network_policy_report'] = 'pass'
                except (ValueError, TypeError, KeyError, AttributeError):
                    evidence['checks']['network_policy_report'] = 'needs_rework'
            # Exercise reported WebView provider, version and preparation on
            # actual AVD audit evidence. This is not a patch policy for devices.
            if len(reports) != 1:
                evidence['checks']['webview_provider_report'] = 'incomplete'
            else:
                web = call([sys.executable, ROOT/'tools'/'review_webview.py', reports[0].parent,
                            '--allow-provider', 'com.google.android.webview=1',
                            '--allow-provider', 'com.android.webview=1'], timeout=60, check=False)
                (out/'webview-review.log').write_text(web.stdout+'\n'+web.stderr, encoding='utf-8')
                try:
                    report = json.loads(web.stdout)
                    counts = report['counts']
                    valid = (report['schema']==1 and report['scope']=='reported_android_webview_state'
                             and set(counts)=={'matches','not_matching','unverified','conflicting'}
                             and all(type(n) is int and n>=0 for n in counts.values())
                             and sum(counts.values())==3)
                    expected = 'matches_policy' if counts['matches']==3 else 'review'
                    if not valid or report['result'] != expected or web.returncode != (1 if expected=='review' else 0):
                        raise ValueError('inconsistent WebView provider report')
                    evidence['webview_provider_review'] = report
                    evidence['checks']['webview_provider_report'] = 'pass'
                except (ValueError, TypeError, KeyError, AttributeError):
                    evidence['checks']['webview_provider_report'] = 'needs_rework'
            if len(reports) != 1:
                evidence['checks']['update_assurance_review']='incomplete'
            else:
                try:
                    today=datetime.now(timezone.utc).date().isoformat()
                    review=update_assurance(reports[0],evidence['build_fingerprint'],today,call)
                    evidence['update_assurance_review']=review
                    evidence['checks']['update_assurance_review']='pass'
                except (OSError, ValueError, KeyError, TypeError, AttributeError, sp.SubprocessError):
                    evidence['checks']['update_assurance_review']='needs_rework'
            evidence['result'] = 'pass' if all(x == 'pass' for x in evidence['checks'].values()) else 'needs_rework'
    except (RuntimeError, OSError, sp.SubprocessError) as exc:
        evidence['reason'] = str(exc)[:1000]
        if isinstance(exc, sp.CalledProcessError):
            (out/'command-error.log').write_text(str(exc.stdout or '')+'\n'+str(exc.stderr or ''), encoding='utf-8')
        for filename in ('avd-create.log', 'avd-list.log', 'emulator.log', 'command-error.log'):
            path = out / filename
            if path.is_file():
                # Surface the bounded diagnostic tail directly in CI; retain the full artifact.
                print(filename + ':', path.read_text(encoding='utf-8', errors='replace')[-3000:])
    finally:
        if proc is not None and proc.poll() is None:
            try: call([adb, '-s', serial, 'emu', 'kill'], timeout=15, check=False)
            except (OSError, sp.SubprocessError): pass
            try: proc.wait(timeout=15)
            except sp.TimeoutExpired:
                proc.kill(); proc.wait(timeout=15)
        if created:
            try: call([avdm, 'delete', 'avd', '-n', name], check=False)
            except (OSError, sp.SubprocessError): pass
        # Do not archive disposable virtual disk images or registry paths.
        import shutil
        shutil.rmtree(avd_home, ignore_errors=True)
        (out/'result.json').write_text(json.dumps(evidence, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(evidence, indent=2))
    return 0 if evidence['result'] == 'pass' else 2


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--api', required=True); p.add_argument('--sdk', type=Path, required=True)
    p.add_argument('--apk', type=Path, required=True); p.add_argument('--test-apk', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True); a=p.parse_args()
    raise SystemExit(run(a.api, a.sdk, a.apk, a.test_apk, a.out.resolve()))
