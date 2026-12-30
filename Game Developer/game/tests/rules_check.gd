extends SceneTree
## The rules tried without the game: the tables hold together, giving, wearing, a full bag, levels, classes, saving, learning, talents, every thing makes without fault, every text has its numbers.
##   sh tools/rules.sh            or: godot --headless --path game --script res://tests/rules_check.gd
## A line with !! is a fault; the last line says how many; it ends with 1 if there is one.

var faults := 0
var tried := 0
func want(ok: bool, what: String) -> bool:
	tried += 1
	if not ok:
		faults += 1
		print("!! ", what)
	return ok

func _init() -> void:
	_tables()
	_items()
	_words()
	_bag()
	_wear()
	_learn()
	_talents()
	_growing()
	_loot()
	_save()
	print("RULES: %d tried, %d faults" % [tried, faults])
	quit(1 if faults else 0)

func _tables() -> void:
	var M := Data.table("mobs")
	var B := Data.table("bosses")
	var T := Data.table("trinkets")
	want(M.size() == 47 + 8 + 1, "47 mobs and 8 rare ones (%d)" % (M.size() - 1))
	want(B.size() == 20, "19 bosses (%d)" % (B.size() - 1))
	want(T.size() == 29, "28 trinkets (%d)" % (T.size() - 1))
	var plays := 0
	for t: String in T: if T[t] is Dictionary and T[t].get("plays", false): plays += 1
	want(plays >= 14, "at least 14 trinkets change how one plays (%d)" % plays)
	for b: String in B: if B[b] is Dictionary: want(T.has(B[b].trinket) and T[B[b].trinket]["from"] == b, "%s has its trinket" % b)
	for t: String in T:
		if not T[t] is Dictionary: continue
		var f: String = T[t]["from"]
		want(f in ["quest", "chance"] or B.has(f) or M.has(f), "%s comes from somewhere: %s" % [t, f])
	for a: Dictionary in Data.table("zones").areas:
		if a.has("boss"): want(B.has(a.boss) and int(B[a.boss].level) == int(a.level) and B[a.boss].lair == a.id, "%s stands in its lair at its level" % a.boss)
		for m: Dictionary in a.get("mobs", []): want(M.has(m.id), "%s of %s is a mob" % [m.id, a.id])
		if a.has("rare"): want(M.has(a.rare.id) and int(M[a.rare.id].level) == int(a.rare.level) and M[a.rare.id].name == a.rare.name, "the rare one %s" % a.rare.id)
	var races := {}
	for g: String in Data.table("goods"): if Data.table("goods")[g] is Dictionary: races[Data.table("goods")[g].get("loot", "")] = true
	for m: String in M:
		if M[m] is Dictionary: for k: String in ["name", "race", "way", "hp", "dmg", "swing", "reach", "run", "see", "r", "tall", "scale", "loot", "pack"]: want(M[m].has(k), "%s has %s" % [m, k])
		if M[m] is Dictionary: want(races.has(M[m].loot), "%s leaves junk of its kind" % m)
	var A := Data.table("abilities")
	for a: String in A:
		if not A[a] is Dictionary: continue
		var last := 0
		for r: Dictionary in A[a].ranks:
			want(int(r.level) > last, "%s: ranks rise" % a)
			last = int(r.level)
	for t: String in Talents.rows():
		var q: Dictionary = Talents.rows()[t]
		want(q.each.size() == int(q.max), "%s has a number for each point" % t)
		if q.has("gives"): want(A.has(q.gives) and A[q.gives].get("talent", "") == t, "%s gives its skill" % t)
		for m: Dictionary in q.get("mods", []):
			for to: String in (m.to if m.to is Array else [m.to]): want(to in ["all", "great", "swing"] or to.begins_with("school:") or A.has(to), "%s changes something there is: %s" % [t, to])
	for l in range(2, 60): want(Rules.xp_to(l) > Rules.xp_to(l - 1), "level %d asks more than the one before" % l)

