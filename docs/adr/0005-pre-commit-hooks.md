---
status: accepted
date: 2026-12-22
decision-makers: Manan
---

# Manage all git hooks with pre-commit, running Ruff from `uv.lock` as a local hook

## Context and Problem Statement

Phase 1 adds pre-commit to run fast checks (Ruff, file hygiene) before every commit. Two things get in the way:

1. Phase 0 set `git config core.hooksPath .githooks` for a custom hook (`.githooks/pre-commit`) that blocks
   commits while `docs/setup.md` has unsorted Inbox notes. `pre-commit install` refuses to run while
   `core.hooksPath` is set ("Cowardly refusing to install hooks with `core.hooksPath` set."). Git uses one hooks folder.
2. The standard `ruff-pre-commit` hook installs its own copy of Ruff, separate from the version in `uv.lock`
   that `just check` and CI use. `pre-commit autoupdate` moves it to the newest release, so the two copies can drift
   and disagree about the same code (the same failure mode as torch CPU vs CUDA in ADR-0004).

How should the existing hook and Ruff be wired into pre-commit?

## Decision Drivers

* One place that defines every hook.
* Keep the Phase 0 Inbox check working exactly as before.
* One Ruff version everywhere: pre-commit, `just`, CI.
* Use pre-commit's standard install flow (`pre-commit install`).

## Considered Options

**A. Existing Inbox hook**
* A1. Move it into `.pre-commit-config.yaml` as a `local` hook; unset `core.hooksPath`
* A2. Keep `.githooks/` and call `pre-commit run` from the custom hook
* A3. Drop the Inbox check

**B. Ruff**
* B1. Official `ruff-pre-commit` remote hook, pinned by `rev`
* B2. `local` hook running `uv run ruff …` (the version from `uv.lock`)

## Decision Outcome

We chose **A1** and **B2**.

* A1, because all hooks then live in one file, pre-commit reports them together, and the standard install works.
  The script moved unchanged from `.githooks/pre-commit` to `scripts/check-setup-inbox.sh`, and runs on every
  commit (`always_run: true`, `pass_filenames: false`), as before.
* B2, because Ruff then has a single source of truth (`uv.lock`), so a commit that passes pre-commit also
  passes Ruff in `just check` and CI.

We rejected A2 (non-standard, `pre-commit install` still refuses, and hooks are wired up by hand), A3 (loses a
working Phase 0 workflow), and B1 (a second Ruff version that `autoupdate` would pull ahead of `uv.lock`).

Generic hygiene hooks (`pre-commit-hooks` v6.0.0: trailing-whitespace, end-of-file-fixer, check-yaml,
check-toml, check-added-large-files, check-merge-conflict) stay as a normal remote repo, because they don't
overlap with anything in `uv.lock`. mypy stays out of pre-commit: it needs the full environment and is slower,
so it runs in `just check` and CI.

### Consequences

* Good, because there's one hooks file and one Ruff version, and the Inbox check is unchanged in behaviour.
* Good, because local hooks are tried in a throwaway clone first: the Inbox hook blocked a commit with a note in the Inbox.
* Bad, because the Ruff hooks need the project environment (`just sync`); on a fresh clone without it,
  `uv run` creates one on the fly (slower first commit).
* Bad, because `pre-commit autoupdate` now only updates `pre-commit-hooks`. Ruff upgrades go through `uv lock --upgrade-package ruff`.
* Neutral, because `language: unsupported` (pre-commit ≥ 4.4, formerly `system`) means pre-commit doesn't manage the tool's
  install; uv does. `minimum_pre_commit_version: "4.4.0"` makes older pre-commit fail with a clear message.
* Neutral, because hooks can still be skipped with `git commit --no-verify`, which is why CI (Step 7) runs the same checks.

### Confirmation

* `git config --get core.hooksPath` prints nothing; `.git/hooks/pre-commit` is pre-commit's script.
* `pre-commit run --all-files` passes; a staged Inbox note blocks the commit.
* The Ruff version in pre-commit output equals the one in `uv.lock` (both come from `uv run`).

## More Information

* pre-commit docs: https://pre-commit.com/ · pre-commit-hooks releases: https://github.com/pre-commit/pre-commit-hooks/releases
* Revisit B if the uv.lock-coupled hook becomes a hassle (e.g. many contributors without uv).
