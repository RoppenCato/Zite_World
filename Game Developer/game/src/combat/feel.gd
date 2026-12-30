class_name Feel
extends Node3D
## How a blow is felt: for a few hundredths of a second the world hardly moves, the struck one gives, a mark, a sound; the eye goes a little nearer once for a great one and glides back.
## Never a shake of the picture and never a flash over it (Robin). The eye and the boards go by the real time; only the fight's own step is held (`flow`, asked by main.gd).
##   Feel.hold(0.06)      Feel.slow(0.3, 0.25)      Feel.nudge(0.2)      Feel.sound("w_charge_hit", place, 1.0, 1.0, "hit_great")      the last one is heard while the first is not made yet
## It also draws the sweep of his blade. **Numbers to turn:** STOP, EYE, LEAD, REST.

## The held breath, in seconds. An auto swing is struck every two or three seconds and an ability every 1.3: shorter than in a game of single blows.
const STOP := {"swing": 0.040, "spark": 0.0, "blow": 0.065, "crit": 0.085, "great": 0.115, "bolt": 0.028, "boltcrit": 0.050, "kill": 0.060, "hurt": 0.030, "hurt_hard": 0.080, "many": 0.030}
const EYE := {"crit": 0.07, "great": 0.30, "kill": 0.12, "hurt_hard": 0.14}      ## metres nearer, once
const LEAD := 0.018               ## it begins so long after the blow: what is held is a body already giving
const REST := 0.16                ## and never sooner than this after the last one ended, but for a greater
const N := 40
const LIFE := 0.17

static var it: Feel
static var pause := 0.0
static var real := 0.0

static var _lead := 0.0
static var _slow := [0.0, 1.0, 1.0]
static var _eye := 0.0
static var _since := 9.0
static var _last := 0.0

var strip := MeshInstance3D.new()
var _mat := ShaderMaterial.new()
var _way: Array = []              ## [near end, far end, age]
var _of: Variant = null

static func start(m: Node3D) -> void:
	pause = 0.0
	_lead = 0.0
	_slow = [0.0, 1.0, 1.0]
	_eye = 0.0
	_since = 9.0
	it = Feel.new()
	it.name = "Feel"
	m.add_child(it)
	it._make()

## How much of the time that goes by goes by in the world.
static func flow(secs: float) -> float:
	real = secs
	_since += secs
	var left := secs
	var dt := 0.0
	if _lead > 0.0:
		var q := minf(_lead, left)
		_lead -= q
		left -= q
		dt = q
	if pause > 0.0 and left > 0.0:
		var q := minf(pause, left)
		pause -= q
		left -= q
		dt += q * 0.03
		_since = 0.0
	if left > 0.0:
		var k := 1.0
		if _slow[0] > 0.0:
			_slow[0] -= left
			k = lerpf(_slow[2], 1.0, smoothstep(0.35, 1.0, 1.0 - maxf(0.0, _slow[0]) / _slow[1]))
		dt += left * k
	return dt

static func hold(s: float, lead := LEAD) -> void:
	if s <= 0.0 or _since < REST and s <= _last * 1.3: return
	if pause <= 0.0: _lead = lead
	pause = maxf(pause, s)
	_last = s

## The world goes slower for a moment and comes back: secs, and how fast it goes at first. For the greatest blows only.
static func slow(secs: float, speed := 0.25) -> void: if _slow[0] < secs: _slow = [secs, secs, speed]

static func nudge(m: float) -> void: _eye = maxf(_eye, m)

static func sound(n: String, at: Variant = null, loud := 1.0, pitch := 1.0, meanwhile := "") -> void:
	if meanwhile and not Snd.has(n): n = meanwhile
	if at == null: Snd.play(n, loud, pitch * randf_range(0.96, 1.05))
	else: Snd.at(n, at, loud, pitch * randf_range(0.96, 1.05))

