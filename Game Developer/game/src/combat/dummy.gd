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
	at = Vector3(where.x, World.floor_at(where.x, where.z, where.y + 1.0), where.z)
	node = _made()
	Main.it.add_child(node)
	node.position = at
	node.rotation.y = yaw
	Bus.it.hit.connect(_hit)

func _made() -> Node3D:
	if Models.has("props/dummy"): return Models.make("props/dummy")
	var n := Node3D.new()
	var straw := StandardMaterial3D.new()
	straw.albedo_color = Color("d9b56a")
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color("7a5636")
	for q: Array in [[Vector3(0, 0.45, 0), Vector3(0.14, 0.9, 0.14), wood], [Vector3(0, 1.08, 0), Vector3(0.46, 0.62, 0.32), straw], [Vector3(0, 1.22, 0), Vector3(1.25, 0.13, 0.13), wood], [Vector3(0, 1.58, 0), Vector3(0.30, 0.32, 0.30), straw]]:
		var m := MeshInstance3D.new()
		var b: PrimitiveMesh = CapsuleMesh.new() if q[2] == straw else BoxMesh.new()
		if b is CapsuleMesh:
			(b as CapsuleMesh).radius = q[1].x * 0.5
			(b as CapsuleMesh).height = maxf(q[1].x, q[1].y)
		else: (b as BoxMesh).size = q[1]
		m.mesh = b
		m.material_override = q[2]
		m.position = q[0]
		n.add_child(m)
	return n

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
	at.y = World.floor_at(at.x, at.z, at.y + 0.5)
	_rock_v += (-_rock * 160.0 - _rock_v * 9.0) * dt
	_rock += _rock_v * dt
	node.position = at + Vector3(0, _up, 0)
	node.basis = Basis(Vector3(_rock.y, 0, -_rock.x).normalized() if _rock.length() > 0.001 else Vector3.UP, clampf(_rock.length() * 0.9, 0.0, 0.7)) * Basis(Vector3.UP, yaw)

func gone() -> void:
	Combat.others.erase(self)
	if Bus.it.hit.is_connected(_hit): Bus.it.hit.disconnect(_hit)
	if is_instance_valid(node): node.queue_free()
