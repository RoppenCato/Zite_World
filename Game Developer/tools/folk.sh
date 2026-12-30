#!/bin/sh
# The people and the quests tried without the game (game/tests/folk_check.gd): sh tools/folk.sh
cd "$(dirname "$0")/.." || exit 1
. tools/godot.sh; . tools/gate.sh; LIGHT=1; gate 4
timeout ${T:-120} "$G" --path game --headless --script res://tests/folk_check.gd 2>&1 | grep -E -A2 '^!!|^FOLK|^warrior|^magician|SCRIPT ERROR' | awk '!s[$0]++' | head -${N:-60}
