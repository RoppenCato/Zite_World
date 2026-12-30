class_name LairEdge
extends MeshInstance3D
## How far a boss lets himself be led: a thin broken line on the ground round his lair while he fights, hardly seen from far, plain when one comes near it. No light, no shape of danger: it only says "to here". Owner: Curt.

const FAR := 0.10            ## how much of it is seen from anywhere,
const NEAR := 0.55           ## and at one's feet
const SEES := 16.0           ## metres
const CODE := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform vec3 him;
uniform float k = 0.0;
uniform vec3 hue : source_color = vec3(1.0, 0.82, 0.42);
uniform float far_ = 0.1;
uniform float near_ = 0.75;
uniform float sees = 16.0;
varying vec3 p;
void vertex() { p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float d = distance(p.xz, him.xz);
	float side = smoothstep(0.0, 0.35, UV.y) * smoothstep(1.0, 0.65, UV.y);
	ALBEDO = hue;
	ALPHA = k * side * mix(far_, near_, smoothstep(sees, 3.0, d));
}
"""
static var _shader: Shader

var _k := 0.0
var _ends := false

## Lays it round `at`, r metres out, on the ground as it lies there.
static func lay(at_: Vector3, r: float) -> LairEdge:
	var e := LairEdge.new()
	if _shader == null:
		_shader = Shader.new()
		_shader.code = CODE
	var m := ShaderMaterial.new()
	m.shader = _shader
	for q: Array in [["far_", FAR], ["near_", NEAR], ["sees", SEES]]: m.set_shader_parameter(q[0], q[1])
	m.render_priority = 1
	var S := SurfaceTool.new()
	S.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := roundi(TAU * r / 2.2)      # one dash every so many metres
	var bits := 3
	for i in n:
		var rows: Array = []
		for j in bits + 1:
			var a := (i + 0.62 * j / bits) * TAU / n
			var two: Array[Vector3] = []
			for w: float in [-0.21, 0.21]:
				var x := at_.x + sin(a) * (r + w)
				var z := at_.z + cos(a) * (r + w)
				two.append(Vector3(x - at_.x, maxf(World.height(x, z), World.water(x, z)) + 0.14 - at_.y, z - at_.z))
			rows.append(two)
		for j in bits:
			for c: Array in [[j, 0], [j + 1, 0], [j + 1, 1], [j, 0], [j + 1, 1], [j, 1]]:
				S.set_uv(Vector2(float(c[0]) / bits, float(c[1])))
				S.add_vertex(rows[c[0]][c[1]])
	e.mesh = S.commit()
	e.material_override = m
	e.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	Mobs.it.add_child(e)
	e.global_position = at_
	return e

func tick(dt: float, him: Vector3) -> void:
	_k = move_toward(_k, 0.0 if _ends else 1.0, dt * 1.2)
	(material_override as ShaderMaterial).set_shader_parameter("k", _k)
	(material_override as ShaderMaterial).set_shader_parameter("him", him)
	if _ends and _k <= 0.0: queue_free()

## It fades and is gone.
func ends() -> void: _ends = true
