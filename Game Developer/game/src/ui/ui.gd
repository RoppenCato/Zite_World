class_name Ui
extends CanvasLayer
## Everything on the glass: what he sees while he plays (hud.gd), the boards that open over it (one script each), the map (map.gd), the fingers (touch.gd). How it looks is decided in one file: src/ui/look.gd says which.
##
## **What any part of the game may call** (nothing here has to be made first; all of it is static):
##   Ui.say("You found a key")                          a line of text that comes and goes;  Ui.say("...", "bad") in the colour of that name (look.gd)
##   Ui.head("The Green Meadows", "Beasts of level 1 to 4")     great words over the middle for a moment;  Ui.zone(name, centre, metres, words) does it by itself whenever he comes there, and writes it on the map
##   Ui.got("Iron sword", "sword", 1, "rare")           what he picked up: its picture, how many, its rarity
##   Ui.number(at, "24", "crit")                        a number that rises from a place in the world: hit crit hurt heal xp coin miss
##   Ui.prompt("Talk to Edda")                          what E does here;  "" takes it away
##   Ui.bar("mana", 40, 60)                             a bar beside health and breath, which are always there; {"hue": "mana"} its colour;  most 0 takes it away.   Ui.bar("xp", 120, 400) is the thin line under the belt
##   Ui.level = 4                                       shown by his bars and compared with a foe's; 0: none is shown
##   Ui.plate("edda", {"at": func(): return edda.position, "name": "Edda", "words": "Smith", "mark": "!"})      a name over a head;  Ui.plate("edda", {}) takes it away.
##   Ui.mark("cave", at, "cave", "The old mine")        a mark on both maps: quest done shop smith cave home foe star;  Ui.mark("cave") takes it away.   at may be a Callable, for what moves
##   Ui.goal("Fell the wolves", 3, 10)                  the line of what there is to do;  Ui.over(true, "The valley is safe") the board at the end
##
## **The belt, 1 to 0** shows the first row of the bag. A kit with powers lays its own over it:
##   Ui.belt = func(i): return {"icon": "power_fire", "left": 2.4, "of": 6.0, "dim": no_mana, "n": 0, "on": false, "hue": "rare"}      left, of: seconds it still waits and of how many.  {} an empty place
##   Ui.belt_use = func(i): cast(i)
##
## **A board of one's own**: a script that extends UiPanel (src/ui/panel.gd says how: chips, tiles, buttons, pages, all in the game's look), then
##   Ui.add("skills", preload("res://src/rpg/skills_board.gd"), KEY_K, "Skills")      opened and shut by its key, and found in the menu and on a phone by itself
##   Ui.open("skills")   Ui.shut()   Ui.fresh("skills") when what it shows has changed
##   Ui.talk({"who": "Edda", "text": "...", "choices": [["Show me your wares", func(): Ui.shop({...})], ["Farewell"]]})      a choice may give back the next talk;  Ui.shop({"title": ..., "sells": [...]}): shop.gd
##   Ui.ask("Sell the ring?", "Sell", func(): ...)
##   Ui.card(q)                                         the card of a thing under the pointer, with the colour of its rarity: card.gd says of what it is made; UiCells shows it by itself
##   Ui.lines.append(func(): return [["Strength", "14"]])     more lines on his own page

const NAMES := {"title": "title", "menu": "menu", "settings": "settings", "saves": "saves", "sheet": "sheet", "bag": "bag_board", "map": "map_board", "talk": "talk", "shop": "shop", "ask": "ask", "over": "over", "reports": "reports"}

static var it: Ui
static var panel := ""                     ## the board that is open, "" when none
static var shown: Array[String] = []       ## and all that stand beside it
static var level := 0
static var belt := func(i: int) -> Dictionary: return {} if i >= Sheet.bar.size() or str(Sheet.bar[i]) == "" else {"icon": str(Sheet.bar[i])}
static var belt_use := func(i: int) -> void: if i < Sheet.bar.size() and str(Sheet.bar[i]): Combat.use(str(Sheet.bar[i]))
static var lines: Array[Callable] = []
static var bars := {}                      ## name -> [value, most, hue]
static var plates := {}
static var marks := {}
static var zones: Array[Dictionary] = []
static var idea := {}                      ## data/game.json, for the title
static var mouse_at := Vector2.ZERO     ## where the pointer is, in units
static var touching := false               ## the last thing that touched the glass was a finger
static var unit := 1.0                     ## pixels to a unit
static var _first := true                  ## the game was just opened: the start screen; false when a new game or a save has asked for a fresh world
static var _due := {}                      ## what to do once the world is fresh

