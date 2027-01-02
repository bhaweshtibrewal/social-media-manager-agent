#!/usr/bin/env python3
"""Your posts, remembered: what to write next, what you already said and which customer questions still wait.

    python3 post_memory.py posts.csv --open open.csv              picks the next three from your open material
    python3 post_memory.py posts.csv --drafts drafts.txt          finds drafts that repeat an earlier post

posts.csv  one row for each post that went out: date (2027-01-04), platform, series, subject, first_line, result.
           subject is one or two words you use again ("deposits"). result is the one number you care about, empty while open.
           series_check.py reads the same file.
open.csv   raw material not used yet: date, kind (fix, question, decision or number), subject, text, asked (how many people asked).
drafts.txt drafts with a line of --- between them.

How it picks, all rules of thumb: points = how the subject did before, against your usual post on the same platform (1 when it is new),
times how many people asked. One of each kind first. A subject used in the last 56 days waits, unless it earned twice your usual
and rested 14 days: then it comes back from another side.

It does NOT see: whether a subject fits this week, two names for one subject, posts that are not in the file and why a post did well.
Reads files, writes nothing, no network, standard library. Exit 0 done, 1 a draft repeats or a row was not read, 2 nothing to work with.
"""
import argparse
import csv
import datetime as dt
import re
import statistics
import sys
from pathlib import Path

KINDS = {"fix": "fix", "feature": "fix", "question": "question", "decision": "decision", "mistake": "decision", "number": "number"}
WAIT, REST, STRONG, OLD = 56, 14, 2.0, 21
EXTRA, CUT = "+", 'more cells than columns, put "quotes" around a text or number with a comma'


class Stop(Exception):
    """Nothing to work with. The message says what to fix."""


def read_text(path):
    p = Path(path)
    if not p.is_file():
        raise Stop(f"file not found: {path}")
    raw = p.read_bytes()
    try:
        text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
    except UnicodeDecodeError:
        raise Stop(f"{p.name} is not plain UTF-8 text") from None
    if not text.strip():
        raise Stop(f"{p.name} is empty")
    return text


def table(path, need):
    text = read_text(path)
    first = text.lstrip("\r\n").splitlines()[0]
    rows = [r for r in csv.reader(text.splitlines(keepends=True), delimiter=max(",;\t", key=first.count)) if any(c.strip() for c in r)]
    head = [re.sub(r"[\s-]+", "_", c.strip().lower()) for c in rows[0]]
    missing = [c for c in need if c not in head]
    if missing:
        raise Stop(f"{Path(path).name} has no column {', '.join(missing)}")
    if len(rows) == 1:
        raise Stop(f"{Path(path).name} has a header and no rows")
    return [dict({h: "" for h in head}, **dict(zip(head, (c.strip() for c in r))), **{EXTRA: "".join(r[len(head):]).strip()}) for r in rows[1:]]


def number(text):
    m = re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?", text.replace(" ", ""))
    return float(m[0].replace(",", "")) if m else None


def day(text):
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        return None


def flat(text):
    return " ".join(text.casefold().split())


def load_posts(path):
    posts, bad = [], []
    for n, r in enumerate(table(path, ("date", "platform", "subject", "first_line", "result")), 2):
        d, res = day(r["date"]), number(r["result"]) if r["result"] else None
        why = CUT if r[EXTRA] else "date is not like 2027-01-04" if not d else "no subject" if not r["subject"] else "result is not a number" if r["result"] and res is None else ""
        if why:
            bad.append(f"posts row {n}: {why}")
            continue
        posts.append({"date": d, "platform": flat(r["platform"]), "subject": flat(r["subject"]), "name": r["subject"], "first": r["first_line"], "result": res})
    if not posts:
        raise Stop("no post could be read. " + "; ".join(bad[:4]))
    return posts, bad


def strength(posts):
    """Per subject: the median of result / usual result on that platform. 1.0 is a usual post."""
    usual = {}
    for p in {x["platform"] for x in posts}:
        got = [x["result"] for x in posts if x["platform"] == p and x["result"] is not None]
        usual[p] = (statistics.median(got) or 1.0) if got else None
    by = {}
    for x in posts:
        if x["result"] is not None:
            by.setdefault(x["subject"], []).append(x["result"] / usual[x["platform"]])
    return {s: (statistics.median(v), len(v)) for s, v in by.items()}


def pick(posts, open_rows, today, count):
    force = strength(posts)
    bad, ready, wait = [], [], []
    for n, r in enumerate(open_rows, 2):
        d, kind, asked = day(r["date"]), KINDS.get(flat(r["kind"])), number(r["asked"]) if r.get("asked") else 1
        why = CUT if r[EXTRA] else "date is not like 2027-01-04" if not d else f'kind "{r["kind"]}" is not fix, question, decision or number' if not kind else "no subject" if not r["subject"] else "asked is not a number" if asked is None else ""
        if why:
            bad.append(f"open row {n}: {why}")
            continue
        s = flat(r["subject"])
        f, seen = force.get(s, (1.0, 0))
        last = max((p for p in posts if p["subject"] == s), key=lambda p: p["date"], default=None)
        item = {"kind": kind, "name": r["subject"], "text": r["text"], "asked": int(max(asked, 1)), "force": f, "seen": seen, "last": last, "age": (today - d).days}
        item["points"] = f * item["asked"]
        rest = (today - last["date"]).days if last else None
        item["rest"] = rest
        blocked = rest is not None and rest < WAIT and not (f >= STRONG and rest >= REST)
        (wait if blocked else ready).append(item)
    ready.sort(key=lambda i: (-i["points"], i["age"], i["name"]))
    chosen = []
    for only_new_kind in (True, False):
        for i in ready:
            if len(chosen) < count and i not in chosen and i["name"].casefold() not in {c["name"].casefold() for c in chosen}:
                if not only_new_kind or i["kind"] not in {c["kind"] for c in chosen}:
                    chosen.append(i)
    return chosen, [i for i in ready if i not in chosen], wait, bad


