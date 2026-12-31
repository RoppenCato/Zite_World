class_name UiHud
extends Control
## What he sees while he plays. The parts stand beside this file: plates.gd (names over heads), numbers.gd (what a blow did), vitals.gd (his health and rage or mana beside him), frames.gd (his target, the boss, their casts and auras), bars.gd (his bars, his own cast, swing and charges),
## track.gd (quests at the side), mini.gd (the small map), fanfare.gd (a level, a great find). Here: words, loot, the prompt, and what Bus tells. Owner: Glenn.

var ask := ""                       ## what E does here
var unseen := false                 ## nothing on the glass at all, for a picture
var plates: UiPlates
var numbers: UiNumbers
var frames: UiFrames
var bars: UiBars
var track: UiTrack
var mini: UiMini
var vitals: UiVitals
var still := false                  ## a scene plays (the little dragon comes out of its egg): whatever is to be told waits until it is over
var fan: UiFanfare
var above: Control                  ## lies over the boards: what is told while one of them covers the place where it is told else

var _said: Array = []               ## {text, hue, t}
var _got: Array = []                ## {name, icon, n, kind, t}
var _head := {}
const LOW := 0.785                 ## where a key is told: under his feet, over the bar; not across him
var _did := {}                      ## the first steps he has taken already (see _lesson)
var _ran := 0.0                      ## so long he has run on without a rest
var _sub := {}
var _story := {}
var _told := {}                     ## what a boss says: {name, text, t, for}
var _quiet := 0.0                   ## 1: a boss has his bar, and no name of a place comes
var _boss_name := ""
var _ask_a := 0.0
var _ask_was := ""
var _t := 0.0

func start() -> void:
	vitals = _part(UiVitals.new())      # under the names
	plates = _part(UiPlates.new())
	numbers = _part(UiNumbers.new())
	track = _part(UiTrack.new())
	mini = _part(UiMini.new())
	frames = _part(UiFrames.new())
	bars = _part(UiBars.new())
	fan = _part(UiFanfare.new())
	above = Control.new()
	above.mouse_filter = Control.MOUSE_FILTER_IGNORE
	above.draw.connect(_over_board)
	var B := Bus.it
	B.refused.connect(func(why: String) -> void:
		say(why, "bad")
		Ui.sound("no_mana" if "mana" in why or "rage" in why else "not_ready" if "ready" in why else "error", 0.5))
	B.got.connect(_item)
	B.coins.connect(func(n: int, _all: int) -> void: if n > 0: got("coins", "coin", n, "coin"))
	B.xp.connect(func(n: int, _why: String) -> void:
		if n > 0 and Combat.hero: numbers.put(Combat.hero.head() + Vector3(0, 0.3, 0), "+%s xp" % UiLook.num(n), "xp"))
	B.learned.connect(func(id: String, rank: int) -> void:
		_learnt(str(Rules.ability(id).get("name", id)) + (" %d" % rank if rank > 1 else "")))
	B.quest.connect(_quest)
	B.waystone.connect(func(id: String) -> void: say("The waystone of %s knows you now" % Zones.one(id).get("name", id), "news"))

## Many at once are one line: "Learnt: Charge, Open Wounds and 5 more".
func _learnt(n: String) -> void:
	for q: Dictionary in _said:
		if q.has("learnt") and q.t < 0.6:
			q.learnt.append(n)
			var l: Array = q.learnt
			q.text = "Learnt: " + (", ".join(l) if l.size() < 4 else "%s, %s and %d more" % [l[0], l[1], l.size() - 2])
			return
	say("Learnt: " + n, "good")
	_said[-1].learnt = [n]

func _part(c: Control) -> Control:
	add_child(c)
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if c.has_method("start"): c.call("start")
	return c

# ---------------------------------------------------------------- what is told

func say(text: String, hue: String) -> void:
	var who := _boss_who(text)
	if who:
		_told = {"name": who, "text": text, "t": 0.0, "for": 2.4 + text.length() * 0.055}
		return
	for q: Dictionary in _said:
		if q.text == text and q.t < 2.5:
			q.t = 0.15
			return
	_said.append({"text": text, "hue": hue, "t": 0.0})
	if _said.size() > 5: _said.erase(_said.filter(func(q: Dictionary) -> bool: return not q.has("for"))[0])

