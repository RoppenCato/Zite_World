class_name UiBars
extends Control
## Low in the middle: two bars of twelve (Sheet.bar), over them his Static Charges and his own cast (and, while a board covers him, his health and rage or mana, which else stand beside him: UiVitals); under them the line of experience; beside them the small buttons of the boards. Owner: Glenn.
## A press uses what lies there. Drawn with Shift held (or always, when the settings say so, and while the spellbook, the bags or the character stand open) a thing goes to another place; let go in the open it is taken off the bar.

const PX := 46.0
const SEP := 4.0
const W := 12 * (PX + SEP) - SEP
const BOARDS := [["character", "man"], ["book", "book"], ["talents", "tree"], ["quests", "scroll"], ["beasts", "claw"], ["map", "map"], ["bag", "bag"], ["home", "home"], ["menu", "menu"]]
const BB := 38.0
const ROW := 5                      ## so many of them side by side

var _over := -1                     ## place under the pointer; 100 + n: a board's button; 200: the line of experience
var _held := -1
var _down := -1      ## where the button went down: only there is it a click
var _press := {}
var _ready := {}                    ## place -> how it stood, and since when it is ready: a flash when its wait is over
var _flash := {}
var _said := {}
var _cast := {}                     ## his cast: goes on being drawn a moment when it ends
var _xp_shown := -1.0
var _xp_flash := 0.0
var _dt := 0.0
var _t := 0.0

func start() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_exited.connect(func() -> void:
		_over = -1
		Ui.it.tip.away(self))
	var B := Bus.it
	B.cast_broken.connect(func(u: Unit, _id: String, why: String) -> void: if u == Combat.hero and _cast: _cast.merge({"end": 0.0, "bad": true, "name": {"broken": "Broken", "moved": "You moved"}.get(why, "Let go")}, true))
	B.cast_done.connect(func(u: Unit, _id: String) -> void: if u == Combat.hero and _cast: _cast.merge({"end": 0.0, "bad": false}, true))
	B.made.connect(func() -> void: _xp_shown = -1.0)
	B.xp.connect(func(_n: int, _why: String) -> void: _xp_flash = 1.0)

static func at(i: int) -> String: return Extras.shown(raw(i))      ## what is seen there: a potion key shows the best he has
static func raw(i: int) -> String: return str(Sheet.bar[i]) if i < Sheet.bar.size() and Sheet.bar[i] else ""

## What is put on a place of the bar. "" takes it off.
static func lay(i: int, id: String) -> void:
	Sheet.set_bar(i, id)

## On the next free place; false: it is there already, or all are taken.
static func lay_free(id: String) -> bool:
	if id in Sheet.bar: return false
	for i in 24:
		if at(i) == "":
			lay(i, id)
			return true
	return false

func use(i: int) -> void:
	_press[i] = 1.0
	var id := at(i)
	if id == "": return
	if id.begins_with("mount:"): Folk.mount(id.trim_prefix("mount:"))
	else: Combat.use(id)

func _open() -> bool: return Save.settings.get("bar_free", false) or Input.is_key_pressed(KEY_SHIFT) or ["book", "bag", "character"].any(func(n: String) -> bool: return n in Ui.shown)

# ---------------------------------------------------------------- where all stands

func _left() -> float: return roundf(Ui.stage().get_center().x - W * 0.5)
func _foot() -> float: return Ui.stage().end.y

func rect(i: int) -> Rect2:
	var y := _foot() - (22.0 + PX if i < 12 else 22.0 + PX * 2.0 + SEP)
	return Rect2(_left() + (i % 12) * (PX + SEP), y, PX, PX)

func _button(i: int) -> Rect2: return Rect2(_left() + W + 18.0 + (i % ROW) * (BB + 4.0), _foot() - 22.0 - (PX * 2.0 + SEP) + (i / ROW) * (PX + SEP) + (PX - BB) * 0.5, BB, BB)
func _xp_rect() -> Rect2: return Rect2(_left(), _foot() - 17.0, W, 11.0)

## The two dark grounds under it all.
func areas() -> Array[Rect2]:
	var y := rect(12).position.y
	var up := 26.0 if _thin_() else 8.0
	return [Rect2(_left() - 10.0, y - up, W + 20.0, _foot() - y + up - 6.0), Rect2(_left() + W + 12.0, y - 6.0, ROW * (BB + 4.0) + 8.0, PX * 2.0 + SEP + 12.0)]

