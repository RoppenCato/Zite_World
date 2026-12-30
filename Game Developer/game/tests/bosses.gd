extends Bot
## Each boss fights a man of straw with par blows for its level through all its acts: does every move come, does every act, does it fall and lie, does it go home when one flees. how=stand: he only stands and strikes; how=well (as ever): he walks out of what he is told.
## sh tools/play.sh bosses C:/folder [who=king_gloop] [how=well] [cls=near|far] [pics=1] [dps=1.0]      Owner: Curt.

var taken := 0.0
var by := {}
var acts := 0
var ends := []

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.lawless = true
	Trial.watches = true
	var at := World.spot("start")
	if Main.args.has("at"): at = Vector3(float(str(Main.args.at).get_slice(",", 0)), 0, float(str(Main.args.at).get_slice(",", 1)))
	await tp(at.x, at.z)
	at = hero().at
	Bus.it.hit.connect(func(s: Unit, u: Unit, n: float, how: Dictionary) -> void:
		if u == Combat.hero and s is Mob:
			taken += n
			var k := str(how.get("id", "?"))
			by[k] = float(by.get(k, 0.0)) + n)
	Bus.it.boss_act.connect(func(_u: Unit, n: int) -> void: acts = n)
	Bus.it.boss_ended.connect(func(u: Unit, won: bool) -> void: ends.append([u.id, won]))
	var who: Array = str(Main.args.who).split(",") if Main.args.has("who") else Array(Data.table("bosses").keys()).filter(func(k: String) -> bool: return not k.begins_with("_"))
	for id: String in who: await one(id, at)

