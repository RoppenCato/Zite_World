class_name UiFrames
extends Control
## Whom he has chosen, right of the middle: face, name, level, rank, health, its cast, what he laid on it; what is laid on himself, under his bows (UiVitals); and the bar of a boss with its acts. Owner: Glenn.

const WIDE := 262.0                 ## the frame of whom he has chosen, and how far right of the middle it begins
const ASIDE := 226.0
const FACE := 64.0
const AURA := 26.0
const GAP := 6.0

var _was := {}                      ## bar -> what it still shows of what was lost
var _me := UiPortrait.new(1.0)     ## his own face: kept for who asks for it (the tests); it stands nowhere on the glass now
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

## How wide it is free at the very top, in the middle, beside the small map; 0: too narrow for anything (large letters on a small screen).
func room() -> float:
	var s := Ui.stage()
	var w := s.size.x - 2.0 * 262.0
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
	_it.take(Combat.target)
	if _me.unit_: _me.tick(dt)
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
	var h := Combat.hero
	if h == null: return
	var V := Ui.it.hud.vitals
	if V.here > 0.5:      # left of the number of his health; where a board stands there, under it to the right
		var at := V.row()
		var led := Ui.shown.any(func(n: String) -> bool: return Ui.get_panel(n).get_global_rect().intersects(Rect2(at.x - 120.0, at.y, 120.0, 40.0)))
		_auras(at + (Vector2(0, 24.0) if led else Vector2.ZERO), h, 236.0, true, led)
	if Combat.target and Combat.target != h: _frame(Combat.target)
	if _boss: _boss_bar(Ui.stage())

## Whom he has chosen: right of the middle, so near that he reads it without leaving the fight with his eyes, and clear of whom he strikes (Robin, 2026-12-30: "in the middle right, with health and castbar").
func target_rect() -> Rect2:
	var s := Ui.stage()
	var x := s.get_center().x + ASIDE
	for n: String in Ui.shown:      # beside a board, not under it
		var p := Ui.get_panel(n)
		var r := p.get_global_rect()
		if p.place == "right": x = minf(x, r.position.x - WIDE - 12.0)
		elif p.place == "left": x = maxf(x, r.end.x + 12.0)
	return Rect2(roundf(minf(x, s.end.x - WIDE - 12.0)), roundf(s.size.y * 0.425), WIDE, 56.0)

