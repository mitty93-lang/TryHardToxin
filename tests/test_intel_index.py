import unittest
from intel_index import mobile_records,public_index

class IndexTests(unittest.TestCase):
    def row(self,ident='S0001',kind='malware',platforms=None,**extra):
        return {'type':kind,'name':'Fixture','x_mitre_platforms':platforms if platforms is not None else ['Android'],'external_references':[{'source_name':'mitre-mobile-attack','external_id':ident,'url':'https://evil.invalid'}],**extra}
    def test_platform_filter(self):
        self.assertEqual([x['id'] for x in mobile_records({'objects':[self.row(),self.row('S0002',platforms=['iOS'])]})],['S0001'])
    def test_revoked_filter(self):
        self.assertEqual(mobile_records({'objects':[self.row(revoked=True),self.row(x_mitre_deprecated=True)]}),[])
    def test_no_payload_or_foreign_link(self):
        row=mobile_records({'objects':[self.row(description='untrusted payload',command='test') ]})[0];self.assertNotIn('description',row);self.assertEqual(row['url'],'https://attack.mitre.org/software/S0001/')
    def test_bad_inputs(self):
        self.assertEqual(mobile_records({'objects':[None,self.row('bad'),self.row(platforms='Android')]}),[])
        self.assertEqual(public_index({'bulletins':None,'sources':None,'kev':None})['counts']['candidate_cves'],0)
    def test_cve_provenance_dedup(self):
        b={'source':'aosp','url':'https://source.android.com/docs/security/bulletin/2026/2026-12-01','cves':['CVE-2026-1234','CVE-2026-1234','bad']}
        r=public_index({'bulletins':[b,b],'kev':[{'id':'CVE-2026-1234'}]});self.assertEqual(r['counts']['kev_overlap'],1);self.assertEqual(len(r['cves'][0]['references']),1);self.assertEqual(r['cves'][0]['device_applicability'],'unverified')
    def test_oem_cve(self):
        r=public_index({'sources':{'samsung':{'status':'ok','url':'https://security.samsungmobile.com/securityUpdate.smsb','cves':['CVE-2026-1234']}}});self.assertEqual(r['counts']['candidate_cves'],1)
    def test_failed_or_untrusted_advisories(self):
        r=public_index({'bulletins':[{'source':'aosp','url':'https://evil.invalid','cves':['CVE-2026-1234']},{'source':'aosp','error':'failed','url':'https://source.android.com','cves':['CVE-2026-2345']}]});self.assertEqual(r['counts']['candidate_cves'],0)
    def test_types_and_subtechniques(self):
        rows=mobile_records({'objects':[self.row('T1234.001','attack-pattern'),self.row('S0002','tool')]});r=public_index({'mobile_records':rows});self.assertEqual(r['counts']['android_software'],1);self.assertEqual(r['counts']['android_techniques'],1);self.assertTrue(any(x['url'].endswith('/T1234/001/') for x in r['mobile']))

    def test_unhashable_type(self):
        self.assertEqual(mobile_records({'objects':[{'type':[]}]}),[])
        self.assertEqual(public_index({'mobile_records':[{'kind':[]} ]})['counts']['android_software'],0)

    def test_current_mitre_name_requires_explicit_mobile_only_domain(self):
        def modern(ident,domains,**more):
            return self.row(ident,'attack-pattern',external_references=[{'source_name':'mitre-attack','external_id':ident}],x_mitre_domains=domains,**more)
        objects=[modern('T1001',['mobile-attack']),modern('T1002',['enterprise-attack']),
                 modern('T1003',None),modern('T1004',['mobile-attack','ics-attack']),
                 modern('T1005',['mobile-attack'],revoked=True)]
        self.assertEqual([x['id'] for x in mobile_records({'objects':objects})],['T1001'])
