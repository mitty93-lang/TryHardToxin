from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI=Path(__file__).resolve().parents[1]/'tools/check_manifest_resource_links.py'
MAN='<manifest xmlns:android="http://schemas.android.com/apk/res/android"><application android:label="%s"/></manifest>'


class ResourceLinks(unittest.TestCase):
    def replay(self, ref, items=(), prefix=''):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            (base/'AndroidManifest.xml').write_text(prefix+MAN%ref,encoding='utf-8')
            for name,body in items:
                f=base/name
                f.parent.mkdir(parents=True,exist_ok=True)
                f.write_text(body,encoding='utf-8')
            return subprocess.run([sys.executable,'-B',str(CLI),tmp],capture_output=True,text=True)

    def test_qualifier_definition(self):
        r=self.replay('@xml/guard',[('res/xml-v35/guard.xml','<guard/>')])
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn('res/xml-v35/guard.xml',r.stdout)

    def test_values_and_array_types(self):
        for ref,tag in [('string/title','string'),('array/title','string-array')]:
            with self.subTest(ref=ref):
                r=self.replay('@'+ref,[('res/values/labels.xml',f'<resources><{tag} name="title"/></resources>')])
                self.assertEqual(r.returncode,0,r.stderr)
                self.assertIn('local_match',r.stdout)

    def test_public_record_is_not_definition(self):
        r=self.replay('@string/title',[('res/values/public.xml','<resources><public type="string" name="title"/></resources>')])
        self.assertEqual(r.returncode,1,r.stderr)

    def test_separate_framework_and_external(self):
        for owner,status in [('android','framework_reference'),('org.demo','external_reference')]:
            r=self.replay('@'+owner+':style/Test')
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertIn(status,r.stdout)

    def test_dtd_rejected(self):
        self.assertEqual(self.replay('@xml/guard',prefix='<!DOCTYPE manifest>').returncode,2)
