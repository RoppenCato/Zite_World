extends Bot
## The little dragon beside him (src/combat/dawnling.gd). pics=1: a picture of each habit as the player sees it. Else some `minutes` of play with it, by the clock and not by the eye: on roads, in fights, on a mount, in the water, up a stair, at a waystone,
## asleep, through a save and a load, fallen and risen; every frame is asked whether it stood before him or his target, in a wall, under the ground, whether it woke anybody, and what share of the harm was its own.
##     sh tools/play.sh dawnling C:/folder pics=1        FLAGS=--headless M=900 sh tools/play.sh dawnling C:/folder minutes=60      Owner: Curt.

var frames := 0
var does := {}
var before_him := 0
var before_foe := 0
var foe_frames := 0
var in_eye := 0
var in_wall := 0
var under := 0
var far_ := 0
var leaps := 0
var worst := {}
var was := Vector3.INF
var asleep := {}                 ## who was at peace a frame ago
var woke := 0
var his := 0.0
var its := 0.0
var by := {}
var struck_it := 0
var gone := 0
var watches := false
var _said := false

func step(n := 1) -> void:
	for i in n:
		await super.step(1)
		if watches: _watch()

func _watch() -> void:
	asleep = {}
	for u in Mobs.list: if not u.in_fight: asleep[u] = true
	var d := Dawnling.it
	if d == null:
		gone += 1
		was = Vector3.INF
		return
	frames += 1
	does[d.does] = int(does.get(d.does, 0)) + 1
	var h := Combat.hero
	var e := View.cam.global_position
	var p := d.chest()
	if not d.does in ["shoulder", "sleeps", "mourns"]:
		if _line(p, e, h.at + Vector3(0, 1.1, 0)) < 0.38:
			before_him += 1
			worst["him " + d.does] = int(worst.get("him " + d.does, 0)) + 1
		if Combat.target and h.in_fight and Combat.target.far(h) < 30.0:
			foe_frames += 1
			if _line(p, e, Combat.target.chest()) < 0.38:
				before_foe += 1
				worst["foe " + d.does] = int(worst.get("foe " + d.does, 0)) + 1
		if World.push(d.at, 0.05).distance_to(d.at) > 0.03: in_wall += 1
		if d.at.y < World.height(d.at.x, d.at.z) - 0.02 or d.at.y < World.water(d.at.x, d.at.z): under += 1
	if p.distance_to(e) < 0.8 and d._fades < 0.5: in_eye += 1
	if d.at.distance_to(h.at) > 14.0 and d.does != "fights": far_ += 1
	if was != Vector3.INF and d.at.distance_to(was) > 0.9 and d._fades < 0.8:
		leaps += 1
		worst["leap " + d.does] = int(worst.get("leap " + d.does, 0)) + 1
		if leaps < 9: say("   it leapt from %s to %s while it %s; he at %s, eye %s" % [was, d.at, d.does, h.at, e])
	if not d.at.is_finite(): want(false, "it is somewhere: %s" % d.does)
	was = d.at

## How near p comes to the line from a to b, only before b and not at the eye.
func _line(p: Vector3, a: Vector3, b: Vector3) -> float:
	var u := b - a
	var t := (p - a).dot(u) / u.length_squared()
	return p.distance_to(a + u * t) if t > 0.03 and t < 0.97 else INF

func _hit(src: Unit, dst: Unit, n: float, how: Dictionary) -> void:
	if dst == Dawnling.it and dst != null: struck_it += 1
	if src != Combat.hero: return
	var own := str(how.id).begins_with("m_dragon")
	if own:
		its += n
		by[how.school] = float(by.get(how.school, 0.0)) + n
		if asleep.has(dst): woke += 1
	else: his += n

func play() -> void:
	Save.began = true
	Mobs.lawless = false
	magician(int(Main.args.get("level", "40")), true, "uncommon")
	Sheet.gain_skill("m_dragon")
	Bus.it.hit.connect(_hit)
	if Main.args.has("pics"): await _pics()
	else: await _hour()

# ---------------------------------------------------------------- what he sees of it

func _snap(n: String) -> void: await pic(n)