func one(id: String, at: Vector3) -> void:
	var well: bool = Main.args.get("how", "well") == "well"
	var far: bool = Main.args.get("cls", "near") == "far"
	Mobs.clear()
	Lies.clear()
	Trial.reds.clear()
	var h := Combat.hero
	await tp(at.x, at.z + 14.0)
	var b := Camps.stand_boss(id, at) as Boss
	var level := b.level
	if far: magician(level)
	else: warrior(level)
	h.auras.clear()
	Combat.lay(h, {"id": "straw", "undying": true, "hidden": true})
	taken = 0.0
	by = {}
	acts = 1
	ends = []
	var moves := {}
	var t := 0.0
	var swing := 2.0
	var row := 0
	var bad := 0.0
	var next_pic := {}
	var dps := Rules.curve("par_power", level) * float(Main.args.get("dps", "2.6"))
	var pic_t := 0.0
	var worst := 0.0
	while not b.dead and t < 420.0:
		await step()
		t += F
		swing -= F
		pic_t -= F
		h.hp = h.hp_max
		h.dead = false
		if not is_finite(b.at.x + b.at.y + b.at.z + b.yaw + b.air): return say("!! %s: its place is no number" % id)
		var under := World.height(b.at.x, b.at.z) - b.at.y
		worst = maxf(worst, under)
		if b.move and not moves.has(b.move.o.id): moves[b.move.o.id] = snappedf(t, 0.1)
		if Main.args.has("pics") and b.move and pic_t <= 0.0 and b.move.t > 0.9 and int(next_pic.get(b.move.o.id, 0)) < 2 and str(b.move.o.id) != "bolt":
			next_pic[b.move.o.id] = int(next_pic.get(b.move.o.id, 0)) + 1
			pic_t = 0.9
			real = true
			side = [2.6, 13.0, 24.0, 6.0]
			await pic("%s_%s%d" % [id, b.move.o.id, next_pic[b.move.o.id]])
			real = false
		# whom he strikes: helpers first, then the boss
		var u: Unit = b
		for q in b.helpers: if is_instance_valid(q) and not q.dead and not q.out: u = q
		if Combat.target != u: Combat.aim_at(u)
		look_at_(u.at.x, u.at.z)
		var reach := 24.0 if far else 2.2
		# his feet: 5.5 metres a second, held by what holds them
		var stand: Vector3 = u.at + (h.at - u.at).normalized() * (u.r + h.r + (12.0 if far else 1.4))
		if stand.distance_to(b.middle()) > float(b.lair.r) * 0.9: stand = b.middle()      # he does not let himself be driven out
		var go_ := Trial.step(stand) if well else (stand - h.at).limit_length(1.0) * (1.0 if h.at.distance_to(stand) > 0.6 else 0.0)
		if h.can_move() and go_ != Vector3.ZERO and hero().flight.is_empty() and hero().dash.is_empty():
			var p := World.push(h.at + go_ * 5.5 * h.pace() * F, 0.35)
			hero().at = Vector3(p.x, World.floor_at(p.x, p.z, h.at.y + 0.6), p.z)
		if swing <= 0.0 and not u.dead and u.far(h) < reach and h.can_act() and not u.is_("gone"):
			swing = 1.5
			Combat.harm(h, u, dps * 1.5, {"id": "swing", "school": "fire" if far else "physical"})
		if Main.args.has("trace") and fmod(t, 4.0) < F: say("  t %.0f %s %s hp %.2f, he %.0f m from the middle, %.0f from %s (hp %.0f, %.0f m up), auras %s, walks %s, danger %.1f" % [t, b.st, b.move.o.id if b.move else "-", b.share(), h.at.distance_to(b.middle()), u.far(h), u.id, u.hp, u.at.y - h.at.y, h.auras.map(func(a: Dictionary) -> String: return a.id), go_, Trial.danger(h.at)])
		bad = bad + F if b.st in ["calm", "home"] and t > 12.0 else 0.0
		if bad > 6.0: return say("!! %s stands about (%s), he is %.0f m from its middle" % [id, b.st, h.at.distance_to(b.middle())])
	var want_: Array = b.specials.map(func(s: Dictionary) -> String: return s.id)
	var missing := want_.filter(func(k: String) -> bool: return not moves.has(k))
	var list := by.keys()
	list.sort_custom(func(x: String, y: String) -> bool: return by[x] > by[y])
	var worst_of := []
	for k: String in list.slice(0, 7): worst_of.append("%s %.2f" % [k.trim_prefix(id + "_"), by[k] / h.hp_max])
	say("%-16s lvl %d: %3.0f s, acts %d of %d, he took %.1f times his health (%s), moves at %s%s" % [id, level, b.fight_t, acts, b.acts.size(), taken / h.hp_max, ", ".join(worst_of), moves, "" if b.dead else ", STILL STANDS with %.2f" % b.share()])
	if not missing.is_empty(): say("!! %s never did %s" % [id, missing])
	if acts < b.acts.size(): say("!! %s came to act %d only" % [id, acts])
	if worst > 0.6: say("!! %s was %.1f m under the ground" % [id, worst])
	if not b.dead: return say("!! %s does not fall" % id)
	await secs(1.0)
	if b.st != "dead": say("!! %s does not lie" % id)
	if ends != [[id, true]]: say("!! %s ended so: %s" % [id, ends])
	if Lies.list.any(func(q: Lies.One) -> bool: return q.src == b): say("!! something of %s's still lies there" % id)
	await secs(5.0)
	for q in Mobs.list: if q is Mob and q.owner_ == b and not q.dead: say("!! %s's helper %s still stands" % [id, q.id])
	# and once more: one flees, and it goes home whole
	if Main.args.has("quick"): return
	Mobs.clear()
	await tp(at.x, at.z + 10.0)
	b = Camps.stand_boss(id, at) as Boss
	if not await until(func() -> bool: return b.st in ["fight", "move"], 6.0): return say("!! %s does not begin" % id)
	Combat.harm(h, b, b.hp_max * 0.55, {"id": "swing", "sure": true})
	await secs(4.0)
	ends = []
	await tp(at.x + 90.0, at.z)
	await secs(5.0)
	want(not ends.is_empty() and ends[0] == [id, false] and not b.began and b.act == 0, "%s lets him go (%s, act %d)" % [id, b.st, b.act]) if ends.is_empty() or b.began else null
	await secs(9.0)
	if b in Mobs.list and (b.share() < 0.99 or b.flat(b.home) > 3.0): say("!! %s is not whole or not at home: %.2f, %.0f m" % [id, b.share(), b.flat(b.home)])
