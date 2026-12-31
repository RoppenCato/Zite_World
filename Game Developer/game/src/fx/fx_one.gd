class_name FxOne
extends RefCounted
## One effect that plays. A recipe (src/fx/book_*.gd) is a function that gets it once and lays its parts; from then on they look after themselves. Written so that a recipe reads like a list of layers:
##
##     func m_fireball_hit(e: FxOne) -> void:
##         e.flare(3, 0.5, 1.5, 0.45)                       kind (flare.gdshader), half its size at first and last, how long
##         e.swarm(24, 1, 0.6, {"r1": 2.2, "fall": 6.0})    how many, which sprite, how long
##         e.ground(2, 2.4, 0.5)                            kind (ground.gdshader), radius, how long
##         e.lamp(9.0, 5.0, 0.4)                            reach, strength, how long
##
## A time of 0: it stays until stop(). In every `p`: c a school's name for other colours, d seconds to wait, on "hand_r hand_l hands weapon chest head feet" of the unit, at an offset (metres), hot add a (how bright, how much
## light instead of paint, how thick), go (seconds it takes to go when told), fix (true: stays where it was born). All sizes are multiplied by k.

class Part:
	var r: RID
	var key := ""
	var xf := Transform3D.IDENTITY         ## against the place it hangs on
	var on := ""
	var fix := false                       ## stays where it was born
	var free := false                      ## its place is set by its recipe
	var till := INF
	var turns := true                      ## turns with the effect's yaw

var fx: Fx
var id := ""
var o: Dictionary
var row: Dictionary
var school := "physical"
var pal: Array
var t := 0.0
var born := 0.0
var flight := 0.0                          ## how long it flies
var till := 0.0                            ## when the last of it is over (clock)
var stays := false
var over := INF                            ## told to stop then
var gone := false
var parts: Array[Part] = []
var trails: Array[Dictionary] = []
var acts: Array[Callable] = []             ## called each frame with dt
var _soon: Array[Array] = []               ## [when, Callable]
var _kids: Array = []                      ## what it began and ends with it (Fx.Handle)
var _ends: Array[Callable] = []
var _go := 0.35                            ## how long the slowest part takes to go

var at := Vector3.ZERO
var yaw := 0.0
var unit: Unit
var from := Vector3.ZERO
var to := Vector3.ZERO
var to_unit: Unit
var k := 1.0                               ## its size
var lv := 0.0                              ## the rank of him who casts it, 0..1
var crit := false
var n := 0                                 ## a number of its own (charges)
var set_ := Callable()                     ## what set_n does
var _basis := Basis.IDENTITY
var _moved := true
var _held := false                         ## move() has been called: it no longer follows its unit
var _off := Vector3.ZERO                   ## where it began, seen from its unit
var _looks := false                        ## it looks the way it is moved
var _aims := false                         ## it has a yaw of its own
var _spots := {}

func _init(fx_: Fx, id_: String, o_: Dictionary, row_: Dictionary) -> void:
	fx = fx_
	id = id_
	o = o_
	row = row_
	born = fx.clock
	school = str(row.get("school", ""))      # what a name is drawn in goes before the harm it does: sand and slime do harm of nature
	if school == "": school = fx.own_school(id_)
	if school == "": school = str(o.get("school", ""))
	if school == "": school = fx.school_of(id_)
	pal = fx._pal(school)
	if o.has("tint") or o.has("colour"):
		var c: Variant = o.get("tint", o.get("colour"))
		dye(c if c is Color else Color(str(c)))
	unit = Combat.hero if o.get("unit") is Hero else o.get("unit") as Unit      # his node is meant as well as he
	crit = bool(o.get("crit", false))
	n = int(o.get("charges", o.get("n", 0)))
	lv = clampf(float(o.get("level", 0.0)) / 60.0, 0.0, 1.0)
	k = float(o.get("scale", 1.0)) * float(row.get("scale", 1.0)) * (1.0 + 0.30 * lv) * (1.25 if crit else 1.0)
	if o.has("yaw"):
		yaw = float(o.yaw)
		_aims = true
	elif unit: yaw = unit.yaw
	from = _point(o.get("from"), o.get("at"))
	at = _point(o.get("at"), unit if unit else o.get("from"))
	if unit and not o.has("at"): at = unit.at
	if unit and o.has("at"):      # a blow stays where it struck; what he wears goes with him
		_off = at - unit.at
		if id.ends_with("_hit") or _off.length() > 8.0: _held = true
	if o.has("to"):
		to_unit = o.to as Unit if o.to is Unit else null
		to = _point(o.to, null)
		if not o.has("yaw") and Vector2(to.x - from.x, to.z - from.z).length() > 0.05: yaw = atan2(to.x - from.x, to.z - from.z)
	_basis = Basis(Vector3.UP, yaw)
	_beside()

