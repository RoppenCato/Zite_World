class_name RpgDrops
extends Node3D
## What the fallen leave: it jumps out, comes down with its own sound, lies in the colour of its rarity with a thin light over it and flies to him as he goes by, or at once by E. Nothing is ever picked up one by one, nothing stops him.
## Coins and stones come from far; a piece from a few steps. What he has left behind for ninety seconds is gathered for him all the same (mine: loot that vanishes is a punishment).

const UP := 0.42                   ## seconds it is in the air
const LIES := 0.22                 ## and lies before it may fly
const COMES := {"gold": 9.0, "stone": 9.0, "flask": 9.0, "gem": 9.0, "piece": 2.6}      ## from how far it comes by itself
const REACH := 8.0                 ## by E
const FOR := 90.0

var K: RpgKit
var lying := []                    ## {what, node, from, to, t, state: "up" "lies" "flies", hue, id}
static var _shapes := {}
var _n := 0
var _coins := 0.0                  ## gold that came in the last moment, told as one number
var _coin_t := 0.0

func _init(k: RpgKit) -> void: K = k

func fall(at: Vector3, l: Array) -> void:
	var turn := randf() * TAU
	for i in l.size():
		var q: Dictionary = l[i]
		var a := turn + TAU * i / l.size() + randf_range(-0.4, 0.4)
		var to := World.push(at + Vector3(sin(a), 0, cos(a)) * randf_range(0.7, 1.25), 0.25)
		to.y = World.floor_at(to.x, to.z, at.y + 0.6)
		var hue := _hue(q)
		var node := _make(q, hue)
		add_child(node)
		node.position = at + Vector3(0, 0.6, 0)
		_n += 1
		lying.append({"what": q, "node": node, "from": at + Vector3(0, 0.6, 0), "to": to, "t": -0.05 * i, "state": "up", "hue": hue, "id": "drop%d" % _n, "good": q.what == "piece" and q.piece.rarity in ["rare", "epic", "named"], "turn": randf() * TAU})

func step(dt: float, use: bool) -> bool:
	_names(dt)
	var h := Hero.it
	var took := false
	for q: Dictionary in lying:
		q.t += dt
		var n: Node3D = q.node
		if q.state == "up":
			var u := clampf(q.t / UP, 0.0, 1.0)
			n.visible = q.t >= 0.0
			n.position = (q.from as Vector3).lerp(q.to, u) + Vector3(0, 4.0 * 0.9 * u * (1.0 - u), 0)
			n.rotation.y = q.turn + u * 5.0
			if u >= 1.0: _land(q)
			continue
		var d := Vector2(q.to.x - h.at.x, q.to.z - h.at.z).length()
		if q.state == "lies":
			var light: Variant = n.get_meta("light") if n.has_meta("light") else null
			if light:
				(light as MeshInstance3D).material_override.set_shader_parameter("age", q.t)
				if View.cam: light.global_rotation = Vector3(0, atan2(View.cam.global_position.x - n.global_position.x, View.cam.global_position.z - n.global_position.z), 0)
			if h.down or q.t < LIES: continue
			var by_e: bool = use and d < REACH
			if d < COMES[q.what.what] or by_e or q.t > FOR:
				took = took or by_e
				_fly(q)
			continue
		var goal := h.at + Vector3(0, 1.05, 0)
		q.v = minf(30.0, q.v + dt * 60.0)
		var way := goal - n.position
		if way.length() < q.v * dt + 0.3 or q.t > 4.0:
			_take(q)
			continue
		n.position += way.normalized() * q.v * dt
		n.scale = Vector3.ONE * clampf(way.length() / 2.5, 0.35, 1.0)
	lying = lying.filter(func(q: Dictionary) -> bool: return q.state != "gone")
	if _coin_t > 0.0:
		_coin_t -= dt
		if _coin_t <= 0.0 and _coins > 0.0:
			Ui.number(h.at + Vector3(0, 2.0, 0), "+%d" % roundi(_coins), "coin")
			_coins = 0.0
	return took

func _land(q: Dictionary) -> void:
	q.state = "lies"
	q.t = 0.0
	var n: Node3D = q.node
	n.position = q.to
	var at: Vector3 = q.to
	match q.what.what:
		"gold": Snd.at("coin", at, 0.7)
		"piece": Snd.at("drop", at, 0.8)
		_: Snd.at("pop", at, 0.5)
	if q.what.what != "piece": return
	var r: String = q.what.piece.rarity
	var high: float = {"common": 0.0, "fine": 1.5, "rare": 2.8, "epic": 4.2, "named": 5.0}[r]
	if high > 0.0:
		var m := QuadMesh.new()
		m.size = Vector2(0.20 + high * 0.05, high)
		m.center_offset = Vector3(0, high * 0.5, 0)
		var l := MeshInstance3D.new()
		l.mesh = m
		l.material_override = RpgShine.mat(4, q.hue, 1.3)
		l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(l)
		n.set_meta("light", l)
	if q.good:      # heard before it is seen
		Snd.at("spell_ready", at, 1.3, 1.25 if r == "rare" else 1.0)
		RpgShine.ring(at, 1.8 if r == "rare" else 3.2, q.hue, 0.8, 1.6)
		RpgShine.motes(at + Vector3(0, 0.3, 0), q.hue, 18, 4.0, -5.0, 0.9)
		if r != "rare": RpgShine.pool(at, 3.0, q.hue, 1.4)
	var id: String = q.id
	if r != "common": Ui.plate(id, {"at": at, "tall": 0.62, "name": K.sheet.title(q.what.piece), "hue": RpgThings.rare(r), "far": 14.0})

