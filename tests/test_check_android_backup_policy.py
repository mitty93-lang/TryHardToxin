from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from check_android_backup_policy import inspect

class BackupPolicy(unittest.TestCase):
    def test_shipped_main_source(self):
        r=inspect(ROOT/"android/app/src/main")
        self.assertEqual(r["device_transfer_excluded_domains"],9)
        self.assertFalse(r["runtime_transfer_verified"])

    def test_missing_transfer_exclusion_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            source=Path(temp)/"main"
            shutil.copytree(ROOT/"android/app/src/main",source)
            rules=source/"res/xml/backup_rules.xml"
            rules.write_text(rules.read_text().replace('<exclude domain="device_root" path="."/>',''))
            with self.assertRaises(ValueError):
                inspect(source)

    def test_qualified_override_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            source=Path(temp)/"main"
            shutil.copytree(ROOT/"android/app/src/main",source)
            target=source/"res/xml-v31"
            target.mkdir()
            shutil.copyfile(source/"res/xml/backup_rules.xml",target/"backup_rules.xml")
            with self.assertRaises(ValueError):
                inspect(source)
