from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"tools"))
from check_archived_audit_stability import compare

before={"settings":{"a":"1","b":"0"},"properties":{"c":"hello"}}
after={"settings":{"a":"0","extra":"0"},"properties":{"c":"hello"}}
assert compare(before,before)["stable"]
result=compare(before,after)
assert not result["stable"]
assert result["groups"]["settings"]=={"compared":1,"added":1,"removed":1,"changed":1}
assert "hello" not in str(result)
print("4 archived snapshot stability checks passed")
