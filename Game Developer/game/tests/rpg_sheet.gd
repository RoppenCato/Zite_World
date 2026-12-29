extends SceneTree
## The sheet and everything that can happen to it, and a field's comings and goings, without a picture:
##     Godot --path game --headless --script res://tests/rpg_sheet.gd
var bad := 0
var seen := 0
var D := RpgRules.data()

func want(ok: bool, what: String) -> void:
	seen += 1
	if ok: return
	bad += 1
	print("!! ", what)

func near(a: float, b: float, what: String, within := 1e-6) -> void: want(absf(a - b) <= within, "%s: %s, not %s" % [what, a, b])

func _init() -> void:
	for f: Callable in [fresh_ones, kept, broken, levels, points, wearing, falling, loot, stalls, forge, gems, quests, small_ones, layouts, comes_back, evening]: f.call()
	print("RPG SHEET: %d wanted, %d faults" % [seen, bad])
	quit(1 if bad else 0)

func beast(kind: String, rank := "common") -> Dictionary: return RpgRules.beast_stats(D, D.by.beasts[kind], rank)

func fresh_ones() -> void:
	for c: Dictionary in D.classes.classes:
		var s := RpgSheet.new(c.id, 5)
		want(s.stats().hp > 80.0 and s.stats().attack > 5.0, c.id + " begins with health and a weapon")
		want(s.rank(s.d.belt[0]) == 1 and D.by.skills[s.d.belt[0]]["class"] == c.id, c.id + " begins with the first skill on his belt")
		want(s.unfit(s.d.gear.weapon) == "", c.id + " can hold what he begins with: " + s.unfit(s.d.gear.weapon))
		want(s.skill_points() == 0, "%s has nothing left to spend: %d" % [c.id, s.skill_points()])

func kept() -> void:
	var s := RpgSheet.new("strider", 77)
	s.gain(9000.0)
	for i in 60: for l: Dictionary in RpgLoot.fall(s, beast("twig_goblin", "champion" if i % 9 == 0 else "common")): RpgLoot.take(s, l)
	for p: Dictionary in s.d.bag.duplicate(): if s.wear(p): break
	RpgQuests.accept(s, "q_hedge_imp")
	var t := RpgSheet.new()
	want(t.take(str_to_var(var_to_str(s.give()))), "a sheet written out and read is a sheet")
	for k: String in s.d: want(JSON.stringify(t.d[k], "", true) == JSON.stringify(s.d[k], "", true), "and the same one: " + k)
	near(t.stats().attack, s.stats().attack, "he strikes as hard")
	want(t.r.one() == s.r.one(), "his luck goes on where it was")
	var j := RpgSheet.new()
	want(j.take(JSON.parse_string(JSON.stringify(s.give()))), "through json too")
	near(j.stats().hp, s.stats().hp, "with the same health")

func broken() -> void:
	for v: Variant in [null, 3, "", [], {}, {"cls": 7}, {"cls": "nobody", "level": "x"}, {"cls": "warden", "level": 999, "xp": NAN, "gold": -5, "gear": {"weapon": {"kind": "sword"}, "tail": 3}, "bag": [1, null, {"kind": "x"}], "belt": ["nothing", 4], "ranks": {"cross_cut": "a", "wrong": 2}, "flasks": {"health": "many"}, "gems": {"gem_hp": [1]}, "quests": {"x": 1, "q_puffcap": 2}, "own": {"might": "z"}, "v": "old"}]:
		var s := RpgSheet.new()
		s.take(v)
		want(s.stats().hp > 0.0 and s.d.level >= 1 and s.d.level <= 60 and s.d.belt.size() == 8, "read %s and stands" % [v])
		s.gain(500.0)
		s.power(s.stats())
		RpgTrade.stall(s, "smith")
		for l: Dictionary in RpgLoot.fall(s, beast("puffcap")): RpgLoot.take(s, l)

func levels() -> void:
	var s := RpgSheet.new()
	want(s.gain(s.need() - 1.0) == 0 and s.d.level == 1, "one short is not a level")
	want(s.gain(1.0) == 1 and s.d.level == 2 and s.d.xp == 0.0, "and one more is")
	want(s.gain(1e12) == 58 and s.d.level == 60 and s.capped() and s.gain(1e9) == 0, "never past the top: %d" % s.d.level)
	want(s.skill_points() == RpgRules.skill_points(D, 60) - 1, "with every point still to spend")
	s = RpgSheet.new()
	for i in 200: s.gain(RpgRules.xp_for(s.d.level, 1, 10.0))
	want(s.d.level >= 4 and s.d.level <= 6, "two hundred piglets make level %d" % s.d.level)

