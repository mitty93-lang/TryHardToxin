import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import autonomous as auto
import drift
import tryhardtoxin as core
from test_core import Virtual

class Drift(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.root=Path(t.name)
        self.v=Virtual(); self.v.props.update(auto.TRUST)
        self.snap=core.collect(self.v)
        self.snap['observations']['all_packages']={'status':'ok','output':'package:com.example.app versionCode:100 installer=com.android.vending'}
        self.snap['observations']['apex']={'status':'ok','output':'package:com.android.runtime versionCode:400'}
    def test_parse(self):
        self.assertEqual(drift.inventory(self.snap['observations']['all_packages']),{'com.example.app':100})
    def test_bad_inventory(self):
        for text in ('', 'Permission denial', 'package:com.foo versionCode:2\npackage:com.foo versionCode:3'):
            self.assertIsNone(drift.inventory({'status':'ok','output':text}))
    def test_initial_not_clean(self):
        r=drift.record(self.root,'FIXTURE',self.snap,True); self.assertEqual(r['status'],'first_observation'); self.assertTrue(r['reference_advanced']); self.assertIn('not a known-clean',r['note'])
    def test_unverified_not_promoted(self):
        self.assertFalse(drift.record(self.root,'FIXTURE',self.snap,False)['reference_advanced']); self.assertFalse(list(self.root.glob('*.json')))
    def test_patch_regression(self):
        drift.record(self.root,'FIXTURE',self.snap,True); x=copy.deepcopy(self.snap);x['properties']['ro.build.version.security_patch']='2025-01-01'
        r=drift.record(self.root,'FIXTURE',x,True); self.assertFalse(r['reference_advanced']);self.assertEqual(r['events'][0]['status'],'patch_regression')
    def test_package_regression(self):
        a=drift.extract(self.snap);b=copy.deepcopy(a);b['packages']['all_packages']['com.example.app']=99
        self.assertEqual(drift.compare(a,b)[0]['status'],'version_regression')
    def test_package_add_remove(self):
        a=drift.extract(self.snap);b=copy.deepcopy(a);b['packages']['all_packages']={'com.new.app':1}
        self.assertEqual({e['status'] for e in drift.compare(a,b)},{'added','removed'})
    def test_visibility_not_removal(self):
        a=drift.extract(self.snap);b=copy.deepcopy(a);b['packages']['all_packages']=None
        self.assertEqual([e['status'] for e in drift.compare(a,b)],['visibility_changed'])
    def test_network_change(self):
        a=drift.extract(self.snap);b=copy.deepcopy(a);b['settings']['global:http_proxy']='example.invalid:8888'
        self.assertEqual(drift.compare(a,b)[0]['key'],'global:http_proxy')
    def test_identity_reject(self):
        a=drift.extract(self.snap);b=copy.deepcopy(a);b['identity']['ro.product.device']='other'
        with self.assertRaises(ValueError):drift.compare(a,b)
    def test_corrupt_reference(self):
        drift.record(self.root,'FIXTURE',self.snap,True);p=next(self.root.glob('*.json'));p.write_text('broken');r=drift.record(self.root,'FIXTURE',self.snap,True);self.assertFalse(r['reference_advanced']);self.assertEqual(p.read_text(),'broken')
    def test_post_collection_trust_loss(self):
        original=core.collect; calls=0
        def changed(a):
            nonlocal calls
            calls+=1
            result=original(a)
            if calls==2:result['properties']['ro.boot.verifiedbootstate']='orange'
            return result
        with patch.object(core,'collect',side_effect=changed):r=auto.cycle(self.v,self.root/'run')
        self.assertFalse(r['controls_verified']);self.assertTrue(any('Final trust' in e for e in r['errors']))
    def test_second_cycle_history(self):
        auto.cycle(self.v,self.root/'run1');self.v.settings['global:http_proxy']='example.invalid:8888';auto.cycle(self.v,self.root/'run2')
        self.assertTrue(any(e['key']=='global:http_proxy' for e in core.read(self.root/'run2'/'drift.json')['events']))

    def test_sensitive_drift_persists(self):
        drift.record(self.root,'FIXTURE',self.snap,True); x=copy.deepcopy(self.snap);x['settings']['global:http_proxy']='example.invalid:8888'
        for _ in range(2):
            r=drift.record(self.root,'FIXTURE',x,True); self.assertTrue(r['reference_held_for_review']); self.assertFalse(r['reference_advanced']); self.assertEqual(r['events'][0]['key'],'global:http_proxy')
