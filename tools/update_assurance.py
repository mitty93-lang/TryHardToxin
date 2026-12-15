#!/usr/bin/env python3
"""Read-only, five-layer update evidence reconciliation for TryHardToxin."""
# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
import zipfile
import io
import xml.etree.ElementTree as ET

from check_hardening import HEX, read_object, load_bytes, reported_day
from review_webview import review as review_webview, expected_policy
from verify_evidence_bundle import load_single_audit_snapshots

LAYERS = {
    "os": ("ro.build.version.security_patch",),
    "vendor": ("ro.vendor.build.version.security_patch", "ro.vendor.build.security_patch"),
    "boot": ("ro.bootimage.build.version.security_patch",),
}
IDENTITY = {
    "manufacturer": "ro.product.manufacturer",
    "device": "ro.product.device",
    "fingerprint": "ro.build.fingerprint",
}
MAX_AGE = 45
MAX_AUDIT_AGE = 7
OFFICIAL = {
    "google": {"source.android.com": "/docs/security/bulletin/pixel",
               "developers.google.com": "/android/ota"},
    "samsung": {"security.samsungmobile.com": "/securityUpdate.smsb"}
}
TOKEN = re.compile(r"[A-Za-z0-9:/._+-]{1,240}")


def digest(data):
    return sha256(data).hexdigest()


def pinned_file(path, expected):
    if not HEX.fullmatch(expected or ""):
        raise ValueError("a trusted lowercase SHA-256 is required")
    content = load_bytes(path)
    if digest(content) != expected:
        raise ValueError("pinned file digest mismatch")
    return content


def read_audit(options):
    if options.archive_sha256:
        if not HEX.fullmatch(options.archive_sha256):
            raise ValueError("invalid trusted archive digest")
        body = load_single_audit_snapshots(options.audit, options.archive_sha256)["after.json"]
        return body, options.archive_sha256
    if options.audit.is_symlink() or not options.audit.is_dir():
        raise ValueError("provide an audit directory or a trusted archive")
    index = read_object(pinned_file(options.audit / "manifest.sha256.json", options.manifest_sha256))
    content = pinned_file(options.audit / "after.json", index.get("after.json"))
    return content, options.manifest_sha256


def parse_audit(raw):
    audit = read_object(raw)
    props = audit.get("properties")
    if not isinstance(props, dict) or not isinstance(audit.get("observations"), dict):
        raise ValueError("audit is missing properties or observations")
    values = {name:props.get(key) for name,key in IDENTITY.items()}
    if any(not isinstance(v,str) or not TOKEN.fullmatch(v) for v in values.values()):
        raise ValueError("audit is missing a usable device/build identity")
    stamp = audit.get("time")
    if not isinstance(stamp, str) or len(stamp)>40:
        raise ValueError("audit capture time missing")
    moment = datetime.fromisoformat(stamp)
    if moment.utcoffset() is None:
        raise ValueError("audit capture time must include its timezone")
    return audit, props, values, moment.astimezone(timezone.utc).date()


def trusted_advisory(policy_raw, material_raw):
    policy = read_object(policy_raw)
    if set(policy)!={"schema","identity","publication_date","review_date","url",
                    "material_sha256","patch_floors","webview_floors"} or type(policy["schema"]) is not int or policy["schema"]!=1:
        raise ValueError("unknown advisory binding schema")
    target = policy["identity"]
    if (not isinstance(target,dict) or set(target)!=set(IDENTITY) or
        any(not isinstance(v,str) or not TOKEN.fullmatch(v) for v in target.values())):
        raise ValueError("advisory requires one exact manufacturer/device/fingerprint binding")
    url = policy["url"]
    if not isinstance(url, str) or len(url)>500:
        raise ValueError("invalid official advisory URL")
    parsed=urlsplit(url)
    prefix=OFFICIAL.get(target["manufacturer"].lower(),{}).get(parsed.netloc)
    if parsed.scheme!="https" or prefix is None or not (
            parsed.path==prefix or parsed.path.startswith(prefix+"/")):
        raise ValueError("advisory URL is not on the matching official OEM path")
    if not isinstance(policy["material_sha256"],str) or not HEX.fullmatch(policy["material_sha256"]) or digest(material_raw)!=policy["material_sha256"]:
        raise ValueError("official advisory bytes do not match the separately reviewed binding")
    published,reviewed=(reported_day(policy[k]) for k in ("publication_date","review_date"))
    if published is None or reviewed is None or published>reviewed:
        raise ValueError("invalid advisory publication/review dates")
    floors = policy["patch_floors"]
    if not isinstance(floors,dict) or not set(floors)<=set(LAYERS):
        raise ValueError("unexpected patch floor layer")
    dates = {k:reported_day(v) for k,v in floors.items()}
    if any(d is None or d>reviewed for d in dates.values()):
        raise ValueError("invalid advisory patch floor")
    providers = policy["webview_floors"]
    if not isinstance(providers,dict) or any(type(v) is not int for v in providers.values()):
        raise ValueError("invalid WebView floors")
    web = expected_policy([f"{k}={v}" for k,v in providers.items()]) if providers else {}
    return target,published,reviewed,dates,web,url


