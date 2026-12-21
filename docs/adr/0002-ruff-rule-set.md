---
status: accepted
date: 2026-12-21
decision-makers: Manan
---

# Use a fixed, well-known Ruff rule set (E, F, I, B, UP, SIM, RUF) and don't tune individual rules

## Context and Problem Statement

Ruff has 900+ lint rules grouped by prefix. With no selection it runs only a small default subset.
Selecting everything (`ALL`) produces many opinionated and conflicting rules. Phase 1's goal is to
have machines enforce quality, not to curate a lint policy. Which rules should `ruff check` enforce?

## Decision Drivers

* Catch real bugs (unused imports, undefined names, mutable defaults) and keep syntax modern.
* Must not conflict with `ruff format` (Ruff's docs list rules to avoid alongside the formatter).
* Low maintenance: no time spent debating single rules (a Phase 1 guardrail).
* Few false positives on numeric / PyTorch code.

## Considered Options

* A curated set of prefixes: `E, F, I, B, UP, SIM, RUF`
* Ruff's default selection only
* `ALL`, with an ignore list

## Decision Outcome

We chose option "curated set `E, F, I, B, UP, SIM, RUF`", because it's a widely used starting point
that adds bug-finding (`B`), import sorting (`I`), modernisation (`UP`), simplification (`SIM`) and
Ruff's own checks (`RUF`) on top of the defaults, without the noise of `ALL`.

We rejected "defaults only", because it skips import sorting, bugbear and pyupgrade. We rejected
"`ALL` with ignores", because it means a long, ever-growing ignore list and per-rule debates, which
the Phase 1 guardrail rules out.

### Consequences

* Good, because each prefix is a well-known family with clear docs, so an error code is easy to look up.
* Good, because none of the selected stable rules conflicts with the formatter (`ruff check`
  printed no conflict warning). E501 stays on: the formatter wraps to 100, and E501 catches what it can't wrap
  (e.g. long strings).
* Bad, because some useful families are left out (e.g. `N` naming, `D` docstrings, `PT` pytest style,
  `NPY` NumPy). They can be added later by a new ADR.
* Neutral, because `UP` follows `target-version = "py312"`, so upgrading Python changes what it suggests.

### Confirmation

* `[tool.ruff.lint] select` in `pyproject.toml` matches this ADR.
* `ruff check` runs in `just check`, pre-commit and CI.
* A per-file or per-line ignore (`# noqa: XXX`) needs a short reason next to it.

## Pros and Cons of the Options

### Curated set `E, F, I, B, UP, SIM, RUF`

* Good, because it gives broad coverage of real bugs and style with a small config.
* Good, because it's a common choice, so tutorials and other repos look the same.
* Bad, because it's a judgement call about which families to include.

### Ruff's default selection only

* Good, because there's zero config.
* Bad, because it has no import sorting, bugbear or pyupgrade.

### `ALL`, with an ignore list

* Good, because nothing is missed, including newly added rules.
* Bad, because it brings conflicting and opinionated rules (e.g. docstring styles that contradict
  each other), so it needs a long ignore list.
* Bad, because a Ruff upgrade can suddenly add new failures.

## More Information

* Rules: https://docs.astral.sh/ruff/rules/ · Formatter conflicts: https://docs.astral.sh/ruff/formatter/#conflicting-lint-rules
* Revisit when a phase brings a new kind of code: `PT` with the Phase 2 test suite, `NPY` if NumPy-heavy
  code appears, `D` if public API docs matter (Phase 8 server).