func _fly(q: Dictionary) -> void:
	q.state = "flies"
	q.t = 0.0
	q["v"] = 5.0
	Ui.plate(q.id, {})
	if q.node.has_meta("light"): q.node.get_meta("light").visible = false

func _take(q: Dictionary) -> void:
	q.state = "gone"
	q.node.queue_free()
	var w: Dictionary = q.what
	var what := RpgLoot.take(K.sheet, w)
	match w.what:
		"gold":
			_coins += w.n
			_coin_t = 0.35
			Snd.play("coin", 0.45, 1.1)
		"stone":
			Ui.got("Forging stone", "ore", int(w.n))
			Snd.play("take", 0.5)
		"flask":
			Ui.got(RpgThings.FLASK[w.of][0], RpgThings.FLASK[w.of][1])
			Snd.play("take", 0.5)
		"gem":
			var g := RpgThings.gem(K.sheet, w.of, w.step)
			Ui.got(g.name, g.icon, 1, g.rare)
			Snd.play("take", 0.6, 1.2)
		"piece": K.got_piece(w.piece, what)
	RpgShine.motes(Hero.it.at + Vector3(0, 1.1, 0), q.hue, 5, 1.4, 0.0, 0.35, 0.05)

## Whether a piece lies by him that E would take.
func by(at: Vector3) -> bool: return lying.any(func(q: Dictionary) -> bool: return q.state == "lies" and q.what.what == "piece" and q.to.distance_to(at) < REACH and not q.get("left", false))

func clear() -> void:
	for q: Dictionary in lying:
		Ui.plate(q.id, {})
		if is_instance_valid(q.node): q.node.queue_free()
	lying.clear()

## Everything that lies comes to him now: he leaves the field.
func gather() -> void:
	for q: Dictionary in lying:
		if q.state == "gone": continue
		Ui.plate(q.id, {})
		_take(q)
	lying.clear()

# ---- how it looks ----

func _hue(q: Dictionary) -> Color:
	match q.what:
		"gold": return Color("ffcf5a")
		"stone": return Color("b8c4d8")
		"flask": return Color("ff6a5a") if q.of == "health" else Color("6a9aff")
		"gem": return Color("9fe0ff")
	return RpgThings.hue(K.sheet, q.piece)

func _make(q: Dictionary, hue: Color) -> Node3D:
	var n := Node3D.new()
	match q.what:
		"gold":
			var many := clampi(int(2.0 + log(maxf(1.0, q.n)) * 1.3), 2, 9)
			for i in many: _put(n, shape("coin"), Vector3(randf_range(-0.13, 0.13), 0.02 + 0.022 * (i / 3), randf_range(-0.13, 0.13)), Vector3(randf_range(-0.25, 0.25), randf() * TAU, randf_range(-0.25, 0.25)))
		"stone": _put(n, shape("stone"), Vector3(0, 0.07, 0), Vector3(0.3, 0.5, 0))
		"flask": _put(n, shape("flask_" + str(q.of)), Vector3(0, 0.09, 0), Vector3(0, 0, 1.35))
		"gem": _put(n, shape(str(q.of)), Vector3(0, 0.10, 0), Vector3(0.5, 0, 0.3))
		"piece":
			var p: Dictionary = q.piece
			var name_ := RpgKit.shape_of(p) if p.kind != "quiver" else "quiver"
			var M: Mesh = Data.mesh(name_) if name_ else null
			if M:
				var box := M.get_aabb()
				var m := _put(n, M, Vector3.ZERO, Vector3.ZERO)
				if p.slot == "weapon":      # it comes down on its point and stands in the ground: flat in the grass nobody would see it
					var up := Basis.from_euler(Vector3(PI + 0.24, 0.6, 0.10)) if p.kind in ["sword", "spear"] else Basis.from_euler(Vector3(0.24, 0.6, 0.10))
					m.basis = up
					m.position.y = (box.end.y if p.kind in ["sword", "spear"] else -box.position.y) * 0.96 - 0.14
				else:
					m.rotation = Vector3(0.5, 0, 0) if box.size.y < box.size.x else Vector3.ZERO
					m.position.y = 0.24
			else: _put(n, shape("bundle " + hue.to_html(false)), Vector3(0, 0.0, 0), Vector3.ZERO)
	return n

