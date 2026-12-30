#!/bin/sh
# How hard is it out there? Both classes fight in every area of the world, each at its own level, in the real game (tests/life.gd, taste=); then the table (Norm):
#   sh tools/survey.sh C:/folder            20 minutes, two runs at once        CLS=warrior: one of them    PIECES="8-14 15-22": only those levels    TASTE=12: so many fights in each area
#   python tools/survey.py C:/folder        the table again; with `write` after it: hp and dmg of each kind of mob in data/mobs.json go a good part of the way to what is wanted. Then survey once more
cd "$(dirname "$0")/.." || exit 1
o=$1; shift; mkdir -p "$o"
for c in ${CLS:-warrior magician}; do
	( for f in ${PIECES:-1-7 8-14 15-22 23-28 29-35 36-43 44-49 50-54 55-60}; do
		FLAGS=--headless T=700 MOST=690 N=400 sh tools/play.sh life "$o/$c$f" class=$c from=${f%-*} to=${f#*-} taste=${TASTE:-8} kinds=1 "$@" > "$o/$c$f.txt" 2>&1
	done ) &
done
wait
grep -h 'SCRIPT ERROR\|never came' "$o"/*.txt | sort | uniq -c
python tools/survey.py "$o"
