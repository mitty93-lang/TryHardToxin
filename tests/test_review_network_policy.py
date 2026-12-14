"""Regression and entry-point tests for Android network posture review."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.review_network_policy import address,canonical_host,review

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"tools"/"review_network_policy.py"

BASE={"http_proxy":":0","global_http_proxy_host":"null","global_http_proxy_port":"0",
      "global_proxy_pac_url":"null","private_dns_mode":"opportunistic","private_dns_specifier":"null"}

def snap(values):
    return {"settings":{f"global:{key}":val for key,val in values.items()},
            "properties":{"secret":"private-build"}}

def run(values,proxy=None,mode="opportunistic",host=None):
    return review(snap(values),proxy,mode,host)

class TestNetworkPolicy(unittest.TestCase):
    def test_explicit_reported_match(self):
        self.assertEqual(run(BASE)["counts"],{"matches":2,"not_matching":0,"unverified":0,"conflicting":0})

    def test_omitted_PAC_and_DNS_mode_is_unknown(self):
        data={k:v for k,v in BASE.items() if k not in ("global_proxy_pac_url","private_dns_mode")}
        self.assertEqual(run(data)["counts"]["unverified"],2)

    def test_conflicting_sources_cannot_pass(self):
        s={**BASE,"http_proxy":"one.example:8080","global_http_proxy_host":"other.example",
           "global_http_proxy_port":"8080"}
        self.assertEqual(run(s,address("one.example:8080"))["counts"]["conflicting"],1)

    def test_pac_policy_reports_only_reason(self):
        r=run({**BASE,"global_proxy_pac_url":"https://private.corp/script","private_dns_mode":"off"})
        self.assertEqual(r["counts"]["not_matching"],2)
        self.assertNotIn("private.corp",json.dumps(r))

    def test_ipv6_and_strict_dns_normalization(self):
        r=run({**BASE,"http_proxy":"[2001:db8:0:0::1]:443","global_http_proxy_host":"2001:db8::1",
               "global_http_proxy_port":"443","private_dns_mode":"hostname","private_dns_specifier":"Dns.Example."},
              address("[2001:db8::1]:443"),"hostname","dns.example")
        self.assertEqual(r["result"],"matches_policy")
        for val in ("2001:db8::1:443","foo.example:0","foo.example:99999","[1.2.3.4]:80"):
            with self.subTest(val=val),self.assertRaises(ValueError): address(val)
        with self.assertRaises(ValueError): canonical_host("192.0.2.1",dns_only=True)

    def test_unverified_invalid_readback(self):
        s={**BASE,"global_http_proxy_host":"proxy.example","global_http_proxy_port":"null",
           "private_dns_mode":"hostname","private_dns_specifier":"no domain here"}
        self.assertEqual(run(s,None,"hostname","dns.example")["counts"]["unverified"],2)

    def test_cli_binding_redaction_and_invalid_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); raw=json.dumps(snap(BASE)).encode()
            (p/"after.json").write_bytes(raw)
            (p/"manifest.sha256.json").write_text(json.dumps({"after.json":hashlib.sha256(raw).hexdigest()}))
            cmd=[sys.executable,str(SCRIPT),tmp,"--expect-proxy","none","--expect-private-dns","opportunistic"]
            ret=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(ret.returncode,0,ret.stderr)
            self.assertNotIn("private-build",ret.stdout)
            change=subprocess.run([*cmd,"--expect-private-dns-host","dns.example"],capture_output=True)
            self.assertEqual(change.returncode,2)
            (p/"after.json").write_bytes(raw+b" ")
            mismatch=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(mismatch.returncode,2)
            self.assertIn("does not match",mismatch.stderr)


class ArchivedNetworkPolicy(unittest.TestCase):
    def invoke(self, invalid=None):
        import zipfile
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'audit.zip'
            old=dict(BASE,private_dns_mode='off')
            files={'before.json':json.dumps(snap(old)).encode(),
                   'after.json':json.dumps(snap(BASE)).encode(),'findings.json':b'{}'}
            checks={n:hashlib.sha256(raw).hexdigest() for n,raw in files.items()}
            if invalid=='before':
                checks['before.json']='0'*64
            with zipfile.ZipFile(p,'w') as z:
                for n,raw in files.items():
                    z.writestr('audit/fixture/'+n,raw)
                z.writestr('audit/fixture/manifest.sha256.json',json.dumps(checks))
            sha='0'*64 if invalid=='zip' else hashlib.sha256(p.read_bytes()).hexdigest()
            return subprocess.run([sys.executable,'-B',str(SCRIPT),str(p),'--archive-sha256',sha,
                                   '--expect-proxy','none','--expect-private-dns','opportunistic','--compare-before'],
                                  text=True,capture_output=True)

    def test_review_both_pinned_snapshots(self):
        r=self.invoke()
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(json.loads(r.stdout)['transitions'][1],
                         {'control':'private_dns','before':'not_matching','after':'matches'})
        self.assertNotIn('private-build',r.stdout+r.stderr)

    def test_reject_wrong_outer_digest(self):
        self.assertEqual(self.invoke('zip').returncode,2)

    def test_require_matching_internal_before_digest(self):
        self.assertEqual(self.invoke('before').returncode,2)
