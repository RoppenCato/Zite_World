#!/bin/sh
# Takes what the studios have delivered into the game (Art Director/out/game, Sound Director/out/game).   sh tools/take.sh        LIST=1 only says what would come
exec python "$(dirname "$0")/take.py"
