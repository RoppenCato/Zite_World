extends Bot
## Lives a whole life by itself: fells what is of his level where it lives, takes what it leaves, wears what is better, learns, puts his talents, and goes on to the next place; says for each level how long it took, how
## near he came to falling and what he wears. Owner: Norm. Not one of tools/all.sh: it takes minutes.
##     T=900 MOST=880 sh tools/play.sh life C:/folder class=warrior to=15        class=warrior|magician  from=1  to=60  quests=0.72 (what quests give beside each kill)  boss=1 (the bosses of his level too)
##     taste=10: he does not live from level to level: he goes from area to area (those of the levels from= to=, or area=moonpool,silkwood), is set to its level in uncommon things of it, under 8 in common ones (dress=rare: others) and fights ten times; kinds=1: each kind of mob by itself, and what struck him; trace=1: a line each second
##     duel=4v5:goblin_scavenger,goblin_scavenger/5v5:meadow_wolf: he, of level 4, against just those two of level 5, ten times, then the next (rank=elite, dress=, n=)
##     tree=warlord: his points go down that tree, he presses his skills as it is played (plays.gd) and says at the end of each level or area what he used; the guardian carries his shield. Without it: the class's main tree, whatever is ready, the longest wait first
##     builds=16,31,45,60: only what each tree has at those levels: its points, its skills, what he holds; nothing is fought
##     shot=0.6: so much of her power in the sparks of staff and wand, whatever the table says; hands=one: wand and orb (or sword and shield) whatever the tree
##     as=24 with taste: he is of that level in all those areas
##     trees=warlord,berserker,guardian as=24,44,59: a row for each tree at each of those levels: taste= fights (10) in two areas, then the whole level lived lives= times (2); "| tree | level | ..." for the table in docs/state/rules.md
## He is carried between areas; the way is reckoned at a run (5.4 m/s). What he cannot tell: whether it is fun.

const LATE := {"w_second_wind": 0.5, "w_iron_skin": 0.5, "w_aegis": 0.45}      ## what he keeps until he has no more health than that
const Plays := preload("res://tests/plays.gd")
const AREAS := {24: ["wyvern_roost", "scarab_dunes"], 44: ["mirror_lake", "giants_steading"], 59: ["shattered_gardens", "evernight_castle"]}
var tree := ""           ## the one that was asked for
var walked := 0.0        ## seconds of way he was carried
var kills := 0
var falls := 0
var least := 1.0
var level_t := 0.0
var level_kills := 0
var worn := {}
var found := {}
var places := {}
var kinds := {}          ## of each kind: [fights, seconds, share of his health struck off him, most foes at once, falls, {what struck him: share}]
var only := {}           ## taste: he stays in this area
var now := []            ## the row of kinds that is being filled,
var set_out := [0.0, 1.0]      ## when, and with how much health,
var last := []           ## what struck him since: "3.2 swing 12"
var many := 1            ## and how many were at him at once
var sums := [0, 0.0, 0.0, 0]   ## of the level: fights, seconds, share struck off him, falls

func _hands() -> bool: return Plays.hands(tree) and Main.args.get("hands", "") != "one"

