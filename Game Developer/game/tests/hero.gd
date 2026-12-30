extends Bot
## the hero in motion at the player's eye: each class at 1, 20, 40 and 60 stands, runs, sidesteps, goes back, jumps, strikes or casts with each kind of weapon, rides, swims, falls. out=C:/folder gives one picture for each
## (a row each, twelve moments). cls= lvl=20 rows=run,cast_wand: these alone; off=5 how far the eye stands; turn=1.2 the eye looks at him from the side (radians); sex=f; hour=; bare=1 no effects

const WIDE_ := 0.30       ## so much of the picture's height either side of him is kept
var rows: Array[Image] = []
var names := []

func play() -> void:
	Save.began = true
	if Main.args.has("bare"): Fx.it = null
	Ui.it.hud.unseen = true
	for cls: String in ["warrior", "magician"]:
		if Main.args.get("cls", cls) != cls: continue
		for lvl: int in [1, 20, 40, 60]:
			if int(Main.args.get("lvl", lvl)) != lvl: continue
			rows = []
			names = []
			await _all(cls, lvl)
			_keep("%s_%02d%s" % [cls, lvl, Main.args.get("sex", "")])

func _wants(n: String) -> bool: return not Main.args.has("rows") or n in str(Main.args.rows).split(",")

func _be_(cls: String, lvl: int, two: bool) -> void:
	Combat.let_go()
	_be(cls, lvl, two, "rare")
	if Main.args.has("sex"):
		Sheet.look = {"sex": Main.args.sex, "face": 1, "hair": 2, "beard": 0, "skin": 1, "hair_colour": 3}
		hero().dress_sheet()
	Combat.aim_at(null)

func _all(cls: String, lvl: int) -> void:
	var s := World.spot("start")
	for two: bool in [true, false]:
		var arm: String = {"warrior": ["2h", "1h"], "magician": ["staff", "wand"]}[cls][0 if two else 1]
		_be_(cls, lvl, two)
		await _at(s)
		if two:
			await row("stand", 6)
			await go_("run", ["forward"], 2)
			await go_("aside", ["left"], 2)
			await go_("back", ["back"], 3)
			await go_("jump", ["forward", "jump"], 2)
		else: await go_("run_" + arm, ["forward"], 2)
		await _at(s)
		var d := dummy(2.6 if cls == "warrior" else 9.0, lvl, {"hp_max": 400000.0, "walks": true})
		Combat.aim_at(d)
		await secs(0.4)
		if cls == "warrior":
			Combat.attack(true)
			await row("swings_" + arm, 5)
			Combat.attack(false)
			if not two:      # what he does with the shield on his arm
				await secs(2.0)
				for q: Array in [["w_shield_slam", 2.6, 2], ["w_charge", 14.0, 2], ["dodge", 2.6, 2]]:
					if not _wants(q[0]) or q[0] != "dodge" and not Sheet.known.has(q[0]): continue
					for u: Unit in Combat.others.duplicate(): if u is PracticeDummy: (u as PracticeDummy).gone()
					Combat.aim_at(dummy(q[1], lvl, {"hp_max": 400000.0}))
					await secs(0.6)
					Combat.hero.power = Combat.hero.power_max
					if q[0] == "dodge": act("dodge")
					else: want(Combat.use(q[0]), "%s goes" % q[0])
					await row(q[0], q[2])
					await secs(1.5)
		else:
			Combat.use("m_fireball", null)
			await row("cast_" + arm, 7)
			Combat.use("m_fireball", null)
			await secs(0.3)
			await row("wait_" + arm, 5)
			Combat.attack(true)
			await row("shoot_" + arm, 3)
			Combat.attack(false)
		await _at(s)
	if _wants("ride"):
		await _at(s)
		Mounts.owned["mount_moonstag"] = true
		Folk.mount("mount_moonstag")
		await secs(2.0)
		want(hero().mount != null, "he rides")
		await go_("ride", ["forward"], 2)
		Hero.it.ride(null)
	var w: Variant = _deep()
	if _wants("swim") and w != null:
		await tp(w.x, w.z)
		await secs(1.0)
		await go_("swim", ["forward"], 4)
	await _at(s)
	if _wants("fall"):
		var foe := dummy(2.6, lvl, {"walks": true})
		Combat.harm(foe, Combat.hero, 1e7, {"id": "swing"})
		await row("fall", 4)
		await _at(s)

func _at(s: Vector3) -> void:
	Combat.let_go()
	await tp(s.x, s.z)
	hero().rise(hero().at)
	main.view.yaw = PI
	hero().yaw = PI
	await secs(0.3)

func go_(n: String, keys: Array, every: int) -> void:
	if not _wants(n): return
	for k: String in keys: if k != "jump": hold(k)
	await secs(0.8)
	if "jump" in keys: act("jump")
	await row(n, every)
	for k: String in keys: if k != "jump": let(k)
	await secs(0.3)

## Twelve moments with him in the middle, seen by the player's eye.
func row(n: String, every: int) -> void:
	if out == "" or not _wants(n): return
	var V := main.view
	V.want = float(Main.args.get("off", 4.6))
	real = true
	var im: Image
	var sum := 0.0
	for i in 12:
		if Main.args.has("turn"): V.yaw = hero().yaw + float(Main.args.turn)
		await RenderingServer.frame_post_draw
		var p := get_viewport().get_texture().get_image()
		var at := View.cam.unproject_position(hero().global_position + Vector3(0, 1.0, 0)) * (float(p.get_height()) / get_viewport().get_visible_rect().size.y)
		var w := int(p.get_height() * WIDE_) * 2
		var h := int(p.get_height() * 0.8)
		if im == null: im = Image.create_empty(w * 12, h, false, p.get_format())
		im.blit_rect(p, Rect2i(clampi(int(at.x) - w / 2, 0, p.get_width() - w), clampi(int(at.y) - int(h * 0.55), 0, p.get_height() - h), w, h), Vector2i(w * i, 0))
		await step(every)
	real = false
	im.resize(1980, int(1980.0 * im.get_height() / im.get_width()), Image.INTERPOLATE_LANCZOS)
	rows.append(im)
	names.append(n)
	want(hero().at.y > World.height(hero().at.x, hero().at.z) - 0.3 or hero().swim, "%s: he is on the ground" % n)

func _keep(n: String) -> void:
	if rows.is_empty(): return
	var high := 0
	for r in rows: high += r.get_height() + 3
	var im := Image.create_empty(rows[0].get_width(), high, false, rows[0].get_format())
	im.fill(Color.RED)
	var y := 0
	for r in rows:
		im.blit_rect(r, Rect2i(Vector2i.ZERO, r.get_size()), Vector2i(0, y))
		y += r.get_height() + 3
	im.save_png(out.path_join(n + ".png"))
	say("%s: %s" % [n, ", ".join(PackedStringArray(names))])

func _deep() -> Variant:
	for r in range(10, 900, 12): for i in 24:
		var x := sin(i * TAU / 24.0) * r + World.spot("start").x
		var z := cos(i * TAU / 24.0) * r + World.spot("start").z
		if World.water(x, z) - World.height(x, z) > 2.0: return Vector3(x, 0, z)
	return null
