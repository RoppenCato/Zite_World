extends Bot
## With his back to a wall, a trunk, a rock and in a corner, in four lairs and three towns (places=), and where it was ill once: he is turned right round at each (3 s), runs out and backs in again.
## Says how much of the glass he himself covers and what is nearer than a metre, the largest step of the eye in a frame of 1/60 s (as he sees it: turned along with him), and whether a goblin before him is in the glass.
##     W=960 H=540 T=900 MOST=880 sh tools/play.sh back C:/folder        pics=0: no pictures; a picture of each as he stands there, his foe before him; only=mine round=1: twelve pictures as he turns; at=-783.8,128.2/-845.9,-27.7: other places; who=warrior

const DT := 1.0 / 60.0
const MOST := 0.20               ## so much of the glass at the most
const LEAP := 0.20               ## and so far a frame
const HIM := 1 << 18
const METRE := 1 << 16           ## a sphere of a metre round the measuring eye: what is farther off lies behind it
const SKY := 1 << 17             ## the dome, the clouds and the dust in the air cover nothing

var him: SubViewport
var near: SubViewport
var worst := [0.0, ""]
var leap := [0.0, ""]
var _kept := 0

func play() -> void:
	if DisplayServer.get_name() == "headless":      # it counts the points of drawn pictures, and none are drawn without a screen
		want(false, "back needs the card")
		return
	Save.began = true
	if str(Main.args.get("who", "")) == "warrior": warrior(20)
	else: magician(12)
	Combat.lay(Combat.hero, {"id": "walker", "undying": true, "hidden": true})
	him = _glass(60.0, HIM)
	near = _glass(1.2, 0xFFFFF & ~HIM & ~SKY)
	View.cam.cull_mask &= ~METRE
	var ball := MeshInstance3D.new()
	var m := SphereMesh.new()
	m.radius = 1.0
	m.height = 2.0
	var pink := StandardMaterial3D.new()
	pink.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	pink.cull_mode = BaseMaterial3D.CULL_DISABLED
	pink.albedo_color = Color(1, 0, 1)
	m.material = pink
	ball.mesh = m
	ball.layers = METRE
	ball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	near.get_camera_3d().add_child(ball)
	for n: Node in main.find_children("*", "VisualInstance3D", true, false):
		var o: Node = n
		while o:
			var f: String = o.get_script().resource_path.get_file() if o.get_script() else ""
			if f in ["heaven.gd", "motes.gd", "weather.gd", "shafts.gd"]:
				(n as VisualInstance3D).layers = SKY
				break
			o = o.get_parent()
	var S: Array = []
	for n: String in str(Main.args.get("places", "" if Main.args.has("at") else "gloop_grotto,silk_cathedral,hrimgars_hall,throne_of_night,hub_aurenhal,hub_anvilrest,hub_saffra")).split(",", false):
		var c := World.spot(n)
		await tp(c.x, c.z)
		var F_ := _find(c, 60.0 if n.begins_with("hub") else 34.0)
		for k: String in ["wall", "trunk", "rock", "corner"]:
			if F_.has(k): S.append(["%s, %s" % [n.trim_prefix("hub_"), k], F_[k][0], F_[k][1]])
			else: say("   %s has no %s that he can lean on" % [n, k])
	for q: String in str(Main.args.get("at", "")).split("/", false): S.append([q, Vector3(q.get_slice(",", 0).to_float(), 0, q.get_slice(",", 1).to_float()), null])
	if not Main.args.has("places") and not Main.args.has("at"):
		S.append(["the hunters' camp", Vector3(-750, 0, 1204), null])
		S.append(["the great bell", Vector3(-847, 0, -25), null])
		S.append(["the mine", Vector3(-790, 0, 143), null])
	var only := str(Main.args.get("only", ""))
	var tried := 0
	for s: Array in S:
		if only and not str(s[0]).contains(only): continue
		await _try(s[0], s[1], s[2])
		tried += 1
	want(tried >= (1 if only or Main.args.has("places") or Main.args.has("at") else 28), "%d places tried" % tried)
	want(worst[0] < MOST, "at the worst %.0f of a hundred parts of the glass are covered: %s" % [worst[0] * 100.0, worst[1]])
	want(leap[0] < LEAP, "the eye never goes further than %.2f m in a frame: %s" % [leap[0], leap[1]])

