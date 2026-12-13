#!/usr/bin/env python3
"""Authorized, unattended, bounded defensive maintenance; no privilege escalation."""
import datetime as dt
from pathlib import Path
import re
import tryhardtoxin as core
import drift
import threat_catalog
from intel_index import public_index

# A setting readback is not proof of actual enforcement by an OEM.
TRUST = {'ro.boot.verifiedbootstate':'green','ro.boot.vbmeta.device_state':'locked',
         'ro.build.type':'user','ro.debuggable':'0','ro.crypto.state':'encrypted'}
IDENTITY = ('ro.product.device','ro.build.fingerprint','ro.product.manufacturer')

def gate(a, serial, identity):
    a.select(serial)
    core.unmanaged(a)
    for k,v in identity.items():
        if not v or a.prop(k)!=v: raise core.Stop('Device identity changed: '+k)
    for k,v in TRUST.items():
        if a.prop(k)!=v: raise core.Stop('Trust prerequisite unverified: '+k)
    if a.sh('getenforce')!='Enforcing' or a.prop('sys.boot_completed')!='1':
        raise core.Stop('SELinux or boot completion unverified')


def finalize(a, serial, run, before, intel, entries, errors):
    try:
        a.select(serial)
        if any(a.prop(k)!=before['properties'].get(k) for k in IDENTITY):
            raise core.Stop('Device identity changed; refusing additional collection')
        after=core.collect(a)
        core.save(run/'after.json',after)
        findings=core.assess(after,intel)
        if any(before['properties'].get(k)!=after['properties'].get(k) for k in IDENTITY):
            errors.append('Device identity changed during cycle')
        for k,v in TRUST.items():
            if after['properties'].get(k)!=v:
                errors.append('Final trust observation differs: '+k)
        if after['properties'].get('sys.boot_completed')!='1' or after['observations']['selinux']['output']!='Enforcing':
            errors.append('Final boot or SELinux observation unverified')
        gate(a,serial,{k:before['properties'].get(k) for k in IDENTITY})
        for ns,k,desired in core.RULES:
            if after['settings'].get(f'{ns}:{k}')!=desired:
                errors.append('Final setting readback differs: '+k)
    except (core.Stop,OSError,ValueError,TimeoutError) as e:
        findings=[]; errors.append('Post-cycle verification unavailable: '+str(e))
    except Exception as e:
        findings=[]; errors.append('Post-cycle verification failed: '+type(e).__name__)
    core.save(run/'findings.json',{'findings':findings,'intel_sources':(intel or {}).get('sources',{}),
        'intel_timestamp':(intel or {}).get('time')})
    configured=not errors and len(entries)==len(core.RULES) and all(e['status'] in ('configured','unchanged') for e in entries)
    if findings:
        try:
            change=drift.record(run.parent/'observations',serial,after,configured)
            core.save(run/'drift.json',change)
        except (OSError,ValueError,KeyError,TypeError) as e:
            errors.append('Observation history unavailable: '+str(e)); configured=False
    result={'time':core.now(),'status':'controls_verified' if configured else 'incomplete',
        'controls_verified':configured,'errors':errors,'controls':entries,
        'unresolved':{'firmware':'OEM-signed update pathway required; no forced flash',
         'mainline_and_apps':'Trusted installer/OEM policy required; no silent install on unmanaged phones',
         'boot_chain':'Reported integrity only; not hardware attestation or proof of no compromise',
         'privileged_apps_and_network':'Inventory only; no removal or network changes without verified ownership/context'},
        'intel_freshness':'fetched_or_cached' if intel else 'unavailable'}
    core.save(run/'threat-coverage.json',threat_catalog.evaluate(findings,entries if configured else [],intel))
    core.save(run/'public-threat-index.json',public_index(intel))
    core.save(run/'autonomous-result.json',result)
    core.save(run/'manifest.sha256.json',{p.name:core.sha(p) for p in run.iterdir() if p.is_file() and p.name!='manifest.sha256.json'})
    return result


def cycle(a, run, intel=None):
    run=Path(run); run.mkdir(parents=True,exist_ok=True)
    serial=a.select(a.serial); before=core.collect(a); core.save(run/'before.json',before)
    identity={k:before['properties'].get(k) for k in IDENTITY}
    entries=[]; errors=[]; journal=run/'changes.json'
    def persist(): core.save(journal,{'device':serial,'identity':identity,'entries':entries})
    persist()
    try:
        gate(a,serial,identity)
        for ns,k,desired in core.RULES:
            gate(a,serial,identity)
            old=a.setting(ns,k)
            e={'namespace':ns,'key':k,'before':old,'desired':desired,'status':'pending'}
            entries.append(e); persist()
            if old==desired: e['status']='unchanged'; persist(); continue
            if old not in ('0','1','null'):
                e['status']='unsupported_existing_value'; persist(); errors.append('Unsupported value: '+k); continue
            # Persist intent before write; verify every write and never undo stronger protection automatically.
            r=a.cmd('shell','settings','put',ns,k,desired,check=False)
            gate(a,serial,identity)
            after=a.setting(ns,k); e['after']=after
            e['status']='configured' if r.returncode==0 and not r.stderr.strip() and after==desired else 'failed_or_overridden'
            persist()
            if e['status']!='configured': errors.append('Write not verified: '+k)
    except Exception as e:
        errors.append('Mutation stopped: '+str(e)); persist()
    return finalize(a,serial,run,before,intel,entries,errors)
