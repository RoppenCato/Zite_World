class_name Save
extends RefCounted
## What is kept between two evenings: the game itself in places (0 is the one it writes by itself, 1 to 5 the player's), and his settings.
##
## **A part keeps what is its own** by saying so once, when it is made:
##     Save.keep("bag", func(): return {"slots": slots, "coins": coins}, func(d): slots = d.slots; coins = d.coins)
## `give` hands over plain data (numbers, text, vectors, arrays, dictionaries); `take` gets it back. How every part stood when the game began is remembered, so that a save that knows nothing of a part (it was made
## before the part was) and `anew()` set it as it was then. A part must therefore be able to `take` at any time, also in the middle of a fight.
##
## **When what is kept changes shape** give the part a version, and say how each older one is made one newer. Never leave a player's save behind:
##     Save.keep("rpg", give, take, 3, {1: func(d): d.mana = 50.0,  2: func(d): d.skills = {}})
##
##     Save.write(2)   Save.read(2) -> bool   Save.list()   Save.remove(2)       Save.about = func(): return "Level 4, the Green Meadows"      what the list of games says
##     Save.settings.lens       Save.save_settings()                            a new setting is a line in FRESH
##
## A run by script (`quiet=1`) has a folder of its own, which goes with it, and neither reads nor writes the settings: a test can never touch the player's own saves.

const FORM := 1                    ## of the file itself
const PLACES := 5
const EACH := 180.0                ## seconds between two of those it writes by itself

## What the player has chosen. A new setting is a line here; every part reads it where it is used: Save.settings.lens
const FRESH := {"lens": 54.0, "eye": 9.0, "mouse": 1.0, "invert": false, "full": true, "size": 1.0, "fine": 0, "picture": "", "nights": 0.5, "theme": "", "sound": {}, "hush": true, "click_move": false, "touch": "auto", "numbers": true, "plates": false, "bar_free": false, "turning_map": false, "self": true, "mic": "Default", "keys": {}}
static var settings := FRESH.duplicate(true)

static var parts := {}             ## name -> {give, take, fresh, version, changes}
static var place := 0              ## the one he plays in
static var played := 0.0           ## seconds of play in this game
static var began := false          ## a game goes on: there is something to write
static var _since := 0.0

# ---- settings ----

static func quiet() -> bool: return "quiet=1" in OS.get_cmdline_user_args()

## A test has settings of its own, that go with its saves.
static func _settings_file() -> String: return folder() + "/settings.json" if quiet() else "user://settings.json"

static func load_settings() -> void:
	var f := _settings_file()
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else null
	if not d is Dictionary: return
	for k: String in FRESH:
		if d.has(k) and (typeof(d[k]) == typeof(FRESH[k]) or d[k] is float and FRESH[k] is int): settings[k] = int(d[k]) if FRESH[k] is int else d[k]

static func save_settings() -> void:
	DirAccess.make_dir_recursive_absolute(folder())
	_lay(_settings_file(), JSON.stringify(settings, "\t"))

# ---- the parts ----

static func keep(name: String, give: Callable, take: Callable, version := 1, changes := {}) -> void:
	parts[name] = {"give": give, "take": take, "fresh": null, "version": version, "changes": changes}
	_remember.call_deferred(name)

static func _remember(name: String) -> void:
	if parts.has(name) and parts[name].fresh == null and parts[name].give.is_valid(): parts[name].fresh = var_to_str(parts[name].give.call())

## A new game: everything as it was when the game was opened.
static func anew(slot := 0) -> void:
	_give_back({})
	place = slot
	played = 0.0
	_since = 0.0
	began = true

static func _give_back(d: Dictionary) -> void:
	for n: String in parts.keys():
		var q: Dictionary = parts[n]
		if not q.take.is_valid():      # whoever kept it is gone
			parts.erase(n)
			continue
		_remember(n)
		var v: Variant = d.get(n)
		if v == null: v = str_to_var(q.fresh)
		q.take.call(v)

# ---- the places ----

static func folder() -> String: return "user://trial_saves/%d" % OS.get_process_id() if quiet() else "user://try_saves" if "try" in OS.get_cmdline_user_args() else "user://saves"
static func path(slot: int) -> String: return "%s/%d.save" % [folder(), slot]

