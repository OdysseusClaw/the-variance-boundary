"""Offline downside Hill estimates. Python 3.8+; standard library only."""
import argparse
import csv
import json
import math
import re
import sys
from datetime import date


def iso_day(s):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", s):
        raise ValueError(f"expected YYYY-MM-DD, got {s!r}")
    return date.fromisoformat(s)


def number(s):
    x = float(s)
    if not math.isfinite(x):
        raise ValueError(f"nonfinite value: {s!r}")
    return x


def header_positions(row, needed):
    names = [s.strip() for s in row]
    if any(names.count(key) != 1 for key in needed):
        raise ValueError(f"required unique header fields: {needed}")
    return [names.index(key) for key in needed]


def load_rows(path, kind):
    """Never sort away a malformed or repeated session."""
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fp:
        records = csv.reader(fp, strict=True)
        if kind == "french":
            for header in records:
                if "Mkt-RF" in [s.strip() for s in header]:
                    break
            else:
                raise ValueError("French daily Mkt-RF header not found")
            if header[0].strip() not in ("", "Date"):
                raise ValueError("expected date in first French column")
            ex, rf = header_positions(header, ["Mkt-RF", "RF"])
        else:
            header = next(records, [])
            keys = ["Date", "Close"] if kind == "closes" else ["Date"]
            fields = header_positions(header, keys)
        footer = False
        for row in records:
            if not row or not any(s.strip() for s in row):
                continue
            try:
                if kind == "french" and row[0].strip().startswith("Copyright "):
                    footer = True
                    continue
                if footer or len(row) != len(header):
                    raise ValueError("unexpected record or wrong column count")
                if kind == "french":
                    raw = row[0].strip()
                    if not re.fullmatch(r"[0-9]{8}", raw):
                        raise ValueError("expected daily YYYYMMDD record")
                    day = iso_day(f"{raw[:4]}-{raw[4:6]}-{raw[6:]}")
                    excess, bill = number(row[ex]), number(row[rf])
                    if excess in (-99.99, -999.0) or bill in (-99.99, -999.0):
                        raise ValueError("French missing-value sentinel")
                    val = math.log1p((excess + bill) / 100)
                else:
                    day = iso_day(row[fields[0]].strip())
                    val = number(row[fields[1]]) if kind == "closes" else None
                    if kind == "closes" and val <= 0:
                        raise ValueError("price must be strictly positive")
                if rows and day <= rows[-1][0]:
                    raise ValueError("dates must be strictly increasing and unique")
                rows.append((day, val))
            except ValueError as exc:
                raise ValueError(f"{path}, line {records.line_num}: {exc}") from exc
    if not rows:
        raise ValueError(f"no observations in {path}")
    return rows


def check_sessions(rows, expected=None, allowed=()):
    dates = [d for d, _ in rows]
    if expected is not None and dates != expected:
        missing = sorted(set(expected) - set(dates))
        extra = sorted(set(dates) - set(expected))
        raise ValueError(f"session calendar mismatch: {len(missing)} missing, "
                         f"{len(extra)} unexpected; first missing={missing[:1]}, "
                         f"first unexpected={extra[:1]}")
    for a, b in zip(dates, dates[1:]):
        if (b - a).days > 7 and (a, b) not in allowed:
            raise ValueError(f"unreviewed gap greater than 7 calendar days: {a}:{b}")


def observations(path, kind, calendar=None, allowed=()):
    rows = load_rows(path, kind)
    expected = None if calendar is None else [d for d, _ in load_rows(calendar, "dates")]
    check_sessions(rows, expected, allowed)
    return to_returns(rows, kind)


def to_returns(rows, kind):
    if kind == "closes":
        return [(b, math.log(y / x)) for (_, x), (b, y) in zip(rows, rows[1:])]
    return rows  # French rows already represent returns; do not difference again.


def window(obs, start=date.min, end=date.max, exclude=None):
    return [(d, r) for d, r in obs if start <= d <= end and
            (exclude is None or not exclude[0] <= d <= exclude[1])]


def hill(losses, k):
    """losses: descending list of (positive loss magnitude, end date)."""
    if not 1 <= k < len(losses):
        raise ValueError(f"Hill k={k} needs at least {k+1} strictly negative returns")
    threshold = losses[k][0]  # zero-based index k: (k+1)-st largest loss
    denom = math.fsum(math.log(x / threshold) for x, _ in losses[:k])
    if denom == 0:
        raise ValueError(f"no dispersion above threshold for k={k}")
    return k / denom, threshold


def estimate(obs):
    n = len(obs)
    if n < 200:
        raise ValueError("need at least 200 returns for the 0.5% cutoff")
    # Later date first for ties: affects composition, not alpha.
    losses = sorted([(-r, d) for d, r in obs if r < 0], reverse=True)
    ks = [math.isqrt(n), n // 200, n // 100, n // 50]
    fits = [hill(losses, k) for k in ks]
    summary = {"start_return": obs[0][0].isoformat(), "end": obs[-1][0].isoformat(),
               "daily_returns": n, "k_sqrt": ks[0]}
    for key, (alpha, _) in zip(("sqrt", "0.5pct", "1pct", "2pct"), fits):
        summary["alpha_down_" + key] = alpha
    summary["threshold_neg_log_return"] = fits[0][1]
    return summary, losses[:ks[0]]


def gap_pair(s):
    a, b = map(iso_day, s.split(":"))
    if a >= b:
        raise ValueError("gap start must precede end")
    return a, b


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("kind", choices=["closes", "french"])
    p.add_argument("input", help="local CSV; no downloads")
    p.add_argument("--start", type=iso_day, default=date.min, help="first eligible return date")
    p.add_argument("--end", type=iso_day, default=date.max, help="inclusive return date bound")
    p.add_argument("--sessions", help="CSV with Date column: exact expected INPUT dates")
    p.add_argument("--allow-gap", action="append", type=gap_pair, default=[], metavar="START:END")
    args = p.parse_args()
    try:
        obs = observations(args.input, args.kind, args.sessions, args.allow_gap)
        stats, _ = estimate(window(obs, args.start, args.end))
    except (ValueError, OSError, csv.Error, OverflowError) as exc:
        p.exit(2, f"error: {exc}\n")
    if not args.sessions:
        print("Calendar not supplied: short missing-session gaps are not ruled out.", file=sys.stderr)
    print(json.dumps(stats, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
