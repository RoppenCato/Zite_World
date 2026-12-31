class_name Called
extends Node3D
## What he calls and what flies: bolts, the ring under the mouse, the ancestors, the phoenix, ball lightning, the glacier orb, a storm over him, burning ground. How they go and whom they strike is here;
## how they look is the effect of the same name (Stan): <ability>_fly {from, to, t}, _area {at, r, t, yaw, long, wide}, _aura {unit, t} on what moves by itself. All of them are his: their harm is told as his own.
##   Called.bolt("m_fireball", from, unit, 26.0, func(): ...)      flies after whom it is meant for; the function as it comes there
##   Called.ground("m_meteor", at, r, of, every, func(): ...)      a place where something goes on
##   Called.add(thing)       a Thing with tick(dt); it goes when `left` is out

static var it: Called
static var list: Array[Thing] = []

static func start(main: Node3D) -> void:
	it = Called.new()
	it.name = "Called"
	main.add_child(it)
	list = []

static func tick(dt: float) -> void:
	for t in list.duplicate():
		if t.left <= 0.0: continue
		t.left -= dt
		t.tick(dt)
		if t.left <= 0.0: end(t)

static func add(t: Thing) -> Thing:
	list.append(t)
	return t

static func end(t: Thing) -> void:
	if not t in list: return
	list.erase(t)
	t.left = 0.0
	t.done()

## All of one kind gone; "" everything.
static func clear(id := "") -> void: for t in list.duplicate(): if id == "" or t.id == id: end(t)

static func has(id: String) -> bool: return list.any(func(t: Thing) -> bool: return t.id == id)

# ---------------------------------------------------------------- bolts

## Seconds until it comes there.
static func bolt(id: String, from: Vector3, to: Unit, speed: float, on: Callable, o := {}) -> float:
	var t := maxf(0.05, from.distance_to(to.chest()) / maxf(1.0, speed))
	Fx.play(id + "_fly", {"from": from, "to": to, "t": t, "level": o.get("level", Sheet.level), "school": o.get("school", "holy")}.merged(o, true))
	Heard.flies(id + "_fly", from, t)
	Combat.later(t, func() -> void: if not to.dead: on.call())
	return t

## One leap of lightning, there at once.
static func arc(id: String, from: Variant, to: Unit, school := "thunder") -> void: Fx.play(id + "_fly", {"from": from, "to": to, "t": 0.14, "school": school, "level": Sheet.level})

static func ground(id: String, at: Vector3, r: float, of: float, every: float, on: Callable, o := {}) -> Thing:
	var g := Ground.new()
	g.id = id
	g.at = at
	g.left = of
	g.every = every
	g.t = float(o.get("first", every))
	g.on = on
	if Snd.has(id + "_loop"): g.hums(id + "_loop", at)
	g.fx = Fx.play(id + str(o.get("part", "_area")), {"at": at, "r": r, "t": of, "level": Sheet.level, "school": o.get("school", "fire")})
	return add(g)

# ---------------------------------------------------------------- things that live a while

class Thing extends Unit:
	var left := 1.0
	var fx: Fx.Handle
	func _init() -> void:
		foe = false
		hp = 1.0
		hp_max = 1.0
	func tick(_dt: float) -> void: pass
	var hum := ""
	func hums(n: String, where: Variant = null) -> void:
		hum = n
		Heard.on(n, 1.0, where)
	func done() -> void:
		if fx: fx.stop()
		if hum: Heard.off(hum)

class Ground extends Thing:
	var every := 1.0
	var t := 0.0
	var on := Callable()
	func tick(dt: float) -> void:
		t -= dt
		while t <= 0.0001:
			t += every
			on.call()

## Drifts ahead over the ground and does something every so often: ball lightning, the glacier orb.
class Drift extends Thing:
	var v := Vector3.ZERO
	var every := 1.0
	var t := 0.0
	var high := 1.2
	var on := Callable()
	var last := Callable()
	func _init(id_: String, from: Vector3, v_: Vector3, of: float, high_: float) -> void:
		super()
		id = id_
		at = from
		v = v_
		left = of
		high = high_
		tall = 0.2
		yaw = atan2(v.x, v.z)
		node = Node3D.new()
		Called.it.add_child(node)
		node.position = at + Vector3(0, high, 0)
		fx = Fx.play(id + "_aura", {"unit": self, "t": of, "level": Sheet.level})
		if Snd.has(id + "_loop"): hums(id + "_loop", at)
	func chest() -> Vector3: return at + Vector3(0, high, 0)
	func head() -> Vector3: return chest()
	func spot(_what: String) -> Vector3: return chest()
	func tick(dt: float) -> void:
		var n := at + v * dt
		if World.clear(chest(), Vector3(n.x, at.y + high, n.z) + v.normalized() * 0.4) > 0.98: at = n      # before a wall it stays
		at.y = lerpf(at.y, maxf(World.floor_at(at.x, at.z, at.y + 1.0), World.water(at.x, at.z)), 1.0 - exp(-8.0 * dt))
		node.position = chest()
		if hum: Snd.bed(hum, 1.0, chest())
		t -= dt
		while t <= 0.0001:
			t += every
			on.call(self)
	func done() -> void:
		super()
		if last.is_valid(): last.call(self)
		node.queue_free()

