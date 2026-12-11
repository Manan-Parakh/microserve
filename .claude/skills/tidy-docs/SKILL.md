---
name: tidy-docs
description: Before a commit, bring the project's maintenance docs (docs/setup.md, README.md, and any others listed here) up to date with the work about to be committed.
disable-model-invocation: true
---

# Tidy the maintenance docs before a commit

The user runs this right before committing. Bring every doc in the table up to date
with the work that is about to be committed.

## Maintained docs

| Doc | Audience | What to keep current |
|---|---|---|
| `docs/setup.md` | Me (personal) | Sort `## Inbox` notes into the right sections; keep `## Status` matching what's done. |
| `README.md` | Public (GitHub front page) | The **Status** line (current phase); project description and links still accurate. Keep it short. |

To maintain another doc, add a row here.

## Steps

1. **See what's about to be committed**, using read-only git commands only:
   `git status`, `git diff --staged`, `git diff`, `git log --oneline -5`.
   Read any new untracked files that matter.
2. **`docs/setup.md`:**
   - Move each note under `## Inbox` into the section it belongs to (create a section if none fits).
     Keep the user's wording and meaning; only fix grammar, put commands in code blocks, and add a
     short **Why** or **Verify** if it's obvious from context.
   - Update `## Status` to match what the notes and changes confirm. Never tick something they don't confirm.
   - Leave `## Inbox` empty except for its one-line description.
3. **`README.md`:** change only what the commit makes out of date (the phase, a new top-level folder
   or command). Keep the existing style. It's public: no emails, local paths or personal details.
4. **Any other doc in the table:** follow its row.
5. **Cross-check:** if the changes add something a doc should mention but no note covers it
   (a new script, dependency or folder), propose a line in the summary instead of adding it silently.

## Rules

- Don't invent steps, commands or results (for example, measured numbers). If something is unclear,
  leave the note in the Inbox and ask.
- Edit only the docs in the table. Never touch code (`src/`, `scripts/`, kernels).
- Never run `git add`, `git commit`, or anything else that changes git state.
- Finish with `git diff --stat` for the changed docs, a one-line summary per doc, then any questions or proposals.