func _items() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	var names := {}
	Sheet.make("Test", "warrior", {})
	for id in Items.ids():
		for r: String in Items.RARITY:
			var i := Items.make(id, r, dice)
			if not want(i.id == id and i.name != "" and i.name != id and not i.name.contains("{"), "%s has a name" % id): continue
			for k: String in ["id", "kind", "slot", "tier", "level", "rarity", "element", "name", "icon", "model", "cls", "stats", "worth", "seed", "text", "bound"]: want(i.has(k), "%s has %s" % [id, k])
			if r == "common" and i.slot in ["weapon", "offhand"]:
				want(not names.has(i.name), "two things are called %s" % i.name)
				names[i.name] = true
			var c := Items.card(i)
			for l: Dictionary in c.lines: want(not (l.l + l.r).contains("{"), "a hole in the card of %s: %s" % [id, l.l])
			want(not c.text.contains("{"), "a hole in the words of %s: %s" % [id, c.text])
			want(str(Items.whole(Items.thin(i))) == str(i), "%s (%s) comes out of a save as it went in" % [id, r])
			if i.slot == "" or i.slot == "trinket": break
	# better colours are better, higher tiers are better, an epic is about a common of the next but one
	for id: String in ["sword_%02d", "warrior_chest_%02d", "staff_%02d", "magician_hands_%02d", "shield_%02d", "orb_%02d"]:
		for t in 13:
			for r in 4: want(Items.score(Items.make(id % t, Items.RARITY[r + 1])) > Items.score(Items.make(id % t, Items.RARITY[r])), "%s: %s beats %s" % [id % t, Items.RARITY[r + 1], Items.RARITY[r]])
			if t < 12: want(Items.score(Items.make(id % (t + 1))) > Items.score(Items.make(id % t)) * 1.15, "%s: the next tier is a leap" % (id % t))
			if t < 11 and t > 0:
				var q := Items.score(Items.make(id % t, "epic")) / Items.score(Items.make(id % (t + 2)))
				want(q > 0.75 and q < 1.25, "%s: an epic is about a common two tiers on (%.2f)" % [id % t, q])
	print("  things: %d, weapons with names of their own: %d" % [Items.ids().size(), names.size()])

func _words() -> void:
	var trees := {"warrior": ["warlord", "berserker", "guardian"], "magician": ["pyromancer", "cryomancer", "stormweaver"]}
	for c: String in trees:
		Sheet.make("Test", c, {})
		Sheet.set_level(60)
		Sheet.outfit(60, "rare")
		for a in Rules.abilities(c):
			for r in Rules.ability(a).ranks.size():
				var w := Rules.words(a, r + 1)
				want(w != "" and not w.contains("{") and not w.contains("nan"), "a hole in %s %d: %s" % [a, r + 1, w])
				var n := Rules.numbers(a, r + 1)
				for k: String in ["cost", "power", "cast", "cd", "range", "min", "max", "school", "crit", "crit_mult"]: want(n.has(k), "%s has %s" % [a, k])
				if r > 0: want(n.max >= Rules.numbers(a, r).max, "%s: rank %d is no weaker" % [a, r + 1])
		for t: Dictionary in Talents.trees(c):
			for q: Dictionary in t.talents:
				for p in int(q.max):
					var w := Talents.words(q.id, p + 1)
					want(w != "" and not w.contains("{"), "a hole in the talent %s: %s" % [q.id, w])
	for m: String in Data.table("mobs"):
		if m.begins_with("_"): continue
		var q := Rules.mob(m, 30)
		want(q.hp > 0.0 and q.dmg > 0.0 and q.xp > 0, "%s has numbers" % m)

func _bag() -> void:
	Sheet.make("Test", "warrior", {})
	var had := Sheet.bag_free()
	want(Sheet.give(Items.make("junk_slime_1"), 25), "25 jellies go in")
	want(Sheet.count("junk_slime_1") == 25 and Sheet.bag_free() == had - 2, "and lie in two places")
	want(Sheet.take("junk_slime_1", 21) and Sheet.count("junk_slime_1") == 4 and Sheet.bag_free() == had - 1, "21 go out again")
	want(not Sheet.take("junk_slime_1", 5) and Sheet.count("junk_slime_1") == 4, "more than he has are not taken")
	var c := Sheet.coins
	want(Sheet.sell_junk() > 0 and Sheet.coins > c and Sheet.count("junk_slime_1") == 0, "junk is sold")
	while Sheet.bag_free() > 0: Sheet.give(Items.make("sword_01"))
	want(not Sheet.give(Items.make("axe_01")), "a full bag takes nothing more")
	want(Sheet.count("axe_01") == 0, "not even half")
	want(Sheet.give(Items.make("food_1"), 3), "but bread on bread")
	want(Sheet.unwear("chest") == "Your bag is full" and Sheet.gear.has("chest"), "with a full bag nothing is taken off")
	Sheet.coins = 0
	want(Sheet.buy(Items.make("food_1")) == "Not enough coins", "who has nothing buys nothing")

