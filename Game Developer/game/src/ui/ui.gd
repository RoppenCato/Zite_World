class_name Ui
extends CanvasLayer
## Everything on the glass. Owner: Glenn. What he sees while he plays: hud.gd (words, prompt, loot) with frames.gd bars.gd plates.gd numbers.gd track.gd mini.gd fanfare.gd; the boards that open over it, one script each; how it all looks: look.gd; the pictures of things: icons.gd.
##
## **What any part of the game may call** (all of it is static, nothing has to be made first):
##   Ui.say("You found a key")                          a line of text that comes and goes;  Ui.say("...", "bad") in the colour of that name (good bad news quest)
##   Ui.head("Dewdrop Glade", "Level 1 to 2")           great words over the middle for a moment
##   Ui.story("You wake in the woods ...")              a slow line of story, low over the middle
##   Ui.got("Iron sword", "sword_00", 1, "rare")        what he picked up: its picture, how many, its rarity. (Bus.got shows an item by itself.)
##   Ui.number(at, "24", "crit")                        a number that rises from a place in the world: hit crit hurt heal xp coin miss. (Bus.hit and Bus.healed draw theirs by themselves.)
##   Ui.prompt("Talk to Edda")                          what E does here;  "" takes it away
##   Ui.mark("cave", at, "cave", "The old mine")        a mark on both maps: quest done area shop train inn way home boss star;  Ui.mark("cave") takes it away. at may be a Callable. (Quests.marks and Folk.waystones are on them by themselves.)
##   Ui.plate("edda", {"at": func(): return p, "name": "Edda", "words": "Smith", "mark": "!"})      a name over a head;  Ui.plate("edda", {}) takes it away. (Mobs.list and Folk.list have theirs by themselves.)
##
## **Boards**  Ui.open("bag")  Ui.shut()  Ui.toggle("bag")  Ui.fresh("bag") when what it shows has changed.  title make menu settings saves reports ask | character book talents bag quests beasts map | talk quest shop trainer waystone over
##   Ui.talk({"who": "Edda", "words": "Smith", "text": "...", "choices": [["Show me your wares", func(): Ui.shop({...}), "coin"], ["Farewell"]]})      a choice: words, deed, sign (an icon's name; may be left out). A deed may give back the next talk
##   Ui.quest("q_slimes", "offer")                      the page of a quest: "offer" (take it or not), "ready" (hand it in, with a pick of pieces), "taken" (only read)
##   Ui.shop({"title": "Edda's smithy", "sells": [{"item": Items.make(...), "cost": 12, "n": 5}, {"id": "food_1", "cost": 3}], "buys": 1.0})      n left out: without end. Beside it stand his bags; what he sold can be bought back
##   Ui.train({"who": "Bram", "level": 8})              what he can learn there: Sheet.can_learn(level)
##   Ui.open("beasts", {"mob": "green_slime"})  {"item": "warrior_hands_04"}  {"find": "gloves 20"}      the Book of Beasts at one creature, at whoever drops a thing, at what is searched (Vera)
##   Ui.open("map", {"mob": "green_slime"})             the map with the grounds of a creature ringed
##   Ui.ask("Throw it away?", "Throw away", func(): ...)
##   Ui.toggle("bag")  the main bag alone;  Ui.bags()  all of them, as Ui.open("bag")
## **A board of one's own**: a script that extends UiPanel (src/ui/panel.gd says how), then  Ui.add("fishing", preload("..."), KEY_K, "Fishing")      opened and shut by its key

const NAMES := {"title": "title", "try": "try_board", "make": "make", "menu": "menu", "settings": "settings", "saves": "saves", "reports": "reports", "ask": "ask", "over": "over",
	"character": "character", "book": "book", "talents": "talent_board", "bag": "bag_board", "quests": "quest_log", "map": "map_board", "beasts": "beasts", "talk": "talk", "quest": "quest_page", "shop": "shop", "craft": "craft", "trainer": "trainer", "waystone": "waystone"}
## board -> [key, words]
const KEYS := {"character": [KEY_C, "Character"], "book": [KEY_P, "Spellbook"], "talents": [KEY_N, "Talents"], "bag": [KEY_B, "Bags"], "quests": [KEY_L, "Quests"], "beasts": [KEY_J, "Book of Beasts"], "map": [KEY_M, "Map"]}
const BAR := [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_0, KEY_MINUS, KEY_EQUAL]
const STAGE := 1700.0                      ## on a wide screen all stands in the middle so many units

