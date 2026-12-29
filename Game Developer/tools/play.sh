#!/bin/sh
# Runs one test (game/tests/<name>.gd) and shows only what matters: what it said, and each script error once with where it was:   sh tools/play.sh walk C:/folder [more=...]
b=$1; out=$2; shift 2; mkdir -p "$out"
A=; for q in $(sed -n 's/^## ARGS //p' "$(dirname "$0")/../game/tests/$b.gd" 2>/dev/null); do      # what the test itself asks for: ## ARGS touch=1 W=412 H=915 (what stands on the line goes over it)
  case $q in W=*) W=${W:-${q#W=}};; H=*) H=${H:-${q#H=}};; *) A="$A $q";; esac
done
export W H
L=3000 T=${T:-100} sh "$(dirname "$0")/run.sh" bot=$b out="$out" most=${MOST:-80} $A "$@" > "$out/$b.txt" 2>&1
grep '^\[ *[0-9.]*\] \|^BOT\|^!!\|^GATE' "$out/$b.txt" | awk -v m=${N:-60} '++n <= m || /!!|^BOT/'      # the faults and the verdict are never cut off
grep -A1 'SCRIPT ERROR\|SHADER ERROR' "$out/$b.txt" | grep -v '^--' | awk '!s[$0]++' | head -${E:-12}
grep -q '^BOT:' "$out/$b.txt" || echo "!! it never came to its end: broken off after T=${T:-100} s, or it fell (the last lines of $out/$b.txt say where)"
grep -q '^BOT: no faults' "$out/$b.txt"
