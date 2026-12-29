class_name UiHud
extends Control
## What he sees while he plays: bars, the belt, the one he fights, names over heads, numbers that rise, short words, the small map. All of it is drawn here, once a frame. Ui.say, Ui.number ... (ui.gd) fill it.
## Where the bars stand is the theme's "hud"."bars": "corner" (low at the left) or "belt" (on both sides of the belt, as in the old role-playing games). On a phone they stand high at the left.

const RISE := 1.15
const KINDS := {"hit": [26, 1.0], "crit": [38, 1.5], "hurt": [26, 1.1], "heal": [24, 1.0], "xp": [20, 1.0], "coin": [22, 1.0], "miss": [20, 1.0]}      ## how large, and how it springs

var ask := ""                       ## what E does here
var aim := {}                       ## {text, n, of}: what there is to do
var unseen := false                 ## nothing on the glass at all, for a picture
var _title := false                 ## the start screen, or a board opened from it: no bars yet

var _said: Array = []               ## {text, hue, t}
var _got: Array = []                ## {name, icon, n, kind, t}
var _numbers: Array = []
var _head := {}
var _slow := {}                     ## bar -> what it still shows of what was lost
var _press := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
var _near: Unit
var _near_t := 0.0
var _belt_at: Array[Rect2] = []
var _ask_a := 0.0
var _ask_was := ""
var _dt := 0.0
var _t := 0.0

func say(text: String, hue: String) -> void:
	if _said and _said[-1].text == text and _said[-1].t < 2.0:
		_said[-1].t = 0.15
		return
	_said.append({"text": text, "hue": hue, "t": 0.0})
	if _said.size() > 4: _said.pop_front()

func got(name_: String, icon: String, n: int, kind: String) -> void:
	for g: Dictionary in _got:
		if g.name == name_ and g.t < 2.5:
			g.n += n
			g.t = 0.2
			return
	_got.append({"name": name_, "icon": icon, "n": n, "kind": kind, "t": 0.0})
	if _got.size() > 6: _got.pop_front()

func head(text: String, words: String) -> void: _head = {"text": text, "words": words, "t": 0.0}

func number(at: Vector3, text: String, kind: String) -> void:
	if not Save.settings.numbers and kind in ["hit", "crit", "hurt", "miss"]: return
	_numbers.append({"at": at, "text": text, "kind": kind, "t": 0.0, "x": randf_range(-18.0, 18.0), "y": randf_range(-6.0, 6.0)})
	if _numbers.size() > 40: _numbers.pop_front()

func press(i: int) -> void: _press[i] = 1.0

func tick(dt: float) -> void:
	if Ui.panel == "title": _title = true
	elif Ui.panel == "": _title = false
	_dt = dt
	_t += dt
	for l: Array in [[_said, 3.6], [_got, 4.2], [_numbers, RISE]]:
		for q: Dictionary in l[0]: q.t += dt
		while l[0] and l[0][0].t > l[1]: l[0].pop_front()
	if _head:
		_head.t += dt
		if _head.t > 4.2: _head = {}
	for i in 10: _press[i] = maxf(0.0, _press[i] - dt * 5.0)
	var n := Combat.target
	if n != null and not n.dead:
		if n != _near: _slow.erase("target")
		_near = n
		_near_t = 1.2
	else: _near_t = maxf(0.0, _near_t - dt)
	if _near_t <= 0.0: _near = null
	if ask != "": _ask_was = ask
	_ask_a = move_toward(_ask_a, 1.0 if ask != "" and Ui.panel == "" else 0.0, dt * 9.0)
	queue_redraw()

func _draw() -> void:
	if unseen or _title or Main.it == null or Main.it.hero == null: return
	var g := size
	var small := Ui.small()
	if Save.began or Main.args.has("quiet"):      # not before a game has begun: then only the start screen stands there
		if Ui.panel != "map": _heads()
		_rising()
		_bars(g, small)
		_belt(g, small)
		if Ui.panel == "" or not Ui.narrow():
			Ui.it.map.draw_small(self, _map_at(g, small), _map_wide(small) * 0.5)
			_goal(g, small)
			_target(g, small)
		_ask(g, small)
		_words(g, small)
	_lines(g)
	Report.draw(self, g.x)

