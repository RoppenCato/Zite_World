extends Bot
## The land's big crystals from the player's own eye, in twelve fights: do they burn white, do they hide the hero or whom he fights? Owner: Stan.
##   sh tools/play.sh crystals C:/folder; python tools/fx/crystals.py C:/folder [C:/older]        the pictures, then the numbers and the sheet
##   only=a0,vault   terms=a1,vault: the same view with each part of the crystal's light left out in turn   cost=1 old=C:/old.gdshaderinc: what they cost, beside an older shader (W=3440 H=1440)
## ARGS W=1280 H=720 hud=0 most=400

const VIEWS := {      ## x, z, the way he looks, whom he fights
	"a0": [-834, -1112, 0, "yeti"], "a1": [-834, -1112, 90, "yeti"], "a2": [-834, -1112, 180, "yeti"], "a3": [-834, -1112, 270, "yeti"],
	"b0": [-820, -1128, 0, "yeti"], "b1": [-820, -1128, 90, "yeti"], "b2": [-820, -1128, 180, "yeti"], "b3": [-820, -1128, 270, "yeti"],
	"night": [61, -999, 0, "dark_knight"], "eyrie": [-418, -1428, 45, "dark_knight"], "vault": [-1114, -302, 135, "stone_golem"], "hollow": [-949, -197, 315, "stone_golem"], "zite": [0, 360, 180, ""]}
const FILE := "res://shaders/crystal.gdshaderinc"
const LIGHT := '#include "res://shaders/light.gdshaderinc"\n'
var _mats: Array[ShaderMaterial] = []

func play() -> void:
	Save.began = true
	Ui.it.hud.unseen = true
	magician(60)
	World.at_hour(float(Main.args.get("clock", "12")))
	_mats = [Look.mat("crystal"), Plants.it.mats[1]]
	for n in get_tree().root.find_children("*", "Node3D", true, false): if n is Landmarks: _mats.append(n._crystal)
	seed(7)
	var ids: Array = str(Main.args.only).split(",") if Main.args.has("only") else VIEWS.keys().filter(func(k: String) -> bool: return VIEWS[k][3] != "")
	if Main.args.has("cost"):
		await _cost(ids)
		return
	for id: String in ids:
		var foe := await _stand(id)
		var v := hero().at - View.cam.global_position
		if foe: say("%s: the eye %.1f m off, whom he fights %.1f m" % [id, v.length(), foe.far(Combat.hero)])
		await pic(id)
		if id in str(Main.args.get("terms", "")).split(","): await _terms(id)
		for f: String in str(Main.args.get("try", "")).split(",", false):      # try=C:/a.gdshaderinc,C:/b.gdshaderinc: the same view with other shaders
			var was := _worn()
			_wear(FileAccess.get_file_as_string(f))
			await pic("%s_try_%s" % [id, f.get_file().get_basename()])
			_back(was)
		if foe: await _seen(id, foe)
		Mobs.clear()

func _stand(id: String) -> Unit:
	var q: Array = VIEWS[id]
	await tp(q[0], q[1])
	real = true
	main.view.yaw = deg_to_rad(q[2])
	hero().yaw = main.view.yaw
	await secs(2.0)
	Mobs.clear()
	if q[3] == "":
		main.view.pitch = -0.12
		await secs(0.3)
		real = false
		return null
	var u := Trial.mob(q[3], 5.0)
	Combat.aim_at(u)
	Combat.hero.hp = Combat.hero.hp_max
	await fight(1.4)
	main.view.yaw = deg_to_rad(q[2])
	await secs(0.3)
	real = false
	return u

func _shader(kind: int, code: String) -> Shader:
	var s := Shader.new()
	s.code = "shader_type spatial;\n" + (LIGHT if kind == 0 else "#define MANY\n" + LIGHT + '#include "res://shaders/many.gdshaderinc"\n') + code
	return s

func _worn() -> Array: return _mats.map(func(m: ShaderMaterial) -> Shader: return m.shader)
func _wear(code: String) -> void: for i in _mats.size(): _mats[i].shader = _shader(1 if i == 1 else 0, code)
func _back(was: Array) -> void: for i in _mats.size(): _mats[i].shader = was[i]