func points() -> void:
	var s := RpgSheet.new()
	s.gain(3000.0)
	want(s.points_left() == 0, "his points go by themselves at first")
	var hp: float = s.stats().hp
	s.own_points()
	want(absf(s.stats().hp / hp - 1.0) < 0.01, "taking them over changes next to nothing")
	var n := s.points_left()
	want(n >= 0 and n < 3, "what is over: %d" % n)
	s.spend("vigour", -4)
	want(s.points_left() == n + 4 and s.spend("might", 4) and not s.spend("might", 99), "moved from one to another, never more than there are")
	want(s.lacks("wide_reap") == "at level 10" and s.learn("shield_shove") and s.d.belt[1] == "shield_shove", "a new skill lies on the belt at once")
	while s.learn("cross_cut"): pass
	want(s.skill_points() == 0 or s.rank("cross_cut") == 8, "points run out, or it is learnt")
	s.lay("cross_cut", 1)
	want(s.d.belt[1] == "cross_cut" and s.d.belt[0] == "shield_shove", "two on the belt change places")
	s.buff("rally", {"attack": 0.1}, 1.0, 5.0)
	var a: float = s.stats().attack
	s.pass_time(6.0)
	want(a > s.stats().attack and s.buffs.is_empty(), "a shout wears off")

func wearing() -> void:
	var s := RpgSheet.new()
	var bow := RpgRules.roll_piece(D, s.r, {"level": 1, "cls": "strider", "slot": "weapon"})
	var late := RpgRules.roll_piece(D, s.r, {"level": 20, "cls": "warden", "slot": "body"})
	var mail := RpgRules.roll_piece(D, s.r, {"level": 1, "cls": "warden", "slot": "body", "rarity": "epic"})
	s.d.bag = [bow, late, mail]
	want(s.unfit(bow) != "" and s.unfit(late) == "at level 20" and not s.wear(bow), "not his, not yet")
	var hp: float = s.stats().armour
	want(s.better(mail) > 0.0 and s.wear(mail) and s.stats().armour > hp and s.d.bag.size() == 2, "mail on, and it helps")
	want(s.take_off("body") and s.d.bag.size() == 3 and not s.d.gear.has("body"), "and off again")
	want(s.store(late) and s.d.house.size() == 1 and s.d.bag.size() == 2 and s.fetch(late), "to the warehouse and back")
	want(s.title(bow).contains("Bow") and s.title(late).contains("Steel"), "they have names: %s, %s" % [s.title(bow), s.title(late)])
	for i in 40: s.d.bag.append(RpgRules.roll_piece(D, s.r, {"level": 1, "cls": "warden", "slot": "body"}))
	var g: float = s.d.gold
	want(RpgLoot.take(s, {"what": "piece", "piece": RpgRules.roll_piece(D, s.r, {"level": 1, "cls": "warden", "slot": "body"})}) == "sold" and s.d.gold > g, "a full bag sells what comes on top")

func falling() -> void:
	var s := RpgSheet.new()
	s.d.gold = 1000.0
	s.gain(100.0)
	want(s.fall() == 50.0 and s.d.gold == 950.0 and s.d.xp == 100.0 and s.d.falls == 1, "a fall costs a twentieth of the gold and nothing else")

func loot() -> void:
	var s := RpgSheet.new("warden", 9)
	s.gain(20000.0)
	var n := {}
	var rare := {}
	var dry := 0
	var worst := 0
	var KILLS := 20000
	for i in KILLS:
		dry += 1
		for l: Dictionary in RpgLoot.fall(s, beast("twig_goblin")):
			n[l.what] = n.get(l.what, 0) + (l.n if l.what == "gold" else 1.0)
			if l.what == "piece":
				rare[l.piece.rarity] = rare.get(l.piece.rarity, 0) + 1
				worst = maxi(worst, dry)
				dry = 0
	near(n.piece / KILLS, 0.074, "pieces a beast (0.055, and the sure one after 28)", 0.009)
	near(n.stone / KILLS, 0.04, "stones", 0.006)
	near(n.gold / KILLS, D.levels.levels[9].gold_kill * D.beasts.ways.thrower.gold, "gold", 0.4)
	want(worst <= 28, "never more than 28 with nothing: %d" % worst)
	want(float(rare.epic + rare.rare) / n.piece > 0.09 and float(rare.epic + rare.rare) / n.piece < 0.2, "rare and epic: %.3f of the pieces" % (float(rare.epic + rare.rare) / n.piece))
	var b := RpgLoot.fall(s, beast("grubsnout", "boss")).filter(func(l: Dictionary) -> bool: return l.what == "piece")
	want(b.size() == 2 and b.all(func(l: Dictionary) -> bool: return l.piece.rarity in ["rare", "epic"]) and s.unfit(b[0].piece).find("not for") < 0, "a boss leaves two good ones, the first for his class")