func _try(n: String, at: Vector3, out_: Variant) -> void:
	Mobs.clear()
	await tp(at.x, at.z)
	var way: float
	if out_ == null:      # the way that has most room before him and least behind
		var best := -1e9
		for k in 24:
			var a := k * TAU / 24.0
			var v := minf(_free(hero().at, a), 6.0) - 2.0 * minf(_free(hero().at, a + PI), 3.0)
			if v > best:
				best = v
				way = a
	else: way = out_
	var V := main.view
	V.yaw = way
	hero().yaw = way
	V.pitch = 0.24
	V.y = NAN
	await _go(1.2)
	var ahead := Vector3(sin(way), 0, cos(way))
	var foe := Trial.mob("goblin_scavenger", 2.4, 12)
	for i in 100:      # he comes out of the air
		foe.at = World.push(hero().at + ahead * 2.4, 0.4)
		foe.at.y = World.floor_at(foe.at.x, foe.at.z, hero().at.y + 1.0)
		await _go(DT)
	var seen := 0
	var glass := get_viewport().get_visible_rect()
	for y: float in [0.35, 0.6, 0.9]:
		var p := foe.at + Vector3(0, foe.tall * y, 0)
		if not View.cam.is_position_behind(p) and glass.has_point(View.cam.unproject_position(p)) and World.clear(View.cam.global_position, p) > 0.97: seen += 1
	if str(Main.args.get("pics", "1")) != "0": await pic(n.replace(", ", "_").replace(" ", "_").replace("'", ""), true)
	Mobs.clear()
	# right round
	var most := [0.0, 0.0, 0]
	var front := []
	var step_ := [0.0, 0]
	var was := _eye()
	for i in 180:
		if i % 15 == 0:
			var c: Array = await _cover()
			if Main.args.has("round"): await pic("%s_%03d" % [n.replace(", ", "_").replace(" ", "_").replace("'", ""), i * 2], true)
			if i == 0: front = c
			if c[0] + c[1] > most[0] + most[1]: most = [c[0], c[1], i * 2]
		V.yaw = wrapf(way + (i + 1) * TAU / 180.0, -PI, PI)
		await _go(DT)
		var e := _eye()
		if e.distance_to(was) > step_[0]: step_ = [e.distance_to(was), i * 2]
		was = e
	# out, and in again backwards
	V.yaw = way
	hero().yaw = way
	await _go(1.0)
	var run := [0.0, ""]
	for k: String in ["forward", "back"]:
		hold(k)
		if k == "back": button(MOUSE_BUTTON_RIGHT)
		was = _eye()
		for i in 90:
			await _go(DT)
			var e := _eye()
			if e.distance_to(was) > run[0]: run = [e.distance_to(was), k]
			was = e
		let(k)
		if k == "back": button(MOUSE_BUTTON_RIGHT, false)
	say("%-26s him %2.0f + things %2.0f with his back to it; at the worst %2.0f + %2.0f, %3d degrees round; the eye %.2f m a frame at %3d, %.2f running %s; the goblin %d of 3" % [n, front[0] * 100, front[1] * 100, most[0] * 100, most[1] * 100, most[2], step_[0], step_[1], run[0], run[1], seen])
	if seen < 2: say("!! not so: with his back to it he sees his foe: %s" % n)
	if most[0] + most[1] > worst[0]: worst = [most[0] + most[1], "%s, %d degrees round" % [n, most[2]]]
	if maxf(step_[0], run[0]) > leap[0]: leap = [maxf(step_[0], run[0]), "%s, %s" % [n, "turning, %d degrees" % step_[1] if step_[0] > run[0] else "running " + str(run[1])]]

func _go(s: float) -> void:
	for i in maxi(1, roundi(s / DT)):
		Input.flush_buffered_events()
		main.hands.read(DT)
		main.step(DT)
		played += DT
		_n += 1
	if _n % 40 == 0: await get_tree().process_frame

## Where the eye is from him, turned along with it.
func _eye() -> Vector3: return (View.cam.global_position - Vector3(hero().at.x, 0, hero().at.z)).rotated(Vector3.UP, -main.view.yaw)

# ---- what covers the glass

func _glass(far: float, mask: int) -> SubViewport:
	var v := SubViewport.new()
	v.size = Vector2i(320, 180)
	v.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(v)
	var c := Camera3D.new()
	c.near = 0.12
	c.far = far
	c.cull_mask = mask
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(1, 0, 1)
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	c.environment = e
	c.compositor = Compositor.new()
	v.add_child(c)
	c.current = true
	return v

