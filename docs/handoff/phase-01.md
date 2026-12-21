# MicroServe v2 · Phase 1 handoff for Claude Code

> **For Manan.** Put this file in the repo at `docs/handoff/phase-01.md`. Open Claude Code inside the repo with `cd ~/microserve && claude`, then send this as your first message:
>
> *"Read docs/handoff/phase-01.md in full. Follow the working agreement exactly. Start with Step 0."*
>
> Optional but recommended: stop Claude Code from running shell commands at all. Create `.claude/settings.local.json` with
> `{ "permissions": { "deny": ["Bash"] } }`
> and keep that file out of git. Claude Code can still read and search files. Only you run commands.

---

## 1. Context (Claude Code: read this first)

MicroServe is an LLM inference server that Manan is building from scratch over about 25 weeks, phase by phase, with no black boxes. The full roadmap is in the claude.ai Project ("MicroServe v2 Detailed Roadmap"). This file covers **Phase 1 · Project skeleton and tooling** only.

- **Machine:** Windows 11 + WSL2 Ubuntu. RTX 5070 Laptop (8 GB, Blackwell, compute capability 12.0). The repo lives at `~/microserve` inside WSL, never on `/mnt/c`.
- **Phase 0 is done:** uv-managed project, Python 3.12, PyTorch from the CUDA wheel index, `scripts/hello_gpu.py`, `docs/setup.md`.
- **Manan's level:** he has a broad, layman's understanding of Ruff, mypy, pytest, pre-commit, GitHub Actions, pydantic-settings and structlog, from reading their docs. He has not used any of them yet. Explain things at that level: concrete, short, no jargon left undefined.

**Phase 1 goal:** quality is enforced by machines, so bad code cannot reach `main`.

**Phase 1 is done when:**
1. A PR with a deliberate lint error and a deliberate type error is blocked by CI.
2. `main` is green.
3. `just check` runs everything locally in under a minute.

**Out of scope (guardrail):** no engine code. Start from a known Ruff rule set; don't spend time tuning individual rules.

---

## 2. Working agreement (non-negotiable)

1. **Manan runs every command.** Claude Code never runs shell commands, git, or installs. When a command is needed, give it in a code block with one line saying what it does and what output to expect. Then wait for Manan to paste the result.
2. **Claude Code drafts boilerplate files** (configs, CI, templates, docs). Before writing a file, say what it is for in two or three sentences. After writing it, walk through it **line by line**: what each line does and why it is there. Manan approves before moving on.
3. **Manan writes the small Python modules himself** (`config.py`, `logging.py` and their tests). Claude Code gives the spec and hints, then reviews what he writes. Claude Code gives a skeleton only if he asks.
4. **One step at a time.** Don't start the next step until the current one is verified and committed. Never batch several steps into one reply.
5. **Teach as you go.** End each step with a short "what you just learned" (2–4 bullets) and one quick question for Manan to answer.
6. **Don't guess versions.** For GitHub Action versions, pre-commit hook revisions, and uv/Ruff/mypy config syntax, check the current official docs (fetch them) instead of relying on memory. Say which page you checked.
7. **Every choice with a real alternative gets an ADR** (see Step 3). Present the options and a recommendation, and let Manan decide.
8. **Commits** follow Conventional Commits (`chore:`, `build:`, `ci:`, `docs:`, `feat:`, `test:`). Suggest the message; Manan commits.
9. If something unexpected shows up (an error, a surprising file, a conflict with Phase 0 setup), stop and explain before changing anything.

---

## 3. Steps

Each step lists what Claude Code drafts, what Manan runs, and how to check it worked.

### Step 0 · Check the starting state
- **Manan runs:** `cd ~/microserve && git status && git log --oneline | head`, `ls -la`, `cat pyproject.toml`, `cat .gitignore`, `uv --version`.
- **Claude Code reads** `pyproject.toml`, `docs/setup.md`, `scripts/hello_gpu.py` and summarises the current state in a few lines. Note in particular:
  - Which CUDA wheel index torch comes from (cu128 or newer is needed for Blackwell).
  - Whether the project is set up as an installable package, i.e. it has a `[build-system]` table. If not, flag it: with the `src` layout, tests cannot `import microserve` unless the project is a package.
- **Verify:** Phase 0's exit test still passes: `rm -rf .venv && uv sync && uv run python scripts/hello_gpu.py`.

### Step 1 · CLAUDE.md and folder layout
- **Claude Code drafts `CLAUDE.md`** at the repo root. It is a short version of section 2 (the working agreement) plus a one-paragraph project description, so every future Claude Code session follows the same rules.
- **Layout to create:**
  ```
  src/microserve/__init__.py
  src/microserve/engine/__init__.py
  src/microserve/server/__init__.py
  src/microserve/bench/__init__.py
  tests/
  docs/adr/  docs/design/  docs/journal/  docs/handoff/
  scripts/          (already exists)
  ```
