extends Bot
## Each creature beside the hero: as it stands, as it comes, in the very moment its plain blow lands, in the moment each of its specials strikes, and as it lies. For the eye: is it the right size, are its feet on the ground, do blow and harm fall together?
## sh tools/play.sh looks C:/folder who=green_slime,wild_boar [on=old_bristleback] (a boss: in his own lair)      Owner: Curt.
## beside=1: only one picture of each, in its own land, he and it side by side with their faces to the eye: to be shown, not to be judged by (clock=10 weather=clear).

var struck := ""
var one_ := ""

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.lawless = true
	Ui.it.hud.unseen = true
	var at := World.spot("start")
	if Main.args.has("on"): at = Camps.lair(str(Main.args.on)).at
	Bus.it.hit.connect(func(s: Unit, u: Unit, _n: float, how: Dictionary) -> void: if u == Combat.hero and s is Mob: struck = str(how.get("id", "?")))
	for id: String in str(Main.args.get("who", "green_slime")).split(","):
		if Main.args.has("beside"):
			await _beside(id)
			continue
		await _one(id, Camps.lair(id).at if Mobs.is_boss(id) and not Main.args.has("on") and not Camps.lair(id).is_empty() else at)

func _snap(m: Mob, what: String) -> void:
	look_at_(m.at.x, m.at.z)
	side = [1.25, 0.2, clampf(m.d * 0.75 + m.tall * 1.3 + 1.5, 5.0, 24.0), m.d * 0.5]
	of_ = m
	await pic("%s_%s" % [one_, what])

## The whole of the creature and him in one picture, however large it is: the eye stands to one side of both and looks at the middle of them.
var of_: Mob
var eye_: Array = []
func _aside() -> void:
	if not eye_.is_empty():
		View.cam.global_transform = Transform3D(Basis.looking_at(eye_[1] - eye_[0]), eye_[0])
		View.cam.fov = 40.0
		Fig.look_from(View.cam.global_transform)
		return
	if of_ == null or not is_instance_valid(of_): return
	var h: Vector3 = hero().at
	var high := maxf(2.0, of_.air + of_.tall)
	var broad := of_.flat(h) + of_.r * 2.0 + 2.0
	var far := clampf(maxf(high * 1.7, broad * 0.9), 4.5, 34.0)
	var to := of_.at - h
	var a := atan2(to.x, to.z) + 1.25
	var at := (h + of_.at) * 0.5 + Vector3(0, high * 0.45, 0)
	var from := at + Vector3(sin(a) * far, high * 0.06, cos(a) * far)
	from.y = maxf(from.y, World.height(from.x, from.z) + 0.6)
	View.cam.global_transform = Transform3D(Basis.looking_at(at - from), from)
	View.cam.fov = 40.0
	Fig.look_from(View.cam.global_transform)

func _beside(id: String) -> void:
	var home := Vector3.INF
	for a: Dictionary in Zones.areas():
		if a.get("boss", "") == id or a.get("rare", {}).get("id", "") == id or a.get("mobs", []).any(func(q: Dictionary) -> bool: return q.id == id): home = Vector3(a.x, 0, a.z)
	if home == Vector3.INF: return say("!! %s lives nowhere" % id)
	Mobs.clear()
	await tp(home.x, home.z)
	warrior(Trial.level_of(id))
	await secs(2.0)
	var K := Mobs.kind(id)
	var rare := 1.25 if id.begins_with("rare_") else 1.0
	var tall: float = K.tall * K.scale * rare
	var wide: float = maxf(float(K.r) * 2.0, float(K.get("broad", 1.0))) * K.scale * rare
	var off := wide * 0.5 + 1.3
	var far := maxf(tall * 1.9, (off + wide) * 1.25) + 2.5
	# the freest place of the land, and the freest side to look at it from
	var best := -1.0
	var at := home
	var way := 0.0
	for i in 60:
		var a := i * 2.399963
		var p := home + Vector3(sin(a), 0, cos(a)) * sqrt(i / 60.0) * 45.0
		if not Camps.good(p.x, p.z, K.swims): continue
		p.y = World.height(p.x, p.z)
		for k in 12:
			var f := Vector3(sin(k * TAU / 12.0), 0, cos(k * TAU / 12.0))
			var e := p + f * far
			var s := Vector3(f.z, 0, -f.x)
			var n := 1.0 - absf(World.height(e.x, e.z) - p.y) * 0.25
			for c: float in [-off - wide * 0.4, -off * 0.5, 0.0, off * 0.5, off + wide * 0.4]: n += World.clear(e + Vector3(0, 1.5, 0), p + s * c + Vector3(0, 1.0, 0), true)
			if n > best:
				best = n
				at = p
				way = k * TAU / 12.0
	var f := Vector3(sin(way), 0, cos(way))
	var s := Vector3(f.z, 0, -f.x)
	await tp(at.x + s.x * off, at.z + s.z * off)
	hero().place(hero().at, way - 0.35)
	var m := Mobs.spawn(id, at - s * off * 0.6, Trial.level_of(id)) as Mob
	m.quiet = true
	m.yaw = way + 0.45
	m.home_yaw = m.yaw
	m.face = m.yaw
	await secs(3.2)
	if Trial.wears(id) != "": say("!! %s %s" % [id, Trial.wears(id)])
	eye_ = [at + f * far + Vector3(0, tall * 0.55 + 0.4, 0), at + Vector3(0, maxf(1.0, tall * 0.48), 0)]
	await pic(id)
	eye_ = []
	say("%-18s in its land, %.2f m" % [id, m.tall])

