#!/usr/bin/env python3
"""Review explicit Android proxy and Private DNS posture from a local audit."""
# SPDX-License-Identifier: MIT
# TryHardToxin — Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
import argparse
import hashlib
import ipaddress
import json
from pathlib import Path
import re
import sys
import zipfile
import zlib

if __package__:
    from .check_hardening import HEX, load_bytes, read_object
    from .verify_evidence_bundle import load_single_audit_snapshots
else:
    from check_hardening import HEX, load_bytes, read_object
    from verify_evidence_bundle import load_single_audit_snapshots

LABEL = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?")
PORT = re.compile(r"[0-9]{1,5}")
STATES = ("matches", "not_matching", "unverified", "conflicting")
DNS_MODES = ("off", "opportunistic", "hostname")
MISSING = object()
UNSET = ("null", "")


def canonical_host(value, dns_only=False):
    if not isinstance(value,str) or not 1<=len(value)<=253 or '%' in value:
        raise ValueError("invalid hostname")
    try:
        ip=ipaddress.ip_address(value)
    except ValueError:
        ip=None
    if ip is not None:
        if dns_only:
            raise ValueError("strict Private DNS expects a DNS hostname")
        return str(ip)
    labels=value.removesuffix(".").split(".")
    if (dns_only and len(labels)<2 or
            not all(LABEL.fullmatch(v) for v in labels) or
            all(v.isdigit() for v in labels)):
        raise ValueError("invalid hostname")
    return ".".join(labels).lower()


def port_number(value):
    if not isinstance(value,str) or not PORT.fullmatch(value) or not 1<=int(value)<=65535:
        raise ValueError("invalid proxy port")
    return int(value)


def address(value):
    if not isinstance(value,str):
        raise ValueError("invalid proxy endpoint")
    if value.startswith("["):
        m=re.fullmatch(r"\[([^\]]+)\]:([0-9]{1,5})",value)
        if m is None or ipaddress.ip_address(m[1]).version!=6:
            raise ValueError("invalid bracketed IPv6 proxy endpoint")
        return canonical_host(m[1]),port_number(m[2])
    if value.count(":")!=1:
        raise ValueError("expected host:port or [IPv6]:port")
    host,port=value.split(":")
    return canonical_host(host),port_number(port)


def seen(settings, key):
    v=settings.get("global:"+key,MISSING)
    return v if isinstance(v,str) else MISSING


def legacy(settings):
    v=seen(settings,"http_proxy")
    if v is MISSING:
        return MISSING
    return None if v in (*UNSET,":0") else address(v)


def modern(settings):
    host,port=seen(settings,"global_http_proxy_host"),seen(settings,"global_http_proxy_port")
    if host is MISSING or port is MISSING:
        return MISSING
    if host in UNSET and port in (*UNSET,"0"):
        return None
    return canonical_host(host),port_number(port)


def proxy_status(settings, wanted):
    pac=seen(settings,"global_proxy_pac_url")
    if pac is not MISSING and pac not in UNSET:
        return "not_matching","reported_pac_outside_direct_proxy_policy"
    try:
        a,b=legacy(settings),modern(settings)
    except ValueError:
        return "unverified","invalid_proxy_telemetry"
    if a is MISSING or b is MISSING or pac is MISSING:
        return "unverified","missing_proxy_or_pac_telemetry"
    if a is not None and b is not None and a!=b:
        return "conflicting","legacy_and_global_proxy_disagree"
    return ("matches","reported_direct_proxy_matches") if (a or b)==wanted else ("not_matching","reported_direct_proxy_differs")


def dns_status(settings, mode, hostname):
    observed=seen(settings,"private_dns_mode")
    if observed not in DNS_MODES:
        return "unverified","explicit_private_dns_mode_unavailable"
    if observed!=mode:
        return "not_matching","reported_private_dns_mode_differs"
    if mode!="hostname":
        return "matches","reported_private_dns_mode_matches"
    try:
        resolved=canonical_host(seen(settings,"private_dns_specifier"),dns_only=True)
    except ValueError:
        return "unverified","valid_private_dns_hostname_unavailable"
    return ("matches","reported_private_dns_hostname_matches") if resolved==hostname else ("not_matching","reported_private_dns_hostname_differs")


def review(snapshot, proxy, dns_mode, dns_name):
    settings=snapshot.get("settings")
    if not isinstance(settings,dict):
        raise ValueError("audit settings object unavailable")
    controls=[]
    for name,(status,reason) in (("global_proxy",proxy_status(settings,proxy)),
                                  ("private_dns",dns_status(settings,dns_mode,dns_name))):
        controls.append(dict(control=name,status=status,reason=reason))
    counts={x:sum(c["status"]==x for c in controls) for x in STATES}
    return {"schema":1,"scope":"reported_global_network_settings","counts":counts,
            "result":"matches_policy" if counts["matches"]==len(controls) else "review",
            "controls":controls}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("report_dir",type=Path,help="completed audit folder or trusted single-audit ZIP")
    p.add_argument("--archive-sha256",help="independently trusted saved ZIP digest")
    p.add_argument("--compare-before",action="store_true",help="compare before and after on the same declared policy")
    p.add_argument("--expect-proxy",required=True,metavar="none|HOST:PORT")
    p.add_argument("--expect-private-dns",required=True,choices=DNS_MODES)
    p.add_argument("--expect-private-dns-host",metavar="NAME")
    a=p.parse_args(argv)
    try:
        proxy=None if a.expect_proxy=="none" else address(a.expect_proxy)
        if (a.expect_private_dns=="hostname")!=(a.expect_private_dns_host is not None):
            raise ValueError("strict Private DNS mode requires its expected hostname; other modes must omit it")
        dns=canonical_host(a.expect_private_dns_host,dns_only=True) if a.expect_private_dns_host is not None else None
        if a.archive_sha256 is not None:
            snapshots=load_single_audit_snapshots(a.report_dir,a.archive_sha256,compare=a.compare_before)
        else:
            m=read_object(load_bytes(a.report_dir/"manifest.sha256.json"))
            snapshots={}
            for name in ("after.json","before.json") if a.compare_before else ("after.json",):
                digest=m.get(name)
                if not isinstance(digest,str) or not HEX.fullmatch(digest):
                    raise ValueError("manifest is missing a valid snapshot digest")
                data=load_bytes(a.report_dir/name)
                if hashlib.sha256(data).hexdigest()!=digest:
                    raise ValueError("snapshot does not match the local manifest")
                snapshots[name]=data
        expected=(proxy,a.expect_private_dns,dns)
        result=review(read_object(snapshots["after.json"]),*expected)
        if a.compare_before:
            old=review(read_object(snapshots["before.json"]),*expected)
            result["transitions"]=[{"control":x["control"],"before":x["status"],"after":y["status"]}
                                   for x,y in zip(old["controls"],result["controls"],strict=True)]
    except (OSError,ValueError,RecursionError,KeyError,RuntimeError,EOFError,zipfile.BadZipFile,zlib.error,NotImplementedError) as exc:
        print("Network policy review unavailable:",str(exc) if a.archive_sha256 is None else "verify the saved audit and its archive digest.",file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2))
    return 0 if result["result"]=="matches_policy" else 1


if __name__=="__main__":
    raise SystemExit(main())