var hud: UiHud
var map: UiMap
var touch: UiTouch
var boards := {}                           ## name -> {"script", "key", "words", "panel"}
var dark: ColorRect
var hold: Control                          ## the boards stand in it
var over_: Control                         ## and the card and what is carried over all
var tip: UiCard
var curtain: ColorRect
var _dark := 0.0
var _size := Vector2i.ZERO
var _fell := -1.0
var _in_zone := ""

# ---------------------------------------------------------------- set up

static func build(main: Main) -> void:
	it = Ui.new()
	main.add_child(it)
	it._start(main)

func _start(main: Main) -> void:
	layer = 10
	panel = ""
	shown.clear()
	bars.clear()
	plates.clear()
	marks.clear()
	zones.clear()
	lines.clear()
	idea = _idea(main)
	for n: String in NAMES: boards[n] = {"script": load("res://src/ui/%s.gd" % NAMES[n]), "key": "", "words": "", "panel": null}
	_action("bag", KEY_TAB, "The bag")
	_action("map", KEY_M, "The map")
	_action("menu", KEY_ESCAPE, "The menu")
	_action("report", KEY_N, "Tell of a fault")
	for i in 10: _action("belt_%d" % ((i + 1) % 10), KEY_0 + (i + 1) % 10, "Belt %d" % ((i + 1) % 10))
	boards.bag.key = "bag"
	boards.map.key = "map"
	fit()
	UiLook.start(theme_name())
	hud = _full(UiHud.new())
	touch = _full(UiTouch.new())
	dark = _full(ColorRect.new())
	dark.color = Color(0, 0, 0, 0)
	hold = _full(Control.new())
	over_ = _full(Control.new())
	tip = UiCard.new()
	over_.add_child(tip)
	curtain = _full(ColorRect.new())
	curtain.color = Color(0.03, 0.03, 0.04, 0.0)
	map = UiMap.new()
	hold.theme = UiLook.theme
	over_.theme = UiLook.theme
	Report.start(main)
	keys_from_settings()
	if main.hero:
		main.hero.died.connect(func() -> void: _fell = 0.0)
		main.hero.rose.connect(func() -> void:
			_fell = -1.0
			if panel == "over": shut())
	get_window().size_changed.connect(fit)
	_begin.call_deferred()

func _idea(main: Main) -> Dictionary:
	var f: String = main.args.get("file", "res://data/game.json")
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else null
	return d if d is Dictionary else {}

## What the game is called.
static func called() -> String: return str(idea.get("name", ProjectSettings.get_setting("application/config/name", "")))

static func theme_name() -> String:
	var n := str(Main.args.get("theme", Save.settings.theme))
	return n if n else str(idea.get("theme", UiLook.FIRST))

func _full(c: Control) -> Control:
	add_child(c)
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c

func _begin() -> void:
	if not _due.is_empty():
		var d := _due
		_due = {}
		curtain.color.a = 1.0
		if d.has("read"): Save.read(d.read)
		else: Save.anew(d.get("slot", 0))
		_open_curtain()
	elif _first and not Main.args.has("quiet") and not Main.args.has("play"): open("title")
	elif not Main.args.has("quiet"): Save.anew()
	_first = false

func _open_curtain() -> void:
	for i in 3: await get_tree().process_frame
	create_tween().tween_property(curtain, "color:a", 0.0, 0.6)

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_PAUSED: Save.leaving()
	if what == NOTIFICATION_EXIT_TREE and map: map.leave()

# ---------------------------------------------------------------- how large everything is

## The picture is 900 units high on a computer. On a phone a unit never gets smaller than a finger can bear (dp=2.6 on the command line plays a phone's glass).
func fit() -> void:
	var w := get_window()
	var s := Vector2(w.size)
	if s.y < 50.0: return
	var dp := float(Main.args.get("dp", 0.0))
	if dp == 0.0 and DisplayServer.is_touchscreen_available(): dp = maxf(DisplayServer.screen_get_scale(), DisplayServer.screen_get_dpi() / 160.0)
	unit = maxf(maxf(s.y / 900.0, 0.55), dp * 0.78) * clampf(float(Save.settings.size), 0.7, 1.6)
	w.content_scale_factor = unit
	_size = w.size

static func size() -> Vector2: return Vector2(it.get_window().size) / unit
static func narrow() -> bool: return size().x < 980.0                  ## one board at a time
static func small() -> bool: return size().x < 700.0 or size().y < 640.0       ## a phone's glass

# ---------------------------------------------------------------- boards

