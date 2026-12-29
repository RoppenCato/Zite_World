# Finds the Godot program:  . tools/godot.sh   ->  $G.   Set GODOT to its path, or lay it in engine/ (godotengine.org, the standard version, 4.8 or later; on Windows the one that ends in _console.exe).
G=$GODOT
for d in engine ../engine ../../engine C:/dev/Baldr/engine "C:/dev/SG 3D/engine"; do
  [ -n "$G" ] && [ -f "$G" ] && break
  G=$(ls "$d"/Godot_v4*_console.exe "$d"/Godot_v4*.x86_64 "$d"/Godot.app/Contents/MacOS/Godot 2>/dev/null | tail -1)
done
[ -n "$G" ] || G=$(command -v godot || command -v godot4)
[ -n "$G" ] || { echo "No Godot found: lay it in engine/ or set GODOT (godotengine.org, 4.8 or later)" >&2; exit 1; }