def short(text, n=70):
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 3].rstrip() + "..."


def why(i):
    past = "new subject" if i["last"] is None else f"earned {i['force']:.1f} x your usual post ({i['seen']} post{'s' * (i['seen'] != 1)})" if i["seen"] else "posted, no result yet"
    return (f"{i['asked']} people asked, " if i["asked"] > 1 else "") + past


def show_pick(posts, open_rows, today, count):
    chosen, spare, wait, bad = pick(posts, open_rows, today, count)
    if not (chosen or wait):
        raise Stop("no open row could be read. " + "; ".join(bad[:4]))
    print(f"NEXT {len(chosen)}" + ("" if len(chosen) == count else f" (only {len(chosen)} ready: collect more this week)"))
    for n, i in enumerate(chosen, 1):
        print(f"  {n}. {i['kind']}: {i['name']} ({why(i)})\n     \"{short(i['text'])}\"")
        if i["last"]:
            print(f"     last on {i['last']['date']}: \"{short(i['last']['first'], 60)}\". Come from another side.")
        if i["kind"] == "fix" and i["age"] > OLD:
            print(f"     this fix is {i['age']} days old. Tell what happened since, not that it is new.")
    for i in wait:
        print(f"WAIT  {i['name']}: said {i['rest']} days ago ({why(i)})")
    left = [i for i in spare + wait if i["kind"] == "question"]
    for i in sorted(left, key=lambda i: -i["age"]):
        if i["age"] > 14:
            print(f"ANSWER THEM IN PERSON  \"{short(i['text'], 60)}\" waits since {i['age']} days")
    return bad


def grams(text):
    t = re.sub(r"[^\w]+", " ", flat(text))
    return {t[i:i + 3] for i in range(max(len(t) - 2, 1))}


def alike(a, b):
    x, y = grams(a), grams(b)
    return len(x & y) / len(x | y)


def show_drafts(posts, text):
    drafts = [d.strip() for d in re.split(r"(?m)^\s*---+\s*$", text) if d.strip()]
    found = 0
    recent = sorted(posts, key=lambda p: p["date"])
    lines = []
    for p in recent:
        if p["first"] and flat(p["first"]) not in [flat(x["first"]) for x in lines]:
            lines.append(p)
    openings = [" ".join(flat(p["first"]).split()[:2]) for p in lines[-8:]]
    for n, d in enumerate(drafts, 1):
        first = d.splitlines()[0].lstrip("> ")
        best = max(lines, key=lambda p: alike(first, p["first"]), default=None)
        start = " ".join(flat(first).split()[:2])
        notes = []
        if best and alike(first, best["first"]) >= 0.5:
            notes.append(f"REPEATS {best['date']} ({best['platform']}): \"{short(best['first'], 60)}\"")
        if openings.count(start) >= 2:
            notes.append(f"SAME OPENING: {openings.count(start)} of your last {len(openings)} posts also start with \"{start}\"")
        found += bool(notes)
        print(f"  draft {n}: \"{short(first, 60)}\"" + ("" if notes else "  no earlier first line is close") + "".join(f"\n     {x}" for x in notes))
    print(f"Compared {len(drafts)} draft(s) with {len(lines)} first lines. Same idea in other words is not seen: read the subjects.")
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("posts")
    ap.add_argument("--open", help="CSV of raw material not used yet")
    ap.add_argument("--drafts", help="text file with drafts, a line of --- between them")
    ap.add_argument("--count", type=int, default=3, help="posts to pick (default 3)")
    ap.add_argument("--today", help="2027-03-01 (default: today)")
    a = ap.parse_args(argv)
    try:
        if not (a.open or a.drafts):
            raise Stop("give --open or --drafts")
        today = day(a.today) if a.today else dt.date.today()
        if not today or a.count < 1:
            raise Stop("--today is written like 2027-03-01 and --count is 1 or more")
        posts, bad = load_posts(a.posts)
        repeats = 0
        if a.open:
            bad += show_pick(posts, table(a.open, ("date", "kind", "subject", "text")), today, a.count)
        if a.drafts:
            repeats = show_drafts(posts, read_text(a.drafts))
    except (Stop, csv.Error) as e:
        print(f"post_memory: {e}", file=sys.stderr)
        return 2
    later = sum(p["date"] > today for p in posts)
    print(f"Read: {len(posts)} posts, {sum(p['result'] is None for p in posts)} without a result." + (f" {later} dated after today." if later else ""))
    for b in bad:
        print(f"NOT READ  {b}")
    return 1 if bad or repeats else 0


if __name__ == "__main__":
    sys.exit(main())