func _under(p: Vector2) -> int:
	for i in 24: if rect(i).grow(SEP * 0.5).has_point(p): return i
	for i in BOARDS.size(): if _button(i).grow(2.0).has_point(p): return 100 + i
	return 200 if _xp_rect().grow(4.0).has_point(p) else -1

func _has_point(p: Vector2) -> bool: return _under(p) >= 0

# ---------------------------------------------------------------- once a frame

func tick(dt: float) -> void:
	_dt = dt
	_t += dt
	for i: int in _press.keys():
		_press[i] -= dt * 6.0
		if _press[i] <= 0.0: _press.erase(i)
	for i: int in _flash.keys():
		_flash[i] -= dt * 3.0
		if _flash[i] <= 0.0: _flash.erase(i)
	_xp_flash = maxf(0.0, _xp_flash - dt * 1.4)
	var c: Dictionary = Combat.hero.cast if Combat.hero else {}
	if not c.is_empty() and float(c.get("of", 0)) > 0.0: _cast = c.duplicate()
	elif _cast:
		if not _cast.has("end"): _cast.end = 0.0
		_cast.end += dt
		if _cast.end > (0.7 if _cast.get("bad", false) else 0.25): _cast = {}
	queue_redraw()

## His health and his power stand beside him; only while a board covers him are they two thin bars here.
func _thin_() -> bool: return Ui.it.hud.vitals.here < 0.5

func _draw() -> void:
	var L := _left()
	var U := Combat.hero
	for r in areas(): UiLook.lay(self, "plate", r, 0.92)
	for i in 24: _place(i)
	for i in BOARDS.size(): _small(i)
	_xp()
	var y := rect(12).position.y - 21.0
	if U and _thin_():
		var w := (W - 6.0) * 0.5
		_thin(Rect2(L, y, w, 16.0), U.hp, U.hp_max, UiLook.hue("health") if U.share() > 0.28 else Color("f0503c").lerp(Color("ff9a80"), 0.5 + 0.5 * sin(_t * 7.0)), U.shield)
		if U.power_max > 0.0: _thin(Rect2(L + w + 6.0, y, w, 16.0), U.power, U.power_max, UiLook.hue(U.power_kind if U.power_kind else "mana"), 0.0)
	_charges(L + W * 0.5, y - (25.0 if _thin_() else 1.0))
	if _cast: _casting(L + W * 0.5, y - (53.0 if _thin_() else 26.0))      # one place, charges or none

func _thin(r: Rect2, v: float, most: float, c: Color, shield: float) -> void:
	UiLook.bar(self, r, v / maxf(1.0, most), c)
	if shield > 0.5: UiBox.nine(get_canvas_item(), "fill", Rect2(r.position + Vector2(3, 2), Vector2((r.size.x - 6.0) * clampf(shield / maxf(1.0, most), 0.03, 1.0), 4.0)), Color(UiLook.hue("shield"), 0.95))
	UiLook.write(self, UiLook.num(ceilf(v)), r.get_center() + Vector2(0, 4.8), 13, UiLook.hue("hud"), UiLook.strong, 0.5, 2.0)

