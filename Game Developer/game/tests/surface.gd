extends Bot
## ALL he fights in deep water: at the surface as on land, both classes, against a beast of the land and one that lives in water; every ability he has; a charge and a leap neither from it nor into it, and it is said;
## and dived he neither strikes nor is struck. Owner: Neil.        FLAGS=--headless T=900 MOST=880 sh tools/play.sh surface C:/folder [at=x,z] [only=fights,skills,leaps,dived]

var L := Vector2(-1010, 940)      ## the Moonpool, where Ross' warrior drowned under a wolf
var dry := Vector2.INF
var said := []
var hits := []                    ## [who, whom, n, id]
var used := {}

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.clear()
	Bus.it.refused.connect(func(t: String) -> void: said.append(t))
	Bus.it.hit.connect(func(s: Unit, d: Unit, n: float, how: Dictionary) -> void: hits.append([s, d, n, how.id]))
	Bus.it.used.connect(func(id: String) -> void: used[id] = true)
	if Main.args.has("at"):
		var q := str(Main.args.at).split(",")
		L = Vector2(float(q[0]), float(q[1]))
	else: _deepest()
	if not want(_dry(), "dry and level ground outside every town, at %.0f, %.0f" % [dry.x, dry.y]): return
	if not want(_deep(L) > 2.2, "deep water at %.0f, %.0f: %.1f m" % [L.x, L.y, _deep(L)]): return
	for n: String in ["fights", "skills", "leaps", "dived"]:
		if not Main.args.has("only") or n in str(Main.args.only).split(","): await call("_" + n)

func _deep(p: Vector2) -> float: return World.water(p.x, p.y) - World.height(p.x, p.y)

## Round the place that was named, where it is deepest.
func _deepest() -> void:
	var best := L
	for i in range(-24, 25, 2): for j in range(-24, 25, 2):
		var p := L + Vector2(i, j)
		if _deep(p) > _deep(best): best = p
	L = best

## The nearest level ground by the water: not in a town, where a beast leaves him.
func _dry() -> bool:
	for far in range(30, 260, 6): for k in 24:
		var p := L + Vector2.from_angle(k * TAU / 24.0) * far
		if not Zones.hub_at(p.x, p.y).is_empty(): continue
		var h := World.height(p.x, p.y)
		var ok := true
		for i in 16:
			var q := p + Vector2.from_angle(i * TAU / 8.0) * (5.0 if i < 8 else 11.0)
			var y := World.height(q.x, q.y)
			if absf(y - h) > 1.0 or World.water(q.x, q.y) > y - 0.2 or World.push(Vector3(q.x, y, q.y), 0.5).distance_to(Vector3(q.x, y, q.y)) > 0.01: ok = false
		if not ok: continue
		dry = p
		return true
	return false

func _anew(cls: String, level: int, wet: bool, two := true) -> void:
	for n: String in ["forward", "dive", "jump"]: let(n)
	Mobs.clear()
	for u: Unit in Combat.others.duplicate(): if u is PracticeDummy: (u as PracticeDummy).gone()
	_be(cls, level, two, "rare")
	Does.let_go()
	Combat.target = null
	for a in Combat.hero.auras.duplicate(): Combat.lift(Combat.hero, a.id)
	var p := L if wet else dry
	await tp(p.x, p.y)
	await secs(1.0)
	hits.clear()
	said.clear()
	used.clear()

func _struck() -> int: return hits.filter(func(q: Array) -> bool: return q[1] == Combat.hero and q[2] > 0.0).size()
func _strikes() -> int: return hits.filter(func(q: Array) -> bool: return q[0] == Combat.hero and q[2] > 0.0).size()

# ---------------------------------------------------------------- the same fight on land and in the water

