#!/bin/sh
# The rules without the game (Norm):   sh tools/rules.sh          the tables hold together, giving, wearing, learning, talents, saving (a few seconds)
#                                      sh tools/rules.sh sim      the balance bot: every tree from 1 to 60, packs, bosses; words after it: quick, only=warlord, level=30, mobs, trees, bosses, spell
cd "$(dirname "$0")/.." || exit 1
. tools/godot.sh; . tools/gate.sh; LIGHT=1; gate 4
S=rules_check; [ "$1" = sim ] && { S=rules_sim; shift; }
timeout ${T:-900} "$G" --log-file "$LOG" --path game --headless --script res://tests/$S.gd -- quiet=1 "$@" 2>&1 | grep -v '^$\|^Godot Engine' | awk '!s[$0]++' | cut -c1-300