## One who fights beside him: goes to whom he fights, strikes every so often. ancestor: a warrior of light; phoenix: a bird that flies round and stoops.
class Friend extends Thing:
	var every := 1.5
	var t := 0.5
	var reach := 1.8
	var runs := 8.0
	var place := 0
	var on := Callable()                ## func(to: Unit)
	var fig: Fig
	var mat: ShaderMaterial
	var shows := 0.0
	var bird := false
	var _stoop := -1.0
	var _to: Unit
	func _init(id_: String, from: Vector3, of: float, i: int, bird_ := false) -> void:
		super()
		id = id_
		at = from
		left = of
		place = i
		bird = bird_
		yaw = Combat.hero.yaw
		node = Node3D.new()
		Called.it.add_child(node)
		if not bird: _figure(i)
		else: tall = 1.0
		_show(0.0)
		fx = Fx.play(id + "_aura", {"unit": self, "t": of, "level": Sheet.level, "i": i})
	func _figure(i: int) -> void:
		fig = Hero.another(["warrior_08", "warrior_04", "warrior_10"][i % 3], 1.15, 1 + i % 3)
		node.add_child(fig)
		mat = ShaderMaterial.new()
		mat.shader = load("res://shaders/ghost.gdshader")
		mat.set_shader_parameter("show", 0.0)
		var W := Hero.arm(["greataxe_08", "greatsword_04", "greatmace_10"][i % 3])
		for m: MeshInstance3D in fig.parts.values() + W.find_children("*", "MeshInstance3D", true, false): m.material_override = mat
		fig.hold("R", W)
		fig.play("idle")
	func _show(dt: float) -> void:
		node.position = chest() if bird else at
		node.rotation.y = yaw
		if mat:
			shows = move_toward(shows, 1.0 if left > 0.45 else 0.0, dt * 2.4)
			mat.set_shader_parameter("show", shows)
	func chest() -> Vector3: return at + Vector3(0, (2.6 if _stoop < 0.0 else 2.6 - 1.5 * sin(PI * clampf(_stoop / 0.5, 0.0, 1.0))) if bird else 1.2, 0)
	func whom() -> Unit:
		var h := Combat.hero
		if h.target and h.target.foe and not h.target.dead and h.target.far(h) < 30.0: return h.target
		var best: Unit = null
		for u in Combat.near(at, 14.0): if u.in_fight and (best == null or u.far(self) < best.far(self)): best = u
		return best
	func tick(dt: float) -> void:
		t -= dt
		_to = whom()
		var h := Combat.hero
		var a := TAU * place / 3.0 + 0.6
		var goal := h.at + Vector3(sin(h.yaw + PI + a), 0, cos(h.yaw + PI + a)) * 2.0
		var near := 0.3
		if _to:
			goal = _to.at + Vector3(sin(a), 0, cos(a)) * (_to.r + 0.9) if not bird else _to.at
			near = 0.5 if not bird else reach * 0.5
		var u := Vector3(goal.x - at.x, 0, goal.z - at.z)
		var far := u.length()
		var goes := far > near
		if goes:
			var n := at + u.normalized() * minf(far, runs * dt * (0.5 if bird and _stoop >= 0.0 else 1.0))
			at = World.push(n, 0.3) if not bird else n
		at.y = lerpf(at.y, maxf(World.floor_at(at.x, at.z, at.y + 1.0), World.water(at.x, at.z)), 1.0 - exp(-12.0 * dt))      # they are of light: water bears them
		var look := _to.at - at if _to and not (goes and far > 2.5) else u if goes else Vector3(sin(h.yaw), 0, cos(h.yaw))
		if Vector2(look.x, look.z).length() > 0.05: yaw = lerp_angle(yaw, atan2(look.x, look.z), 1.0 - exp(-10.0 * dt))
		if _stoop >= 0.0:
			_stoop += dt
			if _stoop > 0.5: _stoop = -1.0
		if _to and t <= 0.0 and _to.far(self) < reach:
			t = every
			_stoop = 0.0
			var w := _to
			if fig: fig.play("attack%d" % (1 + randi() % 2), 1.5, 0.08)
			Combat.later(0.24, func() -> void: if left > 0.0 and not w.dead: on.call(w))
		if fig:
			if goes and t < every - 0.45: fig.play("run", 1.25, 0.12)
			elif t < every - 0.7: fig.play("idle", 1.0, 0.2)
			fig.tick(dt)
		_show(dt)
	func done() -> void:
		super()
		node.queue_free()

