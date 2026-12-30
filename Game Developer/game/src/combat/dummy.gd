class_name PracticeDummy
extends Unit
## A practice dummy: a post with straw arms that takes every blow and mends itself. For the warriors' yard and for every test of the fight. Combat.dummy(at, level, {"mortal": true, "hp": 500, "rank": "boss", "name": ..}).

var mortal := false
var walks := false               ## it lets itself be thrown about, as a mob does
var _calm := 0.0
var _rock := Vector2.ZERO
var _rock_v := Vector2.ZERO
var _carry := {}
var _up := 0.0
var _vy := 0.0
var _lies := 0.0

func _init(where: Vector3, level_ := 1, o := {}) -> void:
	id = "dummy"
	name = "Practice Dummy"
	level = level_
	race = "construct"
	hp_max = roundf(Rules.curve("mob_hp", level) * 4.0)
	r = 0.42
	tall = 1.75
	yaw = PI
	for k: String in o: if k in self: set(k, o[k])
	hp = hp_max
	at = Vector3(where.x, _bears(where, 1.0), where.z)
	node = _made()
	Main.it.add_child(node)
	node.position = at
	node.rotation.y = yaw
	Bus.it.hit.connect(_hit)

## Straw and wood float: in deep water it stands in it to the chest.
func _bears(p: Vector3, up: float) -> float: return maxf(World.floor_at(p.x, p.z, p.y + up), World.water(p.x, p.z) - tall * 0.6)

## A post in a wooden cross, sacks of straw tied round it, a painted board on the chest. In the colours and the light of the game's things (Look, "thing").
func _made() -> Node3D:
	if Models.has("props/dummy"): return Models.make("props/dummy")
	if _mesh == null: _mesh = _build()
	var m := MeshInstance3D.new()
	m.mesh = _mesh
	m.material_override = Look.mat("thing")
	var n := Node3D.new()
	n.add_child(m)
	return n

static var _mesh: ArrayMesh
static func _build() -> ArrayMesh:
	var S := SurfaceTool.new()
	S.begin(Mesh.PRIMITIVE_TRIANGLES)
	var wood := Color("6f4c2e")
	var straw := Color("d8b25c")
	var sack := Color("b8935a")
	var rope := Color("7d5b33")
	_box(S, Vector3(0, 0.05, 0), Vector3(1.0, 0.10, 0.13), wood)
	_box(S, Vector3(0, 0.05, 0), Vector3(0.13, 0.10, 1.0), wood)
	_box(S, Vector3(0, 0.55, 0), Vector3(0.13, 1.1, 0.13), wood)
	_box(S, Vector3(0, 1.27, 0), Vector3(1.24, 0.10, 0.10), wood)
	_turned(S, Vector3(0, 0.66, 0), [[0.02, 0.0], [0.17, 0.02], [0.235, 0.16], [0.215, 0.33], [0.25, 0.52], [0.255, 0.64], [0.13, 0.76], [0.02, 0.78]], sack, Vector3(1.0, 1.0, 0.78))
	for y: float in [0.80, 1.02, 1.20]: _turned(S, Vector3(0, y, 0), [[0.20, 0.0], [0.262, 0.012], [0.262, 0.045], [0.20, 0.057]], rope, Vector3(1.0, 1.0, 0.80))
	_turned(S, Vector3(0, 0.58, 0), [[0.05, 0.12], [0.20, 0.0], [0.15, 0.10], [0.05, 0.14]], straw, Vector3(1, 1, 0.8))
	_turned(S, Vector3(0, 1.44, 0), [[0.02, 0.0], [0.10, 0.01], [0.155, 0.10], [0.16, 0.20], [0.10, 0.30], [0.02, 0.32]], sack, Vector3.ONE)
	_turned(S, Vector3(0, 1.41, 0), [[0.07, 0.0], [0.125, 0.02], [0.11, 0.05], [0.07, 0.06]], rope, Vector3.ONE)
	for x: float in [-1.0, 1.0]:
		var T := Transform3D(Basis(Vector3.FORWARD, x * PI * 0.5), Vector3(x * 0.24, 1.27, 0))
		_turned(S, Vector3.ZERO, [[0.02, 0.0], [0.085, 0.03], [0.095, 0.18], [0.07, 0.27]], sack, Vector3.ONE, T)
		_turned(S, Vector3.ZERO, [[0.05, 0.26], [0.085, 0.27], [0.085, 0.30], [0.05, 0.31]], rope, Vector3.ONE, T)
		_turned(S, Vector3.ZERO, [[0.06, 0.30], [0.095, 0.40], [0.07, 0.425], [0.01, 0.43]], straw, Vector3.ONE, T)
	for q: Array in [[0.17, Color("efe6d0"), 0.0], [0.115, Color("b8402f"), 0.006], [0.05, Color("efe6d0"), 0.012]]:
		_turned(S, Vector3.ZERO, [[q[0], 0.0], [q[0], 0.02 + q[2]], [0.001, 0.021 + q[2]]], q[1], Vector3.ONE, Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3(0, 1.10, 0.185)))
	return S.commit()

