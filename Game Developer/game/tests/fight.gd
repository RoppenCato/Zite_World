extends Bot
## ALL both classes at sixty use every ability they have, one after the other, on three dummies: each is paid for, waits, strikes or lays what it should, and leaves nothing behind; then casts broken, the press kept, far and near, falling and rising
## With out=C:/folder and look=w_cyclone,m_meteor (or look=all) a row of pictures of each, from the side. only=ids: these alone; cls=; off=5 how far the eye stands; bare=1 no effects: his body alone.

var hits := []                ## [id, n, who, how]
var laid := []
var said := []

func play() -> void:
	Save.began = true
	Bus.it.hit.connect(func(s: Unit, d: Unit, n: float, how: Dictionary) -> void: if s == Combat.hero: hits.append([how.id, n, d, how]))
	Bus.it.aura_on.connect(func(u: Unit, a: Dictionary) -> void: laid.append([a.id, u]))
	Bus.it.refused.connect(func(t: String) -> void: said.append(t))
	Combat.dice.seed = 5
	var s := World.spot("start")
	await tp(s.x, s.z)
	if Main.args.has("bare"): Fx.it = null
	var only: PackedStringArray = str(Main.args.get("only", "")).split(",", false)
	for cls: String in ["warrior", "magician"]:
		if Main.args.has("cls") and Main.args.cls != cls: continue
		_be(cls, 60, true, "epic")
		for id in Rules.abilities(cls):      # those of talents too
			Sheet.known[id] = maxi(1, int(Sheet.known.get(id, 0)))
			if Rules.ability(id).has("talent"): Sheet.known[id] = Rules.ability(id).ranks.size()
		Sheet.stale()
		for id in Rules.abilities(cls): if only.is_empty() or id in only: await one(id)
	if only: return
	await rest()

func _fresh() -> void:
	Combat.let_go()
	for i in 3: await get_tree().process_frame
	hits.clear()
	laid.clear()
	said.clear()
	var h := Combat.hero
	h.hp = h.hp_max * 0.6
	h.power = h.power_max
	Extras.start()
	Does.shared = [0.0, 1.3]

func one(id: String) -> void:
	await _fresh()
	var N := Does.num(id)
	if N.kind == "passive": return
	var h := Combat.hero
	var where := World.spot("start")
	await tp(where.x, where.z)
	var far := 3.0 if N.range < 4.0 else 9.0
	if N.get("needs", "") == "shield":
		Sheet.outfit(60, "epic", false)
		await step(2)
	var d := dummy(far, 60, {"walks": true, "hp_max": 400000.0})
	for q: float in [-1.4, 1.4]: dummy(far + 0.8, 60, {"walks": true, "hp_max": 400000.0}).at += Vector3(q, 0, 0)
	Combat.aim_at(d)
	if N.has("under"): d.hp = d.hp_max * 0.2
	if id == "m_dragon": Combat.harm(h, d, 1.0, {"id": "swing", "school": "holy"})      # it strikes only whom he already fights
	if id == "m_discharge": Does.spark(5)
	if id == "m_wildfire": Combat.lay(d, Does.num("m_cinderbrand").lays[0].merged({"src": h}))
	await step(2)
	hits.clear()
	laid.clear()
	h.power = h.power_max
	var had := h.power
	var pics: bool = Main.args.has("look") and (Main.args.look == "all" or id in str(Main.args.look).split(","))
	if N.kind == "swing": Combat.attack(true)
	else:
		var ok := Combat.use(id, d.at if N.aim in ["place", "line"] else null)
		if not want(ok, "%s is used%s" % [id, "" if ok else ": " + str(said)]): return
		if N.kind == "cast": want(not h.cast.is_empty() and absf(float(h.cast.of) - float(N.cast)) < 0.01, "   it is cast for %.2f s" % N.cast)
	if pics: await _row(id, float(N.cast))
	var most := float(N.cast) + float(N.get("goes", {}).get("of", 0.0)) + 3.2
	var t := 0.0
	while t < most:
		if N.kind != "swing": Does.attacking = false      # its own harm only
		await step()
		t += F
	if N.kind != "swing":
		want(h.power < had or N.cost <= 0 or N.gain > 0 or id == "m_wellspring" or had < 0.5 or h.power_kind == "mana", "   it costs")
		if N.cd > 0.0: want(Does.wait_left(id) > 0.0 or N.cd < most, "   he must wait for it (%.0f s)" % Does.wait_left(id))
	var mine := hits.filter(func(q: Array) -> bool: return q[0] == id or N.kind == "swing" and q[0] == "swing")
	var who := {}
	var sum := 0.0
	for q: Array in mine:
		who[q[2]] = 1
		sum += q[1]
	if N.max > 0.0 or N.get("goes", {}).has("min") and N.goes.get("on", "") != "swing": want(mine.size() > 0 and sum > 0.0, "   it strikes %d times, %d of them, %.0f in all (a blow of his: %.0f)" % [mine.size(), who.size(), sum, Combat.stats().power * float(Combat.stats().dps[2])])
	for a: Dictionary in N.lays: want(laid.any(func(q: Array) -> bool: return q[0] == a.id and q[1] != h), "   it lays %s on them" % a.id)
	for a: Dictionary in N.own: want(laid.any(func(q: Array) -> bool: return q[0] == a.id and q[1] == h), "   and %s on him" % a.id)
	want(hero().at.y > World.height(hero().at.x, hero().at.z) - 0.3 and hero().rush.is_empty() and hero().flight.is_empty(), "   he stands on his feet") if hero().at.y < World.height(hero().at.x, hero().at.z) - 0.3 or hero().rush or hero().flight else null
	if N.has("goes"): want(not Called.has(id), "   and nothing of it goes on after its time")

