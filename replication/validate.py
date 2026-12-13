"""Validate released tables; optionally compare a fresh, input-based rebuild."""
import argparse
import csv
import hashlib
import math
from pathlib import Path

from rebuild import ANNUAL, SENS, FIELDS, EXTRA

DATA = Path(__file__).resolve().parent.parent / "data"
REFERENCE = {
    ANNUAL: (419, "3771395a650f384b5d12bfa42fcd03a3ee63eae4edc81565d8b6ae830d6cbca7"),
    SENS: (11, "438d530de486873b022a12bdf4070bbfc9762b09df548277e933e0ae8d4cf989"),
}


def read_table(path, fields):
    with path.open(encoding="utf-8", newline="") as fp:
        r = csv.DictReader(fp, strict=True)
        if r.fieldnames != fields:
            raise ValueError(f"{path.name}: header mismatch")
        rows = list(r)
    if any(None in row or None in row.values() for row in rows):
        raise ValueError(f"{path.name}: wrong column count")
    return rows


def compare(reference, actual):
    if len(reference) != len(actual):
        raise ValueError("row count differs")
    maxdiff = 0.0
    for row, candidate in zip(reference, actual):
        for key, value in row.items():
            other = candidate[key]
            if key.startswith("alpha_down_") or key == "threshold_neg_log_return":
                diff = abs(float(value) - float(other))
                ok = math.isfinite(diff) and diff <= 1e-10
                maxdiff = max(maxdiff, diff)
            else:
                ok = value == other
            if not ok:
                raise ValueError(f"{row['series']} {row['end']} {key}: {other!r} != {value!r}")
    return maxdiff


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rebuilt", type=Path, help="compare every value in a rebuild directory")
    args = p.parse_args()
    try:
        for name, (count, digest) in REFERENCE.items():
            fields = FIELDS + (EXTRA if name == SENS else [])
            path = DATA / name
            # Normalize line endings so a Windows checkout validates too.
            normalized = path.read_text(encoding="utf-8").encode("utf-8")
            if hashlib.sha256(normalized).hexdigest() != digest:
                raise ValueError(f"{name}: reference checksum mismatch")
            rows = read_table(path, fields)
            if len(rows) != count or any(int(r['k_sqrt']) != math.isqrt(int(r['daily_returns'])) for r in rows):
                raise ValueError(f"{name}: inconsistent row count or square-root cutoff")
            print(f"{name}: released table verified ({count} rows)")
            if args.rebuilt:
                diff = compare(rows, read_table(args.rebuilt / name, fields))
                print(f"  full rebuild comparison passed; maximum absolute error {diff:g}")
        if not args.rebuilt:
            print("No raw input was read; this validates the release, not the empirical rebuild.")
    except (ValueError, OSError, csv.Error) as exc:
        p.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
