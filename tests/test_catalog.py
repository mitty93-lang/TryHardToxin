import unittest
from threat_catalog import CATALOG,evaluate

class CatalogTests(unittest.TestCase):
    def test_unique_ids(self):
        self.assertEqual(len(CATALOG),len({x[0] for x in CATALOG}))
    def test_missing_evidence_is_not_coverage(self):
        r=evaluate([],[]);self.assertEqual(r['counts']['unverified'],len(CATALOG));self.assertEqual(r['counts']['neutralization_verified'],0)
    def test_readback_partial_only(self):
        r=evaluate([{'id':'adb_wifi_enabled','status':'configured'}],[{'key':'adb_wifi_enabled','status':'configured'}]);self.assertEqual(r['counts']['partial_control_readback'],1);self.assertFalse(any(x['neutralization_verified'] for x in r['families']))
    def test_failed_write_not_control(self):
        r=evaluate([{'id':'adb_wifi_enabled','status':'configured'}],[{'key':'adb_wifi_enabled','status':'failed_or_overridden'}]);self.assertEqual(r['counts']['partial_control_readback'],0)
    def test_stale_observation_not_control(self):
        r=evaluate([{'id':'adb_wifi_enabled','status':'review'}],[{'key':'adb_wifi_enabled','status':'configured'}]);self.assertEqual(r['counts']['partial_control_readback'],0)
    def test_unknown_observation(self):
        r=evaluate([{'id':'webview','status':'unknown'}],[]);self.assertEqual(r['counts']['observation_only'],0)
    def test_candidates_dedup(self):
        r=evaluate([],[],{'bulletins':[{'cves':['CVE-2026-1234','CVE-2026-1234','not-cve']},{'error':'unavailable','cves':['CVE-2026-2345']}],'kev':[{'id':'CVE-2026-1234'}]});self.assertEqual(r['counts']['bulletin_candidate_cves'],1);self.assertEqual(r['counts']['kev_overlap'],1)
    def test_inert_feed(self):
        r=evaluate([],[],{'bulletins':[{'cves':['rm -rf /','CVE-2026-4567']}],'kev':[{'id':'CVE-2026-4567','action':'arbitrary command'}]});self.assertEqual(r['counts']['kev_overlap'],1);self.assertEqual(r['counts']['neutralization_verified'],0)
