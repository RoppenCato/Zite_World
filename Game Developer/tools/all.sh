#!/bin/sh
# Every test, one after the other or a few at once, and one line for each:   sh tools/all.sh C:/folder [walk panels ...]        AT_ONCE=2
out=$1; shift; mkdir -p "$out"; d=$(dirname "$0")
[ $# -gt 0 ] || set -- $(cd "$d/../game/tests" && grep -l '^## ALL' *.gd | sed 's/\.gd$//')
one() { if N=0 E=3 sh "$d/play.sh" "$1" "$out/$1" > "$out/$1.said" 2>&1; then echo "ok      $1"; else echo "FAULTS  $1"; grep '!!\|ERROR' "$out/$1.said" | head -8 | sed 's/^/        /'; fi; }
n=0
for t in "$@"; do one "$t" & n=$((n + 1)); [ $((n % ${AT_ONCE:-2})) = 0 ] && wait; done
wait
