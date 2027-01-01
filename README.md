<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Social Media Manager Agent: Know what to post next and what to stop, from the posts you already made. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Social Media Manager: a posting plan that learns from your own posts

AI agent skill for Claude, ChatGPT and Gemini. Works in Claude Code, Codex, Cursor and GitHub Copilot too.

<h3>Know what to post next and what to stop, from the posts you already made.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.7.0" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/social-media-manager-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of post_memory.py: the next three posts with the reason for each, three subjects that rest and a customer who still waits for an answer." width="100%"></picture></p>

</div>

**Social Media Manager Agent** is a free, open-source AI agent skill. It plans a company's own social channels, writes the posts from what you shipped and what customers asked, checks every fact, drafts replies and says which series to stop; it never posts. It works in any agent that loads the open Agent Skills format: Claude Code and the Claude apps, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>You told this story already</h3>

<img align="right" src="assets/row-1.svg" alt="You told this story already: a captured run" width="470">

A draft that repeats an earlier first line is named with the date and the platform.

<br clear="all">

<h3>What to stop</h3>

<img align="right" src="assets/row-2.svg" alt="What to stop: quoted from the worked example" width="470">

Once a month it reads your log. One lucky post does not save a series that nobody answers.

<br clear="all">

<h3>Links checked before they go out</h3>

<img align="right" src="assets/row-3.svg" alt="Links checked before they go out: a captured run" width="470">

Every tracking tag is checked against the names you agreed on.

<br clear="all">

<h3>The week in posting order</h3>

<img align="right" src="assets/row-4.svg" alt="The week in posting order: a captured run" width="470">

Each approved post gets a folder named by day, time and poster. Anything not approved is left out by name.

<br clear="all">

<h3>No image without alt text</h3>

<img align="right" src="assets/row-5.svg" alt="No image without alt text: a captured run" width="470">

A carousel with a missing description is stopped before it reaches the person who posts.

<br clear="all">

**What it won't do:** turning one article or brief into a version for every platform (use the [Social Content Creator Agent](https://github.com/bhaweshtibrewal/social-content-creator-agent)) or running a community (use the [Community Manager Agent](https://github.com/bhaweshtibrewal/community-manager-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

It plans, writes and checks a company's own posts. A person posts.

It starts with `references/founder-week.md` (one paste, three drafts), `post_memory.py` (what comes next, what was said) and
`series_check.py` (what to stop). Then:

1. **Content calendar.** Series, a weekly plan table and two days of ready rows ahead.
2. **Post briefs.** One point, sourced facts, audience, call to action and visual.
3. **Draft review.** Truth, shape, platform limits checked today, accessibility (alt text, captions, CamelCase
   hashtags) and brand.
4. **Tracking tag check.** `utm_check.py` checks every link in the ready rows against the agreed tags and source
   allowlist.
5. **Replies.** Drafted within a day, with anything sensitive flagged for a person.
6. **Crisis playbook.** Pause, flag, one holding reply and no deletion without the owner.
7. **Monthly read.** Quarter first, then month on month per platform, with a numeric why for every fall.
8. **Posting kit.** `post_kit.py` turns a week of approved rows into one folder per slot, sorted by posting time, with the copy per platform, numbered images and alt text.

<h3>Three posts from what you did this week</h3>

Paste what you shipped, three customer messages and one decision. It writes three posts and lists every number with its source.

<h3>In week six it still knows what you said</h3>

It reads your log and what you have not used yet and picks the next three. A captured run on `examples/posts.csv` (invented):

```text
$ python3 post_memory.py posts.csv --open open.csv --today 2027-03-01
NEXT 3
  1. question: deposits (3 people asked, earned 8.7 x your usual post (1 post))
     "How much deposit can I ask without losing people?"
     last on 2027-02-05: "I would take a deposit from every new client.". Come from another side.
  2. decision: sundays (new subject)
     "I switched off support on Sundays and wrote it on the site"
  3. fix: waiting list (new subject)
     "A cancelled slot is offered to the next dog on the list by itself"
WAIT  export: said 7 days ago (earned 1.0 x your usual post (2 posts))
WAIT  no-shows: said 19 days ago (earned 1.4 x your usual post (6 posts))
WAIT  reminders: said 35 days ago (earned 0.8 x your usual post (4 posts))
ANSWER THEM IN PERSON  "Do I need a paper that says I can cut near the eyes?" waits since 21 days
Read: 48 posts, 1 without a result.
```

It also names a draft that repeats an earlier first line, in any language. It does not see the same idea in other words. The limits
are rules of thumb.

<h3>What to stop</h3>

Once a month it reads your log and says what to stop. A captured run on `examples/results.csv` (invented):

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