func _fights() -> void:
	for cls: String in ["warrior", "magician"]: for id: String in ["enchanted_wolf", "giant_leech"]:
		var o := {}
		for wet: bool in [false, true]:
			await _anew(cls, 10, wet)
			await until(func() -> bool: return not Combat.hero.in_fight, 12.0)
			await secs(3.0)
			Combat.hero.hp = Combat.hero.hp_max
			hits.clear()
			Combat.dice.seed = 11
			var m := Trial.mob(id, 6.0, 11) as Mob
			if wet: want(hero().swim and hero()._stowed, "%s, %s: he swims, and what he holds hangs on his back" % [cls, id])
			Minds.begin(m)
			var r := await fight(60.0)
			r.struck = _struck()
			r.strikes = _strikes()
			r.gone = not m.dead and not m.in_fight
			o[wet] = r
			if not wet: want(r.fell > 0 and r.struck > 0, "%s against %s: on land they come to blows, and it falls" % [cls, id])
			say("%s of 10 against %s of 11 %s: %.1f s, he has %d %%, struck %d times, strikes %d, %s" % [cls, id, "in the water" if wet else "on land", r.t, r.hp * 100, r.struck, r.strikes, "it fell" if r.fell else "it left him" if r.gone else "it lives"])
			if wet and not hero().down:
				want(hero()._stowed == false or not Combat.hero.in_fight, "   what he holds was in his hands")
				Combat.attack(false)
				Mobs.clear()
				Combat.hero.in_fight = false
				await secs(6.0)
				want(hero()._stowed, "   and hangs on his back again a little after")
		want(o[true].hp > 0.0 and (o[true].fell or o[true].gone), "   in the water he comes through it")
		want(o[true].hp >= o[false].hp - 0.35 and o[true].t < o[false].t * 2.0 + 6.0, "   and not much worse than on land (%d %% and %.1f s; %d %% and %.1f s)" % [o[true].hp * 100, o[true].t, o[false].hp * 100, o[false].t])

# ---------------------------------------------------------------- every ability

func _skills() -> void:
	for cls: String in ["warrior", "magician"]:
		await _anew(cls, 60, true, false)
		for id in Rules.abilities(cls):
			Sheet.known[id] = maxi(1, int(Sheet.known.get(id, 0)))
			if Rules.ability(id).has("talent"): Sheet.known[id] = Rules.ability(id).ranks.size()
		Sheet.stale()
		for id in Rules.abilities(cls):
			var N := Does.num(id)
			if N.kind in ["passive", "swing"] or id in Does.LEAPS or id == "m_dragon": continue
			await _skill(id, N)
	# and while he swims on: a swing goes, a cast does not begin, and one under way is broken by the first stroke
	await _anew("warrior", 60, true)
	var d := dummy(5.0, 60, {"hp_max": 400000.0})
	Combat.aim_at(d)
	Combat.attack(true)
	hold("forward")
	await secs(2.0)
	want(_strikes() > 0, "swimming up to it he strikes it (%d)" % _strikes())
	var S := hero().fig
	want(_legs(S.low) in ["swim", "tread"], "   and his legs swim on (%s)" % _legs(S.low))
	let("forward")
	await _anew("magician", 60, true)
	d = dummy(9.0, 60, {"hp_max": 400000.0})
	Combat.aim_at(d)
	hold("forward")
	await step(6)
	want(not Combat.use("m_fireball") and "Stand still for that" in said, "a cast does not begin while he swims on: %s" % str(said))
	let("forward")
	await secs(0.5)
	want(Combat.use("m_fireball"), "   but treading water it does")
	await secs(0.6)
	want(not Combat.hero.cast.is_empty(), "   and goes on (his legs: %s)" % _legs(hero().fig.low))
	hold("forward")
	await step(4)
	want(Combat.hero.cast.is_empty(), "   until he swims off")
	let("forward")

func _legs(l: Variant) -> String:
	var best := ""
	var w := 0.0
	for n: String in l.acts: if l.acts[n].w > w:
		w = l.acts[n].w
		best = n
	return best

