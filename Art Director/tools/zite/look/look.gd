extends SceneTree
## Takes pictures of any .glb, read from where it lies (nothing is imported): the painted colours, a day's sun with a shadow, the sky's light, a ground with a mark each half metre.
## Started by ../look.py, which writes the jobs and lays the pictures together. A job:
##   {glb, w, h, wear: [mesh names] or [], drop: [mesh names], over: another .glb whose clothes he can wear, dye: {mesh: colour}, hold: {"R": [another .glb, x, y, z, rx, ry, rz]}, night: 0..1, post: true (a grey man-high post beside it), shots: [{file, clip, t, yaw, pitch, high, mid, side, fov}]}
## yaw 0 looks at its face, 90 at its left side; high: metres the picture holds from top to bottom; mid: the height in its middle.

var vp := SubViewport.new()
var cam := Camera3D.new()
var sun := DirectionalLight3D.new()
var env := Environment.new()

func _initialize() -> void:
	go.call_deferred()

func go() -> void:
	var path := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("jobs="): path = a.substr(5)
	root.add_child(vp)
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_8X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	env.background_mode = Environment.BG_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)
	sun.shadow_enabled = true
	sun.shadow_opacity = 0.92
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	vp.add_child(sun)
	vp.add_child(cam)
	cam.make_current()
	_ground()
	for j: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(path)): await one(j)
	quit()

var ground: MeshInstance3D

func _ground() -> void:
	var m := MeshInstance3D.new()
	ground = m
	var p := PlaneMesh.new()
	p.size = Vector2(400, 400)
	m.mesh = p
	var s := Shader.new()
	s.code = """shader_type spatial; render_mode specular_disabled; varying vec3 w; uniform float night = 0.;
void vertex(){ w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; }
void fragment(){ vec2 f=abs(fract(w.xz*2.+.5)-.5)*.5, px=fwidth(w.xz); vec2 k=(1.-smoothstep(vec2(.004),vec2(.004)+px*1.2,f))*clamp(.012/max(px,vec2(.0001)),0.,1.); ALBEDO=mix(vec3(.16,.42,.10),vec3(.12,.34,.09),max(k.x,k.y)); ROUGHNESS=1.; }"""
	var q := ShaderMaterial.new()
	q.shader = s
	m.material_override = q
	vp.add_child(m)

## Close to the game's own light: warm sun that wraps softly round, violet shade, a rim of sky, and what shines by itself (the colour's alpha towards 0) glows.
const SHADE := """shader_type spatial; render_mode cull_disabled, specular_disabled; uniform vec4 dye : source_color = vec4(1.); uniform float rim = .22; varying vec3 vn;
void vertex(){ vn = (MODELVIEW_MATRIX * vec4(NORMAL, 0.)).xyz; }
void fragment(){ vec3 c = COLOR.rgb * dye.rgb; NORMAL = normalize(vn); float f = pow(1. - clamp(dot(NORMAL, VIEW), 0., 1.), 3.); ALBEDO = c; ROUGHNESS = 1.; EMISSION = c * (1. - COLOR.a) * 1.7 + rim * f * COLOR.a * (c * .7 + vec3(.10, .12, .20)); }
void light(){ float d = dot(NORMAL, LIGHT); float w = smoothstep(-.30, .95, d); DIFFUSE_LIGHT += w * mix(1., ATTENUATION, .9) * LIGHT_COLOR / PI * 1.12; }"""
var stuff: Shader
func paint(mi: MeshInstance3D) -> void:
	if not stuff:
		stuff = Shader.new()
		stuff.code = SHADE
	for i in mi.mesh.get_surface_count():
		var m := ShaderMaterial.new()
		m.shader = stuff
		mi.set_surface_override_material(i, m)

func load_glb(path: String) -> Node3D:
	var d := GLTFDocument.new()
	var st := GLTFState.new()
	if d.append_from_file(path, st) != OK:
		printerr("cannot read ", path)
		quit(1)
	var n: Node3D = d.generate_scene(st, 60)
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): paint(mi)
	return n