## Nothing of what was said before hangs in the world he steps into.
func hush() -> void:
	_said.clear()
	_got.clear()
	_head = {}
	_sub = {}
	_story = {}
	_did = {}
	fan.hush()

## Whose words these are, when a boss says them (Mobs.says: "King Gloop: Bloop."); "": nobody's.
func _boss_who(text: String) -> String:
	for u in Mobs.list: if u.rank == "boss" and text.begins_with(u.name.get_slice(",", 0) + ": "): return u.name.get_slice(",", 0)
	return _boss_name if _boss_name and text.begins_with(_boss_name + ": ") else ""      # his last ones

func got(name_: String, icon: String, n: int, kind: String) -> void:
	for g: Dictionary in _got:
		if g.name == name_ and g.t < 3.0:
			g.n += n
			g.t = minf(g.t, 0.2)
			return
	_got.append({"name": name_, "icon": icon, "n": n, "kind": kind, "t": 0.0})
	if _got.size() > 7: _got.pop_front()

func _item(i: Dictionary, n: int) -> void:
	if i.is_empty() or n <= 0: return      # only moved about in the bags
	var kind := str(i.get("rarity", "common"))
	got(str(i.get("name", "")), str(i.get("icon", i.get("id", ""))), n, kind)
	for g: Dictionary in _got: if g.name == i.get("name", ""): g["up"] = UiBagTools.better(i)
	if kind in ["epic", "legendary"]: fan.found(i)

func head(text: String, words: String) -> void: _head = {"text": text, "words": words, "t": 0.0}
func sub(text: String, words: String) -> void: _sub = {"text": text, "words": words, "t": 0.0}
func story(text: String) -> void: _story = {"text": text, "t": 0.0, "for": 3.0 + text.length() * 0.065}

func _quest(id: String, state: String) -> void:
	var q: Dictionary = UiQuestTools.row(id)
	var n := str(q.get("name", id))
	match state:
		"taken": say("Quest: %s" % n, "quest")
		"ready": if UiQuestTools.leads(id).begins_with("Done"): say("%s: %s" % [n, UiQuestTools.leads(id).to_lower().left(4) + UiQuestTools.leads(id).substr(4)], "quest")
		"done": say("%s is done" % n, "quest")
		"step":
			var l := UiQuestTools.last_step(id)
			if l: say(l, "quest")

# ---------------------------------------------------------------- once a frame

func tick(dt: float) -> void:
	_t += dt
	still = DawnScene.phase != ""
	var on: bool = not unseen and not "title" in Ui.shown and not "make" in Ui.shown and (Save.began or Main.args.has("quiet")) and Main.it.hero != null
	visible = on or _said.size() > 0
	for c: Control in [plates, numbers, track, mini, vitals, frames, bars, fan]: c.visible = on
	if not still: _tells(dt)
	_learns(dt)
	if ask != "": _ask_was = ask
	_ask_a = move_toward(_ask_a, 1.0 if ask != "" and Ui.panel == "" else 0.0, dt * 9.0)
	if on:
		plates.tick(dt)
		numbers.tick(dt)
		vitals.tick(dt)
		frames.tick(dt)
		bars.tick(dt)
		track.tick(dt)
		mini.tick(dt)
		fan.tick(dt)
	queue_redraw()

## The words, the names of places, what he got: each has its time.
func _tells(dt: float) -> void:
	for q: Dictionary in _said: if not _holds(q): q.t += dt
	_said = _said.filter(func(q: Dictionary) -> bool: return q.t < _long(q))
	_news()
	for q: Dictionary in _got: q.t += dt
	while _got and _got[0].t > 5.0: _got.pop_front()
	_quiet = move_toward(_quiet, 1.0 if frames.boss() else 0.0, dt / 0.3)
	if frames.boss(): _boss_name = frames._boss.name.get_slice(",", 0)
	if _quiet >= 1.0:      # he alone is to be seen
		_head = {}
		_sub = {}
	if _told:
		_told.t += dt
		if _told.t > _told.for: _told = {}
	if _head and not fan.busy():      # one great thing at a time
		_head.t += dt
		if _head.t > 4.0: _head = {}
	elif _sub:
		_sub.t += dt
		if _sub.t > 3.0: _sub = {}
	if _story and not Ui.pauses():
		_story.t += dt
		if _story.t > _story.for: _story = {}