func play() -> void:
	var cls := str(Main.args.get("class", "warrior"))
	var from := int(Main.args.get("from", "1"))
	var to := int(Main.args.get("to", "60"))
	Save.began = true
	Sheet.make("Wanderer", cls, {})
	if Main.args.has("shot"): for k: String in ["staff", "wand"]: Data.table("items").gear.kinds[k].shot = float(Main.args.shot)
	if Main.args.has("tree"): tree = Plays.tree(cls)
	if tree: Plays.listen(tree)
	if from > 1:
		Sheet.set_level(from)
		Sheet.outfit(from, "uncommon", _hands())
		Sheet.learn_all()
	Bus.it.felled.connect(_felled)
	Bus.it.hit.connect(_hurt)
	Bus.it.got.connect(func(i: Dictionary, _n: int) -> void: if i.has("rarity") and i.has("slot"): found[i.rarity] = int(found.get(i.rarity, 0)) + 1)
	Trial.watches = true      # he heeds the shapes on the ground
	_grow()
	if Main.args.has("duel"):
		for d: String in str(Main.args.duel).split("/"):
			var w := d.get_slice(":", 0).split("v")
			await _duel(int(w[0]), Array(d.get_slice(":", 1).split(",")), int(w[1]))
		return
	if Main.args.has("builds"): return _builds()
	if Main.args.has("trees"):
		await _rows()
		return
	if Main.args.has("taste"):
		await _taste(from, to)
		return
	while Sheet.level < to:
		var was := Sheet.level
		var t0 := played + walked
		level_kills = kills
		least = 1.0
		var fell := falls
		var guard := 0
		while Sheet.level == was and guard < 260:
			guard += 1
			await _hunt()
			if falls - fell > 6:
				say("!! level %d: he falls again and again (%s)" % [was, _where()])
				_kinds()
				return
		if Sheet.level == was: return say("!! level %d does not end: %d fights, xp %d of %d, %s" % [was, guard, Sheet.xp, Rules.xp_to(was), _where()])
		if Main.args.has("kinds"):
			_kinds()
		kinds.clear()
		_quests(was)
		_grow()
		var m := (played + walked - t0) / 60.0
		say("level %2d in %4.1f min, %2d felled, %d falls, a fight %4.1f s and %2.0f %%, coins %d, %s" % [was, m, kills - level_kills, falls - fell, sums[1] / maxf(1.0, sums[0]), sums[2] / maxf(1.0, sums[0]) * 100.0, Sheet.coins, _wears()])
		sums = [0, 0.0, 0.0, 0]
		if tree: for l: String in Plays.told(tree): say("   %s: %s" % [tree, l])
	say("from %d to %d in %.1f hours; %d felled, %d falls; found %s" % [from, to, (played + walked) / 3600.0, kills, falls, str(found)])

## Whatever strikes him, on the way to a fight, in it or after it, belongs to the one he set out for.
func _hurt(_a: Unit, b: Unit, n: float, h: Dictionary) -> void:
	if b != Combat.hero or now.is_empty(): return
	many = maxi(many, Mobs.list.filter(func(u: Unit) -> bool: return not u.dead and u.foe and u.in_fight).size())
	var part := n / b.hp_max
	last.append("%.1f %s %.0f" % [played - set_out[0], h.id, part * 100.0])
	now[2] += part
	sums[2] += part
	now[5][h.id] = float(now[5].get(h.id, 0.0)) + part
	if h.get("absorbed", 0.0) > 0.0: now[5]["(his shield took)"] = float(now[5].get("(his shield took)", 0.0)) + float(h.absorbed) / b.hp_max

func _kinds() -> void:
	for k: String in kinds:
		var K: Array = kinds[k]
		var by: Array = K[5].keys()
		by.sort_custom(func(a: String, b: String) -> bool: return K[5][a] > K[5][b])
		say("      %-22s %2d fights, %4.1f s, costs %3.0f %%, %3.1f at once, %d falls   (%s)" % [k, K[0], K[1] / K[0], K[2] / K[0] * 100.0, float(K[3]) / K[0], K[4], ", ".join(by.slice(0, 5).map(func(b: String) -> String: return "%s %.0f" % [b, K[5][b] / K[0] * 100.0]))])

## Area by area, each at its own level, a few fights in things of that level.
func _taste(from: int, to: int) -> void:
	var n := int(Main.args.taste)
	var all := Zones.areas().filter(func(a: Dictionary) -> bool: return not a.get("mobs", []).is_empty() and _level_of(a) >= from and _level_of(a) <= to and (not Main.args.has("area") or a.id in str(Main.args.area).split(",")))
	all.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return _level_of(a) < _level_of(b))
	for a: Dictionary in all:
		only = a
		var level := int(Main.args.get("as", _level_of(a)))
		Sheet.set_level(level)
		Sheet.outfit(level, str(Main.args.get("dress", "common" if level < 8 else "uncommon")), _hands())
		Sheet.learn_all()
		_grow()
		await _tastes(level, n)
		say("level %2d: %4.1f s, %3.0f %% a fight, %d falls in %d, %s" % [level, sums[1] / maxf(1.0, sums[0]), sums[2] / maxf(1.0, sums[0]) * 100.0, sums[3], sums[0], a.id])
		if tree: for l: String in Plays.told(tree): say("   %s: %s" % [tree, l])
		now = []
		if Main.args.has("kinds"): _kinds()