func _wear() -> void:
	Sheet.make("Test", "warrior", {})
	want(Sheet.gear.has("weapon") and Sheet.gear.has("offhand") and Sheet.stats().hp > 100.0, "a warrior begins dressed (%.0f health)" % Sheet.stats().hp)
	Sheet.give(Items.make("greatsword_00"))
	var p := _place("greatsword_00")
	want(Sheet.wear(p) == "" and not Sheet.gear.has("offhand") and Sheet.count("shield_00") == 1 and Sheet.count("sword_00") == 1, "two hands lay the shield into the bag")
	want(Sheet.wear(_place("shield_00")) == "" and not Sheet.gear.has("weapon") and Sheet.count("greatsword_00") == 1, "and the shield the greatsword")
	want(Sheet.wear(_place("sword_00")) == "" and Sheet.gear.weapon.id == "sword_00", "sword and shield again")
	Sheet.give(Items.make("sword_04"))
	want(Sheet.wear(_place("sword_04")) == "Needs level 20", "level 20 is asked")
	Sheet.set_level(20)
	var before: float = Sheet.stats().power
	want(Sheet.wear(_place("sword_04")) == "" and Sheet.stats().power > before * 1.5, "at 20 it is a leap (%.1f, %.1f)" % [before, Sheet.stats().power])
	Sheet.give(Items.make("staff_01"))
	want(Sheet.wear(_place("staff_01")) == "Only a magician can use that", "no staff for a warrior")
	for t: String in ["trk_gloop_crown", "trk_bristle_tusk", "trk_horseshoe"]:
		Sheet.give(Items.make(t))
		want(Sheet.wear(_place(t)) == "", "%s is worn" % t)
	want(Sheet.gear.trinket1.id == "trk_horseshoe" and Sheet.gear.trinket2.id == "trk_bristle_tusk", "a third trinket takes the first one's place")
	want(Rules.numbers("w_charge").uses == 2, "with the Tusk he charges twice")
	want(Rules.hook("horseshoe").get("run", 0) == 35 and Rules.hook("gloop_guard").is_empty(), "hooks are those of what he wears")
	want(Sheet.unwear("weapon") == "" and not Sheet.gear.has("weapon") and Sheet.stats().power > 0.0, "bare hands are allowed")

func _place(id: String) -> int:
	for i in Sheet.BAG: if not Sheet.bag[i].is_empty() and Sheet.bag[i].item.id == id: return i
	return -1

func _learn() -> void:
	Sheet.make("Test", "warrior", {})
	Sheet.coins = 0
	want(Sheet.known == {"w_attack": 1, "w_crushing_blow": 1}, "he knows two things")
	want(Sheet.learn("w_war_cry", 1) == "Needs level 2", "a level is asked")
	Sheet.set_level(10)
	want(Sheet.learn("w_war_cry", 1) == "Not enough coins", "coins are asked")
	Sheet.gain_coins(100000)
	want(Sheet.learn("w_war_cry", 1) == "" and Sheet.known.w_war_cry == 1 and "w_war_cry" in Sheet.bar and Sheet.coins < 100000, "learnt, paid, on the bar")
	want(Sheet.learn("m_fireball", 1) != "" and Sheet.learn("w_crushing_blow", 3) != "" and Sheet.learn("w_shield_slam", 1) != "", "not another class's, not a rank too far, not a talent's")
	want(Sheet.can_learn(8).all(func(q: Dictionary) -> bool: return q.level <= 8), "a camp's trainer teaches to 8")
	var L := Sheet.can_learn(60)
	want(L.any(func(q: Dictionary) -> bool: return q.id == "w_cyclone" and q.ok) and L.any(func(q: Dictionary) -> bool: return not q.ok and q.why == "Needs level 13"), "the city shows what comes")
	Sheet.set_level(60)
	Sheet.learn_all()
	want(Sheet.can_learn(60).is_empty(), "at 60 all is learnt")

