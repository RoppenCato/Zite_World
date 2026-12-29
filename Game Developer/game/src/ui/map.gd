class_name UiMap
extends RefCounted
## The world as a drawn map: taken from the ground itself once the world is built (heights, water, roads, woods), in the theme's colours, by a thread of its own. North is up.
## The small one stands on the glass (draw_small), the great one on its board (big_map.gd). What lies on both: Ui.mark, the world's zones and gates.

const N := 384                       ## points a side
const REACH := 62.0                  ## metres from him to the rim of the small map

var tex: ImageTexture
var x0 := -100.0                     ## the land the picture shows: x0..x1 both ways
var x1 := 100.0
var rim := Color.BLACK                ## the mean of its outermost ground, for what lies beyond the picture
var _job := -1
var _out := PackedByteArray()
var _built := -1

func _init() -> void: World.on_leave.append(leave)      # before the old land goes

func style() -> void: _built = -1

func step(_dt: float) -> void:
	if _job >= 0:
		if not WorkerThreadPool.is_task_completed(_job): return
		WorkerThreadPool.wait_for_task_completion(_job)
		_job = -1
		var im := Image.create_from_data(N, N, false, Image.FORMAT_RGB8, _out)
		var sum := Vector3.ZERO
		for i in N: for p: Vector2i in [Vector2i(i, 0), Vector2i(i, N - 1), Vector2i(0, i), Vector2i(N - 1, i)]:
			var q := im.get_pixelv(p)
			sum += Vector3(q.r, q.g, q.b) / (N * 4.0)
		rim = Color(sum.x, sum.y, sum.z)
		im.generate_mipmaps()
		tex = ImageTexture.create_from_image(im)
	if _built != World.built and Land.x1 > Land.x0:
		_built = World.built
		x0 = Land.x0
		x1 = Land.x1
		var C := {}
		for k: String in ["map_land", "map_high", "map_water", "map_ink"]: C[k] = UiLook.hue(k)
		_job = WorkerThreadPool.add_task(_paint.bind(x0, x1, C))

## The land or the scene goes while the thread still reads it: it is waited for.
func leave() -> void:
	if _job >= 0: WorkerThreadPool.wait_for_task_completion(_job)
	_job = -1
	tex = null

func _paint(a: float, b: float, C: Dictionary) -> void:
	var o := PackedByteArray()
	o.resize(N * N * 3)
	var s := (b - a) / N
	var hs := PackedFloat32Array()
	hs.resize((N + 1) * (N + 1))
	var top := 1.0
	for j in N + 1:
		for i in N + 1:
			var h := World.height(a + i * s, a + j * s)
			hs[j * (N + 1) + i] = h
			top = maxf(top, h)
	var land: Color = C.map_land
	var ink: Color = C.map_ink
	var sea: Color = C.map_water
	var tints := {"grass": land, "sand": land.lerp(Color("#f0dcae"), 0.55), "wetsand": land.lerp(Color("#d8c08c"), 0.5), "gravel": land.lerp(Color("#e8d6b0"), 0.75), "cobble": land.lerp(Color("#c8bfae"), 0.75), "rock": land.lerp(Color("#8d8a86"), 0.6),
		"snow": land.lerp(Color("#f4f6fa"), 0.75), "mud": land.lerp(Color("#7c6242"), 0.4)}
	for j in N:
		var z := a + (j + 0.5) * s
		for i in N:
			var x := a + (i + 0.5) * s
			var k := j * (N + 1) + i
			var h := hs[k]
			var y := World.water(x, z)
			var c: Color
			if y > h:
				var deep := clampf((y - h) / 5.0, 0.0, 1.0)
				c = sea.lightened(0.22 * (1.0 - deep)).darkened(0.12 * deep)
				if y - h < 0.35: c = c.lerp(ink, 0.55)
			else:
				var g := World.ground(x, z)
				c = tints.get(g, land)
				if g in ["grass", "snow", "rock"]:
					c = c.lerp(C.map_high, clampf(h / maxf(top, 8.0), 0.0, 1.0) * 0.6)
					var w := Land.wood(x, z)
					if w > 0.5: c = c.lerp(Color(c.r * 0.62, c.g * 0.78, c.b * 0.60), clampf((w - 0.5) * 2.4, 0.0, 0.75))
				var slope := (hs[k + 1] - h) + (hs[k + N + 1] - h)      # lit from the upper left
				c = c.darkened(clampf(-slope / s * 0.55, 0.0, 0.45)) if slope < 0.0 else c.lightened(clampf(slope / s * 0.35, 0.0, 0.25))
			var q := (j * N + i) * 3
			o[q] = int(clampf(c.r, 0.0, 1.0) * 255.0)
			o[q + 1] = int(clampf(c.g, 0.0, 1.0) * 255.0)
			o[q + 2] = int(clampf(c.b, 0.0, 1.0) * 255.0)
	_out = o

func uv(x: float, z: float) -> Vector2: return Vector2((x - x0) / (x1 - x0), (z - x0) / (x1 - x0))

# ---- what lies on it ----

## [{at, kind, words}]: what has been marked, and the gates of the world.
static func marks() -> Array:
	var l := []
	for g in World.gates: l.append({"at": g.at, "kind": "gate", "words": str(g.get("say", ""))})
	for id: String in Ui.marks:
		var m: Dictionary = Ui.marks[id]
		var at: Variant = m.at.call() if m.at is Callable else m.at
		if at is Vector3: l.append({"at": at, "kind": m.kind, "words": m.words})
	return l