# ---------------------------------------------------------------- bars

## [name, value, most, colour]: health first, then what others have laid beside it, breath last.
static func rows() -> Array:
	var h := Main.it.hero
	var l := [["health", h.hp, h.hp_max, "health"]]
	for n: String in Ui.bars: if not n in ["xp", "health", "breath"]: l.append([n] + Ui.bars[n])
	l.append(["breath", h.breath, h.breath_max, "breath"])
	return l

func _bars(g: Vector2, small: bool) -> void:
	var L := rows()
	var beside: bool = UiLook.hud("bars") == "belt" and g.x > 1150.0
	if small or Ui.it.touch._on or not beside and g.x < 1280.0:      # up in the corner: the belt or the stick has the lower edge
		var w := minf(190.0, g.x * 0.44)
		var y := 10.0
		for i in L.size():
			var tall := 22.0 if i == 0 else 15.0
			bar(Rect2(10, y, w, tall), L[i], i == 0)
			y += tall + 3.0
		if Ui.bars.has("xp"): bar(Rect2(10, y, w, 8.0), ["xp"] + Ui.bars.xp, false)
		if Ui.level: _disc(Vector2(28.0 + w, 23.0), 16.0)
		return
	var b := _belt_rect(g, small)
	if beside:
		var w := minf(300.0, b.position.x - 70.0)
		var y := b.get_center().y - 15.0
		bar(Rect2(b.position.x - w - 22.0, y, w, 30.0), L[0], true)
		bar(Rect2(b.end.x + 22.0, y, w, 30.0), L[1], true)
		for i in range(2, L.size()): bar(Rect2(b.end.x + 22.0, y - 22.0 * (i - 1), w * 0.72, 17.0), L[i], false)
		if Ui.level: _disc(Vector2(b.position.x - w - 40.0, y + 15.0), 21.0)
	else:
		var y := g.y - 30.0
		for i in range(L.size() - 1, -1, -1):
			var tall := 28.0 if i == 0 else 19.0
			y -= tall
			bar(Rect2(28.0 + (46.0 if Ui.level else 0.0), y, 270.0 if i == 0 else 226.0, tall), L[i], i == 0)
			y -= 5.0
		if Ui.level: _disc(Vector2(46.0, y + 24.0), 23.0)
	if Ui.bars.has("xp"): bar(Rect2(b.position.x, b.end.y + 5.0, b.size.x, 9.0), ["xp"] + Ui.bars.xp, false)

func _disc(at: Vector2, r: float) -> void:
	if UiLook.hud("flat", false): draw_circle(at, r, UiLook.hue("metal"), true, -1.0, true)
	else: UiLook.put(self, "round", at, r * 2.2, UiLook.hue(str(UiLook.hud("bar_tint", "frame"))), UiLook.hue("metal"))
	UiLook.write(self, str(Ui.level), at + Vector2(0, r * 0.36), roundi(r), UiLook.hue("hud"), UiLook.strong, 0.5, 2.0)

## What was just lost stays pale for a moment, so that he sees how much it was.
func bar(r: Rect2, q: Array, words: bool) -> void:
	var k := clampf(float(q[1]) / maxf(float(q[2]), 0.001), 0.0, 1.0)
	var was: float = maxf(k, float(_slow.get(q[0], k)))
	was = maxf(k, was - _dt * maxf(0.14, (was - k) * 1.6))
	_slow[q[0]] = was
	var c := UiLook.hue(str(q[3]))
	if q[0] == "health" and k < 0.28: c = c.lerp(Color(1.0, 0.55, 0.45), 0.35 + 0.35 * sin(_t * 7.0))
	if UiLook.hud("flat", false) or r.size.y < 12.0:
		UiLook.lay(self, "plate", r)
		var i := r.grow(-1.5 if r.size.y < 12.0 else -2.5)
		draw_rect(Rect2(i.position, Vector2(i.size.x * was, i.size.y)), Color(1, 1, 1, 0.45))
		draw_rect(Rect2(i.position, Vector2(i.size.x * k, i.size.y)), c)
	else:
		var i := r.grow(-3.8)
		_bar_piece("bar", r, UiLook.hue(str(UiLook.hud("bar_tint", "frame"))))
		draw_rect(Rect2(i.position, Vector2(i.size.x * was, i.size.y)), Color(1, 0.96, 0.85, 0.55))
		draw_texture_rect(UiLook.pic("fill"), Rect2(i.position, Vector2(i.size.x * k, i.size.y)), false, Color(c.r * 1.25, c.g * 1.25, c.b * 1.25))
		_bar_piece("bar_t", r, UiLook.hue("metal"))
	if words: UiLook.write(self, "%d / %d" % [ceili(q[1]), roundi(q[2])], r.get_center() + Vector2(0, 5.5), 16, UiLook.hue("hud"), UiLook.strong, 0.5, 2.5)

