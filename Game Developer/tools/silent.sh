#!/bin/sh
# Every test that goes without a screen, three beside each other:   sh tools/silent.sh C:/folder [walk drops ...]        for the hours when he plays on this computer; nothing touches the card
# What needs a drawn picture is left out and belongs to a round with the card free: back, weather, deep, deep_him, frames, icons, looks, and the settings' Low and High in boards.
export GATE_WAIT=${GATE_WAIT:-30000} LIGHT=1 FLAGS=--headless W=1600 H=900; out=$1; shift; mkdir -p "$out"; cd "$(dirname "$0")/.." || exit 1; : > "$out/result.txt"
one() { n=$1; shift; t0=$(date +%s); if env "$@" > "$out/$n.said" 2>&1; then r=ok; else r=FAULTS; fi; echo "$r $n $(( $(date +%s) - t0 ))s  $(grep 'BOT:' "$out/$n.said" | tail -1)" >> "$out/result.txt"; }
bot() { for t in "$@"; do one $t T=900 MOST=880 sh tools/play.sh $t "$out/$t"; done; }
if [ $# -gt 0 ]; then bot "$@"; else
  bot swim packs walk fight people arms steep dive surface glass strike &
  bot traps hands errands gifts saves drops brews rules_saved boards gives_up quarrel ring loot_now soft &
  { one folk sh tools/folk.sh; one rules sh tools/rules.sh; bot tomb tries dawn sunken sounds pages click; one monkey T=900 MOST=880 sh tools/play.sh monkey "$out/monkey" minutes=6 seed=${SEED:-11}; } &
  wait
fi
git log -1 --format='== %h %s'; sort "$out/result.txt"
for f in $(grep FAULTS "$out/result.txt" | cut -d' ' -f2); do echo "-- $f"; grep '!!\|ERROR' "$out/$f.said" | head -8 | cut -c1-220; done
! grep -q FAULTS "$out/result.txt"
