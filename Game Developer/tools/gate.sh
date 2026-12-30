# So that many builders at once do not fill the computer: whoever wants to run the game takes one of a few places, and waits while memory is short.
#   . tools/gate.sh ; gate <how many places> ; ... ; the place is given back when the script ends.          GATE=0 goes by (one's own risk)
# While somebody plays (Play.bat: a game with " -- full"; or World of Warcraft) nobody is let in, however long it takes: tests take a third of the frames.
# LIGHT=1: what never touches the graphics card and is soon done goes in all the same (tools/check.sh).
# The places are folders with the owner's process id in them; one whose owner is gone, or older than a quarter of an hour, is free again. Every game made from this shares them.
GATE_AT="${LOCALAPPDATA:-/tmp}/Temp/baldr_places"
_gate_drop() { [ -n "$_GATE" ] && rm -rf "$_GATE"; _GATE=; }
_mem() {      # megabytes free: of memory, and of what Windows can still promise; and how many play
  if command -v powershell >/dev/null 2>&1; then powershell -NoProfile -c '$o=Get-CimInstance Win32_OperatingSystem; "{0} {1} {2}" -f [int]($o.FreePhysicalMemory/1KB),[int]($o.FreeVirtualMemory/1KB),@(Get-CimInstance Win32_Process | Where-Object { $_.Name -like "Godot*" -and $_.CommandLine -match " -- full" -or $_.Name -like "Wow*.exe" }).Count' | tr -d '\r'
  else echo "9999 9999 $(pgrep -f -- ' -- full' 2>/dev/null | wc -l)"; fi
}
gate() {
  [ "$GATE" = 0 ] && return 0
  mkdir -p "$GATE_AT" 2>/dev/null
  _t=0
  while [ $_t -lt ${GATE_WAIT:-600} ]; do
    set -- "$1" $(_mem)
    if [ "${4:-0}" -gt 0 ] && [ -z "$LIGHT" ]; then sleep 20; continue; fi      # this time is not counted: else the wait ran out and the test went in beside the player
    if [ "${2:-0}" -gt 2000 ] && [ "${3:-0}" -gt 5000 ] || [ "${2:-0}" -gt 6000 ] || [ $_t -gt 500 ]; then
      i=1
      while [ $i -le "$1" ]; do
        q="$GATE_AT/$i"
        if [ -d "$q" ]; then
          p=$(cat "$q/pid" 2>/dev/null)
          [ -n "$p" ] && ! kill -0 "$p" 2>/dev/null && rm -rf "$q"
          [ -n "$(find "$q" -maxdepth 0 -mmin +15 2>/dev/null)" ] && rm -rf "$q"
        fi
        if mkdir "$q" 2>/dev/null; then
          echo $$ > "$q/pid"; _GATE="$q"; trap _gate_drop EXIT INT TERM
          [ $_t -gt 20 ] && echo "GATE: waited $_t s for a place" >&2
          return 0
        fi
        i=$((i + 1))
      done
    fi
    sleep 3; _t=$((_t + 4))
  done
  echo "GATE: no place in $_t s; going on" >&2
}