static func _long(q: Dictionary) -> float: return q.get("for", 3.2)

## What he shall be told once (Sheet.news: points that came back, a hand that could not be emptied): one after the other, each as long as one reads at it, and only in a quiet moment.
func _news() -> void:
	if Sheet.news.is_empty() or not bars.visible or Combat.hero == null or Combat.hero.in_fight or frames.boss() or _told or fan.busy() or place_area().has_area() or _story: return
	if _said.any(func(q: Dictionary) -> bool: return q.has("for")): return
	var l: String = Sheet.news.pop_front()
	_said.append({"text": l, "hue": "news", "t": 0.0, "for": 3.0 + l.length() * 0.06})

## A place in the world on the glass, or null when it is behind the eye or far beside it.
static func on_glass(p: Vector3) -> Variant:
	var c := View.cam
	if c == null or c.is_position_behind(p): return null
	var q := c.unproject_position(p)
	return q if Rect2(Vector2.ZERO, Ui.size()).grow(80.0).has_point(q) else null

## What can be struck and is no foe (a crystal of the Dawn Stair, the post in the yard): it has a name, no level and no life to be seen.
static func thing(u: Unit) -> bool: return u.has_method("lives_on") or u is PracticeDummy and not (u as PracticeDummy).mortal

## The colour a level has beside his own: red orange yellow green grey.
static func danger(l: int) -> Color:
	var d := l - Sheet.level
	return Color("ff4b3a") if d > 4 else Color("ff9440") if d > 2 else Color("ffe05a") if d > -3 else Color("74db62") if d > -6 - Sheet.level / 10 else Color("a9adb8")

func _draw() -> void:
	if unseen: return
	var s := Ui.stage()
	var mid := s.get_center().x
	if bars.visible and not still:
		_places(mid, s)
		_loot(s)
	if bars.visible:
		_prompt(mid, s)
		_teach(mid, s)
	if not still and not covered().has_area(): _lines(mid, s)
	above.queue_redraw()
	if bars.visible: _boss_words(mid, s)
	Report.draw(self, Ui.size().x)

## Where the name of a place stands now: no name over a head lies there.
func place_area() -> Rect2:
	var q := _head if _head else _sub
	if still or q.is_empty() or fan.busy() and q == _head or _quiet > 0.9: return Rect2()
	var big := q == _head
	var s := Ui.stage()
	var w := maxf(minf(760.0, UiLook.wide(q.text, 46 if big else 28, UiLook.title)), UiLook.wide(str(q.words), 19, UiLook.soft)) + 16.0
	return Rect2(s.get_center().x - w * 0.5, s.size.y * 0.235 - (40.0 if big else 26.0), w, (104.0 if q.words else 72.0) if big else 60.0 if q.words else 34.0)

func _places(mid: float, s: Rect2) -> void:
	var q := _head if _head else _sub
	if q and not (fan.busy() and q == _head):
		var t: float = q.t
		var big := q == _head
		var a := clampf(t * 5.0, 0.0, 1.0) * clampf(((4.0 if big else 3.0) - t) * 1.4, 0.0, 1.0) * (1.0 - _quiet)
		var y := s.size.y * 0.235
		var size_ := 46 if big else 28
		draw_texture_rect(UiLook.pic("strip"), Rect2(mid - 430.0, y - 80.0, 860.0, 160.0), false, Color(1, 1, 1, 0.72 * a))
		UiLook.write_in(self, q.text, Vector2(mid, y), 760.0, size_, UiLook.hue("head", a), UiLook.title, 0.5, 3.5)
		if big: UiLook.put(self, "rule", Vector2(mid, y + 22.0), 320.0, Color(1, 1, 1, a))
		if q.words: UiLook.write(self, q.words, Vector2(mid, y + (48.0 if big else 24.0)), 19 if big else 17, UiLook.hue("hud", a), UiLook.soft, 0.5, 2.5)
	if _story and not Ui.pauses():
		var t: float = _story.t
		var a := clampf(t * 1.6, 0.0, 1.0) * clampf((float(_story.for) - t) * 1.2, 0.0, 1.0)
		var whole := UiLook.wide(_story.text, 24, UiLook.title)
		var l := UiLook.broken(_story.text, 780.0 if whole <= 780.0 else maxf(whole / ceilf(whole / 780.0) + 40.0, 300.0), 24, UiLook.title)      # its lines about as long as each other
		var y := s.size.y * 0.585
		draw_texture_rect(UiLook.pic("strip"), Rect2(mid - 520.0, y - 62.0, 1040.0, 90.0 + l.size() * 34.0), false, Color(1, 1, 1, 0.8 * a))
		for q2 in l:
			UiLook.write(self, q2, Vector2(mid, y), 24, UiLook.hue("head", a), UiLook.title, 0.5, 3.0)
			y += 32.0