func _bar_piece(n: String, r: Rect2, c: Color) -> void:
	var s: Dictionary = UiLook.spec.bar
	var k := minf(1.0, r.size.y / 23.0)      # a low bar: its corners shrink with it
	draw_set_transform(r.position, 0.0, Vector2(k, k))
	RenderingServer.canvas_item_add_nine_patch(get_canvas_item(), Rect2(Vector2.ZERO, r.size / k), Rect2(0, 0, s.w, s.h), UiLook.pic(n).get_rid(), Vector2(s.slice[0], s.slice[1]), Vector2(s.slice[2], s.slice[3]), RenderingServer.NINE_PATCH_STRETCH, RenderingServer.NINE_PATCH_STRETCH, true, c)
	draw_set_transform(Vector2.ZERO)

# ---------------------------------------------------------------- the belt

func _belt_count(small: bool) -> int: return 10 if not small else 7

func _belt_rect(g: Vector2, small: bool) -> Rect2:
	var n := _belt_count(small)
	var px := 54.0 if not small else minf(46.0, (g.x - 20.0) / n - 5.0)
	var w := n * (px + 5.0) - 5.0
	return Rect2((g.x - w) * 0.5, g.y - px - (22.0 if not small else 8.0), w, px)

func _belt(g: Vector2, small: bool) -> void:
	_belt_at.clear()
	var b := _belt_rect(g, small)
	for i in _belt_count(small):
		var r := Rect2(b.position.x + i * (b.size.y + 5.0), b.position.y, b.size.y, b.size.y)
		_belt_at.append(r)
		var p: float = _press[i]
		UiCells.draw_place(self, r.grow(-3.0 * p), Ui.belt.call(i), p > 0.4, "", str((i + 1) % 10) if not Ui.touching and not small else "")

## Which place of the belt lies under a point; -1: none. For the fingers.
func belt_under(p: Vector2) -> int:
	for i in _belt_at.size(): if _belt_at[i].grow(3.0).has_point(p): return i
	return -1

# ---------------------------------------------------------------- the one he fights, and names over heads

static func foe_name(f: Variant) -> String: return str(f.name_) if f is Object and "name_" in f else str(f.name)

## The colour a foe's level has beside his own.
static func danger(l: int) -> Color:
	var d := l - Ui.level
	return UiLook.hue("bad") if d > 4 else Color("#f3a04a") if d > 1 else UiLook.hue("hud") if d > -4 else UiLook.hue("miss")

func _target(g: Vector2, small: bool) -> void:
	if _near == null or g.x < 1000.0 and not small: return
	var a := clampf(_near_t * 2.0, 0.0, 1.0)
	var w := 340.0 if not small else minf(200.0, g.x * 0.5)
	var x := g.x * 0.5
	var y := 34.0 if not small else 100.0 if g.x < g.y else 26.0
	var s := 21 if not small else 17
	var l := _near.level if Ui.level else 0      # a game without levels shows none
	var n := foe_name(_near)
	UiLook.write(self, n, Vector2(x, y), s, UiLook.hue("hud", a), UiLook.strong, 0.5, 3.0)
	if l: UiLook.write(self, str(l), Vector2(x - UiLook.wide(n, s, UiLook.strong) * 0.5 - 12.0, y), s - 2, danger(l), UiLook.strong, 1.0, 3.0)
	bar(Rect2(x - w * 0.5, y + 9.0, w, 20.0), ["target", _near.hp, _near.hp_max, "health"], false)