func _frame(u: Unit) -> void:
	var R := target_rect()
	var at := R.position
	var name_ := u.name if u.name else u.id.capitalize()
	if UiHud.thing(u):      # no foe: its name, and what he laid on it
		var wide_ := minf(WIDE, UiLook.wide(name_, 17, UiLook.strong) + 28.0)
		UiLook.lay(self, "plate", Rect2(at.x, at.y, wide_, 32.0))
		UiLook.write_in(self, name_, Vector2(at.x + wide_ * 0.5, at.y + 22.0), WIDE - 20.0, 17, UiLook.hue("head"), UiLook.strong, 0.5, 2.0)
		_spots.append([Rect2(at.x, at.y, wide_, 34.0), Callable()])
		_auras(at + Vector2(0, 40.0), u, WIDE, false)
		return
	var c := u.cast
	var casts: bool = not c.is_empty() and float(c.get("of", 0)) > 0.0
	UiLook.lay(self, "plate", Rect2(at.x + 14.0, at.y - 4.0, WIDE - 8.0, 60.0 + (26.0 if casts or _broke else 0.0)), 0.92)
	var f := at + Vector2(FACE * 0.5 - 6.0, 26.0)
	var low := Color("4a2030") if u.foe else Color("1d2b66")
	draw_circle(f, FACE * 0.42, low.darkened(0.25), true, -1.0, true)
	draw_circle(f + Vector2(0, FACE * 0.08), FACE * 0.33, low.lightened(0.10), true, -1.0, true)
	if _it.there(): _round(f, FACE * 0.405, _it.get_texture(), Color(0.5, 0.5, 0.55) if u.dead else Color.WHITE)
	else: Icons.draw_sign(self, _it.mark(), f, FACE * 0.5, Color(0.8, 0.85, 1.0, 0.8))
	UiLook.put(self, "portrait", f, FACE * 1.10, Color.WHITE if u.rank != "rare" else Color(0.85, 0.95, 1.25))
	if u.rank in ["boss", "elite", "rare"]: Icons.draw_sign(self, "crown" if u.rank != "rare" else "star", f - Vector2(0, FACE * 0.46), 25.0 if u.rank == "boss" else 21.0, UiLook.hue("metal") if u.rank != "rare" else Color("cfe4ff"))
	var b := f + Vector2(-FACE * 0.32, FACE * 0.36)
	UiLook.put(self, "badge", b, 29.0)
	UiLook.write(self, str(u.level), b + Vector2(0, 5.0), 14, UiHud.danger(u.level) if u.foe else UiLook.hue("head"), UiLook.strong, 0.5, 2.0)
	var x := at.x + FACE - 2.0
	var w := WIDE - FACE - 6.0
	var rank: String = {"boss": "Boss", "elite": "Elite", "rare": "Rare"}.get(u.rank, "")
	var rw := UiLook.wide(rank, 13, UiLook.soft) + 8.0 if rank else 0.0
	if u.rank != "rare" and UiLook.wide(name_, 17, UiLook.strong) > w - rw - 4.0:      # a long name has the whole line: the crown says the rest
		rank = ""
		rw = 0.0
	if rank: UiLook.write(self, rank, Vector2(x + w - 2.0, at.y + 16.0), 13, UiLook.hue("legendary" if u.rank == "boss" else "crit" if u.rank == "elite" else "rare").lightened(0.25), UiLook.soft, 1.0, 2.0)
	UiLook.write_in(self, name_, Vector2(x + 3.0, at.y + 16.0), w - rw - 4.0, 17, UiHud.danger(u.level).lightened(0.12) if u.foe else UiLook.hue("good"), UiLook.strong, 0.0, 2.5)
	var r := Rect2(x, at.y + 23.0, w, 22.0)
	_bar("target", r, u.hp, u.hp_max, UiLook.hue("foe" if u.foe else "health"), 15 if not u.dead else 0)
	if u.shield > 0.5: UiBox.nine(get_canvas_item(), "fill", Rect2(r.position + Vector2(4, 3), Vector2((r.size.x - 8.0) * clampf(u.shield / maxf(1.0, u.hp_max), 0.03, 1.0), 6.0)), Color(UiLook.hue("shield"), 0.9))
	if u.dead: UiLook.write(self, "Fallen", r.get_center() + Vector2(0, 5), 15, UiLook.hue("bad"), UiLook.strong, 0.5, 2.5)
	var tall := 56.0
	var cr := Rect2(x + 22.0, at.y + 52.0, w - 22.0, 19.0)
	if casts:
		var can: bool = c.get("can_break", true)
		var k := clampf(float(c.t) / float(c.of), 0.0, 1.0)
		UiLook.bar(self, cr, 1.0 - k if c.get("channel", false) else k, UiLook.hue("cast" if can else "locked"))
		Icons.draw(self, str(c.get("icon", c.get("id", ""))), Rect2(x, at.y + 51.5, 20, 20))
		UiLook.write_in(self, str(c.get("name", "")), cr.get_center() + Vector2(0, 5.0), cr.size.x - 14.0, 14, UiLook.hue("hud"), UiLook.strong, 0.5, 2.5)
		if not can: Icons.draw_sign(self, "shield", Vector2(cr.end.x - 1.0, cr.position.y), 17.0, UiLook.hue("locked"))
	elif _broke:
		UiLook.bar(self, cr, 1.0, Color(UiLook.hue("bad"), 1.0 - _broke.t), 0.0, true, 1.0 - _broke.t)
		UiLook.write(self, _broke.name, cr.get_center() + Vector2(0, 5.0), 14, UiLook.hue("hud", 1.0 - _broke.t), UiLook.strong, 0.5, 2.0)
	if casts or _broke: tall = 80.0
	_spots.append([Rect2(at.x, at.y - 6.0, WIDE, tall + 4.0), Callable()])
	_auras(at + Vector2(FACE - 2.0, 84.0), u, w, false)      # always as low: they do not jump as it begins to cast

