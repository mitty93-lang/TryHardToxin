#!/usr/bin/env python3
"""Check cumulative scope traceability, not product qualification."""
import json
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
BASELINE = {f"THT-R{i:02d}" for i in range(1, 18)}

def verify(root=ROOT):
    root = Path(root)
    data = json.loads((root / "requirements.json").read_text(encoding="utf-8"))
    errors = []
    rows = data.get("tracks", [])
    ids = [x.get("id") for x in rows]
    if data.get("schema") != 1:
        errors.append("unexpected schema")
    if len(ids) != len(set(ids)):
        errors.append("duplicate requirement IDs")
    for missing in sorted(BASELINE - set(ids)):
        errors.append("missing baseline: " + missing)
    for row in rows:
        ident = row.get("id", "?")
        for key in ("title", "requirement", "acceptance"):
            if not isinstance(row.get(key), str) or not row[key].strip():
                errors.append(f"{ident}: missing {key}")
        if row.get("status") not in {"open", "partial", "qualified"}:
            errors.append(f"{ident}: invalid status")
        if row.get("status") == "qualified" and not row.get("evidence"):
            errors.append(f"{ident}: qualification evidence absent")
        paths = row.get("paths")
        if not isinstance(paths, list) or not paths:
            errors.append(f"{ident}: missing traceability")
            continue
        for name in paths:
            p = PurePosixPath(name)
            target = root.joinpath(*p.parts)
            if p.is_absolute() or ".." in p.parts or not target.resolve().is_relative_to(root.resolve()) or not target.is_file():
                errors.append(f"{ident}: invalid traceability {name}")
    return {"requirements": len(rows), "errors": errors, "traceability_valid": not errors, "production_qualified": False}

if __name__ == "__main__":
    from check_requirements_parity import verify_docs

    result = verify()
    docs = verify_docs(ROOT)
    result["documentation_parity"] = docs
    result["traceability_valid"] = result["traceability_valid"] and docs["documentation_parity_valid"]
    if not docs["documentation_parity_valid"]:
        result["errors"].append("Markdown/JSON requirements parity failed")
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["traceability_valid"] else 2)
