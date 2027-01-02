# Changelog

All notable changes to Social Media Manager Agent are listed here. Versions follow semantic versioning.

## v0.7.3

- Fixed: a saved answer from `.crew/` won over an option that you typed in its short form. Typing the start of an option now counts the same as typing it in full.

## v0.7.2

- `utm_check.py` now checks a second link that follows the first with only a `;`, a comma or a `|` between them. Before, it was read as part of the last tag and an untagged link passed.
- `post_kit.py` stops when a text was cut at a comma because the cell has no quotes. Before, the kit held half of the post.
- `post_kit.py` stops when a row has alt text and no picture, as its notes say. Before, the post went into the kit without the picture.
- `post_memory.py` and `series_check.py` no longer read a result of 1,234 without quotes as 1. The row is named.
- `series_check.py` reads the same `posts.csv` as `post_memory.py`, also when a spreadsheet saved it with semicolons or tabs.

## v0.7.1

- The public text no longer names specific AI tools: it says any AI assistant or agent.

## v0.7.0

- The link check reports a tracking tag that is cut short by a space. Thanks to 4onv, pull request 1.
- Fixed: a caption on a new line after the link is no longer reported as a space in the tag.
- Fixed: `utm_check.py` took seconds on a very long cell. It is quick now.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.6.2

- The page has a new title: "Social Media Manager: a posting plan that learns from your own posts". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.6.1

- Fixed: the column `images` could name any file on the disk, and `post_kit.py` copied it into the kit that people post from. Only pictures, videos and PDFs in the folder of the CSV or below it are taken now. If others fill in your week file, look through kits that an older version built. Pictures in a folder beside the CSV have to move below it.
- Fixed: a column `text_post` was lost without a word, because the kit writes its own `post.txt`. So was one of two columns that give the same file name. Both are a PROBLEM now and nothing is built.
- Fixed: one broken address stopped `utm_check.py` with a crash and the other rows were not checked. It is reported as "not a valid address" now.
- Fixed: text from the week file and from links could carry codes that change your terminal. They are left out now.

## v0.6.0

- New: `scripts/post_memory.py`. It reads your posts and your unused material, picks the next three, names the subjects that rest and the
  customer questions that wait. It also finds a draft that repeats an earlier first line.
- Fixed: `post_kit.py` said "2 slot folders written" when two approved rows had the same slot, time and poster. The first post was
  lost. It stops now and names the slot.
- Fixed: `post_kit.py` deleted a slot folder that was there from an earlier run. It moves it to a dated folder now.
- Fixed: `utm_check.py` said "0 problems" for a file without rows. It says that nothing was checked and exits with 2.
- `SKILL.md`: the calendar and the brief for a team are references only.

## v0.5.0

- It now writes the posts. New `references/founder-week.md`: a 30-minute week that turns shipped work, customer messages and one decision into three posts, with three full invented drafts and the numbers each one rests on.
- New `scripts/series_check.py`: reads your own post log and says which series to keep, drop or not judge yet. It uses medians and names a series that one lucky post makes look good.
- `SKILL.md` is shorter and starts from one paste. The brief, the calendar and the hand-over to a writer are optional. So is setup.
- The worked example opens with two months of one founder's log.

## v0.4.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `social-media-manager-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