func _loot(s: Rect2) -> void:
	var y := s.size.y - 190.0
	for i in range(_got.size() - 1, -1, -1):
		var q: Dictionary = _got[i]
		var come := clampf(q.t * 9.0, 0.0, 1.0)
		var a := come * clampf((5.0 - q.t) * 1.5, 0.0, 1.0)
		var coin: bool = q.kind == "coin"
		var words: String = "+%s" % UiLook.num(q.n) if coin else q.name if q.n < 2 else "%s  x%d" % [q.name, q.n]
		var c: Color = UiLook.hue("coin") if coin else UiLook.legible(Items.COLOURS.get(q.kind, UiLook.hue(q.kind)), false)
		var w := UiLook.wide(words, 17, UiLook.strong) + 62.0
		var r := Rect2(s.position.x + 14.0 - (1.0 - come) * 30.0, y, w, 40.0)
		UiLook.lay(self, "plate", r, a)
		if not coin and q.kind != "common": draw_rect(Rect2(r.position.x + 44.0, r.end.y - 4.0, w - 56.0, 1.5), Color(c, a * 0.8))
		if coin: UiCoins.coin(self, Vector2(r.position.x + 23.0, y + 20.0), 26.0)
		else:
			Icons.draw(self, q.icon, Rect2(r.position + Vector2(6, 4), Vector2(32, 32)), Color(1, 1, 1, a))
			UiBox.nine(get_canvas_item(), "cell_rim", Rect2(r.position + Vector2(5, 3), Vector2(34, 34)), Color(c, a))
			if q.get("up", false): UiCells.arrow(self, r.position + Vector2(11, 10), 8.0, a)
		UiLook.write(self, words, Vector2(r.position.x + 48.0, y + 26.0), 17, Color(c, a), UiLook.strong, 0.0, 1.5)
		y -= 45.0

## What nobody has told him yet, one at a time, each only until he has done it once (Robin's keys of 2026-12-30): to strike, to choose the next, to dodge what is told on the ground, to run by himself. [key or "", words]
func _lesson() -> Array:
	if Sheet.level > 3 or Ui.panel != "" or ask != "" or Combat.hero == null or Combat.hero.dead or Combat.hero.cast: return []
	if not _did.has("dodge") and Main.it.hero.dash_wait <= 0.0 and _told_blow(): return [Ui.key_of("dodge"), "dodge out of the red"]
	var foe := Combat.nearest(14.0)
	if foe and not _did.has("strike"): return ["", "Right click a foe to attack it"]
	if foe and not _did.has("next") and (Combat.target == null or Combat.target.dead or Combat.hero.in_fight and _near(14.0) > 1): return [Ui.key_of("next"), "chooses the next foe"]
	if not _did.has("autorun") and _ran > 5.0 and not Combat.hero.in_fight and Sheet.level < 3: return [_button_of("autorun"), "keeps you running"]
	return []

static func _near(r: float) -> int: return Mobs.list.filter(func(u: Unit) -> bool: return u.foe and not u.dead and u.at.distance_to(Combat.hero.at) < r).size()
## A red shape lies on the ground near him.
static func _told_blow() -> bool: return Mobs.list.any(func(u: Unit) -> bool: return u is Mob and (u as Mob).move and (u as Mob).d < 9.0 and (u as Mob).move._ends.any(func(h: Fx.Handle) -> bool: return h and h.one and h.one.id.begins_with("mark_")))
## The button of the mouse that does it, before any key.
static func _button_of(n: String) -> String:
	for e in InputMap.action_get_events(n): if e is InputEventMouseButton: return "Mouse%d" % (e.button_index if e.button_index < 8 else e.button_index - 4)
	return Ui.key_of(n)

