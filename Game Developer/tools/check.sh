#!/bin/sh
# Every script and shader of the game read by Godot once: prints what does not parse, and ends with 1 if anything does not.  sh tools/check.sh      (it also takes in new pictures and sounds)
# It says "every script parses" only when Godot has read to the end: cut off by the clock (T=300 s for taking in, 150 for reading) or gone in the middle is a fault too (found by Vera, 2026-12-30: an import of 106 s went by as clean).
cd "$(dirname "$0")/.." || exit 1
. tools/godot.sh; . tools/gate.sh; LIGHT=1; gate 4; renice -n 15 $$ >/dev/null 2>&1
W=$(mktemp -d) || exit 1
look() {
  timeout ${T:-300} "$G" --log-file "$LOG" --path game --headless --import > "$W/o" 2>&1; oc=$?
  timeout ${T2:-150} "$G" --log-file "$LOG" --path game --headless --script res://src/parse.gd > "$W/p" 2>&1
  O=$(grep -A3 -E 'SCRIPT ERROR|Parse Error|SHADER ERROR|Failed to load script|Could not (find|resolve)|hides a global' "$W/o" | awk '!s[$0]++' | head -${N:-60})
  P=$(grep -A3 -E 'SCRIPT ERROR|SHADER ERROR|Parse Error|Compile Error|does not parse' "$W/p" | awk '!s[$0]++' | head -${N:-60})
  [ $oc = 124 ] && O="$O
the taking in of new files was cut off after ${T:-300} s: run it again, or give it longer with T="
  READ=$(grep -o 'PARSE: [0-9]* scripts, [0-9]* shaders read' "$W/p")
  [ -n "$READ" ] || P="$P
the reading of the scripts never came to its end (cut off after ${T2:-150} s, or Godot went): $(tail -1 "$W/p" | cut -c1-200)"
}
look
# a class that came with somebody else's work is learnt by the first reading and known to the second: only what the second finds too is a fault
[ -n "$O$P" ] && look
rm -rf "$W"
if [ -n "$O$P" ]; then echo "$O"; echo "$P"; echo "CHECK: faults"; exit 1; fi
echo "CHECK: every script and shader parses (${READ#PARSE: })"
