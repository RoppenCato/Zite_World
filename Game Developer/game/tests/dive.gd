extends Bot
## ALL he dives: Ctrl takes him under, Space up, and he swims the way he looks; the eye goes with him and never leaps; twenty seconds, then he rises by himself and is none the worse; with Gillwater no end to
## it; the bottom, a shore, a save; and every chest under water: is it to be reached, and in how long? Owner: Neil.        T=600 MOST=580 sh tools/play.sh dive C:/folder        pics=1  at=x,z  corners=1: only whether the eye has room among rocks

var L := Vector2.INF
var deep := 0.0

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.clear()
	warrior(30)
	for id: String in ["elixir_gillwater", "elixir_tiny_tea"]: Sheet.give(Items.make(id), 3)
	_finds()
	if not want(L != Vector2.INF, "there is deep water (%.1f m, at %.0f, %.0f)" % [deep, L.x, L.y]): return
	if Main.args.has("corners"):
		await _corners()
		return
	await _down()
	if Main.args.has("trace"): return
	await _looks()
	await _breath()
	await _gills()
	await _shore()
	await _kept()
	await _chests()
	await _corners()

## A place with twelve metres of water or so, and room about it.
func _finds() -> void:
	if Main.args.has("at"):
		var q := str(Main.args.at).split(",")
		L = Vector2(float(q[0]), float(q[1]))
		deep = World.water(L.x, L.y) - World.height(L.x, L.y)
		return
	var best := INF
	for i in range(-1480, 1480, 20): for j in range(-1480, 1480, 20):
		var d := World.water(i, j) - World.height(i, j)
		if d < 7.0 or d > 25.0: continue
		var least := INF
		for k in 8:
			var p := Vector2(i, j) + Vector2.from_angle(k * TAU / 8.0) * 15.0
			least = minf(least, World.water(p.x, p.y) - World.height(p.x, p.y))
		if least < 5.0 or absf(d - 12.0) >= best: continue
		best = absf(d - 12.0)
		L = Vector2(i, j)
		deep = d

func _lies() -> float: return World.water(hero().at.x, hero().at.z) - hero().at.y      ## how deep his feet are

func _there() -> void:
	for n: String in ["dive", "jump", "forward"]: let(n)
	tp(L.x, L.y)
	main.view.pitch = 0.24
	await secs(1.2)

## So long: the eye's worst step in one frame, and whether it ever hung in the water's face.
func _watch(s: float) -> Dictionary:
	var o := {"worst": 0.0, "wet": 0.0, "far": 0.0}
	var was := View.cam.global_position
	var his := hero().at
	for i in roundi(s / F):
		await step()
		var e := View.cam.global_position
		var w := (e - was).distance_to(hero().at - his)
		o.worst = maxf(o.worst, w)
		if Main.args.has("trace"): say("      %2d: %.2f  eye %.2f over the water, %.2f off, he %.2f under, below %.2f, y %.2f" % [i, w, e.y - World.water(e.x, e.z), main.view.got, _lies(), hero().below, main.view.y - World.water(e.x, e.z)])
		was = e
		his = hero().at
		o.far = maxf(o.far, e.distance_to(his))
	o.wet = World.water(was.x, was.z) - was.y
	return o

func _down() -> void:
	await _there()
	var hp := Combat.hero.hp
	want(hero().swim and not hero().under and absf(_lies() - 1.18) < 0.12, "he swims at the top (%.2f)" % _lies())
	if Main.args.has("pics"): await pic("top")
	hold("dive")
	var w := await _watch(0.35)
	if Main.args.has("pics"): await pic("through")
	var w2 := await _watch(1.65)
	want(hero().under and _lies() > 4.0, "Ctrl takes him under (%.1f m in two seconds)" % _lies())
	want(w2.wet > 0.2, "and the eye goes with him (%.2f m under)" % w2.wet)
	want(maxf(w.worst, w2.worst) < 0.42, "it does not leap (%.3f m a frame at most, beside his own way)" % maxf(w.worst, w2.worst))
	if Main.args.has("pics"): await pic("down")
	let("dive")
	await secs(1.0)
	var y := hero().at.y
	await secs(1.0)
	want(absf(hero().at.y - y) < 0.15, "he hangs where he is (%.2f)" % (hero().at.y - y))
	if Main.args.has("pics"): await pic("hangs")
	hold("jump")
	await until(func() -> bool: return _lies() < 2.2, 8.0)
	w2 = await _watch(1.0)
	let("jump")
	want(w2.worst < 0.42, "nor on the way up (%.3f m)" % w2.worst)
	w = await _watch(1.0)
	want(not hero().under and hero().swim and absf(_lies() - 1.18) < 0.3, "Space takes him up again (%.2f)" % _lies())
	want(w.wet < 0.0, "and the eye is in the air (%.2f)" % w.wet)
	want(Combat.hero.hp >= hp and Combat.hero.share() == 1.0, "he is none the worse")