## A blade's blow on one no larger than a boar or a goblin is as small as he, and stands at the side the blade comes from: he is seen beside it. On a man and all who are greater it is as large as ever.
func _beside() -> void:
	if unit == null or unit == Combat.hero or not id.ends_with("_hit") or not (id.begins_with("w_") or id.begins_with("swing")): return
	var small := 1.0 - smoothstep(1.40, 1.80, unit.tall)
	if small <= 0.0: return
	k *= lerpf(1.0, 0.46, small)
	at += (Vector3(-cos(yaw), 0, sin(yaw)) * (unit.r + 0.42) + Vector3(0, 0.12, 0)) * small

## All of it in one colour of its own.
func dye(c: Color) -> void:
	var q := c.srgb_to_linear()
	pal = [Vector4(lerpf(q.r, 1.0, 0.7), lerpf(q.g, 1.0, 0.7), lerpf(q.b, 1.0, 0.7), 1.4), Vector4(q.r, q.g, q.b, 0.7), Vector4(q.r * q.r * 0.5, q.g * q.g * 0.5, q.b * q.b * 0.5, 1.0)]

func _point(q: Variant, other: Variant) -> Vector3:
	if q is Vector3: return q
	if q is Unit: return (q as Unit).chest()
	if q is Node3D: return (q as Node3D).global_position
	return _point(other, Vector3.ZERO) if other != null else Vector3.ZERO

## Down to the ground: what bursts on somebody's breast but spreads about his feet.
func down() -> void:
	if unit and not o.has("at"): return
	var g := Fx.ground(at.x, at.z)
	if Fx.floor_ == null:
		g = maxf(World.floor_at(at.x, at.z, at.y + 0.3), World.water(at.x, at.z))
	if at.y - g < 4.0: at.y = g

## Where the ground is under it, for an `at`: dust and pieces of a blow at somebody's breast.
func foot() -> Vector3:
	if unit and not _held and not o.has("at"): return Vector3.ZERO
	var g := Fx.ground(at.x, at.z)
	if Fx.floor_ == null: g = maxf(World.floor_at(at.x, at.z, at.y + 0.3), World.water(at.x, at.z))
	return Vector3(0, (g - at.y) / k if at.y - g < 6.0 else -1.1, 0)

func num(name: String, other: float) -> float: return float(o.get(name, row.get(name, other)))
func style() -> Dictionary: return fx.school(school)

# ---------------------------------------------------------------- how it lives

func tick(dt: float) -> bool:
	t += dt
	if gone: return false
	while _soon.size() and _soon[0][0] <= t:
		var c: Callable = _soon.pop_front()[1]
		c.call()
	if unit and not _held and over == INF:
		_spots.clear()
		if at != unit.at + _off or not _aims and yaw != unit.yaw:
			at = unit.at + _off
			if not _aims: yaw = unit.yaw
			_basis = Basis(Vector3.UP, yaw)
			_moved = true
		elif unit.node: _moved = true          # his hands move though he stands
	for a in acts: a.call(dt)
	if _moved: _put()
	for q in trails: _follow(q)
	for i in range(parts.size() - 1, -1, -1):
		if parts[i].till < fx.clock:
			fx.give(parts[i].r, parts[i].key)
			parts[i] = parts[-1]
			parts.pop_back()
	if stays: return fx.clock < over + _go
	return fx.clock < till or _soon.size() > 0

func _put() -> void:
	_moved = false
	for p in parts:
		if p.fix or p.free: continue
		var b := Transform3D(_basis if p.turns else Basis.IDENTITY, place(p.on))
		RenderingServer.instance_set_transform(p.r, b * p.xf)

const HIGH := {"chest": 1.1, "mid": 0.9, "head": 1.7}      ## there is nobody: as high as if there were
## Where a part hangs.
func place(on := "") -> Vector3:
	if unit == null or _held: return at + Vector3(0, float(HIGH.get(on, 0.0)) * k, 0)
	if on == "": on = str(row.get("on", ""))
	if on == "": return at
	if on == "feet": return unit.at
	if not _spots.has(on):
		match on:
			"chest": _spots[on] = unit.chest()
			"head": _spots[on] = unit.head()
			"hands": _spots[on] = (unit.spot("hand_r") + unit.spot("hand_l")) * 0.5
			"mid": _spots[on] = unit.at + Vector3(0, unit.tall * 0.5, 0)
			_: _spots[on] = unit.spot(on)
	return _spots[on]

func stop() -> void:
	if over < INF or gone: return
	over = fx.clock
	till = maxf(minf(till, over + _go) if stays else till, over)
	stays = true
	for p in parts: RenderingServer.instance_geometry_set_shader_parameter(p.r, "when", _when_of(p))
	for q in trails: q.live = false
	for h: Fx.Handle in _kids: h.stop()
	for q in fx._lit: if q.get("one") == self and q.over == INF: q.over = over
	for c in _ends: c.call()
	_soon.clear()

func _when_of(p: Part) -> Vector4:
	var w: Vector4 = _whens.get(p, Vector4(born, 0.0, 0.3, 1e9))
	w.w = over
	return w
var _whens := {}

