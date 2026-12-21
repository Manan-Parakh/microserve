---
status: accepted
date: 2026-12-21
decision-makers: Manan
---

# Use `just` as the local task runner

## Context and Problem Statement

Checking the code takes several commands (`ruff check`, `ruff format --check`, `mypy`, `pytest`), and
setting up the environment needs a specific `uv sync` command (ADR-0004). We want one short, memorable
command for each common task, and above all one `check` command that runs everything in under a minute.
What should hold these commands?

## Decision Drivers

* Readable by a beginner: no hidden syntax traps.
* Self-documenting: easy to see which tasks exist.
* Easy to install without `sudo` or touching system Python.
* CI should not *depend* on it (CI calls `uv run …` directly, so it stays explicit).

## Considered Options

* `just` (a `justfile`)
* `make` (a `Makefile`)
* Plain shell scripts (`scripts/*.sh`)

## Decision Outcome

We chose option "`just`", because it was built for running project commands (not compiling C),
its syntax is plain, `just` with no arguments lists every recipe, and it installs as a user tool with
`uv tool install rust-just`.

We rejected "`make`", because of its build-system quirks: recipe lines must start with a tab, and
tasks need `.PHONY` to avoid clashing with files of the same name. We rejected "plain shell scripts",
because there's no single list of tasks, and sharing steps means sourcing files or duplicating them.

### Consequences

* Good, because `just check` is the single local quality gate, and its recipes mirror CI's steps.
* Good, because `just sync` hides the extra-specific sync command, so nobody needs to remember `--extra cu132`.
* Bad, because it's one more tool to install on a new machine (documented in `docs/setup.md`).
* Neutral, because CI doesn't use `just`, so the `justfile` and the CI steps must be kept in sync by hand.

### Confirmation

* A `justfile` at the repo root with recipes `sync`, `lint`, `fmt`, `type`, `test`, `check`; the default recipe lists them.
* `time just check` runs in under one minute.

## Pros and Cons of the Options

### `just`

* Good, because the syntax is simple and spaces work.
* Good, because `just --list` (the default) documents every task.
* Good, because errors are clear, and recipes can take arguments.
* Bad, because it's an extra install, not available on a fresh machine.

### `make`

* Good, because it's already installed on every Linux machine.
* Bad, because recipe lines must start with a tab (spaces give "missing separator"), and tasks need `.PHONY`.
* Bad, because it has no built-in way to list tasks.

### Plain shell scripts

* Good, because there's nothing to install, and it's just bash.
* Bad, because tasks are scattered across files, there's no overview, and steps are awkward to share.

## More Information

* https://just.systems/man/en/ · Installed via `uv tool install rust-just` (PyPI package that ships the `just` binary).
