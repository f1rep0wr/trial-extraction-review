"""Compare a candidate extraction with a manually labeled fictional table."""
import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = ("week", "a", "n_a", "b", "n_b")


def reference():
    with (ROOT / "reference.csv").open(newline="", encoding="utf-8") as stream:
        return {r["row"]: {k: int(r[k]) for k in FIELDS} for r in csv.DictReader(stream)}


def review(records):
    expected = reference()
    if not isinstance(records, list):
        return ["Expected a JSON array"], {}
    issues = []
    seen = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict) or not isinstance(record.get("row"), str):
            issues.append(f"Item {index}: missing or invalid row ID")
            continue
        key = record["row"]
        if key in seen:
            issues.append(f"{key}: duplicate row")
            continue
        seen.add(key)
        if key not in expected:
            issues.append(f"{key}: unexpected row")
            continue
        if set(record) - {"row", *FIELDS}:
            issues.append(f"{key}: unexpected fields")
        for field, label in expected[key].items():
            value = record.get(field)
            if type(value) is not int or value != label:
                issues.append(f"{key}.{field}: expected {label}, got {value!r}")
    issues.extend(f"{key}: missing row" for key in expected if key not in seen)
    if issues:
        return issues, {}
    differences = {
        r["week"]: 100 * (r["a"] / r["n_a"] - r["b"] / r["n_b"])
        for r in records
    }
    return [], differences


def run(path):
    print(path.name)
    issues, differences = review(json.loads(path.read_text(encoding="utf-8")))
    for issue in issues:
        print(" ", issue)
    if issues:
        print("  Check the source table before calculating differences.")
    for week, diff in sorted(differences.items()):
        print(f"  Week {week}: {diff:+.1f} percentage points (A minus B)")
    return not issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    args = parser.parse_args()
    try:
        if args.candidate:
            return int(not run(args.candidate))
        outcomes = [run(ROOT / f) for f in ("merged.json", "corrected.json")]
        return int(outcomes != [False, True])
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