## So many fights where he is, without growing.
func _tastes(level: int, n: int) -> void:
	var p := Loot.potion(level)
	if Sheet.count(p) < 5: Sheet.give(Items.make(p), 5 - Sheet.count(p))
	kinds.clear()
	sums = [0, 0.0, 0.0, 0]
	var guard := 0
	while int(sums[0]) < n and guard < n * 3:
		guard += 1
		Sheet.xp = 0
		await _hunt()
		if Sheet.level != level: Sheet.set_level(level)

func _rows() -> void:
	for t: String in str(Main.args.trees).split(","):
		for l: String in str(Main.args.get("as", "24,44,59")).split(","):
			var level := int(l)
			var all := [0, 0.0, 0.0, 0]
			var each := []
			await _anew(t, level)
			for id: String in AREAS[level]:
				only = Zones.areas().filter(func(a: Dictionary) -> bool: return a.id == id)[0]
				await _tastes(level, int(Main.args.get("taste", "10")))
				for i in 4: all[i] += sums[i]
				each.append("%s %.1f s %.0f %% %d falls" % [id, sums[1] / maxf(1.0, sums[0]), sums[2] / maxf(1.0, sums[0]) * 100.0, sums[3]])
			var told := Plays.told(t)
			only = {}
			var n := int(Main.args.get("lives", "2"))
			var time := 0.0
			var on_way := 0.0
			var fell := falls
			var did := 0
			for i in n:
				await _anew(t, level)
				var t0 := played + walked
				var w0 := walked
				var guard := 0
				while Sheet.level == level and guard < 260 and falls - fell < 9 * n:
					guard += 1
					await _hunt()
				if Sheet.level == level: say("!! %s %d: the level does not end, %d falls, %s" % [t, level, falls - fell, _where()])
				time += (played + walked - t0) / 60.0 / n
				on_way += (walked - w0) / 60.0 / n
				did += kills
			say("| %s | %d | %.1f s | %.0f %% | %d of %d | %.1f min | %d of %d | %s | %.1f min of it on the way |" % [t, level, all[1] / maxf(1.0, all[0]), all[2] / maxf(1.0, all[0]) * 100.0, all[3], all[0], time, falls - fell, did, "; ".join(each), on_way])
			for x: String in told: say("   %s %d: %s" % [t, level, x])

## What the player of the computer makes of each tree (Plays.points, Plays.arms).
func _builds() -> void:
	for l: String in str(Main.args.builds).split(","):
		for t: String in Plays.SECOND:
			_be(str(Data.table("talents")[t].cls), int(l), Plays.hands(t), "uncommon")
			var over := Plays.points(t)
			Sheet.learn_all()
			Plays.arms()
			var R := Talents.rows()
			var has := Sheet.points.keys()
			has.sort_custom(func(a: String, b: String) -> bool: return [R[a].tree != t, R[a].row, R[a].col] < [R[b].tree != t, R[b].row, R[b].col])
			say("%s%s %s: %s" % ["" if over == 0 else "!! %d points left; " % over, t, l, ", ".join(has.map(func(k: String) -> String: return "%s%s %d/%d" % ["" if R[k].tree == t else "+", k, Sheet.points[k], int(R[k].max)]))])
			say("   presses %s; holds %s and %s" % [", ".join(Plays.skills()), Sheet.gear.weapon.name, Sheet.gear.get("offhand", {}).get("name", "nothing")])

## Another hero: of that tree and level, whole, in uncommon things of it, with coins for food and potions.
func _anew(t: String, level: int) -> void:
	Combat.let_go()
	if hero().down or Combat.hero.dead:
		Folk.rise()
		await secs(1.0)
	var c := World.spot("start")
	await tp(c.x, c.z)
	tree = t
	Sheet.make("Wanderer", str(Data.table("talents")[t].cls), {})
	Sheet.set_level(level)
	Sheet.outfit(level, "uncommon", Plays.hands(t))
	Sheet.learn_all()
	Sheet.gain_coins(roundi(Rules.coins(level) * 40.0))
	_grow()
	Plays.listen(t)
	Does.waits.clear()
	Extras._waits.clear()
	kinds.clear()
	places.clear()
	kills = 0      # he is there already: the first way does not count
	Combat.hero.auras.clear()
	Combat.hero.hp = Combat.hero.hp_max
	if Combat.hero.power_kind == "mana": Combat.hero.power = Combat.hero.power_max