func _straw() -> void:
	var h := Combat.hero
	h.hp = h.hp_max
	h.dead = false
	h.auras = h.auras.filter(func(a: Dictionary) -> bool: return a.id == "straw")

func _back(m: Mob, metres: float, at: Vector3) -> void:
	m.stop_move(true)
	m.fig.free_one()
	m.blow = {}
	m.vel = Vector2.ZERO
	await tp(at.x, at.z)
	var p := Trial.before(metres)
	m.at = Vector3(p.x, World.floor_at(p.x, p.z, p.y + 2.0), p.z)
	m.yaw = m.yaw_to(Hero.it.at)
	m.face = m.yaw
	m.d = metres

func _one(id: String, at: Vector3) -> void:
	one_ = id
	Mobs.clear()
	Lies.clear()
	await tp(at.x, at.z)
	warrior(Trial.level_of(id))
	var h := Combat.hero
	h.auras.clear()
	Combat.lay(h, {"id": "straw", "undying": true, "hidden": true})
	var big: float = Mobs.kind(id).r
	var m := Mobs.spawn(id, Trial.before(2.0 + big), Trial.level_of(id)) as Mob
	if m == null: return say("!! %s: nobody comes" % id)
	if Trial.wears(id) != "" or Models.has("mobs/" + id) and not m.fig is MobFig.Glb: say("!! %s %s" % [id, Trial.wears(id) if Trial.wears(id) != "" else "is a stand-in, and there is a figure"])
	m.quiet = true
	m.yaw = m.yaw_to(h.at)
	m.face = m.yaw
	await secs(0.8)
	await _snap(m, "0")
	var foot := m.at.y - World.floor_at(m.at.x, m.at.z, m.at.y + 0.5)
	# it comes
	await _back(m, 13.0, at)
	m.quiet = false
	for q: String in m.cd: m.cd[q] = 99.0
	Minds.begin(m)
	var t := 0.0
	while t < 3.0 and (m.d > 7.0 or m.vel.length() < 1.5):
		await step()
		t += F
	await _snap(m, "1")
	# its plain blow
	struck = ""
	var told := 0.0
	t = 0.0
	if m.K.way in ["ranged", "caster"] and m.rank != "boss": await _back(m, 1.6 + big, at)
	while t < 7.0 and not (struck == "swing" and not m.blow.is_empty()):
		await step()
		_straw()
		t += F
		for q: String in m.cd: m.cd[q] = 99.0
		if not m.blow.is_empty(): told = m.blow.at
		if m.K.way in ["ranged", "caster"] and m.blow.is_empty() and m.move == null and m.d < 2.6 + big: m.begin_swing()
	await _snap(m, "2")
	say("%-18s %.2f m, stands %.2f over the ground, comes with %s at %.1f m/s, %s after %.2f s" % [id, m.tall, foot, m.fig.now, m.K.run, "strikes" if struck == "swing" else "!! never strikes", told])
	# its specials
	for s: Dictionary in m.specials:
		var from: Array = s.get("from", [0.0, 14.0])
		await _back(m, clampf((float(from[0]) + minf(float(from[1]), 12.0)) * 0.5, 1.2 + big, 9.0), at)
		for q: String in m.cd: m.cd[q] = 99.0
		m.set_st("fight")
		m.pause = 99.0
		m._seen_t = 0.0
		await step()
		if s.kind == "heal": m.hp = m.hp_max * 0.4      # it heals only what is hurt
		if s.get("behind", false):
			m.yaw = m.yaw_to(h.at) + PI
			m.face = m.yaw
		struck = ""
		var mine := {}
		if not Minds.start(m, s, h):
			say("   !! %s does not begin" % s.id)
			continue
		mine = {"t": 0.0}
		t = 0.0
		while t < 9.0 and m.move and not struck.ends_with(str(s.id)):
			await step()
			_straw()
			t += F
		await _snap(m, "3" + str(s.id))
		say("   %-18s %s %.2f s, movement %s" % [s.id, "strikes at" if struck.ends_with(str(s.id)) else "ends without a blow at", t, m.fig.now])
		await secs(1.0)
	Combat.fell(m, h, {"id": "swing"})
	await secs(maxf(1.3, m.fig.long("death")))
	await _snap(m, "4")
	await secs(0.3)
