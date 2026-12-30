class_name Motes
extends Node3D
## What floats in the air (shaders/motes.gdshaderinc): pollen, petals, leaves, fireflies, snow, sand, embers, will-o'-the-wisps, spores, mist, rain and what the lands' own weathers bring, as each zone and the weather have it (data/moods.json, "air"; Moods and Weather give the amounts).
## And the shafts of light between trees (shaft.gdshader), where a wood is thick (Plants.thick) and the hour has them ("rays").

## Robin, 2026-12-30: "Theres too much pedals blowing, should be maybe half of it at most": 40 % of the petals he saw, about 60 % of what else floats; how small it stays on the picture, and that little of it flies before the hero, is in the shader.
## which form of the shader, how many on high, the box they fill, their colours where a zone says nothing else
const KINDS := {
	"pollen":    [0, 500, Vector3(26, 9, 26), "#fff0a8", "#fffbe0"],
	"petals":    [1, 680, Vector3(34, 12, 34), "#ff9ccc", "#ffe0ee"],
	"leaves":    [1, 90, Vector3(34, 12, 34), "#b8cc58", "#d8b04c"],
	"fireflies": [2, 260, Vector3(54, 4, 54), "#ffd860", "#d8ff78"],
	"snow":      [3, 3600, Vector3(26, 14, 26), "#ffffff", "#ffffff"],
	"snowfar":   [3, 6400, Vector3(78, 24, 78), "#ffffff", "#ffffff"],
	"sand":      [4, 850, Vector3(44, 4, 44), "#ffdc9c", "#f0bc78"],
	"embers":    [5, 200, Vector3(40, 14, 40), "#ff9440", "#ffc860"],
	"wisps":     [6, 34, Vector3(110, 4, 110), "#8cffd0", "#a8c8ff"],
	"spores":    [7, 260, Vector3(38, 10, 38), "#6cf0ff", "#c08cff"],
	"mist":      [8, 90, Vector3(130, 4, 130), "#ffffff", "#ffffff"],
	"rain":      [9, 4600, Vector3(26, 16, 26), "#ffffff", "#ffffff"],
	"rainfar":   [18, 620, Vector3(96, 1, 96), "#ffffff", "#ffffff"],
	"splash":    [10, 1500, Vector3(24, 1, 24), "#ffffff", "#ffffff"],
	# the lands' own weathers
	"petalwind": [11, 1650, Vector3(46, 9, 46), "#ff5ca8", "#ff9cc8"],
	"petalfar":  [11, 1650, Vector3(150, 20, 150), "#ff5ca8", "#ff9cc8"],
	"starfall":  [12, 1100, Vector3(64, 24, 64), "#cfe0ff", "#e4c4ff"],
	"starland":  [13, 1100, Vector3(64, 24, 64), "#cfe0ff", "#e4c4ff"],
	"starfar":   [12, 900, Vector3(560, 170, 560), "#cfe0ff", "#e4c4ff"],
	"sporelight":[14, 700, Vector3(70, 13, 70), "#5cf0ff", "#c88cff"],
	"diamonds":  [15, 3000, Vector3(40, 13, 40), "#ffffff", "#ffffff"],
	"crownlight":[16, 180, Vector3(640, 1, 640), "#ffdf9c", "#ffeec4"],
	"cloudsea":  [17, 330, Vector3(760, 1, 760), "#ffffff", "#ffffff"]}
## a kind that goes with another's strength
const WITH := {"snowfar": "snow", "splash": "rain", "rainfar": "rain", "petalfar": "petalwind", "starland": "starfall", "starfar": "starfall"}
## how much of a star's fall it goes in a second (its box is as high as it falls)
const FALLS := {"starfall": 0.05, "starland": 0.05, "starfar": 0.030}
## a zone's own colours for a kind
const OWN := {
	"moonwhisper": {"fireflies": ["#7cfff0", "#ff9cf0"], "wisps": ["#9c8cff", "#6cf0ff"]},
	"mistveil": {"fireflies": ["#c8ff6c", "#f0ff9c"], "wisps": ["#8cffb0", "#d8ff9c"]},
	"evernight": {"embers": ["#ff6cf0", "#a06cff"], "wisps": ["#7cc0ff", "#d88cff"], "spores": ["#d07cff", "#6cc8ff"]},
	"stormcoast": {"leaves": ["#8cc47c", "#d8e0a0"]}}