func move(p: Vector3) -> void:
	_held = true
	if _looks and Vector2(p.x - at.x, p.z - at.z).length() > 0.02:
		_basis = Basis(Vector3.UP, atan2(p.x - at.x, p.z - at.z))
	at = p
	_moved = true
func turn(y: float) -> void:
	yaw = y
	_aims = true
	_basis = Basis(Vector3.UP, y)
	_moved = true
func reach(a: Vector3, b: Vector3) -> void:
	from = a
	to = b
	to_unit = null
	at = a
	_held = true
	_moved = true
	if Vector2(b.x - a.x, b.z - a.z).length() > 0.05: turn(atan2(b.x - a.x, b.z - a.z))
func set_n(q: int) -> void:
	if q == n: return
	n = q
	if set_.is_valid(): set_.call()

func free_all() -> void:
	if gone: return
	gone = true
	for p in parts: fx.give(p.r, p.key)
	parts.clear()
	for q in trails:
		q.slot.one = null
		q.slot.till = fx.clock + q.life
	trails.clear()
	for h: Fx.Handle in _kids: h.stop()
	if over == INF: for c in _ends: c.call()
	acts.clear()
	_soon.clear()

## At so many seconds from its beginning.
## Turned so that +z lies toward the eye: what must not stand before somebody goes behind him (-z) or to his sides (x).
func to_eye() -> void:
	var c := fx.get_viewport().get_camera_3d()
	if c: turn(atan2(c.global_position.x - at.x, c.global_position.z - at.z))
## Who stands here, when nobody said: the nearest foe within reach.
func who() -> Unit:
	if unit: return unit
	var best: Unit = null
	for u in Combat.near(at, 2.0): if best == null or u.at.distance_to(at) < best.at.distance_to(at): best = u
	return best
func later(s: float, c: Callable) -> void:
	_soon.append([t + s, c])
	_soon.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
func each(c: Callable) -> void: acts.append(c)
func at_end(c: Callable) -> void: _ends.append(c)
## Another effect as a part of this one.
func also(id_: String, o_ := {}) -> Fx.Handle:
	var more := {"level": lv * 60.0, "scale": o.get("scale", 1.0)}
	if unit and not o_.has("at"): more.unit = unit
	elif not o_.has("at"): more.at = at
	return Fx.play(id_, more.merged(o_, true))
func keep(h: Fx.Handle) -> Fx.Handle:
	_kids.append(h)
	return h
## It goes on until told.
func hold(go := 0.35) -> void:
	stays = true
	_go = maxf(_go, go)
	if _bound: return
	_bound = true
	var secs := num("t", 0.0)      # nobody may be there to stop it: then it stops by itself
	if id.ends_with("_cast") or id.ends_with("_loop"): later((secs if secs > 0.0 else 1.0) + 0.8, stop)
	elif id.ends_with("_aura"): if secs > 0.0: later(secs + 20.0, stop)
	elif secs > 0.0: later(secs, stop)
var _bound := false
## An effect with a radius of its own is as large as it is told, whoever sends it; and it lies on the ground.
func wide(other := 4.0) -> float:
	k = 1.0
	down()
	return num("r", other)
## What spreads out or falls at a place: at once, or at `d`. Metres from its middle; with it as it turns.
func spot(x: float, z: float) -> Vector3:
	var p := at + _basis * Vector3(x, 0, z)
	return Vector3(x, (Fx.ground(p.x, p.z) - at.y) / k if absf(Fx.ground(p.x, p.z) - at.y) < 6.0 else 0.0, z)

# ---------------------------------------------------------------- a part

func part(look: String, mesh: String, xf: Transform3D, secs: float, p := {}) -> Part:
	var q := Part.new()
	q.key = look + ":" + mesh
	q.r = fx.take(look, mesh)
	q.on = p.get("on", "")
	q.fix = p.get("fix", false)
	q.free = p.get("free", false)
	q.turns = p.get("turns", true)
	xf.origin += (p.get("at", Vector3.ZERO) as Vector3) * k
	q.xf = xf
	var begin: float = fx.clock + float(p.get("d", 0.0))
	var go: float = p.get("go", 0.35)
	var w := Vector4(begin, secs, go, 1e9)
	if secs > 0.0:
		q.till = begin + secs + 0.02
		till = maxf(till, q.till)
	else:
		stays = true
		_go = maxf(_go, go)
	_whens[q] = w
	var c: Array = fx._pal(p.c) if p.has("c") else pal
	if p.has("paint"): c = painted(str(p.paint))
	var c0: Vector4 = c[0]; var c1: Vector4 = c[1]; var c2: Vector4 = c[2]
	c0.w = p.get("hot", c0.w)
	c1.w = p.get("add", c1.w)
	c2.w = p.get("a", 1.0)
	put(q, "when", w)
	put(q, "c0", c0)
	put(q, "c1", c1)
	put(q, "c2", c2)
	parts.append(q)
	if not q.free: RenderingServer.instance_set_transform(q.r, Transform3D(_basis if q.turns else Basis.IDENTITY, place(q.on)) * xf)
	return q