## He, whole and rested, against just those, in an open place, n times.
func _duel(level: int, ids: Array, at: int) -> void:
	Camps.on = false
	Mobs.lawless = true
	var n := int(Main.args.get("n", "10"))
	Sheet.set_level(level)
	Sheet.outfit(level, str(Main.args.get("dress", "common" if level < 8 else "uncommon")), _hands())
	Sheet.learn_all()
	_grow()
	var c := World.spot("start")
	var time := 0.0
	var took := []
	var left := []
	var fell := falls
	for i in n:
		Mobs.clear()
		if hero().down or Combat.hero.dead: Combat.rise(Vector3(c.x, World.height(c.x, c.z), c.z))
		await tp(c.x, c.z)
		Extras._waits.clear()
		Does.waits.clear()
		Combat.hero.hp = Combat.hero.hp_max
		Combat.hero.power = Combat.hero.power_max if Combat.hero.power_kind == "mana" else 0.0
		var p := Loot.potion(level)
		if Sheet.count(p) < 3: Sheet.give(Items.make(p), 3 - Sheet.count(p))
		var all: Array[Mob] = []
		for k in ids.size(): all.append(Mobs.spawn(ids[k], Trial.before(18.0, (k - (ids.size() - 1) * 0.5) * 2.5), at, str(Main.args.get("rank", ""))) as Mob)
		for m in all: m.pals = all
		await step(3)
		now = [0, 0.0, 0.0, 0, 0, {}]
		set_out = [played, 1.0]
		last.clear()
		var r := await bout(all[0], 60.0)
		time += r.t / n
		took.append(roundi(now[2] * 100.0))
		left.append(0 if hero().down else roundi(Combat.hero.share() * 100.0))
	var mean := 0.0
	for x: int in took: mean += float(x) / n
	say("level %d %s against %s of level %d%s: %.1f s, struck off him %.0f %% (each: %s), left at the end: %s, %d falls in %d" % [level, Sheet.cls, " and ".join(ids), at, " " + str(Main.args.rank) if Main.args.has("rank") else "", time, mean, took, left, falls - fell, n])
	if tree: for l: String in Plays.told(tree): say("   %s: %s" % [tree, l])
	now = []

## The middle of the levels of those who live there.
func _level_of(a: Dictionary) -> int:
	var lo := 99
	var hi := 1
	for m: Dictionary in a.mobs:
		lo = mini(lo, int(m.levels[0]))
		hi = maxi(hi, int(m.levels[1]))
	return clampi(roundi((lo + hi) * 0.5), 1, 60)

## The things the quests of a level give (their xp is in quests=): of what he may choose the better one. Those of bosses only with boss=1.
func _quests(level: int) -> void:
	for id: String in Data.table("quests").quests:
		var q: Dictionary = Data.table("quests").quests[id]
		if int(q.level) != level or not Main.args.has("boss") and q.tasks.any(func(t: Dictionary) -> bool: return t.kind == "boss"): continue
		for g: Dictionary in q.get("with", []) + q.get("gift", []): Sheet.give(Quests.make(g, id), int(g.get("n", 1)))
		var best := {}
		var most := -INF
		for c: Dictionary in Quests.picks(id):
			var w := _worth(c) - (_worth(Sheet.gear.get(c.slot, {})) if c.get("slot", "") in Sheet.gear else 0.0)
			if w > most:
				most = w
				best = c
		if best: Sheet.give(best)
		Sheet.gain_coins(Quests.coins(id))
	_dress()

