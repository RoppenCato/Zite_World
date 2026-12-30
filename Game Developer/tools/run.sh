#!/bin/sh
# Runs the game with what stands after it as its own arguments, out of sight, without sound, and says each message once:   sh tools/run.sh bot=walk out=C:/folder
#   W=3440 H=1440 the size    T=90 seconds at the most    SEE=1 to see the window    SOUND=1 to hear it    L=600 more lines    FLAGS="--fixed-fps 60" for Godot itself    PLACES=2 how many at once on this computer
cd "$(dirname "$0")/.." || exit 1
. tools/godot.sh; . tools/gate.sh; gate ${PLACES:-3}
[ -f game/.godot/global_script_class_cache.cfg ] || "$G" --log-file "$LOG" --path game --headless --import >/dev/null 2>&1
[ -n "$LIGHT" ] && case "$FLAGS" in *--headless*) ;; *) FLAGS="$FLAGS --headless" ;; esac      # LIGHT goes in beside somebody who plays: never with a window
S=${W:-960}x${H:-540}; AT="--resolution 16x16 --position 60000,60000"; [ -n "$SEE" ] && AT="--resolution $S"      # game/src/aside.gd takes it out of sight and gives it its size
[ -n "$SOUND" ] || AT="$AT --audio-driver Dummy"
timeout ${T:-90} "$G" --log-file "$LOG" --path game $AT ${FLAGS:-} -- quiet=1 size=$S "$@" 2>&1 | grep -v '^$' | grep -v 'RIDs of type\|_free_rids\|WASAPI\|audio_driver_wasapi' | cut -c1-320 | awk -v m=${L:-70} '!s[$0]++ { if (++n <= m || /!!|^BOT|SCRIPT ERROR/) print; else c++ } END { if (c) print "(" c " more lines: L=600 shows them)" }'