## A plain colour as paint, in place of a school's light: p.paint "8a6a48".
static func painted(colour: String) -> Array:
	var c := Color(colour).srgb_to_linear()
	return [Vector4(minf(c.r * 1.5, 1.0), minf(c.g * 1.5, 1.0), minf(c.b * 1.5, 1.0), 0.25), Vector4(c.r, c.g, c.b, 0.0), Vector4(c.r * 0.42, c.g * 0.40, c.b * 0.48, 1.0)]

static func put(q: Part, name: String, v: Variant) -> void: RenderingServer.instance_geometry_set_shader_parameter(q.r, name, v)

func _size(s := Vector3.ONE) -> Transform3D: return Transform3D(Basis.from_scale(s * k), Vector3.ZERO)
static func _box(q: Part, r: float) -> void: RenderingServer.instance_set_custom_aabb(q.r, AABB(Vector3.ONE * -r, Vector3.ONE * r * 2.0))

## A card that looks at the eye: 0 halo, 1 flash with rays, 2 ball of power, 3 burst of fire, 4 ring in the air, 5 whirl drawn inward, 6 crescent, 7 ball of water.
## p: turn (radians a second), rays, tall, near (m brought to the eye), low (behind the rest)
func flare(kind: int, s0: float, s1: float, secs: float, p := {}) -> Part:
	var q := part("low" if p.get("low", kind == 0) else "flare", "quad", _size(), secs, p)
	put(q, "F", Vector4(kind, s0, s1, p.get("turn", 0.0)))
	put(q, "G", Vector4(randf(), p.get("near", 0.0), p.get("tall", 1.0), p.get("rays", 9.0)))
	_box(q, maxf(s0, s1) * maxf(1.0, p.get("tall", 1.0)) + 0.1)
	return q

## Many small shapes. sprite: 0 light 1 streak 2 3 flame 4 5 smoke 6 splinter of ice 7 flake 8 glint 9 petal 10 leaf 11 stone 12 bubble 13 sign 14 feather 15 crackle.
## p: r0 r1 (from, to), rise, fall, turn (radians), tall (how high apart they begin), ease (2 out, -2 in), wob, s0 s1 (size), stretch, spin, kinds, ball (1 all round, 0 flat), spread (how far apart in time), dir, tight, smoke
func swarm(many: int, sprite: int, secs: float, p := {}) -> Part:
	var steps := [6, 12, 20, 32, 48, 72, 110, 160]
	var m: int = steps[-1]
	for s: int in steps:
		if s >= many:
			m = s
			break
	var paint: bool = p.get("smoke", sprite in [4, 5])
	if paint and not p.has("add"): p = p.merged({"add": 0.0, "hot": 0.25})
	var q := part("smoke" if paint else "swarm", "swarm%d" % m, _size(), secs, p)
	var s0: float = p.get("s0", 0.08)
	put(q, "A", Vector4(p.get("r0", 0.05), p.get("r1", 1.0), p.get("rise", 0.0), p.get("fall", 0.0)))
	put(q, "B", Vector4(p.get("turn", 0.0), p.get("tall", 0.0), p.get("ease", 2.0), p.get("wob", 0.0)))
	put(q, "C", Vector4(s0, p.get("s1", s0 * 0.3), p.get("stretch", 0.0), p.get("spin", 0.0)))
	put(q, "D", Vector4(sprite, p.get("kinds", 1.0), p.get("ball", 1.0), p.get("spread", 0.0 if secs > 0.0 else 1.0)))
	var d: Vector3 = p.get("dir", Vector3.UP)
	put(q, "J", Vector4(d.x, d.y, d.z, p.get("tight", 0.0)))
	var L := absf(secs)
	_box(q, maxf(p.get("r0", 0.05), p.get("r1", 1.0)) * 1.3 + absf(p.get("rise", 0.0)) + p.get("tall", 0.0) + 0.5 * absf(p.get("fall", 0.0)) * L * L / k + p.get("wob", 0.0) + 0.5)
	return q

## Smoke, dust or steam in its own colour, not in the school's.
func puff(many: int, secs: float, colour: String, p := {}) -> Part:
	return swarm(many, 4, secs, {"kinds": 2.0, "s0": 0.4, "s1": 1.0, "smoke": true, "spin": 0.6, "a": 0.7, "paint": colour}.merged(p, true))
## Cold breath, spray, a glow in the air: smoke that is half light, in the school's colour.
func mist(many: int, secs: float, p := {}) -> Part: return swarm(many, 4, secs, {"kinds": 2.0, "s0": 0.4, "s1": 1.0, "smoke": true, "spin": 0.6, "a": 0.45, "add": 0.45, "hot": 0.5}.merged(p, true))
## Pieces of what was struck, in its own colour: chips 11, leaves 10, splinters 6, drops 12.
func bits(many: int, sprite: int, secs: float, colour: String, p := {}) -> Part: return swarm(many, sprite, secs, {"paint": colour, "add": 0.0, "hot": 0.25, "r0": 0.1, "r1": 1.4, "s0": 0.12, "s1": 0.07, "fall": 8.0, "spin": 6.0}.merged(p, true))