func _bar(key: String, r: Rect2, v: float, most: float, c: Color, s: int) -> void:
	var k := clampf(v / maxf(most, 0.001), 0.0, 1.0)
	var was: float = maxf(k, float(_was.get(key, k))) if not key.ends_with("p") else k      # what was lost is shown of health only
	was = maxf(k, was - _dt * maxf(0.16, (was - k) * 1.8))
	_was[key] = was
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

## What is laid on somebody, small, with its time running out. On him: a row under the bows that grows to the left, what harms him nearest to him and rimmed red. On whom he has chosen: his own burns and bleeds first.
func _auras(at: Vector2, u: Unit, wide_: float, him: bool, rightward := false) -> void:
	var L: Array = []
	for bad: bool in [true, false]:
		for a: Dictionary in u.auras: if bool(a.get("bad", false)) == bad and not a.get("hidden", false) and not (not bad and (a.has("good") or _comes_and_goes(a))): L.append(a)
	for a: Dictionary in u.auras: if a.has("good") and not a.get("bad", false): L.append(a)      # his elixirs last: they stay longest, so the short ones do not push them about
	for a: Dictionary in u.auras: if not a.get("bad", false) and not a.has("good") and not a.get("hidden", false) and _comes_and_goes(a): L.append(a)      # and outside them what is there whenever she stands still (Grounded)
	var n := maxi(1, int((wide_ + GAP) / (AURA + GAP)))
	for i in L.size():
		var a: Dictionary = L[i]
		var bad: bool = a.get("bad", false)
		var col := i % n
		var r := Rect2(at.x - AURA - col * (AURA + GAP) if him and not rightward else at.x + col * (AURA + GAP), at.y + (i / n) * (AURA + 16.0), AURA, AURA)
		var strong := maxf(0.6, Ui.it.hud.vitals.strong()) if him else 1.0
		var icon := str(a.get("icon", ""))
		Icons.draw(self, icon if icon else str(a.get("id", "")), r.grow(-1.5), Color(1, 1, 1, strong))
		var left := float(a.get("left", 0.0))
		var of := float(a.get("of", 0.0))
		if of > 0.0: UiCells.sweep(self, r.grow(-1.5), clampf(1.0 - left / of, 0.0, 1.0) * 0.999)
		if bad and him: UiBox.nine(get_canvas_item(), "cell_glow", r.grow(3.0), Color(UiLook.hue("bad"), strong))
		UiBox.nine(get_canvas_item(), "cell_rim", r, Color(UiLook.hue(str(a.get("school", "bad"))) if not him and Rules.SCHOOLS.has(a.get("school", "")) else UiLook.hue("bad") if bad else UiLook.hue("metal"), strong))
		if of > 0.0:
			var blink := 1.0 if left > 4.0 else 0.65 + 0.35 * sin(_t * 9.0)
			UiLook.write(self, UiLook.time(left), Vector2(r.get_center().x, r.end.y + 10.0), 12, UiLook.hue("hud", blink * strong), UiLook.strong, 0.5, 2.5)
		if int(a.get("stacks", 1)) > 1: UiLook.write(self, str(int(a.stacks)), r.end - Vector2(1, 3), 14, UiLook.hue("hud"), UiLook.strong, 1.0, 2.5)
		_spots.append([r, func() -> Dictionary: return UiCard.aura(a), func(b: int) -> void: if b == MOUSE_BUTTON_RIGHT and him and not bad and not _comes_and_goes(a) and (not a.get("spins", false) or a.id in Does.STOPS): Combat.lift(u, str(a.id))])      # Bladestorm goes on to its end

## It has no end of its own and no number.
static func _comes_and_goes(a: Dictionary) -> bool: return float(a.get("of", 0.0)) <= 0.0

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
