class_name Arrows
extends Node3D
## What flies: his arrows and theirs. Where the mark points, how it is let go so that it comes there, how sure his hand is, what stops it, and the string of the bow he holds.
## Something else that flies (a stone, a bolt of fire): `Arrows.it.send({p, v, g, d, foe, mesh, on})`; see `send`. How fast an arrow of his goes: the bow's row in data/weapons.json.

static var it: Arrows
static var shaky := 0.0          ## 0: his hand is still; 1: he goes as fast as he can with the bow up, more in the air

const SEE := 120.0               ## so far along the mark it is looked for what lies under it
const WIDE := 2.4                ## degrees it strays at the most as he goes with it drawn, 0 standing (Robin, 2026-12-29: "Aim should be worse when moving and shooting")
const SLACK := 0.8               ## and so much with the bow hardly drawn
const AIR := 1.8                 ## times as much with his feet off the ground
const SETTLES := 0.5             ## seconds until it is still again after he has stopped,
const STIRS := 0.22              ## and until it is at its worst after he has set off
const SEEN := 1.35               ## an arrow in the air is drawn so much larger than it is: at its true size nobody saw it
const STANDS := 40.0             ## seconds an arrow stays where it struck
const THEIRS := {"speed": 27.0, "drop": 6.0}     ## an archer's: slow enough to be seen coming

var fly := []                    ## {p, v, g, d, m: what is seen, foe: who sent it (none: he), ...}
var _trails := []                ## the pale streaks behind what flies: {m, mat, a, b, k, by}
var _string := []
var _nock: MeshInstance3D

func _init() -> void:
	it = self
	name = "Arrows"
	shaky = 0.0
	for i in 2:
		var m := MeshInstance3D.new()
		var c := CylinderMesh.new()
		c.top_radius = 0.0035
		c.bottom_radius = 0.0035
		c.height = 1.0
		c.radial_segments = 5
		m.mesh = c
		var w := StandardMaterial3D.new()
		w.albedo_color = Color("cbb892")
		w.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.material_override = w
		m.visible = false
		add_child(m)
		_string.append(m)
	_nock = Fig.thing("arrow")
	_nock.visible = false
	add_child(_nock)

# ---------------------------------------------------------------- where it is sent

## How far to the side an arrow may go now, in radians. drawn: how far the bow is, 0 to 1.
static func spread(drawn: float) -> float: return deg_to_rad(WIDE * shaky + SLACK * (1.0 - drawn))

## A way made unsure: anywhere within the spread, oftener near the middle. drawn: how far the bow was, 0 to 1.
static func strayed(way: Vector3, drawn := 1.0) -> Vector3:
	var most := spread(drawn)
	if most < 0.0005: return way
	var u := way.normalized()
	var side := u.cross(Vector3.UP)
	side = side.normalized() if side.length() > 0.01 else Vector3.RIGHT
	var a := randf() * TAU
	return (u + (side * cos(a) + side.cross(u) * sin(a)) * tan(most * pow(randf(), 0.7))).normalized() * way.length()

## The first thing under the middle of the picture: a foe, a tree, a wall, the ground. Never nearer than a step before him, so that nothing is ever sent back over his shoulder.
static func mark(h: Hero) -> Vector3:
	var c := View.cam
	var d := -c.global_basis.z
	var o := c.global_position
	var past := maxf(0.0, (h.at + Vector3(0, 1.3, 0) - o).dot(d)) + 0.75      # what stands between the eye and him is not what he aims at
	var to := o + d * SEE
	while past < SEE:
		var a := o + d * past
		var b := o + d * (past + 5.0)
		var m := met(a, b, 0.1)
		var t := stops(a, b)
		if m and m.t < t: t = m.t
		if t < 1.0:
			to = a.lerp(b, t)
			break
		past += 5.0
	var f := Vector3(sin(h.yaw), 0, cos(h.yaw)) if absf(d.y) > 0.98 else Vector3(d.x, 0, d.z).normalized()
	if (to - h.at).dot(f) < 1.3:
		to = h.at + f * 1.3
		to.y = minf(h.at.y + 0.9, World.floor_at(to.x, to.z, h.at.y + 1.0)) if d.y < 0.3 else h.at.y + 3.0
	return to

