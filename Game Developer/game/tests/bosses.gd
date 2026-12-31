extends Bot
## Each boss fights a man of straw with par blows for its level through all its acts: does every move come, does every act, does it fall and lie, does it go home when one flees. how=stand: he only stands and strikes; how=well (as ever): he walks out of what he is told.
## how=real: he fights as a player does, by the keys, with his skills, three potions and his own health, and sees `hand` of ten things he is told (hand=0.7, a sensible one): does he win, in how long? n=4 times, cls=warrior|magician|both
## He has the points of his level, in the class's main tree: tree=warlord|guardian|cryomancer ... another one, tree=none none at all (as all fights before 2026-12-31 were); order=old: he presses whatever is ready, the longest wait first, not as his tree is played (tests/plays.gd).
## times_hp=1.0,1.8 times_told=1.0,1.1: to try them harder without touching a table: one factor for each of who=, on its health, and on what is told and what flies (the last goes for all that follow).
## how=real takes whoever is no boss too, in the middle of its area (who=rare_dewdrop,rare_khepri potions=0), and several at once, side by side and one pack (who=drowned_dead+bone_archer).
## under=3: he is so many levels below them (-2: over).      gear=common: what he wears; gear=real: what he really has on when he comes there by playing, and the hands of one who is new to it: a key in a third of a second, whatever is ready.
## leaves=1: he leaves its helpers standing and strikes only at the boss (are Elderbark's saplings still worth felling?).
## all=1: everything at once: five bold scrolls on each piece, two elixirs, the dragon, and trk=trk_hollow_acorn,trk_honey_jar (Norm; tests/plays.gd). gear=rare beside it, and once more without all, to compare.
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
var _said := false
var _worst := {}          ## the heaviest single blow of each kind, a share of his health
var _met := {}      ## how often each thing met him, in all the tries together (Norm: why he falls)
var _near := 0.0
var _back := 0.0      ## what the boss gave itself back, times its health
var _dry := 0.0
var _did := {}          ## of what his own harm was: {id: harm}

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.lawless = true
	Trial.watches = true
	if Main.args.has("shot"): for k: String in ["staff", "wand"]: Data.table("items").gear.kinds[k].shot = float(Main.args.shot)      # the share of her power in her sparks, whatever the table says
	var at := World.spot("start")
	if Main.args.has("at"): at = Vector3(float(str(Main.args.at).get_slice(",", 0)), 0, float(str(Main.args.at).get_slice(",", 1)))
	await tp(at.x, at.z)
	at = hero().at
	Bus.it.hit.connect(func(s: Unit, u: Unit, n: float, how: Dictionary) -> void:
		if u == Combat.hero and s is Mob:
			taken += n
			var k := str(how.get("id", "?"))
			by[k] = float(by.get(k, 0.0)) + n
			_met[k] = int(_met.get(k, 0)) + 1
			_worst[k] = maxf(float(_worst.get(k, 0.0)), n / u.hp_max)
			if Main.args.has("trace"): say("      %.1f s: %s %.3f of him; danger where he stands %.1f, he goes %.1f m/s, %.1f m from him, reds %s" % [_since, k, n / u.hp_max, Trial.danger(u.at), hero().speed, u.at.distance_to(s.at), Trial.reds.map(func(r: Dictionary) -> String: return "%s%s in %.1f" % [r.shape, " (not seen)" if r.misses else "", r.until - Mobs.clock])]))
	Bus.it.boss_act.connect(func(_u: Unit, n: int) -> void: acts = n)
	Bus.it.healed.connect(func(_s: Unit, u: Unit, n: float, _how: Dictionary) -> void: if u is Boss: _back += n / u.hp_max)
	Bus.it.boss_ended.connect(func(u: Unit, won: bool) -> void:
		ends.append([u.id, won])
		if not won: gave_up += 1)
	Bus.it.hit.connect(func(s: Unit, u: Unit, n: float, how: Dictionary) -> void: if s == Combat.hero and u is Mob: _did[str(how.get("id", ""))] = float(_did.get(str(how.get("id", "")), 0.0)) + n)
	Bus.it.hit.connect(func(s: Unit, u: Unit, n: float, how: Dictionary) -> void: if u == Combat.hero and s is Mob and how.get("id") == "swing": one_blow = n / u.hp_max)
	var who: Array = str(Main.args.who).split(",") if Main.args.has("who") else Array(Data.table("bosses").keys()).filter(func(k: String) -> bool: return not k.begins_with("_"))
	for id: String in who:
		if not Main.args.has("at"): at = Camps.lair(id).at if Mobs.is_boss(id) else _land_of(id.get_slice("+", 0))      # each on its own floor
		if Main.args.has("leash"): await leash(id)
		elif Main.args.get("how") == "real": await truly(id, at)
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
	var dps := Rules.curve("par_power", level) * float(Main.args.get("dps", "2.6")) * float(Rules.boss_more(id, level).hp)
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
	_was_heard(id)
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
	await until(func() -> bool: return not ends.is_empty(), 14.0)
	want(not ends.is_empty() and ends[0] == [id, false] and not b.began and b.act == 0, "%s lets him go (%s, act %d)" % [id, b.st, b.act]) if ends.is_empty() or b.began else null
	for i in 18:
		await secs(0.5)
		if Main.args.has("trace"): say("      home %.1f s: %s for %.1f, %.1f m from home, at %s, vel %s, he %.0f m off" % [i * 0.5, b.st, b.t, b.flat(b.home), b.at, b.vel, b.d])
	if b in Mobs.list and (b.share() < 0.99 or b.flat(b.home) > 3.0 and not b.get("_sat")): say("!! %s is not whole or not at home: %.2f, %.0f m (%s for %.1f s, he %.0f m off, at %s, going %s, stuck %.1f, %s, air %.1f, out %s)" % [id, b.share(), b.flat(b.home), b.st, b.t, b.d, b.at, b.go, b.stuck, b.auras.map(func(q: Dictionary) -> String: return q.id), b.air, b.out])