## A mark by its kind: quest done foe home gate cave star, or any picture of game/ui/icon by its name.
static func draw_sign(c: CanvasItem, kind: String, p: Vector2, s := 1.0) -> void:
	var edge := UiLook.hue("edge")
	match kind:
		"quest", "done": UiLook.write(c, "!" if kind == "quest" else "?", p + Vector2(0, 9 * s), roundi(26 * s), UiLook.hue("crit"), UiLook.strong, 0.5, 3.0)
		"foe":
			c.draw_circle(p, 4.6 * s, edge, true, -1.0, true)
			c.draw_circle(p, 3.2 * s, UiLook.hue("bad"), true, -1.0, true)
		"home", "gate", "cave", "star":
			var q := PackedVector2Array()
			if kind == "home": q = PackedVector2Array([Vector2(0, -8), Vector2(9, 0), Vector2(6, 0), Vector2(6, 7), Vector2(-6, 7), Vector2(-6, 0), Vector2(-9, 0)])
			elif kind == "star": for i in 10: q.append(Vector2(sin(i * PI / 5.0), -cos(i * PI / 5.0)) * (9.0 if i % 2 == 0 else 4.0))
			else:
				q.append(Vector2(-6, 8))
				for i in 9: q.append(Vector2(-cos(i * PI / 8.0) * 6.0, -2.0 - sin(i * PI / 8.0) * 6.0))
				q.append(Vector2(6, 8))
			for k: Array in [[1.3, edge], [1.0, UiLook.hue({"home": "hud", "gate": "xp", "cave": "map_ink", "star": "crit"}[kind])]]:
				var l := PackedVector2Array()
				for v in q: l.append(p + v * s * float(k[0]))
				c.draw_colored_polygon(l, k[1])
		_:
			c.draw_circle(p, 11.0 * s, edge, true, -1.0, true)
			UiLook.draw_icon(c, {"shop": "coin", "smith": "axe"}.get(kind, kind), p, 18.0 * s)

## He himself: a pointed blade the way he faces. turn 0: up.
static func draw_him(c: CanvasItem, p: Vector2, turn: float, s := 1.0) -> void:
	for q: Array in [[1.35, UiLook.hue("edge")], [1.0, UiLook.hue("hud")]]:
		var l := PackedVector2Array()
		for v: Vector2 in [Vector2(0, -10), Vector2(6.5, 8), Vector2(0, 4.5), Vector2(-6.5, 8)]: l.append(p + (v * s * float(q[0])).rotated(turn))
		c.draw_colored_polygon(PackedVector2Array([l[0], l[1], l[2]]), q[1])
		c.draw_colored_polygon(PackedVector2Array([l[0], l[2], l[3]]), q[1])

# ---- the small one ----

func draw_small(c: CanvasItem, at: Vector2, r: float) -> void:
	if tex == null: return      # it is still being drawn
	var h := Main.it.hero
	var yaw := Main.it.view.yaw if Save.settings.turning_map else PI
	var fwd := Vector2(sin(yaw), cos(yaw))            # what is up on it, in the world's x and z
	var right := Vector2(-cos(yaw), sin(yaw))
	var k := r / REACH
	var big := r > 70.0
	c.draw_circle(at, r, UiLook.hue("map_water"), true, -1.0, true)
	var p := PackedVector2Array()
	var u := PackedVector2Array()
	for i in 72:
		var d := Vector2(sin(i * TAU / 72.0), -cos(i * TAU / 72.0))
		p.append(at + d * r)
		var w := (right * d.x - fwd * d.y) * REACH
		u.append(uv(h.at.x + w.x, h.at.z + w.y).clamp(Vector2.ZERO, Vector2.ONE))
	c.draw_polygon(p, PackedColorArray([Color.WHITE]), u, tex)
	var on := func(v: Vector3, to_rim: bool) -> Variant:
		var d := Vector2(v.x - h.at.x, v.z - h.at.z)
		var s := Vector2(d.dot(right), -d.dot(fwd)) * k
		if s.length() < r - 8.0: return at + s
		return at + s.normalized() * (r - 7.0) if to_rim else null
	for f in Mobs.list:
		if f.dead or f.at.distance_to(h.at) > REACH: continue
		var q: Variant = on.call(f.at, false)
		if q != null: draw_sign(c, "foe", q, 0.75 if big else 0.6)
	for m in marks():
		var q: Variant = on.call(m.at, m.kind in ["quest", "done", "star"])
		if q != null: draw_sign(c, m.kind, q, 0.85 if big else 0.65)
	var look := Vector2(sin(h.yaw), cos(h.yaw))
	draw_him(c, at, atan2(look.dot(right), look.dot(fwd)), 0.9 if big else 0.7)
	if UiLook.hud("flat", false):
		c.draw_arc(at, r, 0.0, TAU, 96, UiLook.hue("edge", 0.5), 7.0, true)
		c.draw_arc(at, r, 0.0, TAU, 96, UiLook.hue("hud"), 4.0, true)
	else: UiLook.put(c, "ring", at, r * 2.0 * 240.0 / 212.0, UiLook.hue(str(UiLook.hud("ring", "frame"))), UiLook.hue("metal"))
	var north := Vector2(-right.y, fwd.y)             # the world's -z, laid on the glass
	UiLook.write(c, "N", at + north * (r + 1.0) + Vector2(0, 5), 14, UiLook.hue("hud" if UiLook.hud("flat", false) else "head"), UiLook.strong, 0.5, 3.0)
	if Ui.where(): UiLook.write(c, Ui.where(), at + Vector2(0, r + (26.0 if big else 20.0)), 16 if big else 13, UiLook.hue("hud"), UiLook.strong, 0.5, 2.5)