func _put(n: Node3D, m: Mesh, at: Vector3, turn: Vector3) -> MeshInstance3D:
	var i := MeshInstance3D.new()
	i.mesh = m
	i.material_override = Data.held()
	i.position = at
	i.rotation = turn
	n.add_child(i)
	return i

## Small things turned on a lathe: [how far from the middle, how high, colour] from the foot up.
static func shape(k: String) -> ArrayMesh:
	if _shapes.has(k): return _shapes[k]
	var l := []
	var sides := 14
	match k.get_slice(" ", 0):
		"coin": l = [[0.0, 0.0, "c88a20"], [0.062, 0.0, "d89a28"], [0.066, 0.008, "ffd45e"], [0.060, 0.016, "ffe08a"], [0.044, 0.014, "e0a632"], [0.0, 0.014, "f2bf48"]]
		"stone":
			l = [[0.0, -0.08, "5b6478"], [0.09, -0.05, "6a7488"], [0.11, 0.02, "8792a8"], [0.06, 0.08, "b4c0d6"], [0.0, 0.09, "dfe8f6"]]
			sides = 6
		"flask_health", "flask_mana":
			var c := "d8302c" if k == "flask_health" else "3464d8"
			l = [[0.0, -0.10, c], [0.07, -0.09, c], [0.09, -0.02, c], [0.06, 0.04, "e8eef4"], [0.026, 0.07, "e8eef4"], [0.026, 0.12, "8a5a34"], [0.0, 0.13, "a87244"]]
		"thorn":
			l = [[0.0, 0.0, "5a3a2a"], [0.028, 0.0, "6a4632"], [0.014, 0.07, "9a7a54"], [0.0, 0.14, "e0cba0"]]
			sides = 6
		"bundle":
			var c := k.get_slice(" ", 1)
			l = [[0.0, 0.0, "6b4a2c"], [0.17, 0.01, "7a5634"], [0.21, 0.08, "8d663e"], [0.17, 0.17, "9a7046"], [0.07, 0.22, c], [0.085, 0.24, c], [0.10, 0.31, "a87c50"], [0.0, 0.27, "5a3c24"]]
		_:
			var c: String = {"gem_attack": "f04a3c", "gem_crit": "ffd23c", "gem_hp": "4cc65a", "gem_armour": "4a86f0", "gem_haste": "f0f4ff", "gem_gold": "ff9a2c"}.get(k, "9fe0ff")
			l = [[0.0, -0.09, c], [0.085, 0.02, c], [0.055, 0.06, "ffffff"], [0.0, 0.06, c]]
			sides = 6
	_shapes[k] = _lathe(l, sides)
	return _shapes[k]

static func _lathe(l: Array, sides: int) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_custom_format(0, SurfaceTool.CUSTOM_RGBA8_UNORM)
	for i in l.size() - 1:
		for k in sides:
			var a0 := TAU * k / sides
			var a1 := TAU * (k + 1) / sides
			var q := []
			for s: Array in [[l[i], a0], [l[i], a1], [l[i + 1], a1], [l[i + 1], a0]]: q.append([Vector3(sin(s[1]) * s[0][0], s[0][1], cos(s[1]) * s[0][0]), Color(str(s[0][2]))])
			for ix: int in [0, 1, 2, 0, 2, 3]:
				st.set_smooth_group(-1 if sides < 8 else 0)
				st.set_custom(0, q[ix][1])
				st.add_vertex(q[ix][0])
	st.generate_normals()
	return st.commit()

## Two names over each other cannot be read: the one further off is lifted over the nearer, and glides there.
func _names(dt: float) -> void:
	var cam := View.cam
	if cam == null: return
	var high := cam.get_viewport().get_visible_rect().size.y
	var unit := high / 900.0
	var set_: Array[Rect2] = []
	var all_ := lying.filter(func(q: Dictionary) -> bool: return Ui.plates.has(q.id) and not cam.is_position_behind(q.to))
	all_.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.to.distance_squared_to(cam.global_position) < b.to.distance_squared_to(cam.global_position))
	for q: Dictionary in all_:
		var P: Dictionary = Ui.plates[q.id]
		var metre := high / (2.0 * tan(deg_to_rad(cam.fov) * 0.5) * maxf(1.0, cam.global_position.distance_to(q.to)))      # so many dots of the screen to a metre there
		var wide: float = str(P.name).length() * 9.0 * unit
		var at := cam.unproject_position(P.at + Vector3(0, 0.62, 0))
		var r := Rect2(at.x - wide * 0.5, at.y - 11.0 * unit, wide, 22.0 * unit)
		for k in 6:
			var over := set_.filter(func(o: Rect2) -> bool: return o.intersects(r))
			if over.is_empty(): break
			r.position.y = over[0].position.y - r.size.y - unit
		set_.append(r)
		P.tall = lerpf(P.tall, 0.62 + (at.y - 11.0 * unit - r.position.y) / metre, 1.0 - exp(-14.0 * dt))
