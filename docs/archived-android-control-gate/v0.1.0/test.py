import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"tools"))
from gate_archived_android_controls import select

rows=[{"control":"matched","after":"matches"},{"control":"unknown","after":"unverified"}]
assert select(rows,["matched"])==[]
assert select(rows,["unknown"])==["unknown"]
try:
    select(rows,["not-a-control"])
except ValueError:
    pass
else:
    raise AssertionError("unknown control accepted")
print("Positive, unverified, and unknown-control cases passed")