## The way it must leave p so that it comes to the place aimed at, at that speed. Further off than `sure` it is sent as if to a place so far off, and falls short.
static func toward(p: Vector3, to: Vector3, speed: float, drop: float, sure: float) -> Vector3:
	var way := to - p
	if way.length() > sure: way = way.normalized() * sure
	var t := way.length() / speed
	for i in 4: t = (way + Vector3(0, drop * t * t * 0.5, 0)).length() / speed
	return (way + Vector3(0, drop * t * t * 0.5, 0)).normalized() * speed

## How far of the way from a to b is free of the ground and of what stands on it, 0 to 1.
static func stops(a: Vector3, b: Vector3) -> float:
	var t := World.clear(a, b, true)
	var n := maxi(1, ceili(a.distance_to(b) / 0.5))
	for i in range(1, n + 1):
		var q := a.lerp(b, float(i) / n)
		if float(i - 1) / n > t: break
		if q.y < World.height(q.x, q.z):
			var free := a.lerp(b, float(i - 1) / n)
			for j in 5:
				var m := free.lerp(q, 0.5)
				if m.y < World.height(m.x, m.z): q = m
				else: free = m
			return minf(t, a.distance_to(free) / maxf(1e-5, a.distance_to(b)))
	return t

## The first foe something meets between two points: {b, t: how far along}, or {}. r: how thick it is.
static func met(a: Vector3, b: Vector3, r := 0.0) -> Dictionary:
	var best := {}
	var m := 1.0
	var u := b - a
	var L := maxf(1e-6, u.length_squared())
	var mid := (a + b) * 0.5
	for q in Foes.list:
		if not q.alive or absf(q.at.x - mid.x) + absf(q.at.z - mid.z) > 4.0 + q.K.tall * 0.5 + u.length(): continue
		var f := Vector3(sin(q.yaw), 0, cos(q.yaw))
		for e: float in [-0.45, 0.0, 0.5]:
			var c: Vector3 = q.at + f * e * q.K.len * 1.3 + Vector3(0, q.K.tall * (0.80 if e > 0.3 else 0.66), 0)
			var t := clampf((c - a).dot(u) / L, 0.0, 1.0)
			if (a + u * t).distance_to(c) < maxf(0.34, q.K.r * 0.62) + r and t <= m:
				m = t
				best = {"b": q, "t": t}
	return best

# ---------------------------------------------------------------- on its way

## o: p (where from), v (its way, m/s), g (how fast it falls), d (how hard it bites), foe (who sent it; not said: he). For what is no arrow: mesh (a node of yours in place of the arrow),
## on = func(foe_or_null, place) (called where it comes to, in place of the arrow's own bite), wide (how thick it is), slim (no streak).
func send(o: Dictionary) -> void:
	o.m = o.mesh if o.has("mesh") else Fig.thing("arrow")
	o.t = 0.0
	o.start = o.p
	add_child(o.m)
	o.m.global_transform = _pose_of(o)
	fly.append(o)
	if not o.has("slim"): _streak(o)

## An archer's arrow at him: aimed at his chest, a little before him if he runs.
func shoot(b: Foe, d: float) -> void:
	var h := Hero.it
	var p := b.at + Vector3(sin(b.yaw) * 0.6, 1.45, cos(b.yaw) * 0.6)
	var t: float = Vector2(h.at.x - p.x, h.at.z - p.z).length() / THEIRS.speed
	var v: Vector3 = (h.at + Vector3(h.v.x, 0, h.v.z) * t * 0.75 + Vector3(0, 1.15, 0) - p).normalized() * THEIRS.speed
	v += Vector3((randf() - 0.5) * 0.9, THEIRS.drop * t / 2.0, (randf() - 0.5) * 0.9)
	send({"p": p, "v": v, "g": THEIRS.drop, "d": d, "foe": b})
	Snd.at("shoot", p, 0.8)

func clear() -> void:
	for a: Dictionary in fly:
		a.over = true
		if is_instance_valid(a.m): a.m.queue_free()
	fly = []

## A shaft's own length is y.
static func shaft(at: Vector3, along: Vector3) -> Transform3D:
	var u := along.normalized()
	return Transform3D(Basis(Quaternion(Vector3.UP, u) if u.dot(Vector3.UP) > -0.999 else Quaternion(Vector3.RIGHT, PI)), at)

static func _pose_of(o: Dictionary) -> Transform3D:
	return shaft(o.p, o.v) * Transform3D(Basis.from_scale(Vector3.ONE * (1.0 if o.has("mesh") else SEEN)), Vector3.ZERO)

