from pathlib import Path
import re
import sys

def check(text):
    if not re.search(r"if\(Build\.VERSION\.SDK_INT>=28\)\{t\.setAccessibilityHeading\(true\);\}",text):
        raise ValueError("missing API 28 guard")
    if 'markAccessibleHeading(heading("TryHardToxin",34))' not in text or not re.search(
            r"void section\(String s\)\{[^}]+markAccessibleHeading\(t\);\}",text):
        raise ValueError("screen title and all section headings must be marked")
    if len(re.findall(r'\bsetAccessibilityHeading\(',text)) != 1:
        raise ValueError("unexpected heading assignment outside the guarded helper")
    if 'summary=heading("",16);' not in text:
        raise ValueError("summary assignment is not the ordinary text path")

if __name__=="__main__":
    s=Path(sys.argv[1]).read_text(encoding="utf-8")
    check(s)
    for bad in (s.replace("SDK_INT>=28", "SDK_INT>=26"),s.replace("markAccessibleHeading(t);","")):
        try:
            check(bad)
        except ValueError:
            continue
        raise AssertionError("broken compatibility or heading markup accepted")
    print("Verified title, sections, summary exclusion, API guard, and two negative mutations")
