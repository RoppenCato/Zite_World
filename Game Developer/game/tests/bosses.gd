extends Bot
## Each boss fights a man of straw with par blows for its level through all its acts: does every move come, does every act, does it fall and lie, does it go home when one flees. how=stand: he only stands and strikes; how=well (as ever): he walks out of what he is told.
## how=real: he fights as a player does, by the keys, with his skills, three potions and his own health, and sees `hand` of ten things he is told (hand=0.7, a sensible one): does he win, in how long? n=4 times, cls=warrior|magician|both
## He has the points of his level, in the class's main tree: tree=warlord|guardian|cryomancer ... another one, tree=none none at all (as all fights before 2026-12-31 were); order=old: he presses whatever is ready, the longest wait first, not as his tree is played (tests/plays.gd).
## times_hp=1.0,1.8 times_told=1.0,1.1: to try them harder without touching a table: one factor for each of who=, on its health, and on what is told and what flies (the last goes for all that follow).
## how=real takes whoever is no boss too, in the middle of its area (who=rare_dewdrop,rare_khepri potions=0), and several at once, side by side and one pack (who=drowned_dead+bone_archer).
## under=3: he is so many levels below them.      gear=common: what he wears.
## sh tools/play.sh bosses C:/folder [who=king_gloop] [how=well] [cls=near|far] [pics=1] [dps=1.0]      Owner: Curt.

const Plays := preload("res://tests/plays.gd")
var taken := 0.0
var by := {}
var acts := 0
var ends := []
var one_blow := 0.0
var gave_up := 0
var _since := 0.0
var _came := {}
var _worst := {}          ## the heaviest single blow of each kind, a share of his health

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
			by[k] = float(by.get(k, 0.0)) + n
			_worst[k] = maxf(float(_worst.get(k, 0.0)), n / u.hp_max)
			if Main.args.has("trace"): say("      %.1f s: %s %.3f of him; danger where he stands %.1f, he goes %.1f m/s, %.1f m from him, reds %s" % [_since, k, n / u.hp_max, Trial.danger(u.at), hero().speed, u.at.distance_to(s.at), Trial.reds.map(func(r: Dictionary) -> String: return "%s%s in %.1f" % [r.shape, " (not seen)" if r.misses else "", r.until - Mobs.clock])]))
	Bus.it.boss_act.connect(func(_u: Unit, n: int) -> void: acts = n)
	Bus.it.boss_ended.connect(func(u: Unit, won: bool) -> void:
		ends.append([u.id, won])
		if not won: gave_up += 1)
	Bus.it.hit.connect(func(s: Unit, u: Unit, n: float, how: Dictionary) -> void: if u == Combat.hero and s is Mob and how.get("id") == "swing": one_blow = n / u.hp_max)
	var who: Array = str(Main.args.who).split(",") if Main.args.has("who") else Array(Data.table("bosses").keys()).filter(func(k: String) -> bool: return not k.begins_with("_"))
	for id: String in who:
		if not Main.args.has("at"): at = Camps.lair(id).at if Mobs.is_boss(id) else _land_of(id.get_slice("+", 0))      # each on its own floor
		if Main.args.get("how") == "real": await truly(id, at)
		else: await one(id, at)

## Every sound that warns was heard: what it said of its own, and the stand-ins for what it has none of. How long the slowest was waited for, in real time.
func _was_heard(id: String) -> void:
	if not Snd.here(): return
	var warns: Array = Snd.it.said.keys().filter(func(n: String) -> bool: return (n.begins_with(id) or n == "tell") and (n == "tell" or n.ends_with("_tell") or n.ends_with("_cast") or n.ends_with("_land")))
	var lost := warns.filter(func(n: String) -> bool: return not Snd.waited.has(n))
	var slow := warns.filter(func(n: String) -> bool: return Snd.waited.get(n, 0) > 100)
	say("   it warned with %d sounds, all heard: %s; more than a tenth of a second late: %s" % [warns.size(), lost.is_empty(), ", ".join(slow.map(func(n: String) -> String: return "%s %d ms" % [n, Snd.waited[n]])) if slow else "none"])
	if lost: say("!! never heard of %s: %s" % [id, lost])
	if Snd.left_out: say("   small ones left out so far: %s" % Snd.left_out)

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
	_was_heard(id)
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
	for i in 18:
		await secs(0.5)
		if Main.args.has("trace"): say("      home %.1f s: %s for %.1f, %.1f m from home, at %s, vel %s, he %.0f m off" % [i * 0.5, b.st, b.t, b.flat(b.home), b.at, b.vel, b.d])
	if b in Mobs.list and (b.share() < 0.99 or b.flat(b.home) > 3.0 and not b.get("_sat")): say("!! %s is not whole or not at home: %.2f, %.0f m (%s for %.1f s, he %.0f m off, at %s, going %s, stuck %.1f, %s, air %.1f, out %s)" % [id, b.share(), b.flat(b.home), b.st, b.t, b.d, b.at, b.go, b.stuck, b.auras.map(func(q: Dictionary) -> String: return q.id), b.air, b.out])

