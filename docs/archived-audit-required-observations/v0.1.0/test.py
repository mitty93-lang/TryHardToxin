from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"tools"))
from check_archived_audit_stability import compare, parse_required

snap={"settings":{"seen":"yes"},"properties":{"p":"v"}}
assert compare(snap,snap,True)["strict_pass"]
required=parse_required(b'{"settings":["missing"],"properties":[]}')
assert not compare(snap,snap,required=required)["strict_pass"]
assert compare(snap,snap,required=required)["unobserved_either_side"]["settings"]==1
required=parse_required(b'{"settings":["seen"],"properties":["p"]}')
assert compare(snap,snap,required=required)["strict_pass"]
print("4 required-observation checks passed")