func stalls() -> void:
	var s := RpgSheet.new()
	s.d.zone = "brackenford"
	s.d.gold = 1e6
	var a := RpgTrade.stall(s, "smith")
	want(a.size() == 6 and str(a) == str(RpgTrade.stall(s, "smith")), "six pieces, the same as long as he looks")
	want(a.all(func(q: Dictionary) -> bool: return q.piece.slot in ["weapon", "off"] and s.unfit(q.piece).find("not for") < 0), "a smith sells what his class can hold")
	want(RpgTrade.buy(s, "smith", 0) == "" and RpgTrade.stall(s, "smith")[0] == null and RpgTrade.buy(s, "smith", 0) == "sold", "bought once")
	var g: float = s.d.gold
	var p: Dictionary = s.d.bag[0]
	var got := RpgTrade.sell(s, p)
	want(got > 0.0 and got < RpgTrade.price(s, p) * 0.2 and RpgTrade.buy_back(s, 0) == "" and s.d.gold == g, "sold for a tenth, bought back for the same")
	s.d.played += 1000.0
	want(str(a) != str(RpgTrade.stall(s, "smith")), "new ones after a quarter of an hour")
	want(RpgTrade.stall(s, "jeweller").any(func(q: Dictionary) -> bool: return q.has("gem")), "the jeweller has gems")
	want(RpgTrade.buy_flask(s, "health", 99) == "" and s.d.flasks.health == 40 and RpgTrade.buy_flask(s, "health") != "", "forty flasks at most")
	s.d.gold = 0.0
	want(RpgTrade.buy(s, "tailor", 1).contains("short") and RpgTrade.buy_flask(s, "mana").contains("short"), "nothing for nothing")
	s.d.bag = []
	for q in ["common", "epic"]: s.d.bag.append(RpgRules.roll_piece(D, s.r, {"level": 1, "cls": "strider", "slot": "weapon", "rarity": q}))
	want(RpgTrade.junk(s).size() == 1, "a plain bow is junk to him, a fine one he is asked about")
	want(RpgTrade.wish(s, D.shops.wishes[0]) == "at level 5", "a wish has its level")

func forge() -> void:
	var s := RpgSheet.new("warden", 3)
	var p: Dictionary = s.d.gear.weapon
	want(RpgTrade.forge(s, p).why.contains("stones"), "no stones, no forging")
	s.d.stones = 400
	s.d.gold = 1e6
	var a: float = s.stats().attack
	var least := 0
	var tries := 0
	while p.plus < 10 and tries < 200:
		tries += 1
		var f := RpgTrade.forge(s, p, p.plus >= 3 and tries % 4 == 0)
		want(not f.has("why") and p.plus >= least, "never worse by a try (%s)" % f)
		least = p.plus
	want(p.plus == 10 and s.stats().attack > a * 1.4 and RpgTrade.forge(s, p).has("why"), "+10 after %d tries, %.2f times the damage" % [tries, s.stats().attack / a])
	var fine := RpgRules.roll_piece(D, s.r, {"level": 5, "cls": "warden", "rarity": "rare"})
	s.d.bag = [fine]
	var had: int = s.d.stones
	want(RpgTrade.melt(s, fine) == 3 and s.d.stones == had + 3 and s.d.bag.is_empty(), "a rare one melts into three stones")