func _on_glass(p: Vector3) -> Variant:
	var c := View.cam
	if c == null or c.is_position_behind(p): return null
	var q := c.unproject_position(p)
	return q if Rect2(Vector2.ZERO, size).grow(60.0).has_point(q) else null

func _heads() -> void:
	for f in Mobs.list:
		var d := f.at.distance_to(Main.it.hero.at)
		var hurt := f.hp < f.hp_max - 0.5
		var boss := f.rank == "boss"      # a name to be read from afar
		var far := 42.0 if boss else 24.0
		if f.dead or d > far or d > 14.0 and not hurt and not boss and f != _near: continue
		var p: Variant = _on_glass(f.at + Vector3(0, f.tall + 0.35, 0))
		if p == null: continue
		var a := clampf((far - d) / 4.0, 0.0, 1.0)
		var l := f.level if Ui.level else 0
		UiLook.write(self, ("%d  " % l if l else "") + foe_name(f), p - Vector2(0, 8), 25 if boss else 15, Color(danger(l) if l else UiLook.hue("hud"), a), UiLook.strong, 0.5, 2.5)
		if not hurt and f != _near: continue
		var r := Rect2(p.x - 32.0, p.y - 3.0, 64.0, 6.0)
		draw_rect(r.grow(1.5), UiLook.hue("edge", 0.8 * a))
		draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(f.hp / f.hp_max, 0.0, 1.0), r.size.y)), UiLook.hue("health", a))
	var eye := Main.it.hero.at
	for id: String in Ui.plates:
		var o: Dictionary = Ui.plates[id]
		var at: Vector3 = o.at.call() if o.at is Callable else o.at
		var far := float(o.get("far", 26.0))
		var d := at.distance_to(eye)
		var p: Variant = _on_glass(at + Vector3(0, float(o.get("tall", 2.15)), 0)) if d < far else null
		if p == null: continue
		var a := clampf((far - d) / 4.0, 0.0, 1.0)
		UiLook.write(self, o.name, p, 17, UiLook.on_glass(str(o.get("hue", "good")), a), UiLook.strong, 0.5, 2.5)
		if o.has("words"): UiLook.write(self, o.words, p + Vector2(0, 17), 14, UiLook.hue("hud", a * 0.9), UiLook.soft, 0.5, 2.0)
		if o.get("mark", ""): UiLook.write(self, o.mark, p - Vector2(0, 20.0 + sin(_t * 2.4) * 2.0), 40, UiLook.hue("crit", a), UiLook.strong, 0.5, 4.0)

func _rising() -> void:
	for q: Dictionary in _numbers:
		var p: Variant = _on_glass(q.at)
		if p == null: continue
		var k: float = q.t / RISE
		var K: Array = KINDS.get(q.kind, KINDS.hit)
		var pop := 1.0 + float(K[1]) * 0.6 * maxf(0.0, 1.0 - q.t * 8.0)
		draw_set_transform(p + Vector2(q.x, q.y - 58.0 * (1.0 - pow(1.0 - k, 2.2))), 0.0, Vector2(pop, pop))
		UiLook.write(self, q.text, Vector2.ZERO, int(K[0]), UiLook.on_glass(q.kind, clampf((1.0 - k) * 3.0, 0.0, 1.0)), UiLook.strong, 0.5, 3.5)
	draw_set_transform(Vector2.ZERO)

# ---------------------------------------------------------------- words

func _ask(g: Vector2, small: bool) -> void:
	if _ask_a <= 0.01: return
	var s := 19 if not small else 17
	var k := Ui.key_of("use") if not Ui.touching else ""
	var kw := UiLook.key(self, k, Vector2.ZERO, 1.0, true) + 10.0 if k else 0.0
	var w := UiLook.wide(_ask_was, s, UiLook.strong) + kw + 30.0
	var r := Rect2((g.x - w) * 0.5, g.y * (0.70 if not small else 0.56), w, 38.0)
	UiLook.lay(self, "plate", r, _ask_a)
	if k: UiLook.key(self, k, Vector2(r.position.x + 15.0 + (kw - 10.0) * 0.5, r.get_center().y), _ask_a)
	UiLook.write(self, _ask_was, Vector2(r.position.x + 15.0 + kw, r.get_center().y + s * 0.34), s, UiLook.hue("hud", _ask_a), UiLook.strong)