# ---------------------------------------------------------------- as a player does

func truly(id: String, at: Vector3) -> void:
	Trial.hand = float(Main.args.get("hand", "0.7"))
	var classes: Array = ["warrior", "magician"] if Main.args.get("cls", "both") == "both" else [Main.args.cls]
	for cls: String in classes:
		var tree := Plays.tree(cls)
		if tree: Plays.listen(tree)
		var won := 0
		var secs_ := 0.0
		var lines := []
		var sums := {}
		var n := int(Main.args.get("n", "4"))
		_came = {}
		_worst = {}
		for i in n:
			var o := await _bout(id, at, cls)
			won += 1 if o.won else 0
			secs_ += o.t
			lines.append("%s %.0f s, %.0f %% left, %d potions, %.1f par a second%s" % ["won" if o.won else "LOST", o.t, o.hp * 100.0, o.drunk, o.dps, "" if o.won else ", it had %.0f %%" % (o.boss * 100.0)])
			for k: String in by: sums[k] = float(sums.get(k, 0.0)) + by[k] / Combat.hero.hp_max / n
		var list := sums.keys()
		list.sort_custom(func(x: String, y: String) -> bool: return sums[x] > sums[y])
		say("%-16s %-8s won %d of %d, %.0f s, cost him %.2f of his health (one plain blow is %.3f of him): %s; hurt by %s" % [id, cls, won, n, secs_ / n, sums.values().reduce(func(x: float, y: float) -> float: return x + y, 0.0), one_blow, " | ".join(lines), ", ".join(list.slice(0, 7).map(func(k: String) -> String: return "%s %.2f" % [k.trim_prefix(id + "_"), sums[k]]))])

		if tree: for l: String in Plays.told(tree): say("   %s %s, %s: %s" % [id, cls, tree, l])
		say("   %s %s, worst blow %s; came: %s; hurt by: %s" % [id, cls, _heaviest(), ", ".join(_came.keys().map(func(k: String) -> String: return "%s %d" % [k, _came[k]])), ", ".join(list.slice(0, 7).map(func(k: String) -> String: return "%s %.2f" % [k, sums[k]]))])

## The heaviest single blow he took: which, and what share of his health.
func _heaviest() -> String:
	var k := ""
	for q: String in _worst: if k == "" or _worst[q] > _worst[k]: k = q
	return "none" if k == "" else "%.2f (%s)" % [_worst[k], k]

func _keys(u: Vector2) -> void:
	for q: Array in [["forward", u.y > 0.35], ["back", u.y < -0.35], ["right", u.x > 0.35], ["left", u.x < -0.35]]: if Input.is_action_pressed(q[0]) != q[1]: hold(q[0], q[1])

func _land_of(id: String) -> Vector3:
	for a: Dictionary in Zones.areas():
		if a.get("rare", {}).get("id", "") == id or a.get("mobs", []).any(func(q: Dictionary) -> bool: return q.id == id):
			for i in 80:
				var p := Vector2(a.x, a.z) + Vector2.from_angle(i * 2.4) * sqrt(i / 80.0) * float(a.r) * 0.8
				if [Vector2.ZERO, Vector2(12, 0), Vector2(-12, 0), Vector2(0, 14), Vector2(0, -12)].all(func(o: Vector2) -> bool: return Camps.good(p.x + o.x, p.y + o.y, false)) and World.clear(Vector3(p.x, World.height(p.x, p.y) + 1.0, p.y), Vector3(p.x, World.height(p.x, p.y + 16.0) + 1.2, p.y + 16.0)) > 0.97: return Vector3(p.x, 0, p.y)
			return Vector3(a.x, 0, a.z)
	return World.spot("start")

