#!/usr/bin/env python3
"""Build a posting kit from a week of approved rows: one folder per slot, sorted by posting time.

    python3 post_kit.py week.csv --out kit/            build the kit
    python3 post_kit.py week.csv --plan                print the order only, write nothing

The CSV needs these columns: slot_id, date (YYYY-MM-DD), time (HH:MM), poster, status.
Each column named text_<platform> (for example text_linkedin, text_x) holds that platform's final copy.
Optional columns: images (paths separated by ";", relative to the CSV. Only pictures, videos and PDFs that lie in the folder of the CSV or below it), alt (one line per image, separated by ";"),
link, first_comment.

Only rows whose status is "approved" go into the kit. Every other row is listed as skipped.
Output: <out>/<date>-<Day>/<HHMM>-<poster>-<slot_id>/ holding <platform>.txt per platform, the images renamed
"<slot_id> 1 of N.<ext>" so the sequence reads clearly on a phone, and post.txt with the time, link, first comment and alt text.
Exit 1 if an approved row has no text, a missing image, an image from outside that folder, two texts for one file name, a count of alt lines that does not match its images or the slot of another row.
A slot folder that exists is moved to <out>/replaced-<time>/, never deleted.
Standard library only. It never posts anything.
"""
import argparse
import csv
import datetime as dt
import pathlib
import re
import shutil
import sys
import unicodedata

REQUIRED = ("slot_id", "date", "time", "poster", "status")
PICTURES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".heic", ".heif", ".bmp", ".tif", ".tiff", ".svg", ".mp4", ".mov", ".m4v", ".webm", ".pdf"}


def safe(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "-", s.strip()).strip("-") or "x"


def clean(text):
    """Text from the file on the screen: no control codes and no invisible characters."""
    return "".join(c for c in str(text) if unicodedata.category(c) not in ("Cc", "Cf", "Cs"))


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if rows:
        missing = [c for c in REQUIRED if c not in rows[0]]
        if missing:
            raise SystemExit(f"missing columns: {', '.join(missing)}")
    return rows


def split(cell):
    return [x.strip() for x in (cell or "").split(";") if x.strip()]


def plan(rows, base):
    """Return (ready, skipped, problems). ready is sorted by date and time."""
    ready, skipped, problems = [], [], []
    for row in rows:
        sid = (row.get("slot_id") or "").strip() or "?"
        if (row.get("status") or "").strip().lower() != "approved":
            skipped.append(f"{sid}: status '{(row.get('status') or '').strip()}'")
            continue
        try:
            when = dt.datetime.strptime(f"{row['date'].strip()} {row['time'].strip()}", "%Y-%m-%d %H:%M")
        except ValueError:
            problems.append(f"{sid}: bad date or time")
            continue
        if any((c or "").strip() for c in row.get(None) or []):  # a comma without quotes: the rest of the text would be lost
            problems.append(f'{sid}: more cells than columns, put "quotes" around a text with a comma')
        texts = {}
        for col, val in row.items():
            if col and col.startswith("text_") and (val or "").strip():
                texts[col[5:]] = val.strip()
        if not texts:
            problems.append(f"{sid}: no platform text")
        names = [safe(p).lower() for p in texts]
        for name in sorted({n for n in names if n == "post" or names.count(n) > 1}):
            problems.append(f"{sid}: column text_{name}: " + ("post.txt is the kit's own file, name the platform" if name == "post" else "two columns would write the same file"))
        images = [base / p for p in split(row.get("images"))]
        for p in images:
            if not p.resolve().is_relative_to(base.resolve()):  # a week file that others fill in must not fetch any file of this machine
                problems.append(f"{sid}: image lies outside the folder of the CSV: {p.name}")
            elif p.suffix.lower() not in PICTURES or p.resolve().suffix.lower() not in PICTURES:
                problems.append(f"{sid}: not a picture, video or PDF: {p.name}")
            elif not p.is_file():
                problems.append(f"{sid}: image not found: {p.name}")
        alts = split(row.get("alt"))
        if len(alts) != len(images):
            problems.append(f"{sid}: {len(images)} images but {len(alts)} alt lines")
        ready.append({"when": when, "sid": sid, "poster": row["poster"].strip(), "texts": texts,
                      "images": images, "alts": alts, "link": (row.get("link") or "").strip(),
                      "first_comment": (row.get("first_comment") or "").strip()})
    ready.sort(key=lambda r: (r["when"], r["sid"]))
    seen = {}
    for item in ready:  # two rows with one folder name: the second would push the first out
        seen.setdefault(str(folder(item)).lower(), []).append(item["sid"])
    problems += [f"{sids[0]}: {len(sids)} approved rows with the same slot_id, time and poster" for sids in seen.values() if len(sids) > 1]
    return ready, skipped, problems


def folder(item):
    w = item["when"]
    return pathlib.Path(f"{w:%Y-%m-%d}-{w:%a}") / f"{w:%H%M}-{safe(item['poster'])}-{safe(item['sid'])}"


def build(ready, out):
    made, stamp = [], f"{dt.datetime.now():%Y%m%d-%H%M%S}"
    for item in ready:
        d = out / folder(item)
        if d.exists():  # never deleted: an earlier kit may hold notes or changed pictures
            old = out / f"replaced-{stamp}" / folder(item)
            old.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(d), str(old))
            print(f"  moved the earlier {folder(item)} to {old.parent.parent.name}/")
        d.mkdir(parents=True)
        for platform, text in sorted(item["texts"].items()):
            (d / f"{safe(platform)}.txt").write_text(text + "\n", encoding="utf-8")
        n = len(item["images"])
        for i, src in enumerate(item["images"], 1):
            shutil.copyfile(src, d / f"{safe(item['sid'])} {i} of {n}{src.suffix.lower()}")
        lines = [f"Post at: {item['when']:%Y-%m-%d %H:%M}", f"Poster: {item['poster']}",
                 f"Platforms: {', '.join(sorted(item['texts']))}"]
        if item["link"]:
            lines.append(f"Link: {item['link']}")
        if item["first_comment"]:
            lines.append(f"First comment: {item['first_comment']}")
        for i, a in enumerate(item["alts"], 1):
            lines.append(f"Alt text {i} of {n}: {a}")
        (d / "post.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        made.append(d)
    return made


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--out", default="kit")
    ap.add_argument("--plan", action="store_true", help="print the posting order only")
    a = ap.parse_args(argv)
    src = pathlib.Path(a.csv)
    ready, skipped, problems = plan(load(src), src.parent)
    for item in ready:
        print(clean(f"{item['when']:%a %Y-%m-%d %H:%M}  {item['sid']}  {item['poster']}  {', '.join(sorted(item['texts']))}"))
    for s in skipped:
        print(clean(f"SKIPPED {s}"))
    for p in problems:
        print(clean(f"PROBLEM {p}"))
    if problems:
        return 1
    if not ready:
        print("nothing to build: no row with the status approved")
        return 1
    if not a.plan:
        made = build(ready, pathlib.Path(a.out))
        print(f"{len(made)} slot folders written to {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
