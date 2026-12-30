class_name Glow
extends RefCounted
## The light of waystones, finds and travelling, and plain shapes turned on a lathe for what has no model yet. Owner: Dale. All of it adds light and casts none, so it costs next to nothing.
##   Glow.shaft(colour, high, wide)            a soft standing light, open above
##   Glow.motes(colour, wide, high, many)      small sparks that rise and turn, always towards the eye
##   Glow.ring(colour, wide)                   a ring on the ground
##   Glow.orb(colour, wide, before)            a soft round light, drawn so many metres nearer to the eye than it is: it shines through what it is in. Whoever stands beside it sees none of it, or it would lie over his whole glass
##   Glow.much(node, 0.4)                      how strong such a one is
##   Glow.lathe([[r, y, colour, shines], ...], sides)      a shape turned round y; shines 0 to 1

const SHAFT := "shader_type spatial; render_mode blend_add, unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
instance uniform vec4 hue : source_color = vec4(1.); instance uniform float much = 1.;
varying float up;
void vertex(){ up=UV.y; }
void fragment(){ float f=abs(dot(normalize(NORMAL),VIEW)); float a=smoothstep(.0,.9,f)*pow(max(0., 1. - up), 1.7)*(.82+.18*sin(TIME*2.1+up*9.)); ALBEDO=hue.rgb*a*much; }"
const MOTES := "shader_type spatial; render_mode blend_add, unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
instance uniform vec4 hue : source_color = vec4(1.); instance uniform float much = 1.; uniform float high = 1.2;
varying float lit_;
void vertex(){ float n=UV2.x, t=fract(TIME*(.16+.13*UV2.y)+n); vec3 p=VERTEX; float a=n*39.+TIME*(.4+UV2.y); p.x+=sin(a)*.10; p.z+=cos(a)*.10; p.y+=t*high; lit_=sin(t*3.1416)*(.6+.4*sin(TIME*7.+n*50.)); vec4 q=MODELVIEW_MATRIX*vec4(p,1.); q.xy+=(UV-.5)*(.05+.06*UV2.y); POSITION=PROJECTION_MATRIX*q; }
void fragment(){ float d=length(UV-.5)*2.; ALBEDO=hue.rgb*(pow(max(0.,1.-d),2.)*2.2+smoothstep(.35,.0,d))*lit_*much; }"
const RING := "shader_type spatial; render_mode blend_add, unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
instance uniform vec4 hue : source_color = vec4(1.); instance uniform float much = 1.;
void fragment(){ vec2 p=(UV-.5)*2.; float r=length(p), a=atan(p.y,p.x); float w=smoothstep(.10,.0,abs(r-.86))+.55*smoothstep(.05,.0,abs(r-.66))*step(.0,sin(a*8.+TIME*.7))+.28*smoothstep(.86,.2,r)*smoothstep(1.,.8,r); ALBEDO=hue.rgb*w*(.75+.25*sin(TIME*1.6))*much; }"
const ORB := "shader_type spatial; render_mode blend_add, unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
instance uniform vec4 hue : source_color = vec4(1.); instance uniform float much = 1.; uniform float high = 1.;
varying float far;
void vertex(){ vec3 c=MODEL_MATRIX[3].xyz; float d=distance(CAMERA_POSITION_WORLD,c); far=smoothstep(high+3.,high+9.,d); c+=normalize(CAMERA_POSITION_WORLD-c)*min(high,d*.4); POSITION=PROJECTION_MATRIX*(VIEW_MATRIX*vec4(c,1.)+vec4(VERTEX.xy,0.,0.)); }
void fragment(){ float d=length(UV-.5)*2.; float a=max(0.,1.-d); ALBEDO=hue.rgb*(a*a*.75+pow(a,6.)*.8)*(.88+.12*sin(TIME*1.9))*much*far; }"

static var _mats := {}
static func _mat(code: String, high := 0.0) -> ShaderMaterial:
	var k := str(hash(code)) + str(high)
	if not _mats.has(k):
		var m := ShaderMaterial.new()
		var s := Shader.new()
		s.code = code
		m.shader = s
		if high > 0.0: m.set_shader_parameter("high", high)
		_mats[k] = m
	return _mats[k]

