class_name Edge
extends Node3D
## What is seen of a blow: the pale sweep a blade leaves in the air, the mark where it strikes, the ring of a parry, the glow on what is about to strike him. All of them short.
## Of use to others: `Edge.strike(place, 1.0)` a star (0: small, 1: large), `Edge.gash(place, way, 1.0)` a cut across a place, `Edge.clash(place, size)` a ring of light with sparks' rays.

const N := 40                      ## steps of a sweep
const LIFE := 0.16                 ## seconds it hangs in the air
static var it: Edge
static var _rim_mat: ShaderMaterial

var mine: Strip
var others: Array[Strip] = []      ## for the blades of those he fights: two strike at a time, and one may still be fading
var glows := []                    ## the soft glow on what is about to strike him: {m, mat, by, n: frames since it was asked for}
var marks := []                    ## {m, mat, t, life, kind}, each kept to be used again

## The sweep of one blade: a strip of forty steps which its shader lays along where the blade has been. (A mesh made anew each frame drew wrong.)
class Strip:
	extends MeshInstance3D
	var S := []                    ## [near end, far end, age]
	var life := LIFE
	var mat := ShaderMaterial.new()
	var was: Variant = null        ## the blow it belongs to
	var by: Foe = null

	func _init(over: int) -> void:
		mat.shader = load("res://shaders/ribbon.gdshader")
		mat.render_priority = over
		material_override = mat
		visible = false
		cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		custom_aabb = AABB(Vector3.ONE * -1e4, Vector3.ONE * 2e4)

	## on: the blow whose blade is cutting now, or null; a, b: the blade's two ends.
	func go(dt: float, on: Variant, a := Vector3.ZERO, b := Vector3.ZERO) -> void:
		for s: Array in S: s[2] += dt
		if on != null and dt > 0.0:
			if not is_same(was, on): S.clear()
			was = on
			S.append([a, b, 0.0])
		while S.size() and S[0][2] > life: S.pop_front()
		while S.size() > N: S.pop_front()
		visible = S.size() > 2
		if not visible: return
		var A := PackedVector4Array()
		var B := PackedVector4Array()
		for q: Array in S:
			A.append(Vector4(q[0].x, q[0].y, q[0].z, 1.0 - q[2] / life))
			B.append(Vector4(q[1].x, q[1].y, q[1].z, 0))
		mat.set_shader_parameter("uA", A)
		mat.set_shader_parameter("uB", B)
		mat.set_shader_parameter("uC", S.size())

func start() -> void:
	it = self
	name = "Edge"
	var v := PackedVector3Array()
	var ix := PackedInt32Array()
	for i in N:
		v.append(Vector3(i / (N - 1.0), 0, 0))
		v.append(Vector3(i / (N - 1.0), 1, 0))
		if i: ix.append_array([i * 2 - 2, i * 2 - 1, i * 2, i * 2, i * 2 - 1, i * 2 + 1])
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_INDEX] = ix
	var strip := ArrayMesh.new()
	strip.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	mine = Strip.new(10)
	mine.mesh = strip
	add_child(mine)
	for i in 3:
		var o := Strip.new(9)
		o.mesh = strip
		o.life = 0.11
		o.mat.set_shader_parameter("dull", 1.0)
		o.mat.set_shader_parameter("wide", 0.10)
		add_child(o)
		others.append(o)
	for i in 4: glows.append(_card("ripe", 9, 2.0).merged({"by": null, "n": 9}))
	for q: Array in [["star", 5], ["gash", 5], ["clash", 2], ["gleam", 1]]:
		for i: int in q[1]: marks.append(_card(q[0], 11 if q[0] == "star" else 12, 3.0).merged({"t": 9.0, "life": 0.1, "kind": q[0]}))

func _card(shader: String, over: int, margin: float) -> Dictionary:
	var m := MeshInstance3D.new()
	m.mesh = QuadMesh.new()
	var t := ShaderMaterial.new()
	t.shader = load("res://shaders/%s.gdshader" % shader)
	t.render_priority = over
	m.material_override = t
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visible = false
	m.extra_cull_margin = margin
	add_child(m)
	return {"m": m, "mat": t}