## Twelve pictures from the side, over the time of it.
func _row(id: String, cast: float) -> void:
	side = [1.35, 1.3, float(Main.args.get("off", 6.5)), 2.6]
	Ui.it.hud.unseen = true
	real = true
	var all: Array[Image] = []
	var every: int = {"w_steelstorm": 3, "w_titan": 4, "w_ancestors": 6, "m_phoenix": 5, "m_cataclysm": 9, "m_blizzard": 8, "m_stormcaller": 8, "m_crystal_tomb": 3, "m_wellspring": 5, "m_chain_lightning": 2, "m_ball_lightning": 6, "m_glacier_orb": 7, "w_worldbreaker": 5, "m_meteor": 5}.get(id, 2)
	if cast > 0.0: await step(maxi(0, roundi(cast / F) - 6))
	for i in 12:
		_aside()
		await RenderingServer.frame_post_draw
		all.append(get_viewport().get_texture().get_image())
		if not id in ["w_attack", "m_wand"]: Does.attacking = false
		await step(every)
	real = false
	side = []
	var z := all[0].get_size()
	var im := Image.create_empty(z.x * 4, z.y * 3, false, all[0].get_format())
	for i in 12: im.blit_rect(all[i], Rect2i(Vector2i.ZERO, z), Vector2i(i % 4 * z.x, i / 4 * z.y))
	im.save_png(out.path_join(id + ".png"))

func rest() -> void:
	# a cast is broken by going, held up by blows, and the next press is kept
	magician(60)
	await _fresh()
	var h := Combat.hero
	var d := dummy(10.0, 60, {"hp_max": 400000.0})
	Combat.aim_at(d)
	Combat.use("m_fireball")
	await secs(0.5)
	hold("forward")
	await step(2)
	let("forward")
	want(h.cast.is_empty(), "going breaks the cast")
	await secs(1.5)
	h.power = h.power_max
	want(Combat.use("m_fireball"), "he casts again")
	await secs(0.5)
	var at: float = h.cast.t
	Combat.harm(d, h, 10.0, {})
	want(h.cast.t < at, "a blow holds the cast up")
	await until(func() -> bool: return Does.soon("m_frostbolt") < 0.3, 4.0)
	want(Combat.use("m_frostbolt") and h.cast.get("id", "") != "m_frostbolt", "a press a little early is kept")
	await secs(0.4)
	want(h.cast.get("id", "") == "m_frostbolt", "and done as soon as he can")
	Combat.break_cast(h, 2.0)
	want(h.cast.is_empty() and not h.can_cast(), "broken and silenced he casts nothing")
	await secs(2.3)
	want(h.can_cast(), "for two seconds")
	# her charges stay as long as she fights, and leak away after it
	Does.spark(5)
	h.in_fight = true
	await secs(3.0)
	want(Does.charges == 5, "in the fight she keeps her five charges")
	Combat.let_go()
	h.in_fight = false
	await until(func() -> bool: return Does.charges == 0, 9.0)
	want(Does.charges == 0, "after it they leak away")
	# far, near, behind
	warrior(60, false)
	await _fresh()
	d = dummy(40.0, 60)
	Combat.aim_at(d)
	said.clear()
	want(not Combat.use("w_crushing_blow") and said == ["Too far away"], "too far away: %s" % str(said))
	# he is slowed, held, thrown
	Combat.lay(h, {"id": "a", "of": 2.0, "slow": 0.5, "bad": true, "src": d})
	var was := hero().at
	hold("forward")
	await secs(1.0)
	var slow := hero().at.distance_to(was)
	Combat.lay(h, {"id": "b", "of": 1.0, "root": true, "bad": true, "src": d})
	await secs(0.3)
	was = hero().at
	await secs(0.5)
	want(slow < 3.4 and hero().at.distance_to(was) < 0.1, "slowed he goes %.1f m in a second, held not at all" % slow)
	let("forward")
	await secs(1.0)
	was = hero().at
	Combat.shove(h, was + Vector3(4, 0, 0), 0.5, 4.0)
	await secs(1.2)
	want(absf(hero().at.distance_to(was) - 4.0) < 1.0 and hero().ground, "thrown four metres he lands %.1f m off" % hero().at.distance_to(was))
	# the shield arm, armour
	var got := Combat.harm(d, h, 1000.0, {"spell": true})
	want(got > 0.0 and got < 950.0, "of 1000 his armour lets %.0f through" % got)
	# he falls, and rises
	Combat.harm(d, h, 1e7, {"spell": true})
	want(not h.dead and Does.wait_left("w_unbroken") > 0.0, "Unbroken: he stands at %.0f" % h.hp)
	await secs(1.5)
	Combat.harm(d, h, 1e7, {"spell": true})
	want(h.dead and hero().down, "then he falls")
	await secs(1.0)
	Combat.rise(World.spot("start"))
	await step(3)
	want(not h.dead and not hero().down and h.hp == h.hp_max, "and rises whole")
	# a fight
	for cls: String in ["warrior", "magician"]:
		_be(cls, 30, true, "rare")
		await _fresh()
		for i in 3: dummy(6.0 + i * 4.0, 30, {"mortal": true, "walks": true, "hp_max": Rules.curve("mob_hp", 30)})
		say("%s of 30 against three: %s" % [cls, str(await fight(60.0))])
	Combat.let_go()
	await secs(1.0)
	want(Called.list.is_empty() and Combat.others.is_empty() and Combat._later.is_empty(), "nothing is left over")
	want(hero().at.y > World.height(hero().at.x, hero().at.z) - 0.3, "and he stands on the ground")