func _felled(u: Unit, _by: Unit) -> void:
	if u == Combat.hero:
		falls += 1
		if Main.args.has("kinds") and now: say("   he fell: %.0f s after he set out with %.2f, %d at him, %s; potions left %d (waits %.0f s); %s" % [played - set_out[0], set_out[1], many, Mobs.list.filter(func(q: Unit) -> bool: return not q.dead and q.foe and q.in_fight).map(func(q: Unit) -> String: return "%s %+d %s %.2f" % [q.id, q.level - Sheet.level, q.rank, q.share()]), Sheet.count(Loot.potion(Sheet.level)), Extras.ready("potion:" + Loot.potion(Sheet.level), {}).left, last.slice(-6)])
		sums[3] += 1
		if now: now[4] += 1
	elif u.foe:
		kills += 1
		var q := float(Main.args.get("quests", "0.72"))
		if q > 0.0: Sheet.gain_xp(int(q * Rules.xp_for(u.level, Sheet.level, u.rank)), "quest")

## Somebody living is at him (Combat.hero.in_fight stays some seconds after the last blow).
func _beset() -> bool: return Mobs.list.any(func(u: Unit) -> bool: return not u.dead and u.foe and u.in_fight and u.far(Combat.hero) < 40.0)

func _where() -> String: return "at %.0f, %.0f in %s" % [hero().at.x, hero().at.z, str(Zones.area_at(hero().at.x, hero().at.z).get("name", Zones.at(hero().at.x, hero().at.z)))]

## The area whose mobs suit him: of his level, or one lower.
func _area() -> Dictionary:
	if only: return only
	var best := {}
	var least_ := INF
	for a: Dictionary in Zones.areas():
		for m: Dictionary in a.get("mobs", []):
			var lo := int(m.levels[0])
			var hi := int(m.levels[1])
			var d := (4.0 if Mobs.kind(m.id).get("rank", "") == "elite" else 0.0) + absf(clampf(Sheet.level, lo, hi) - Sheet.level) * 3.0 + absf((lo + hi) * 0.5 - Sheet.level) + (0.0 if hi <= Sheet.level + 2 else 1.5) + 0.8 * float(places.get(a.id, 0))
			if d < least_:
				least_ = d
				best = a
	return best