func tick(dt: float, real: float) -> void:
	var h := Hero.it
	var go := Vector2(h.v.x, h.v.z).length() if h.ground else 0.0
	var to := AIR if not h.ground and not h.swim and h.fixed == null else clampf(go / float(Hero.MOVE.guard), 0.0, AIR)
	shaky = move_toward(shaky, to, dt / (STIRS if to > shaky else SETTLES))
	for i in range(fly.size() - 1, -1, -1):
		var a: Dictionary = fly[i]
		a.t += dt
		if a.has("stuck"):
			if a.t < 0.7: a.m.global_basis = Basis(a.ax, 0.13 * exp(-6.5 * a.t) * sin(a.t * 62.0)) * (a.b as Basis)      # it stands shivering a moment
			elif not a.has("foe") and h.at.distance_squared_to(a.p) < 6.0 and Vector2(a.p.x - h.at.x, a.p.z - h.at.z).length() < 1.25:      # his again
				if Fight.arrows >= 0: Fight.arrows += 1
				Snd.play("take", 0.4, 1.3)
				a.m.queue_free()
				fly.remove_at(i)
			elif a.t > STANDS:
				a.m.queue_free()
				fly.remove_at(i)
		elif _one_step(a, dt) or a.t > 9.0:
			a.over = true
			if not a.has("in"): a.m.queue_free()
			fly.erase(a)
	_streaks(real)

## It flies on for one frame. True when it has come to something.
func _one_step(a: Dictionary, dt: float) -> bool:
	# the whole way it flew is looked at, from his own chest on: an arrow never skips a wall
	var was: Vector3 = a.p
	var s0: Vector3 = a.get("from", was)
	a.erase("from")
	a.v.y -= a.g * dt
	a.p += a.v * dt
	var u: Vector3 = a.v.normalized()
	a.m.global_transform = _pose_of(a)
	var s := stops(s0, a.p)
	var free := s0.distance_to(a.p) * s
	if a.has("foe"):
		var h := Hero.it
		var c := Geometry3D.get_closest_points_between_segments(was, a.p, h.at + Vector3(0, 0.1, 0), h.at + Vector3(0, 1.85, 0))
		if c[0].distance_to(c[1]) < 0.42 + a.get("wide", 0.0) and s0.distance_to(c[0]) <= free + 0.1:
			if a.has("on"):
				a.on.call(null, c[0])
				return true
			var by: Foe = a.foe if is_instance_valid(a.foe) else null
			var w := Fight.hit(by, a.d, s0, {"shot": true})
			if w == "miss": return false
			if w != "hit": Bits.burst("chip", c[0], 5)
			return true
	else:
		var m := met(was, a.p, a.get("wide", 0.0))
		if m and s0.distance_to(was.lerp(a.p, m.t)) <= free:
			a.p = was.lerp(a.p, m.t)
			if a.has("on"): a.on.call(m.b, a.p)
			else: _arrow_in(a, m.b, u)
			return true
	var sea := World.water(a.p.x, a.p.z)
	if a.p.y < sea and World.height(a.p.x, a.p.z) < sea - 0.1:
		Bits.splash(a.p.x, a.p.z, 0.35)
		Snd.at("splash", a.p, 0.4)
		if a.has("on"): a.on.call(null, a.p)
		return true
	if s >= 1.0: return false
	var at := s0.lerp(a.p, s)
	if a.has("on"):
		a.on.call(null, at)
		return true
	var on_ground := at.y < World.height(at.x, at.z) + 0.15
	a.stuck = true
	a.t = 0.0
	a.over = true
	a.m.scale = Vector3.ONE
	var side := u.cross(Vector3.UP)
	a.ax = side.normalized() if side.length() > 0.01 else Vector3.RIGHT
	a.m.global_position = at - u * (0.18 if on_ground else 0.12)
	a.b = a.m.global_basis
	a.p = a.m.global_position
	Snd.at("stick_ground" if on_ground else "stick_wood", at, 0.5 if on_ground else 0.8)
	Bits.burst("dust" if on_ground else "chip", at, 4)
	return false

