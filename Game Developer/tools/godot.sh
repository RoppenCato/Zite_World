# Finds the Godot program:  . tools/godot.sh   ->  $G.   Set GODOT to its path, or lay it in engine/ (godotengine.org, the standard version, 4.8 or later; on Windows the one that ends in _console.exe).
G=$GODOT
for d in engine ../engine ../../engine C:/dev/Baldr/engine "C:/dev/SG 3D/engine"; do
  [ -n "$G" ] && [ -f "$G" ] && break
  G=$(ls "$d"/Godot_v4*_console.exe "$d"/Godot_v4*.x86_64 "$d"/Godot.app/Contents/MacOS/Godot 2>/dev/null | tail -1)
done
[ -n "$G" ] || G=$(command -v godot || command -v godot4)
[ -n "$G" ] || { echo "No Godot found: lay it in engine/ or set GODOT (godotengine.org, 4.8 or later)" >&2; exit 1; }
# A test's own log lies apart: in the game's folder it pushed the player's out, and a fault in his hands was gone after five tests.   "$G" --log-file "$LOG" ...
LOG=${LOCALAPPDATA:-/tmp}/Temp/zite_logs; LOG=$(echo "$LOG" | tr '\\' /); mkdir -p "$LOG"; find "$LOG" -name '*.log' -mmin +600 -delete 2>/dev/null; LOG=$LOG/$$.log