func _skill(id: String, N: Dictionary) -> void:
	for u: Unit in Combat.others.duplicate(): if u is PracticeDummy: (u as PracticeDummy).gone()
	Does.let_go()
	Does.shared[0] = 0.0
	var h := Combat.hero
	for a in h.auras.duplicate(): Combat.lift(h, a.id)
	for n in 40:
		if hero().one.is_empty(): break
		await step()
	await tp(L.x, L.y)
	await secs(0.4)
	var d := dummy(2.6 if N.range < 4.0 else 9.0, 60, {"hp_max": 400000.0})
	Combat.aim_at(d)
	if N.has("under"): d.hp = d.hp_max * 0.1
	if id == "m_discharge": Does.spark(5)
	if id == "m_wildfire": Combat.lay(d, Does.num("m_cinderbrand").lays[0].merged({"src": h}))
	h.hp = h.hp_max
	h.power = h.power_max
	await step(2)
	hits.clear()
	said.clear()
	used.erase(id)
	var from := hero().at
	var ok := Combat.use(id, d.at if N.aim in ["place", "line"] else null)
	var worst := 0.0
	for n in roundi((float(N.cast) + float(N.get("goes", {}).get("of", 0.0)) * 0.4 + 1.6) / F):
		Does.attacking = false
		await step()
		worst = maxf(worst, absf(World.water(hero().at.x, hero().at.z) - hero().at.y - 1.18 * hero().grown))
	var mine := hits.filter(func(q: Array) -> bool: return q[0] == h and q[3] == id)
	var harms: bool = N.max > 0.0 or N.get("goes", {}).has("min") and N.goes.get("on", "") != "swing"
	want(ok and used.has(id) and (mine.size() > 0 or not harms) and hero().swim and worst < 0.8, "%s goes in the water%s%s" % [id, ", strikes %d" % mine.size() if harms else "", "" if ok else ": " + str(said)])
	if worst >= 0.8 or not hero().swim: say("   he is off the water by %.2f m, swims: %s" % [worst, hero().swim])
	if id == "m_blink": want(from.distance_to(hero().at) > 8.0, "   it takes him %.1f m over the water" % from.distance_to(hero().at))

# ---------------------------------------------------------------- charge and leap

func _leaps() -> void:
	# a shore: the nearest dry place from which it goes down into the deep
	var shore := Vector2.INF
	var out := Vector2.ZERO
	var best := INF
	for k in 24:
		var u := Vector2.from_angle(k * TAU / 24.0)
		for i in range(2, 90):
			var p := L + u * i
			if World.height(p.x, p.y) < World.water(p.x, p.y) + 0.15: continue
			if i < best and _deep(p - u * 12.0) > 1.9:
				best = i
				shore = p
				out = -u
			break
	if not want(shore != Vector2.INF, "a shore, %.0f m from there" % best): return
	var wet := Vector2.INF
	for i in range(4, 20):
		if _deep(shore + out * i) > 1.9:
			wet = shore + out * i
			break
	for id: String in Does.LEAPS:
		await _anew("warrior", 60, true, false)
		Sheet.known[id] = maxi(1, int(Sheet.known.get(id, 0)))
		Sheet.stale()
		# from the water
		var d := dummy(10.0, 60)
		Combat.aim_at(d)
		Combat.hero.power = Combat.hero.power_max
		want(not Combat.use(id, d.at if id == "w_skyfall" else null) and "Not in deep water" in said, "%s from the water: %s" % [id, str(said)])
		want(Combat.ready(id).why == "Not in deep water" and not Combat.ready(id).can, "   and the bar says it")
		d.gone()
		# from the shore into it
		await tp(shore.x, shore.y, wet.x, wet.y)
		await secs(0.4)
		want(not hero().swim, "   he stands on the shore")
		d = Combat.dummy(Vector3(wet.x, World.water(wet.x, wet.y), wet.y), 60)
		Combat.aim_at(d)
		said.clear()
		Combat.hero.power = Combat.hero.power_max
		var was := hero().at
		want(not Combat.use(id, d.at if id == "w_skyfall" else null) and "Not into deep water" in said, "%s from the shore into it, %.0f m: %s" % [id, shore.distance_to(wet), str(said)])
		await secs(0.5)
		want(was.distance_to(hero().at) < 0.3 and Does.wait_left(id) <= 0.0, "   he stays, and it cost him nothing")
		d.gone()
		# and on land as ever
		await tp(dry.x, dry.y)
		await secs(0.4)
		d = dummy(10.0, 60)
		Combat.aim_at(d)
		await secs(0.3)
		Combat.hero.power = Combat.hero.power_max
		said.clear()
		want(Combat.use(id, d.at if id == "w_skyfall" else null), "%s on land goes%s" % [id, "" if said.is_empty() else ": " + str(said)])
		await secs(2.0)
		want(d.far(Combat.hero) < 4.0, "   and he is there")