func one(j: Dictionary) -> void:
	vp.size = Vector2i(int(j.w), int(j.h))
	var night := float(j.get("night", 0.0))
	var clear: bool = j.get("clear", false)
	vp.transparent_bg = clear
	ground.visible = not clear and not j.get("air", false)
	env.background_mode = Environment.BG_CLEAR_COLOR if clear else Environment.BG_COLOR
	env.background_color = Color(0.52, 0.76, 0.98).lerp(Color(0.13, 0.12, 0.33), night)
	env.ambient_light_color = Color(0.66, 0.70, 1.0).lerp(Color(0.42, 0.45, 0.95), night)
	env.ambient_light_energy = float(j.get("ambient", lerpf(0.62, 0.34, night)))
	env.glow_enabled = not clear
	env.glow_hdr_threshold = 1.0
	env.glow_intensity = 0.55
	env.glow_bloom = 0.04
	sun.light_color = Color(1.0, 0.93, 0.78).lerp(Color(0.62, 0.72, 1.0), night)
	sun.light_energy = float(j.get("sun", lerpf(1.25, 0.45, night)))
	var n := load_glb(j.glb)
	vp.add_child(n)
	if j.get("over", "") != "": _over(n, load_glb(j.over))
	var wear: Array = j.get("wear", [])
	var drop: Array = j.get("drop", [])
	var box := AABB()
	var lods := {}
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var nm := String(mi.name)
		if (not nm in wear if wear.size() else nm.ends_with("_1") or nm.ends_with("_2") or nm.ends_with("_far")) or nm in drop:      # Godot writes `oak.1` as oak_1: the far shapes, which would stand in the near one
			mi.visible = nm.trim_suffix("_1") in j.get("far", [])
		if j.get("dye", {}).has(nm):
			for i in mi.mesh.get_surface_count(): (mi.get_surface_override_material(i) as ShaderMaterial).set_shader_parameter("dye", Color(j.dye[nm]))
		if mi.visible:
			var b := mi.global_transform * mi.get_aabb()
			box = b if box.size == Vector3.ZERO else box.merge(b)
	ground.position.y = box.position.y if j.get("lift", false) or box.position.y < -0.5 * box.size.y and n.find_children("*", "Skeleton3D", true, false).is_empty() else 0.0      # what is held or hangs has its nought in the hand or at the hook: the ground goes down to it
	for h: String in j.get("hold", {}): _hold(n, h, j.hold[h])
	if j.get("post", false): _post(n, box)
	var pl: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
	for s: Dictionary in j.shots:
		if pl and s.get("clip", "") != "":
			pl.play(s.clip)
			pl.seek(float(s.get("t", 0.0)), true)
			pl.pause()
		var high := float(s.get("high", 0.0))
		var wide := float(j.w) / float(j.h)
		var yaw := deg_to_rad(float(s.get("yaw", 0.0)))
		var pitch := deg_to_rad(float(s.get("pitch", 4.0)))
		if high <= 0.0: high = maxf(box.size.y * cos(pitch) + Vector2(box.size.x, box.size.z).length() * absf(sin(pitch)), (absf(cos(yaw)) * box.size.x + absf(sin(yaw)) * box.size.z) / wide) * 1.14
		var at := Vector3(box.get_center().x, float(s.get("mid", box.get_center().y)), box.get_center().z) if not s.get("root", false) else Vector3(0, float(s.get("mid", box.get_center().y)), 0)
		cam.fov = float(s.get("fov", 26.0))
		var far := high / (2.0 * tan(deg_to_rad(cam.fov) / 2.0))
		var way := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch))
		cam.position = at + way * far + Vector3(cos(yaw), 0, -sin(yaw)) * float(s.get("side", 0.0))
		cam.basis = Basis.looking_at(-way)
		cam.near = maxf(0.02, far * 0.05)
		cam.far = far + 300.0
		if ground.visible: cam.position.y = maxf(cam.position.y, ground.position.y + 0.03)
		sun.directional_shadow_max_distance = far + high * 2.0
		sun.basis = Basis.looking_at(-(Basis(Vector3.UP, yaw + deg_to_rad(-48.0)) * Vector3(0, sin(deg_to_rad(44.0)), cos(deg_to_rad(44.0)))))      # always from the upper left of the picture, a little behind the eye
		for k in 3: await process_frame
		await RenderingServer.frame_post_draw
		vp.get_texture().get_image().save_png(s.file)
	n.queue_free()
	print("LOOK ", j.glb.get_file(), " ", box.size)