static var it: Ui
static var panel := ""                     ## the board that was opened last, "" when none
static var shown: Array[String] = []       ## and all that are open
static var plates := {}
static var marks := {}
static var idea := {}                      ## data/game.json, for the title
static var mouse_at := Vector2.ZERO        ## where the pointer is, in units
static var touching := false
static var unit := 1.0                     ## pixels to a unit
static var place := {"zone": "", "hub": "", "area": ""}      ## where he is, by id
static var _first := true                  ## the game was just opened: the start screen

var hud: UiHud
var map: UiMap
var boards := {}                           ## name -> {"script", "key", "words", "panel"}
var dark: ColorRect
var hold: Control                          ## the boards stand in it
var over_: Control                         ## and the card and what is carried over all
var tip: UiCard
var curtain: ColorRect
var _dark := 0.0
var _size := Vector2i.ZERO
var _fell := -1.0
var _where_t := 0.0
var _told := {}                            ## zone, hub, area: somebody tells of them, so that we need not look

# ---------------------------------------------------------------- set up

static func build(main: Main) -> void:
	it = Ui.new()
	main.add_child(it)
	it._start(main)

func _start(main: Main) -> void:
	layer = 10
	panel = ""
	shown.clear()
	plates.clear()
	marks.clear()
	place = {"zone": "", "hub": "", "area": ""}
	UiMap.start()
	idea = _idea(main)
	for n: String in NAMES:
		var f := "res://src/ui/%s.gd" % NAMES[n]
		if ResourceLoader.exists(f): boards[n] = {"script": load(f), "key": "", "words": "", "panel": null}
	for n: String in KEYS:
		if not boards.has(n): continue
		_action(n, KEYS[n][0], KEYS[n][1])
		boards[n].key = n
		boards[n].words = KEYS[n][1]
	_action("bags", KEY_B | KEY_MASK_SHIFT, "All bags")
	_action("menu", KEY_ESCAPE, "")
	_action("report", KEY_F8, "Tell of a fault")
	_action("plates", KEY_V, "Name plates")
	for i in 12: _action("bar_%d" % (i + 1), BAR[i], "Bar %d" % (i + 1))
	for i in 12: _action("bar2_%d" % (i + 1), BAR[i] | KEY_MASK_SHIFT, "Upper bar %d" % (i + 1))
	fit()
	UiLook.start()
	hud = _full(UiHud.new())
	hud.start()
	dark = _full(ColorRect.new())
	dark.color = Color(0.01, 0.015, 0.05, 0)
	hold = _full(Control.new())
	over_ = _full(Control.new())
	tip = UiCard.new()
	over_.add_child(tip)
	curtain = _full(ColorRect.new())
	curtain.color = Color(0.012, 0.018, 0.05, 0.0)
	map = UiMap.new()
	hold.theme = UiLook.theme
	over_.theme = UiLook.theme
	Report.start(main)
	UiBeastLore.start()
	keys_from_settings()
	Save.about = _about
	var B := Bus.it
	for q: Array in [["bag", [B.got, B.lost, B.worn, B.coins, B.made]], ["character", [B.worn, B.stats_changed, B.level_up, B.made]], ["book", [B.learned, B.level_up, B.talents_changed, B.made, B.bar_changed]], ["talents", [B.talents_changed, B.level_up, B.made]],
			["trainer", [B.learned, B.coins, B.level_up]], ["shop", [B.coins, B.got, B.lost]], ["craft", [B.coins, B.got, B.lost, B.worn, B.level_up]], ["quests", [B.quest, B.made]], ["beasts", [B.felled, B.made]], ["quest", [B.quest]]]:
		var n: String = q[0]
		for s: Signal in q[1]: s.connect(func(_a: Variant = null, _b: Variant = null, _c: Variant = null) -> void: _later(n))
	B.felled.connect(func(u: Unit, _by: Unit) -> void: if u and u.id == "hero": _fell = 0.0)
	B.rose.connect(func() -> void:
		_fell = -1.0
		if panel == "over": close())
	for k: String in ["zone", "hub", "area"]: Signal(Bus.it, k).connect(func(id: String) -> void:
		_told[k] = true
		_now(k, id))
	get_window().size_changed.connect(fit)
	_begin.call_deferred()