static func add(n: String, script: Script, key := 0, words := "") -> void:
	it.boards[n] = {"script": script, "key": "", "words": words, "panel": null}
	if key:
		_action(n, key, words)
		it.boards[n].key = n

static func get_panel(n: String) -> UiPanel:
	var b: Dictionary = it.boards[n]
	if b.panel == null:
		b.panel = b.script.new()
		b.panel.name = n
		b.panel.visible = false
		it.hold.add_child(b.panel)
		b.panel.start()
	return b.panel

## what: whatever the board wants to know. from: the board Esc goes back to.
static func open(n: String, what: Variant = null, from := "") -> void:
	if not it.boards.has(n): return
	var p := get_panel(n)
	var was := shown.duplicate()
	for q: String in was: if q != n and not q in p.beside: _hide(q)
	it.tip.away()
	panel = n
	shown = [n]
	p.what = what
	p.back = from
	_show(n, not n in was)
	if not narrow():
		for q: String in p.beside:
			shown.append(q)
			_show(q, not q in was)
	if not n in was: Snd.play(p.sound, 0.5)
	if Main.it and Main.it.hands and pauses(): Main.it.hands.drop()

static func _show(n: String, anew: bool) -> void:
	var p := get_panel(n)
	p.visible = true
	p.fresh()
	p.fit()
	if anew: p.come()

static func _hide(n: String) -> void:
	var p: UiPanel = it.boards[n].panel
	if p == null or not p.visible: return
	p.visible = false
	p.gone()

static func shut() -> void:
	if panel == "": return
	var p := get_panel(panel)
	if p.stays: return
	var b := p.back
	Snd.play("close", 0.4)
	close()
	if b: open(b)

## Of the boards that were opened together, this one now stands on a narrow glass.
static func turn_to(n: String) -> void:
	for q: String in shown.duplicate(): _hide(q)
	shown = [n]
	_show(n, true)
	Snd.play("page", 0.4)

## Shut, whatever it is, without going back to the one before.
static func close() -> void:
	for q: String in shown.duplicate(): _hide(q)
	shown.clear()
	panel = ""
	it.tip.away()

static func toggle(n: String) -> void:
	if panel == n: shut()
	elif panel == "" or not get_panel(panel).stays: open(n)

## What a board shows has changed.
static func fresh(n := "") -> void:
	for q: String in shown: if n == "" or q == n: get_panel(q).fresh()

static func is_open() -> String: return panel
static func pauses() -> bool: return panel != "" and get_panel(panel).pauses
static func wants_mouse() -> bool: return panel != ""

static func talk(t: Dictionary) -> void: open("talk", t)
static func shop(s: Dictionary) -> void: open("shop", s)
static func ask(words: String, yes: String, act: Callable) -> void: open("ask", {"words": words, "yes": yes, "act": act}, panel)
static func card(q: Dictionary) -> void: it.tip.lay(q)

## Another look, or another size: everything is made anew.
static func restyle() -> void:
	UiLook.start(theme_name())
	it.hold.theme = UiLook.theme
	it.over_.theme = UiLook.theme
	it.tip.style()
	it.map.style()
	for n: String in it.boards:
		var b: Dictionary = it.boards[n]
		if b.panel == null: continue
		var p: UiPanel = b.panel
		b.panel = null
		var q := get_panel(n)
		q.keep_from(p)
		q.what = p.what
		q.back = p.back
		p.queue_free()
		if n in shown: _show(n, false)

# ---------------------------------------------------------------- what the game says

static func say(text: String, hue := "hud") -> void: if text: it.hud.say(text, hue)
static func head(text: String, words := "") -> void: it.hud.head(text, words)
static func got(name_: String, icon := "", n := 1, kind := "common") -> void: it.hud.got(name_, icon, n, kind)
static func number(at: Vector3, text: String, kind := "hit") -> void: it.hud.number(at, text, kind)
static func prompt(text: String) -> void: it.hud.ask = text
static func goal(text: String, n := 0.0, of := 0.0) -> void: it.hud.aim = {"text": text, "n": n, "of": of}
static func over(won: bool, words: String) -> void: open("over", {"won": won, "words": words})

static func bar(n: String, value: float, most: float, o := {}) -> void:
	if most <= 0.0: bars.erase(n)
	else: bars[n] = [value, most, str(o.get("hue", n))]

static func plate(id: String, o: Dictionary) -> void:
	if o.is_empty(): plates.erase(id)
	else: plates[id] = o

static func mark(id: String, at: Variant = null, kind := "star", words := "") -> void:
	if at == null: marks.erase(id)
	else: marks[id] = {"at": at, "kind": kind, "words": words}

