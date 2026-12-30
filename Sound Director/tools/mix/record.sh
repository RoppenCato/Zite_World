#!/bin/sh
# Records scenes of the running game, silently, in one Godot:   sh tools/mix/record.sh camp 60 [mine=1 files=a_0.ogg,b_0.ogg who=skarn]      -> work/mix/<scene>/
#   several in one run (one wait at the gate), each with its own length:   TO=after_ sh tools/mix/record.sh boss_skarn,boss_zithrael 60,120 mine=1      -> work/mix/after_boss_skarn/ ...      A second of sound takes two; T= the limit in seconds.
# The film it must write along with it is thrown away; the sound comes from mixbot.gd's own ears on the game's buses.
cd "$(dirname "$0")/../.." || exit 1
me=$(pwd -W 2>/dev/null || pwd); s=$1; n=$2; shift 2; mkdir -p work/mix; film="$LOCALAPPDATA/Temp/zite_mix_$$.avi"; cd "../Game Developer" || exit 1
W=${W:-320} H=${H:-180} PLACES=3 T=${T:-720} L=40 FLAGS="--write-movie $film --fixed-fps 30" sh tools/run.sh "bot=../../../Sound Director/tools/mix/mixbot" scene=$s for=$n out="$me/work/mix" as=$TO most=700 "$@"
rm -f "$film"