func _idea(main: Main) -> Dictionary:
	var f: String = main.args.get("file", "res://data/game.json")
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else null
	return d if d is Dictionary else {}

## What the game is called.
static func called() -> String: return str(idea.get("name", ProjectSettings.get_setting("application/config/name", "")))

## What the list of games says of this one.
static func _about() -> String:
	var z := Zones.one(place.hub if place.hub else place.zone)
	return "%s|%s|%d|%s" % [Sheet.name, Sheet.cls, Sheet.level, z.get("name", "")]

func _full(c: Control) -> Control:
	add_child(c)
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c

func _begin() -> void:
	if _first and not Main.args.has("quiet") and not Main.args.has("play"): open("title")
	elif not Main.args.has("quiet"): Save.anew()
	_first = false

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_PAUSED: Save.leaving()

# ---------------------------------------------------------------- how large everything is

## The picture is 900 units high; the settings make them larger or smaller, but never so large that a board no longer fits.
func fit() -> void:
	var w := get_window()
	var s := Vector2(w.size)
	if s.y < 50.0: return
	unit = clampf(s.y / 900.0 * clampf(float(Save.settings.size), 0.7, 1.6), 0.5, minf(s.x / 1130.0, s.y / 690.0))
	w.content_scale_factor = unit
	UiPointer.fit(s.y)
	_size = w.size

static func size() -> Vector2: return Vector2(it.get_window().size) / unit
## Where all of it stands: the whole glass, or on a very wide one its middle.
static func stage() -> Rect2:
	var g := size()
	var w := minf(g.x, STAGE)
	return Rect2((g.x - w) * 0.5, 0.0, w, g.y)
static func narrow() -> bool: return size().x < 1120.0                 ## one board at a time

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
## A board at the left and one at the right stand together; one in the middle stands alone.
static func open(n: String, what: Variant = null, from := "") -> void:
	n = {"skills": "book", "spellbook": "book", "bags": "bag", "sheet": "character", "log": "quests"}.get(n, n)
	if not it.boards.has(n): return
	var p := get_panel(n)
	var was := shown.duplicate()
	for q: String in was: if q != n and not q in p.beside and not _together(q, n): _hide(q)
	it.tip.away()
	p.what = what
	p.back = from
	if not narrow():
		for q: String in p.beside:
			if q in shown: continue
			shown.append(q)
			get_panel(q).what = null
			_show(q, true)
	shown.erase(n)
	shown.append(n)
	panel = n
	_show(n, not n in was)
	it.hold.move_child(p, -1)
	if not n in was and p.sound: sound(p.sound)
	if Main.it and Main.it.hands and pauses(): Main.it.hands.drop()

static func _together(a: String, b: String) -> bool:
	if narrow(): return false
	var s := [get_panel(a).place, get_panel(b).place]
	return "left" in s and "right" in s

static func _show(n: String, anew: bool) -> void:
	var p := get_panel(n)
	p.visible = true
	p.fresh()
	p.fit()
	if anew: p.come()

static func _hide(n: String) -> void:
	shown.erase(n)
	var p: UiPanel = it.boards[n].panel
	if p == null or not p.visible: return
	p.visible = false
	p.gone()

## Shuts the board that was opened last, with those that came beside it, and goes back to the one before.
static func shut(n := "") -> void:
	if panel == "": return
	if n == "": n = panel
	if not n in shown: return
	var p := get_panel(n)
	if p.stays: return
	var b := p.back
	_hide(n)
	for q: String in p.beside: _hide(q)
	panel = shown[-1] if shown else ""
	it.tip.away()
	sound(p.shuts)
	if b:
		var from: String = get_panel(b).back      # where that one goes back to is not forgotten
		open(b)
		get_panel(b).back = from

## All of them, whatever they are, without going back.
static func close() -> void:
	for q: String in shown.duplicate(): _hide(q)
	shown.clear()
	panel = ""
	it.tip.away()

static func toggle(n: String) -> void:
	if n in shown: shut(n)
	elif panel == "" or not get_panel(panel).stays: open(n, "main" if n == "bag" else null)

## All his bags; the same again shuts them. The main one alone is toggle("bag").
static func bags() -> void:
	if "bag" in shown and get_panel("bag").call("whole"): return shut("bag")
	if panel == "" or not get_panel(panel).stays: open("bag")

