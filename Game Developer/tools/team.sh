#!/bin/sh
# Several at work in one repo, each in a git worktree of its own. Finished work goes onto a shared branch, `trunk`; one of us brings trunk to `main`.
#   sh tools/team.sh new ross        a worktree .claude/worktrees/ross on the branch w/ross, begun from trunk
#   sh tools/team.sh land            in a worktree, after a commit: takes trunk in, checks the game, moves trunk on to it
#   sh tools/team.sh bring           in the main folder, on main, after a commit: takes trunk in, checks, moves trunk, pushes when there is a remote (PUSH=0: not)
#   sh tools/team.sh list            who has what: commits not landed, files not committed
#   sh tools/team.sh done ross       takes the worktree away, only when all of it has landed
# The check is tools/check.sh, else `npm test`; CHECK="a command" puts another in its place. How we work so: communication/agents.md in Baldr.
# Longer tests come after `bring`, never between a merge and the moving of trunk: whoever lands in those minutes would fall off it.

GAME=$(cd "$(dirname "$0")/.." && pwd) || exit 1
cd "$GAME" || exit 1
INSIDE=$(git rev-parse --show-prefix) || exit 1   # the game's folder as seen from the repo's root: "Game Developer/", or nothing
MAIN=${MAIN:-main}
say() { echo "TEAM: $*"; }
stop() { say "$*"; exit 1; }
here() { git rev-parse --abbrev-ref HEAD; }
clean() { [ -z "$(git status --porcelain --untracked-files=no -- .)" ] || { git status --short --untracked-files=no -- . | head; stop "commit first"; }; }

check() {
  if [ -n "$CHECK" ]; then sh -c "$CHECK"
  elif [ -f tools/check.sh ]; then sh tools/check.sh
  elif [ -f package.json ]; then
    [ -d node_modules ] || stop "no node_modules here: run npm ci in $GAME first"
    npm test --silent
  else say "nothing to check with: write tools/check.sh, or give CHECK=\"a command\""; return 1; fi
}

# Trunk is merged in, the game is checked, trunk moves on. It moves only if it still stands where it stood, and never backwards.
carry() {
  i=0
  while [ $i -lt 8 ]; do
    i=$((i + 1))
    old=$(git rev-parse -q --verify refs/heads/trunk) || stop "there is no trunk yet: sh tools/team.sh new <name> makes it"
    git merge --no-edit trunk 2>&1 | tail -4
    [ -z "$(git ls-files -u)" ] || stop "a conflict: solve it, commit, run again"
    git merge-base --is-ancestor "$old" HEAD || stop "trunk could not be merged in; nothing was moved"
    check || stop "the check failed; nothing was moved"
    git merge-base --is-ancestor "$old" HEAD && git update-ref refs/heads/trunk HEAD "$old" 2>/dev/null && return 0
    say "trunk moved meanwhile; once more"
  done
  stop "trunk kept moving; run again"
}

case "$1" in
  new)
    [ -n "$2" ] || stop "a name, please: sh tools/team.sh new ross"
    git rev-parse -q --verify refs/heads/trunk >/dev/null || git branch trunk "$MAIN" || exit 1
    top=$(cd "$(git rev-parse --git-common-dir)/.." && pwd)
    grep -qs '^/.claude/worktrees/$' "$(git rev-parse --git-common-dir)/info/exclude" || { mkdir -p "$(git rev-parse --git-common-dir)/info"; echo '/.claude/worktrees/' >> "$(git rev-parse --git-common-dir)/info/exclude"; }
    git worktree add -q -b "w/$2" "$top/.claude/worktrees/$2" trunk || exit 1
    say "$2 works in $top/.claude/worktrees/$2/$INSIDE (branch w/$2)" ;;
  land)
    case "$(here)" in "$MAIN"|trunk|HEAD) stop "land is for a worktree; in the main folder it is: bring" ;; esac
    clean; carry; say "landed $(git log --oneline -1)" ;;
  bring)
    [ "$(here)" = "$MAIN" ] || stop "bring is for the main folder, on $MAIN; in a worktree it is: land"
    clean; carry; say "on $MAIN: $(git log --oneline -1)"
    [ "$PUSH" = 0 ] && exit 0
    git remote get-url origin >/dev/null 2>&1 || { say "no remote: not pushed"; exit 0; }
    git push -q origin "$MAIN" || stop "NOT PUSHED; $MAIN and trunk are right here, the push is what failed"
    say "pushed" ;;
  list)
    git worktree list --porcelain | sed -n 's/^worktree //p' | while read -r w; do
      b=$(git -C "$w" rev-parse --abbrev-ref HEAD 2>/dev/null) || continue
      echo "$b: $(git rev-list --count trunk.."$b" 2>/dev/null || echo '?') not landed, $(git -C "$w" status --porcelain | wc -l | tr -d ' ') files not committed, last: $(git log -1 --format='%ar, %s' "$b")"
    done ;;
  done)
    [ -n "$2" ] || stop "whose? sh tools/team.sh done ross"
    git rev-parse -q --verify "refs/heads/w/$2" >/dev/null || stop "there is no w/$2"
    git merge-base --is-ancestor "w/$2" trunk || stop "$2 has work that has not landed: nothing was taken away"
    top=$(cd "$(git rev-parse --git-common-dir)/.." && pwd)
    git worktree remove "$top/.claude/worktrees/$2" || exit 1   # git refuses when files there are not committed
    git branch -q -D "w/$2"; say "$2's worktree is gone; the work is on trunk" ;;
  *) sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//' ;;
esac