func _bout(id: String, at: Vector3, cls: String) -> Dictionary:
	Mobs.clear()
	Lies.clear()
	Trial.reds.clear()
	Combat.let_go()
	var far := cls == "magician"
	var boss := Mobs.is_boss(id)
	var kinds := id.split("+")
	var level := int(Camps.lair(id).row.level) if boss else Trial.level_of(kinds[0])
	if hero().down: Combat.rise(at + Vector3(0, 0, 14))
	await tp(at.x, at.z + 16.0, at.x, at.z)
	var tree := Plays.tree(cls)
	_be(cls, level - int(Main.args.get("under", "0")), Plays.hands(tree), str(Main.args.get("gear", "uncommon")))
	if tree and Plays.points(tree) > 0: say("!! %d points could not be put" % Sheet.points_free())
	var old: bool = tree == "" or Main.args.get("order", "") == "old"
	var pot := 1
	for i in [12, 22, 32, 42, 52]: if level >= i: pot += 1
	Sheet.give(Items.make("potion_health_%d" % pot), 3)
	Extras._waits.clear()
	var h := Combat.hero
	h.auras.clear()
	h.dead = false
	h.hp = h.hp_max
	taken = 0.0
	by = {}
	for q in ["w_war_cry", "m_kindled_mind"]: if Sheet.known.has(q): Combat.use(q)
	await secs(1.6)
	h.hp = h.hp_max
	if h.power_kind == "mana": h.power = h.power_max
	var b: Mob = Camps.stand_boss(id, at) as Boss if boss else Mobs.spawn(kinds[0], at, level) as Mob
	for q: Array in [["times_hp", "feet_hp"], ["times_told", "feet_told"]]:
		if not Main.args.has(q[0]): continue
		var l := str(Main.args[q[0]]).split(",")
		var x := float(l[clampi(str(Main.args.get("who", id)).split(",").find(id), 0, l.size() - 1)])
		b.K = b.K.merged({q[1]: float(b.K.get(q[1], 1.0)) * x}, true)
		if q[0] == "times_hp": b.hp_max *= x
		if q[0] == "times_told": b.K.feet_swing = float(b.K.get("feet_swing", 1.0)) * x
	b.hp = b.hp_max
	var pack: Array = [b]
	for i in range(1, kinds.size()):
		var q := Mobs.spawn(kinds[i], at + Vector3(1.8 + 0.7 * i, 0, 0), level) as Mob
		pack.append(q)
	if pack.size() > 1: for q: Mob in pack: q.pals = pack
	var many := pack.size()
	var full: float = pack.reduce(func(x: float, q: Mob) -> float: return x + q.hp_max, 0.0)
	var mid: Vector3 = (b as Boss).middle() if boss else b.at
	var room: float = float((b as Boss).lair.r) if boss else 45.0
	var most := int(Main.args.get("potions", "3"))
	var all: Array = Sheet.known.keys().filter(func(k: String) -> bool: return Rules.ability(k).kind != "passive" and not k in ["w_attack", "m_wand", "m_crystal_tomb", "m_blink", "m_wellspring", "w_pommel", "m_hush", "w_war_cry", "m_kindled_mind", "w_skyfall", "w_charge", "w_hamstring"])
	all.sort_custom(func(x: String, y: String) -> bool: return float(Does.num(x).cd) > float(Does.num(y).cd))
	if not old: for q in ["m_wellspring", "w_war_cry"]: if Sheet.known.has(q): all.append(q)
	var t := 0.0
	var drunk := 0
	var way := Vector3.ZERO
	var tick := 0
	gave_up = 0
	var was_ := {}
	var _on: Mob = null
	var up := pack.duplicate()      # who still stands
	while not up.is_empty() and not h.dead and t < 600.0 and gave_up == 0:
		await step()
		t += F
		tick += 1
		_since = t
		up = up.filter(func(q: Variant) -> bool: return is_instance_valid(q) and not q.dead)
		if up.is_empty(): break
		for q: Mob in up:      # which of their moves came, and how often, in all the tries together
			if q.move == was_.get(q): continue
			was_[q] = q.move
			if q.move: _came[q.move.o.id] = int(_came.get(q.move.o.id, 0)) + 1
		var u: Unit = b
		if many > 1:      # the nearest first
			if not _on in up:
				up.sort_custom(func(x: Mob, y: Mob) -> bool: return x.far(h) < y.far(h))
				_on = up[0]
			u = _on
		if Main.args.has("trace") and fmod(t, 3.0) < F: say("  t %.0f: %s" % [t, "; ".join(up.map(func(q: Mob) -> String: return "%s %s %s hp %.2f, %.0f m from him, sees %s, lost %.1f, stuck %.1f, %.0f m from home, vel %.1f" % [q.id, q.st, q.move.o.id if q.move else "-", q.share(), q.d, q.sees_him(), q.lost, q.stuck, q.flat(q.home), q.vel.length()]))])
		if boss: for q in (b as Boss).helpers: if is_instance_valid(q) and not q.dead and not q.out and (u == b or q.far(h) < u.far(h)): u = q
		if u.is_("gone") or u.is_("sealed"): u = b
		if Combat.target != u and not u.is_("gone"): Combat.aim_at(u)
		if tick % 3 == 0:
			var stand: Vector3 = u.at + (h.at - u.at).normalized() * (u.r + h.r + (15.0 if far else 1.3))
			if stand.distance_to(mid) > room * 0.92: stand = mid + (stand - mid).normalized() * room * 0.9
			if (far and u.far(h) < 26.0 or u.is_("gone")) and h.at.distance_to(mid) < room * 0.75: stand = h.at      # no need to go anywhere
			elif far: stand = mid
			way = Trial.step(stand)
		var hot := Trial.danger(h.at) > 0.0
		if way != Vector3.ZERO and h.can_move():
			main.view.yaw = lerp_angle(main.view.yaw, atan2(way.x, way.z), 0.5)
			_keys(Vector2(0, 1))
			if hot and hero().dash_wait <= 0.0 and Trial.reds.any(func(r: Dictionary) -> bool: return not r.misses and r.until - Mobs.clock < 0.45): act("dodge")
		else:
			_keys(Vector2.ZERO)
			main.view.yaw = lerp_angle(main.view.yaw, atan2(u.at.x - h.at.x, u.at.z - h.at.z), 0.5)
		if h.share() < 0.42 and drunk < most and Combat.use("potion:potion_health_%d" % pot): drunk += 1
		if u.is_("gone"): continue
		if way == Vector3.ZERO and not Does.attacking: Combat.attack(true)
		if tick % 5 != 0 or not h.cast.is_empty(): continue
		if u.cast and u.cast.get("can_break", true) and float(u.cast.get("t", 0.0)) > 0.4:
			var k := "m_hush" if far else "w_pommel"
			if Sheet.known.has(k) and Does.soon(k) <= 0.0 and Combat.use(k): continue
		if h.share() < 0.5 and Sheet.known.has("w_second_wind") and Does.soon("w_second_wind") <= 0.0: Combat.use("w_second_wind")
		for k: String in (all if old else Plays.turn(tree, all, u)):
			var N := Does.num(k)
			if N.kind in ["cast", "channel"] and (way != Vector3.ZERO or hot) or h.has(k) or N.aim == "round" and u.far(h) > 4.0: continue
			if k == "w_second_wind" or Does.soon(k) > 0.0 or Does.why_not(N, u): continue
			if Combat.use(k, u.at if N.aim in ["place", "line"] else null): break
	_keys(Vector2.ZERO)
	if gave_up > 0 and not h.dead: say("   !! %s gave up: he stood %.0f m from the middle" % [id, h.at.distance_to(mid)])
	var took: float = (b as Boss).fight_t if boss else t
	up = up.filter(func(q: Variant) -> bool: return is_instance_valid(q) and not q.dead)
	var left_: float = up.reduce(func(x: float, q: Mob) -> float: return x + q.share(), 0.0) / many
	var struck_: float = (1.0 - left_) * full / maxf(1.0, took) / Rules.curve("par_power", level)
	var o := {"dps": struck_, "won": up.is_empty(), "t": took, "hp": h.share(), "boss": left_, "drunk": drunk}
	await secs(0.5)
	return o