## What a board shows has changed: it is laid anew at the end of the frame, once.
static func fresh(n := "") -> void: for q: String in shown: if n == "" or q == n: it._stale[q] = true
var _stale := {}
func _later(n: String) -> void: if n in shown: _stale[n] = true

## Where he is, in words.
static func where() -> String:
	for k: String in ["area", "hub", "zone"]: if place[k]: return str(Zones.one(place[k]).get("name", ""))
	return ""

## Asks a part for something it may not have yet: Ui.maybe(Sheet, "sort_bag"). What it gives, or `or_else`.
static func can(part: Script, what: String) -> bool: return part.has_method(what)
static func maybe(part: Script, what: String, with := [], or_else: Variant = null) -> Variant: return part.callv(what, with) if part.has_method(what) else or_else

static func is_open() -> String: return panel
static func pauses() -> bool: return shown.any(func(q: String) -> bool: return get_panel(q).pauses)
static func wants_mouse() -> bool: return panel != ""

static func talk(t: Dictionary) -> void: open("talk", t)
static func quest(id: String, how := "offer", who := "") -> void: open("quest", {"id": id, "how": how, "who": who})
static func shop(s: Dictionary) -> void: open("shop", s)
static func train(t: Dictionary) -> void: open("trainer", t)
static func ask(words: String, yes: String, act: Callable, no := "No") -> void: open("ask", {"words": words, "yes": yes, "act": act, "no": no, "was": shown.duplicate()}, "")
## A sound of the boards: ui_<name> in sounds/index.json (Melvin, SD): click hover tab open close bag_open book_open page map_open talk drag drop buy unequip error ... What Bus tells of (a level, a find, coins, quests, wearing, a talent) is Score's.
static func sound(n: String, loud := 0.6) -> void: if n: Snd.play("ui_" + n, loud)
static func card(q: Dictionary) -> void: it.tip.lay(q)

# ---------------------------------------------------------------- what the game says

static func say(text: String, hue := "hud") -> void: if text: it.hud.say(text, hue)
static func head(text: String, words := "") -> void: it.hud.head(text, words)
static func story(text: String) -> void: it.hud.story(text)
static func got(name_: String, icon := "", n := 1, kind := "common") -> void: it.hud.got(name_, icon, n, kind)
static func number(at: Vector3, text: String, kind := "hit") -> void: it.hud.numbers.put(at, text, kind)
static func prompt(text: String) -> void: it.hud.ask = text
static func over(won: bool, words: String) -> void: open("over", {"won": won, "words": words})
static func goal(_text: String, _n := 0.0, _of := 0.0) -> void: pass           ## the starter's; goes with src/goal.gd

static func plate(id: String, o: Dictionary) -> void:
	if o.is_empty(): plates.erase(id)
	else: plates[id] = o

static func mark(id: String, at: Variant = null, kind := "star", words := "") -> void:
	if at == null: marks.erase(id)
	else: marks[id] = {"at": at, "kind": kind, "words": words}

# ---------------------------------------------------------------- a new game, a save

## A save is opened, or a new hero is made: behind the curtain, in the world that stands.
static func go_on(slot: int) -> void: _behind(func() -> void:
	if not Save.read(slot):
		say("This game cannot be opened", "bad")
		return to_title()
	close())

## A new hero steps into the world. slot: where he is kept.
static func begin(slot: int, name_: String, cls: String, look: Dictionary) -> void: _behind(func() -> void:
	close()
	it.hud.hush()
	Save.anew(slot)
	Sheet.make(name_, cls, look)
	Sheet.made = true
	Bus.it.made.emit()
	Combat.left_with(1e9, 1e9 if Combat.hero.power_kind == "mana" else 0.0)      # whole: Save.anew has set him as he was before he was anybody
	Save.write(slot)
	it.create_tween().tween_callback(func() -> void: story("You wake in the woods with a splinter of the Zite in your hand, and it glows.")).set_delay(1.6))

## Everything as it was when the game was opened.
static func play(slot := 0) -> void: _behind(func() -> void:
	close()
	Save.anew(slot))

static func to_title() -> void: _behind(func() -> void:
	Save.leaving()
	Save.began = false
	close()
	open("title"))

static func _behind(act: Callable) -> void:
	var c := it.curtain
	if Main.by_hand or Main.args.has("quiet"): return act.call()
	await it.create_tween().tween_property(c, "color:a", 1.0, 0.2).finished
	act.call()
	for i in 4: await it.get_tree().process_frame
	it.create_tween().tween_property(c, "color:a", 0.0, 0.6)

