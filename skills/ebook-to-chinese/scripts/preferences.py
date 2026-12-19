"""Validate a complete version-1 preferences file. No inherited user values."""
import argparse
import json
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"重复键 {key}")
        result[key] = value
    return result


def read(path=None):
    src = Path(path) if path is not None else ASSETS / "default.json"
    data = json.loads(src.read_text(encoding="utf-8"), object_pairs_hook=unique)
    schema = json.loads((ASSETS / "preferences.schema.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("需要 JSON 对象")
    missing = set(schema["required"]) - data.keys()
    extra = data.keys() - schema["properties"].keys()
    if missing or extra:
        raise ValueError(f"缺项 {sorted(missing)}；未知字段 {sorted(extra)}")
    for key, prop in schema["properties"].items():
        kind = {"integer": int, "string": str}[prop["type"]]
        choices = prop.get("enum", [prop.get("const")])
        if type(data[key]) is not kind or data[key] not in choices:
            raise ValueError(f"{key} 只接受 {choices}")
    return data


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", nargs="?")
    try:
        print(json.dumps(read(cli.parse_args().file), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        cli.error(str(error))