func _place(i: int) -> void:
	var r := rect(i)
	var id := at(i)
	var p: float = _press.get(i, 0.0)
	r = r.grow(-2.0 * p)
	var q := {}
	var glow := false
	var goes := false
	if id and i != _held:
		var w := Combat.ready(raw(i))
		var left := float(w.get("left", 0.0))
		q = {"icon": id, "left": left, "of": w.get("of", 0.0)}
		var b := Icons.bare(id)
		if id.begins_with("potion:") or b.begins_with("food") or b.begins_with("drink"):
			q.n = Extras.many(raw(i)) if id.begins_with("potion:") else Sheet.count(b)
			q.counts = true
			if q.n == 0: q.dim = true
		elif int(w.get("charges", 0)) > 0:
			q.n = int(w.charges)
			q.counts = true
		if not w.get("near", true): q.tint = Color(1.0, 0.36, 0.32)
		if not w.get("can", true) and left <= 0.0: q.dim = true
		glow = shines(b, w)
		goes = w.get("on", false)
		var was: float = _ready.get(i, 0.0)
		if was > 0.0 and left <= 0.0 and float(w.get("of", 0.0)) > 1.6: _flash[i] = 1.0
		_ready[i] = left
	else: _ready.erase(i)
	if glow: UiBox.nine(get_canvas_item(), "cell_glow", r.grow(16.0 * PX / 56.0), Color(1.0, 0.82, 0.30, 0.75 + 0.25 * sin(_t * 6.0)))
	elif goes: UiBox.nine(get_canvas_item(), "cell_glow", r.grow(16.0 * PX / 56.0), Color(1.0, 0.90, 0.62, 0.70 + 0.10 * sin(_t * 1.6)))      # his attack goes on: a quiet light, no clock (Robin)
	UiCells.draw_place(self, r, q, i == _over)
	if goes: UiBox.nine(get_canvas_item(), "cell_on", r, Color(1.0, 0.90, 0.62, 0.85))
	var k := Ui.key_of(("bar_%d" % (i + 1)) if i < 12 else ("bar2_%d" % (i - 11)))
	var label := UiBars.short(k)
	if k.begins_with("Shift "): _shift(Vector2(r.end.x - 9.0 - UiLook.wide(label, 12, UiLook.strong), r.position.y + 8.5), 0.95 if q else 0.45)
	UiLook.write(self, label, Vector2(r.end.x - 4.0, r.position.y + 13.0), 12, UiLook.hue("hud", 0.95 if q else 0.45), UiLook.strong, 1.0, 2.2)
	if _flash.has(i): UiBox.nine(get_canvas_item(), "cell_on", r.grow(4.0 * (1.0 - _flash[i])), Color(1, 1, 1, _flash[i]))

## A key glows when now is its moment and nothing but a step or a little rage or mana is in the way: not what he does not know, not a shield's blow without a shield, not Headsman's Due on a foe who is well.
static func shines(id: String, w: Dictionary) -> bool:
	if not w.get("glow", false) or float(w.get("left", 0.0)) > 0.0 or not w.get("can", true) and not str(w.get("why", "")).begins_with("Not enough"): return false
	if w.get("can", true): return true
	var N := Rules.numbers(id)      # too little rage is said before all else that is in the way
	return (N.get("needs", "") != "shield" or Sheet.holds("shield")) and (not N.has("under") or Combat.target == null or Combat.target.share() <= float(N.under))

## The arrow that stands on the key itself.
func _shift(at_: Vector2, a: float) -> void:
	var l := PackedVector2Array([Vector2(0, -5), Vector2(5, 0), Vector2(2.2, 0), Vector2(2.2, 4.5), Vector2(-2.2, 4.5), Vector2(-2.2, 0), Vector2(-5, 0)])
	for i in l.size(): l[i] += at_
	draw_polyline(l + PackedVector2Array([l[0], l[1]]), Color(0.03, 0.04, 0.12, 0.85 * a), 3.4, true)
	draw_colored_polygon(l, UiLook.hue("hud", a))

## "Shift 1" -> "1", with the arrow before it: there is little room on a place.
static func short(k: String) -> String: return k.replace("Shift ", "").replace("Ctrl ", "c").replace("Alt ", "a")

func _small(i: int) -> void:
	var r := _button(i)
	var n: String = BOARDS[i][0]
	var on := n in Ui.shown
	var over := _over == 100 + i
	UiLook.lay(self, "chip_on" if on else "chip_over" if over else "chip", r)
	var tint := UiLook.hue("hud") if on or over else Color("c9d4ff")
	Icons.draw_sign(self, BOARDS[i][1], r.get_center(), 27.0, tint)
	if n == "talents" and Sheet.points_free() > 0 or n == "bag" and UiBagTools.room() == 0:
		var at_ := r.position + Vector2(r.size.x - 4.0, 5.0)
		UiLook.put(self, "glow", at_, 34.0, Color(0.3, 1.0, 0.9, 0.5 + 0.3 * sin(_t * 4.0)))
		if n == "talents": UiLook.write(self, str(Sheet.points_free()), at_ + Vector2(0, 5), 14, UiLook.hue("swing"), UiLook.strong, 0.5, 3.0)
		else: UiLook.write(self, "full", at_ + Vector2(-6, 5), 12, UiLook.hue("bad"), UiLook.strong, 0.5, 3.0)
	if n == "beasts" and UiBeastLore.news():      # somebody new stands in the book and waits to be looked at
		var at_ := r.position + Vector2(r.size.x - 5.0, 6.0)
		UiLook.put(self, "glow", at_, 40.0, Color(1.0, 0.85, 0.4, 0.55 + 0.3 * sin(_t * 3.0)))
		Icons.draw_sign(self, "star", at_, 17.0, UiLook.hue("quest"))
	if n == "home":
		var w: Dictionary = Folk.charm()
		if float(w.get("left", 0)) > 0.0: UiCells.sweep(self, r.grow(-3.0), clampf(float(w.left) / maxf(1.0, float(w.of)), 0.0, 1.0))

