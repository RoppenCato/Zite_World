class_name UiFrames
extends Control
## His own frame and his target's, upper left as in the classics: face, name, level, health, rage or mana, what is laid on them; the target's cast; and the bar of a boss with its acts. Owner: Glenn.

const W := 206.0                    ## how wide the bars are
const FACE := 88.0
const AURA := 30.0

var _was := {}                      ## bar -> what it still shows of what was lost
var _me := UiPortrait.new(1.0)
var _it := UiPortrait.new(-1.0)
var _boss: Unit
var _act := 1
var _acts := 1
var _boss_t := 0.0
var _broke := {}                    ## a cast of the target that just ended: {name, t, hue}
var _dt := 0.0
var _t := 0.0
var _spots: Array = []              ## [Rect2, Callable that gives a card, Callable right click]
var _over := -1
var _mid := Vector2.ZERO

func start() -> void:
	add_child(_me)
	add_child(_it)
	mouse_exited.connect(func() -> void:
		_over = -1
		Ui.it.tip.away(self))
	var B := Bus.it
	B.target_changed.connect(func(u: Unit) -> void:
		_it.take(u)
		_was.erase("target")
		_broke = {})
	B.made.connect(func() -> void: _me.take(Combat.hero, true))
	B.worn.connect(func(_s: String, _i: Dictionary) -> void: _me.take(Combat.hero, true))
	B.boss_began.connect(func(u: Unit) -> void:
		_boss = u
		_act = 1
		_boss_t = 0.0
		_acts = maxi(1, _count(u)))
	B.boss_act.connect(func(u: Unit, act: int) -> void:
		_boss = u
		_act = act
		_acts = maxi(_acts, act))
	B.boss_ended.connect(func(_u: Unit, _won: bool) -> void: _boss = null)
	B.cast_broken.connect(func(u: Unit, _id: String, why: String) -> void: if u and u == Combat.target: _broke = {"name": "Broken" if why == "broken" else "Let go", "t": 0.0})

func boss() -> bool: return _boss != null
func has_bar(u: Unit) -> bool: return u != null and u == _boss

## How wide it is free at the very top, in the middle, between the target's frame and the small map; 0: too narrow for anything (large letters on a small screen).
func room() -> float:
	var s := Ui.stage()
	var w := (s.size.x * 0.5 - (12.0 + (FACE + W) * 2.0 + 40.0) - 12.0) * 2.0
	return w if w > 250.0 else 0.0

func _boss_top() -> float: return 0.0 if room() > 0.0 else 100.0
## Under the boss's bar: where the next thing may stand.
func boss_end() -> float: return _boss_top() + 78.0 + (16.0 if _boss and _boss != Combat.target and not _boss.cast.is_empty() else 0.0)

static func _count(u: Unit) -> int:
	if u == null or not FileAccess.file_exists("res://data/bosses.json"): return 1
	var a: Variant = Data.table("bosses").get(u.id, {})
	if not a is Dictionary: return 1
	var n: Variant = a.get("acts", 1)
	return n.size() if n is Array else n.size() if n is Dictionary else int(n)

func tick(dt: float) -> void:
	_dt = dt
	_t += dt
	_boss_t += dt
	if _broke:
		_broke.t += dt
		if _broke.t > 0.9: _broke = {}
	if Combat.hero: _me.take(Combat.hero)
	_it.take(Combat.target)
	_me.tick(dt)
	_it.tick(dt)
	if _boss and _boss_t > 1.0 and (_boss.dead or _boss.hp <= 0.0 or not Mobs.list.has(_boss)): _boss = null
	queue_redraw()

func _has_point(p: Vector2) -> bool: return _spots.any(func(q: Array) -> bool: return q[0].has_point(p))

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouse:
		var now := -1
		for i in _spots.size(): if _spots[i][0].has_point(e.position): now = i
		if now != _over or e is InputEventMouseMotion:
			_over = now
			var q: Dictionary = _spots[now][1].call() if now >= 0 and _spots[now][1].is_valid() else {}
			if q: Ui.it.tip.lay(q, self)
			else: Ui.it.tip.away(self)
		if e is InputEventMouseButton and e.pressed and now >= 0 and _spots[now].size() > 2 and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]: _spots[now][2].call(e.button_index)
		if e is InputEventMouseButton: accept_event()