## Clothes from another file on this one's bones: in Godot a mesh with a skin follows whatever skeleton it is hung under, once its binds go by the bones' names.
func _over(n: Node3D, other: Node3D) -> void:
	var sk: Skeleton3D = n.find_children("*", "Skeleton3D", true, false)[0]
	for ob: Skeleton3D in other.find_children("*", "Skeleton3D", true, false):
		for i in ob.get_bone_count():      # a bone only the clothes have (lapL, tailL of a skirt) is added, at rest under its own parent
			var b := ob.get_bone_name(i)
			if sk.find_bone(b) < 0:
				var at := sk.add_bone(b)
				sk.set_bone_parent(at, sk.find_bone(ob.get_bone_name(ob.get_bone_parent(i))))
				sk.set_bone_rest(at, ob.get_bone_rest(i))
				sk.reset_bone_pose(at)
	for mi: MeshInstance3D in other.find_children("*", "MeshInstance3D", true, false):
		var ob: Skeleton3D = mi.get_parent()
		var s: Skin = mi.skin.duplicate()
		for i in s.get_bind_count():      # by name: the two files may count their bones in different orders
			s.set_bind_name(i, ob.get_bone_name(s.get_bind_bone(i) if s.get_bind_name(i) == &"" else ob.find_bone(s.get_bind_name(i))))
		mi.skin = s
		mi.owner = null
		mi.get_parent().remove_child(mi)
		sk.add_child(mi)
		mi.skeleton = NodePath("..")
	other.queue_free()

## Where a thing lies in the fist (grip at its nought, haft up +y, edge toward +x), as the game has it (fig.gd, _hands): "R" and "L" a weapon in that hand, "arm" a shield on the left arm.
func _hold(n: Node3D, h: String, v: Array) -> void:
	var sk: Skeleton3D = n.find_children("*", "Skeleton3D", true, false)[0]
	var s := "Right" if h == "R" else "Left"
	var i := -1
	for b in sk.get_bone_count():
		if sk.get_bone_name(b).ends_with(s + "Hand"): i = b
	if i < 0: return
	var side := -1.0 if h == "R" else 1.0
	var y := Vector3(0, 0, 1) if h == "arm" else Vector3(0.340 * side, 0, 0.940).normalized()
	var x := Vector3(1, 0, 0) if h == "arm" else Vector3(0.940 * side, 0, -0.340)
	x = (x - y * y.dot(x)).normalized()
	var at := BoneAttachment3D.new()
	sk.add_child(at)
	at.bone_name = sk.get_bone_name(i)
	var hand := Node3D.new()
	var rest := n.global_transform.affine_inverse() * sk.global_transform * sk.get_bone_global_rest(i)
	hand.transform = rest.affine_inverse() * Transform3D(Basis(x, y, x.cross(y)), Vector3(0.820 * side, 1.384, -0.003))
	at.add_child(hand)
	var p := load_glb(v[0])
	for mi: MeshInstance3D in p.find_children("*", "MeshInstance3D", true, false):
		if String(mi.name).ends_with("_1") or String(mi.name).ends_with("_2"): mi.visible = false
	if v.size() > 3: p.position = Vector3(v[1], v[2], v[3])
	if v.size() > 6: p.rotation_degrees = Vector3(v[4], v[5], v[6])
	hand.add_child(p)

func _post(n: Node3D, box: AABB) -> void:
	var m := MeshInstance3D.new()
	var c := CapsuleMesh.new()
	c.height = 1.8
	c.radius = 0.20
	m.mesh = c
	m.position = Vector3(box.position.x - 0.35, 0.9, box.end.z - box.size.z * 0.5)
	var q := StandardMaterial3D.new()
	q.albedo_color = Color(0.45, 0.45, 0.47)
	q.roughness = 1.0
	m.material_override = q
	n.add_child(m)