## leash=1: he goes over the line round the lair and stays out: is it said, does the boss turn after four seconds, does he mend on the way, not at once, does nothing reach him meanwhile, and is he whole at home? With pics=1 the line from this side.
func leash(id: String) -> void:
	Mobs.clear()
	Lies.clear()
	Trial.reds.clear()
	Trial.hand = 1.0
	var L := Camps.lair(id)
	await tp(L.at.x, L.at.z + 14.0, L.at.x, L.at.z)
	warrior(int(L.row.level))
	var h := Combat.hero
	h.auras.clear()
	Combat.lay(h, {"id": "straw", "undying": true, "hidden": true})
	var b := Camps.stand_boss(id, L.at) as Boss
	if not await until(func() -> bool: return b.st in ["fight", "move"], 8.0): return say("!! %s does not begin" % id)
	Combat.harm(h, b, b.hp_max * 0.4, {"id": "swing", "sure": true})
	var R := float(L.r) + Boss.LETS_GO
	# the way out on which nothing stands
	var a := 0.0
	for i in 24:
		var q := MobMove.ground(L.at + Vector3(sin(TAU * i / 24.0), 0, cos(TAU * i / 24.0)) * R)
		if World.push(q, 0.5).distance_to(q) < 0.1 and World.normal(q.x, q.z).y > 0.85 and World.water(q.x, q.z) < q.y:
			a = TAU * i / 24.0
			break
	var u := Vector3(sin(a), 0, cos(a))
	ends = []
	await tp(L.at.x + u.x * (R - 4.0), L.at.z + u.z * (R - 4.0), L.at.x + u.x * (R + 9.0), L.at.z + u.z * (R + 9.0))
	var farthest := 0.0
	for i in 40:
		await step(6)
		h.hp = h.hp_max
		farthest = maxf(farthest, b.flat(L.at))
	if Main.args.has("pics"): await pic("%s_edge" % id)
	var was := b.share()
	await tp(L.at.x + u.x * (R + 2.0), L.at.z + u.z * (R + 2.0), L.at.x, L.at.z)
	await secs(1.0)
	var word: Array = Ui.it.hud._said.map(func(q: Dictionary) -> String: return q.text)
	if Main.args.has("pics"): await pic("%s_said" % id)
	var turned := 1.0
	while not b.turns_back and turned < 9.0:
		await step(6)
		h.hp = h.hp_max
		turned += F * 6.0
		if Main.args.has("trace"): say("   out %.1f s: %s %.2f, away %.1f" % [turned, b.st, b.share(), b.away_t])
	var at_turn := b.share()
	await secs(2.5)
	var half := b.share()
	Combat.harm(h, b, b.hp_max * 0.2, {"id": "swing", "sure": true})
	var held := is_equal_approx(b.share(), half)
	if Main.args.has("pics"): await pic("%s_mends" % id)
	var took := 2.5
	while b.turns_back and took < 20.0:
		await step(6)
		took += F * 6.0
		if Main.args.has("trace"): say("   back %.1f s: %s %.2f, %.1f m from home, goes %.1f m/s, stuck %.1f" % [took, b.st, b.share(), b.flat(b.home), b.vel.length(), b.stuck])
	var ok: bool = word.any(func(q: String) -> bool: return "will not leave" in q) and turned < 5.0 and (half < 0.97 or at_turn > 0.8) and half > at_turn and held and took < 12.0 and b.share() > 0.99 and ends == [[id, false]]
	say("%s%-18s its floor %.0f m, the line at %.0f; he went %.1f m from the middle; said: %s; turned after %.1f s at %.0f %% (had %.0f), %.0f %% 2.5 s later, %s, whole and %s after %.1f s, ended %s" % ["" if ok else "!! ", id, float(L.r), R, farthest, word, turned, at_turn * 100.0, was * 100.0, half * 100.0, "a blow took nothing" if held else "COULD BE STRUCK", b.st, took, ends])

