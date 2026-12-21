---
status: accepted
date: 2026-12-21
decision-makers: Manan
---

# Keep mypy strict, but exempt calls into torch from `disallow-untyped-calls`

## Context and Problem Statement

mypy runs in `strict` mode on `src`, `tests` and `scripts`. One of the checks `strict` turns on is
`disallow-untyped-calls`: typed code may not call a function that has no type hints.
Some torch functions have no type hints in torch itself, for example `torch.cuda.Event(...)` and
`torch.backends.cudnn.version()`. So `scripts/hello_gpu.py` fails mypy with three `no-untyped-call`
errors that have nothing to do with our own code. The engine (Phase 2 onwards) will call torch
everywhere. How should mypy treat calls into untyped torch functions?

## Decision Drivers

* Keep `strict` on for our own code: every function we write must be fully typed.
* Don't bury the codebase in suppressions for a problem that sits in a third-party library.
* Keep it obvious where type checking is weaker than usual.

## Considered Options

* `untyped_calls_exclude = ["torch"]` in `[tool.mypy]`
* `# type: ignore[no-untyped-call]` on each affected line
* Turn off `disallow_untyped_calls` globally

## Decision Outcome

We chose option "`untyped_calls_exclude = ["torch"]`", because it removes the noise with one
config line, limits the exemption to torch, and keeps every other `strict` check on.

We rejected "`# type: ignore` on each line", because the number of suppressions would grow with
every torch call in the engine. We rejected "turn off `disallow_untyped_calls`", because it would
also stop mypy from catching untyped calls into *our own* code and other libraries.

### Consequences

* Good, because `mypy` passes on the Phase 0 code without touching the code.
* Good, because calls into untyped functions in our own code and other libraries are still errors.
* Bad, because values returned by untyped torch functions are typed `Any`, so mypy doesn't check
  how we use them. A typo in a method called on such a value won't be caught by mypy.
* Neutral, because most of torch's core tensor API *is* typed, so the exemption only matters
  for the untyped corners (CUDA events, backends, some utilities).

### Confirmation

* `pyproject.toml` has `untyped_calls_exclude = ["torch"]` under `[tool.mypy]`, with a comment pointing here.
* `uv run mypy src scripts` reports no `no-untyped-call` errors for torch. `just check` and CI
  (Steps 4 and 7) run mypy on every change.

## Pros and Cons of the Options

### `untyped_calls_exclude = ["torch"]`

Config option: calls to functions from the listed packages (and their submodules) are exempt from
`disallow_untyped_calls`.

* Good, because it's one line, in one place.
* Good, because the exemption is narrow: only torch.
* Bad, because the exemption is invisible at the call site.

### `# type: ignore[no-untyped-call]` on each affected line

* Good, because every exception is visible exactly where it happens.
* Good, because `warn_unused_ignores` (part of `strict`) flags a stale ignore once torch adds hints.
* Bad, because it gets noisy fast: dozens to hundreds of lines once the engine exists.

### Turn off `disallow_untyped_calls` globally

* Good, because it's the simplest.
* Bad, because it weakens checking for all code, including ours.

## More Information

* mypy docs, config file, `untyped_calls_exclude`: https://mypy.readthedocs.io/en/stable/config_file.html
* Revisit if torch ships complete type hints for these modules, or if the `Any` leaks start hiding real bugs.
  Re-check by temporarily removing the line and running `uv run mypy src scripts`.
