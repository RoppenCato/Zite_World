class_name LairEdge
extends MeshInstance3D
## How far a boss lets himself be led: a thin broken line on the ground round his lair while he fights, hardly seen from far, plain when one comes near it. No light, no shape of danger: it only says "to here". Owner: Curt.

const FAR := 0.18            ## how much of it is seen from anywhere,
const NEAR := 0.80           ## and at one's feet
const SEES := 16.0           ## metres
const HALF := 0.22           ## half as broad, metres
const CODE := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_front, depth_draw_never, depth_test_disabled, shadows_disabled, fog_disabled;
/* Each dash is a low box; what is drawn is where the ground and its grass stand in it, as the red shapes are laid (shaders/fx/cast.gdshaderinc). */
global uniform sampler2D fxH : filter_linear, repeat_disable;
global uniform vec4 fxHB;
uniform sampler2D deep : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec3 him;
uniform vec3 mid;
uniform float r = 40.0;
uniform float half_ = 0.2;
uniform float arc = 0.02;                // half of one dash, radians
uniform float k = 0.0;
uniform vec3 hue : source_color = vec3(1.0, 0.90, 0.60);
uniform float far_ = 0.1;
uniform float near_ = 0.6;
uniform float sees = 16.0;
varying flat float at_;
void vertex() { at_ = UV.x; }
void fragment() {
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, textureLod(deep, SCREEN_UV, 0.0).r, 1.0);
	vec3 p = (INV_VIEW_MATRIX * vec4(v.xyz / v.w, 1.0)).xyz;
	vec2 q = p.xz - mid.xz;
	float a = abs(mod(atan(q.x, q.y) - at_ + PI, TAU) - PI);
	float px = length(p - CAMERA_POSITION_WORLD) * 0.0011;
	float out_ = max(abs(length(q) - r) - half_, (a - arc) * r);      // metres outside the dash
	float core = smoothstep(px, -0.06 - px, out_);
	float side = max(core, 0.5 * smoothstep(0.17 + px, 0.0, out_));      // a dark seam round it, or it is lost on sand and snow
	float up = p.y - textureLod(fxH, (p.xz - fxHB.xy) * fxHB.zw, 0.0).r;
	side *= 1.0 - smoothstep(0.7, 1.2, up);      // on the grass, not up the trees and not over her
	if (side <= 0.0) discard;
	ALBEDO = mix(vec3(0.10, 0.05, 0.02), hue, core);
	ALPHA = k * side * mix(far_, near_, smoothstep(sees, 3.0, distance(p.xz, him.xz)));
}
"""
static var _shader: Shader

var _k := 0.0
var _ends := false

## Lays it round `at_`, r metres out, on the ground as it lies there.
static func lay(at_: Vector3, r: float) -> LairEdge:
	var e := LairEdge.new()
	if _shader == null:
		_shader = Shader.new()
		_shader.code = CODE
	var n := roundi(TAU * r / 2.2)      # one dash every so many metres
	var arc := 0.31 * TAU / n
	var m := ShaderMaterial.new()
	m.shader = _shader
	for q: Array in [["far_", FAR], ["near_", NEAR], ["sees", SEES], ["half_", HALF], ["arc", arc], ["r", r], ["mid", at_]]: m.set_shader_parameter(q[0], q[1])
	m.render_priority = 1
	var S := SurfaceTool.new()
	S.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in n:
		var a := i * TAU / n
		var c: Array[Vector3] = []      # the eight corners: along, across, up
		for j in 8:
			var b := a + (arc + 0.2 / r) * (1.0 if j & 1 else -1.0)
			var w := r + (HALF + 0.2 if j & 2 else -HALF - 0.2)
			var x := at_.x + sin(b) * w
			var z := at_.z + cos(b) * w
			c.append(Vector3(x, maxf(World.height(x, z), World.water(x, z)) + (1.3 if j & 4 else -0.4), z) - at_)
		var heart: Vector3 = (c[0] + c[7]) / 2.0
		for f: Array in [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]:
			for t: Array in [[0, 1, 2], [0, 2, 3]]:
				var v: Array[Vector3] = [c[f[t[0]]], c[f[t[1]]], c[f[t[2]]]]
				if (v[1] - v[0]).cross(v[2] - v[0]).dot(heart - v[0]) < 0.0: v.reverse()      # its outside is its front
				for w: Vector3 in v:
					S.set_uv(Vector2(a, 0.0))
					S.add_vertex(w)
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