def report(raw, as_of, advisory=None):
    audit, props, observed, captured = parse_audit(raw)
    age = (as_of-captured).days
    binding = "unresolved_no_pinned_oem_advisory"
    published=reviewed=url=None
    floors,providers={},{}
    if advisory:
        target,published,reviewed,checked_floors,checked_providers,url=advisory
        # Official Studio debug emulators do not establish phone OEM applicability.
        emulator = observed["device"].lower().startswith("emu") or "/sdk_gphone" in observed["fingerprint"]
        if emulator:
            binding="unresolved_emulator_has_no_phone_oem_applicability"
        elif target!=observed:
            binding="unresolved_advisory_target_mismatch"
        elif not 0 <= (as_of-reviewed).days <= MAX_AGE:
            binding="unresolved_advisory_review_outside_freshness_window"
        elif not 0 <= age <= MAX_AUDIT_AGE:
            binding="unresolved_audit_outside_freshness_window"
        else:
            binding="reviewed_exact_build_binding"
            floors,providers=checked_floors,checked_providers
    rows={}
    for layer,keys in LAYERS.items():
        dates=[reported_day(props[k]) for k in keys if props.get(k) not in ("",None)]
        state="unresolved_date_missing"
        if dates and None in dates:
            state="unresolved_date_malformed"
        elif len(set(dates))>1:
            state="unresolved_dates_conflict"
        elif dates and dates[0]>captured:
            state="unresolved_date_after_capture"
        elif dates and layer not in floors:
            state="unresolved_no_applicable_floor"
        elif dates:
            state="reported_floor_met" if dates[0]>=floors[layer] else "reported_below_floor"
        rows[layer]={"state":state,"reported_date":dates[0].isoformat() if dates and len(set(dates))==1 and dates[0] else None,
                     "advisory_floor":floors[layer].isoformat() if layer in floors else None}
    web = review_webview(audit,providers)
    web_states={i["control"]:i["status"] for i in web["controls"]}
    web_state = ("unresolved_no_applicable_floor" if not providers else
                 "reported_webview_policy_met" if web["result"]=="matches_policy" else
                 "unresolved_or_below_webview_policy")
    rows["webview"]={"state":web_state,
                    "provider_version_corroboration":web_states["provider_version"] if providers else "policy_not_established",
                    "service_preparation":web_states["service_preparation"]}
    rows["google_play_system"]={"state":"unresolved_companion_does_not_observe_system_update_date"}
    return {"schema":1,"as_of":as_of.isoformat(),"capture_day_utc":captured.isoformat(),"audit_age_days":age,
            "binding":binding,"advisory_url":url if binding=="reviewed_exact_build_binding" else None,
            "advisory_publication_date":published.isoformat() if published else None,
            "advisory_review_age_days":(as_of-reviewed).days if reviewed else None,
            "layers":rows,"outcome":"review_required"}


