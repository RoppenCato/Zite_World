class_name Brews
extends Node3D
## Firefly Syrup: he shines, and fireflies come after him. What the other elixirs do to his body is a number on their aura, read wherever it counts and never kept anywhere else, so that a save, a death or
## the end of it need no word of their own: Unit.times("size") (Hero.build, View), "falls" (Hero._stand), "seen" (how far off a mob sees him). Their rows: data/goods.json, elixir_*; tried by the test `brews`. Owner: Neil.

const MANY := 16
static var STRONG := 4.5         ## how bright it is on the ground
const HIS := 1 << 18           ## while he shines he, his gear and his mount lie on this layer alone: his light is for the ground, and he has a lamp of his own, a tenth of it
const SECS := 1.2              ## so long until they are all there, and until they are gone

static var it: Brews
static var on := 0.0           ## 0 to 1: how much of it there is
static var _t := 0.0

var lamp: OmniLight3D          ## on the ground and the wood round him
var his: OmniLight3D           ## on himself
var _on_him := false
var _look := 0.0
var swarm: MultiMeshInstance3D
var _p: PackedVector3Array
var _v: PackedVector3Array

static func start(main: Node3D) -> void:
	it = Brews.new()
	main.add_child(it)
	it.top_level = true
	on = 0.0
	it._made()

func _made() -> void:
	lamp = _lamp(Color("ffbe5c"), 14.0, 0.8, 0xFFFFF & ~HIS)
	his = _lamp(Color("ffd890"), 5.0, 1.0, HIS)
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/firefly.gdshader")
	q.material = m
	swarm = MultiMeshInstance3D.new()
	swarm.multimesh = MultiMesh.new()
	swarm.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	swarm.multimesh.use_custom_data = true
	swarm.multimesh.mesh = q
	swarm.multimesh.instance_count = MANY
	swarm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	swarm.custom_aabb = AABB(Vector3(-60, -60, -60), Vector3(120, 120, 120))
	add_child(swarm)
	visible = false

func _lamp(c: Color, r: float, falls: float, whom: int) -> OmniLight3D:
	var o := OmniLight3D.new()
	o.light_color = c
	o.omni_range = r
	o.omni_attenuation = falls
	o.light_specular = 0.15
	o.light_cull_mask = whom
	add_child(o)
	return o

## Everything he is and wears and rides goes to his own layer, or back.
func _himself(h: Hero, on_: bool) -> void:
	_on_him = on_
	for root: Node in [h.fig, h.mount]:
		if root == null or not is_instance_valid(root): continue
		for m: VisualInstance3D in root.find_children("*", "VisualInstance3D", true, false):
			if not m is Light3D: m.layers = m.layers & ~1 | HIS if on_ else m.layers & ~HIS | 1

static func tick(dt: float) -> void:
	if it == null or not is_instance_valid(it): return
	var h := Hero.it
	on = move_toward(on, 1.0 if Combat.hero.is_("light") and h != null and h.gone < 0.5 else 0.0, dt / SECS)
	if on <= 0.0:
		it.visible = false
		it._p.clear()
		if it._on_him and h: it._himself(h, false)
		return
	_t += dt
	it._fly(dt, h)

## Each has a place of its own about him that wanders; it flies there as well as it can, so that a string of them comes after him when he runs.
func _fly(dt: float, h: Hero) -> void:
	visible = true
	global_position = h.at
	_look -= dt
	if _look <= 0.0 or not _on_him:      # he may have put on something else
		_look = 0.5
		_himself(h, true)
	var beats := on * (1.0 + 0.06 * sin(_t * 2.3) + 0.04 * sin(_t * 5.1))
	lamp.position = Vector3(0, 2.6, 0)
	lamp.light_energy = beats * STRONG
	his.position = Vector3(sin(Main.it.view.yaw + PI) * 1.2, 1.9 * h.grown, cos(Main.it.view.yaw + PI) * 1.2)      # on the side of the eye
	his.light_energy = beats * STRONG * 0.13
	if _p.is_empty():
		_p.resize(MANY)
		_v.resize(MANY)
		for i in MANY:
			_p[i] = h.at + Vector3(0, h.grown, 0)
			_v[i] = Vector3.ZERO
	for i in MANY:
		var a := i * 2.399 + _t * (0.5 + 0.35 * fmod(i * 0.618, 1.0)) * (1.0 if i % 3 else -1.0)
		var r := (0.55 + 0.9 * fmod(i * 0.377, 1.0)) * lerpf(1.0, h.grown, 0.6)
		var to := h.at + Vector3(cos(a) * r, (0.35 + 1.65 * fmod(i * 0.723, 1.0)) * h.grown + 0.22 * sin(_t * 1.7 + i * 1.9), sin(a) * r)
		if _p[i].distance_squared_to(to) > 400.0: _p[i] = to      # set down elsewhere
		var k := 9.0 + 14.0 * fmod(i * 0.531, 1.0)
		_v[i] += ((to - _p[i]) * k - _v[i] * 2.0 * sqrt(k) * 0.62) * minf(dt, 0.05)
		_p[i] += _v[i] * minf(dt, 0.05)
		var s := 0.40 * smoothstep(float(i) / MANY * 0.6, float(i) / MANY * 0.6 + 0.4, on)
		swarm.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * s), _p[i] - h.at))
		swarm.multimesh.set_instance_custom_data(i, Color(0.45 + 0.55 * pow(0.5 + 0.5 * sin(_t * (1.6 + 0.13 * i) + i * 2.1), 1.5), fmod(i * 0.618, 1.0), 0, 0))