func _talents() -> void:
	Sheet.make("Test", "warrior", {})
	want(Sheet.put_talent("fury") == "No points left", "no point at level 1")
	Sheet.set_level(60)
	want(Sheet.points_free() == 59, "59 points at 60")
	want(Sheet.put_talent("bloodscent") != "", "the second row is shut")
	want(Sheet.put_talent("kindling") != "", "no fire for a warrior")
	var crit: float = Sheet.stats().crit
	for i in 5: want(Sheet.put_talent("fury") == "", "fury %d" % i)
	want(Sheet.put_talent("fury") == "It is full", "five are all")
	want(absf(Sheet.stats().crit - crit - 5.0) < 0.01, "five points, five percent")
	want(Sheet.put_talent("bloodthirst") == "" and Sheet.take_talent("fury") != "", "what stands below holds the row above")
	want(Sheet.take_talent("bloodthirst") == "" and Sheet.take_talent("fury") == "", "from the end it goes")
	Sheet.reset_talents()
	want(Sheet.points_free() == 59, "all taken back")
	# what needs what
	for i in 3: Sheet.put_talent("deep_cuts")
	for i in 2: Sheet.put_talent("quick_study")
	Sheet.take_talent("deep_cuts")
	Sheet.put_talent("heavy_hand")
	want(Sheet.put_talent("bloodscent") == "Needs all 3 points in Deep Cuts" and Sheet.put_talent("long_stride") == "", "two of three are not enough for what needs it, the rest of the row is open")
	want(Sheet.put_talent("deep_cuts") == "" and Sheet.put_talent("bloodscent") == "", "with the third it opens")
	want(Sheet.put_talent("heavy_hand") == "" and Sheet.put_talent("heavy_hand") == "" and Sheet.take_talent("deep_cuts") == "Bloodscent needs it", "and holds it fast")
	want(Sheet.take_talent("bloodscent") == "" and Sheet.take_talent("deep_cuts") == "", "until it goes itself")
	Sheet.reset_talents()
	for tree: String in Data.table("talents"):
		if not Data.table("talents")[tree] is Dictionary: continue
		var at := {}
		var chains := 0
		for t: Dictionary in Data.table("talents")[tree].talents:
			want(not at.has(Vector2i(int(t.col), int(t.row))), "%s: two talents in one place" % t.id)
			at[Vector2i(int(t.col), int(t.row))] = t.id
		for t: Dictionary in Data.table("talents")[tree].talents:
			if t.get("needs", "") == "": continue
			chains += 1
			var o: Dictionary = Talents.rows().get(t.needs, {})
			if not want(not o.is_empty() and o.tree == tree and int(o.row) <= int(t.row) and o.id != t.id, "%s needs %s, which is not there" % [t.id, t.needs]): continue
			var p := Vector2i(int(o.col), int(o.row))
			var to := Vector2i(int(t.col), int(t.row))
			while p != to:      # as the board draws it: along the row, then down
				p += Vector2i(signi(to.x - p.x), 0) if p.x != to.x else Vector2i(0, 1)
				if p != to: want(not at.has(p), "the arrow from %s to %s runs through %s" % [o.id, t.id, at.get(p, "")])
		want(chains >= 3 and chains <= 5, "%s has %d chains" % [tree, chains])
	for c: String in ["warrior", "magician"]:
		for tree: String in Talents.ids(c):
			Sheet.make("Test", c, {})
			Sheet.set_level(60)
			var n := fill(tree)
			var last := ""
			for t: Dictionary in Data.table("talents")[tree].talents: if int(t.row) == 6: last = t.id
			want(Sheet.talent(last) == 1 and n <= 40, "%s can be filled to its end (%d points)" % [tree, n])
			for a in Rules.abilities(c):
				if Rules.ability(a).has("talent") and Talents.rows()[Rules.ability(a).talent].tree == tree: want(Sheet.known.get(a, 0) == Rules.ability(a).ranks.size(), "%s comes with its last rank" % a)
				want(not Rules.words(a).contains("{"), "%s: a hole in %s" % [tree, a])
			# taken back in any order, the rest stays lawful
			var dice := RandomNumberGenerator.new()
			dice.seed = 3
			var left := 400
			while not Sheet.points.is_empty() and left > 0:
				left -= 1
				var k: String = Sheet.points.keys()[dice.randi() % Sheet.points.size()]
				Sheet.take_talent(k)
				for t: String in Sheet.points: if Talents.spent(tree, int(Talents.rows()[t].row)) < Talents.asks(int(Talents.rows()[t].row)) or not Talents.holds(t): want(false, "%s hangs in the air" % t)
			want(Sheet.points.is_empty() and not Sheet.known.keys().any(func(a: String) -> bool: return Rules.ability(a).has("talent")), "%s: all came back, its skills went" % tree)

