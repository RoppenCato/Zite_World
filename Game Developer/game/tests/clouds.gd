extends Bot
## What a boss lays over the ground, from the player's own eye: through smoke, pollen, mist and dark, are the ground, the painted shapes, he himself and whom he fights still seen? And does his own blow hide a small foe? Owner: Stan.
##   sh tools/play.sh clouds C:/folder [who=queen_honeymaw,mawgrim|blows] [clock=0]; python tools/fx/clouds.py C:/folder [C:/older] [sheet.jpg]        the pictures, then the numbers and the sheet
## Every boss does his moves one after the other by his own rules, in his last act, and he stands there; whenever a shape is about to land, and shortly after, all stands still and is painted: with the clouds and without them.
## ARGS W=1600 H=900 hud=0 most=900

const WHO := {
	"queen_honeymaw": ["great_sting", "honey_pool", "great_sting!", "great_sting!"], "mawgrim": ["fire_breath", "venom_breath", "frost_breath", "head_slam"], "mother_murkroot": ["bog_pools", "cauldron_splash", "great_hex"],
	"vexweave": ["venom", "web_lines", "venom"], "morvane": ["fire_turn", "frost_turn", "thunder_turn", "six_hands"], "zithrael": ["falling_sky", "great_cleave", "night_lances", "heartbeat", "sword_wave"]}
const AFTER := [0.25, 0.55, 0.95]
const BLOWS := ["swing_hit", "w_crushing_blow_hit", "w_charge_hit"]
const SMALL := ["wild_boar", "goblin_scavenger", "green_slime", "yeti"]
const AWAY := 1 << 18
const PROBE := '''shader_type spatial;
render_mode unshaded, fog_disabled, depth_draw_never, depth_test_disabled, cull_front, shadows_disabled;
#include "res://shaders/fx/cast.gdshaderinc"
uniform vec3 paint;
void fragment(){ float k, far; vec2 p=found(SCREEN_UV,INV_PROJECTION_MATRIX,INV_VIEW_MATRIX,CAMERA_POSITION_WORLD,k,far); ALBEDO=paint; ALPHA=step(.5,k)*step(length(p),H.x-.2); }'''
var _probe: MeshInstance3D
var _turns := true

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.lawless = true
	Ui.it.hud.unseen = true
	World.at_hour(float(Main.args.get("clock", "12")))
	_probe = MeshInstance3D.new()
	_probe.mesh = FxMesh._make("box")
	main.add_child(_probe)
	var ids: Array = str(Main.args.who).split(",") if Main.args.has("who") else WHO.keys() + ["blows"]
	for id: String in ids:
		if id == "blows": await _blows()
		else: await _boss(id)
	Mobs.clear()

func _see(u: Unit, quick := 0.2, aside := 0.0) -> void:
	if is_instance_valid(u): main.view.yaw = lerp_angle(main.view.yaw, atan2(u.at.x - hero().at.x, u.at.z - hero().at.z) + aside, quick)

func _boss(id: String) -> void:
	Mobs.clear()
	Lies.clear()
	seed(7)
	var at: Vector3 = Camps.lair(id).at
	await tp(at.x, at.z + 9.0)
	var b := Camps.stand_boss(id, at) as Boss
	warrior(b.level)
	Combat.lay(Combat.hero, {"id": "straw", "undying": true, "hidden": true})
	var z := b.at + Vector3(0, 0, b.r + 2.4)
	await tp(z.x, z.z, b.at.x, b.at.z)
	Combat.aim_at(b)
	_turns = true
	for i in 180:
		if b.began and b.st == "fight" and i > 60: break
		await _step(b)
	b.hp = b.hp_max * (0.30 if id == "zithrael" else 0.45)
	var said := b.act
	for i in 90:
		await _step(b)
		if b.act > said: break
	for i in 12: await _step(b)
	await _still(id + "_act", b)
	for i in 150:
		if b.move == null and i > 40: break
		await _step(b)
	var row := 0
	for m_: String in WHO[id]:      # a ! behind it: he does not turn after him, so what comes from behind goes past the eye
		var m := m_.trim_suffix("!")
		row += 1
		_turns = m == m_
		if not _turns: main.view.yaw = atan2(b.middle().x - hero().at.x, b.middle().z - hero().at.z) if hero().at.distance_to(b.middle()) > 3.0 else main.view.yaw
		if b.special(m).is_empty():
			say("!! %s has no %s" % [id, m])
			continue
		b.now(b.special(m))
		if b.move == null: say("!! %s does not begin %s" % [id, m])
		var name_ := "%s_%d%s" % [id, row, m]
		var t := 0.0
		var next := 0.0
		var told := 0
		var land := 0
		var due: Array[float] = []
		var known := {}
		while t < 9.0 and (b.move != null or not due.is_empty() or t < 0.5):
			await _step(b)
			t += F
			for e in Fx.it.ones:
				if not e.id.begins_with("mark_") or float(e.o.get("t", 0.0)) <= 0.0 or known.has(e): continue
				var of: float = e.o.t
				if e.t < of * 0.72: continue
				known[e] = true
				if t >= next and told < 3:
					next = t + 0.8
					told += 1
					await _still("%s_told%d" % [name_, told], b)
				if land < 2 and (due.is_empty() or due[-1] < t + of - e.t - 0.3):
					land += 1
					for a: float in AFTER: due.append(t + of - e.t + a)
			if not due.is_empty() and t >= due[0]:
				due.pop_front()
				await _still("%s_after%.2f" % [name_, t], b)
		for i in 20: await _step(b)