static func leave() -> void:
	Save.leaving()
	Save.save_settings()
	it.get_tree().quit()

# ---------------------------------------------------------------- once a frame

static func step(dt: float) -> void: if it: it._step(dt)

func _step(dt: float) -> void:
	if get_window().size != _size: fit()
	if _stale:
		for q: String in _stale: if q in shown: get_panel(q).fresh()
		_stale.clear()
	for q: String in shown.duplicate():
		if not q in shown: continue
		var p: UiPanel = boards[q].panel
		p.fit()
		p.tick(dt)
	var to := 0.0
	for q: String in shown: to = maxf(to, (boards[q].panel as UiPanel).dark)
	_dark = move_toward(_dark, to, dt * 6.0)
	dark.color.a = _dark
	if not pauses(): Save.step(dt)
	_places(dt)
	if _fell >= 0.0:
		_fell += dt
		if _fell > 1.8 and panel != "over" and boards.has("over"):
			_fell = -1.0
			close()
			open("over", {"fell": true})
	hud.tick(dt)
	UiPointer.tick(dt)
	tip.tick()
	UiScrolls.tick(dt)
	Report.step(dt)

## Where he comes. The world and its people tell it (Bus.zone, hub, area); until they do it is looked up twice a second.
func _places(dt: float) -> void:
	_where_t -= dt
	if _where_t > 0.0 or not (Save.began or Main.args.has("quiet")) or Main.it.hero == null: return
	_where_t = 0.5
	var p := Main.it.hero.at
	if not _told.has("zone"): _now("zone", Zones.at(p.x, p.z))
	if not _told.has("hub"): _now("hub", str(Zones.hub_at(p.x, p.z).get("id", "")))
	if not _told.has("area"): _now("area", str(Zones.area_at(p.x, p.z).get("id", "")))

func _now(k: String, id: String) -> void:
	if place[k] == id: return
	place[k] = id
	if id == "" or "title" in shown or "make" in shown: return
	var q := Zones.one(id)
	if q.is_empty(): return
	match k:
		"zone": hud.head(q.name, "Level %d to %d" % [q.levels[0], q.levels[1]] if int(q.levels[0]) != int(q.levels[1]) else "")
		"hub": hud.head(q.name, "")
		"area":
			var lo := 99
			var hi := 0
			for m: Dictionary in q.get("mobs", []):
				lo = mini(lo, int(m.levels[0]))
				hi = maxi(hi, int(m.levels[1]))
			hud.sub(q.name, "Level %d to %d" % [lo, hi] if hi > lo else "Level %d" % hi if hi else "Lair" if q.has("boss") else "")

## The mouse, before any board has it. He runs and steers on while boards are open: while a button that went down in the world is held the whole mouse is the hands', for the pointer is hidden then and lies on
## whichever board is in the middle; and the right button, pressed on a board where it does nothing (takes_right), turns the eye there too. All else goes Godot's own way through the boards.
func _input(e: InputEvent) -> void:
	if not e is InputEventMouse: return
	var h: Hands = Main.it.hands if Main.it else null
	if h == null or not h._hid: mouse_at = e.position
	if h == null or pauses(): return
	var b: int = e.button_index if e is InputEventMouseButton else 0
	if b > MOUSE_BUTTON_MIDDLE: return
	if not _held(h):
		if b != MOUSE_BUTTON_RIGHT or not e.pressed or not over_glass(e.position) or UiScrolls.place >= 0 or get_viewport().gui_is_dragging() or _takes_right(hold, e.position): return
		_on_board = true
		tip.away()
	h.event(e)
	if _on_board and b == MOUSE_BUTTON_RIGHT and not e.pressed:
		_on_board = false
		h.click_right = null      # let go at once it is no click on whoever stands behind the board
	get_viewport().set_input_as_handled()
var _on_board := false                     ## the right button went down on a board

static func _held(h: Hands) -> bool: return h.call("holds") if h.has_method("holds") else h._down[0] > 0.0 or h._down[1] > 0.0