static func zone(n: String, centre: Vector3, r: float, words := "") -> void: zones.append({"name": n, "at": centre, "r": r, "words": words})

# ---------------------------------------------------------------- a new game, a save

## The world is made anew for each, so that nothing of the last one is left in it.
static func play(slot := 0) -> void: _world({"slot": slot})
static func go_on(slot: int) -> void: _world({"read": slot})
static func to_title() -> void:
	Save.leaving()
	Save.began = false
	_first = true
	_world({})

static func _world(due: Dictionary) -> void:
	if due and not Save.began:      # nothing has been played in this one yet
		if panel == "title": it.boards.title.panel.leave()
		close()
		if due.has("read"): Save.read(due.read)
		else: Save.anew(due.slot)
		return
	_due = due
	if Main.by_hand: it.curtain.color.a = 1.0
	else: await it.create_tween().tween_property(it.curtain, "color:a", 1.0, 0.25).finished
	if is_instance_valid(it): it.get_tree().reload_current_scene()

static func leave() -> void:
	Save.leaving()
	Save.save_settings()
	it.get_tree().quit()

# ---------------------------------------------------------------- once a frame

static func step(dt: float) -> void: if it: it._step(dt)

func _step(dt: float) -> void:
	if get_window().size != _size: fit()
	for q: String in shown:
		var p: UiPanel = boards[q].panel
		p.fit()
		p.tick(dt)
	var to := 0.0 if panel == "" else (boards[panel].panel as UiPanel).dark
	_dark = move_toward(_dark, to, dt * 4.0)
	dark.color.a = _dark
	if not pauses(): Save.step(dt)
	_zones()
	if _fell >= 0.0:
		_fell += dt
		if _fell > 2.2 and panel == "":
			_fell = -1.0
			open("over", {"fell": true})
	map.step(dt)
	hud.tick(dt)
	touch.tick(dt)
	tip.tick()
	Report.step(dt)

## Where he comes: the smallest zone round him, the world's (data/worlds.json) or one of Ui.zone.
func _zones() -> void:
	if pauses() or not (Save.began or Main.args.has("quiet")): return
	var p := Main.it.hero.at
	var z := World.zone(p.x, p.z)
	var now := str(z.get("say", ""))
	var words := ""
	var L: Array = z.get("level", [])
	if level and L.size() == 2 and int(L[1]) > 0: words = "Level %d to %d" % [L[0], L[1]]
	var least := float(z.get("r", INF))
	for q in zones:
		if Vector2(p.x - q.at.x, p.z - q.at.z).length() < q.r and q.r < least:
			least = q.r
			now = q.name
			words = q.words
	if now == _in_zone: return
	_in_zone = now
	if now: head(now, words)

static func where() -> String: return it._in_zone

func _input(e: InputEvent) -> void: if e is InputEventMouse: mouse_at = e.position

# ---------------------------------------------------------------- keys

static var words_for := {"forward": "Forward", "back": "Back", "left": "Left", "right": "Right", "sprint": "Sprint", "jump": "Jump", "dodge": "Dodge", "strike": "Strike", "guard": "Guard", "use": "Use", "sneak": "Sneak", "walk": "Walk", "away": "Weapon away"}

static func _action(n: String, key: int, words: String) -> void:
	if words: words_for[n] = words
	if InputMap.has_action(n): return
	InputMap.add_action(n)
	var e := InputEventKey.new()
	e.physical_keycode = key as Key
	InputMap.action_add_event(n, e)

## What is written on the key or button an act lies on: "E", "Tab", "LMB".
static func key_of(n: String) -> String:
	if not InputMap.has_action(n): return ""
	for e in InputMap.action_get_events(n):
		if e is InputEventKey: return key_words(e.physical_keycode)
		if e is InputEventMouseButton: return {1: "LMB", 2: "RMB", 3: "MMB", 8: "M4", 9: "M5"}.get(e.button_index, "Wheel")
	return ""

static func key_words(c: int) -> String:
	var s := OS.get_keycode_string(DisplayServer.keyboard_get_label_from_physical(c as Key) if DisplayServer.get_name() != "headless" else c as Key)
	return {"Escape": "Esc", "Space": "Space", "Quoteleft": "`", "Section": "§"}.get(s, s)

