#!/usr/bin/env python3
"""Which of your post series to keep and which to drop. Reads your own log, uses medians, so one lucky post does not decide.

Usage: series_check.py log.csv [--min-posts 4] [--drop-below 0.5]

log.csv has one row for each post, with the columns date (2027-01-04), platform, series and result. result is the one number you
care about, the same for every row: replies from people you want to reach, profile visits or sign-ups. Not views.
Each series is compared with the other series on the same platform:
  DROP   under half the median of the others, in two months running with at least 2 posts in each
  LUCKY  its average looks good only because of one post
  KEEP   everything else with enough posts.   TOO FEW  under --min-posts, no judgement
The limits are rules of thumb. Reads one file, writes nothing. Exit 0, 1 when a series should go, 2 on a bad log.
"""
import argparse
import csv
import datetime as dt
import io
import statistics
import sys


class BadLog(Exception):
    pass


def number(text):
    t = text.strip().replace(" ", "")
    if "," in t:
        head, *rest = t.split(".")[0].split(",")
        if not (1 <= len(head) <= 3 and all(len(p) == 3 for p in rest)):
            raise ValueError
        t = t.replace(",", "")
    value = float(t)
    if not 0 <= value < float("inf"):
        raise ValueError
    return value


def read_log(path):
    try:
        with open(path, "rb") as fh:
            data = fh.read()
        text = data.decode("utf-16" if data[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
        with io.StringIO(text, newline="") as fh:
            first = text.lstrip("\r\n").partition("\n")[0]
            reader = csv.DictReader(fh, delimiter=max(",;\t", key=first.count))  # the same files as post_memory.py
            names = {(n or "").strip().lower(): n for n in reader.fieldnames or []}
            missing = [n for n in ("date", "platform", "series", "result") if n not in names]
            if missing:
                raise BadLog("missing column: " + ", ".join(missing))
            rows, open_rows = [], 0
            for i, raw in enumerate(reader, 2):
                date, platform, series, result = ((raw[names[n]] or "").strip() for n in ("date", "platform", "series", "result"))
                if any((c or "").strip() for c in raw.get(None) or []):
                    raise BadLog(f'line {i}: more cells than columns, put "quotes" around a text or number with a comma')
                if not (date or platform or series or result):
                    continue
                if not (date and platform and series):
                    raise BadLog(f"line {i}: date, platform and series all need a value")
                if not result:
                    open_rows += 1
                    continue
                try:
                    day = dt.date.fromisoformat(date)
                except ValueError:
                    raise BadLog(f"line {i}: write the date as 2027-01-04") from None
                try:
                    value = number(result)
                except ValueError:
                    raise BadLog(f"line {i}: result must be a number of 0 or more, for example 12 or 1,234.50") from None
                rows.append((day, platform.lower(), " ".join(series.split()), value))
    except (OSError, UnicodeDecodeError, csv.Error) as e:
        raise BadLog(f"cannot read the log: {getattr(e, 'strerror', None) or 'not a plain UTF-8 CSV'}") from None
    if not rows:
        raise BadLog("no post with a result in the log")
    return rows, open_rows


def judge(rows, min_posts, drop_below):
    """One dict per series and platform, best median first."""
    out = []
    for platform in sorted({r[1] for r in rows}):
        here = [r for r in rows if r[1] == platform]
        series = {}
        for r in here:
            series.setdefault(r[2].lower(), []).append(r)
        for key, own in series.items():
            values = [r[3] for r in own]
            others = [r[3] for r in here if r[2].lower() != key]
            med, mean = statistics.median(values), statistics.mean(values)
            rest = statistics.median(others) if others else None
            months = {}
            for r in own:
                months.setdefault((r[0].year, r[0].month), []).append(r[3])
            weak = []
            for m, got in sorted(months.items()):
                peers = [r[3] for r in here if r[2].lower() != key and (r[0].year, r[0].month) == m]
                if len(got) >= 2 and len(peers) >= 2 and statistics.median(got) < drop_below * statistics.median(peers):
                    weak.append(m[0] * 12 + m[1])
            last = max(y * 12 + m for y, m in months)
            top = max(values)
            without = (sum(values) - top) / (len(values) - 1) if len(values) > 1 else 0
            word, why = "KEEP", "" if rest is None else f"others on {platform}: {rest:g}"
            if len(values) < min_posts:
                word, why = "TOO FEW", f"{min_posts - len(values)} more before you judge it"
            elif rest is None:
                why = "nothing to compare it with"
            elif last in weak and last - 1 in weak:
                word, why = "DROP", f"under {drop_below:g} x the others two months running ({rest:g})"
                if mean > rest:
                    why += f". One post of {top:g} hides it: write more about that subject, not more of this series"
            elif mean > rest and med <= rest and without <= rest:
                word, why = "LUCKY", f"one post of {top:g} carries it. Without it the average is {without:.1f}, others {rest:g}"
            out.append({"platform": platform, "series": own[0][2], "posts": len(values), "median": med, "mean": mean, "word": word,
                        "why": why})
    return sorted(out, key=lambda o: (o["platform"], -o["median"], o["series"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log")
    ap.add_argument("--min-posts", type=int, default=4)
    ap.add_argument("--drop-below", type=float, default=0.5)
    a = ap.parse_args(argv)
    try:
        if a.min_posts < 1 or not 0 < a.drop_below < 1:
            raise BadLog("--min-posts must be 1 or more and --drop-below between 0 and 1")
        rows, open_rows = read_log(a.log)
    except BadLog as e:
        print(f"series_check: {e}", file=sys.stderr)
        return 2
    found = judge(rows, a.min_posts, a.drop_below)
    wide = max(len("series"), *(len(o["series"]) for o in found))
    print(f"{'platform':<10} {'series':<{wide}} posts  median  average  verdict")
    for o in found:
        print(f"{o['platform']:<10} {o['series']:<{wide}} {o['posts']:>5}  {o['median']:>6g}  {o['mean']:>7.1f}  {o['word']}"
              + (f" ({o['why']})" if o["why"] else ""))
    if open_rows:
        print(f"{open_rows} post(s) without a result yet, left out")
    return 1 if any(o["word"] == "DROP" for o in found) else 0


if __name__ == "__main__":
    sys.exit(main())
