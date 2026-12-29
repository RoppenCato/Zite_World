class_name RpgShine
extends Node3D
## The light of skills, levels and loot: rings that run out over the ground, pools, a pillar, a crescent, balls that fly. Each is a small mesh with one shader (fx/shine.gdshader), lives its time and is gone.
## They lie on the ground as it is (the mesh follows World.height), are never a flash over the picture and never shake it.
##   RpgShine.ring(at, 3.0, colour)   pool(at, 4.0, colour)   warn(at, 4.0, colour, 0.4)   pillar(at, colour)   crescent(hero.at, yaw, 2.6, colour)   slash(at, 0.6, 2.4, colour)   thud(at, 1.2, colour)   motes(at, colour, 14)   bolt({...})

const SEGS := 40
const RINGS := 6
static var it: RpgShine

var live := []                     ## {node, t, of, tick}
static var _polar: ArrayMesh
static var _shader: Shader
static var _soft: GradientTexture2D

func _init() -> void:
	it = self
	_shader = load("res://src/rpg/fx/shine.gdshader")

static func mat(way: int, hue: Color, power := 1.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = _shader
	m.set_shader_parameter("way", way)
	m.set_shader_parameter("hue", hue)
	m.set_shader_parameter("power", power)
	return m

func _lay(mesh: Mesh, m: ShaderMaterial, at: Vector3, secs: float, tick := Callable()) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.position = at
	add_child(n)
	live.append({"node": n, "t": 0.0, "of": secs, "mat": m, "tick": tick})
	return n

func step(dt: float) -> void:
	var gone := false
	for q: Dictionary in live:
		q.t += dt
		if q.t >= q.of:
			gone = true
			if is_instance_valid(q.node): q.node.queue_free()
			continue
		if q.mat: q.mat.set_shader_parameter("age", q.t / q.of)
		if q.tick.is_valid(): q.tick.call(q.node, q.t, dt)
	if gone: live = live.filter(func(q: Dictionary) -> bool: return q.t < q.of)

# ---- on the ground ----

## A disc that lies on the land under it. UV: round, and from the middle out.
static func disc(at: Vector3, r: float, inner := 0.0) -> ArrayMesh:
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var ix := PackedInt32Array()
	for k in RINGS + 1:
		for i in SEGS + 1:
			var a := TAU * i / SEGS
			var d := lerpf(inner, r, float(k) / RINGS)
			var p := Vector3(sin(a) * d, 0.0, cos(a) * d)
			p.y = World.height(at.x + p.x, at.z + p.z) - at.y + 0.07 + 0.02 * d
			if absf(p.y) > 2.5: p.y = 0.08
			v.append(p)
			uv.append(Vector2(float(i) / SEGS, float(k) / RINGS))
	for k in RINGS:
		for i in SEGS:
			var a := k * (SEGS + 1) + i
			ix.append_array([a, a + 1, a + SEGS + 1, a + 1, a + SEGS + 2, a + SEGS + 1])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m

static func _down(at: Vector3) -> Vector3: return Vector3(at.x, World.height(at.x, at.z), at.z)
static func ring(at: Vector3, r: float, hue: Color, secs := 0.55, power := 1.4) -> void:
	if it: it._lay(disc(_down(at), r), mat(0, hue, power), _down(at), secs)
static func pool(at: Vector3, r: float, hue: Color, secs := 0.9, power := 1.1) -> void:
	if it: it._lay(disc(_down(at), r), mat(1, hue, power), _down(at), secs)
## The place something is about to come down on: its rim, and a floor that fills until it does.
static func warn(at: Vector3, r: float, hue: Color, secs := 0.4) -> void:
	if it: it._lay(disc(_down(at), r), mat(7, hue, 0.8), _down(at), secs)

# ---- standing up ----

static func pillar(at: Vector3, hue: Color, r := 0.95, high := 4.2, secs := 1.5, follow: Node3D = null) -> void:
	if it == null: return
	var c := CylinderMesh.new()
	c.top_radius = r * 0.92
	c.bottom_radius = r
	c.height = high
	c.cap_top = false
	c.cap_bottom = false
	c.radial_segments = 28
	c.rings = 1
	it._lay(c, mat(2, hue, 0.9), at + Vector3(0, high * 0.5, 0), secs, func(n: Node3D, _t: float, _dt: float) -> void: if is_instance_valid(follow): n.position = follow.position + Vector3(0, high * 0.5, 0))

static var _pane := QuadMesh.new()
## The cut a blade leaves in the air: whole as it lands, gone in a third of a second. It is turned to the eye and stays on whom it struck. at: a place, or a Callable that gives one. tip: how it leans, in radians.
static func slash(at: Variant, tip: float, long: float, hue: Color, secs := 0.34) -> void: _face(8, at, tip, Vector2(long, long * 0.30), hue, secs, 1.7)

## A blow with something blunt: a ring that opens towards the eye.
static func thud(at: Variant, r: float, hue: Color, secs := 0.32) -> void: _face(9, at, 0.0, Vector2(r, r) * 2.0, hue, secs, 1.4)

static func _face(way: int, at: Variant, tip: float, size: Vector2, hue: Color, secs: float, power: float) -> void:
	if it == null: return
	var goes := at is Callable
	var n := it._lay(_pane, mat(way, hue, power), at.call() if goes else at, secs, func(m: Node3D, _t: float, _dt: float) -> void:
		if goes: m.position = at.call()
		_to_eye(m, tip, size))
	_to_eye(n, tip, size)

static func _to_eye(n: Node3D, tip: float, size: Vector2) -> void:
	if View.cam: n.global_basis = View.cam.global_basis * Basis(Vector3.BACK, tip) * Basis.from_scale(Vector3(size.x, size.y, 1.0))

static var _crescents := {}
## A sweep of light at the height of his belt. from, over: where it begins and how far round it goes, in radians.
static func crescent(at: Vector3, yaw: float, r: float, hue: Color, over := TAU, secs := 0.32, high := 1.0, tip := 0.0) -> void:
	if it == null: return
	var key := "%.1f %.1f" % [r, over]
	if not _crescents.has(key):
		var v := PackedVector3Array()
		var uv := PackedVector2Array()
		var ix := PackedInt32Array()
		for i in SEGS + 1:
			var u := float(i) / SEGS
			var a := (u - 0.5) * over
			for k in 2:
				var d := r * (0.45 if k == 0 else 1.0)
				v.append(Vector3(sin(a) * d, 0.0, cos(a) * d))
				uv.append(Vector2(1.0 - u, k))
			if i: ix.append_array([i * 2 - 2, i * 2 - 1, i * 2, i * 2 - 1, i * 2 + 1, i * 2])
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = v
		arr[Mesh.ARRAY_TEX_UV] = uv
		arr[Mesh.ARRAY_INDEX] = ix
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		_crescents[key] = m
	var n := it._lay(_crescents[key], mat(3, hue, 1.6), at + Vector3(0, high, 0), secs)
	n.rotation = Vector3(0, yaw, 0)
	n.rotate_object_local(Vector3(0, 0, 1), tip)

## Bright motes thrown up from a place, falling or rising (lift).
static func motes(at: Vector3, hue: Color, n := 14, fast := 3.0, lift := -7.0, secs := 0.7, size := 0.07) -> void:
	if it == null: return
	var p := CPUParticles3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(size, size)
	var m := mat(5, hue, 2.0)
	p.mesh = q
	p.material_override = m
	p.one_shot = true
	p.explosiveness = 0.92
	p.amount = n
	p.lifetime = secs
	p.direction = Vector3.UP
	p.spread = 75.0
	p.initial_velocity_min = fast * 0.4
	p.initial_velocity_max = fast
	p.gravity = Vector3(0, lift, 0)
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.3
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.position = at
	p.particle_flag_align_y = false
	it.add_child(p)
	p.emitting = true
	it.live.append({"node": p, "t": 0.0, "of": secs + 0.2, "mat": null, "tick": func(o: Node3D, _t: float, _dt: float) -> void: if View.cam: o.basis = Basis.IDENTITY})

# ---- what flies ----

## A ball that always turns to the eye, for a bolt's head or a light over a hand.
static func ball(hue: Color, size: float, power := 1.6) -> MeshInstance3D:
	var q := QuadMesh.new()
	q.size = Vector2(size, size)
	var n := MeshInstance3D.new()
	n.mesh = q
	n.material_override = mat(5, hue, power)
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n

## Something thrown: {from, to (a place, or a Callable that gives one), speed, hue, size, shape (a name of game/shapes instead of a ball), arc (how high it rises on the way), spin, on: func()}
static func bolt(o: Dictionary) -> void:
	if it == null: return
	var hold := Node3D.new()
	it.add_child(hold)
	hold.position = o.from
	var hue: Color = o.get("hue", Color.WHITE)
	var ball_ := ball(hue, o.get("size", 0.5))
	hold.add_child(ball_)
	var thing: Node3D = null
	if o.has("shape") and Data.mesh(o.shape):
		var t := MeshInstance3D.new()
		t.mesh = Data.mesh(o.shape)
		t.material_override = Data.held()
		hold.add_child(t)
		thing = t
		ball_.visible = o.get("glow", true)
	var tail := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(o.get("size", 0.5) * 0.45, 1.0)
	q.center_offset = Vector3(0, 0.5, 0)
	tail.mesh = q
	tail.material_override = mat(6, hue, 1.4)
	tail.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hold.add_child(tail)
	var goal := func() -> Vector3: return o.to.call() if o.to is Callable else o.to
	var whole: float = maxf(0.3, (goal.call() - o.from).length())
	var S := {"gone": 0.0, "was": o.from}
	it.live.append({"node": hold, "t": 0.0, "of": 6.0, "mat": null, "tick": func(n: Node3D, _t: float, dt: float) -> void:
		var to: Vector3 = goal.call()
		S.gone = minf(1.0, S.gone + o.get("speed", 24.0) * dt / whole)
		var at: Vector3 = (o.from as Vector3).lerp(to, S.gone) + Vector3(0, o.get("arc", 0.0) * 4.0 * S.gone * (1.0 - S.gone), 0)
		var way: Vector3 = at - S.was
		if way.length() > 0.001 and View.cam:
			var to_eye: Vector3 = (View.cam.global_position - at).normalized()
			var side := way.normalized().cross(to_eye).normalized()
			var long := clampf(way.length() / maxf(0.004, dt) * 0.06, 0.2, 2.6)
			tail.global_transform = Transform3D(Basis(side, -way.normalized() * long, to_eye), at)
			ball_.global_transform = Transform3D(View.cam.global_basis, at)
			if thing: thing.global_transform = Transform3D(Basis(Quaternion(Vector3.UP, way.normalized())) * Basis(Vector3.UP, _t * o.get("spin", 0.0)) if not o.has("spin") else Basis(Vector3.UP, _t * o.spin) * Basis(Vector3.RIGHT, PI * 0.5), at)
		n.position = at
		S.was = at
		if S.gone >= 1.0:
			for q_: Dictionary in it.live: if q_.node == n: q_.t = 99.0
			if o.has("on"): o.on.call()})

## The jump of a spark from one to another: a crooked line that is gone at once.
static func spark(a: Vector3, b: Vector3, hue: Color, secs := 0.22) -> void:
	if it == null: return
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var ix := PackedInt32Array()
	var eye := View.cam.global_position if View.cam else a + Vector3(0, 3, 3)
	var n := maxi(3, int(a.distance_to(b) / 0.5))
	var was := a
	for i in n + 1:
		var u := float(i) / n
		var p := a.lerp(b, u) + (Vector3(randfn(0, 0.12), randfn(0, 0.12), randfn(0, 0.12)) if i and i < n else Vector3.ZERO)
		var side := (p - was if i else b - a).cross(eye - p).normalized() * 0.09
		v.append_array([p - side - a, p + side - a])
		uv.append_array([Vector2(0, 0.15), Vector2(1, 0.15)])
		if i: ix.append_array([i * 2 - 2, i * 2 - 1, i * 2, i * 2 - 1, i * 2 + 1, i * 2])
		was = p
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var M := mat(6, hue, 2.0)
	it._lay(m, M, a, secs, func(_n: Node3D, t: float, _dt: float) -> void: M.set_shader_parameter("power", 2.0 * (1.0 - t / secs)))
