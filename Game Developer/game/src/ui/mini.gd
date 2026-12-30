class_name UiMini
extends Control
## The small round map, upper right: the land about him, north up, foes, people, quests; where he is and what hour it is. The wheel over it goes nearer or farther, a click opens the great one. Owner: Glenn.

const R := 84.0
const LOW := 10.0 + 24.0 + R * 2.0 + 34.0        ## where it ends, for what stands under it

var _t := 0.0
var _seen := 130.0                                ## metres from its middle to its edge
var _wide := 130.0                                ## the same as he wants it, out in the land; in a town it goes nearer by itself, for there the signs stand close
var _town := 78.0                                 ## and there
var _over := false
var _off := PackedVector2Array()                  ## how far each of the near marks is pushed from where it is
var _off_of := 0
var _land := 0.0                                  ## until it is asked again in which land he stands

func start() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_exited.connect(func() -> void: _over = false)

func tick(dt: float) -> void:
	_t += dt
	_land -= dt
	if _land <= 0.0:
		_land = 1.0
		var z := Zones.at(Main.it.hero.at.x, Main.it.hero.at.z)
		if z: UiMap.lands[z] = true
		UiPages.walk(Main.it.hero.at.x, Main.it.hero.at.z)
		UiPages.here(UiPages.at(Main.it.hero.at.x, Main.it.hero.at.z))
	_seen = lerpf(_seen, _town if Ui.place.hub else _wide, 1.0 - exp(-6.0 * dt))
	if absf(_seen - (_town if Ui.place.hub else _wide)) < 0.5: _seen = _town if Ui.place.hub else _wide
	queue_redraw()

func _mid() -> Vector2:
	var s := Ui.stage()
	return Vector2(s.end.x - 14.0 - R - 12.0, 10.0 + 26.0 + R)
func _has_point(p: Vector2) -> bool: return p.distance_to(_mid()) < R + 8.0

func _away() -> bool: return Ui.shown.any(func(n: String) -> bool: return Ui.get_panel(n).place == "mid" and n != "talents" and n != "map")
## What it covers with the name over it and the hour under it; no size: a board stands there.
func area() -> Rect2: return Rect2() if _away() else Rect2(_mid().x - 112.0, 6.0, 224.0, LOW - 6.0)

func _draw() -> void:
	if _away(): return
	var h := Main.it.hero
	var m := _mid()
	var name_ := Ui.where()
	UiLook.lay(self, "plate", Rect2(m.x - 112.0, 6.0, 224.0, 27.0))
	UiLook.write_in(self, name_, Vector2(m.x, 25.0), 206.0, 16, UiLook.hue("head"), UiLook.strong, 0.5, 2.0)
	draw_circle(m, R + 2.0, Color("10183f"), true, -1.0, true)
	var t := UiMap.picture()
	var k := _seen / UiMap.wide()
	var c := UiMap.uv(h.at.x, h.at.z)
	var p := PackedVector2Array()
	var u := PackedVector2Array()
	for i in 56:
		var d := Vector2(sin(i * TAU / 56.0), -cos(i * TAU / 56.0))
		p.append(m + d * R)
		u.append(c + d * k)
	draw_polygon(p, PackedColorArray([Color(0.92, 0.94, 1.0)]), u, t)
	var px := R / _seen
	for f in Folk.list: if not UiMap.serves(Folk.people[f.id]): _dot(m, h, f.at, px, Color("8fe07a"), 2.6)
	for f in Mobs.list:
		if not f.dead and f.at.distance_to(h.at) < 60.0: _dot(m, h, f.at, px, UiLook.hue("foe") if f != Combat.target else UiLook.hue("crit"), 2.6 if f != Combat.target else 3.6)
	var L := UiMap.marks(true)
	var near := L.filter(func(q: Dictionary) -> bool: return q.kind != "area" and Vector2(q.at.x - h.at.x, q.at.z - h.at.z).length() * px < R + 30.0)
	_spread(near, px)
	for q: Dictionary in L:
		var at: Vector3 = q.at
		var d := Vector2(at.x - h.at.x, at.z - h.at.z) * px
		if q.kind == "area":
			var r := float(q.get("r", 0.0)) * px
			if d.length() < R + r: _area(m, d, r)
			continue
		var i := near.find(q)
		if i >= 0: d += _off[i]
		if d.length() > R - 9.0:
			if q.get("dim", false) or q.get("unlit", false) and q.id != Ui.place.hub or not (q.kind == "?" or q.kind == "waystone" and d.length() < R * 3.0): continue      # its rim shows the way to what can be handed in, not every quest of the land; to a stone he has not touched only in its own town
			d = d.normalized() * (R - 9.0)
		if q.kind in ["!", "?"]:
			var w := 21.0 if q.get("dim", false) else 24.0
			draw_texture_rect(UiPlates.mark_pic(q.kind + ("-" if q.get("dim", false) else ""), true), Rect2(m + d - Vector2(w, w) * 0.5, Vector2(w, w)), false)
			continue
		UiMap.draw_mark(self, q, m + d, 0.74 if q.kind in UiMap.SERVES else 0.82)
	UiMap.draw_him(self, m, h.yaw, 0.9)
	UiLook.put(self, "ring", m, R * 240.0 / 106.0)
	UiLook.write(self, "N", m + Vector2(0, -R + 14.0), 13, UiLook.hue("head"), UiLook.strong, 0.5, 2.5)
	var hour := fposmod(World.clock, 24.0)
	var b := m + Vector2(0, R + 15.0)
	UiLook.lay(self, "plate", Rect2(b.x - 42.0, b.y - 12.0, 84.0, 24.0))
	Icons.draw_sign(self, "sun" if hour > 6.0 and hour < 20.0 else "moon", b - Vector2(25, 0), 17.0, Color("ffd76a") if hour > 6.0 and hour < 20.0 else Color("bcd0ff"))
	UiLook.write(self, "%02d:%02d" % [int(hour), int(fposmod(hour, 1.0) * 60.0)], b + Vector2(10, 5), 15, UiLook.hue("hud"), UiLook.strong, 0.5, 1.5)