## What he has done by himself needs no telling.
func _learns(dt: float) -> void:
	if Combat.hero == null or Main.it.hero == null: return
	var I := Main.it.hands
	if Does.attacking and Combat.target and Combat.target.foe: _did.strike = true
	if I.next or Input.is_action_just_pressed("next"): _did.next = true
	if Main.it.hero.dash_wait > 0.0: _did.dodge = true
	if I.autorun: _did.autorun = true
	_ran = _ran + dt if I.run.y > 0.8 and not I.autorun else 0.0

func _teach(mid: float, s: Rect2) -> void:
	if _ask_a > 0.01: return
	var l := _lesson()
	if l.is_empty(): return
	var kw := UiLook.key(self, l[0], Vector2.ZERO, 1.0, true) + 10.0 if l[0] else 0.0
	var w := UiLook.wide(l[1], 18, UiLook.strong) + kw + 32.0
	var r := Rect2(roundf(mid - w * 0.5), roundf(s.size.y * LOW - 20.0), w, 40.0)
	UiLook.lay(self, "plate", r)
	if l[0]: UiLook.key(self, l[0], Vector2(r.position.x + 16.0 + (kw - 10.0) * 0.5, r.get_center().y))
	UiLook.write(self, l[1], Vector2(r.position.x + 16.0 + kw, r.get_center().y + 6.0), 18, UiLook.hue("hud"), UiLook.strong)

## What E does, over the thing itself when somebody says where it is, else low over the middle.
func _prompt(mid: float, s: Rect2) -> void:
	if _ask_a <= 0.01: return
	var k := Ui.key_of("use")
	var kw := UiLook.key(self, k, Vector2.ZERO, 1.0, true) + 10.0 if k else 0.0
	var w := UiLook.wide(_ask_was, 18, UiLook.strong) + kw + 32.0
	var at := Vector2(mid, s.size.y * LOW)
	var r := Rect2(at.x - w * 0.5, at.y - 20.0, w, 40.0).abs()
	r.position = r.position.round()
	UiLook.lay(self, "plate", r, _ask_a)
	if k: UiLook.key(self, k, Vector2(r.position.x + 16.0 + (kw - 10.0) * 0.5, r.get_center().y), _ask_a)
	UiLook.write(self, _ask_was, Vector2(r.position.x + 16.0 + kw, r.get_center().y + 6.0), 18, UiLook.hue("hud", _ask_a), UiLook.strong)

## Where what is told begins: high in the picture, under whatever great thing stands there; never in the middle, where he looks at whom he talks to or fights.
func _lines_top() -> float:
	if frames.boss(): return frames.boss_end() + 42.0
	var A := fan.area() if fan.busy() else place_area()
	return A.end.y + 24.0 if A.size.x > 0.0 else 128.0

## What a quest or a level brings can wait until the great words over it are gone; what went wrong cannot.
func _holds(q: Dictionary) -> bool: return q.hue in ["quest", "good"] and q.t < 0.2 and (fan.busy() or place_area().size.x > 0.0) and not Combat.hero.in_fight

## The room these lines take now: no name over a head lies there.
func lines_area() -> Rect2:
	var w := 0.0
	var n := 0
	if still or covered().has_area(): return Rect2()
	for q: Dictionary in _said:
		if _holds(q): continue
		for l in UiLook.broken(q.text, 640.0, 20, UiLook.strong):
			w = maxf(w, UiLook.wide(l, 20, UiLook.strong))
			n += 1
	return Rect2(Ui.stage().get_center().x - w * 0.5 - 8.0, _lines_top() - 22.0, w + 16.0, n * 27.0 + 4.0) if n else Rect2()

func _lines(mid: float, s: Rect2) -> void:
	var y := _lines_top()
	for q: Dictionary in _said:
		if _holds(q): continue
		for l in UiLook.broken(q.text, 640.0, 20, UiLook.strong):
			UiLook.write(self, l, Vector2(mid, y), 20, UiLook.on_glass(q.hue, _seen(q)), UiLook.strong, 0.5, 3.0)
			y += 27.0

static func _seen(q: Dictionary) -> float: return clampf(q.t * 9.0, 0.0, 1.0) * clampf((_long(q) - q.t) * 1.8, 0.0, 1.0)

