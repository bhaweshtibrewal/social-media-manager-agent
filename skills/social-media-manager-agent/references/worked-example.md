# Worked example: what to stop after two months

Invented founder and numbers. Mira posts three times a week on LinkedIn and X, 24 posts on each from 4 January to 27 February. Her one
number is replies from people who run a grooming shop. The log is `examples/results.csv`.

```text
$ python3 series_check.py results.csv
platform   series           posts  median  average  verdict
linkedin   A customer asked     8    10.5     10.8  KEEP (others on linkedin: 4.5)
linkedin   What we fixed        8     6.5      6.5  KEEP (others on linkedin: 8.5)
linkedin   One opinion          8       2      9.4  DROP (under 0.5 x the others two months running (8.5). One post of 61 hides it: write more about that subject, not more of this series)
x          A customer asked     8     4.5      4.5  KEEP (others on x: 2)
x          What we fixed        8       4      3.8  KEEP (others on x: 3)
x          Quote card           7       1      0.7  DROP (under 0.5 x the others two months running (4))
1 post(s) without a result yet, left out
```

What she would have done by eye: keep "One opinion", because the 61-reply post is the one she remembers and its average (9.4) beats "What
we fixed" (6.5). The median says 2. The 61 replies were about deposits. So:

- "One opinion" stops. Deposits come back twice as "A customer asked".
- "Quote card" on X stops. It took her 20 minutes each and brought 5 replies in seven posts.
- Both free slots go to "A customer asked", the best median on both platforms.

# A small team's week and monthly read

Invented company, invented numbers. Company A makes a budgeting app. Channels: LinkedIn page and X. One person posts.

### Plan

| Date | Channel | Series | One point | Link |
|---|---|---|---|---|
| Mon | LinkedIn | How it works | splitting a shared bill in two taps | feature page |
| Tue | X | Changelog | recurring expenses shipped | changelog |
| Thu | LinkedIn | From the blog | three budgeting mistakes | article |

### Review

The Tuesday draft fails two lines: the image has no alt text (accessibility) and the X thread's second post is 297
characters (counted). Returned once. Passes on the second round.

### Ready rows check

```
python3 scripts/utm_check.py ready.csv --sources linkedin,x --medium social
R-03: utm_source='Twitter' is not lower case | https://www.company-a.example/changelog?utm_source=Twitter&utm_medium=social&utm_campaign=changelog
R-03: utm_source='Twitter' not on the allowlist (linkedin, x) | ...
3 rows, 3 links, 2 problems
```

Fixed to `utm_source=x` before the row goes to the poster.

### Monthly read (quarter view first)

| Platform | Quarter to date: visits | Last month | This month | Change |
|---|---|---|---|---|
| LinkedIn | 1,900 | 600 | 700 | up 100 |
| X | 800 | 300 | 220 | down 80 |

Visibility first: LinkedIn impressions up from 18,000 to 21,000. X impressions down from 9,000 to 6,500.
Needle movers: the "How it works" series drove 410 of LinkedIn's 700 visits.
Why X fell (80 visits): two planned posts were skipped in week 3 (planned 16, posted 14), about 30 visits at the
usual 15 a post. The thread format we dropped had brought about 45 visits a month. Together about 75 of the 80.
Keep: How it works. Stop: nothing. Try: bring back one thread a week on X.

### Hand-back

The plan, review notes, the fixed ready rows and the read. Visits come from the site's analytics via
`data-analyst-agent`.