func gems() -> void:
	var s := RpgSheet.new()
	s.d.gold = 1e5
	s.add_gem("gem_attack", 0, 4)
	want(RpgTrade.set_gem(s, s.d.gear.weapon, "gem_attack", 0) == "it has no socket", "a common piece has none")
	var p := RpgRules.roll_piece(D, s.r, {"level": 1, "cls": "warden", "slot": "weapon", "rarity": "epic"})
	s.d.gear.weapon = p
	s.changed()
	var a: float = s.stats().attack
	want(RpgTrade.set_gem(s, p, "gem_attack", 0) == "" and s.stats().attack > a and s.d.gems.gem_attack[0] == 3, "a red stone set")
	want(RpgTrade.mix(s, "gem_attack", 0) in [1, 2] and s.d.gems.gem_attack[0] == 0 and s.d.gems.gem_attack[1] >= 1, "three make one better")
	RpgTrade.set_gem(s, p, "gem_attack", 1)
	s.add_gem("gem_hp", 2)
	want(p.gems.size() == 2 and RpgTrade.set_gem(s, p, "gem_hp", 2) == "" and p.gems.size() == 2 and s.d.gems.gem_attack[0] == 1 and p.gem.has("hp"), "a third takes the place of the first, which comes back")

func quests() -> void:
	var s := RpgSheet.new()
	want(RpgQuests.of_town(D, "brackenford").size() >= 8 and RpgQuests.of_zone(D, "millfield").size() == 4, "Brackenford's board has %d" % RpgQuests.of_town(D, "brackenford").size())
	var told := {}
	for t: Dictionary in D.zones.zones: if t.kind == "town": for q: Dictionary in RpgQuests.of_town(D, t.id): told[q.id] = true
	want(told.size() == D.zones.quests.size(), "every quest hangs on some board: %d of %d" % [told.size(), D.zones.quests.size()])
	for i in 4: RpgQuests.felled(s, "bristle_piglet")
	want(RpgQuests.state(s, "q_bristle_piglet") == "new" and RpgQuests.at(s, "q_bristle_piglet").n == 4, "counted before it is asked for")
	RpgQuests.accept(s, "q_bristle_piglet")
	var o := []
	for i in 5: o = RpgQuests.felled(s, "bristle_piglet")
	want(o.any(func(q: Dictionary) -> bool: return q.id == "q_bristle_piglet" and q.ready) and RpgQuests.state(s, "q_bristle_piglet") == "ready", "nine piglets")
	want(RpgQuests.tell(s, "q_puffcap").is_empty(), "nothing for what is not done")
	var g: float = s.d.gold
	var got := RpgQuests.tell(s, "q_bristle_piglet")
	want(got.xp > 0 and s.d.gold == g + got.gold and s.d.bag.size() == 1 and RpgQuests.state(s, "q_bristle_piglet") == "done" and RpgQuests.tell(s, "q_bristle_piglet").is_empty(), "told once: %s" % got)
	RpgQuests.felled(s, "grubsnout")
	var c := RpgQuests.choice(s, "q_grubsnout")
	want(c.size() == 2 and str(c) == str(RpgQuests.choice(s, "q_grubsnout")) and s.title(c[0]) == "Grubsnout's Tusk" and str(c[0]) != str(c[1]), "two tusks to choose from")
	got = RpgQuests.tell(s, "q_grubsnout", 1)
	want(got.got[0].piece.named == "grubsnouts_tusk" and str(got.got[0].piece) == str(c[1]) and got.got[0].piece.kind == "sword", "he gets the one he chose, a sword for a warden")

func small_ones() -> void:
	var s := RpgSheet.new()
	s.gain(6000.0)
	var l := RpgQuests.small(s, 3)
	want(l.size() == 3 and str(l) == str(RpgQuests.small(s, 3)), "three small ones a day")
	for i in l[0].count: RpgQuests.felled(s, l[0].of, 3)
	want(RpgQuests.tell_small(s, 1, 3).is_empty() and RpgQuests.tell_small(s, 0, 3).gold > 0 and RpgQuests.tell_small(s, 0, 3).is_empty(), "paid once")
	want(str(RpgQuests.small(s, 4).map(func(q: Dictionary) -> String: return q.of)) != "" and s.d.small.done == [false, false, false], "new ones the day after")

