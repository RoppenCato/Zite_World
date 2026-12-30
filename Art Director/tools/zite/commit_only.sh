#!/bin/sh
# Commits only the paths named, for when helpers still work in the folder:  sh tools/zite/commit_only.sh "The line" "more" path path ...   (paths from the studio's folder)
cd "$(dirname "$0")/../../.." || exit 1
f=$(mktemp); printf '%s\n\n%s\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\n' "$1" "$2" | cat -s > "$f"; shift 2
for p in "$@"; do set -- "$@" "Art Director/$p"; shift; done
git add "$@" && git commit -q -F "$f" -- "$@"; rm "$f"; git log --oneline | head -1