func _hunt() -> void:
	if hero().down or Combat.hero.dead:
		await secs(1.0)
		if hero().down or Combat.hero.dead:
			Folk.rise()
			await secs(1.0)
		Combat.hero.hp = Combat.hero.hp_max
	var a := _area()
	if Vector2(hero().at.x - a.x, hero().at.z - a.z).length() > float(a.r) + 25.0:
		var way := Vector2(hero().at.x - a.x, hero().at.z - a.z).length()
		if kills > 0 or Main.args.get("from", "1") == "1" and not Main.args.has("trees"): walked += way / 5.4      # who begins at level 30 is there already
		var hubs := Zones.hubs().duplicate()      # he has been in the next town on his way, so its stone is where he rises
		hubs.sort_custom(func(p: Dictionary, q: Dictionary) -> bool: return Vector2(p.x - a.x, p.z - a.z).length() < Vector2(q.x - a.x, q.z - a.z).length())
		Stones.been[hubs[0].id] = true
		await tp(a.x, a.z)
		await secs(0.6)
	var to: Unit = null
	var d := INF
	for u in Mobs.list:
		if u.dead or not u.foe or u.rank in ["boss", "rare"] or u.level > Sheet.level + 2: continue
		var q := u.far(Combat.hero) + maxf(0.0, Sheet.level - 3 - u.level) * 30.0
		if q < d:
			d = q
			to = u
	if to == null or d > 140.0:      # nobody here: a little further on
		places[a.id] = int(places.get(a.id, 0)) + (1 if to == null else 0)
		var w := randf() * TAU
		await tp(a.x + sin(w) * a.r * 0.6, a.z + cos(w) * a.r * 0.6)
		walked += 8.0
		await secs(1.5)
		return
	if Combat.hero.share() < 0.7 or (Combat.hero.power_kind == "mana" and Combat.hero.power < Combat.hero.power_max * 0.35):
		var meal := ("drink:drink_%d" if Combat.hero.power_kind == "mana" and Combat.hero.power < Combat.hero.power_max * 0.6 else "food:food_%d") % Loot.size(Sheet.level)
		if not Combat.hero.in_fight and Sheet.count(meal.get_slice(":", 1)): Combat.use(meal)
		await until(func() -> bool: return Combat.hero.share() > 0.9 and (Combat.hero.power_kind != "mana" or Combat.hero.power > Combat.hero.power_max * 0.85) or _beset() or hero().down, 40.0)
	Combat.aim_at(to)
	var K: Array = kinds.get_or_add("%s%s %+d" % [to.id, "" if to.rank == "" else "*", to.level - Sheet.level], [0, 0.0, 0.0, 0, 0, {}])
	now = K
	many = 1
	set_out = [played, Combat.hero.share()]
	last.clear()
	var near := 6.0 if Sheet.cls == "warrior" else 24.0
	await go(to.at.x, to.at.z, near + to.r, 25.0, func() -> bool: return Combat.hero.in_fight or hero().down)
	if to.far(Combat.hero) > 40.0 and not Combat.hero.in_fight:      # he found no way
		walked += 5.0
		var p := to.at + Vector3(hero().at.x - to.at.x, 0, hero().at.z - to.at.z).normalized() * near
		await tp(p.x, p.z)
	var r := await bout(to, 45.0)
	if r.has("blind"):      # a wall or a rock between them: a person walks round it, he is carried
		walked += 6.0
		played -= float(r.t)
		var side := Vector3(hero().at.x - to.at.x, 0, hero().at.z - to.at.z).normalized() * 6.0
		for i in 8:
			var p := to.at + side.rotated(Vector3.UP, i * TAU / 8.0)
			await tp(p.x, p.z)
			if Combat.sees(Combat.hero, to): break
		r = await bout(to, 45.0)
		if r.has("blind"): return Mobs.remove(to)      # it does not count
	least = minf(least, Combat.hero.share())
	K[0] += 1
	K[1] += r.get("t", 0.0)
	K[3] += many
	sums[0] += 1
	sums[1] += r.get("t", 0.0)
	if r.get("t", 0.0) >= 44.0 and not to.dead:
		say("!! level %d: %s (level %d) did not fall in 45 s, it has %.0f %% left, %.0f m off, is about %s; he may not strike it: '%s'; sees it %s; %s to %s, power %.0f" % [Sheet.level, to.id, to.level, to.share() * 100.0, to.far(Combat.hero), to.st if to is Mob else "", Does.why_not(Does.num("w_attack" if Sheet.cls == "warrior" else "m_fireball"), to), Combat.sees(Combat.hero, to), str(Combat.hero.at.round()), str(to.at.round()), Combat.hero.power])
		Mobs.remove(to)
	if hero().down: return
	for i in 4:      # what lies there
		var c := Mobs.corpse(hero().at, 40.0)
		if c == null: break
		walked += c.far(Combat.hero) / 5.4
		if not Mobs.take(c): break
	await secs(2.6)      # and what sprang out of them (Drops)
	for q: Drops.Piece in Drops.list.duplicate(): if q.lain >= 0.0: Drops.take(q)
	_dress()
	await step(6)