## Whether something at that point of the glass has a use for the right button: a control says so by  func takes_right(p: Vector2) -> bool  (p on the glass).
static func _takes_right(c: Control, p: Vector2) -> bool:
	if not c.visible or c.clip_contents and not c.get_global_rect().has_point(p): return false
	for q in c.get_children(): if q is Control and _takes_right(q, p): return true
	return c.has_method("takes_right") and c.get_global_rect().has_point(p) and c.call("takes_right", p)

# ---------------------------------------------------------------- keys

static var words_for := {"forward": "Forward", "back": "Back", "left": "To the left", "right": "To the right", "jump": "Jump", "dodge": "Dodge", "use": "Use, talk", "next": "Next enemy", "attack": "Nearest enemy, attack", "autorun": "Run by itself", "mount": "Mount", "sit": "Sit", "home": "Homeward Charm"}

## A key with Shift is its code with KEY_MASK_SHIFT.
static func _action(n: String, key: int, words: String) -> void:
	if words: words_for[n] = words
	if InputMap.has_action(n): return
	InputMap.add_action(n)
	InputMap.action_add_event(n, _event(key))

static func _event(code: int) -> InputEvent:
	if code < 0:
		var b := InputEventMouseButton.new()
		b.button_index = -code as MouseButton
		return b
	var e := InputEventKey.new()
	e.physical_keycode = (code & KEY_CODE_MASK) as Key
	e.shift_pressed = code & KEY_MASK_SHIFT != 0
	e.ctrl_pressed = code & KEY_MASK_CTRL != 0
	e.alt_pressed = code & KEY_MASK_ALT != 0
	return e

static func code_of(e: InputEvent) -> int:
	if e is InputEventMouseButton: return -e.button_index
	if not e is InputEventKey: return 0
	return int(e.physical_keycode) | (KEY_MASK_SHIFT if e.shift_pressed else 0) | (KEY_MASK_CTRL if e.ctrl_pressed else 0) | (KEY_MASK_ALT if e.alt_pressed else 0)

## What is written on the key or button an act lies on: "E", "Tab", "LMB", "Shift 1".
static func key_of(n: String) -> String:
	if not InputMap.has_action(n): return ""
	for e in InputMap.action_get_events(n):
		if e is InputEventKey or e is InputEventMouseButton: return code_words(code_of(e))
	return ""

static func code_words(c: int) -> String:
	if c == 0: return ""
	if c < 0: return {1: "LMB", 2: "RMB", 3: "MMB", 8: "M4", 9: "M5"}.get(-c, "Wheel")
	return ("Shift " if c & KEY_MASK_SHIFT else "") + ("Ctrl " if c & KEY_MASK_CTRL else "") + ("Alt " if c & KEY_MASK_ALT else "") + key_words(c & KEY_CODE_MASK)

static func key_words(c: int) -> String:
	var k := DisplayServer.keyboard_get_label_from_physical(c as Key) if DisplayServer.get_name() != "headless" else c as Key
	var s := OS.get_keycode_string(k)
	return {"Escape": "Esc", "Quoteleft": "`", "Section": "§", "Plus": "+", "Minus": "-", "Equal": "=", "Comma": ",", "Period": ".", "Slash": "/", "Backslash": "\\", "Acute": "´", "Apostrophe": "'", "Semicolon": ";", "Bracketleft": "[", "Bracketright": "]", "Asterisk": "*", "Less": "<", "PageUp": "PgUp", "PageDown": "PgDn", "Delete": "Del", "Insert": "Ins", "CapsLock": "Caps"}.get(s, s if s.length() != 1 or k < 128 else String.chr(k))

static func _is_ours(e: InputEvent) -> bool: return e is InputEventKey or e is InputEventMouseButton

## Another key for an act: a key's code, or a mouse button's with a minus before it. Whatever else lay on it loses it.
static func bind(n: String, code: int) -> void:
	for o: String in words_for:
		if o == n or not InputMap.has_action(o): continue
		for e in InputMap.action_get_events(o): if code_of(e) == code: InputMap.action_erase_event(o, e)
	for e in InputMap.action_get_events(n): if _is_ours(e): InputMap.action_erase_event(n, e)
	if code: InputMap.action_add_event(n, _event(code))
	var all := {}      # only what is not as it came: when the game moves a key later, that reaches him all the same
	for o: String in words_for: if InputMap.has_action(o) and _code(InputMap.action_get_events(o)) != _code(_first_keys.get(o, [])): all[o] = _code(InputMap.action_get_events(o))
	Save.settings.keys = all

