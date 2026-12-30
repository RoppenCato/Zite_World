extends Bot
## Photographs trees, houses and castles one by one, on nothing, in a light from the upper left: what the painted maps are drawn with (tools/worldgen/maps.py). Nothing of the game is changed.
## `python tools/worldgen/stamps.py`, then `T=900 MOST=880 sh tools/play.sh stamps "$(pwd -W)/tools/worldgen/out/stamps"`: reads list.json there, writes <n>.png and shot.json (pixels a metre, where its foot is). Owner: Ross.

const PX := 1000
const LIGHT := "shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled;
varying vec4 vC; varying float vY; instance uniform float tall = 10.;
void vertex(){ vC=COLOR; vY=(MODEL_MATRIX*vec4(VERTEX,1.)).y/tall; }
float steps(float l){ float w=l*.5+.5; return smoothstep(.42,.54,w)*.5+smoothstep(.66,.78,w)*.5; }
void fragment(){
  vec3 n=normalize(NORMAL); float own=1.-vC.a, key=steps(dot(n,normalize(vec3(-.62,.62,.48)))), low=smoothstep(-.05,.75,vY);
  vec3 warm=vec3(1.20,1.08,.86)*key, sky=mix(vec3(.34,.27,.52),vec3(.42,.46,.66),clamp(n.y*.5+.5,0.,1.));
  ALBEDO=vC.rgb*(1.-own)*(warm+sky)*mix(.72,1.08,low)+vC.rgb*own*1.7;
}"

func play() -> void:
	Ui.close()
	Save.began = true
	Camps.on = false
	var L: Array = JSON.parse_string(FileAccess.get_file_as_string(out.path_join("list.json")))
	want(L.size() > 0, "there is a list: %d" % L.size())
	var v := SubViewport.new()
	v.size = Vector2i(PX, PX)
	v.own_world_3d = true
	v.transparent_bg = true
	v.msaa_3d = Viewport.MSAA_8X
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	cam.environment = e
	cam.compositor = Compositor.new()
	v.add_child(cam)
	add_child(v)
	var stuff := ShaderMaterial.new()
	stuff.shader = Shader.new()
	stuff.shader.code = LIGHT
	var told := {}
	var n := 0
	for q: Dictionary in L:
		var stand := Node3D.new()
		v.add_child(stand)
		v.size = Vector2i.ONE * int(q.get("px", PX))
		var box := AABB()
		var first := true
		var all: Array[MeshInstance3D] = []
		for t: Dictionary in q.things:
			var s := float(t.get("s", 1.0))
			var b := Basis(Vector3.UP, float(t.get("yaw", 0.0))) * Basis.from_scale(Vector3(s * float(t.get("sx", 1.0)), s, s))
			var at := Transform3D(b, Vector3(t.get("x", 0.0), t.get("y", 0.0), t.get("z", 0.0)))
			for g: Array in Places._mesh(t.m, true):
				var o := MeshInstance3D.new()
				o.mesh = g[0]
				o.transform = at * (g[1] as Transform3D)
				o.material_override = stuff
				stand.add_child(o)
				all.append(o)
				var a := o.transform * o.mesh.get_aabb()
				box = a if first else box.merge(a)
				first = false
		if q.has("ground"):
			var o := MeshInstance3D.new()
			o.mesh = _ground(float(q.ground), float(q.low))
			o.material_override = stuff
			stand.add_child(o)
			all.append(o)
		if all.is_empty():
			say("nothing to be seen of %s" % q.key)
			stand.free()
			continue
		for o in all: o.set_instance_shader_parameter("tall", maxf(1.0, box.end.y))
		cam.transform = Transform3D(Basis(Vector3.RIGHT, -deg_to_rad(float(q.get("pitch", 34.0)))), Vector3.ZERO)
		var lo := Vector2(INF, INF)
		var hi := -lo
		for i in 8:
			var p := cam.transform.basis.inverse() * box.get_endpoint(i)
			lo = lo.min(Vector2(p.x, p.y))
			hi = hi.max(Vector2(p.x, p.y))
		cam.size = maxf(hi.x - lo.x, hi.y - lo.y) * 1.04
		cam.position = cam.transform.basis * Vector3((lo.x + hi.x) * 0.5, (lo.y + hi.y) * 0.5, 400.0)
		cam.far = 900.0
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var im := v.get_texture().get_image()
		var r := im.get_used_rect()
		if want(r.size.x > 8 and r.size.y > 8, "%s is seen" % q.key):
			var px := float(v.size.x)
			var m := px / cam.size
			im.get_region(r).save_png(out.path_join("%d.png" % n))
			told[q.key] = {"n": n, "m": snappedf(m, 0.001), "foot": [snappedf(px * 0.5 - (lo.x + hi.x) * 0.5 * m - r.position.x, 0.1), snappedf(px * 0.5 + (lo.y + hi.y) * 0.5 * m - r.position.y, 0.1)]}
			n += 1
		stand.free()
	var f := FileAccess.open(out.path_join("shot.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(told))
	f.close()
	say("%d of %d are photographed" % [n, L.size()])

## The land itself round 0, 0, in its painted colours, as far as it stands out of the lake, at most r.
func _ground(r: float, low: float) -> Mesh:
	var tint := Image.load_from_file(ProjectSettings.globalize_path("res://world/land/tint.png"))
	var t := SurfaceTool.new()
	t.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 540
	var shore: Array[float] = []
	for i in n:
		var q := r - 24.0
		while q < r and World.height(sin(TAU * i / n) * q, cos(TAU * i / n) * q) > low - 0.8: q += 0.5
		shore.append(q)
	var corner := func(i: int, k: int) -> void:
		var q := shore[i % n] * k / 100.0
		var x := sin(TAU * i / n) * q
		var z := cos(TAU * i / n) * q
		var c := tint.get_pixel(roundi((x + 1536) / 2.0), roundi((z + 1536) / 2.0)).srgb_to_linear()
		c.a = 1.0
		t.set_color(c)
		t.add_vertex(Vector3(x, World.height(x, z) - low, z))
	for k in 100:
		for i in n:
			for p: Array in [[0, 0], [0, 1], [1, 1], [0, 0], [1, 1], [1, 0]]: corner.call(i + p[0], k + p[1])
	t.generate_normals()
	return t.commit()