func _draw() -> void:
	_spots.clear()
	mouse_filter = Control.MOUSE_FILTER_STOP
	var s := Ui.stage()
	var h := Combat.hero
	if h == null: return
	var at := s.position + Vector2(12, 10)
	_frame(at, h, _me, false)
	if Combat.target and Combat.target != h: _frame(at + Vector2(FACE + W + 40.0, 0), Combat.target, _it, true)
	if _boss: _boss_bar(s)

## One frame. turned: the face at the right, as the target's.
func _frame(at: Vector2, u: Unit, face: UiPortrait, turned: bool) -> void:
	var key := "target" if turned else "me"
	var fx := at.x + (W + FACE * 0.5 - 4.0 if turned else FACE * 0.5)
	var f := Vector2(fx, at.y + FACE * 0.5)
	var x := at.x if turned else at.x + FACE - 6.0
	if turned and UiHud.thing(u):      # no foe: its name, and what he laid on it
		var n := u.name if u.name else u.id.capitalize()
		var wide_ := minf(W, UiLook.wide(n, 17, UiLook.strong)) + 28.0
		UiLook.lay(self, "plate", Rect2(at.x, at.y + 4.0, wide_, 32.0))
		UiLook.write_in(self, n, Vector2(at.x + wide_ * 0.5, at.y + 26.0), W, 17, UiLook.hue("head"), UiLook.strong, 0.5, 2.0)
		_spots.append([Rect2(at.x, at.y, wide_, 38.0), Callable()])
		return _auras(Vector2(at.x, at.y + 44.0), u, true)
	var low := Color("4a2030") if turned and u.foe else Color("1d2b66")
	UiLook.lay(self, "plate", Rect2(x - (4.0 if turned else 16.0), at.y + 4.0, W + 20.0, 78.0))
	draw_circle(f, FACE * 0.42, low.darkened(0.25), true, -1.0, true)
	draw_circle(f + Vector2(0, FACE * 0.08), FACE * 0.33, low.lightened(0.10), true, -1.0, true)
	if face.there(): _round(f, FACE * 0.405, face.get_texture(), Color(0.5, 0.5, 0.55) if u.dead else Color.WHITE)
	else: Icons.draw_sign(self, face.mark(), f, FACE * 0.5, Color(0.8, 0.85, 1.0, 0.8))
	if u.in_fight: UiLook.put(self, "glow", f, FACE * 1.9, Color(1.0, 0.25, 0.15, 0.20 + 0.08 * sin(_t * 5.0)))
	UiLook.put(self, "portrait", f, FACE * 1.10, Color.WHITE if u.rank != "rare" else Color(0.85, 0.95, 1.25))
	if u.rank in ["boss", "elite", "rare"]: Icons.draw_sign(self, "crown" if u.rank != "rare" else "star", f - Vector2(0, FACE * 0.44), 30.0 if u.rank == "boss" else 25.0, UiLook.hue("metal") if u.rank != "rare" else Color("cfe4ff"))
	var b := f + Vector2(FACE * 0.34 * (1.0 if turned else -1.0), FACE * 0.34)
	UiLook.put(self, "badge", b, 34.0)
	UiLook.write(self, str(u.level if turned else Sheet.level), b + Vector2(0, 5.5), 15, UiHud.danger(u.level) if turned and u.foe else UiLook.hue("head"), UiLook.strong, 0.5, 2.0)
	var name_ := u.name if u.name else u.id.capitalize()
	if not turned: name_ = Sheet.name
	UiLook.write_in(self, name_, Vector2(x + 6.0 if not turned else x + W - 10.0, at.y + 23.0), W - 12.0, 17, UiLook.hue("head") if not turned else UiHud.danger(u.level) if u.foe else UiLook.hue("good"), UiLook.strong, 0.0 if not turned else 1.0, 2.0)
	var r := Rect2(x, at.y + 30.0, W, 23.0)
	_bar(key, r, u.hp, u.hp_max, UiLook.hue("health"), 15 if not u.dead else 0)
	if u.shield > 0.5: UiBox.nine(get_canvas_item(), "fill", Rect2(r.position + Vector2(4, 3), Vector2((r.size.x - 8.0) * clampf(u.shield / maxf(1.0, u.hp_max), 0.03, 1.0), 6.0)), Color(UiLook.hue("shield"), 0.9))
	if u.dead: UiLook.write(self, "Fallen", r.get_center() + Vector2(0, 5), 15, UiLook.hue("bad"), UiLook.strong, 0.5, 2.5)
	var y := at.y + 56.0
	if u.power_max > 0.0:
		_bar(key + "p", Rect2(x, y, W, 17.0), u.power, u.power_max, UiLook.hue(u.power_kind if u.power_kind else "mana"), 12)
		y += 20.0
	elif turned: y = at.y + 58.0
	_spots.append([Rect2(at.x, at.y, W + FACE, 80.0), Callable(), func(b2: int) -> void: if b2 == MOUSE_BUTTON_LEFT and u != Combat.hero: Combat.aim_at(u)])
	var ay := at.y + FACE + 6.0
	if turned:
		var c := u.cast
		var cr := Rect2(x + 22.0, at.y + 86.0, W - 22.0, 17.0)
		if not c.is_empty() and float(c.get("of", 0)) > 0.0:
			var can: bool = c.get("can_break", true)
			var k := clampf(float(c.t) / float(c.of), 0.0, 1.0)
			UiLook.bar(self, cr, 1.0 - k if c.get("channel", false) else k, UiLook.hue("cast" if can else "locked"))
			Icons.draw(self, str(c.get("icon", c.get("id", ""))), Rect2(x, at.y + 85.0, 19, 19))
			UiLook.write_in(self, str(c.get("name", "")), cr.get_center() + Vector2(0, 4.5), W - 60.0, 13, UiLook.hue("hud"), UiLook.strong, 0.5, 2.0)
			if not can: Icons.draw_sign(self, "shield", Vector2(cr.end.x + 10.0, cr.get_center().y), 18.0, UiLook.hue("locked"))
		elif _broke:
			UiLook.bar(self, cr, 1.0, Color(UiLook.hue("bad"), 1.0 - _broke.t), 0.0, true, 1.0 - _broke.t)
			UiLook.write(self, _broke.name, cr.get_center() + Vector2(0, 4.5), 13, UiLook.hue("hud", 1.0 - _broke.t), UiLook.strong, 0.5, 2.0)
		ay = at.y + 110.0
	_auras(Vector2(x if turned else at.x + 8.0, ay), u, turned)

