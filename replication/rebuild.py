"""Rebuild the paper's two derived tables from local, lawfully obtained inputs."""
import argparse
import csv
import hashlib
from datetime import date
from pathlib import Path

from hill import check_sessions, estimate, iso_day, load_rows, to_returns, window

ANNUAL = "expanding_comparable.csv"
SENS = "sample_dependence.csv"
FIELDS = ["series", "start_return", "end", "daily_returns", "k_sqrt", "alpha_down_sqrt",
          "alpha_down_0.5pct", "alpha_down_1pct", "alpha_down_2pct"]
EXTRA = ["threshold_neg_log_return", "prelaunch_in_sqrt_tail", "1929_39_in_sqrt_tail",
         "1929_39_returns"]
SPECS = {
    "closes": ("1927-12-30", "2026-12-11", "c92d6c61e69e33985e2ae088ad6301ccde65e45b974f4b2883971a624d0c24ec"),
    "french": ("1926-07-01", "2026-10-30", "f4fae95a966e3a6072abae988985edddf6761cd2c8439a20c7860175b1fd44e2"),
}
DEPRESSION = (date(1929, 1, 1), date(1939, 12, 31))
LAUNCH = date(1957, 3, 4)


def fixed_sample(path, kind):
    start, end, fingerprint = SPECS[kind]
    rows = window(load_rows(path, kind), iso_day(start), iso_day(end))
    check_sessions(rows, allowed=[(date(1933, 3, 3), date(1933, 3, 15))])
    sha = hashlib.sha256()
    for day, _ in rows:
        sha.update((day.isoformat() + "\n").encode("ascii"))
    if sha.hexdigest() != fingerprint:
        raise ValueError(f"{kind}: dates differ from reference calendar {start} to {end}; "
                         "inspect vintage and missing/extra sessions. Use hill.py for other samples.")
    return to_returns(rows, kind)


def tables(g, f):
    annual, sensitive = [], []
    for label, source, start_year, first_report in [
        ("GSPC_predecessor_1928", g, 1928, 1928),
        ("French_market_1926", f, 1926, 1926),
        ("French_market_1928", f, 1928, 1928),
        ("French_market_1962", f, 1962, 1962),
        ("GSPC_original_1962", g, 1962, 1971),
    ]:
        sub = window(source, date(start_year, 1, 1))
        for year in range(first_report, sub[-1][0].year + 1):
            part = window(sub, end=date(year, 12, 31))
            if len(part) >= 200:
                stats, _ = estimate(part)
                del stats["threshold_neg_log_return"]
                annual.append(dict(series=label, **stats))
    g62 = window(g, date(1962, 1, 1))
    for label, part in [
        ("GSPC_1928", g), ("GSPC_1962", g62),
        ("GSPC_prelaunch_only", window(g, end=date(1957, 3, 1))),
        ("GSPC_pure_live", window(g, date(1957, 3, 5))),
        ("GSPC_excl_1929_39", window(g, exclude=DEPRESSION)),
        ("GSPC_1940", window(g, date(1940, 1, 1))), ("French_1926", f),
        ("French_1928", window(f, date(1928, 1, 1))),
        ("French_1962", window(f, date(1962, 1, 1))),
        ("GSPC_1928_French_end", window(g, end=f[-1][0])),
        ("GSPC_1962_French_end", window(g62, end=f[-1][0])),
    ]:
        stats, tail = estimate(part)
        lo, hi = DEPRESSION
        extra = {EXTRA[1]: sum(d < LAUNCH for _, d in tail),
                 EXTRA[2]: sum(lo <= d <= hi for _, d in tail),
                 EXTRA[3]: sum(lo <= d <= hi for d, _ in part)}
        sensitive.append(dict(series=label, **stats, **extra))
    return [(ANNUAL, FIELDS, annual), (SENS, FIELDS + EXTRA, sensitive)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--index", required=True, help="CSV with Date and Close columns")
    p.add_argument("--french", required=True, help="uncompressed French daily factors CSV")
    p.add_argument("--out", required=True, type=Path, help="output directory; never overwrites tables")
    args = p.parse_args()
    try:
        if any((args.out / name).exists() for name in (ANNUAL, SENS)):
            raise ValueError("choose an output directory without previous table files")
        data = tables(fixed_sample(args.index, "closes"), fixed_sample(args.french, "french"))
        args.out.mkdir(parents=True, exist_ok=True)
        for name, fields, rows in data:
            with (args.out / name).open("x", encoding="utf-8", newline="") as fp:
                writer = csv.DictWriter(fp, fields)
                writer.writeheader()
                writer.writerows(rows)
            print(f"{name}: {len(rows)} rows")
    except (ValueError, OSError, csv.Error, OverflowError) as exc:
        p.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
