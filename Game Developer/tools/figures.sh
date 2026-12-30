#!/bin/sh
# The hero's bodies and armour (models/hero, models/armor) are read by our own importer, models/import.gd, as hero.glb is. A .glb that has just come has no such paper yet: this writes it. Run it after a drop, before the game is opened or checked:   sh tools/figures.sh
cd "$(dirname "$0")/../game" || exit 1
for f in models/hero/*.glb models/armor/*.glb; do
  [ -f "$f" ] || continue
  grep -qs 'import_script/path="res://models/import.gd"' "$f.import" && continue
  sed -e '/^uid=/d;/^path="res/d;/^dest_files=/d' -e "s#^source_file=.*#source_file=\"res://$f\"#" models/hero.glb.import > "$f.import"
  echo "FIGURES: $f"
done
