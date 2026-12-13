"""Local defensive change detection. Observations are not malware verdicts."""
import hashlib
import json
import re
from pathlib import Path
import tryhardtoxin as core

PATCHES = ('ro.build.version.security_patch', 'ro.vendor.build.security_patch', 'ro.bootimage.build.version.security_patch')
PROPS = PATCHES + ('ro.build.fingerprint', 'ro.boot.verifiedbootstate', 'ro.boot.vbmeta.device_state', 'ro.boot.veritymode', 'ro.debuggable', 'ro.crypto.state', 'ro.bootloader', 'gsm.version.baseband')
SETTINGS = ('global:http_proxy', 'global:global_http_proxy_host', 'global:global_http_proxy_port', 'global:private_dns_mode', 'global:private_dns_specifier', 'secure:enabled_accessibility_services', 'secure:enabled_notification_listeners')
PACKAGE_LINE = re.compile(r'^package:([A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)+)(?:\s+versionCode:(\d+))(?:\s+.*)?$')


def inventory(observation):
    if not isinstance(observation, dict) or observation.get('status') != 'ok':
        return None
    lines = observation.get('output', '').splitlines()
    result = {}
    for line in lines:
        if not line.strip():
            continue
        match = PACKAGE_LINE.fullmatch(line.strip())
        if not match or match[1] in result:
            return None
        result[match[1]] = int(match[2])
    # A device-wide inventory cannot reasonably be empty.
    return result or None


def extract(snapshot):
    props = snapshot['properties']; settings = snapshot['settings']; observations = snapshot['observations']
    return {'schema': 1, 'time': snapshot['time'],
            'identity': {k: props.get(k) for k in ('ro.product.manufacturer', 'ro.product.device', 'ro.product.model')},
            'properties': {k: props.get(k) or None for k in PROPS},
            'settings': {k: settings.get(k) for k in SETTINGS},
            'packages': {k: inventory(observations.get(k)) for k in ('all_packages', 'apex')}}


def compare(previous, current):
    if previous.get('schema') != 1 or previous['identity'] != current['identity']:
        raise ValueError('Prior observation schema or device identity differs')
    events = []
    def add(category, key, status, old, new):
        events.append({'category': category, 'key': key, 'status': status, 'before': old, 'after': new})
    for group in ('properties', 'settings'):
        for key, new in current[group].items():
            old = previous[group].get(key)
            if new == old:
                continue
            status = 'changed'
            if old is None or new is None:
                status = 'visibility_changed'
            if key in PATCHES:
                a, b = core.valid_date(old), core.valid_date(new)
                status = 'patch_regression' if a and b and b < a else 'patch_advanced' if a and b and b > a else 'visibility_changed'
            add(group, key, status, old, new)
    for category, new in current['packages'].items():
        old = previous['packages'].get(category)
        if new is None or old is None:
            if new is not old:
                add(category, 'inventory', 'visibility_changed', old is not None, new is not None)
            continue
        for key in sorted(set(old) | set(new)):
            a, b = old.get(key), new.get(key)
            if a != b:
                add(category, key, 'added' if a is None else 'removed' if b is None else 'version_regression' if b < a else 'version_advanced', a, b)
    return events


def record(root, serial, snapshot, verified):
    """Compare to a previous observation; never promote an unverified or downgraded state."""
    root = Path(root); current = extract(snapshot)
    key = hashlib.sha256(serial.encode('utf-8')).hexdigest()
    path = root / (key + '.json')
    result = {'status': 'first_observation', 'events': [], 'reference_advanced': False,
              'note': 'Local comparison only; the first observation is not a known-clean baseline.'}
    if path.exists():
        try:
            previous = core.read(path)
            result['events'] = compare(previous, current)
            result['status'] = 'compared'
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            result['status'] = 'reference_unreadable_or_incompatible'
            return result
    regressions = any(e['status'] in ('patch_regression', 'version_regression', 'visibility_changed') or e['category']=='settings' for e in result['events'])
    result['reference_held_for_review']=regressions
    if verified and not regressions:
        core.save(path, current)
        result['reference_advanced'] = True
    return result