## Both painted in one flat colour, then in another: where the two pictures differ they are seen. The same with the crystals away: how much of them there would be to see.
func _seen(id: String, foe: Unit) -> void:
	var was := _worn()
	var env := Sky3.it.env
	var on := [env.glow_enabled, env.volumetric_fog_enabled]
	env.glow_enabled = false
	env.volumetric_fog_enabled = false
	Fx.it.visible = false
	for k in 4:
		if k == 2: _wear("void fragment(){ discard; }")
		_paint(hero().fig, Color.MAGENTA if k % 2 == 0 else Color.GREEN)
		_paint(foe.node, Color.GREEN if k % 2 == 0 else Color.MAGENTA)
		await pic("%s_%d" % [id, k])
	_paint(hero().fig, null)
	_paint(foe.node, null)
	env.glow_enabled = on[0]
	env.volumetric_fog_enabled = on[1]
	Fx.it.visible = true
	await pic(id + "_none")
	_back(was)

func _paint(n: Node, c: Variant) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if c == null:
			m.material_override = m.get_meta("was") if m.has_meta("was") else null
			continue
		if not m.has_meta("was"): m.set_meta("was", m.material_override)
		var f := StandardMaterial3D.new()
		f.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		f.disable_fog = true
		f.albedo_color = c
		m.material_override = f

## Each part of the light left out once, in the same view.
func _terms(id: String) -> void:
	var was := _worn()
	var code := FileAccess.get_file_as_string(FILE)
	var T := {"sky": ["sky*f*.55", "vec3(0.)"], "sun": ["w_sun.rgb*sp*1.6", "vec3(0.)"], "edge": ["mix(c,vec3(1.),.35)*f*glow*.35", "vec3(0.)"], "inside": ["c*glow*(own*.75+.10+in_*(.45+own*.9))", "vec3(0.)"],
		"through": ["+through(NORMAL,LIGHT,VIEW,LIGHT_COLOR,ATTENUATION,.7)", ""], "lit": ["lit(NORMAL,LIGHT,LIGHT_COLOR,ATTENUATION,LIGHT_IS_DIRECTIONAL)", "vec3(0.)"], "shade": ["vec4(shade(wn),1.)", "vec4(0.,0.,0.,1.)"], "air": ["FOG=air;", "FOG=vec4(0.);"]}
	for k: String in T:
		want(code.contains(T[k][0]), "the part '%s' is there" % k)
		_wear(code.replace(T[k][0], T[k][1]))
		await pic("%s_no_%s" % [id, k])
	_back(was)
	Sky3.it.env.glow_enabled = false
	await pic(id + "_no_glow")
	Sky3.it.env.glow_enabled = true

func _cost(ids: Array) -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var view := get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(view, true)
	var old := FileAccess.get_file_as_string(str(Main.args.old)) if Main.args.has("old") else ""
	for id: String in ids:
		await _stand(id)
		get_viewport().scaling_3d_scale = 1.0
		var was := _worn()
		var all := {"now": [], "old": [], "none": []}      # in short turns, and of each the quiet tenth: other programs use the card too
		for turn_ in 45:
			var k: String = all.keys()[turn_ % 3]
			if k == "now": _back(was)
			else: _wear(old if k == "old" else "void fragment(){ discard; }")
			for f in 48:
				await get_tree().process_frame
				if f > 7: all[k].append(RenderingServer.viewport_get_measured_render_time_gpu(view))
			if turn_ < 3: await pic("%s_cost_%s" % [id, k])
		_back(was)
		for k: String in all: all[k].sort()
		say("%s: the card %.2f ms a picture as it is, %.2f with the older shader, %.2f without crystals; the middle one %.2f, %.2f, %.2f" % ([id] + all.values().map(func(L: Array) -> float: return L[L.size() / 10]) + all.values().map(func(L: Array) -> float: return L[L.size() / 2])))
		Mobs.clear()