## Every blow that is no burn comes here from Combat.harm.
static func hit(src: Unit, dst: Unit, n: float, how: Dictionary, died: bool) -> void:
	var from: Vector3 = how.get("from", src.at if src else dst.at)
	var u := Vector3(dst.at.x - from.x, 0, dst.at.z - from.z)
	u = u.normalized() if u.length() > 0.05 else Vector3(sin(src.yaw), 0, cos(src.yaw)) if src else Vector3.FORWARD
	var at := dst.at + Vector3(0, dst.tall * 0.62, 0) - u * dst.r * 0.8
	how.merge({"at": at, "way": u})
	if dst == Combat.hero: return      # Hero.struck shows it
	var mine := src == Combat.hero
	var id := str(how.id)
	var plain: bool = how.school == "physical"
	if not how.get("quiet"):
		Fx.play(("swing" if id == "w_attack" else id) + "_hit", {"at": at, "unit": dst, "from": from, "crit": how.crit, "school": how.school, "level": src.level if src else 1, "yaw": atan2(u.x, u.z)})
		if int(how.get("among", 0)) < 3:
			sound(id + "_hit", at, 1.0 if mine else 0.7, 1.0, "hit_great" if plain and (how.crit or how.get("great")) else "hit" if plain else {"fire": "spell_fire", "frost": "spell_ice", "thunder": "spell_bolt"}.get(how.school, "spark"))
			if plain and mine and (how.crit or how.get("great")): Snd.at("thud", at, 0.6, 0.8)
	if not mine: return
	var s: float = STOP.many if int(how.get("among", 0)) > 0 else how.feel if how.has("feel") else STOP.great if how.get("great") else (STOP.crit if how.crit else STOP.swing if id in ["swing", "w_attack"] else STOP.blow) if plain else STOP.spark if id == "m_wand" else STOP.boltcrit if how.crit else STOP.bolt
	if died: s = maxf(s, STOP.kill)
	hold(s)
	if how.get("great"): nudge(EYE.great)
	elif died: nudge(EYE.kill)
	elif how.crit and plain: nudge(EYE.crit)

# ---------------------------------------------------------------- the sweep of his blade

func _make() -> void:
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
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	_mat.shader = load("res://shaders/blade.gdshader")
	_mat.render_priority = 10
	strip.mesh = m
	strip.material_override = _mat
	strip.visible = false
	strip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	strip.custom_aabb = AABB(Vector3.ONE * -1e4, Vector3.ONE * 2e4)
	add_child(strip)

## The colour a burning, frozen or thundering blade leaves behind it.
static func hue(c: Color, lit: float) -> void:
	it._mat.set_shader_parameter("hue", c)
	it._mat.set_shader_parameter("lit", lit)

## After he has moved: the sweep is drawn while his blade cuts, and the eye's push goes home. on: the act whose blade is cutting now, or null.
static func after(dt: float) -> void:
	var h := Hero.it
	var o := h.one
	var on: Variant = null
	if h.is_("sweep"):
		var from: float = o.get("sweep_from", o.hit * o.dur - 0.10)
		var to: float = o.get("sweep_to", o.hit * o.dur + 0.11)
		if o.t > from and o.t < to: on = o
	it._draw(dt, on, h.blade(), 0.34 if h.is_("heavy") else 0.22)
	if _eye > 0.0:
		var q := minf(_eye, real * 4.5)
		_eye -= q
		Main.it.view.got = maxf(1.2, Main.it.view.got - q)

func _draw(dt: float, on: Variant, b: Array, wide: float) -> void:
	for s: Array in _way: s[2] += dt
	if on != null and dt > 0.0:
		if not is_same(_of, on): _way.clear()
		_of = on
		_way.append([b[0].lerp(b[1], 0.38), b[1], 0.0])
	while _way.size() and _way[0][2] > LIFE: _way.pop_front()
	while _way.size() > N: _way.pop_front()
	strip.visible = _way.size() > 2
	if not strip.visible: return
	var A := PackedVector4Array()
	var B := PackedVector4Array()
	for q: Array in _way:
		A.append(Vector4(q[0].x, q[0].y, q[0].z, 1.0 - q[2] / LIFE))
		B.append(Vector4(q[1].x, q[1].y, q[1].z, 0))
	_mat.set_shader_parameter("wide", wide)
	_mat.set_shader_parameter("uA", A)
	_mat.set_shader_parameter("uB", B)
	_mat.set_shader_parameter("uC", _way.size())