func _arrow_in(a: Dictionary, b: Foe, u: Vector3) -> void:
	Fight.tally.hits += 1
	if b.hurt(a.d, a.p - u * 3.0, 0.7, {"sly": true, "him": true, "how": "arrow", "weapon": Hero.it.weapon, "open": b.open > 0.0, "full": a.get("full", false)}) == "held":
		Snd.at("stick_shield", a.p, 0.9)
		Edge.strike(a.p)
		return
	Snd.at("hit", a.p, 0.8)
	Snd.at("stick_flesh", a.p, 0.7)
	Fight.hold(Fight.FEEL.stop.arrow)
	Bits.wound(a.p, u)      # what is struck shows it, not the glass (Robin, 2026-12-29: blood from what one hits "instead of a flash on the screen")
	if not is_instance_valid(b.fig): return
	# it goes where that part of the body goes
	a["in"] = true
	a.m.scale = Vector3.ONE
	var at := Transform3D(a.m.global_basis, a.p + u * 0.05)
	remove_child(a.m)
	var best := 0
	var m := 1e9
	var sk := b.fig.sk
	for i in sk.get_bone_count():
		var n := sk.get_bone_name(i)
		if n in ["body", "root", "prop"] or n.contains("ear") and not n.contains("Fore") or n.contains("eye") or n.contains("jaw") or n.contains("tail") or n.contains("Toe") or n.contains("Hand") or n.contains("Foot"): continue
		var q := (sk.global_transform * sk.get_bone_global_pose(i).origin).distance_squared_to(a.p)
		if q < m:
			m = q
			best = i
	var on := BoneAttachment3D.new()
	sk.add_child(on)
	on.bone_idx = best
	on.add_child(a.m)
	a.m.transform = (sk.global_transform * sk.get_bone_global_pose(best)).affine_inverse() * at

# ---------------------------------------------------------------- what is seen of it

## The pale streak behind it.
func _streak(o: Dictionary) -> void:
	var s: Dictionary = {}
	for q: Dictionary in _trails: if q.k <= 0.0: s = q
	if s.is_empty():
		var m := MeshInstance3D.new()
		m.mesh = QuadMesh.new()
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.custom_aabb = AABB(Vector3.ONE * -1e4, Vector3.ONE * 2e4)
		var mat := ShaderMaterial.new()
		mat.shader = load("res://shaders/trail.gdshader")
		mat.render_priority = 8
		m.material_override = mat
		add_child(m)
		s = {"m": m, "mat": mat}
		_trails.append(s)
	s.by = o
	s.k = 1.0
	s.erase("b")

func _streaks(real: float) -> void:
	for s: Dictionary in _trails:
		if s.k <= 0.0: continue
		var o: Dictionary = s.by
		if o.has("over"): s.k = maxf(0.0, s.k - real * 3.5)
		else:
			s.b = o.p
			s.a = o.p - (o.v as Vector3).normalized() * minf(o.start.distance_to(o.p), (o.v as Vector3).length() * 0.15)
		s.m.visible = s.k > 0.0 and s.has("b") and s.a.distance_to(s.b) > 0.05
		if not s.m.visible: continue
		s.mat.set_shader_parameter("a", s.a)
		s.mat.set_shader_parameter("b", s.b)
		s.mat.set_shader_parameter("k", s.k * (0.8 if o.has("foe") else 1.0))

## The bow's string, and the arrow on it: they follow his hand.
func strung(h: Hero) -> void:
	var g: Node3D = h.fig.grip.get("L")
	var on: bool = g != null and h.in_hand.has("L") and Fight.hand() == "bow" and g.get_child_count() > 0 and h.fig.visible
	var draw := Fight.draw
	for s: MeshInstance3D in _string: s.visible = on
	_nock.visible = on and draw > 0.02 and Fight.armed()
	if not on: return
	var e: float = Fight.arm().get("string", 0.68)
	var X := g.global_transform
	var top := X * Vector3(-0.145, e, 0)
	var low := X * Vector3(-0.145, -e, 0)
	var mid := X * Vector3(-0.15, 0, 0)
	if draw > 0.02: mid = mid.lerp((h.fig.grip.R as Node3D).global_position, minf(1.0, draw * 1.6))
	for q: Array in [[_string[0], top, mid], [_string[1], mid, low]]:
		var u: Vector3 = q[2] - q[1]
		q[0].global_transform = Transform3D(shaft(Vector3.ZERO, u).basis * Basis.from_scale(Vector3(1, u.length(), 1)), q[1] + u * 0.5)
	if _nock.visible:
		var u := (X * Vector3(0.02, 0.02, 0) - mid).normalized()
		_nock.global_transform = shaft(mid + u * 0.42, u)
