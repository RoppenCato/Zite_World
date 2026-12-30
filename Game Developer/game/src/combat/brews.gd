class_name Brews
extends Node3D
## Firefly Syrup: he shines, and fireflies come after him. What the other elixirs do to his body is a number on their aura, read wherever it counts and never kept anywhere else, so that a save, a death or
## the end of it need no word of their own: Unit.times("size") (Hero.build, View), "falls" (Hero._stand), "seen" (how far off a mob sees him). Their rows: data/goods.json, elixir_*; tried by the test `brews`. Owner: Neil.

const MANY := 16
const SECS := 1.2              ## so long until they are all there, and until they are gone

static var it: Brews
static var on := 0.0           ## 0 to 1: how much of it there is
static var _t := 0.0

var lamp: OmniLight3D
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
	lamp = OmniLight3D.new()
	lamp.light_color = Color("ffdc8a")
	lamp.omni_range = 11.0
	lamp.omni_attenuation = 1.3
	lamp.light_specular = 0.2
	add_child(lamp)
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

static func tick(dt: float) -> void:
	if it == null or not is_instance_valid(it): return
	var h := Hero.it
	on = move_toward(on, 1.0 if Combat.hero.is_("light") and h != null and h.gone < 0.5 else 0.0, dt / SECS)
	if on <= 0.0:
		it.visible = false
		it._p.clear()
		return
	_t += dt
	it._fly(dt, h)

## Each has a place of its own about him that wanders; it flies there as well as it can, so that a string of them comes after him when he runs.
func _fly(dt: float, h: Hero) -> void:
	visible = true
	global_position = h.at
	lamp.position = Vector3(sin(Main.it.view.yaw + PI) * 0.9, 1.75 * h.grown, cos(Main.it.view.yaw + PI) * 0.9)      # on the side of the eye: he is seen to shine himself
	lamp.light_energy = on * (1.5 + 0.12 * sin(_t * 2.3) + 0.08 * sin(_t * 5.1))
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
		var s := 0.30 * smoothstep(float(i) / MANY * 0.6, float(i) / MANY * 0.6 + 0.4, on)
		swarm.multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * s), _p[i] - h.at))
		swarm.multimesh.set_instance_custom_data(i, Color(0.45 + 0.55 * pow(0.5 + 0.5 * sin(_t * (1.6 + 0.13 * i) + i * 2.1), 1.5), fmod(i * 0.618, 1.0), 0, 0))
