class_name Lamps
extends Node3D
## Light that is not the sky's: fires with their flames and smoke, lamps on posts, windows that shine of an evening. There may be hundreds; the few nearest the eye get one of some real lamps, which fades from one to the next.
## add(place, {"kind": "lamp" or "fire", "size": 1.0, "reach": 9.0, "strength": 1.0, "smoke": true}) gives a number; drop(number) takes it away; move(number, place) for a torch that is carried.

const MOST := 7                   ## real lamps at once; two of them throw shadows
const SHADOWS := 2
const FIRE := Color("ffa462")
const LAMP := Color("ffc994")

class Source:
	var at := Vector3.ZERO
	var fire := false
	var reach := 9.0
	var much := 1.0
	var beat := randf() * 9.0     ## no two flicker alike
	var flame: Node3D
	var puff: Node3D
	var far := 0.0

static var it: Lamps
static var all := {}
static var _n := 0
var _real: Array[OmniLight3D] = []
var _of: Array = []
var _k := PackedFloat32Array()
var _wait := 0.0
var _panes := {"at": PackedVector3Array(), "uv": PackedVector2Array(), "col": PackedColorArray(), "ix": PackedInt32Array()}

static func fresh() -> void: all = {}

func start() -> void:
	it = self
	if Shade.low:
		for n in ["uLa", "uLb", "uLc"]: Shade.put(n, Vector4.ZERO)
	var most := 3 if Shade.low else MOST
	for i in most:
		var o := OmniLight3D.new()
		o.light_energy = 0.0
		o.omni_attenuation = 1.35
		o.shadow_enabled = i < SHADOWS and not Shade.low
		o.shadow_blur = 1.6
		o.visible = false
		add_child(o)
		_real.append(o)
		_of.append(null)
		_k.append(0.0)
	for n: int in all: _dress(all[n])
	if _panes.at.size():
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = _panes.at
		a[Mesh.ARRAY_TEX_UV] = _panes.uv
		a[Mesh.ARRAY_COLOR] = _panes.col
		a[Mesh.ARRAY_INDEX] = _panes.ix
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		var mi := MeshInstance3D.new()
		mi.mesh = m
		mi.material_override = Shade.file("res://shaders/pane.gdshader")
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)

static func add(at: Vector3, o := {}) -> int:
	var s := Source.new()
	s.at = at
	s.fire = o.get("kind", "fire") == "fire"
	s.reach = o.get("reach", 11.0 if s.fire else 8.5)
	s.much = o.get("strength", 1.0)
	s.set_meta("size", o.get("size", 0.8))
	s.set_meta("smoke", o.get("smoke", s.fire))
	_n += 1
	all[_n] = s
	if it and is_instance_valid(it): it._dress(s)
	return _n

static func drop(n: int) -> void:
	var s: Source = all.get(n)
	if s == null: return
	for q in [s.flame, s.puff]: if q: q.queue_free()
	all.erase(n)

static func move(n: int, at: Vector3) -> void:
	var s: Source = all.get(n)
	if s == null: return
	s.at = at
	if s.flame: s.flame.position = at
	if s.puff: s.puff.position = at

## A window that shines: its middle, which way it looks (yaw), how wide and high.
func pane(at: Vector3, a: float, w: float, h: float) -> void:
	var r := Vector3(cos(a), 0, -sin(a)) * w / 2.0
	var n: int = _panes.at.size()
	_panes.at.append_array([at - r - Vector3.UP * h / 2.0, at + r - Vector3.UP * h / 2.0, at + r + Vector3.UP * h / 2.0, at - r + Vector3.UP * h / 2.0])
	_panes.uv.append_array([Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)])
	var k := Color(fposmod(at.x * 0.377 + at.z * 0.713, 1.0), 0, 0)
	_panes.col.append_array([k, k, k, k])
	_panes.ix.append_array([n, n + 1, n + 2, n, n + 2, n + 3])

func _dress(s: Source) -> void:
	if not s.fire: return
	s.flame = Fire.make(s.get_meta("size"))
	s.flame.position = s.at
	add_child(s.flame)
	if s.get_meta("smoke") and not Shade.low:
		s.puff = Fire.smoke(0.8, true)
		s.puff.position = s.at + Vector3.UP * 0.7
		add_child(s.puff)

func tick(dt: float, eye: Vector3) -> void:
	_wait -= dt
	if _wait <= 0.0:
		_wait = 0.2
		_choose(eye)
	var night: float = Sky3.now.night
	for i in _real.size():
		var s: Source = _of[i]
		var want := 1.0 if s and s.far < 70.0 and s.has_meta("in") else 0.0
		_k[i] = move_toward(_k[i], want, dt / 0.35)
		if s and _k[i] <= 0.0 and want <= 0.0: _of[i] = null
		_real[i].visible = _k[i] > 0.0
		if not _real[i].visible or s == null:
			if Shade.low: Shade.put(["uLa", "uLb", "uLc"][i], Vector4.ZERO)
			continue
		var t := Sky3.time + s.beat
		var beat := 0.92 + 0.05 * sin(t * 7.3) * sin(t * 3.1) + 0.04 * sin(t * 13.7) if s.fire else 0.98 + 0.02 * sin(t * 5.0)
		_real[i].position = s.at + Vector3.UP * (0.55 if s.fire else 0.0)
		_real[i].light_color = FIRE if s.fire else LAMP
		_real[i].omni_range = s.reach * (0.7 + 0.3 * night)
		if Shade.low:      # the low picture's shaders reckon the lamps themselves
			var c := Shade.lin("#" + _real[i].light_color.to_html(false)) * _much(i, s, beat, night) * PI
			Shade.put(["uLa", "uLb", "uLc"][i], Vector4(_real[i].position.x, _real[i].position.y, _real[i].position.z, _real[i].omni_range))
			Shade.put(["uLaC", "uLbC", "uLcC"][i], c)
			_real[i].visible = false
			continue
		_real[i].light_energy = _much(i, s, beat, night)

func _much(i: int, s: Source, beat: float, night: float) -> float:
	return _k[i] * beat * s.much * (lerpf(0.9, 5.2, night) if s.fire else 3.4 * smoothstep(0.08, 0.5, night))

func _choose(eye: Vector3) -> void:
	var L := all.values()
	for s: Source in L:
		s.far = eye.distance_to(s.at) * (0.8 if s.fire else 1.0)
		s.remove_meta("in")
	L.sort_custom(func(a: Source, b: Source) -> bool: return a.far < b.far)
	for s: Source in L.slice(0, _real.size()): s.set_meta("in", true)
	for s: Source in L.slice(0, _real.size()):
		if s in _of: continue
		var i := _of.find(null)
		if i >= 0: _of[i] = s

## The nearest fire within `most` metres, or null: for the sound, or for warmth.
static func fire_near(at: Vector3, most := 14.0) -> Variant:
	var best: Variant = null
	for s: Source in all.values():
		if s.fire and s.at.distance_to(at) < most:
			most = s.at.distance_to(at)
			best = s.at
	return best
