import hashlib
import io
import json
from pathlib import Path
import stat
import sys
import unittest
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from check_source_zip_layout import check


def fixture(*, reverse=False, stamp=(1980,1,1,0,0,0), perms=0o644, method=0,
            declared='a.txt', note=b'', member='a.txt'):
    stream=io.BytesIO()
    values=[('SOURCE-SHA256.json',json.dumps({declared:hashlib.sha256(b'a').hexdigest()}).encode()),(member,b'a')]
    with zipfile.ZipFile(stream,'w') as z:
        z.comment=note
        for name, data in values[::-1] if reverse else values:
            item=zipfile.ZipInfo(name,stamp)
            item.create_system=3
            item.external_attr=(stat.S_IFREG|perms)<<16
            z.writestr(item,data,compress_type=method)
    return stream.getvalue()


class ZipLayout(unittest.TestCase):
    def test_stored_accept(self):
        self.assertEqual(check(fixture(),'stored')['manifest_entries'],1)

    def test_deflate_accept(self):
        self.assertEqual(check(fixture(method=zipfile.ZIP_DEFLATED),'deflate')['regular_members'],2)

    def test_wrong_algorithm(self):
        with self.assertRaises(ValueError):
            check(fixture(),'deflate')

    def test_bad_member_metadata(self):
        for raw in (fixture(stamp=(2025,1,1,0,0,0)),fixture(perms=0o755),
                    fixture(note=b'comment'),fixture(member='../a.txt'),fixture(reverse=True)):
            with self.subTest(size=len(raw)), self.assertRaises(ValueError):
                check(raw,'stored')

    def test_membership_drift(self):
        with self.assertRaises(ValueError):
            check(fixture(declared='b.txt'),'stored')