func _step(b: Boss) -> void:
	for s: Dictionary in b.specials: b.cd[s.id] = 99.0
	Combat.hero.hp = Combat.hero.hp_max
	if _turns: _see(b)
	await step()

## A small foe before him, and his own great blows that sit, by day: how much of the foe is seen while the light of the blow is there.
## The eye stands a little to the side, or his own back would hide a small one.
func _blows() -> void:
	for id: String in SMALL:
		Mobs.clear()
		Lies.clear()
		seed(7)
		await tp(20, 1080)
		warrior(12)
		Combat.lay(Combat.hero, {"id": "straw", "undying": true, "hidden": true})
		var u := Trial.mob(id, 2.0)
		Combat.aim_at(u)
		var spot := u.at
		for i in 20:
			_see(u, 1.0, 0.55)
			await step()
			u.at = spot      # it stands where it stood: straight before him, as in a fight
		for f: String in BLOWS:
			var h := Combat.hero
			var w := Vector3(u.at.x - h.at.x, 0, u.at.z - h.at.z).normalized()
			Fx.play(f, {"at": u.at + Vector3(0, u.tall * 0.62, 0) - w * u.r * 0.8, "unit": u, "from": h.at, "crit": true, "school": "physical", "level": 12, "yaw": atan2(w.x, w.z)})      # as Feel.hit does it
			for i in 9:
				_see(u, 1.0, 0.55)
				await step()
				u.at = spot
				if i in [0, 2, 4, 7]: await _still("blow_%s_%s_%d" % [id, f, i], u)
			for i in 40:
				await step()
				u.at = spot

# ---------------------------------------------------------------- all stands still

func _parts(what: Callable, on: bool) -> void:
	for e in Fx.it.ones: for q in e.parts: if what.call(e, q.key.get_slice(":", 0)): RenderingServer.instance_set_layer_mask(q.r, 1 if on else AWAY)

static func _is_mark(_e: FxOne, k: String) -> bool: return k == "mark"
static func _is_lie(e: FxOne, k: String) -> bool: return k.begins_with("ground") and e.id.ends_with("_lie")
static func _is_cloud(_e: FxOne, k: String) -> bool: return k != "mark" and not k.begins_with("ground")
static func _is_floor(_e: FxOne, k: String) -> bool: return k.begins_with("ground")

func _clouds(on: bool) -> void:
	_parts(_is_cloud, on)
	RenderingServer.instance_set_layer_mask(Fx.it._mi, 1 if on else AWAY)
	for q in Fx.it._trails: RenderingServer.instance_set_layer_mask(q.r, 1 if on else AWAY)

func _still(n: String, foe: Unit) -> void:
	if not is_instance_valid(foe): return
	var env := Sky3.it.env
	var on := [env.glow_enabled, env.volumetric_fog_enabled, Engine.time_scale]
	View.cam.cull_mask &= ~AWAY
	Engine.time_scale = 0.0
	await pic(n)
	env.glow_enabled = false
	env.volumetric_fog_enabled = false
	var lies := Lies.list.size() > 0
	var marks := Fx.it.ones.any(func(e: FxOne) -> bool: return e.id.begins_with("mark_"))
	if marks or lies:
		for c in 2:      # the shapes themselves, with the clouds and without
			_clouds(c == 0)
			await pic("%s_%s1" % [n, "mn"[c]], true)
			if marks:
				_parts(_is_mark, false)
				await pic("%s_%s0" % [n, "mn"[c]], true)
				_parts(_is_mark, true)
			if lies:
				_parts(_is_lie, false)
				await pic("%s_%sl" % [n, "mn"[c]], true)
				_parts(_is_lie, true)
	_clouds(true)
	_parts(_is_mark, false)
	_parts(_is_floor, false)
	for k in 4:      # he, the foe and the ground in flat paint, two ways: where the two pictures differ, they are seen
		if k == 2: _clouds(false)
		_paint(hero().fig, Color.MAGENTA if k % 2 == 0 else Color.GREEN)
		_paint(foe.node, Color.GREEN if k % 2 == 0 else Color.MAGENTA)
		_ground(Color.BLUE if k % 2 == 0 else Color.YELLOW)
		await pic("%s_p%d" % [n, k], true)
	_paint(hero().fig, null)
	_paint(foe.node, null)
	_probe.visible = false
	_clouds(true)
	_parts(_is_mark, true)
	_parts(_is_floor, true)
	env.glow_enabled = on[0]
	env.volumetric_fog_enabled = on[1]
	Engine.time_scale = on[2]

func _ground(c: Color) -> void:
	if _probe.material_override == null:
		var s := Shader.new()
		s.code = PROBE
		var m := ShaderMaterial.new()
		m.shader = s
		m.render_priority = -20
		m.set_shader_parameter("noise", Fx.it._tex.noise)
		_probe.material_override = m
		_probe.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_probe.custom_aabb = AABB(Vector3.ONE * -40.0, Vector3.ONE * 80.0)
	(_probe.material_override as ShaderMaterial).set_shader_parameter("paint", Vector3(c.r, c.g, c.b))
	_probe.set_instance_shader_parameter("when", Vector4(0, 0, 1, 1e9))
	_probe.set_instance_shader_parameter("H", Vector4(12, 9, 12, 0))
	_probe.set_instance_shader_parameter("L", Vector4(0, 0, -10000, 0))
	_probe.global_position = hero().at
	_probe.visible = true

func _paint(n: Node, c: Variant) -> void:
	if n == null: return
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