## One whom he chose, and whoever comes to its help; then he breathes. He steers by the keys, steps out of the shapes on the ground (four of five, and not at once), drinks when it goes badly, keeps what saves him until then.
func bout(first: Unit, most := 45.0) -> Dictionary:
	var t := 0.0
	var h := Combat.hero
	var all: Array = Sheet.known.keys().filter(func(id: String) -> bool: return Rules.ability(id).kind != "passive" and not id in ["w_attack", "m_wand", "m_crystal_tomb", "m_blink", "m_wellspring"])
	all.sort_custom(func(a: String, b: String) -> bool: return float(Does.num(a).cd) > float(Does.num(b).cd))
	if tree: all = Plays.skills()
	var warrior := Sheet.cls == "warrior"
	var reach := 1.5 if warrior else 20.0
	var reacts := 0.0
	var heeds := true
	var blind := 0.0
	Combat.aim_at(first)
	while t < most and not hero().down:
		var to := first if is_instance_valid(first) and not first.dead and first in Mobs.list else null
		if to == null or not to.in_fight:      # somebody who is at him goes before one who still sleeps
			for u in Mobs.list: if not u.dead and u.foe and u.in_fight and u.far(h) < 30.0 and (to == null or not to.in_fight or u.far(h) < to.far(h)): to = u
		if to == null: break
		if Combat.target != to: Combat.aim_at(to)
		blind = blind + F if not to.in_fight and (t > 10.0 or not Combat.sees(h, to)) else 0.0
		if blind > 8.0:
			_keys(Vector3.ZERO)
			return {"t": t, "blind": true}
		main.view.yaw = lerp_angle(main.view.yaw, atan2(to.at.x - h.at.x, to.at.z - h.at.z), 0.5)
		var danger := Trial.danger(h.at) > 0.0
		if not danger:
			reacts = 0.0
			heeds = randf() < 0.8
		else: reacts += F
		var go_ := Vector3.ZERO
		if danger and heeds and reacts > 0.35: go_ = Trial.step(to.at + (h.at - to.at).normalized() * (reach + to.r))
		elif not warrior and to.is_("root") and to.far(h) < 9.0 and h.cast.is_empty(): go_ = (h.at - to.at).normalized()      # it is frozen to the ground: away from it
		elif to.far(h) > (reach if warrior or t < 5.0 else 28.0) or not warrior and to.far(h) > 4.0 and not Combat.sees(h, to): go_ = (to.at - h.at).normalized()      # he goes where he sees it
		_keys(go_)
		if go_ != Vector3.ZERO and danger and heeds and hero().dash_wait <= 0.0 and not h.has("w_bladestorm") and Trial.reds.any(func(r: Dictionary) -> bool: return not r.misses and r.until - Mobs.clock < 0.45): act("dodge")      # too late to walk: he dodges the way he goes
		if go_ == Vector3.ZERO or warrior:
			if not Does.attacking: Combat.attack(true)
			if roundi(t / F) % 6 == 0 and h.cast.is_empty():
				if h.share() < 0.35: for k in range(Loot.size(Sheet.level), 0, -1): if Sheet.count("potion_health_%d" % k) and Combat.use("potion:potion_health_%d" % k): break
				for id: String in (Plays.turn(tree, all, to) if tree else all):
					if h.share() > float(LATE.get(id, 1.0)): continue
					var N := Does.num(id)
					if N.kind in ["cast", "channel"] and not N.get("moves", false) and go_ != Vector3.ZERO or h.has(id) or N.aim == "round" and to.far(h) > 4.0: continue
					if Does.soon(id) > 0.0 or Does.why_not(N, to): continue
					if Combat.use(id, to.at if N.aim in ["place", "line"] else null): break
		if Main.args.has("trace") and fmod(t, 1.0) < F and to is Mob: say("   %4.1f s: %s %s hp %.2f, %.1f m off, sees him %s, %s, swing in %.1f, does %s; he %.2f, casts %s" % [t, to.id, to.st, to.share(), to.far(h), to.sees_him(), to.auras.map(func(x: Dictionary) -> String: return str(x.id)), to.swing_t, to.move.o.id if to.move else "-", h.share(), h.cast.get("id", "-")])
		await step()
		t += F
	_keys(Vector3.ZERO)
	Combat.attack(false)
	return {"t": t}

func _keys(way: Vector3) -> void:
	var y := main.view.yaw
	var f := way.x * sin(y) + way.z * cos(y)
	var l := way.x * cos(y) - way.z * sin(y)
	for q: Array in [["forward", f > 0.38], ["back", f < -0.38], ["left", l > 0.38], ["right", l < -0.38]]:
		if Input.is_action_pressed(q[0]) != q[1]: hold(q[0], q[1])

# ---- what he does with what he has ----

func _worth(i: Dictionary) -> float:
	var s := 0.0
	var main_ := "strength" if Sheet.cls == "warrior" else "intellect"
	for k: String in i.get("stats", {}): s += float(i.stats[k]) * (2.0 if k == main_ else 1.2 if k in ["crit", "haste"] else 1.0 if k == "stamina" else 0.05)
	if i.has("dmg"): s += (float(i.dmg[0]) + float(i.dmg[1])) / 2.0 / maxf(0.5, float(i.get("speed", 2.0))) * 6.0
	return s + float(i.get("armour", 0)) * 0.05

