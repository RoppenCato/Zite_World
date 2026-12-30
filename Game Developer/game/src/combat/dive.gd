class_name Dive
extends Node3D
## Under water, what is seen and heard of his breath: the ring of bubbles beside him, ten for a whole breath (no number: Robin's rule for the glass is that a thing shows itself), and the bubbles from his
## mouth. How he swims there, and that he rises by himself when it is out, is in hero.gd (_dives, _stand); that the eye goes under with him, in view.gd. The names: docs/state/combat.md. Owner: Neil.

const RING := 10               ## bubbles in the ring: BREATH / RING seconds each
const MANY := 48

static var it: Dive
static var _ring: Ring
static var _next := 0.0

class Bubble:
	var at := Vector3.ZERO
	var v := Vector3.ZERO
	var s := 0.05
	var n := 0.0
	var top := 0.0              ## the water's face: there it bursts

var _l: Array[Bubble] = []
var _mm: MultiMesh

static func start(main: Node3D) -> void:
	it = Dive.new()
	main.add_child(it)
	it.top_level = true
	it._made()
	_next = 0.0

func _made() -> void:
	var glass := CanvasLayer.new()
	glass.layer = 5
	add_child(glass)
	_ring = Ring.new()
	_ring.set_anchors_preset(Control.PRESET_FULL_RECT)
	_ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
	glass.add_child(_ring)
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/bubble.gdshader")
	q.material = m
	_mm = MultiMesh.new()
	_mm.transform_format = MultiMesh.TRANSFORM_3D
	_mm.mesh = q
	_mm.instance_count = MANY
	_mm.visible_instance_count = 0
	var o := MultiMeshInstance3D.new()
	o.multimesh = _mm
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	o.custom_aabb = AABB(Vector3(-40, -40, -40), Vector3(80, 80, 80))
	add_child(o)

static func tick(dt: float) -> void:
	if it == null or not is_instance_valid(it) or Hero.it == null: return
	var h := Hero.it
	_ring.tick_(dt, h)
	if h.under:
		_next -= dt
		if _next <= 0.0:
			_next = randf_range(0.5, 1.6) if h.breath > Hero.BREATH * 0.3 else randf_range(0.2, 0.6)
			puff(h.spot("mouth") + Vector3(sin(h.yaw), 0, cos(h.yaw)) * 0.12, randi_range(1, 4), 0.05)
			if randf() < 0.5: Feel.sound("bubbles", null, 0.35, randf_range(0.9, 1.2), "swim")
	it._rise(dt)

## So many bubbles from here, up to the water's face.
static func puff(at: Vector3, n: int, wide := 0.05, push := Vector3.ZERO) -> void:
	if it == null: return
	for i in n:
		if it._l.size() >= MANY: it._l.pop_front()
		var b := Bubble.new()
		b.at = at + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * wide
		b.v = push + Vector3(randf_range(-0.4, 0.4), randf_range(0.0, 0.5), randf_range(-0.4, 0.4))
		b.s = lerpf(0.035, 0.12, pow(randf(), 2.0))
		b.n = randf() * TAU
		b.top = World.water(at.x, at.z)
		it._l.append(b)

func _rise(dt: float) -> void:
	if _l.is_empty():
		if _mm.visible_instance_count: _mm.visible_instance_count = 0
		return
	global_position = Hero.it.at
	for b in _l:
		b.n += dt * 7.0
		b.v.y = lerpf(b.v.y, 1.1 + b.s * 8.0, minf(1.0, dt * 3.0))
		b.v.x = lerpf(b.v.x, sin(b.n) * 0.28, minf(1.0, dt * 3.0))
		b.v.z = lerpf(b.v.z, cos(b.n * 0.8) * 0.28, minf(1.0, dt * 3.0))
		b.at += b.v * dt
		b.s += dt * 0.006
	_l = _l.filter(func(b: Bubble) -> bool: return b.at.y < b.top)
	for i in _l.size(): _mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * _l[i].s), _l[i].at - Hero.it.at))
	_mm.visible_instance_count = _l.size()

## Ten bubbles in a ring at his side on the glass. They go one by one, the way the hand of a clock goes; with the last three it trembles. Up again they come back quickly, and then the ring goes.
class Ring extends Control:
	var on := 0.0
	var left := 1.0                ## the share of his breath
	var gone := PackedFloat32Array()      ## how far each has burst, 0 to 1
	var _at := Vector2.INF
	var _t := 0.0

	func tick_(dt: float, h: Hero) -> void:
		_t += dt
		left = h.breath / Hero.BREATH
		var wants := (h.under and not Combat.hero.has("gills") or left < 1.0) and not h.down and not Ui.it.hud.unseen and not Ui.shown.has("map")
		on = move_toward(on, 1.0 if wants else 0.0, dt * (4.0 if wants else 1.6))
		visible = on > 0.0
		if not visible:
			_at = Vector2.INF
			return
		if gone.is_empty(): gone.resize(RING)
		for i in RING: gone[i] = move_toward(gone[i], 0.0 if left * RING > float(i) + 0.001 else 1.0, dt * 4.5)
		var p: Variant = UiHud.on_glass(h.at + Vector3(0, 1.1 * h.grown, 0))
		var glass := Ui.size()
		var to: Vector2 = (p if p != null else Vector2(glass.x * 0.5, glass.y)) + Vector2(112, -34)
		to = to.clamp(Vector2(70, 150), glass - Vector2(70, 230))      # where the eye stands over him he is below the glass: the ring is not, nor under the bars
		_at = to if _at == Vector2.INF else _at.lerp(to, 1.0 - exp(-dt * 9.0))
		queue_redraw()

	func _draw() -> void:
		if _at == Vector2.INF: return
		var few := left < 0.31
		for i in RING:
			var a := -PI * 0.5 - TAU * i / RING
			var g := gone[i]
			if g >= 1.0: continue
			var c := _at + Vector2(cos(a), sin(a)) * 29.0
			c.y += sin(_t * 2.2 + i * 1.3) * 1.1
			if few: c += Vector2(sin(_t * 31.0 + i * 2.0), cos(_t * 27.0 + i)) * 0.9
			var r := (7.2 + 0.5 * sin(_t * 3.0 + i)) * (1.0 + 0.7 * g) * (0.6 + 0.4 * on)
			var k := on * (1.0 - g)
			draw_circle(c, r + 1.2, Color(0.02, 0.10, 0.22, 0.35 * k), true, -1.0, true)
			draw_circle(c, r, Color(0.45, 0.82, 1.0, 0.38 * k), true, -1.0, true)
			draw_arc(c, r - 0.6, 0.0, TAU, 24, Color(0.88, 0.98, 1.0, 0.95 * k), 1.5, true)
			draw_circle(c + Vector2(-0.34, -0.36) * r, r * 0.24, Color(1, 1, 1, 0.95 * k), true, -1.0, true)