func _pics() -> void:
	World.at_hour(10.0)
	await tp(84, 1281, 107, 1280)
	await secs(1.0)
	Combat.use("m_dragon")
	await secs(0.35)
	await _snap("01_comes")
	await secs(2.0)
	want(Dawnling.it != null, "it is there")
	await _snap("02_beside")
	hold("forward")
	await secs(1.6)
	await _snap("03_runs")
	Dawnling.it._begins("loops")
	for i in 4:
		await secs(0.26)
		await _snap("04_loop_%d" % i)
	let("forward")
	await secs(2.5)
	Dawnling.it._next_chase = 0.0
	await secs(3.5)
	await _snap("05_butterfly")
	await until(func() -> bool: return Dawnling.it.does == "shoulder", 40.0)
	await secs(3.0)
	await _snap("06_shoulder")
	side = [0.5, 0.6, 3.0]
	await _snap("07_shoulder_near")
	side = []
	act("sit")
	await secs(4.0)
	await _snap("08_sleeps")
	side = [-0.5, 0.7, 3.6, 0.4]
	await _snap("09_sleeps_near")
	side = []
	act("sit")
	await secs(1.0)
	Bus.it.level_up.emit(Sheet.level)
	for i in 3:
		await secs(0.25)
		await _snap("10_somersault_%d" % i)
	for q: Array in [["fire", "m_fireball"], ["frost", "m_frostbolt"], ["thunder", "m_thunderbolt"]]:
		Mobs.clear()
		var l := [_mob("mountain_troll", 11.0, 0.0), _mob("mountain_troll", 13.0, 3.5)]
		Combat.aim_at(l[0])
		Combat.use(q[1])
		await until(func() -> bool: return Dawnling.it.does == "fights" and Dawnling.it._breathes > 1.5, 8.0)
		await secs(0.32)
		await _snap("11_breath_" + q[0])
		for m: Unit in l: Combat.harm(Combat.hero, m, 1e7)
		await secs(1.0)
	Mobs.clear()
	Combat.let_go()
	await secs(1.0)

	Mounts.owned["mount_moonstag"] = true
	Folk.mount("any")
	await secs(2.0)
	hold("forward")
	await secs(2.0)
	await _snap("12_rides")
	let("forward")
	Folk.mount("")
	await secs(1.5)
	var f := Vector3(sin(main.view.yaw), 0, cos(main.view.yaw))
	Dawnling.hatches(hero().at + f * 3.0 + Vector3(0, 1.0, 0))
	for i in 5:
		await secs(0.25 if i == 0 else 0.75)
		await _snap("13_hatches_%d" % i)
	await secs(3.0)
	await _snap("14_his")
	say("known %s, bar %s, share %.2f" % [Sheet.known.get("m_dragon"), Sheet.bar.find("m_dragon"), its / maxf(1.0, his + its)])

func _mob(id: String, metres: float, aside: float) -> Mob:
	var f := Vector3(sin(main.view.yaw), 0, cos(main.view.yaw))
	var m := Mob.new(id, hero().at + f * metres + Vector3(-f.z, 0, f.x) * aside, Sheet.level)
	Mobs.add(m)
	return m

# ---------------------------------------------------------------- a long evening with it

func _hour() -> void:
	var minutes := float(Main.args.get("minutes", "60"))
	await tp(84, 1281, 107, 1280)
	Combat.use("m_dragon")
	await secs(1.0)
	want(Dawnling.it != null, "it is there")
	watches = true
	var rounds := 0
	while played < minutes * 60.0:
		rounds += 1
		for what: String in ["_road", "_fights_one", "_stands", "_rides_out", "_swims", "_stair", "_town", "_boss_", "_falls_", "_saves"]:
			if played > minutes * 60.0 and rounds > 1: break
			Mobs.peace = what in ["_road", "_stands", "_rides_out", "_swims", "_stair", "_town"]
			was = Vector3.INF
			await call(what)
			let("forward")
	watches = false
	var F_ := F
	var F := maxf(1.0, frames)
	var l := does.keys()
	l.sort_custom(func(a: String, b: String) -> bool: return does[a] > does[b])
	say("%.0f minutes with it (%d rounds): %s" % [frames * F_ / 60.0, rounds, ", ".join(l.map(func(k: String) -> String: return "%s %.1f %%" % [k, 100.0 * does[k] / F]))])
	say("not there: %d frames; before him %.2f %%, before his target %.2f %%, at the eye %.2f %%, in a wall %.2f %%, under ground or water %d, left behind %d, sudden leaps %d; %s" % [gone, 100.0 * before_him / F, 100.0 * before_foe / maxf(1.0, foe_frames), 100.0 * in_eye / F, 100.0 * in_wall / F, under, far_, leaps, str(worst)])
	say("its share of the harm %.1f %% (%s); woke %d; was struck %d times" % [100.0 * its / maxf(1.0, his + its), str(by), woke, struck_it])
	want(before_him < F * 0.01, "it does not stand before him")
	want(before_foe < maxf(1.0, foe_frames) * 0.02, "nor before whom he fights")
	want(in_wall < F * 0.01 and under == 0, "it is in no wall, and over the ground and the water")
	want(woke == 0 and struck_it == 0, "it wakes nobody and nobody strikes it")
	want(leaps == 0 and far_ < F * 0.01, "it neither jumps nor stays behind")