## Another key for an act: a key's code, or a mouse button's with a minus before it. Whatever else lay on it loses it.
static func bind(n: String, code: int) -> void:
	for o: String in words_for:
		if o == n or not InputMap.has_action(o): continue
		for e in InputMap.action_get_events(o): if _code(e) == code: InputMap.action_erase_event(o, e)
	for e in InputMap.action_get_events(n): if e is InputEventKey or e is InputEventMouseButton: InputMap.action_erase_event(n, e)
	if code > 0:
		var k := InputEventKey.new()
		k.physical_keycode = code as Key
		InputMap.action_add_event(n, k)
	elif code < 0:
		var b := InputEventMouseButton.new()
		b.button_index = -code as MouseButton
		InputMap.action_add_event(n, b)
	var all := {}
	for o: String in words_for:
		if not InputMap.has_action(o): continue
		all[o] = 0
		for e in InputMap.action_get_events(o): if all[o] == 0: all[o] = _code(e)
	Save.settings.keys = all

static func _code(e: InputEvent) -> int: return e.physical_keycode if e is InputEventKey else -e.button_index if e is InputEventMouseButton else 0

static var _first_keys := {}

static func keys_from_settings() -> void:
	if _first_keys.is_empty():
		for n: String in words_for: if InputMap.has_action(n): _first_keys[n] = InputMap.action_get_events(n).filter(func(e: InputEvent) -> bool: return e is InputEventKey or e is InputEventMouseButton)
	for n: String in Save.settings.keys:
		if not InputMap.has_action(n): continue
		var had := false
		for e in InputMap.action_get_events(n): if _code(e) == int(Save.settings.keys[n]): had = true
		if had: continue
		for e in InputMap.action_get_events(n): if e is InputEventKey or e is InputEventMouseButton: InputMap.action_erase_event(n, e)
		var c := int(Save.settings.keys[n])
		if c == 0: continue
		var q: InputEvent = InputEventKey.new() if c > 0 else InputEventMouseButton.new()
		if c > 0: q.physical_keycode = c as Key
		else: q.button_index = -c as MouseButton
		InputMap.action_add_event(n, q)

static func keys_as_they_were() -> void:
	Save.settings.keys = {}
	for n: String in _first_keys:
		for e in InputMap.action_get_events(n): if e is InputEventKey or e is InputEventMouseButton: InputMap.action_erase_event(n, e)
		for e: InputEvent in _first_keys[n]: InputMap.action_add_event(n, e)

## Every key and button that no board has taken comes here before the hero gets it. True: it was for the glass.
static func key(e: InputEvent) -> bool: return it != null and it._key(e)

func _key(e: InputEvent) -> bool:
	if e is InputEventScreenTouch: touching = true
	elif e is InputEventMouseMotion and e.device != InputEvent.DEVICE_ID_EMULATION: touching = false
	if e is InputEventMouse and e.device == InputEvent.DEVICE_ID_EMULATION: return true      # a finger is no mouse: touch.gd has already heard it
	if e.is_action_pressed("report") and not e.is_echo():
		Report.toggle()
		return true
	Report.heard_key(e)
	if e.is_action_pressed("menu") or e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_START:
		if e.is_echo(): return true
		if panel: shut()
		else: open("menu")
		return true
	if e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_B and panel:
		shut()
		return true
	if panel and (boards[panel].panel as UiPanel).key(e): return true
	if not e.is_echo():
		for n: String in boards:
			var k: String = boards[n].key
			if k and e.is_action_pressed(k):
				if panel in ["title", "over", "ask"]: return true
				toggle(n)
				return true
		if not pauses():
			for i in 10:
				if e.is_action_pressed("belt_%d" % ((i + 1) % 10)):
					use_belt(i)
					return true
	if panel == "": return false
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_RIGHT:      # with a board open he walks about, and turns the eye with the right button held
		_look = e.pressed
		return true
	if e is InputEventMouseMotion: return not _look
	return e is InputEventMouseButton

var _look := false

static func use_belt(i: int) -> void:
	it.hud.press(i)
	belt_use.call(i)

## How far the eye turns for so much of the mouse, as the settings have it.
static func aimed(d: Vector2) -> Vector2: return d * View.LOOK * float(Save.settings.mouse) * Vector2(1.0, -1.0 if Save.settings.invert else 1.0)

# ---------------------------------------------------------------- what the settings do to the window

static func picture() -> void:
	if Main.args.has("quiet"): return
	var w := it.get_window()
	var full: bool = Save.settings.full and (Main.args.has("full") or not OS.has_feature("editor"))
	if DisplayServer.get_name() != "headless" and not OS.has_feature("mobile") and not OS.has_feature("web"):
		var want := DisplayServer.WINDOW_MODE_FULLSCREEN if full else DisplayServer.WINDOW_MODE_WINDOWED
		if DisplayServer.window_get_mode() != want: DisplayServer.window_set_mode(want)
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, false)
		w.grab_focus()
	Pace.chosen()
