#!/usr/bin/env bash
# Block the commit if the staged docs/setup.md still has notes in its Inbox.
# Bypass once with: git commit --no-verify

# `git show :path` reads the STAGED version of the file (what's about to be committed)
inbox=$(git show :docs/setup.md 2>/dev/null \
  | sed -n '/^## Inbox/,$p' \
  | tail -n +2 \
  | grep -v '^Rough notes go here' \
  | grep -v '^[[:space:]]*$')
# sed: print from the "## Inbox" heading to the end of the file
# tail: drop the heading line itself
# grep -v: drop the description line and blank lines; whatever is left is a note

if [ -n "$inbox" ]; then           # -n: "is this text non-empty?"
  echo "✋ docs/setup.md has unsorted notes in its Inbox:"
  echo "$inbox" | sed 's/^/    /'
  echo "Run /tidy-docs in Claude Code, review it, git add docs/setup.md, then commit again."
  exit 1                           # a non-zero exit code makes git cancel the commit
fi