- **Explain:** why the `src` layout. It stops tests from accidentally importing the source folder instead of the installed package.
- If Step 0 found no `[build-system]`, add one here (uv's own build backend, per the uv docs) so `microserve` installs into `.venv` in editable mode.
- **Manan runs:** `uv sync`, then `uv run python -c "import microserve; print(microserve.__file__)"`. The printed path should point into `src/`.
- **Commit:** `chore: add src layout and CLAUDE.md`

### Step 2 · Dev tools and their config in `pyproject.toml`
- **Manan runs:** `uv add --dev ruff mypy pytest`, then `uv add pydantic-settings structlog`.
- **Explain:** the difference between runtime dependencies and the dev group, and what changed in `uv.lock`.
- **Claude Code drafts these sections of `pyproject.toml`:**
  - `[tool.ruff]`: `line-length = 100`, `target-version = "py312"`.
  - `[tool.ruff.lint]`: `select = ["E", "F", "I", "B", "UP", "SIM", "RUF"]`. Check Ruff's docs for rules that conflict with the formatter.
  - `[tool.mypy]`: `strict = true`, `python_version = "3.12"`, `plugins = ["pydantic.mypy"]`, with `files` covering `src`, `tests`, `scripts`. Explain what `strict` switches on, flag by flag, briefly.
  - `[tool.pytest.ini_options]`: `testpaths = ["tests"]`, `addopts = "-ra --strict-markers"`.
- **Manan runs:** `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`. Fix whatever they report in Phase 0 files, e.g. `hello_gpu.py` will likely need type hints. Manan makes those fixes; Claude Code points them out.
- **Commit:** `build: add ruff, mypy and pytest configuration`

### Step 3 · ADRs
- **Claude Code drafts** `docs/adr/0000-template.md` in MADR format, explaining each section.
- **ADR-0001 · Ruff rule set.** The chosen set and why it isn't tuned further.
- **ADR-0002 · Task runner.** `just` vs Makefile vs plain scripts. Recommend `just`: simple syntax, no tab or `.PHONY` quirks. Manan decides.
- **ADR-0003 · How CI gets PyTorch.** This is the main trap in Phase 1. Today torch comes from the CUDA index, so a plain `uv sync` on a GitHub runner downloads gigabytes of CUDA libraries just to run lint. Options:
  - **(a) CPU and CUDA as uv extras.** Define `cpu` and `cu128` extras, mark them as conflicting, and send torch to the CPU index or the CUDA index depending on the extra (uv's "Using uv with PyTorch" guide shows this pattern; check it). Locally: `uv sync --extra cu128`. CI: `uv sync --locked --extra cpu`.
    - Downside: a plain `uv sync` with no extra removes torch, so the local sync command changes. `docs/setup.md`, the `just sync` recipe and the Phase 0 exit test must use the new command.
  - **(b) Put torch in a dependency group that CI skips for now.** Simpler today, but Phase 2's golden tests need CPU torch in CI, so this gets redone next week.

  Recommend (a). Manan decides. Claude Code then drafts the `pyproject.toml` change. Manan runs `uv lock`, then `uv sync --extra cu128`, and re-runs `hello_gpu.py` to confirm the GPU still works.
- **Commit:** `docs: add ADR template and ADRs 0001–0003` (plus `build:` for the torch change).

### Step 4 · `justfile`
- **Manan runs:** `uv tool install rust-just`, then `just --version`.
- **Claude Code drafts** a `justfile` with these recipes:
  - `sync`: the local sync command from ADR-0003.
  - `lint`: `ruff check` plus `ruff format --check`.
  - `fmt`: apply formatting.
  - `type`: mypy.
  - `test`: pytest.
  - `check`: lint + type + test.
  - The default recipe lists the others.
- **Manan runs:** `just check`, and times it with `time just check`.
- **Commit:** `build: add justfile`

### Step 5 · Config and logging (Manan writes these)
- **Spec for `src/microserve/config.py`:**
  - A `Settings` class built on pydantic-settings, with env prefix `MICROSERVE_`. It can read a `.env` file.
  - Fields: `log_level` (default `"INFO"`), `log_json` (default `True`), `model_id` (default `"Qwen/Qwen2.5-0.5B-Instruct"`).
  - `.env` goes in `.gitignore`; commit a `.env.example` instead.
- **Spec for `src/microserve/logging.py`:** a `configure_logging(level: str, json: bool) -> None` function using structlog with these processors: merge contextvars, add log level, ISO timestamp, then a JSON renderer or a console renderer depending on the flag. Also a way to get a logger.
- **Tests Manan writes:**
  - `tests/test_config.py`: an environment variable overrides the default. Use pytest's `monkeypatch`.
  - `tests/test_logging.py`: with JSON enabled, one log line parses as JSON and contains `event` and `level`. Use `capsys`.
  - These are also the first tests. Without any tests, pytest exits with code 5 and CI fails.
- **Claude Code** reviews his code, explains any mypy complaints, and explains the Twelve-Factor reason config comes from the environment.
- **Manan runs:** `just check`.
- **Commit:** `feat: add settings and structured logging`

### Step 6 · pre-commit
- **Manan runs:** `uv tool install pre-commit`.
- **Claude Code drafts `.pre-commit-config.yaml`:**
  - `ruff-pre-commit`: lint with `--fix`, then format.
  - `pre-commit-hooks`: trailing whitespace, end-of-file fixer, check-yaml, check-toml, check-added-large-files, check-merge-conflict.
  - Keep mypy out of pre-commit. It needs the full environment and is slow, so it runs in `just check` and in CI.
- **Manan runs:** `pre-commit install`, `pre-commit autoupdate` (pins the latest hook versions), then `pre-commit run --all-files`.
- **Explain:** what a git hook is, and where pre-commit stops helping (it can be skipped with `--no-verify`, which is why CI still matters).
- **Commit:** `chore: add pre-commit hooks`

### Step 7 · CI workflow
- **Before drafting:** Manan writes two predictions in the journal: cold CI time, and CI time with a warm cache.
- **Claude Code drafts `.github/workflows/ci.yml`:**
  - Triggers: push to `main` and `pull_request`.
  - One job named **`check`**, running on `ubuntu-latest`.
  - Steps: checkout; `astral-sh/setup-uv` with caching on; `uv sync --locked --extra cpu`; ruff check; ruff format check; mypy; pytest with `-m "not gpu"` once markers exist.
  - Check current major versions of the actions. Explain each key in the YAML.
- **Manan runs:** commit, `git push`, then watches the run in the GitHub Actions tab. Run it a second time to see the cached time.
- **Commit:** `ci: add lint, type and test workflow`

### Step 8 · Protect `main`
Do this after Step 7: GitHub only offers `check` as a required status check once the job has run at least once.
- **Claude Code drafts `.github/pull_request_template.md`.** Sections: what and why, how it was tested, checklist (`just check` passes, ADR added if a real choice was made, journal updated if needed).
- **Manan sets up branch protection in the GitHub web UI**, as a branch protection rule or a ruleset for `main`. Claude Code gives click-by-click guidance from GitHub's current docs.
  - Require a pull request before merging, with **0 required approvals**. GitHub doesn't let you approve your own PR, so requiring approvals would lock a solo developer out.
  - Require the `check` status check to pass, and require branches to be up to date.
  - Don't allow bypassing the rules, including for admins. Otherwise Manan can still push straight to `main`.
  - Block force pushes and deletion.
- **From now on, every change goes through a branch and a PR.**

### Step 9 · README and licence
- **Claude Code drafts** a README skeleton: one-line pitch, status ("Phase 1 of 17"), quick start (setup → `just sync` → `just check`), repo layout, links to `docs/`. Keep it short; it grows each phase.
- **Licence:** suggest MIT or Apache-2.0 with a one-paragraph difference. Manan picks.
- **Commit (through a PR):** `docs: add README and licence`

### Step 10 · Exit test
- Manan creates a branch, adds an unused import (lint error) and a function returning the wrong type (type error), pushes, and opens a PR.
- **Verify:** CI fails and the merge button is blocked. Then close the PR without merging and delete the branch.
- **Verify:** `main` is green, and `time just check` is under one minute.

### Step 11 · Journal and concept check
- **Claude Code drafts** `docs/journal/phase-01.md` from what happened in the session, for Manan to edit: what was built, predictions vs actual times, decisions (link the ADRs), problems hit and how they were fixed.
- **Claude Code asks these questions one at a time** and gives feedback. Manan answers without notes.
  1. What does a linter catch that a type checker doesn't? What does a formatter do that neither of them does?
  2. Python ignores type hints at runtime, so where do they actually help?
  3. CI vs CD. What does branch protection add on top of CI?
  4. Why does config live in the environment? Give one MicroServe setting that should come from it.
  5. Structured vs plain logs: why will JSON logs matter in Phase 8?
  6. Why the `src` layout? What bug does it prevent?
  7. Why does CI install CPU torch while your laptop installs CUDA torch, and what would break if they drifted apart?

Phase 1 is complete when Step 10 passes and Manan can answer every question. Next is Phase 2 · Testing.