func _bar(key: String, r: Rect2, v: float, most: float, c: Color, s: int) -> void:
	var k := clampf(v / maxf(most, 0.001), 0.0, 1.0)
	var was: float = maxf(k, float(_was.get(key, k))) if not key.ends_with("p") else k      # what was lost is shown of health only
	was = maxf(k, was - _dt * maxf(0.16, (was - k) * 1.8))
	_was[key] = was
	if key == "me" and k < 0.28: c = Color("f0503c").lerp(Color("ff9a80"), 0.5 + 0.5 * sin(_t * 7.0))
	UiLook.bar(self, r, k, c, was)
	if s: UiLook.write(self, "%s / %s" % [UiLook.num(ceilf(v)), UiLook.num(most)], r.get_center() + Vector2(0, s * 0.35), s, UiLook.hue("hud"), UiLook.strong, 0.5, 2.0)

## A picture cut round.
func _round(at: Vector2, r: float, t: Texture2D, tint: Color) -> void:
	var p := PackedVector2Array()
	var u := PackedVector2Array()
	for i in 40:
		var d := Vector2(sin(i * TAU / 40.0), -cos(i * TAU / 40.0))
		p.append(at + d * r)
		u.append(Vector2(0.5, 0.5) + d * 0.5)
	draw_polygon(p, PackedColorArray([tint]), u, t)