## On the ground: 0 light, 1 circle of signs (which 0 arcane 1 sun 2 snow 3 storm 4 shield 5 rose 6 wreath 7 night), 2 a wave out, 3 embers, 4 frost, 5 cracks, 6 pool, 7 web, 8 a tear ahead, 9 a track ahead, 10 a whirl, 11 rays, 12 soot, 13 the edge of a whirl: sickles of light that chase each other round, nothing within.
## p: which, grow (s), turn, long (for 8 and 9: r is then half its breadth), high (so far up and down it finds ground: more for what goes over hills), way (which way it lies, radians), over (true: above the other signs)
func ground(kind: int, r: float, secs: float, p := {}) -> Part:
	r *= k
	var long: float = p.get("long", 0.0) * k
	var q := part("ground2" if p.get("over", kind in [1, 2, 11]) else "ground", "box", Transform3D(Basis(Vector3.UP, p.get("way", 0.0)), Vector3.ZERO), secs, {"go": 0.6}.merged(p, true))
	var high: float = p.get("high", clampf(maxf(r, long) * 0.8, 3.0, 14.0))
	put(q, "H", Vector4(r, high, r if long == 0.0 else long * 0.5, long * 0.5))
	put(q, "G", Vector4(kind, p.get("which", 0.0), p.get("grow", 0.25), p.get("turn", 0.35)))
	_lie(q)
	if p.has("hole"):      # nothing of it so far round its middle, where a stone stands
		var l: Vector4 = RenderingServer.instance_geometry_get_shader_parameter(q.r, "L")
		put(q, "L", Vector4(1.0 + float(p.hole), l.y, l.z, l.w))
	RenderingServer.instance_set_custom_aabb(q.r, AABB(Vector3(-r, -high, -r if long == 0.0 else 0.0), Vector3(r * 2.0, high * 2.0, r * 2.0 if long == 0.0 else long)))
	return q

## Whether it lies on the land, on a floor over it (a bridge, a deck), or on water. The effect itself may be at somebody's breast: the floor under it is found.
func _lie(q: Part) -> void:
	var p := place(q.on) + _basis * q.xf.origin
	if q.free: p = q.xf.origin
	var g := Fx.ground(p.x, p.z)
	var w := World.water(p.x, p.z) if Fx.floor_ == null else -INF
	var y := World.floor_at(p.x, p.z, p.y + 0.3) if Fx.floor_ == null else g
	if w < -1000.0: w = -10000.0
	var flat := y > maxf(g, w) + 0.4 or Fx.floor_ != null
	put(q, "L", Vector4(1.0 if flat else 0.0, y, w, randf()))
	q.xf.origin.y += maxf(y, w) - p.y
	if not q.free: RenderingServer.instance_set_transform(q.r, Transform3D(_basis if q.turns else Basis.IDENTITY, place(q.on)) * q.xf)

## A skin of light. mesh: ball dome tube horn cone wave gem; kind: 0 ward 1 pillar 2 breath 3 wind 4 wall of fire 5 water 6 night.
## p: s0 s1 (how it grows), swell, twist, flow, fine, rim, foot, top, eat, tilt (Vector3, radians)
func shell(mesh: String, kind: int, size: Vector3, secs: float, p := {}) -> Part:
	var q := part("shell", mesh, Transform3D(Basis.from_euler(p.get("tilt", Vector3.ZERO)) * Basis.from_scale(size * k), Vector3.ZERO), secs, p)
	put(q, "S", Vector4(p.get("s0", 0.3 if secs <= 0.0 else 1.0), p.get("s1", 1.0), p.get("swell", 0.0), p.get("twist", 0.0)))
	put(q, "W", Vector4(kind, p.get("flow", 1.0), p.get("fine", 2.0), randf()))
	put(q, "V", Vector4(p.get("rim", 2.0), p.get("foot", 0.1), p.get("top", 0.5), p.get("eat", 0.12)))
	_box(q, 1.6)
	return q

## A band from here to there, places in the world: 0 power that flows, 1 a glow, 2 a beam that stands, 3 water, 4 a thread that sags, 5 a falling streak.   p: w1 (its breadth there), flow, wave
func beam(kind: int, a: Vector3, b: Vector3, w: float, secs: float, p := {}) -> Part:
	var q := part("beam", "strip40", Transform3D.IDENTITY, secs, {"free": true}.merged(p, true))
	put(q, "K", Vector4(kind, p.get("flow", 1.0), p.get("wave", 0.0) * k, randf()))
	span(q, a, b, w * k, p.get("w1", w) * k)
	return q
## Lays a beam or a bolt anew.
func span(q: Part, a: Vector3, b: Vector3, w: float, w1: float) -> void:
	var m := (a + b) * 0.5
	RenderingServer.instance_set_transform(q.r, Transform3D(Basis.IDENTITY, m))
	var h := b - m
	put(q, "P", Vector4(-h.x, -h.y, -h.z, w))
	put(q, "Q", Vector4(h.x, h.y, h.z, w1))
	_box(q, h.length() * 1.3 + 1.0)

