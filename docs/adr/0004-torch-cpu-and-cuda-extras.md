---
status: accepted
date: 2026-12-21
decision-makers: Manan
---

# Ship torch as two mutually exclusive uv extras: `cpu` for CI, `cu132` for the GPU laptop

## Context and Problem Statement

Phase 0 sent torch to the `cu132` index for every install. A plain `uv sync` on a GitHub Actions
runner, which has no GPU, would then download several GB of CUDA libraries just to run lint and type checks.
CI still needs *some* torch: mypy checks code that imports it, and Phase 2's golden tests run torch on CPU.
How should CI get torch, while the laptop keeps the CUDA build?

## Decision Drivers

* CI must be fast and cache well, so no multi-GB CUDA download.
* CI and laptop must run the **same torch version** (only the build differs: CPU vs CUDA).
* Phase 2 needs torch available in CI (golden tests on CPU).
* Everything stays reproducible from one `uv.lock`.

## Considered Options

* Two uv extras, `cpu` and `cu132`, declared as conflicting, each routed to its own index
* Put torch in a dependency group that CI skips

## Decision Outcome

We chose option "two uv extras", because it's the pattern in uv's PyTorch guide, keeps both builds in
one lockfile, and gives CI a small CPU torch that Phase 2 can test against.

We rejected "a dependency group that CI skips", because CI would have no torch at all. mypy couldn't
check torch-using code without workarounds, and Phase 2 would have to redo this.

How it's set up in `pyproject.toml`:
* `torch` moved out of `[project] dependencies` into `[project.optional-dependencies]`: `cpu` and `cu132`,
  both pinned to the **same exact version** (`torch==2.15.0`).
* `[tool.uv] conflicts` says the two extras can't be installed together.
* `[tool.uv.sources]` sends torch to the `pytorch-cpu` index for `cpu` and to `pytorch-cu132` for `cu132`.
  Both indexes are `explicit = true`, so nothing else is fetched from them.

Commands: laptop `uv sync --extra cu132` (wrapped as `just sync`); CI `uv sync --locked --extra cpu`.

**Sub-decision: how to keep the two builds on the same version.** A trial lock with `torch>=2.15.0`
in both extras resolved `2.15.0+cu132` (uv keeps already-locked versions) but `2.16.0+cpu` (new, so newest).
Options considered:
1. Exact pin `torch==2.15.0` in both extras. **Chosen.**
2. Keep `>=2.15.0`, and always upgrade with `uv lock --upgrade-package torch`. Rejected: relies on memory,
   and any other re-lock can pull the CPU build ahead again.
3. Same-minor range `>=2.15,<2.16` in both. Rejected: they can still drift by a patch release.
4. A CI check that fails if the two locked torch versions differ. **Deferred to Phase 2** (with the test suite),
   as a guard on top of option 1.

Exact pins are normal for an application (as opposed to a library): the lockfile pins exact versions anyway,
and the pin states a real requirement: CI must test the version the GPU runs.

### Consequences

* Good, because the CI install is the ~200 MB CPU wheel instead of several GB of CUDA libraries.
* Good, because both builds are locked in `uv.lock`, so CI and laptop are reproducible.
* Bad, because uv has no "default extra": a bare `uv sync` installs **no torch** (and removes it if present).
  Mitigation: `just sync`, and `docs/setup.md` uses the explicit command.
* Bad, because the version pin must be bumped in **two** places together. If they drift, CI tests a different
  torch than the GPU runs. Until the Phase 2 CI check exists, the comment on the `cu132` line is the only guard.
* Neutral, because CPU-only CI can't run GPU tests. Those get a `gpu` marker and are skipped in CI (`-m "not gpu"`).

### Confirmation

* `uv lock --check` passes, and `uv.lock` contains exactly `torch 2.15.0+cpu` and `torch 2.15.0+cu132`.
* Laptop: `uv sync --extra cu132 && uv run python scripts/hello_gpu.py` prints `OK`.
* CI: the workflow uses `uv sync --locked --extra cpu`.

## Pros and Cons of the Options

### Two uv extras (`cpu`, `cu132`)

* Good, because it's uv's documented pattern (uv PyTorch guide, "Configuring accelerators with optional dependencies").
* Good, because there's one lockfile, both builds, and the same version.
* Bad, because the sync command changes, and a bare `uv sync` drops torch.
* Bad, because there are two pins to keep identical.

### Dependency group that CI skips

* Good, because it's simplest today: CI runs `uv sync --no-group torch`, and nothing else changes.
* Bad, because there's no torch in CI: mypy needs workarounds for torch imports, and no torch tests can run.
* Bad, because it would be replaced in Phase 2 anyway.

## More Information

* uv PyTorch guide: https://docs.astral.sh/uv/guides/integration/pytorch/ (`--torch-backend` exists but only for `uv pip`, not for `uv sync`/lockfiles).
* Upgrading torch: change both pins together, `uv lock`, `just sync`, re-run `hello_gpu.py`, push, and confirm CI is green.
