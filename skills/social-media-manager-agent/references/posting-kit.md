# The posting kit

The person who posts should never hunt for copy, images or the right order. Once a week's rows pass review, turn them
into one folder per slot, sorted by posting time, with everything that slot needs inside.

## Before you build

- Every row in the week is `approved`. Rows in any other state are left out and listed, so nobody posts a draft.
- Every row has final text for each platform it goes to, the images it needs and one alt text line per image.
- The tracking tags passed `scripts/utm_check.py`.

## The input

A CSV exported from the team's tracker with these columns:

| Column | What goes in it |
|---|---|
| `slot_id` | the row's id, for example `W2-TUE-AM` |
| `date`, `time` | when it goes out, `YYYY-MM-DD` and `HH:MM` |
| `poster` | who posts it (the company page, a named leader) |
| `status` | only `approved` rows go into the kit |
| `text_<platform>` | one column per platform: `text_linkedin`, `text_x`, `text_instagram` and so on |
| `images` | image paths relative to the CSV, separated by `;`. Pictures, videos and PDFs in the folder of the CSV or below it, nothing else |
| `alt` | one alt line per image, in the same order, separated by `;` |
| `link`, `first_comment` | optional |

## Build it

```
python3 scripts/post_kit.py week.csv --plan        # print the order, write nothing
python3 scripts/post_kit.py week.csv --out kit/    # write the folders
```

Each slot becomes `kit/<date>-<Day>/<HHMM>-<poster>-<slot_id>/` with:

- `<platform>.txt` for each platform, ready to paste
- the images renamed `<slot_id> 1 of 3.png` and so on, so the sequence reads clearly on a phone
- `post.txt` with the time, the poster, the link, the first comment and every alt text line

The script exits 1 and writes nothing when an approved row has no text, an image is missing or the alt lines do not
match the images. Fix the row in the tracker and run it again.

## Rules

- The kit is rebuilt from the tracker, never edited by hand. A fix goes in the tracker first.
- Carousels for platforms that take single images need the slides as separate images. Ask Brand Designer Agent for
  them before the build.
- Re-run the build after any late change. A slot folder is replaced, not merged.
- The script only prepares files. A person posts.