## Lightning between two places in the world.   p: wild (how far it wanders), rate (new shapes a second), forks 0..1, run (s until it has run its way)
func bolt(a: Vector3, b: Vector3, w: float, secs: float, p := {}) -> Part:
	var q := part("bolt", "bolt", Transform3D.IDENTITY, secs, {"free": true}.merged(p, true))
	put(q, "K", Vector4(randf(), p.get("rate", 16.0), p.get("forks", 0.7), p.get("run", 0.0)))
	span(q, a, b, w * k, p.get("wild", 0.10))
	return q

## The band behind what moves: 0 fire 1 light 2 crackling 3 steel 4 smoke 5 an arc that stands 6 a strip of night sky.   p: on, w, life, blade (true: from the hand to the weapon's tip), low (that far from the tip it begins, 0..1)
func trail(kind: int, w: float, life: float, p := {}) -> Dictionary:
	var s := fx.take_trail(self)
	var q := {"slot": s, "life": life, "a": [], "b": [], "on": p.get("on", ""), "at": p.get("at", Vector3.ZERO), "blade": p.get("blade", false), "low": p.get("low", 0.35), "gap": float(p.get("gap", 0.0)), "live": true, "last": Vector3.INF, "gone": 0.0, "ends": p.get("secs", INF), "f": p.get("f", Callable())}
	var c: Array = fx._pal(p.c) if p.has("c") else pal
	var c0: Vector4 = c[0]; var c1: Vector4 = c[1]; var c2: Vector4 = c[2]
	c0.w = p.get("hot", c0.w); c1.w = p.get("add", c1.w); c2.w = p.get("a", 1.0)
	for v: Array in [["when", Vector4(fx.clock, 0.0, life, 1e9)], ["c0", c0], ["c1", c1], ["c2", c2], ["K", Vector4(kind, w * k, life, randf())]]: RenderingServer.instance_geometry_set_shader_parameter(s.r, v[0], v[1])
	var m: ShaderMaterial = s.m
	m.set_shader_parameter("n", 0)
	m.set_shader_parameter("blade", q.blade)
	trails.append(q)
	till = maxf(till, fx.clock + life)
	_go = maxf(_go, life)
	return q

func _follow(q: Dictionary) -> void:
	var a: Array = q.a
	var b: Array = q.b
	if q.live and t > float(q.ends): q.live = false
	if q.live:
		var p: Vector3
		var tip := Vector3.ZERO
		if q.f.is_valid(): p = q.f.call()
		elif q.blade and unit:
			tip = unit.spot("weapon")
			p = unit.spot("hand_r").lerp(tip, q.low)
		else: p = place(q.on) + _basis * (q.at as Vector3) * k
		if q.gap > 0.0:      # a long way in few points: the last of them is always where it is now
			var d := p.distance_to(q.last) if a.size() else 0.0
			if a.is_empty():
				a.append(Vector4(p.x, p.y, p.z, fx.clock))
				b.append(Vector4.ZERO)
				q.last = p
			if a.size() > 1:
				a[-1] = Vector4(p.x, p.y, p.z, fx.clock)
				b[-1] = Vector4(0, 0, 0, q.gone + d)
			if a.size() == 1 or d > q.gap:
				if a.size() > 1:
					q.gone += d
					q.last = p
				a.append(Vector4(p.x, p.y, p.z, fx.clock))
				b.append(Vector4(0, 0, 0, q.gone))
			till = maxf(till, fx.clock + q.life)
		elif (tip if q.blade else p).distance_to(q.last) > 0.05 or a.is_empty():
			var now := tip if q.blade else p
			if a.size(): q.gone += now.distance_to(q.last)
			a.append(Vector4(p.x, p.y, p.z, fx.clock))
			b.append(Vector4(tip.x, tip.y, tip.z, q.gone))
			q.last = now
		else: a[-1].w = fx.clock
		till = maxf(till, fx.clock + q.life)
	while a.size() > Fx.POINTS or a.size() > 1 and (a[1] as Vector4).w < fx.clock - q.life:
		a.pop_front()
		b.pop_front()
	var m: ShaderMaterial = q.slot.m
	var pa := PackedVector4Array(a)
	pa.resize(Fx.POINTS)
	m.set_shader_parameter("a", pa)
	var pb := PackedVector4Array(b)
	pb.resize(Fx.POINTS)
	m.set_shader_parameter("b", pb)
	m.set_shader_parameter("n", a.size())