func _road() -> void:
	for p: Vector2 in [Vector2(19, 1294), Vector2(-46, 1298), Vector2(19, 1294), Vector2(107, 1280)]: await go(p.x, p.y, 3.0, 40.0)
func _fights_one() -> void:
	for id: String in ["mountain_troll", "harpy", "stone_golem", "kobold_candler"]:
		Mobs.clear()
		Combat.hero.hp = Combat.hero.hp_max
		Combat.hero.power = Combat.hero.power_max
		for i in 4: _mob(id, 14.0 + 2.0 * i, (i - 1) * 6.0)
		_mob(id, 45.0, 20.0)      # one who is at peace, far off
		await fight(60.0)
		await secs(2.0)
	Mobs.clear()
func _stands() -> void:
	var g := Vector2(-154, 1297)      # on the meadow
	for i in 400:
		if Dawnling._meadow(Vector3(g.x, World.height(g.x, g.y), g.y)): break
		g = Vector2(-154, 1297) + Vector2.from_angle(i * 2.4) * sqrt(i) * 4.0
	await tp(g.x, g.y)
	World.at_hour(10.0)
	await secs(1.0)
	if not _said: say("he stands on %s" % World.ground(hero().at.x, hero().at.z))
	_said = true
	for i in 60:      # he looks about
		main.view.yaw += 0.35 * sin(i * 0.7)
		await secs(1.0)
	act("sit")
	await secs(12.0)
	act("sit")
	await secs(3.0)
func _rides_out() -> void:
	Mounts.owned["mount_moonstag"] = true
	await secs(6.0)
	Folk.mount("any")
	await secs(2.0)
	want(Mounts.on != "", "he rides")
	for p: Vector2 in [Vector2(-46, 1298), Vector2(107, 1280), Vector2(300, 960), Vector2(107, 1280)]: await go(p.x, p.y, 5.0, 60.0)
	Folk.mount("")
func _swims() -> void:
	var at := _lake()
	if at == Vector3.INF: return say("no water found")
	await tp(at.x, at.z)
	for i in 8:
		main.view.yaw += 0.8
		hold("forward")
		await secs(3.0)
func _lake() -> Vector3:
	for r in range(20, 700, 20):
		for i in 24:
			var a := TAU * i / 24.0
			var p := Vector2(84 + sin(a) * r, 1281 + cos(a) * r)
			if World.water(p.x, p.y) > World.height(p.x, p.y) + 2.0: return Vector3(p.x, 0, p.y)
	return Vector3.INF
func _stair() -> void:
	await tp(0, 0)      # Aurenhal: stairs, walls and lanes
	for p: Vector2 in [Vector2(4, 72), Vector2(-48, 76), Vector2(0, 20), Vector2(40, -30), Vector2(0, 0)]: await go(p.x, p.y, 4.0, 30.0)
func _town() -> void:
	await tp(-66, 1288)
	for p: Vector2 in [Vector2(-48, 1287), Vector2(-46, 1298), Vector2(-69, 1273), Vector2(-53, 1275)]:
		await go(p.x, p.y, 3.0, 20.0)
		await secs(4.0)
func _boss_() -> void:
	await tp(84, 1281, 107, 1280)
	Mobs.clear()
	Combat.hero.hp = Combat.hero.hp_max
	var b := _mob("mountain_troll", 12.0, 0.0)
	Bus.it.boss_began.emit(b)
	await step(2)
	want(Dawnling.it != null and Dawnling.it.does == "hides", "it hides from a boss")
	await fight(30.0)
	Mobs.clear()
func _falls_() -> void:
	Combat.harm(_mob("mountain_troll", 6.0, 0.0), Combat.hero, 1e7, {"sure": true})
	await secs(3.0)
	want(Combat.hero.dead and Dawnling.it != null and Dawnling.it.does == "mourns", "it sits by him when he has fallen")
	Mobs.clear()
	Combat.rise(Vector3(-66, 0, 1288))
	await secs(2.0)
	want(Dawnling.it != null and Dawnling.it.at.distance_to(hero().at) < 6.0, "and is there when he rises elsewhere")
func _saves() -> void:
	watches = false
	Dawnling.christen("Pip")
	Save.write(3)
	Combat.use("m_dragon")
	await secs(3.0)
	want(Dawnling.it == null and not Combat.hero.has("m_dragon"), "the spell sends it off")
	want(Save.read(3), "a save is read")
	await secs(1.0)
	want(Dawnling.it != null and Dawnling.says_name() == "Pip", "and it is there again, by its name")
	await secs(1.0)
	was = Vector3.INF
	watches = true