const SHAFTS := 170
const PILLARS := 26

var _of := {}
var _shafts: MultiMeshInstance3D
var _ray: ShaderMaterial
var _heat: MeshInstance3D            ## the wall of trembling air over the desert (shimmer.gdshader)
var _pillars: MultiMeshInstance3D    ## the lamps' light in the ice dust, by night (pillar.gdshader)
var _look := 0.0
var _at := Vector3.INF
var _hues := {}

func start() -> void:
	var share: float = [0.4, 0.7, 1.0][World.level()]
	for k: String in KINDS:
		var q: Array = KINDS[k]
		var o := MeshInstance3D.new()
		o.mesh = _mesh(int(q[1] * share), hash("starfall" if k == "starland" else k))      # each ring belongs to its star
		var m := Shade.file("res://shaders/%s.gdshader" % ("motes_soft" if q[0] in [8, 16, 17] else "motes"))
		m.set_shader_parameter("kind", float(q[0]))
		m.set_shader_parameter("box", q[2])
		if k == "petals": m.set_shader_parameter("trees", 1.0)
		if FALLS.has(k): m.set_shader_parameter("drop", FALLS[k])
		m.render_priority = 20 + int(q[0])
		o.material_override = m
		o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		o.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
		o.visible = false
		add_child(o)
		_of[k] = o
	for z: String in Data.table("moods").zones:
		var f: Array = Data.table("moods").zones[z].get("flowers", ["#ffffff", "#ffffff"])
		_hues[z] = {"petals": [f[0], f[1]]}
		_hues[z].merge(OWN.get(z, {}), true)
	_ray = Shade.file("res://shaders/shaft.gdshader")
	_ray.render_priority = 18
	_shafts = MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = QuadMesh.new()
	mm.instance_count = SHAFTS
	mm.visible_instance_count = 0
	_shafts.multimesh = mm
	_shafts.material_override = _ray
	_shafts.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_shafts.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	add_child(_shafts)
	_pillars = MultiMeshInstance3D.new()
	var pm := MultiMesh.new()
	pm.transform_format = MultiMesh.TRANSFORM_3D
	pm.use_custom_data = true
	pm.mesh = QuadMesh.new()
	pm.instance_count = PILLARS
	pm.visible_instance_count = 0
	_pillars.multimesh = pm
	_pillars.material_override = Shade.file("res://shaders/pillar.gdshader")
	(_pillars.material_override as ShaderMaterial).render_priority = 19
	_pillars.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_pillars.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	_pillars.visible = false
	add_child(_pillars)
	_heat = MeshInstance3D.new()
	_heat.mesh = Heaven.band(48)
	_heat.material_override = Shade.file("res://shaders/shimmer.gdshader")
	(_heat.material_override as ShaderMaterial).render_priority = -100      # before the water and all that floats, which it could not show
	_heat.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_heat.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	_heat.visible = false
	add_child(_heat)

static func _mesh(n: int, dice: int) -> ArrayMesh:
	var R := RandomNumberGenerator.new()
	R.seed = dice
	var at := PackedVector3Array()
	var uv := PackedVector2Array()
	var cu := PackedFloat32Array()
	var ix := PackedInt32Array()
	at.resize(n * 4)
	for i in n:
		var own := [R.randf(), R.randf(), R.randf(), (i + 0.5) / n]
		for c in 4:
			uv.append(Vector2(c % 2, c / 2))
			cu.append_array(own)
		ix.append_array([i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 1, i * 4 + 3, i * 4 + 2])
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = at
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_CUSTOM0] = cu
	a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return m