"One opinion" has the second best average on LinkedIn. One post did that. The other seven brought 1 to 3 replies.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/social-media-manager-agent
cd social-media-manager-agent/examples
python3 ../skills/social-media-manager-agent/scripts/post_memory.py posts.csv --open open.csv --today 2027-03-01
python3 ../skills/social-media-manager-agent/scripts/post_memory.py posts.csv --drafts drafts.txt --today 2027-03-01 | grep -A1 'draft 2'
python3 ../skills/social-media-manager-agent/scripts/utm_check.py before/ready.csv | cut -d'|' -f1
python3 ../skills/social-media-manager-agent/scripts/utm_check.py after/ready.csv
python3 ../skills/social-media-manager-agent/scripts/post_kit.py week.csv --out kit | tail -2 && ls -d kit/*/*
python3 ../skills/social-media-manager-agent/scripts/post_kit.py carousel/week.csv --plan | grep PROBLEM
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/social-media-manager-agent
```

It works as a Claude skill and a Claude Code plugin. The routes for ChatGPT, Gemini, Codex, Cursor, GitHub Copilot
and local agents are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any MCP client (Claude Code, Claude Desktop, Cursor, Codex,
Gemini CLI and more) with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
claude mcp add social-media-manager -- npx -y bhaweshtibrewal-crew --only social-media-manager-agent
# the whole crew
claude mcp add crew -- npx -y bhaweshtibrewal-crew
```

Setup lines for other clients are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

On first use in a project the skill sets itself up. It reads `.crew/profile.md` (shared by every crew member) and
`.crew/social-media-manager-agent.md`, or detects what it can from your project and asks at most 3 short questions with suggested
defaults. It finds your channels, tracker and tagging habits, then asks which tracking tags every link must carry. Skip any question, or say "reconfigure" later. No secrets are stored, only environment
variable names.

## How it works

1. The skill is one folder: `skills/social-media-manager-agent/SKILL.md` plus 8 reference files and 4 standard-library scripts that load only when a step needs them.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is Markdown plus four standard-library Python scripts (`post_memory.py`, `series_check.py`, `utm_check.py`, `post_kit.py`) that run only when you call them. No account.

## Rules it follows

From `SKILL.md`, word for word:

- Never invent facts, numbers, quotes or customers. A gap is marked and asked, never filled.
- Nobody is named or recognisable without their yes.
- Never post, schedule, like, follow or message from any account.
- Every image has alt text and every video has captions.
- On a bad day pause and flag first. Never delete a post or reply without the owner's yes.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "Plan next week's posts for our LinkedIn page, X and Instagram."
- "Here is what I shipped this week and three customer messages. Write my posts."
- "Which of my post series should I stop?"
- "Review this draft before it goes out."
- "We launch on Tuesday. What changes on social?"
- "Draft replies to the comments on yesterday's post."
- "How did our channels do this month?"
- "A post is getting angry replies. What do we do?"

## Example prompts

```text
Plan next week's posts for our LinkedIn page and X. We ship a new export feature on Wednesday. Facts are in CHANGELOG.md.

Review this LinkedIn draft against our voice guide in brand/voice.md and give me the fixes.

We launch publicly on Monday. List everything on our social profiles that will be wrong after launch.

Run scripts/utm_check.py on this week's ready rows with sources linkedin and x, then fix any row that fails.

A post about our outage is getting angry replies. Walk the crisis playbook and draft one holding reply for me to approve.

Build the posting kit from week.csv so the poster has one folder per slot in order.
```

</details>

<details>
<summary><b>Use it with Claude, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents</b></summary>

## Use it with

Social Media Manager Agent is one folder in the open Agent Skills format (`skills/social-media-manager-agent/SKILL.md`), so any agent that loads that format can use it as a skill. The routes below follow each tool's own docs. This repo's CI checks the format with the Agent Skills validator.

| Where | How to add it | Docs |
|---|---|---|
| Claude Code | Run `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install social-media-manager-agent@bhaweshtibrewal` or copy `skills/social-media-manager-agent/` into `~/.claude/skills/` | [Skills](https://code.claude.com/docs/en/skills) |
| Claude apps (web, desktop, mobile) | Zip `skills/social-media-manager-agent/` and upload it as a skill, with code execution on | [Using skills](https://support.claude.com/en/articles/12512180-using-skills-in-claude) |
| Claude API | Upload the folder with the Skills API (`/v1/skills`) | [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| ChatGPT (Business, Enterprise, Healthcare and Edu) | Skills, then Add, then Upload from your computer | [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) |
| ChatGPT (other plans) | Add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file | n/a |
| Gemini app (web, Mac, mobile; 18 or over) | Upload `SKILL.md`, the folder or a `.zip` of it on the Skills page | [Skills for Gemini Apps](https://support.google.com/gemini/answer/17094296) |
| Codex (CLI, IDE extension, app) | Copy the folder into `.agents/skills/` in the repo or `~/.agents/skills/` | [Codex skills](https://learn.chatgpt.com/docs/build-skills) |
| Antigravity and Gemini CLI | Copy the folder into `.agents/skills/` in the workspace or `~/.agents/skills/` | [Antigravity skills](https://antigravity.google/docs/skills), [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) |
| Cursor (now Grok Build) | Copy the folder into `.agents/skills/` or `~/.cursor/skills/` | [Skills](https://docs.grok.com/build/agents-window/skills) |
| GitHub Copilot (VS Code, CLI, cloud agent, JetBrains) | Copy the folder into `.github/skills/`, `.agents/skills/` or `~/.copilot/skills/` | [About agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) |
| Windsurf (now Devin Desktop) | Copy the folder into `.agents/skills/` or `~/.agents/skills/` | [Skills](https://docs.devin.ai/desktop/cascade/skills) |
| OpenCode, goose and other local agents | Copy the folder into `.agents/skills/` or `~/.agents/skills/`; on a local model run `ollama launch opencode` | [OpenCode skills](https://opencode.ai/docs/skills/), [goose skills](https://goose-docs.ai/docs/guides/context-engineering/using-skills), [Ollama](https://docs.ollama.com/integrations) |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions | [AGENTS.md](https://agents.md) |

One copy into the shared `.agents/skills/` folder serves Codex, Antigravity, Gemini CLI, GitHub Copilot, Devin Desktop, OpenCode and goose:

```bash
git clone https://github.com/bhaweshtibrewal/social-media-manager-agent
mkdir -p ~/.agents/skills && cp -R social-media-manager-agent/skills/social-media-manager-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. The Gemini app and the Claude API give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Social Media Manager Agent?

Social Media Manager Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It plans a company's own social channels, writes the posts from what you shipped and what customers asked, checks every fact, drafts replies and says which series to stop; it never posts.

### Is Social Media Manager Agent a Claude skill?

Yes. Social Media Manager Agent is a Claude skill in the open Agent Skills format: Claude Code, the Claude apps and the Claude API all load `SKILL.md` folders. It also installs as a Claude Code plugin from the crew marketplace.

### Does Social Media Manager Agent work with ChatGPT and Gemini?

Yes. ChatGPT Business, Enterprise, Healthcare and Edu workspaces can upload it as a skill. The Gemini app (web, Mac and mobile, signed in, 18 or over) takes a `SKILL.md`, folder or `.zip` upload. On other ChatGPT plans, add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file. Every route is under [Use it with](#use-it-with).

### Does Social Media Manager Agent work with Codex, Cursor, GitHub Copilot or Gemini CLI?

Yes. Each of them loads Agent Skills folders, per its own docs. Copy `skills/social-media-manager-agent/` into `.agents/skills/` in your project, or into `~/.agents/skills/` for every project. Cursor is now called Grok Build, and Gemini CLI is being replaced by Antigravity, which reads the same folder. Any other coding agent can follow `AGENTS.md`.

### Can Social Media Manager Agent run with a local model?

Yes, through a local agent that loads skills, such as OpenCode or goose. Copy the folder into `~/.agents/skills/`, then start the agent on a local model, for example with `ollama launch opencode`.

### How is Social Media Manager Agent installed?

Run `npx skills add bhaweshtibrewal/social-media-manager-agent`. The other routes are under [Install](#install): the Claude Code plugin marketplace, a manual copy or `AGENTS.md`.

### Is Social Media Manager Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install social-media-manager-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/social-media-manager-agent
/plugin install social-media-manager-agent@social-media-manager-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/social-media-manager-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/social-media-manager-agent
cp -R social-media-manager-agent/skills/social-media-manager-agent ~/.claude/skills/
```

For one project only, copy into `<project>/.claude/skills/` instead.

### 5. Codex, Gemini CLI, Cursor, Copilot and other agents

Copy `skills/social-media-manager-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The route for each
tool is under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/social-media-manager-agent/SKILL.md          the workflow (Agent Skills format)
skills/social-media-manager-agent/references/   playbooks, templates and checklists the skill loads on demand
skills/social-media-manager-agent/scripts/          standard-library helper scripts
tests/                            tests for the scripts (python3 -I tests/run_all.py)
AGENTS.md                         the same workflow for other agents
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic turns off checks that only apply to video-study repos
gitleaks detect --source .
pip install skills-ref && agentskills validate skills/social-media-manager-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/social-media-manager-agent/issues/new?template=agent-got-it-wrong.yml&agent=Social%20Media%20Manager%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/social-media-manager-agent/edit/main/skills/social-media-manager-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

**Made better by:**

- [4onv](https://github.com/4onv): The link check reports a tracking tag that is cut short by a space ([pull request 1](https://github.com/bhaweshtibrewal/social-media-manager-agent/pull/1))

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Social Media Manager Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
