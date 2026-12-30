#!/bin/sh
# Commits this studio's own folder only, by path:  sh tools/zite/commit.sh "The line of the message" ["more"]
cd "$(dirname "$0")/../../.." || exit 1
f=$(mktemp); printf '%s\n\n%s\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\n' "$1" "${2:-}" | cat -s > "$f"
git add "Art Director/tools" "Art Director/docs" "Art Director/out" && git commit -q -F "$f" -- "Art Director/tools" "Art Director/docs" "Art Director/out"; rm "$f"; git log --oneline | head -1
