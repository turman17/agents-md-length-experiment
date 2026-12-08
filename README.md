# agents-md-length-experiment

Does a longer `AGENTS.md` help a coding agent, or hurt it? Same 12 key rules, delivered in rules
files of 0, 12, 40 and ~200 lines, with the key rules scattered in the middle, grouped at the top,
or grouped at the end. Hidden tests check every key rule separately.

Follow-up to [A 12-Line Conventions File Fixed Every Claude Coding Failure in My Experiment](https://hackernoon.com/a-12-line-conventions-file-fixed-every-claude-coding-failure-in-my-experiment)
(harness ideas copied from `fillna-prompt-experiment`).

## What's here

| Path | What |
|---|---|
| `codebase/` | `invoicely`, a tiny invoicing package with conventions a model can't guess (money in cents, own errors, clock, id, event, store and auth helpers) |
| `build_rules.py` | builds every rules file from one bank of lines; `rules/*.md` is its output |
| `hidden_tests/` | pytest tests the agent never sees. `test_core_*` = the task works, `test_rNN_*` = key rule NN |
| `reference/` | a reference solution; passes all 34 hidden tests |
| `run.py` | runs the trials and scores them (hidden tests + static checks per rule) -> `results.json` |
| `report.py` | builds `RESULTS.md` from `results.json` |
| `runs/<model>/<cond>__<task>__<rep>.json` | raw data per run: prompt, every file the agent changed, the full CLI JSON (tokens, cost, turns) |
| `runs/calls.txt`, `runs/log.txt` | call counter and run log |

## Conditions

| Name | AGENTS.md |
|---|---|
| `L0` | none |
| `L12` | title + the 12 key rules |
| `L40` | 40 lines: key rules scattered among filler rules under headings |
| `L200_mid` | 200 lines: key rules scattered under topical headings (lines 51-106) |
| `L200_top` | same filler, key rules grouped in a "Key rules" section at the top |
| `L200_end` | same filler, key rules grouped in a "Key rules" section at the end |

Filler rules are plausible for a real billing repo (git, PRs, deploys, security, UI...) and never
contradict a key rule. Tasks: `delete_invoice`, `record_payment`, `apply_discount` (see `run.py`).

## How a trial runs

1. Fresh temp dir: copy of `codebase/` + `rules/<cond>.md` saved as `AGENTS.md`.
2. `claude -p --model <sonnet|haiku>` in that dir, tools limited to `Read,Glob,Grep,Edit,Write`,
   `--permission-mode acceptEdits`, a one-line custom system prompt, `--setting-sources project`,
   `--strict-mcp-config` with no servers, `--disable-slash-commands`, `--no-session-persistence`,
   `--max-budget-usd 1`. Claude Code (2.1.302) loads `AGENTS.md` on its own; a sanity check confirmed
   it does, and that the user-level `~/.claude/CLAUDE.md` is not loaded with these flags.
3. Every changed file is saved; scoring rebuilds a clean tree, runs the hidden tests for that task
   and static checks (float/Decimal, builtin exceptions, `datetime.now`, `store._rows`, attribute
   assignment, third-party imports, `apply_rate`).

A rule counts as followed when all its hidden tests pass (skips ignored) and its static check is clean.

## Rerun

```bash
python3 -m venv .venv && .venv/bin/pip install pytest
.venv/bin/python build_rules.py
.venv/bin/python run.py --reps 2      # skips runs already in runs/; lifetime cap MAX_CALLS
.venv/bin/python run.py --eval-only   # re-score saved runs, no API calls
.venv/bin/python report.py            # RESULTS.md
```

## What could still leak in

`--setting-sources project` skips user and local settings, so user hooks, plugins and
`~/.claude/CLAUDE.md` are off. Managed (admin) settings, if any, would still apply. Auth uses the
logged-in Claude Code account. The custom system prompt replaces Claude Code's default one, so
this measures the model + AGENTS.md, not the full default agent prompt.

## Other files

- `charts.py <dir>` draws the article's SVG charts and cover from `results.json`.
- `AGENTS.template.md` is the template AGENTS.md from the article.
