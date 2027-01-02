#!/usr/bin/env python3
"""Check the tracking tags on every link in the ready rows. Standard library only.

  utm_check.py ready.csv [--column link] [--require utm_source,utm_medium,utm_campaign]
                         [--sources linkedin,x,instagram] [--medium social]

Reads a CSV export of the ready rows (any column holding links; default "link", and every http link in it counts).
Each link must carry every required tag with a value. utm_source must be on the allowlist when --sources is given.
utm_medium must equal --medium when given. Values must be lower case so reports do not split one source in two.
Prints one line per problem and exits 1 when any link fails.
"""
import argparse
import csv
import re
import sys
import unicodedata
import urllib.parse

URL = re.compile(r"https?://(?:(?![,;|]+https?://)[^\s<>\"'])+")  # a new link after , ; or | is a link of its own
TAG = re.compile(r"[?&](utm_\w+)=")


def clean(text):
    """Text from the file on the screen: no control codes and no invisible characters."""
    return "".join(c for c in str(text) if unicodedata.category(c) not in ("Cc", "Cf", "Cs"))


def check_link(url, require, sources=None, medium=None):
    try:
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query, keep_blank_values=True)
    except ValueError:
        return ["not a valid address"]
    problems = []
    for tag in require:
        vals = q.get(tag, [])
        if not vals or not vals[0].strip():
            problems.append(f"missing {tag}")
        elif len(vals) > 1:
            problems.append(f"{tag} appears {len(vals)} times")
    for tag, vals in q.items():
        if tag.startswith("utm_") and vals and vals[0] != vals[0].lower():
            problems.append(f"{tag}={vals[0]!r} is not lower case")
    src = (q.get("utm_source") or [""])[0]
    if sources and src and src.lower() not in sources:
        problems.append(f"utm_source={src!r} not on the allowlist ({', '.join(sorted(sources))})")
    med = (q.get("utm_medium") or [""])[0]
    if medium and med and med.lower() != medium:
        problems.append(f"utm_medium={med!r}, expected {medium!r}")
    return problems


def check_rows(rows, column="link", require=("utm_source", "utm_medium", "utm_campaign"), sources=None, medium=None):
    out, n = [], 0
    for i, r in enumerate(rows, start=2):
        r = {(k or "").strip().lower(): (v or "") for k, v in r.items()}
        rid = r.get("post_id") or r.get("id") or f"row {i}"
        cell = r.get(column.lower(), "").strip()
        links = URL.findall(cell)
        if not links:
            out.append(f"{rid}: no link in column {column!r}")
            continue
        # Only a single leading link can be mistaken for a whole link cell.
        if len(links) == 1 and cell.startswith(links[0]):
            link = links[0]
            tail = (cell[len(link):].splitlines() or [""])[0]  # a caption on the next line is not part of the link
            tag = TAG.search(link, max(link.rfind("&"), link.rfind("#"), 0))  # the last value, the one a space can cut
            if tail.strip() and tail[0].isspace() and tag and not link.endswith((".", ",", ";", ")")):
                out.append(f"{rid}: possible space in {tag[1]}. Use %20 or + for a space | {link}")
        for link in links:
            n += 1
            for p in check_link(link.rstrip(".,);"), require, sources, medium):
                out.append(f"{rid}: {p} | {link}")
    return out, n


# Self-setup: project facts from .crew/ (a flag you type wins, then the saved key, then the built-in default).
CREW_SLUG = "social-media-manager-agent"
CREW_KEYS = {'utm_sources': ('--sources', None), 'utm_medium': ('--medium', None), 'utm_required': ('--require', None)}


def _read_crew_keys(path):
    """Read `key: value` lines above the first `## ` heading of a .crew/ file. Missing file: no keys."""
    import re as _re
    keys = {}
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return keys
    for line in text.splitlines():
        if line.startswith("## "):
            break
        m = _re.match(r"^\s*(?:[-*]\s+)?([A-Za-z0-9_]+):\s*(.+?)\s*$", line)
        if m:
            keys[m.group(1).lower()] = m.group(2)
    return keys


def _with_crew_profile(argv):
    """Take out --profile PATH (default .crew/profile.md) and fill flags the user did not type from the saved keys."""
    import os as _os
    path, rest, i = _os.path.join(".crew", "profile.md"), [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--profile" and i + 1 < len(argv):
            path, i = argv[i + 1], i + 2
            continue
        if a.startswith("--profile="):
            path, i = a.split("=", 1)[1], i + 1
            continue
        rest.append(a)
        i += 1
    keys = _read_crew_keys(path)
    keys.update(_read_crew_keys(_os.path.join(_os.path.dirname(path) or ".", CREW_SLUG + ".md")))
    for key, (flag, sub) in CREW_KEYS.items():
        subs = (sub,) if isinstance(sub, str) else tuple(sub or ())
        if key not in keys or (subs and not any(x in rest for x in subs)) or "-h" in rest or "--help" in rest:
            continue
        if any(len(x) > 2 and flag.startswith(x.split("=")[0]) for x in rest):
            continue
        rest += [flag, keys[key]]
    return rest


def main(argv=None):
    argv = _with_crew_profile(sys.argv[1:] if argv is None else list(argv))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--column", default="link")
    ap.add_argument("--require", default="utm_source,utm_medium,utm_campaign")
    ap.add_argument("--sources", default="")
    ap.add_argument("--medium", default="")
    a = ap.parse_args(argv)
    require = [t.strip() for t in a.require.split(",") if t.strip()]
    sources = {s.strip().lower() for s in a.sources.split(",") if s.strip()} or None
    with open(a.csv, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        print("nothing checked: the file has no rows")
        return 2
    probs, n = check_rows(rows, a.column, require, sources, a.medium.lower() or None)
    for p in probs:
        print(clean(p))
    print(f"{len(rows)} rows, {n} links, {len(probs)} problems")
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