# ---------------------------------------------------------------- as a player does

func truly(id: String, at: Vector3) -> void:
	Trial.hand = float(Main.args.get("hand", "0.7"))
	var classes: Array = ["warrior", "magician"] if Main.args.get("cls", "both") == "both" else [Main.args.cls]
	for cls: String in classes:
		var tree := Plays.tree(cls)
		if tree: Plays.listen(tree)
		var won := 0
		_said = false
		var secs_ := 0.0
		var lines := []
		var sums := {}
		var n := int(Main.args.get("n", "4"))
		_came = {}
		_worst = {}
		_met = {}
		_near = 0.0
		_back = 0.0
		_dry = 0.0
		_did = {}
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
		say("   %s %s, why: met him a minute (each so much of him): %s; it was at him %.0f %% of the time, no mana for %.0f %%; it got back %.2f of its health a try" % [id, cls, ", ".join(list.slice(0, 6).map(func(k: String) -> String: return "%s %.1f (%.3f)" % [k.trim_prefix(id + "_"), _met.get(k, 0) * 60.0 / maxf(1.0, secs_), sums[k] * n / maxf(1.0, _met.get(k, 0))])), _near * 100.0 / maxf(1.0, secs_), _dry * 100.0 / maxf(1.0, secs_), _back / n])
		var mine: float = _did.values().reduce(func(x: float, y: float) -> float: return x + y, 0.0)
		var ways := _did.keys()
		ways.sort_custom(func(x: String, y: String) -> bool: return _did[x] > _did[y])
		say("   %s %s, his own harm: %s" % [id, cls, ", ".join(ways.slice(0, 9).map(func(k: String) -> String: return "%s %.0f %%" % [k, _did[k] * 100.0 / maxf(1.0, mine)]))])
		say("   %s %s, worst blow %s; came: %s; hurt by: %s" % [id, cls, _heaviest(), ", ".join(_came.keys().map(func(k: String) -> String: return "%s %d" % [k, _came[k]])), ", ".join(list.slice(0, 7).map(func(k: String) -> String: return "%s %.2f" % [k, sums[k]]))])