# ---------------------------------------------------------------- dived

func _dived() -> void:
	await _anew("warrior", 60, true)
	Sheet.known["w_steelstorm"] = 1
	Sheet.give(Items.make("potion_health_1"), 2)
	Sheet.stale()
	Combat.hero.power = Combat.hero.power_max
	want(Combat.use("w_steelstorm"), "he whirls")
	await secs(1.0)
	hold("dive")
	await until(func() -> bool: return hero().under, 2.0)
	let("dive")
	await step(3)
	want(hero().under and not Combat.hero.is_("spins"), "   and as he dives it ends")
	Combat.hero.hp = Combat.hero.hp_max * 0.3
	said.clear()
	var had := Combat.hero.hp
	want(Combat.use("potion:potion_health_1") and Combat.hero.hp > had + 5.0, "   a potion goes down there (%d, then %d)%s" % [had, Combat.hero.hp, "" if said.is_empty() else ": " + str(said)])
	hold("jump")
	await until(func() -> bool: return not hero().under, 5.0)
	let("jump")
	for cls: String in ["warrior", "magician"]:
		await _anew(cls, 36, true)
		var l: Array[Unit] = []
		for id: String in ["giant_leech", "lizardman_shaman", "drowned_dead"]: l.append(Trial.mob(id, 5.0, 32))
		for m in l: Minds.begin(m as Mob)
		Combat.aim_at(l[0])
		Combat.attack(true)
		await secs(4.0)
		want(_struck() > 0, "%s at the surface: struck %d times, and strikes %d" % [cls, _struck(), _strikes()])
		if cls == "magician":
			Combat.use("m_fireball")
			await step(3)
			want(not Combat.hero.cast.is_empty(), "   she casts")
		hold("dive")
		for n in 60:
			if hero().under: break
			await step()
		want(hero().under, "   down")
		await secs(0.2)
		var hp := Combat.hero.hp
		hits.clear()
		var bad := Combat.hero.auras.filter(func(a: Dictionary) -> bool: return a.get("bad", false)).size()
		want(not Does.attacking and Combat.hero.cast.is_empty(), "   he strikes and casts no more")
		var in_dive := 0
		var wields := false
		for n in roundi(6.0 / F):
			if n == 20: let("dive")
			if hero().under: in_dive += 1
			if n > 15: wields = wields or not hero()._stowed
			await step()
		var n_ := hits.filter(func(q: Array) -> bool: return q[1] == Combat.hero and not q[0] == Combat.hero).filter(func(q: Array) -> bool: return not Combat.hero.has(q[3])).size()
		want(in_dive > 4.0 / F, "   %.1f s under water" % (in_dive * F))
		want(n_ == 0, "   nothing strikes him there (%d; %d %% of his health, then %d %%; %d ills on him before)" % [n_, hp / Combat.hero.hp_max * 100, Combat.hero.share() * 100, bad])
		want(not wields, "   what he holds hangs on his back")
		said.clear()
		Combat.aim_at(l[0])
		Combat.attack(true)
		want(not Does.attacking and "Not under water" in said, "   his attack: %s" % str(said))
		await secs(0.4)
		said.clear()
		for id: String in ["w_crushing_blow", "w_war_cry"] if cls == "warrior" else ["m_fireball", "m_frost_ring"]:
			said.clear()
			want(not Combat.use(id) and "Not under water" in said, "   %s: %s" % [id, str(said)])
			await secs(0.4)
		say("   those above: %s" % ", ".join(l.map(func(u: Unit) -> String: return "%s %s%s" % [u.id, (u as Mob).st, " in the fight" if u.in_fight else ""])))
		hold("jump")
		for n in 150:
			if not hero().under: break
			await step()
		let("jump")
		await secs(0.5)
		want(not hero().under and hero().swim, "   up again")
		var to: Unit = dummy(2.5, 36)
		Combat.aim_at(to)
		hits.clear()
		Combat.attack(true)
		await secs(4.0)
		want(_strikes() > 0, "   and there he strikes again (%d)" % _strikes())
