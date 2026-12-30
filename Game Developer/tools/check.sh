#!/bin/sh
# Every script and shader of the game read by Godot once: prints what does not parse, and ends with 1 if anything does not.  sh tools/check.sh      (it also takes in new pictures and sounds)
cd "$(dirname "$0")/.." || exit 1
. tools/godot.sh; . tools/gate.sh; LIGHT=1; gate 4; renice -n 15 $$ >/dev/null 2>&1
look() {
  O=$(timeout ${T:-100} "$G" --path game --headless --import 2>&1 | grep -A3 -E 'SCRIPT ERROR|Parse Error|SHADER ERROR|Failed to load script|Could not (find|resolve)|hides a global' | awk '!s[$0]++' | head -${N:-60})
  P=$(timeout 60 "$G" --path game --headless --script res://src/parse.gd 2>&1 | grep -A3 -E 'SCRIPT ERROR|Parse Error|Compile Error|does not parse' | awk '!s[$0]++' | head -${N:-60})
}
look
# a class that came with somebody else's work is learnt by the first reading and known to the second: only what the second finds too is a fault
[ -n "$O$P" ] && look
if [ -n "$O$P" ]; then echo "$O"; echo "$P"; echo "CHECK: faults"; exit 1; fi
echo "CHECK: every script parses"