## Every talent of a tree, from the top.
static func fill(tree: String) -> int:
	var n := 0
	for t: Dictionary in Data.table("talents")[tree].talents:
		while Sheet.put_talent(t.id) == "": n += 1
	return n

func _growing() -> void:
	Sheet.make("Test", "magician", {})
	var up := [0]
	var f := func(_l: int) -> void: up[0] += 1
	Bus.it.level_up.connect(f)
	Sheet.gain_xp(Rules.xp_to(1) + Rules.xp_to(2) + 3)
	want(Sheet.level == 3 and Sheet.xp == 3 and up[0] == 2, "two levels at once (%d, %d)" % [Sheet.level, Sheet.xp])
	var u := Unit.new()
	u.id = "meadow_wolf"
	u.level = 3
	Bus.it.felled.emit(u, null)
	want(Sheet.xp > 3, "a fallen wolf teaches")
	u.level = 40
	u.id = "dummy"
	var x := Sheet.xp
	Bus.it.felled.emit(u, null)
	want(Sheet.xp == x, "a straw man does not")
	Sheet.set_level(60)
	Sheet.gain_xp(99999999)
	want(Sheet.level == 60 and Sheet.xp == 0, "60 is the end")
	Bus.it.level_up.disconnect(f)

func _loot() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 11
	Sheet.make("Test", "warrior", {})
	Sheet.set_level(20)
	# he still wears what a tier behind him made: the weapon first, then the rest, and nothing of it twice
	want(Loot.lags()[0] == "weapon" and Loot.lags().size() == 8, "all of it lags behind at 20 (%s)" % str(Loot.lags()))
	for i in 8:
		var old := Loot.lags()
		if old.is_empty(): break
		var before := old.size()
		for k in Loot.wait_for_new():
			for q: Dictionary in Loot.roll("mountain_troll", 20, "", dice).items: if q.has("tier"): Sheet.give(q)
			if Loot.lags().size() < before: break
		want(Loot.lags().size() < before, "after %d without there is one that takes an old one's place" % Loot.wait_for_new())
		if i == 0: want("weapon" not in Loot.lags(), "the weapon first")
	var low := 0
	Sheet.outfit(10, "common")
	Sheet.bag = Sheet.bag.map(func(_q: Variant) -> Dictionary: return {})
	Sheet.promise = {}
	for i in 60: for q: Dictionary in Loot.roll("green_slime", 5, "", dice).items: if q.slot not in ["", "trinket"]: low += 1
	want(low < 14, "but not from those far under him (%d in 60)" % low)
	Sheet.outfit(20, "uncommon", false)
	want(Loot.lags().is_empty(), "nothing lags in things of 20 (%s)" % str(Loot.lags()))
	Sheet.promise = {}
	var u := Unit.new()
	u.id = "mountain_troll"
	u.level = 20
	u.auras = [{"id": "x", "takes": 0.5, "stacks": 1}]
	var plain := Unit.new()
	plain.id = "mountain_troll"
	plain.level = 20
	for w: String in Items.ids():
		var the := Items.make(w)
		if the.get("slot", "") == "weapon" and str(the.name).begins_with("The "):
			var hot: String = Items.make(w, "rare", null, "flaming").name
			want(hot == "The Flaming " + str(the.name).trim_prefix("The "), "the article stays in front: %s" % hot)
	want(is_equal_approx(Rules.against(100.0, {}, null, u).amount, 1.5 * float(Rules.against(100.0, {}, null, plain).amount)), "takes as a bare number is taken as all harm")
	var ice := Unit.new()
	ice.id = "ice_elemental"
	ice.level = 43
	var cold: float = Rules.against(100.0, {"school": "frost"}, null, ice).amount
	ice.resist = Data.table("mobs").ice_elemental.resist
	want(is_equal_approx(cold, float(Rules.against(100.0, {"school": "frost"}, null, ice).amount) * (1.0 - float(ice.resist.frost))), "one that brings its resistance with it is not reckoned twice")
	var got := 0
	var his := 0
	var dry := 0
	var longest := 0
	for i in 4000:
		var piece := false
		for q: Dictionary in Loot.roll("mountain_troll", 20, "", dice).items:
			if q.slot in ["", "trinket"]: continue
			piece = true
			got += 1
			if q.cls == "warrior" and int(q.level) <= 20: his += 1
		dry = 0 if piece else dry + 1
		longest = maxi(longest, dry)
	want(got > 400 and got < 720, "a piece in about eight (%d in 4000)" % got)
	want(longest <= Loot.PROMISE, "never more than %d without (%d)" % [Loot.PROMISE, longest])
	want(float(his) / got > 0.55, "most of them for him (%.2f)" % (float(his) / got))
	for b: String in Data.table("bosses"):
		if b.begins_with("_"): continue
		Sheet.promise = {}
		var trinket := false
		for i in 2:
			var r := Loot.roll(b, int(Data.table("bosses")[b].level), "boss", dice)
			var n := 0
			for q: Dictionary in r.items:
				if q.kind == "trinket": trinket = trinket or q.id == Data.table("bosses")[b].trinket
				elif q.slot != "":
					n += 1
					want(q.rarity != "common", "%s never leaves a common piece" % b)
			want(n >= 2 and n <= 3 and r.coins > 0, "%s leaves two or three" % b)
		want(trinket, "%s leaves its trinket by the second time" % b)
	for m: String in Data.table("mobs"):
		if Data.table("mobs")[m] is Dictionary and Data.table("mobs")[m].get("rank", "") == "rare": want(Loot.roll(m, 20, "rare", dice).items.any(func(q: Dictionary) -> bool: return q.rarity in ["rare", "epic", "legendary"]), "%s leaves something rare" % m)