func _xp() -> void:
	var r := _xp_rect()
	if Sheet.level >= Rules.MAX_LEVEL:
		UiLook.bar(self, r, 1.0, UiLook.hue("metal"))
		return _level(r)
	var need := maxf(1.0, Rules.xp_to(Sheet.level))
	var k := clampf(Sheet.xp / need, 0.0, 1.0)
	if _xp_shown < 0.0 or k < _xp_shown: _xp_shown = k if _xp_shown < 0.0 else 0.0
	_xp_shown = move_toward(_xp_shown, k, _dt * maxf(0.04, absf(k - _xp_shown) * 3.0))
	UiBox.nine(get_canvas_item(), "bar", r)
	var i := r.grow(-1.8)
	if _xp_shown > 0.002: UiBox.nine(get_canvas_item(), "fill", Rect2(i.position, Vector2(maxf(3.0, i.size.x * _xp_shown), i.size.y)), UiLook.hue("xp").lightened(0.10 + 0.35 * _xp_flash))
	for j in range(1, 10): draw_line(Vector2(i.position.x + i.size.x * j / 10.0, i.position.y), Vector2(i.position.x + i.size.x * j / 10.0, i.end.y), Color(0, 0, 0.05, 0.55), 1.2)
	UiBox.nine(get_canvas_item(), "bar_rim", r)
	_level(r)

## His level, at the beginning of the line that leads to the next.
func _level(r: Rect2) -> void:
	var at_ := Vector2(r.position.x - 5.0, r.get_center().y - 1.0)
	UiLook.put(self, "badge", at_, 27.0)
	UiLook.write(self, str(Sheet.level), at_ + Vector2(0, 4.8), 13, UiLook.hue("head"), UiLook.strong, 0.5, 2.0)

func _charges(x: float, y: float) -> void:
	var n := Combat.charges()
	if Sheet.cls != "magician" or n <= 0 and not (Combat.hero and Combat.hero.in_fight and Sheet.known.has("m_thunderbolt")): return
	var most := maxi(5 if Sheet.talent("storm_cell") == 0 else 5 + Sheet.talent("storm_cell"), n)
	for i in most:
		var p := Vector2(x + (i - (most - 1) * 0.5) * 27.0, y)
		if i < n:
			if n == most: UiLook.put(self, "glow", p, 58.0, Color(0.66, 0.5, 1.0, 0.5 + 0.25 * sin(_t * 8.0 + i)))
			UiLook.put(self, "charge", p, 25.0 + (1.5 * sin(_t * 9.0 + i * 1.3) if n == most else 0.0))
		else: UiLook.put(self, "charge_off", p, 21.0, Color(1, 1, 1, 0.8))

func _casting(x: float, y: float) -> void:
	var c := _cast
	var over: bool = c.has("end")
	var bad: bool = c.get("bad", false)
	var a := 1.0 if not over else clampf(1.0 - c.end / (0.7 if bad else 0.25), 0.0, 1.0)
	var r := Rect2(x - 150.0, y - 13.0, 300.0, 26.0)
	var k := clampf(float(c.get("t", 0.0)) / maxf(0.01, float(c.get("of", 1.0))), 0.0, 1.0)
	if c.get("channel", false): k = 1.0 - k
	if over: k = 1.0
	var school := str(c.get("school", ""))
	var hue := UiLook.hue("bad") if over and bad else UiLook.hue(school) if Rules.SCHOOLS.has(school) and school != "physical" else UiLook.hue("channel" if c.get("channel", false) else "cast")
	if over and not bad: hue = hue.lightened(0.4)
	UiLook.bar(self, r, k, hue, 0.0, true, a)
	if not over: UiLook.put(self, "spark", Vector2(r.position.x + 3.0 + (r.size.x - 6.0) * k, y), 26.0, Color(1, 0.98, 0.9, a))
	var icon := Rect2(r.position.x - 34.0, y - 15.0, 30, 30)
	Icons.draw(self, str(c.get("icon", c.get("id", ""))) if c.get("icon", c.get("id", "")) else "star", icon.grow(-1.5), Color(1, 1, 1, a))
	UiBox.nine(get_canvas_item(), "cell_rim", icon, Color(UiLook.hue("metal"), a))
	UiLook.write(self, str(c.get("name", "")), Vector2(x, y + 5.5), 16, UiLook.hue("hud", a), UiLook.strong, 0.5, 2.5)
	if not over: UiLook.write(self, "%.1f" % maxf(0.0, float(c.of) - float(c.t)), Vector2(r.end.x - 9.0, y + 5.0), 14, UiLook.hue("hud", a * 0.9), UiLook.strong, 1.0, 2.0)

