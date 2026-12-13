"""Versioned defensive coverage catalogue; no executable payloads or remote commands."""
import json
from pathlib import Path

# The denominator is engineering work items, not attackers or exploits.
# Evidence labels deliberately separate observation, prevention and remediation.
CATALOG = (
 ('THT-001','Boot chain / bootkits','boot',('ro.boot.verifiedbootstate','ro.boot.vbmeta.device_state','ro.boot.flash.locked','ro.boot.veritymode'), 'Verify reported AVB; recover through signed OEM service if trust fails.'),
 ('THT-002','Kernel rootkits and privilege escalation','boot',('selinux','ro.debuggable','ro.build.type'), 'Verify SELinux and production build; apply OEM patches; hardware trust remains separate.'),
 ('THT-003','Firmware, modem and vendor persistence','firmware',('ro.vendor.build.security_patch','ro.bootimage.build.version.security_patch'), 'Compare component patch evidence; use compatible signed OEM updates.'),
 ('THT-004','OS update suppression and downgrade','update',('ota_disable_automatic_update','reference_patch_floor'), 'Enforce available update setting; detect patch regression; use OEM OTA.'),
 ('THT-005','Mainline and APEX component compromise','update',('apex','security_providers'), 'Inventory module versions; detect regression; obtain official Mainline updates.'),
 ('THT-006','Browser and WebView exploitation','update',('webview','all_packages'), 'Track provider and version changes; update via trusted installer.'),
 ('THT-007','Malicious sideloads and repackaged apps','app',('package_verifier_enable','verifier_verify_adb_installs','unknown_sources'), 'Enable verifier settings; managed devices restrict unknown sources.'),
 ('THT-008','Accessibility abuse / spyware','app',('enabled_accessibility_services',), 'Inventory and detect drift; preserve legitimate assistive technology.'),
 ('THT-009','Overlay phishing and input interception','app',('overlay_access','overlays'), 'Review special access and overlay inventory; do not infer compromise from presence.'),
 ('THT-010','Notification interception','app',('enabled_notification_listeners',), 'Review listener changes and trusted applications.'),
 ('THT-011','Abusive device management / admin persistence','app',('owners','device_policy'), 'Inventory ownership and refuse changes to devices outside authorized management.'),
 ('THT-012','Unauthorized USB or wireless remote access','access',('adb_wifi_enabled',), 'Disable wireless debugging setting; managed devices restrict debugging; close USB authorization after service.'),
 ('THT-013','Unauthorized users and profiles','access',('users',), 'Inventory users; managed devices may prevent creation of new users.'),
 ('THT-014','Proxy redirection and DNS manipulation','network',('http_proxy','global_http_proxy_host','private_dns_specifier'), 'Detect configuration drift; preserve legitimate VPN and enterprise network settings.'),
 ('THT-015','Malicious VPN and traffic interception','network',('vpn','network'), 'Inventory network state; verify trusted configuration.'),
 ('THT-016','Untrusted certificate installation','network',(), 'Managed credential-configuration restriction; existing trust stores require separate inspection.'),
 ('THT-017','Commercial surveillance / targeted spyware','app',('packages','enabled_accessibility_services','overlay_access','owners'), 'Apply layered controls; refer suspected compromise for independent mobile forensics.'),
 ('THT-018','Known exploited vulnerabilities (KEV)','update',(), 'Correlate official Android/OEM bulletin CVEs with CISA KEV; confirm applicability and patch evidence.'),
 ('THT-019','Unknown vulnerabilities and zero-click chains','update',(), 'Reduce exposed surface and maintain vendor updates; do not claim a patch for unknown vulnerabilities.'),
 ('THT-020','Physical device access and data exposure','access',('ro.crypto.state',), 'Verify reported encryption; use strong screen lock and physical device protection.'),
 ('THT-021','Supply-chain and update-source compromise','firmware',('ro.build.type','ro.boot.verifiedbootstate'), 'Use signed official distribution and independent checksum verification.'),
 ('THT-022','Radio, baseband and cellular exploitation','firmware',('ro.vendor.build.security_patch',), 'Track OEM modem and chipset advisories; use supported hardware and signed updates.'),
 ('THT-023','Bluetooth, Wi-Fi and nearby attack surfaces','network',('network',), 'Apply official platform and chipset security updates; review unnecessary exposure.'),
 ('THT-024','Credential theft and account takeover','access',(), 'Use phishing-resistant credentials and trusted-device recovery; outside local OS visibility.'),
)
SOURCES = {'android':'https://source.android.com/docs/security/bulletin/asb-overview',
 'samsung':'https://security.samsungmobile.com/securityUpdate.smsb',
 'mitre':'https://attack.mitre.org/matrices/mobile/android/',
 'kev':'https://www.cisa.gov/known-exploited-vulnerabilities-catalog',
 'policy':'https://developer.android.com/reference/android/os/UserManager'}


def evaluate(findings, entries, intel=None):
    """Read-only evaluation. Feed content cannot issue commands or select remediation."""
    by_id = {x['id']:x for x in findings if isinstance(x,dict) and isinstance(x.get('id'),str)}
    configured = {x['key'] for x in entries if x.get('status') in ('configured','unchanged')}
    rows=[]
    for ident,name,layer,keys,response in CATALOG:
        observed=[{'id':k,'status':by_id[k].get('status','unknown')} for k in keys if k in by_id]
        visible=[x for x in observed if x['status'] not in ('unknown','unavailable')]
        controls=sorted(set(keys)&configured&{x['id'] for x in observed if x['status']=='configured'})
        gaps=[x['id'] for x in observed if x['status'] in ('review','potential_patch_gap','unknown','manual_review','unavailable')]
        rows.append({'id':ident,'family':name,'layer':layer,'observations':observed,
                     'verified_setting_readbacks':controls,'unresolved_evidence':gaps,
                     'coverage':'partial_control_readback' if controls else 'observation_only' if visible else 'unverified',
                     'defensive_response':response,'neutralization_verified':False})
    intel=intel or {}
    bulletin=[x for x in intel.get('bulletins',[]) if isinstance(x,dict) and 'error' not in x]
    import re
    cves={c for x in bulletin for c in x.get('cves',[]) if isinstance(c,str) and re.fullmatch(r'CVE-\d{4}-\d{4,}',c)}
    kev={x.get('id') for x in intel.get('kev',[]) if isinstance(x,dict) and isinstance(x.get('id'),str)}
    return {'schema':1,'sources':SOURCES,'families':rows,'counts':{
        'catalog_families':len(rows),'partial_control_readback':sum(r['coverage']=='partial_control_readback' for r in rows),
        'observation_only':sum(r['coverage']=='observation_only' for r in rows),
        'unverified':sum(r['coverage']=='unverified' for r in rows),'neutralization_verified':0,
        'bulletin_candidate_cves':len(cves),'kev_overlap':len(cves & kev)},
        'warning':'Counts measure catalog work items and observations, not percentage of attacks prevented. CVE candidates are not verified device applicability.'}

if __name__=='__main__':
    print(json.dumps(evaluate([],[]),indent=2))