func _save() -> void:
	Sheet.make("Kept", "magician", {"sex": "f", "hair": 3})
	Sheet.set_level(35)
	Sheet.learn_all()
	fill("stormweaver")
	Sheet.outfit(35, "epic", false, "frozen")
	Sheet.gain_coins(1234)
	Sheet.give(Items.make("junk_slime_1"), 7)
	Sheet.promise.dry = 9
	var was := var_to_str(Sheet._give())
	var power: float = Sheet.stats().power
	Save.settings = Save.settings
	want(Save.write_to("user://rules_check.save", "test"), "it is written")
	Sheet.make("Other", "warrior", {})
	var d := Save._open("user://rules_check.save")
	want(not d.is_empty() and d.data.has("sheet"), "and can be read")
	Sheet._take(d.data.sheet)
	want(var_to_str(Sheet._give()) == was, "he is who he was")
	want(absf(Sheet.stats().power - power) < 0.01 and Sheet.gear.weapon.name.begins_with("Frozen") and Sheet.count("junk_slime_1") == 7 and Sheet.known.has("m_overload"), "with all he had")
	# a save from before the talents needed each other: only what no longer stands gives its points back
	var old: Dictionary = str_to_var(was)
	old.cls = "warrior"
	old.points = {"heavy_hand": 5, "quick_study": 1, "long_stride": 2, "bloodscent": 2}
	Sheet._take(old)
	want(str(Sheet.points) == str({"heavy_hand": 5, "quick_study": 1, "long_stride": 2}) and Sheet.points_free() == 26, "an older save keeps the talents that still stand (%s)" % str(Sheet.points))
	# every scene calls start: the hero stays, and a new game still begins with nobody
	Sheet.start()
	Sheet.start()
	want(Sheet.made and Sheet.level == 35 and Bus.it.felled.get_connections().size() == 1, "start again and again: he is who he was, and hears each fall once")
	Save.anew()
	want(not Sheet.made and Sheet.level == 1 and Sheet.points.is_empty() and Sheet.bag.size() == Sheet.BAG, "a new game begins with nobody")
	Sheet._take({})
	want(not Sheet.made and Sheet.level == 1, "a save that knows nothing of him: no hero")
	DirAccess.remove_absolute("user://rules_check.save")