func layouts() -> void:
	for z: Dictionary in D.zones.zones:
		for seed_ in 4:
			var o := RpgZones.lay(D, z.id, seed_)
			want(o.doors.size() == z.road.size(), z.id + " has a door for every road")
			if z.kind == "town": continue
			want(str(o) == str(RpgZones.lay(D, z.id, seed_)), "the same seed, the same " + z.id)
			var bosses: Array = o.camps.filter(func(c: Dictionary) -> bool: return c.boss)
			want(bosses.size() == 1 and bosses[0].at.y < 0.0, "%s: one boss, far in" % z.id)
			want(o.camps.size() - 1 >= int(z.camps) * 0.8, "%s: %d of %d camps found room" % [z.id, o.camps.size() - 1, z.camps])
			var kinds := {}
			for a: Dictionary in o.camps:
				kinds[a.kind] = true
				want(absf(a.at.x) < z.size[0] * 0.5 and absf(a.at.y) < z.size[1] * 0.5, z.id + ": a camp outside")
				for b: Dictionary in o.camps: want(is_same(a, b) or a.at.distance_to(b.at) >= D.zones.rules.camp_apart - 0.01, "%s: two camps %.0f m apart" % [z.id, a.at.distance_to(b.at)])
				for q: String in o.doors: want(a.at.distance_to(o.doors[q]) >= RpgZones.DOOR, z.id + ": a camp in the doorway")
			want(kinds.size() == D.beasts.beasts.filter(func(b: Dictionary) -> bool: return b.zone == z.id).size(), "%s, seed %d: every kind lives there (%d)" % [z.id, seed_, kinds.size()])

func comes_back() -> void:
	var s := RpgSheet.new()
	var f := RpgField.new("millfield", s, 2)
	var all := f.back(Vector2(0, 130), Callable(), true)
	want(all.size() == f.places.size() - 1, "all stand at first but the rare one: %d of %d" % [all.size(), f.places.size()])
	var herd := f.places.filter(func(p: Dictionary) -> bool: return p.camp == 3)
	for p: Dictionary in herd: f.fell(p)
	s.pass_time(11.0)
	want(f.back(Vector2(999, 0)).is_empty(), "not before its time")
	s.pass_time(2.0)
	want(f.back(herd[0].at + Vector2(20, 0)).is_empty(), "nor within 30 m of him")
	want(f.back(herd[0].at + Vector2(60, 0), func(_at: Vector2) -> bool: return true).is_empty(), "nor in his sight")
	want(f.back(herd[0].at + Vector2(60, 0), func(_at: Vector2) -> bool: return false).size() == herd.size(), "but then the whole camp")
	var boss: Dictionary = f.places[0]
	f.fell(boss)
	s.pass_time(600.0)
	want(not f.back(Vector2(999, 999)).any(func(p: Dictionary) -> bool: return p.rank == "boss"), "a boss takes his time")
	var again := RpgField.new("millfield", s, 2)
	want(not again.back(Vector2(999, 999), Callable(), true).any(func(p: Dictionary) -> bool: return p.rank == "boss"), "also for one who goes out and in again")
	s.pass_time(301.0)
	want(again.back(Vector2(999, 999)).any(func(p: Dictionary) -> bool: return p.rank == "boss"), "a quarter of an hour, and he is back")

## An evening in a field: he goes from camp to camp and fells all he meets. There must always be somebody to fight.
func evening() -> void:
	for zone: String in ["millfield", "reed_fen", "last_stair"]:
		var s := RpgSheet.new("warden", 4)
		var f := RpgField.new(zone, s, 1)
		var at: Vector2 = f.lay.start
		f.back(at, Callable(), true)
		var ranks := {}
		var felled := 0
		var waits := 0.0
		while s.d.played < 3600.0:
			var up := f.places.filter(func(p: Dictionary) -> bool: return p.up and p.rank != "boss")
			if up.is_empty():
				waits += 1.0
				s.pass_time(1.0)
				f.back(at)
				continue
			up.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.at.distance_squared_to(at) < b.at.distance_squared_to(at))
			s.pass_time(up[0].at.distance_to(at) / 5.5 + 5.0)
			at = up[0].at
			ranks[up[0].rank] = ranks.get(up[0].rank, 0) + 1
			f.fell(up[0])
			felled += 1
			f.back(at)
		want(waits < 60.0, "%s: he stood waiting %d s of an hour" % [zone, waits])
		want(ranks.get("champion", 0) > 0 and (ranks.has("rare") or f.places[-1].up), "%s: %d felled in an hour, %s" % [zone, felled, ranks])
		print("   %s: %d felled in an hour, %s, %d s with nobody" % [zone, felled, ranks, waits])
