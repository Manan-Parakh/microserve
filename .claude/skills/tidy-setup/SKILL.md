---
name: tidy-setup
description: Sort the Inbox notes in docs/setup.md into the right sections and tidy the document. Run before committing.
disable-model-invocation: true
---
Tidy docs/setup.md:
1. Read the whole file. Take each note under `## Inbox` and move it into the section it belongs to
   (create a new section if none fits). Keep the user's wording and meaning; only fix grammar,
   format commands as code blocks, and add a short **Why** or **Verify** if it's obvious from context.
2. Update the `## Status` checklist to match what the notes say is done. Never tick something the notes don't confirm.
3. Leave `## Inbox` empty except for its one-line description.
4. Don't invent steps, commands or results. If a note is unclear, leave it in the Inbox and ask.
5. Don't run git commands. Finish by showing `git diff --stat docs/setup.md` and a short summary of what moved where.