## Reckoned on the ground and not on the glass, and only when others are near: so they stand still while he walks.
func _spread(near: Array, px: float) -> void:
	var P := PackedVector2Array()
	for q: Dictionary in near: P.append(Vector2(q.at.x, q.at.z) * px)
	var key := hash(P)
	if key == _off_of and _off.size() == P.size(): return
	_off_of = key
	_off = UiMap.apart(P, near.map(func(q: Dictionary) -> bool: return not q.kind in UiMap.SERVES), 17.5)
	for i in P.size(): _off[i] -= P[i]

func _dot(m: Vector2, h: Hero, at: Vector3, px: float, c: Color, r: float) -> void:
	var d := Vector2(at.x - h.at.x, at.z - h.at.z) * px
	if d.length() > R - 5.0: return
	draw_circle(m + d, r + 1.2, Color(0.03, 0.03, 0.1, 0.85), true, -1.0, true)
	draw_circle(m + d, r, c, true, -1.0, true)

## A place of a quest, cut by the rim.
func _area(m: Vector2, d: Vector2, r: float) -> void:
	var a := PackedVector2Array()
	var b := PackedVector2Array()
	for i in 40:
		var q := Vector2(sin(i * TAU / 40.0), cos(i * TAU / 40.0))
		a.append(d + q * r)
		b.append(q * (R - 1.0))
	for l in Geometry2D.intersect_polygons(a, b):
		var p := PackedVector2Array()
		for q in l: p.append(q + m)
		if p.size() > 2: draw_colored_polygon(p, Color(1.0, 0.78, 0.25, 0.20))      # gold as the quests' signs are: in blue the marsh, the coast and the snow looked like one lake (Ross)
		p.append(p[0])
		draw_polyline(p, Color(1.0, 0.88, 0.45, 0.9), 1.6, true)

func _zoom(by: float) -> void:
	if Ui.place.hub: _town = clampf(_town * by, 45.0, 400.0)
	else: _wide = clampf(_wide * by, 60.0, 400.0)

func _gui_input(e: InputEvent) -> void:
	if not e is InputEventMouseButton or not e.pressed: return
	accept_event()
	match e.button_index:
		MOUSE_BUTTON_WHEEL_UP: _zoom(1.0 / 1.25)
		MOUSE_BUTTON_WHEEL_DOWN: _zoom(1.25)
		MOUSE_BUTTON_LEFT: Ui.open("map")