static func _one(mesh: Mesh, mat: Material, c: Color) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.set_instance_shader_parameter("hue", c)
	return m

static func much(n: Node3D, k: float) -> void:
	if n is MeshInstance3D: n.set_instance_shader_parameter("much", k)
	n.visible = k > 0.004

static var _shapes := {}
static func shaft(c: Color, high := 2.0, wide := 0.35) -> MeshInstance3D:
	if not _shapes.has("shaft"):
		var t := SurfaceTool.new()
		t.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in 24:
			var a := TAU * i / 24.0
			var b := TAU * (i + 1) / 24.0
			for q: Array in [[a, 0.0], [b, 0.0], [b, 1.0], [a, 0.0], [b, 1.0], [a, 1.0]]:
				t.set_normal(Vector3(sin(q[0]), 0, cos(q[0])))
				t.set_uv(Vector2(0, q[1]))
				t.add_vertex(Vector3(sin(q[0]), q[1], cos(q[0])))
		_shapes.shaft = t.commit()
	var m := _one(_shapes.shaft, _mat(SHAFT), c)
	m.scale = Vector3(wide, high, wide)
	return m

static func orb(c: Color, wide := 1.0, before := 1.0) -> MeshInstance3D:
	var k := "orb%.1f" % wide
	if not _shapes.has(k):
		var q := QuadMesh.new()
		q.size = Vector2.ONE * wide * 2.0
		_shapes[k] = q
	var m := _one(_shapes[k], _mat(ORB, before), c)
	m.extra_cull_margin = wide + before
	return m

static func motes(c: Color, wide := 0.4, high := 1.2, many := 10) -> MeshInstance3D:
	var k := "motes%.1f_%d" % [wide, many]
	if not _shapes.has(k):
		var t := SurfaceTool.new()
		t.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in many:
			var a := i * 2.399
			var p := Vector3(sin(a), 0, cos(a)) * wide * sqrt((i + 0.5) / many)
			for u: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
				t.set_uv(u)
				t.set_uv2(Vector2(fmod(i * 0.618, 1.0), fmod(i * 0.377, 1.0)))
				t.add_vertex(p)
		_shapes[k] = t.commit()
	var m := _one(_shapes[k], _mat(MOTES, high), c)
	m.custom_aabb = AABB(Vector3(-wide - 0.2, 0, -wide - 0.2), Vector3(wide * 2 + 0.4, high + 0.3, wide * 2 + 0.4))
	return m

static func ring(c: Color, wide := 1.5) -> MeshInstance3D:
	if not _shapes.has("ring"):
		var p := PlaneMesh.new()
		p.size = Vector2(2, 2)
		_shapes.ring = p
	var m := _one(_shapes.ring, _mat(RING), c)
	m.scale = Vector3(wide, 1, wide)
	return m

static func lathe(line: Array, sides := 8, flat := true) -> ArrayMesh:
	var t := SurfaceTool.new()
	t.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in line.size() - 1:
		var A: Array = line[i]
		var B: Array = line[i + 1]
		for j in sides:
			var a := TAU * j / sides
			var b := TAU * (j + 1) / sides
			for q: Array in [[A, a], [B, b], [A, b], [A, a], [B, a], [B, b]]:
				var c: Color = (Color(q[0][2]) as Color).srgb_to_linear()
				c.a = 1.0 - float(q[0][3] if q[0].size() > 3 else 0.0)
				t.set_color(c)
				t.set_smooth_group(-1 if flat else 0)
				t.add_vertex(Vector3(sin(q[1]) * float(q[0][0]), q[0][1], cos(q[1]) * float(q[0][0])))
	t.generate_normals()
	return t.commit()

## A shape of the lathe's, drawn in the world's light.
static func turned(line: Array, sides := 8, flat := true, kind := "thing") -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = lathe(line, sides, flat)
	m.material_override = Look.mat(kind)
	return m