## An arc of the brush in its own level: angles (0 ahead, + to his left ... as x), inner and outer radius.   p: climb, run, tail, stand, grows, crescent, eaten, tilt (Vector3) or basis
func slash(a0: float, a1: float, r0: float, r1: float, secs: float, p := {}) -> Part:
	var q := part("slash", "strip60", Transform3D((p.basis if p.has("basis") else Basis.from_euler(p.get("tilt", Vector3.ZERO))) * Basis.from_scale(Vector3.ONE * k), Vector3.ZERO), secs, p)
	put(q, "S", Vector4(a0, a1, r0, r1))
	put(q, "Y", Vector4(p.get("climb", 0.0), p.get("run", 0.45), p.get("tail", 0.7), p.get("stand", 0.12)))
	put(q, "Z", Vector4(randf(), p.get("grows", 1.05), 1.0 if p.get("crescent", false) else 0.0, p.get("eaten", 0.0)))
	_box(q, r1 * 1.4 + absf(p.get("climb", 0.0)) + 0.5)
	return q

## A round of so many swords of light that fly about somebody, so far from him.   p: high, fast (radians a second), lean (0 flat, 1.57 standing), long, wide, band (m behind each), bob, beat, out (m they fly out at the end)
func blades(many: int, r: float, secs: float, p := {}) -> Part:
	var q := part("storm", "blades%d" % many, _size(), secs, {"on": "feet", "turns": false, "go": 0.45}.merged(p, true))
	var out: float = p.get("out", 3.0)
	put(q, "S", Vector4(r, p.get("high", 0.6), p.get("fast", 6.0), p.get("lean", 0.5)))
	put(q, "Y", Vector4(p.get("long", 2.4), p.get("wide", 0.34), p.get("band", 3.4), p.get("bob", 0.1)))
	put(q, "Z", Vector4(randf(), p.get("beat", 0.5), out, 0.0))
	_box(q, r + out + 2.0)
	return q

## Fire that stands, so wide and so tall.   p: cards 3 5 9, lean (Vector2, world metres)
func flame(wide: float, tall: float, secs: float, p := {}) -> Part:
	var q := part("flame", "flame%d" % p.get("cards", 5), _size(), secs, p)
	var l: Vector2 = p.get("lean", Vector2.ZERO)
	put(q, "F", Vector4(wide, tall, l.x, l.y))
	_box(q, maxf(wide, tall) * 1.5 + 0.5)
	return q

## Crystals out of the ground: mesh crystals5 9 16, spear, gem, blade.   p: quick, spread, there (true: does not grow), round (true: they grow round somebody and stay low before him), within, tilt
## Ice is glass, one sees through it; what has a paint of its own, or is steel or earth, is solid.
func ice(mesh: String, size: Vector3, secs: float, p := {}) -> Part:
	var solid: bool = p.has("paint") or p.get("c", "") in ["steel", "earth"] or mesh == "blade"
	var q := part("ice" if solid else "glass", mesh, Transform3D(Basis.from_euler(p.get("tilt", Vector3.ZERO)) * Basis.from_scale(size * k), Vector3.ZERO), secs, p)
	put(q, "S", Vector4(p.get("quick", 0.16), p.get("spread", 0.22), 1.0 if p.get("there", false) else 0.25 if p.get("round", false) else 0.0, p.get("within", 0.9)))
	_box(q, 1.4)
	return q

## Stone: rock (one, that turns) or rubble7 12 20 (pieces that fly).   p: fire 0..1, stone (colour), out (m/s), up (m/s), fall, turn (Vector2)
func rock(mesh: String, size: float, secs: float, p := {}) -> Part:
	var q := part("rock", mesh, _size(Vector3.ONE * size), secs, p)
	var c := Color(str(p.get("stone", "6b5a4a"))).srgb_to_linear()
	var tw: Vector2 = p.get("turn", Vector2(2.0, 1.3))
	put(q, "S", Vector4(p.get("fire", 0.0), c.r, c.g, c.b))
	put(q, "R", Vector4(tw.x, tw.y, p.get("fall", 14.0) / size, p.get("up", 5.0) / size))
	put(q, "J", Vector4(p.get("out", 0.0) / size, 0, 0, 0))
	_box(q, 2.0 + (p.get("out", 0.0) * 1.6 + p.get("up", 0.0)) * maxf(secs, 0.0) / size)
	return q

func bird(size: float, secs: float, p := {}) -> Part:
	var q := part("bird", "bird", Transform3D.IDENTITY, secs, p)
	put(q, "F", Vector4(size * k, p.get("beat", 5.0), p.get("fold", 0.0), p.get("swing", 0.7)))
	_box(q, size * k * 2.2)
	return q

## A light on the world.   p: on, at, d
func lamp(r: float, strong: float, secs: float, p := {}) -> void:
	var c: Vector4 = p.get("rgb", (fx._pal(p.c) if p.has("c") else pal)[1])      # rgb: a colour of its own, a Vector4
	var m := maxf(c.x, maxf(c.y, c.z)) + 0.001
	fx._lit.append({"one": self, "at": at, "on": p.get("on", ""), "off": p.get("at", Vector3(0, 0.6, 0)), "c": Color(c.x / m, c.y / m, c.z / m).linear_to_srgb(), "e": strong, "r": r * sqrt(k), "born": fx.clock + float(p.get("d", 0.0)), "t": secs, "over": INF, "n": randf()})
	if secs <= 0.0: stays = true