func _cover() -> Array:
	_mark(hero().fig)
	for v: SubViewport in [him, near]:
		var c := v.get_camera_3d()
		c.global_transform = View.cam.global_transform
		c.fov = View.cam.fov
		v.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	var o := [_share(him), _share(near)]
	if o[1] > MOST and _kept < 12 and out:      # what is it?
		_kept += 1
		near.get_texture().get_image().save_png(out.path_join("near_%d_%.0f.png" % [_kept, o[1] * 100.0]))
	return o

func _share(v: SubViewport) -> float:
	var im := v.get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	var b := im.get_data()
	var n := 0
	for i in range(0, b.size(), 3): if b[i] < 200 or b[i + 1] > 50 or b[i + 2] < 200: n += 1
	return n / (b.size() / 3.0)

func _mark(n: Node) -> void:
	if n is VisualInstance3D: (n as VisualInstance3D).layers = HIM
	for c in n.get_children(): _mark(c)

# ---- something to lean on

func _free(p: Vector3, way: float) -> float: return World.clear(p + Vector3(0, 1.3, 0), p + Vector3(sin(way) * 8.0, 1.3, cos(way) * 8.0), true) * 8.0

## What he meets first that way: "box" "round" "dome" "ground", and how thick it is.
func _what(p: Vector3, way: float) -> Array:
	var a := p + Vector3(0, 1.3, 0)
	var d := Vector3(sin(way) * 8.0, 0, cos(way) * 8.0)
	var best := 1.0
	var o := ["ground", 0.0]
	for i in range(-2, 3):
		for j in range(-2, 3):
			for q: Solid.One in Solid.cells.get((floori(p.x / Solid.CELL) + i) * 65536 + floori(p.z / Solid.CELL) + j, []):
				var t := Solid._hit(q, a, d)
				if t < best:
					best = t
					o = ["box" if q.box else "dome" if q.dome else "round", q.r]
	return o

func _stand(x: float, z: float, near_y: float) -> Variant:
	var p := World.push(Vector3(x, World.floor_at(x, z, near_y + 1.5), z), 0.42)
	p.y = World.floor_at(p.x, p.z, near_y + 1.5)
	if absf(p.y - near_y) > 6.0 or World.water(p.x, p.z) > p.y - 0.2 or World.normal(p.x, p.z).y < 0.85: return null
	if World.push(p, 0.40).distance_to(p) > 0.05: return null
	return p

func _find(c: Vector3, r: float) -> Dictionary:
	var o := {}
	for i in 1400:
		if o.size() == 4: break
		var a := i * 2.39996
		var R := 4.0 + (r - 4.0) * sqrt(i / 1400.0)
		var q: Variant = _stand(c.x + sin(a) * R, c.z + cos(a) * R, c.y)
		if q == null: continue
		var p: Vector3 = q
		var L := []
		var k0 := 0
		for k in 16:
			L.append(_free(p, k * TAU / 16.0))
			if L[k] < L[k0]: k0 = k
		if L[k0] > 3.0: continue
		# up to it
		var to := k0 * TAU / 16.0
		q = _stand(p.x + sin(to) * maxf(0.0, L[k0] - 0.44), p.z + cos(to) * maxf(0.0, L[k0] - 0.44), p.y)
		if q == null: continue
		p = q
		for k in 16: L[k] = _free(p, k * TAU / 16.0)
		if L[k0] > 0.8 or L[(k0 + 8) % 16] < 5.0: continue
		var w := _what(p, to)
		var stops := World.clear(p + Vector3(0, 1.62, 0), p + Vector3(sin(to) * 3.0, 2.3, cos(to) * 3.0)) < 0.5      # a stall or a trunk does not stop the eye
		var kind := "trunk" if w[0] == "round" and w[1] < 1.8 else "rock" if w[0] in ["dome", "round"] else "wall"
		if kind != "trunk" and not stops: continue
		if kind == "wall":
			for s: int in [4, 12]:
				if L[(k0 + s) % 16] < 0.95 and L[(k0 + (10 if s == 4 else 6)) % 16] > 5.0:
					if not o.has("corner"): o["corner"] = [p, (k0 + (10 if s == 4 else 6)) * TAU / 16.0]
					kind = ""
					break
			if kind and (L[(k0 + 2) % 16] > 1.4 or L[(k0 + 14) % 16] > 1.4): continue
		if kind and not o.has(kind): o[kind] = [p, to + PI]
	return o