## The board that lies over the place where he is told something; no size: none.
func covered() -> Rect2:
	var p := Vector2(Ui.stage().get_center().x, 140.0)
	for n in Ui.shown:
		var r := Ui.get_panel(n).get_global_rect()
		if r.has_point(p): return r
	return Rect2()

## Then the last thing that was told lies across the foot of that board, on a small plate: why it could not be must be seen where he pressed.
func _over_board() -> void:
	var r := covered()
	if unseen or still or _said.is_empty() or not r.has_area(): return
	var q: Dictionary = _said[-1]
	var L := UiLook.broken(q.text, minf(r.size.x, 900.0) - 60.0, 18, UiLook.strong)
	var w := 0.0
	for l in L: w = maxf(w, UiLook.wide(l, 18, UiLook.strong))
	var k := Rect2(roundf(r.get_center().x - w * 0.5 - 18.0), minf(r.end.y - 12.0, Ui.size().y - 24.0 * L.size() - 16.0), w + 36.0, 24.0 * L.size() + 10.0)
	UiLook.lay(above, "plate", k.grow(3.0), _seen(q))
	for i in L.size(): UiLook.write(above, L[i], Vector2(k.get_center().x, k.position.y + 23.0 + 24.0 * i), 18, UiLook.on_glass(q.hue, _seen(q)), UiLook.strong, 0.5, 2.0)

## What a boss says: a narrow band under the hero's feet and over his bars, never between the eye and the boss.
func words_band(s: Rect2) -> Rect2:
	var l := UiLook.broken(_told.text, minf(920.0, s.size.x - 40.0), 20, UiLook.strong).size() if _told else 1
	var foot := bars.rect(12).position.y - lerpf(62.0 if Sheet.cls == "magician" else 14.0, 100.0, _ask_a)      # over her cast and charges, and over what E does here
	return Rect2(s.get_center().x - 470.0, foot - 26.0 * l - 4.0, 940.0, 26.0 * l + 8.0)

## Where they stand now; no size: nobody speaks. A name of what lies on the ground keeps off it (Drops).
func words_now() -> Rect2: return words_band(Ui.stage()) if _told else Rect2()

## All that stands fast on the glass while he plays, by name: a number that rises keeps off it. His boss's bar and the lines that are told are not here, the numbers begin lower for those (UiNumbers._top).
func fast() -> Dictionary:
	var o := {}
	if not bars.visible or unseen: return o
	if track.area().has_area(): o.quests = track.area()
	if mini.area().has_area(): o.map = mini.area()
	var B := bars.areas()
	o.bars = B.slice(1).reduce(func(a: Rect2, b: Rect2) -> Rect2: return a.merge(b), B[0])
	var V := vitals.areas()
	for i in V.size(): o["bows %d" % i] = V[i]
	for i in frames._spots.size(): o["frame %d" % i] = frames._spots[i][0]
	if _told: o.words = words_now()
	return o

func _boss_words(mid: float, s: Rect2) -> void:
	if _told.is_empty(): return
	var a := clampf(_told.t * 6.0, 0.0, 1.0) * clampf((float(_told.for) - _told.t) * 2.0, 0.0, 1.0)
	var r := words_band(s)
	draw_texture_rect(UiLook.pic("strip"), r.grow_individual(60, 10, 60, 10), false, Color(1, 1, 1, 0.85 * a))
	var y := r.position.y + 23.0
	var name_ := str(_told.name) + ":"
	for l in UiLook.broken(_told.text, minf(920.0, s.size.x - 40.0), 20, UiLook.strong):
		var x := mid - UiLook.wide(l, 20, UiLook.strong) * 0.5
		if l.begins_with(name_):
			UiLook.write(self, name_, Vector2(x, y), 20, UiLook.hue("head", a), UiLook.strong, 0.0, 3.0)
			UiLook.write(self, l.trim_prefix(name_), Vector2(x + UiLook.wide(name_, 20, UiLook.strong), y), 20, UiLook.hue("hud", a), UiLook.strong, 0.0, 3.0)
		else: UiLook.write(self, l, Vector2(x, y), 20, UiLook.hue("hud", a), UiLook.strong, 0.0, 3.0)
		y += 26.0

## The starter's reports ask this.
static func foe_name(f: Variant) -> String: return str(f.name_) if f is Object and "name_" in f else str(f.name)