func _dress() -> void:
	for p in Sheet.bag.size():
		var q: Dictionary = Sheet.bag[p]
		if q.is_empty(): continue
		var i: Dictionary = q.item
		var slot := str(i.get("slot", ""))
		if slot == "" or i.get("cls", Sheet.cls) not in ["", Sheet.cls] or int(i.get("level", 1)) > Sheet.level: continue
		if tree == "guardian" and int(i.get("hands", 1)) == 2: continue      # he keeps his shield
		if slot == "trinket": slot = "trinket1" if Sheet.gear.get("trinket1", {}).is_empty() else "trinket2"
		var now := _worth(Sheet.gear.get(slot, {}))
		if slot == "weapon" and int(i.get("hands", 1)) == 2 and Sheet.two_great() and int(Sheet.gear.get("weapon", {}).get("hands", 1)) == 2:      # Warcrime: it takes the place of the weaker of his two
			var other := _worth(Sheet.second())
			if _worth(i) > minf(now, other) * 1.02: Sheet.wear(p, "offhand" if other <= now else "")
			continue
		if slot == "weapon" and (int(i.get("hands", 1)) == 2 or Sheet.second()): now += _worth(Sheet.gear.get("offhand", {}))
		if slot == "offhand" and int(Sheet.gear.get("weapon", {}).get("hands", 1)) == 2: continue
		if _worth(i) > now * 1.02: Sheet.wear(p)
	var room := 0
	for q: Dictionary in Sheet.bag: if q.is_empty(): room += 1
	if room < 8:      # to the seller and back
		walked += 90.0
		Sheet.sell_junk()
		for p in Sheet.bag.size():
			var q: Dictionary = Sheet.bag[p]
			if q and q.item.has("slot"):
				Sheet.gain_coins(int(q.item.get("worth", 1)))
				Sheet.bag[p] = {}

## A new level: to the trainer, and his points into one tree, row by row.
func _grow() -> void:
	var paid := true
	for q: Dictionary in Sheet.can_learn(60):
		if not q.get("ok", true): continue
		var why := Sheet.learn(q.id, int(q.rank))
		if why: paid = false
	if not paid: say("   level %d: not enough coins for all the trainer has" % Sheet.level)
	var p := Loot.potion(Sheet.level)      # four potions of his size, if he can pay them
	while Sheet.level > 3 and Sheet.count(p) < 4 and Sheet.buy(Items.make(p)) == "": pass
	for f: String in ["food", "drink"] if Sheet.cls == "magician" else ["food"]:
		var k := "%s_%d" % [f, Loot.size(Sheet.level)]
		while Sheet.count(k) < 15 and Sheet.buy(Items.make(k)) == "": pass
	walked += 40.0
	if tree:
		if Plays.points(tree) > 0: say("!! level %d: %d points could not be put" % [Sheet.level, Sheet.points_free()])
		Plays.arms()
		return
	var name_: String = Plays.MAIN[Sheet.cls]
	for round_ in 60:
		if Sheet.points_free() <= 0: break
		var put := false
		for tree: Dictionary in Talents.trees(Sheet.cls):
			if tree.get("id", "") != name_ and Data.table("talents").find_key(tree) != name_: continue
			for t: Dictionary in tree.talents:
				if Sheet.points_free() > 0 and Sheet.put_talent(t.id) == "": put = true
		if not put: name_ = Talents.trees(Sheet.cls).map(func(t: Dictionary) -> String: return str(Data.table("talents").find_key(t))).filter(func(n: String) -> bool: return n != name_)[0]

func _wears() -> String:
	var tiers := []
	for s: String in Sheet.gear: if Sheet.gear[s] and not s.begins_with("trinket"): tiers.append(int(Sheet.gear[s].get("level", 1)))
	var sum := 0
	for t: int in tiers: sum += t
	var w: Dictionary = Sheet.gear.get("weapon", {})
	return "%d pieces of level %.0f, %s (%s)" % [tiers.size(), sum / maxf(1.0, tiers.size()), w.get("name", "bare hands"), w.get("rarity", "")]