## The good ones first, then the bad: rimmed red on him, and on the target what he himself has laid larger.
func _auras(at: Vector2, u: Unit, turned: bool) -> void:
	var y := at.y
	for bad: bool in ([true, false] if turned else [false, true]):
		var x := at.x
		var any := false
		var L: Array = u.auras.filter(func(a: Dictionary) -> bool: return a.has("good")) if not bad else []      # his elixirs first: they stay longest, so the short ones do not push them about
		for a in L + u.auras.filter(func(q: Dictionary) -> bool: return not q in L):
			if bool(a.get("bad", false)) != bad or a.get("hidden", false): continue
			if x > at.x + W + (FACE if not turned else 10.0) - AURA:
				x = at.x
				y += AURA + 16.0
			any = true
			var r := Rect2(x, y, AURA, AURA)
			var icon := str(a.get("icon", ""))
			Icons.draw(self, icon if icon else str(a.get("id", "")), r.grow(-1.5))
			UiBox.nine(get_canvas_item(), "cell_rim", r, UiLook.hue(str(a.get("school", "bad"))) if bad and Rules.SCHOOLS.has(a.get("school", "")) else UiLook.hue("bad") if bad else UiLook.hue("metal"))
			var left := float(a.get("left", 0.0))
			if float(a.get("of", 0.0)) > 0.0:
				var blink := 1.0 if left > 4.0 else 0.65 + 0.35 * sin(_t * 9.0)
				UiLook.write(self, UiLook.time(left), Vector2(x + AURA * 0.5, y + AURA + 11.0), 12, UiLook.hue("hud", blink), UiLook.strong, 0.5, 2.0)
			if int(a.get("stacks", 1)) > 1: UiLook.write(self, str(int(a.stacks)), r.end - Vector2(2, 3), 14, UiLook.hue("hud"), UiLook.strong, 1.0, 2.5)
			_spots.append([r, func() -> Dictionary: return UiCard.aura(a), func(b: int) -> void: if b == MOUSE_BUTTON_RIGHT and not turned and not bad: Combat.lift(u, str(a.id))])
			x += AURA + 5.0
		if any: y += AURA + 18.0

func _boss_bar(s: Rect2) -> void:
	var w := minf(470.0, room()) if room() > 0.0 else 470.0      # as high as it goes: he himself is to be seen
	var x := s.get_center().x
	var y := _boss_top() + 37.0
	var a := clampf(_boss_t * 2.0, 0.0, 1.0)
	draw_texture_rect(UiLook.pic("strip"), Rect2(x - w * 0.8, y - 40.0, w * 1.6, 84.0), false, Color(1, 1, 1, 0.7 * a))
	UiLook.write_in(self, _boss.name, Vector2(x, y - 9.0), w + 8.0, 24, UiLook.hue("head", a), UiLook.title, 0.5, 3.5)
	var r := Rect2(x - w * 0.5, y, w, 21.0)
	var k := _boss.share()
	var was: float = maxf(k, float(_was.get("boss", k)))
	was = maxf(k, was - _dt * maxf(0.12, (was - k) * 1.4))
	_was["boss"] = was
	UiLook.bar(self, r, k, UiLook.hue("foe"), was, true, a)
	if _boss.shield > 0.5: UiBox.nine(get_canvas_item(), "fill", Rect2(r.position + Vector2(4, 3), Vector2((w - 8.0) * clampf(_boss.shield / _boss.hp_max, 0.02, 1.0), 6.0)), Color(UiLook.hue("shield"), 0.9 * a))
	UiLook.write(self, "%d%%" % ceili(k * 100.0), r.get_center() + Vector2(0, 5.5), 15, UiLook.hue("hud", a), UiLook.strong, 0.5, 2.5)
	for i in _acts:      # one crystal for each act, the one that goes on shines
		var at := Vector2(x + (i - (_acts - 1) * 0.5) * 24.0, r.end.y + 10.0)
		UiLook.put(self, "gem", at, 13.0 if i + 1 != _act else 17.0, Color(1, 1, 1, a) if i + 1 == _act else Color(0.45, 0.5, 0.7, a) if i + 1 > _act else Color(1.0, 0.75, 0.55, 0.7 * a))
	var c := _boss.cast
	if _boss == Combat.target or c.is_empty() or float(c.get("of", 0)) <= 0.0: return      # the target's frame shows it
	var q := Rect2(x - w * 0.36, r.end.y + 20.0, w * 0.72, 13.0)
	var can: bool = c.get("can_break", true)
	var t := clampf(float(c.t) / float(c.of), 0.0, 1.0)
	UiLook.bar(self, q, 1.0 - t if c.get("channel", false) else t, UiLook.hue("cast" if can else "locked"), 0.0, true, a)
	UiLook.write_in(self, str(c.get("name", "")), q.get_center() + Vector2(0, 4.0), q.size.x - 10.0, 12, UiLook.hue("hud", a), UiLook.strong, 0.5, 2.0)