## The wild phoenix (Extras.wild): it circles over one foe and stoops at it every so often, for what a Fireball does, until that one has fallen or got away, or she has fallen.
class Wild extends Thing:
	const STOOP := 0.32                ## seconds down to it
	var to: Unit
	var every := 3.0
	var t := 0.9
	var high := 0.0
	var _a := 0.0
	var _stoop := -1.0
	func _init(from: Vector3, to_: Unit, every_: float) -> void:
		super()
		id = "wild_phoenix"
		to = to_
		every = every_
		at = from
		tall = 1.0
		node = Node3D.new()
		Called.it.add_child(node)
		node.position = at
		_a = atan2(from.x - to.at.x, from.z - to.at.z)
		fx = Fx.play("wild_phoenix_aura", {"unit": self, "level": Sheet.level, "school": "fire"})
		if Snd.has("wild_phoenix_loop"): hums("wild_phoenix_loop", to.at)
	func chest() -> Vector3: return at
	func head() -> Vector3: return at
	func spot(_what: String) -> Vector3: return at
	func tick(dt: float) -> void:
		var h := Combat.hero
		if to.dead or h.dead or to.is_("gone") or to.far(h) > 60.0:
			left = 0.0
			return
		left = 1.0
		_a += dt * 1.5
		var goal := to.at + Vector3(sin(_a), 0, cos(_a)) * (to.r + 1.9) + Vector3(0, to.tall + 1.5 + 0.25 * sin(_a * 2.3), 0)
		var was := at
		t -= dt
		if t <= 0.0:
			t += every
			_stoop = 0.0
			Fx.play("wild_phoenix_fly", {"from": at, "to": to, "t": STOOP, "level": Sheet.level, "school": "fire"})
			Combat.later(STOOP, _strikes)
		if _stoop >= 0.0:
			_stoop += dt
			goal = to.chest()
			at = at.lerp(goal, 1.0 - exp(-11.0 * dt))
			if _stoop > STOOP: _stoop = -1.0
		else: at = at.lerp(goal, 1.0 - exp(-3.2 * dt))
		var v := at - was
		if Vector2(v.x, v.z).length() > 0.01: yaw = lerp_angle(yaw, atan2(v.x, v.z), 1.0 - exp(-9.0 * dt))
		node.position = at
		node.rotation.y = yaw
	func _strikes() -> void:
		if left <= 0.0 or to.dead: return
		Fx.play("wild_phoenix_hit", {"at": to.chest(), "unit": to, "level": Sheet.level, "school": "fire"})
		Heard.play("wild_phoenix_hit", to.at, 0.9, 1.0, "m_phoenix_attack")
		Does.hit(Does.num("m_fireball").merged({"id": "wild_phoenix"}, true), to, 1.0, {"from": at, "still": true, "proc": true})
	func done() -> void:
		super()
		Fx.play("wild_phoenix_hit", {"at": at, "level": Sheet.level, "school": "fire"})      # and it goes up in its own fire
		Heard.play("wild_phoenix_end", at)
		node.queue_free()

# ---------------------------------------------------------------- the ring that shows where it will fall

static func ring(r: float, school: String) -> Ring:
	var q := Ring.new()
	q.r = r
	q.hue = Rules.SCHOOLS.get(school, Color.WHITE)
	it.add_child(q)
	return q

## Laid over the ground, up and down with it.
class Ring extends MeshInstance3D:
	const N := 72
	var r := 5.0
	var hue := Color.WHITE
	var _mesh := ImmediateMesh.new()
	func _ready() -> void:
		mesh = _mesh
		cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.vertex_color_use_as_albedo = true
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.render_priority = 5
		material_override = m
	func lie(at: Vector3) -> void:
		_mesh.clear_surfaces()
		_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
		for band: Array in [[0.0, r * 0.55, 0.05, 0.10], [r * 0.55, r - 0.16, 0.10, 0.20], [r - 0.16, r, 0.95, 0.95]]:
			for i in N:
				var a := TAU * i / N
				var b := TAU * (i + 1) / N
				var p := [_on(at, a, band[0]), _on(at, a, band[1]), _on(at, b, band[1]), _on(at, b, band[0])]
				for j: int in [0, 1, 2, 0, 2, 3]:
					_mesh.surface_set_color(Color(hue, band[2] if j in [0, 3] else band[3]))
					_mesh.surface_add_vertex(p[j])
		_mesh.surface_end()
	func _on(at: Vector3, a: float, d: float) -> Vector3:
		var x := at.x + sin(a) * d
		var z := at.z + cos(a) * d
		return Vector3(x, maxf(World.floor_at(x, z, at.y + 1.0), World.water(x, z)) + 0.07, z)
	func let_go() -> void: queue_free()