## adds=1 (or adds=dragon,elixir,scrolls): what Robin added on 2026-12-30, the most anyone has of it without luck: five sure scrolls on every piece, the elixir of might of his level, and from 30 on the dawnling beside her.
func _adds(cls: String, size: int) -> void:
	var w := str(Main.args.adds)
	if w == "1": w = "dragon,elixir,scrolls"
	var took := 0
	if "scrolls" in w:
		for slot: String in Sheet.gear.keys():
			if not Items.takes_scrolls(Sheet.gear[slot]): continue
			var id := "scroll_%s_sure_%d" % ["might" if slot == "weapon" else "heart", size]
			for i in 5:
				Sheet.give(Items.make(id))
				for k in Sheet.bag.size():
					if Sheet.bag[k].is_empty() or Sheet.bag[k].item.id != id: continue
					if Sheet.scroll(k, {"gear": slot}).get("took", false): took += 1
					break
	var drank := ""
	if "elixir" in w and Sheet.level >= 10:
		drank = "elixir_might_%d" % (3 if Sheet.level >= 50 else 2 if Sheet.level >= 30 else 1)
		Sheet.give(Items.make(drank))
		if not Combat.use("item:" + drank): say("!! %s is not drunk" % drank)
	if "dragon" in w and cls == "magician" and Sheet.level >= 30:
		Sheet.gain_skill("m_dragon")
		if not Dawnling.out: Dawnling.calls()
	Combat.hero.hp = Combat.hero.hp_max
	if not _said: say("   with %d scrolls, %s%s" % [took, drank if drank else "no elixir", ", the dawnling" if cls == "magician" and Dawnling.out and Dawnling.known() else ""])
	_said = true