## Writes the game as it stands. words: what is told of it in the list ("Level 4, the Green Meadows"); by itself whatever Save.about gives.
static var about := func() -> String: return ""
static func write(slot := -1, words := "") -> bool:
	if slot < 0: slot = place
	DirAccess.make_dir_recursive_absolute(folder())
	if FileAccess.file_exists(path(slot)): DirAccess.copy_absolute(path(slot), path(slot) + ".before")
	if not write_to(path(slot), words): return false
	_since = 0.0
	if slot > 0: place = slot
	return true

## The game as it stands into any file.
static func write_to(file: String, words := "") -> bool:
	var d := {}
	var of := {}
	for n: String in parts.keys():
		if parts[n].give.is_valid():
			d[n] = parts[n].give.call()
			of[n] = parts[n].version
		else: parts.erase(n)
	var head := {"form": FORM, "parts": of, "when": Time.get_datetime_string_from_system(false, true), "played": roundi(played), "words": words if words else str(about.call())}
	return _lay(file, JSON.stringify(head) + "\n" + var_to_str(d))

## Puts everything back as it was written. False if there is none, or it cannot be read; then nothing has changed.
static func read(slot: int) -> bool:
	for f: String in [path(slot), path(slot) + ".before"]:      # the one before it, if the last was cut short
		var d := _open(f)
		if d.is_empty(): continue
		_give_back(d.data)
		place = slot
		played = float(d.head.get("played", 0.0))
		_since = 0.0
		began = true
		return true
	return false

static func _open(f: String) -> Dictionary:
	if not FileAccess.file_exists(f): return {}
	var t := FileAccess.get_file_as_string(f)
	var i := t.find("\n")
	var head: Variant = JSON.parse_string(t.left(i)) if i > 0 else null
	if not head is Dictionary: return {}
	if _newer(head): return {}      # written by a newer game: left alone
	var d: Variant = str_to_var(t.substr(i + 1))
	if not d is Dictionary: return {}
	for n: String in d:
		if not parts.has(n): continue
		var v := int(head.parts.get(n, 1))
		while v < int(parts[n].version):
			if parts[n].changes.has(v): parts[n].changes[v].call(d[n])
			v += 1
	return {"head": head, "data": d}

static func _newer(head: Dictionary) -> bool:
	if int(head.get("form", 0)) > FORM: return true
	for n: String in head.get("parts", {}): if parts.has(n) and int(head.parts[n]) > int(parts[n].version): return true
	return false

## What there is to go on with: {slot, when, played, words}, the newest first. Reads the first line of each only.
static func list() -> Array:
	var L := []
	for i in PLACES + 1:
		if not FileAccess.file_exists(path(i)): continue
		var f := FileAccess.open(path(i), FileAccess.READ)
		if f == null: continue
		var h: Variant = JSON.parse_string(f.get_line())
		if h is Dictionary: L.append({"slot": i, "when": str(h.get("when", "")), "played": int(h.get("played", 0)), "words": str(h.get("words", "")), "newer": _newer(h)})
	L.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.when > b.when)
	return L

static func remove(slot: int) -> void:
	for f: String in [path(slot), path(slot) + ".before"]: if FileAccess.file_exists(f): DirAccess.remove_absolute(f)

## Never half a file: written beside it first, then laid in its place.
static func _lay(to: String, text: String) -> bool:
	var f := FileAccess.open(to + ".new", FileAccess.WRITE)
	if f == null: return false
	f.store_string(text)
	f.close()
	if f.get_error() != OK and f.get_error() != ERR_FILE_EOF: return false
	return DirAccess.rename_absolute(to + ".new", to) == OK

# ---- by itself ----

## Once a frame while he plays (src/ui/ui.gd): every three minutes in the place he plays in, never while he lies fallen.
static func step(dt: float) -> void:
	if not began: return
	played += dt
	_since += dt
	if settings.self and _since > EACH and not Main.it.hero.down: write()

## The game is shut, or he goes back to the start screen.
static func leaving() -> void:
	if began and settings.self and Main.it and Main.it.hero and not Main.it.hero.down: write()

## A test's own folder goes with it.
static func clean() -> void:
	if not quiet() or not DirAccess.dir_exists_absolute(folder()): return
	for f in DirAccess.get_files_at(folder()): DirAccess.remove_absolute(folder().path_join(f))
	DirAccess.remove_absolute(folder())
