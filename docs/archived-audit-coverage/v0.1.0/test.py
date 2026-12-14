from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"tools"))
from check_archived_audit_stability import compare

a={"settings":{"one":None},"properties":{"two":"value"}}
b={"settings":{"one":"visible"},"properties":{"two":"value"}}
assert compare(a,a)["stable"]
assert compare(a,a,True)["unobserved_either_side"]=={"settings":1,"properties":0}
assert not compare(a,a,True)["strict_pass"]
assert not compare(a,b,True)["strict_pass"]
assert compare(b,b,True)["strict_pass"]
print("5 archived observation coverage checks passed")
