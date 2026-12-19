"""Compare an independently inventoried scope to review records."""
import argparse
import json
from pathlib import Path

from preferences import unique


def token(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} 必须为非空字符串")
    return value


def audit(scope, log):
    if not isinstance(scope, dict) or not isinstance(log, dict):
        raise ValueError("清单与记录必须是对象")
    if token(scope.get("source"), "source") != log.get("source"):
        raise ValueError("输入版本或范围不符")
    units, rows = scope.get("units"), log.get("reviews")
    if not isinstance(units, list) or not units or not isinstance(rows, list):
        raise ValueError("需要非空 units 数组和 reviews 数组")
    expected = {token(u, "unit") for u in units}
    if len(expected) != len(units):
        raise ValueError("清单有重复编号")
    seen, pending = set(), {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("记录项必须是对象")
        key = token(row.get("id"), "id")
        if key in seen or key not in expected:
            raise ValueError(f"重复或范围外的记录 {key}")
        seen.add(key)
        status = row.get("status")
        token(row.get("note"), "note")
        if status not in ("checked", "applied", "open", "blocked"):
            raise ValueError(f"{key} 未知状态")
        if status in ("open", "blocked"):
            pending[key] = status
    for key in sorted(expected - seen):
        pending[key] = "missing"
    return {"total": len(units), "closed": len(units) - len(pending), "pending": pending}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("scope", type=Path)
    cli.add_argument("log", type=Path)
    args = cli.parse_args()
    try:
        result = audit(*(json.loads(p.read_text(encoding="utf-8"), object_pairs_hook=unique)
                         for p in (args.scope, args.log)))
    except (ValueError, OSError) as error:
        cli.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(int(bool(result["pending"])))