static func _code(events: Array) -> int:
	for e: InputEvent in events: if code_of(e): return code_of(e)
	return 0

static var _first_keys := {}

static func keys_from_settings() -> void:
	if _first_keys.is_empty():
		for n: String in words_for: if InputMap.has_action(n): _first_keys[n] = InputMap.action_get_events(n).filter(_is_ours)
	var his := {}      # once one changed key wrote all of them down
	for n: String in Save.settings.keys: if int(Save.settings.keys[n]) != _code(_first_keys.get(n, [])): his[n] = int(Save.settings.keys[n])
	Save.settings.keys = his
	for n: String in his:      # what he chose himself goes before whatever the game lays there
		for o: String in words_for: if InputMap.has_action(o) and not his.has(o):
			for e in InputMap.action_get_events(o): if his[n] and code_of(e) == his[n]: InputMap.action_erase_event(o, e)
	for n: String in his:
		if not InputMap.has_action(n): continue
		var c := int(his[n])
		if InputMap.action_get_events(n).any(func(e: InputEvent) -> bool: return code_of(e) == c): continue
		for e in InputMap.action_get_events(n): if _is_ours(e): InputMap.action_erase_event(n, e)
		if c: InputMap.action_add_event(n, _event(c))

static func keys_as_they_were() -> void:
	Save.settings.keys = {}
	for n: String in _first_keys:
		for e in InputMap.action_get_events(n): if _is_ours(e): InputMap.action_erase_event(n, e)
		for e: InputEvent in _first_keys[n]: InputMap.action_add_event(n, e)

## Every key and button that no board has taken comes here before the hero gets it. True: it was for the glass.
static func key(e: InputEvent) -> bool: return it != null and it._key(e)

func _key(e: InputEvent) -> bool:
	if e.is_action_pressed("report"):
		if not e.is_echo(): Report.toggle()
		return true
	Report.heard_key(e)
	if UiScrolls.place >= 0 and (e.is_action_pressed("menu") or e is InputEventMouseButton and e.pressed and e.button_index <= MOUSE_BUTTON_RIGHT):      # it is put away, and nothing else happens
		UiScrolls.away()
		return true
	if e.is_action_pressed("menu"):
		if not e.is_echo(): _esc()
		return true
	for q: String in shown.duplicate(): if (boards[q].panel as UiPanel).key(e): return true
	if e is InputEventKey and e.pressed and not e.echo:
		for n: String in boards:
			var k: String = boards[n].key
			if k and e.is_action_pressed(k, false, true):
				if pauses(): return true
				toggle(n)
				return true
		if e.is_action_pressed("bags", false, true):
			if not pauses(): bags()
			return true
		if not pauses():
			for i in 24:
				if e.is_action_pressed(("bar_%d" % (i + 1)) if i < 12 else ("bar2_%d" % (i - 11)), false, true):
					hud.bars.use(i)
					return true
			if e.is_action_pressed("plates", false, true):
				Save.settings.plates = not Save.settings.plates
				return true
	if pauses(): return true
	return e is InputEventMouseButton and over_glass(e.position)

## Esc: the boards first, then the target, then the menu.
func _esc() -> void:
	if pauses(): return shut()
	if panel and get_panel(panel).back: return shut()
	if panel:
		sound("close")
		return close()
	if Combat.target: return Combat.aim_at(null)
	open("menu")

## Whether a point lies on a board (what is pressed there is not meant for the world).
static func over_glass(p: Vector2) -> bool: return shown.any(func(q: String) -> bool: return get_panel(q).covers(p))

## How far the eye turns for so much of the mouse, as the settings have it.
static func aimed(d: Vector2) -> Vector2: return d * View.LOOK * float(Save.settings.mouse) * Vector2(1.0, -1.0 if Save.settings.invert else 1.0)

# ---------------------------------------------------------------- what the settings do to the window

static func picture() -> void:
	if Main.args.has("quiet"): return
	var w := it.get_window()
	var full: bool = Save.settings.full and (Main.args.has("full") or not OS.has_feature("editor"))
	if DisplayServer.get_name() != "headless":
		var want := DisplayServer.WINDOW_MODE_FULLSCREEN if full else DisplayServer.WINDOW_MODE_WINDOWED
		if DisplayServer.window_get_mode() != want: DisplayServer.window_set_mode(want)
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, false)
		w.grab_focus()
	Pace.chosen()