## gear=real: what a hero has on who comes there by playing, after what Ross's heroes wore at level 6 and 7: he a mace and a shield, she a staff, the weapon of the own tier, some pieces of it, the others plain ones of the tier before.
## At 6 that makes 342 health for him and 261 for her, as in Ross's hours. In the first level of a tier only the weapon is new.
const OWN := {"warrior": ["weapon", "feet", "hands", "head", "legs", "chest", "shoulders", "offhand"], "magician": ["weapon", "feet", "hands", "legs", "head", "chest", "shoulders"]}
const MANY := {"warrior": [1, 4, 4, 5, 6], "magician": [1, 3, 3, 4, 5]}      ## how many of them, when the tier has been open for 0, 1, 2 ... levels
static func as_he_comes() -> String:
	var t := Items.tier_of(Sheet.level)
	var n: int = int(Main.args.get("pieces", MANY[Sheet.cls][Sheet.level % 5]))      # pieces=5: so many of his own tier; at 60 no level comes any more, only pieces
	var l: Array = OWN[Sheet.cls]
	Sheet.gear.erase("offhand")
	for i in l.size():
		var tier := t if i < n else maxi(0, t - 1)
		var kind := {"weapon": "mace" if Sheet.cls == "warrior" else "staff", "offhand": "shield"}.get(l[i], "%s_%s" % [Sheet.cls, l[i]]) as String
		Sheet.gear[l[i]] = Items.make("%s_%02d" % [kind, tier], "uncommon" if i < n else "common")
	Sheet._changed()
	Combat.hero.hp = Combat.hero.hp_max
	return "(as he really comes at level %d: %.0f health, %.0f %% of a blow of steel comes through; %s)" % [Sheet.level, Combat.hero.hp_max, Rules.share_through(Sheet.stats().armour, Sheet.level) * 100.0, ", ".join(Sheet.gear.values().map(func(q: Dictionary) -> String: return "%s (%s)" % [q.name, q.rarity]))]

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
	var gear := str(Main.args.get("gear", "uncommon"))
	var as_he_is: bool = gear == "real"
	var tree := Plays.tree(cls)
	_be(cls, maxi(1, level - int(Main.args.get("under", "0"))), Plays.hands(tree), "common" if as_he_is else gear)
	if as_he_is:
		var words := as_he_comes()
		if not _said: say(words)
		_said = true
	if tree and Plays.points(tree) > 0: say("!! %d points could not be put" % Sheet.points_free())
	Plays.arms()
	if Main.args.has("trk") or Main.args.has("all"): Plays.trinkets(Array(str(Main.args.get("trk", "")).split(",", false)))
	if Main.args.has("all"): Plays.everything(Array(str(Main.args.get("trk", "")).split(",", false)))
	var old: bool = tree == "" or Main.args.get("order", "") == "old"
	var pot := 1
	for i in [12, 22, 32, 42, 52]: if level >= i: pot += 1
	Sheet.give(Items.make("potion_health_%d" % pot), 3)
	Extras._waits.clear()
	var h := Combat.hero
	h.auras.clear()
	if Main.args.has("all"): Plays.drinks()
	h.dead = false
	h.hp = h.hp_max
	if Main.args.has("adds"): _adds(cls, pot)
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
	var all: Array = Sheet.known.keys().filter(func(k: String) -> bool: return Rules.ability(k).kind != "passive" and not k in ["w_attack", "m_wand", "m_dragon", "m_crystal_tomb", "m_blink", "m_wellspring", "w_pommel", "m_hush", "w_war_cry", "m_kindled_mind", "w_skyfall", "w_charge", "w_hamstring"])
	all.sort_custom(func(x: String, y: String) -> bool: return float(Does.num(x).cd) > float(Does.num(y).cd))
	if not old: for q in ["m_wellspring", "w_war_cry"]: if Sheet.known.has(q): all.append(q)
	var t := 0.0
	var drunk := 0
	var way := Vector3.ZERO
	var tick := 0
	gave_up = 0
	var held := 0           ## so many frames he has pressed on and not moved
	var been := Vector3.ZERO
	var round_ := 0
	var side_ := 1.0
	var was_ := {}
	var pressed := 0.0      ## gear=real: one key in a third of a second, as Ross's player
	var _on: Mob = null
	var up := pack.duplicate()      # who still stands
	while not up.is_empty() and not h.dead and t < 600.0 and gave_up == 0:
		await step()
		t += F
		tick += 1
		_since = t
		if b.far(h) <= float(b.K.reach) + 0.7: _near += F      # struck by plain blows, as mob.gd asks it
		if h.power_kind == "mana" and h.power < h.power_max * 0.05: _dry += F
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
		if boss and not Main.args.has("leaves"): for q in (b as Boss).helpers: if is_instance_valid(q) and not q.dead and not q.out and (u == b or q.far(h) < u.far(h)): u = q
		if u.is_("gone") or u.is_("sealed"): u = b
		if Combat.target != u and not u.is_("gone"): Combat.aim_at(u)
		if tick % 3 == 0:
			var stand: Vector3 = u.at + (h.at - u.at).normalized() * (u.r + h.r + (15.0 if far else 1.3))
			if stand.distance_to(mid) > room * 0.92: stand = mid + (stand - mid).normalized() * room * 0.9
			if (far and u.far(h) < 26.0 or u.is_("gone")) and h.at.distance_to(mid) < room * 0.75: stand = h.at      # no need to go anywhere
			elif far: stand = mid
			way = Trial.step(stand)
			# a stump or a stone before him: he goes round it (pressed straight on he stood there and was shot, 8 fights in 60 with a goblin hunter)
			held = held + 3 if way != Vector3.ZERO and h.can_move() and h.at.distance_to(been) < 0.05 else 0
			been = h.at
			if held > 24:
				round_ = 40
				held = 0
				side_ = -side_
			round_ = maxi(0, round_ - 3)
			if round_ > 0 and way != Vector3.ZERO: way = way.rotated(Vector3.UP, side_ * 1.4)
		var hot := Trial.danger(h.at) > 0.0
		if way != Vector3.ZERO and h.can_move():
			main.view.yaw = lerp_angle(main.view.yaw, atan2(way.x, way.z), 0.5)
			_keys(Vector2(0, 1))
			if hot and hero().dash_wait <= 0.0 and not h.has("w_bladestorm") and Trial.reds.any(func(r: Dictionary) -> bool: return not r.misses and r.until - Mobs.clock < 0.45): act("dodge")
		else:
			_keys(Vector2.ZERO)
			main.view.yaw = lerp_angle(main.view.yaw, atan2(u.at.x - h.at.x, u.at.z - h.at.z), 0.5)
		if Main.args.has("trace") and fmod(t, 3.0) < F: say("      he at %.1f, %.1f, %.1f, the foe at %.1f, %.1f, %.1f; his way %s, may strike it: '%s', attacks %s" % [h.at.x, h.at.y, h.at.z, u.at.x, u.at.y, u.at.z, way, Does.why_not(Does.num("w_attack"), u) if not far else "", Does.attacking])
		if h.share() < 0.42 and drunk < most and Combat.use("potion:potion_health_%d" % pot): drunk += 1
		if Main.args.has("trk"): Plays.presses()
		if u.is_("gone"): continue
		if way == Vector3.ZERO and not Does.attacking: Combat.attack(true)
		pressed -= F
		if (pressed > 0.0 if as_he_is else tick % 5 != 0) or not h.cast.is_empty(): continue
		if u.cast and u.cast.get("can_break", true) and float(u.cast.get("t", 0.0)) > 0.4:
			var k := "m_hush" if far else "w_pommel"
			if Sheet.known.has(k) and Does.soon(k) <= 0.0 and Combat.use(k): continue
		if h.share() < 0.5 and Sheet.known.has("w_second_wind") and Does.soon("w_second_wind") <= 0.0 and Does.why_not(Does.num("w_second_wind"), null) == "" and Plays.clear(): Combat.use("w_second_wind")
		if as_he_is and randf() < 0.5: all.reverse()      # who is new to his skills presses what comes to hand, and so does Ross's player
		for k: String in (all if old or as_he_is else Plays.turn(tree, all, u)):
			var N := Does.num(k)
			if N.kind in ["cast", "channel"] and not N.get("moves", false) and (way != Vector3.ZERO or hot) or h.has(k) or N.aim == "round" and u.far(h) > 4.0: continue
			if k == "w_second_wind" or Does.soon(k) > 0.0 or Does.why_not(N, u): continue
			if k == "w_armorbreaker" and float(u.aura(k).get("left", 0.0)) > 3.0: continue      # it does not grow by being laid again, and he sees that it lies there
			if Combat.use(k, u.at if N.aim in ["place", "line"] else null):
				pressed = 0.35
				break
	_keys(Vector2.ZERO)
	Combat.attack(false)
	if gave_up > 0 and not h.dead: say("   !! %s gave up: he stood %.0f m from the middle" % [id, h.at.distance_to(mid)])
	var took: float = (b as Boss).fight_t if boss else t
	up = up.filter(func(q: Variant) -> bool: return is_instance_valid(q) and not q.dead)
	var left_: float = up.reduce(func(x: float, q: Mob) -> float: return x + q.share(), 0.0) / many
	var struck_: float = (1.0 - left_) * full / maxf(1.0, took) / Rules.curve("par_power", level)
	var o := {"dps": struck_, "won": up.is_empty(), "t": took, "hp": h.share(), "boss": left_, "drunk": drunk}
	await secs(0.5)
	return o
