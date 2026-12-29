#!/bin/sh
# Takes what the studios have delivered into the game: everything under Art Director/out/game and Sound Director/out/game that is newer or not there yet.   sh tools/take.sh        LIST=1 only says what would come
cd "$(dirname "$0")/.." || exit 1
n=0
for s in "../Art Director/out/game" "../Sound Director/out/game"; do
  [ -d "$s" ] || continue
  (cd "$s" && find . -type f ! -name '*.blend' ! -name '*.wav' ! -name '*.import') > "${TMPDIR:-/tmp}/take_list.txt"
  while IFS= read -r f; do
    f=${f#./}
    cmp -s "$s/$f" "game/$f" && continue
    n=$((n + 1)); echo "TAKE: $f"
    [ -n "$LIST" ] || { mkdir -p "game/$(dirname "$f")"; cp "$s/$f" "game/$f"; }
  done < "${TMPDIR:-/tmp}/take_list.txt"
done
echo "TAKE: $n files"
