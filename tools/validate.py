"""Validate canonical files and cross-record invariants, with no remote access."""
import json
import re
import sys
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]

def strict_pairs(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f"Duplicate JSON key: {k}")
        result[k] = v
    return result

def read(path):
    def invalid_constant(value):
        raise ValueError(f"Non-finite JSON number: {value}")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=strict_pairs,
                      parse_constant=invalid_constant)

def validators(root):
    schemas = {}
    registry = Registry()
    for path in (root / "schemas").glob("*.schema.json"):
        schema = read(path)
        Draft202012Validator.check_schema(schema)
        schemas[path.name.removesuffix(".schema.json")] = schema
        registry = registry.with_resource(schema["$id"], Resource.from_contents(schema))
    return {n: Draft202012Validator(s, registry=registry, format_checker=FormatChecker())
            for n, s in schemas.items()}

def validate(root=ROOT):
    root = Path(root)
    v = validators(root)
    config = read(root / "config.json")
    if config != {"schema_version":1,"first_recorded_month":"2026-12",
                  "max_records_per_shard":150,"profile_path":"preferences/dan.json"}:
        raise ValueError("Unexpected v1 configuration; migrate explicitly")
    profile = read(root / config["profile_path"])
    v["preference"].validate(profile)
    if sum(profile["weights"].values()) != 100:
        raise ValueError("Preference weights must total 100")
    ids = set()
    counts = {}
    for directory, kind in (("tastings", "tasting"), ("research/evidence", "evidence")):
        counts[kind] = 0
        for path in sorted((root / directory).rglob("*.json")):
            rel = path.relative_to(root / directory).as_posix()
            if not re.fullmatch(r"\d{4}/(0[1-9]|1[0-2])\.json", rel):
                raise ValueError(f"Invalid shard path: {rel}")
            month = rel[:4] + "-" + rel[5:7]
            if month < config["first_recorded_month"]:
                raise ValueError(f"Shard predates coverage: {rel}")
            data = read(path)
            v[kind+"-shard"].validate(data)
            if data["recorded_month"] != month:
                raise ValueError(f"Shard month mismatch: {rel}")
            for record in data["records"]:
                if not record["recorded_on"].startswith(month + "-"):
                    raise ValueError("Record in the wrong month")
                if record["id"] in ids:
                    raise ValueError("Duplicate record ID")
                ids.add(record["id"])
                if kind == "tasting":
                    for field in ("reported_on", "tasted_on"):
                        if record[field] and record[field] > record["recorded_on"]:
                            raise ValueError(f"{field} after recording")
                else:
                    if record["source"]["retrieved_on"] > record["recorded_on"]:
                        raise ValueError("Evidence retrieved after recording date")
                counts[kind] += 1
    return counts

if __name__ == "__main__":
    try:
        print("Validated:", validate())
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