func _looks() -> void:
	await _there()
	hold("dive")
	await secs(0.8)
	let("dive")
	main.view.pitch = 0.9
	hold("forward")
	await secs(1.0)
	var a := hero().at
	await secs(1.0)
	want(hero().at.y < a.y - 1.0 and dist(a.x, a.z) > 1.0, "he swims down where he looks down (%.1f m, and %.1f on)" % [a.y - hero().at.y, dist(a.x, a.z)])
	if Main.args.has("pics"): await pic("looks_down")
	main.view.pitch = 0.24
	await secs(0.6)
	a = hero().at
	await secs(1.0)
	want(absf(hero().at.y - a.y) < 0.35 and dist(a.x, a.z) > 2.4, "straight on where he looks straight on (%.2f up, %.1f on)" % [hero().at.y - a.y, dist(a.x, a.z)])
	if Main.args.has("pics"): await pic("straight")
	main.view.pitch = -0.6
	await secs(0.6)
	a = hero().at
	await secs(1.0)
	want(hero().at.y > a.y + 0.8 or not hero().under, "and up where he looks up (%.1f m)" % (hero().at.y - a.y))
	if Main.args.has("pics"): await pic("looks_up")
	let("forward")
	main.view.pitch = 0.24

func _breath() -> void:
	await _there()
	var hp := Combat.hero.hp
	Snd.heard.clear()
	hold("dive")
	var t := 0.0
	while not hero().spent and t < 30.0:
		await step()
		t += F
		if Main.args.has("pics"):
			if absf(t - Hero.BREATH * 0.45) < F * 0.6: await pic("half")
			if absf(t - Hero.BREATH * 0.87) < F * 0.6: await pic("few")
	want(absf(t - Hero.BREATH) < 0.5, "his breath lasts %.1f s" % t)
	want(hero().at.y >= World.height(hero().at.x, hero().at.z) - 0.02, "he did not go through the bottom (%.2f over it)" % (hero().at.y - World.height(hero().at.x, hero().at.z)))
	var from := _lies()
	t = 0.0
	while hero().under and t < 20.0:
		await step()
		t += F
	want(not hero().under and t < from / 2.5 + 1.0, "then he rises by himself, though Ctrl is held: %.1f m in %.1f s" % [from, t])
	let("dive")
	await secs(1.8)
	want(Combat.hero.hp >= hp and not Combat.hero.dead, "nobody drowns")
	if not Snd.muted:
		var L_ := ["water_dive", "water_low", "water_rise", "water_breath"].filter(func(n: String) -> bool: return not n in Snd.heard)
		want(L_.is_empty() and Snd.it.beds.has("water_under"), "heard: the plunge, his heart, the water off him, the first breath (missing: %s)" % ", ".join(L_))
	want(hero().breath == Hero.BREATH and not hero().spent, "and he has his breath again (%.1f)" % hero().breath)

func _gills() -> void:
	await _there()
	want(Combat.use("potion:elixir_gillwater"), "Gillwater")
	await secs(1.0)
	hold("dive")
	await secs(3.0)
	let("dive")
	await secs(32.0)
	want(hero().under and not hero().spent and hero().breath == Hero.BREATH, "after 35 seconds he is still down there (%.1f m)" % _lies())
	if Main.args.has("pics"): await pic("gills")
	Combat.lift(Combat.hero, "gills")
	await secs(3.0)
	want(hero().under and absf(hero().breath - Hero.BREATH + 3.0) < 0.5, "when it is over he has one breath left, and not none (%.1f)" % hero().breath)

## Along the bottom to the shore: he comes to stand, and walks out.
func _shore() -> void:
	var best := Vector2.INF
	for r in range(6, 240, 3):
		for k in 48:
			var p := L + Vector2.from_angle(k * TAU / 48.0) * float(r)
			if World.water(p.x, p.y) >= World.height(p.x, p.y) - 0.3: continue
			var steep := 0.0      # a beach, no sunken cliff
			for i in range(1, r * 2): steep = maxf(steep, absf(World.height(lerpf(p.x, L.x, i / (r * 2.0)), lerpf(p.y, L.y, i / (r * 2.0))) - World.height(lerpf(p.x, L.x, (i - 1) / (r * 2.0)), lerpf(p.y, L.y, (i - 1) / (r * 2.0)))) * 2.0)
			if steep < 0.75:
				best = p
				break
		if best != Vector2.INF: break
	if best == Vector2.INF: return say("    (no shore within reach)")
	var from := L
	for i in 200:      # from where it is about four metres deep
		var p := best.lerp(L, i / 200.0)
		if World.water(p.x, p.y) - World.height(p.x, p.y) > 4.0:
			from = p
			break
	tp(from.x, from.y)
	await secs(1.0)
	hold("dive")
	await secs(1.2)
	hold("forward")
	var t := 0.0
	var stood := false
	while t < 40.0 and not stood:
		look_at_(best.x, best.y)
		await step()
		t += F
		stood = not hero().swim and hero().ground
		if Main.args.has("pics") and absf(t - 1.0) < F * 0.6: await pic("shore")
	let("dive")
	var g := World.height(hero().at.x, hero().at.z)
	want(stood and not hero().under and hero().at.y >= g - 0.02, "along the bottom he comes out on his feet (%.1f s)" % t)
	await secs(2.0)
	let("forward")
	want(hero().below == 0.0 and absf(hero().fig.rotation.x) < 0.1, "and stands upright (%.2f)" % hero().fig.rotation.x)