static func _tri(S: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, h: Color) -> void:
	var n := (c - a).cross(b - a)
	if n.length_squared() < 1e-12: return
	S.set_color(h.srgb_to_linear())
	S.set_normal(n.normalized())
	for p: Vector3 in [a, b, c]: S.add_vertex(p)

static func _box(S: SurfaceTool, at_: Vector3, size: Vector3, h: Color) -> void:
	var e := size * 0.5
	for i in 6:
		var n := [Vector3.RIGHT, Vector3.LEFT, Vector3.UP, Vector3.DOWN, Vector3.BACK, Vector3.FORWARD][i] as Vector3
		var u := Vector3(n.y, n.z, n.x)
		var w := n.cross(u)
		var P: Array[Vector3] = []
		for k: Vector2 in [Vector2(-1, -1), Vector2(-1, 1), Vector2(1, 1), Vector2(1, -1)]: P.append(at_ + (n + u * k.x + w * k.y) * e)
		_tri(S, P[0], P[1], P[2], h)
		_tri(S, P[0], P[2], P[3], h)

## rows: [how wide, how high]. Turned about y.
static func _turned(S: SurfaceTool, at_: Vector3, rows: Array, h: Color, k: Vector3, T := Transform3D.IDENTITY) -> void:
	const M := 12
	for j in rows.size() - 1:
		for i in M:
			var P: Array[Vector3] = []
			for q: Array in [[i, j], [i, j + 1], [i + 1, j + 1], [i + 1, j]]:
				var a := TAU * int(q[0]) / M
				P.append(T * (at_ + Vector3(sin(a) * float(rows[q[1]][0]), float(rows[q[1]][1]), cos(a) * float(rows[q[1]][0])) * k))
			var c := h.darkened(0.05 * ((i + j) % 2))
			_tri(S, P[0], P[1], P[2], c)
			_tri(S, P[0], P[2], P[3], c)

func shoved(to: Vector3, secs: float, up := 0.0) -> void:
	if not walks: return
	_carry = {"v": (to - at) / maxf(0.05, secs), "t": secs}
	_vy = up

func _hit(_src: Unit, dst: Unit, n: float, how: Dictionary) -> void:
	if dst != self or how.miss: return
	_calm = 0.0
	if how.dot: return
	var u := at - (how.get("from", _src.at if _src else at) as Vector3)
	var way := Vector2(u.x, u.z).normalized()
	_rock_v += way * clampf(3.0 + n / hp_max * 40.0, 3.0, 9.0)

func tick(dt: float) -> void:
	_calm += dt
	if dead:
		_lies += dt
		node.rotation.x = minf(1.5, node.rotation.x + dt * 5.0)
		if _lies > 6.0: gone()
		return
	if _calm > 5.0:
		in_fight = false
		hp = minf(hp_max, hp + hp_max * 0.4 * dt)
	if _carry:
		at += _carry.v * minf(dt, _carry.t) * Vector3(1, 0, 1)
		at = World.push(at, r)
		_carry.t -= dt
		if _carry.t <= 0.0: _carry = {}
	if _vy != 0.0 or _up > 0.0:
		_up = maxf(0.0, _up + _vy * dt)
		_vy = _vy - Combat.G * dt if _up > 0.0 else 0.0
	at.y = _bears(at, 0.5)
	_rock_v += (-_rock * 160.0 - _rock_v * 9.0) * dt
	_rock += _rock_v * dt
	node.position = at + Vector3(0, _up, 0)
	node.basis = Basis(Vector3(_rock.y, 0, -_rock.x).normalized() if _rock.length() > 0.001 else Vector3.UP, clampf(_rock.length() * 0.9, 0.0, 0.7)) * Basis(Vector3.UP, yaw)

func gone() -> void:
	Combat.bare(self)
	Combat.others.erase(self)
	if Bus.it.hit.is_connected(_hit): Bus.it.hit.disconnect(_hit)
	if is_instance_valid(node): node.queue_free()