static func _mark(kind: String, at: Vector3, life: float, o: Dictionary) -> void:
	if it == null: return
	var b: Dictionary = {}
	for s: Dictionary in it.marks: if s.kind == kind and (b.is_empty() or s.t > b.t): b = s
	b.t = 0.0
	b.life = life
	b.m.position = at
	b.mat.set_shader_parameter("t", 0.0)
	for k: String in o: b.mat.set_shader_parameter(k, o[k])
	b.m.visible = true

## Where something struck.
static func strike(at: Vector3, big := 0.0) -> void: _mark("star", at, 0.17 if big > 0.0 else 0.12, {"s": randf() * TAU, "big": big})

## The way the blade went through what it struck: `along` its way in the world, drawn across the place.
static func gash(at: Vector3, along: Vector3, big := 0.0) -> void:
	var B := View.cam.global_basis
	_mark("gash", at, 0.17 if big > 0.0 else 0.12, {"turn": atan2(along.dot(B.y), along.dot(B.x)), "size": 0.54 if big > 0.0 else 0.42})

## Iron on iron: a parry.
static func clash(at: Vector3, size := 0.78) -> void: _mark("clash", at, 0.30, {"s": randf() * TAU, "size": size})

## The sun caught an instant in a blade drawn back: a blow is coming.
static func glint(at: Vector3, heavy := false) -> void: _mark("star", at, 0.24 if heavy else 0.17, {"s": 0.4, "big": 1.0 if heavy else 0.0})

## His own blade, wound up all the way: a small gleam at its point.
static func gleam(at: Vector3) -> void: _mark("gleam", at, 0.26, {"size": 0.26})

## What strikes him in a moment glows softly there; k: how near that is. Asked for anew each frame.
static func ripe(b: Foe, at: Vector3, k: float) -> void:
	var g: Dictionary = {}
	for q: Dictionary in it.glows:
		if is_same(q.by, b) or g.is_empty() and q.by == null: g = q
		if is_same(q.by, b): break
	if g.is_empty(): return
	g.by = b
	g.n = 0
	g.m.position = at
	g.m.visible = true
	g.mat.set_shader_parameter("k", k)
	g.mat.set_shader_parameter("size", 0.22 + 0.10 * k + (0.10 if b.K.boss else 0.0))

static func rim() -> ShaderMaterial:
	if _rim_mat == null:
		_rim_mat = ShaderMaterial.new()
		_rim_mat.shader = load("res://shaders/ripe_rim.gdshader")
		_rim_mat.render_priority = 8
	return _rim_mat

## on: the blow whose blade is cutting now, or null; g: the hand; near, far: the blade's two ends along it. real: these go by the player's own time, also while a blow holds the world still.
func tick(dt: float, real: float, on: Variant, g: Node3D, near: float, far: float) -> void:
	for s: Dictionary in marks:
		if not s.m.visible: continue
		s.t += real
		s.mat.set_shader_parameter("t", s.t / s.life)
		if s.t > s.life: s.m.visible = false
	for q: Dictionary in glows:
		q.n += 1
		if q.n > 2 and q.by != null:
			q.by = null
			q.m.visible = false
	var X := g.global_transform
	if on != null: mine.mat.set_shader_parameter("wide", 0.30 if on.get("end") else 0.20)
	mine.go(dt, on, X * Vector3(0, near, 0), X * Vector3(0, far, 0))

## The blades of those he fights, thinner and duller than his own, and only while they can hurt: after they have moved.
func foes(dt: float) -> void:
	for o in others:
		var b: Foe = o.by if is_instance_valid(o.by) else null
		var ends := b.cutting() if b else []
		if ends: o.go(dt, b.a, ends[0], ends[1])
		else:
			o.go(dt, null)
			if o.S.is_empty(): o.by = null

## One of them has begun to cut.
static func cut_by(b: Foe) -> void:
	var free: Strip = null
	for o in it.others:
		if is_same(o.by, b): return
		if o.by == null and free == null: free = o
	if free: free.by = b

## All of it gone at once (Foes.clear).
func drop() -> void:
	for o: Strip in [mine] + others:
		o.S.clear()
		o.by = null
		o.was = null
		o.visible = false
	for q: Dictionary in glows:
		q.by = null
		q.m.visible = false
	for s: Dictionary in marks: s.m.visible = false