func _kept() -> void:
	await _there()
	hold("dive")
	await secs(2.0)
	let("dive")
	Save.write(3)
	await secs(3.0)
	want(Save.read(3), "the save is read")
	await secs(1.5)
	want(hero().swim and not hero().under and absf(_lies() - 1.18) < 0.3 and hero().breath == Hero.BREATH, "who was saved under water comes to it at the top, with all his breath (%.2f)" % _lies())

## Every chest that lies under water: he dives over it, swims to it, opens it and is up again. How long was he under?
func _chests() -> void:
	var l: Array = []
	for s: Dictionary in Finds.spots(): if s.kind == "sunken": l.append({"id": s.id, "at": Vector3(float(s.x), float(s.y), float(s.z))})
	want(l.size() >= 12, "there are chests to dive for")
	say("    %d chests under water" % l.size())
	var one_ := 0
	for q: Dictionary in l:
		var deep := World.water(q.at.x, q.at.z) - float(q.at.y)
		var t := await _to(q)
		if t > 0.0: one_ += 1
		else:      # too deep for one breath: Gillwater is for that
			Sheet.give(Items.make("elixir_gillwater"))
			Combat.use("potion:elixir_gillwater")
			t = await _to(q)
			Combat.lift(Combat.hero, "gills")
			await secs(2.5)
		want(t > 0.0, "%s, %.0f m down: reached in %.0f s" % [q.id, deep, t])
	if l: say("    %d of %d in one breath" % [one_, l.size()])

## Straight down to it from the top: the seconds until his hand is on it, 0 if his breath does not last.
func _to(q: Dictionary) -> float:
	tp(q.at.x, q.at.z)
	await secs(2.0)
	var t := 0.0
	hold("dive")
	while Folk.near().get("id", "") != q.id and not hero().spent and t < 40.0:
		await step()
		t += F
	let("dive")
	var got := not hero().spent and t < 40.0
	hold("jump")
	var u := 0.0
	while hero().under and u < 40.0:
		await step()
		u += F
	let("jump")
	await secs(1.0)
	return t if got else 0.0

## By every chest, among the rocks of the bottom, he is turned right round: he is not in the way of the eye, and stands on the glass.
func _corners() -> void:
	var bad := 0
	var all := 0
	var lost := 0
	var worst := [INF, ""]
	for s: Dictionary in Finds.spots():
		if s.kind != "sunken": continue
		for side: Vector2 in [Vector2(0, 8), Vector2(-3, 0)]:
			tp(float(s.x) + side.x, float(s.z) + side.y)
			if World.water(hero().at.x, hero().at.z) - World.height(hero().at.x, hero().at.z) < 3.0: continue
			await secs(0.6)
			hold("dive")
			hero().breath = Hero.BREATH
			await secs(clampf((World.water(hero().at.x, hero().at.z) - World.height(hero().at.x, hero().at.z) - 2.0) / 3.0, 0.4, 8.0))
			let("dive")
			await secs(0.6)
			for k in 16:
				for i in 9:
					main.view.yaw = wrapf(main.view.yaw + TAU / 16.0 / 9.0, -PI, PI)
					hero().breath = Hero.BREATH
					await step()
				await secs(0.3)
				var c: Vector3 = main.view.cam.global_position
				var on: Vector2 = main.view.cam.unproject_position(hero().at + Vector3(0, 1.0, 0)) / get_viewport().get_visible_rect().size
				var off := c.distance_to(Geometry3D.get_closest_point_to_segment(c, hero().at + Vector3(0, 0.3, 0), hero().at + Vector3(0, 1.75, 0)))
				all += 1
				var wrong := on.x < 0.1 or on.x > 0.9 or on.y < 0.0 or off < (1.0 if on.y < 0.95 else 0.7)      # over his head it may be nearer: he is below the glass then
				if not Rect2(Vector2.ZERO, Ui.size()).grow(-40.0).has_point(Dive._ring._at): lost += 1
				if wrong:
					bad += 1
					say("    %s, %.0f, %.0f, %.0f degrees: %.2f m, at %.2f, %.2f of the glass, %.1f m deep" % [s.id, hero().at.x, hero().at.z, rad_to_deg(main.view.yaw), off, on.x, on.y, _lies()])
				if off < worst[0]: worst = [off, "%s, %.0f, %.0f, looking %.0f degrees, he stands at %.2f, %.2f of the glass" % [s.id, hero().at.x, hero().at.z, rad_to_deg(main.view.yaw), on.x, on.y]]
				if wrong and Main.args.has("pics") and bad < 8: await pic("corner%d" % bad)
	want(bad * 200 < all, "with rocks about him the eye has room (%d of %d not; the nearest %.2f m: %s)" % [bad, all, worst[0], worst[1]])
	want(lost == 0, "and his breath can be seen (%d times not)" % lost)