func _words(g: Vector2, small: bool) -> void:
	if _head:
		var t: float = _head.t
		var a := clampf(t * 2.0, 0.0, 1.0) * clampf((4.2 - t) * 1.2, 0.0, 1.0)
		var s := 46 if not small else 28
		while s > 18 and UiLook.wide(_head.text, s, UiLook.title) * 1.15 > g.x - 30.0: s -= 2
		var y := g.y * (0.24 if not small else 0.27)
		draw_texture_rect(UiLook.pic("strip"), Rect2(g.x * 0.5 - 420.0, y - 78.0, 840.0, 150.0), false, Color(1, 1, 1, 0.62 * a))
		UiLook.heading(self, _head.text, Vector2(g.x * 0.5, y), s, UiLook.hue("hud" if UiLook.hud("flat", false) else "head", a), 3.0)
		if _head.words: UiLook.write(self, _head.words, Vector2(g.x * 0.5, y + s * 0.42 + 14.0), 19 if not small else 16, UiLook.hue("hud", a), UiLook.soft, 0.5, 2.5)
	var y := g.y * (0.62 if not small else 0.50 if g.y > g.x else 0.42)
	for i in range(_got.size() - 1, -1, -1):
		var q: Dictionary = _got[i]
		var come := clampf(q.t * 6.0, 0.0, 1.0)
		var a := come * clampf((4.2 - q.t) * 1.5, 0.0, 1.0)
		var words: String = q.name if q.n < 2 else "%s  x%d" % [q.name, q.n]
		var w := UiLook.wide(words, 17, UiLook.strong) + 58.0
		var x := g.x - w - 24.0 + (1.0 - come) * 40.0 if not small else 8.0 - (1.0 - come) * 40.0      # on a phone at the left: the buttons are at the right
		UiLook.lay(self, "plate", Rect2(x, y, w, 38.0), a * 0.9)
		UiLook.draw_icon(self, q.icon, Vector2(x + 22.0, y + 19.0), 34.0, Color(1, 1, 1, a))
		UiLook.write(self, words, Vector2(x + 44.0, y + 25.0), 17, UiLook.on_glass("hud" if q.kind == "common" else q.kind, a), UiLook.strong)
		y -= 43.0

func _lines(g: Vector2) -> void:
	var y := g.y * 0.34 if g.y > 640.0 else g.y * 0.27 + 62.0      # under the name of the place
	var s := 21 if not Ui.small() else 17
	for q: Dictionary in _said:
		var a := clampf(q.t * 7.0, 0.0, 1.0) * clampf((3.6 - q.t) * 1.6, 0.0, 1.0)
		for l in UiLook.broken(q.text, minf(g.x - 40.0, 640.0), s, UiLook.strong):
			UiLook.write(self, l, Vector2(g.x * 0.5, y), s, UiLook.on_glass(q.hue, a), UiLook.strong, 0.5, 3.0)
			y += s * 1.45

func _goal(g: Vector2, small: bool) -> void:
	if str(aim.get("text", "")) == "": return
	var s := 18 if not small else 15
	var x := g.x - (26.0 if not small else 10.0)
	var y := _map_at(g, small).y + _map_wide(small) * 0.5 + (56.0 if not small else 40.0)
	for l in UiLook.broken(aim.text, 250.0 if not small else 170.0, s, UiLook.strong):
		UiLook.write(self, l, Vector2(x, y), s, UiLook.hue("hud"), UiLook.strong, 1.0, 2.5)
		y += s * 1.25
	if float(aim.of) > 0.0: UiLook.write(self, "%d / %d" % [int(aim.n), int(aim.of)], Vector2(x, y), s, UiLook.hue("good" if aim.n >= aim.of else "crit"), UiLook.strong, 1.0, 2.5)

func _map_wide(small: bool) -> float: return 200.0 if not small else 104.0
func _map_at(g: Vector2, small: bool) -> Vector2: return Vector2(g.x - _map_wide(small) * 0.5 - (22.0 if not small else 8.0), _map_wide(small) * 0.5 + (20.0 if not small else 8.0))