def image_scope(raw, archive, index, selector, as_of):
    """Reconcile a pinned CI export with a pinned Google SDK catalogue record."""
    if b'<!DOCTYPE' in index.upper() or b'<!ENTITY' in index.upper():
        raise ValueError("XML declarations are not accepted")
    _, _, identity, captured = parse_audit(raw)
    selected = read_object(selector)
    if set(selected) != {"schema","source_sha256","api","image","fingerprint_sha256"} or type(selected["schema"]) is not int or selected["schema"] != 1:
        raise ValueError("unexpected emulator binding schema")
    api, image = selected["api"], selected["image"]
    if not isinstance(api,str) or not re.fullmatch(r"[0-9]{2}(?:[.][0-9]{1,2})?",api):
        raise ValueError("invalid SDK token")
    if not isinstance(image,str) or not re.fullmatch(r"system-images;android-"+re.escape(api)+r";google_apis(?:_ps16k)?;x86_64",image):
        raise ValueError("image token does not match the SDK")
    if digest(index) != selected["source_sha256"]:
        raise ValueError("SDK catalogue digest mismatch")
    if sum(n.get("path")==image for n in ET.fromstring(index).iter() if n.tag.split("}")[-1]=="remotePackage") != 1:
        raise ValueError("SDK image is missing or ambiguous")
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        info=z.getinfo("result.json")
        if info.file_size>65536:
            raise ValueError("CI result too large")
        result=read_object(z.read(info))
    checks=result.get("checks")
    if (result.get("result")!="pass" or not isinstance(checks,dict) or
        any(checks.get(k)!="pass" for k in ("boot","install","instrumentation","audit")) or
        result.get("requested_api")!=api or result.get("image")!=image or
        result.get("build_fingerprint")!=identity["fingerprint"] or
        digest(identity["fingerprint"].encode())!=selected["fingerprint_sha256"] or
        identity["manufacturer"].lower()!="google" or not identity["device"].lower().startswith("emu")):
        raise ValueError("CI result, audit and binding disagree")
    return {"result":"sdk_image_and_hosted_build_matched" if 0<=(as_of-captured).days<=MAX_AUDIT_AGE
            else "unresolved_audit_outside_freshness_window","api":api,"image":image,
            "exact_build_fingerprint_sha256":selected["fingerprint_sha256"],
            "sdk_catalogue_sha256":digest(index),"binding_sha256":digest(selector),
            "scope":"emulator_image_identity_not_ota_security_or_phone_oem"}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("audit",type=Path)
    signed=p.add_mutually_exclusive_group(required=True)
    signed.add_argument("--archive-sha256")
    signed.add_argument("--manifest-sha256")
    p.add_argument("--as-of",required=True)
    p.add_argument("--expected-fingerprint-sha256")
    p.add_argument("--advisory",type=Path)
    p.add_argument("--advisory-sha256")
    p.add_argument("--advisory-source",type=Path)
    p.add_argument("--sdk-catalogue",type=Path)
    p.add_argument("--emulator-binding",type=Path)
    p.add_argument("--emulator-binding-sha256")
    a=p.parse_args(argv)
    try:
        as_of=reported_day(a.as_of)
        if as_of is None:
            raise ValueError("as-of requires YYYY-MM-DD")
        raw,trust=read_audit(a)
        _, _, identity, _ = parse_audit(raw)
        if a.expected_fingerprint_sha256 is not None:
            expected=a.expected_fingerprint_sha256
            if not HEX.fullmatch(expected) or digest(identity["fingerprint"].encode())!=expected:
                raise ValueError("recorded build does not match expected build digest")
        advisory=None
        if any((a.advisory,a.advisory_sha256,a.advisory_source)):
            if not all((a.advisory,a.advisory_sha256,a.advisory_source)):
                raise ValueError("provide advisory, advisory SHA-256 and saved official source together")
            policy=pinned_file(a.advisory,a.advisory_sha256)
            advisory=trusted_advisory(policy,load_bytes(a.advisory_source))
        result=report(raw,as_of,advisory)
        args=(a.sdk_catalogue,a.emulator_binding,a.emulator_binding_sha256)
        if any(args):
            if not all(args) or not a.archive_sha256:
                raise ValueError("emulator scope requires a pinned CI archive and SDK binding")
            result["emulator_identity"]=image_scope(raw,pinned_file(a.audit,a.archive_sha256),
                load_bytes(a.sdk_catalogue),pinned_file(a.emulator_binding,a.emulator_binding_sha256),as_of)
        result.update(audit_input_sha256=trust,snapshot_sha256=digest(raw),advisory_binding_sha256=a.advisory_sha256,
                      build_fingerprint_sha256=digest(identity["fingerprint"].encode()))
    except (OSError,ValueError,TypeError,KeyError,RecursionError,RuntimeError,EOFError,zipfile.BadZipFile,ET.ParseError):
        # Do not disclose local paths, observations or device identity in errors.
        print("Update assurance unavailable: invalid or unverified input.",file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,sort_keys=True))
    return 1


if __name__=="__main__":
    raise SystemExit(main())