# ---------------------------------------------------------------- the pointer

func _card(i: int) -> Dictionary:
	if i >= 200:
		if Sheet.level >= Rules.MAX_LEVEL: return UiCard.words("Level 60", "There is no higher.")
		return UiCard.words("Level %d" % Sheet.level, "%s of %s experience to level %d." % [UiLook.num(Sheet.xp), UiLook.num(Rules.xp_to(Sheet.level)), Sheet.level + 1])
	if i >= 100:
		var n: String = BOARDS[i - 100][0]
		if n == "home": return charm()
		return UiCard.words(str(Ui.words_for.get(n, "Menu")) + "  (%s)" % Ui.key_of(n))
	var id := at(i)
	if id == "": return {}
	return card_of(id, "" if _open() else "Shift and draw: move it")

## The card of whatever lies on the bar.
static func card_of(id: String, foot := "") -> Dictionary:
	var b := Icons.bare(id)
	if Rules.ability(b): return UiCard.ability(b, 0, foot)
	if id == "home": return charm(foot)
	for q: Variant in Sheet.gear.values() + Sheet.bag.map(func(p: Variant) -> Variant: return p.get("item", {}) if p is Dictionary else {}): if q is Dictionary and q.get("id", "") == b: return UiCard.item(q, foot, 0)
	return UiCard.item(Items.make(b), foot, 0)

static func charm(foot := "") -> Dictionary:
	var c: Dictionary = Folk.charm()
	var left := float(c.get("left", 0.0))
	return {"title": "Homeward Charm  (%s)" % Ui.key_of("home"), "text": "Carries you home, to %s." % c.get("name", "the inn you are bound to"), "lines": [{"l": "Ready in %s" % UiLook.lasts(left), "colour": "bad"}] if left > 0.0 else [], "foot": foot}

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		var i := _under(e.position)
		if i != _over:
			_over = i
			var q := _card(i) if i >= 0 else {}
			if q: Ui.it.tip.lay(q, self)
			else: Ui.it.tip.away(self)
	elif e is InputEventMouseButton and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		accept_event()
		var i := _under(e.position)
		if e.pressed:
			_down = i
			return
		var here := i == _down
		_down = -1
		if not here or i < 0 or i >= 200: return
		if i >= 100:
			var n: String = BOARDS[i - 100][0]
			if n == "home": Folk.home()
			else: Ui.toggle(n)
		elif i < 24 and _held < 0: use(i)

func _get_drag_data(p: Vector2) -> Variant:
	var i := _under(p)
	if i < 0 or i >= 24 or at(i) == "" or not _open(): return null
	_held = i
	set_drag_preview(UiCells.carried(at(i), PX))
	Ui.it.tip.away()
	Ui.sound("drag")
	return {"from": "bar", "i": i, "id": raw(i)}

func _can_drop_data(p: Vector2, d: Variant) -> bool:
	var i := _under(p)
	return i >= 0 and i < 24 and d is Dictionary and as_bar(d) != ""

## What a thing that is drawn here from the bags or the spellbook is called on the bar; "": it has no use there.
static func as_bar(d: Dictionary) -> String:
	match d.get("from", ""):
		"bar": return str(d.id)
		"book": return str(d.id) if Rules.ability(str(d.id)).get("kind", "") != "passive" or ":" in str(d.id) else ""
		"bag", "gear": return UiBagTools.bar_id(d.get("item", {}))
	return ""

func _drop_data(p: Vector2, d: Variant) -> void:
	var i := _under(p)
	var had := raw(i)
	var id := as_bar(d)
	if d.from == "bar": lay(int(d.i), had)
	lay(i, id)
	_held = -1
	Ui.sound("drop")

func _notification(what: int) -> void:
	if what != NOTIFICATION_DRAG_END or _held < 0: return
	var i := _held
	_held = -1
	if not get_viewport().gui_is_drag_successful(): lay(i, "")      # let go in the open
