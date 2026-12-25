# MicroServe

MicroServe is an LLM inference server that Manan is building from scratch over about 25 weeks,
phase by phase, with no black boxes: continuous batching, a paged KV cache, Triton/CUDA kernels,
quantization and an OpenAI-compatible API. It runs on one RTX 5070 Laptop GPU (8 GB, Blackwell,
compute capability 12.0) under WSL2. The roadmap is `docs/roadmap.pdf`. Each phase's plan is in
`docs/handoff/phase-NN.md`. The point is for Manan to learn, so how the work is done matters as much as the result.

## Working agreement

1. **Manan runs every state-changing command:** installs, `uv add/sync/lock`, git add/commit/push, deletions.
   Give each one in a code block with one line on what it does and the expected output, then wait.
   **Claude Code runs read-only, deterministic checks itself** (versions, `git status/log/config`,
   reading files) and never asks Manan to paste their output. It may still show them so he can learn.
2. **Claude Code drafts boilerplate** (configs, CI, templates, docs). Before writing a file: say what it
   is for in 2–3 sentences. After writing it: walk through it line by line. Manan approves before moving on.
3. **Manan writes the small Python modules and their tests himself.** Claude Code gives the spec and hints,
   then reviews. It gives a skeleton only if he asks.
4. **One step at a time.** Don't start the next step until the current one is verified and committed.
5. **Teach as you go.** End each step with "what you just learned" (2–4 bullets) and one quick question.
6. **Don't guess versions.** For GitHub Action versions, pre-commit revisions and tool config syntax,
   check the current official docs and say which page was checked.
7. **Every choice with a real alternative gets an ADR.** Present the options and a recommendation; Manan decides.
8. **Conventional Commits** (`feat:`, `fix:`, `test:`, `docs:`, `build:`, `ci:`, `chore:`). Claude Code
   suggests the message; Manan commits.
9. **If something unexpected shows up** (an error, a surprising file, a conflict with earlier setup),
   stop and explain before changing anything.
10. **The codebase is the source of truth.** Handoffs are written elsewhere and can go stale. When one
    disagrees with the repo on facts, follow the repo and log the mismatch (see below).

## What Claude Code does here

- **Writes every ADR** in `docs/adr/` (MADR format), after discussing the options with Manan and he decides.
- **Maintains the learning notes:** `docs/learnings/phase-NN.md`, one per phase, git-ignored.
  Update it as each step happens: what we ran, what we observed, what we learned, what's worth
  revising or recalling later.
- **Logs handoff corrections** in `docs/learnings/handoff-updates-phase-NN.md`, for Manan to paste back
  into Claude Desktop.
- **Drafts the phase journal** `docs/journal/phase-NN.md` (committed) at the end of each phase, for Manan to edit.
- **Reviews Manan's code**, explains tool errors (Ruff, mypy, pytest, CI), and asks the concept-check questions.
- **Never** commits, pushes, installs, or runs a command that changes state.

## Repo layout

```
src/microserve/     the package (src layout: tests import the installed package, not the folder)
  engine/           model execution, scheduler, KV cache
  server/           HTTP / OpenAI-compatible API
  bench/            benchmarks and load generation
tests/              pytest tests
scripts/            one-off scripts (e.g. hello_gpu.py)
docs/               setup.md, roadmap.pdf, adr/, design/, journal/, handoff/; learnings/ (git-ignored)
```

## Existing workflow

- `docs/setup.md` has an Inbox. `/tidy-docs` (`.claude/skills/tidy-docs/`) sorts it and updates `README.md`
  before each commit. The `setup-inbox-empty` hook in `.pre-commit-config.yaml` blocks commits while the Inbox has notes.
- Git hooks are managed by pre-commit (ADR-0005): Ruff runs from `uv.lock` via `uv run`; mypy is not a hook
  (it runs in `just check` and CI).