## Motes left in the air as it goes: per second, at a place that follows it.   p: on, at, wide, v (way), local (true: the way turns with it), wild (m/s all round), flat (how much of that up and down), up, fall, air, life, s0 s1, stretch, add, sprite kinds, c (colour name), of (0 heart 1 body)
func emit(per: float, sprite: int, p := {}) -> void:
	var c: Array = fx._pal(p.c) if p.has("c") else pal
	var q: Vector4 = c[int(p.get("of", 1))]
	var col := Color(q.x, q.y, q.z, p.get("a", 1.0))
	if p.has("paint"): col = Color(str(p.paint), p.get("a", 0.6)).srgb_to_linear()
	var u := {"n": 0.0, "last": Vector3.INF}
	var till_: float = p.get("secs", INF)
	var kinds := int(p.get("kinds", 1))
	var s0: float = p.get("s0", 0.08) * k
	var s1: float = p.get("s1", 0.02) * k
	var wide: float = p.get("wide", 0.1) * k
	var wild: float = p.get("wild", 0.4)
	var f: Callable = p.get("f", Callable())
	each(func(dt: float) -> void:
		if over < INF or t > till_: return
		u.n += per * dt
		var here: Vector3 = f.call() if f.is_valid() else place(p.get("on", "")) + _basis * (p.get("at", Vector3.ZERO) as Vector3) * k
		var was: Vector3 = here if u.last == Vector3.INF else u.last
		u.last = here
		var m := int(u.n)
		u.n -= m
		for i in m:
			var r := Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5) * 2.0
			var s := Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5) * 2.0
			s.y *= float(p.get("flat", 1.0))
			var z := 0.6 + randf() * 0.8
			fx.mote(was.lerp(here, randf()) + r * wide, (_basis * (p.v as Vector3) if p.has("local") else p.get("v", Vector3.ZERO) as Vector3) + s * wild + Vector3(0, p.get("up", 0.0), 0), col, sprite + randi() % kinds, p.get("life", 0.8) * (0.7 + randf() * 0.6), s0 * z, s1 * z, p.get("fall", 0.0), p.get("air", 1.5), p.get("add", 1.0), p.get("stretch", 0.0)))

# ---------------------------------------------------------------- flight

## It goes from `from` to `to` in its time, and `place()` with it. high: how it bows; side: to one side; then: what is called when it is there.
func fly(speed := 26.0, high := 0.35, side := 0.0, then := Callable()) -> void:
	if not o.has("to"):      # somebody else moves it: move()
		_looks = true
		hold(0.2)
		unit = null
		return
	high = num("arc", high) if num("arc", 0.0) > 0.0 else high
	var L := maxf(0.5, from.distance_to(to))
	flight = num("t", L / speed)
	unit = null
	at = from
	var x := Vector3.UP.cross((to - from).normalized())
	if x.length() < 0.1: x = Vector3.RIGHT
	x = x.normalized()
	stays = true
	var was := {"p": from}
	each(func(_dt: float) -> void:
		if over < INF: return
		if to_unit: to = to_unit.chest()
		var u := clampf(t / flight, 0.0, 1.0)
		var e := sin(u * PI)
		var p := from.lerp(to, u) + Vector3(0, high * e * minf(1.0, L / 14.0), 0) + x * side * e
		var d: Vector3 = p - was.p
		if d.length() > 0.001: _basis = Basis.looking_at(-d.normalized(), Vector3.UP if absf(d.normalized().y) < 0.95 else Vector3.RIGHT)
		was.p = p
		at = p
		_moved = true
		if u >= 1.0:
			if then.is_valid(): then.call()
			stop())
	tick(0.0)

# ---------------------------------------------------------------- the warning on the ground

func mark(shape: String, m: Dictionary) -> void:
	var kind: int = {"circle": 0, "ring": 1, "cone": 2, "line": 3}.get(shape, 0)
	var r: float = m.get("r", 3.0)
	var long: float = m.get("long", r)
	var half: float = float(m.get("wide", 1.0 if kind == 2 else 2.0)) * 0.5
	var secs: float = m.get("t", 0.0)
	k = 1.0
	var q := part("mark", "box", Transform3D.IDENTITY, secs + 0.16 if secs > 0.0 else 0.0, {"go": 0.18, "on": "feet" if unit else ""})
	var out := 0.6
	var high := clampf(maxf(r, long) * 0.8, 3.0, 16.0)
	put(q, "H", Vector4(half + out, high, long * 0.5 + out, long * 0.5) if kind == 3 else Vector4(r + out, high, r + out, 0.0))
	put(q, "M", Vector4(kind, long if kind == 3 else r, half if kind >= 2 else float(m.get("r0", 0.0)), secs))
	_lie(q)
	var h := maxf(r, long) + out
	RenderingServer.instance_set_custom_aabb(q.r, AABB(Vector3(-h, -high, -h), Vector3(h, high, h) * 2.0))