func tick(dt: float, eye: Vector3) -> void:
	var M: Dictionary = Sky3.now.get("M", {})
	if M.is_empty(): return
	var air: Dictionary = M.air
	var under := eye.y < Land.height(eye.x, eye.z) - 1.0
	for k: String in KINDS:
		var a := float(air.get(WITH.get(k, k), 0.0))
		var o: MeshInstance3D = _of[k]
		o.visible = a > 0.012 and not under
		if not o.visible: continue
		var m: ShaderMaterial = o.material_override
		m.set_shader_parameter("much", minf(a, 1.0))
		var c := [Vector3.ZERO, Vector3.ZERO]
		var sum := 0.0
		for z: String in Sky3.now.share:
			var w: float = Sky3.now.share[z]
			var h: Array = _hues.get(z, {}).get(k, [KINDS[k][3], KINDS[k][4]])
			for i in 2:
				var q := Color(h[i]).srgb_to_linear()
				c[i] += Vector3(q.r, q.g, q.b) * w
			sum += w
		m.set_shader_parameter("hue", c[0] / maxf(sum, 0.01))
		m.set_shader_parameter("hue2", c[1] / maxf(sum, 0.01))
	var heat: float = Sky3.now.get("heat", 0.0) * (1.0 - 0.8 * float(Sky3.now.night))
	_heat.visible = heat > 0.02 and World.level() > 0 and not under
	(_heat.material_override as ShaderMaterial).set_shader_parameter("much", heat)
	var ice: float = Sky3.now.get("diamonds", 0.0) * smoothstep(0.35, 0.9, float(Sky3.now.night) + 0.35 * float(Sky3.now.dusk))
	_pillars.visible = ice > 0.02 and not under
	(_pillars.material_override as ShaderMaterial).set_shader_parameter("much", ice)
	_look -= dt
	if _pillars.visible and _look <= 0.0:
		_look = 1.0
		_stand(eye)
	var S: Vector3 = Sky3.now.sun
	_shafts.visible = M.rays > 0.02
	_ray.set_shader_parameter("much", M.rays)
	_ray.set_shader_parameter("hue", (S * 0.075 + (M.glow as Vector3) * 0.05))
	if eye.distance_squared_to(_at) > 25.0:
		_at = eye
		_lay(eye)

## A pillar over each of the nearest lamps.
func _stand(eye: Vector3) -> void:
	var l := []
	for s: Lamps.Source in Lamps.all.values():
		var d := s.at.distance_squared_to(eye)
		if d < 22000.0 and s.much > 0.3: l.append([d, s])
	l.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	l.resize(mini(l.size(), PILLARS))
	var mm := _pillars.multimesh
	for i in l.size():
		var s: Lamps.Source = l[i][1]
		var c := s.colour.srgb_to_linear()
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, s.at))
		mm.set_instance_custom_data(i, Color(c.r, c.g, c.b, absf(sin(s.at.x * 12.9 + s.at.z * 7.7))))
	mm.visible_instance_count = l.size()

## Shafts stand on a net of places that is always the same, so none jumps when he walks.
func _lay(eye: Vector3) -> void:
	var mm := _shafts.multimesh
	var n := 0
	const G := 9.0
	var ci := floori(eye.x / G)
	var cj := floori(eye.z / G)
	for j in range(cj - 7, cj + 8):
		for i in range(ci - 7, ci + 8):
			if n >= SHAFTS: break
			var h := hash(Vector2i(i, j))
			var x := (i + 0.15 + 0.7 * ((h & 1023) / 1023.0)) * G
			var z := (j + 0.15 + 0.7 * (((h >> 10) & 1023) / 1023.0)) * G
			if (h >> 20) % 100 > 74: continue
			var t := Plants.thick(x, z)
			if t < 0.18: continue
			var own := ((h >> 5) & 511) / 511.0
			mm.set_instance_transform(n, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * minf(1.0, t * 1.4)), Vector3(x, Land.height(x, z), z)))
			mm.set_instance_custom_data(n, Color(lerpf(1.4, 4.5, own * own), lerpf(13.0, 22.0, 1.0 - own), own, 0))
			n += 1
	mm.visible_instance_count = n
