"""Compile and run the bounded native Android pure-Java qualification suite."""
# SPDX-License-Identifier: MIT
import subprocess
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
JAVA=Path("android/app/src/main/java/com/synthicsoft/tryhardtoxin")
SUITES={
 "JobRegistration":"android-job-registration/v0.1.0",
 "SavedAuditDisclosure":"android-saved-audit-disclosure/v0.1.0",
 "ReportSaveState":"android-report-save-state/v0.1.0",
 "AuditAge":"android-audit-age/v0.1.0",
 "InstalledBuild":"android-installed-build/v0.1.0",
 "SettingsAccessOutcome":"android-settings-access-outcome/v0.1.0",
 "AdvisoryDestination":"android-advisory-preview/v0.1.0",
 "LockObservation":"android-lock-observation/v0.1.0",
 "PrivateDnsObservation":"android-private-dns-observation/v0.1.0",
 "UpdateScreenRoute":"android-update-screen-route/v0.1.1",
 "UpdateTriage":"android-update-triage/v0.1.0",
 "PatchDateReview":"android-patch-date-review/v0.1.0",
 "SafeAuditShare":"android-audit-share-preview/v0.1.0",
 "DebugStatus":"android-debug-status/v0.1.0",
}

def run():
    with tempfile.TemporaryDirectory(prefix="toxin-native-") as build:
        sources=[str(JAVA/(name+".java")) for name in SUITES]
        sources += [f"docs/{doc}/{name}Test.java" for name,doc in SUITES.items()]
        subprocess.run(["javac","-encoding","UTF-8","-source","17","-target","17","-d",build,*sources],
                       cwd=ROOT,check=True,timeout=90)
        for name in SUITES:
            subprocess.run(["java","-cp",build,f"com.synthicsoft.tryhardtoxin.{name}Test"],
                           cwd=ROOT,check=True,timeout=25)
    print(f"{len(SUITES)}/{len(SUITES)} native regression suites passed")

if __name__=="__main__":
    run()
