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
	_damage()
	_sums()
	_bag()
	_wear()
	_two()
	_learn()
	_talents()
	_growing()
	_loot()
	_bags()
	_scrolls()
	_craft()
	_book()
	_brews()
	_dragon()
	_shot()
	_save()
	_old_trees()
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

## He says damage, not harm (Robin, 2026-12-31): in no text of the tables, in no sentence of src/rules, on no card. Names in the code stay as they are.
func _damage() -> void:
	var harm := RegEx.create_from_string("(?i)\\bharm(s|ed|ful|ing|less)?\\b")
	for f: String in DirAccess.get_files_at("res://data"):
		if f.ends_with(".json"): _no_harm(JSON.parse_string(FileAccess.get_file_as_string("res://data/" + f)), f, harm)
	var said := RegEx.create_from_string("\"([^\"\\n]*)\"")
	for f: String in DirAccess.get_files_at("res://src/rules"):
		if not f.ends_with(".gd"): continue
		for l: String in FileAccess.get_file_as_string("res://src/rules/" + f).split("\n"):
			if l.strip_edges().begins_with("#"): continue
			for m in said.search_all(l.get_slice("      #", 0)):
				var w := m.get_string(1)
				if " " in w.strip_edges(): want(harm.search(w) == null, "%s says harm: %s" % [f, w])
	for c: String in ["warrior", "magician"]:
		Sheet.make("Test", c, {})
		Sheet.set_level(60)
		for id: String in ["greatsword_05", "sword_05", "shield_05", "staff_05", "wand_05", "orb_05", "warrior_chest_05", "magician_chest_05"]:
			for e: String in ["", "flaming", "frozen", "thundering"]:
				var i := Items.make(id, "legendary", null, e if Items._is_weapon(id) else "")
				var q := Items.card(i)
				want(harm.search(str(q)) == null, "the card of %s says harm: %s" % [id, str(q)])
				for k: String in Items._sc().kinds: want(harm.search(Items.scroll_said("scroll_%s_bold_3" % k, i)) == null, "a scroll on %s says harm" % id)

func _no_harm(v: Variant, at: String, harm: RegEx) -> void:
	if v is Dictionary:
		for k: String in v: if not k.begins_with("_"): _no_harm(v[k], at + " " + k, harm)
	elif v is Array: for q: Variant in v: _no_harm(q, at, harm)
	elif v is String and (" " in v or not at.ends_with(" what")): want(harm.search(RegEx.create_from_string("\\{\\w+\\}").sub(v, "", true)) == null, "%s says harm: %s" % [at, v])

## Every card can be reckoned after: the percents of the weapon damage on his page and what is added give the middle of what it says.
func _sums() -> void:
	var holes := RegEx.create_from_string("([\\d ]+)(?: to ([\\d ]+))?([^\\d(]*)\\(([\\d ]+) %( weapon damage| of your shield's armour)?(?: and ([\\d ]+) more)?\\)")
	var n := 0
	for c: String in ["warrior", "magician"]:
		for l: int in [5, 20, 40, 60]:
			for two: bool in [true, false]:
				Sheet.make("Test", c, {})
				Sheet.set_level(l)
				Sheet.outfit(l, "uncommon", two)
				Sheet.learn_all()
				for id: String in Rules.abilities(c): if int(Rules.ability(id).ranks[0].level) <= l: Sheet.known[id] = Sheet._rank_now(Rules.ability(id))
				var mean := Sheet.weapon_damage()
				var S := Sheet.stats()
				want(absf((float(S.weapon[0]) + float(S.weapon[1])) * 0.5 - mean) < 0.01, "his page says his weapon damage")
				if c == "warrior": want(is_equal_approx(S.weapon[0], S.dps[0]) and is_equal_approx(S.weapon[1], S.dps[1]), "a warrior's weapon damage is the blow of the weapon in his hand")
				else: want(absf(mean - S.power * 3.0) < 0.01, "hers is her power for three seconds")
				for id: String in Sheet.known:
					var w := Rules.words(id)
					if "_is}" in str(Rules.ability(id).text): want(holes.search(w) != null, "%s says its percents: %s" % [id, w])
					var from := mean
					for m in holes.search_all(w):
						var a := _int(m.get_string(1))
						var b := _int(m.get_string(2)) if m.get_string(2) else a
						if "shield's" in m.get_string(5): from = float(Sheet.gear.offhand.stats.armour if not two else Items.make("shield_%02d" % Items.tier_of(l)).stats.armour)
						var sum := from * _int(m.get_string(4)) / 100.0 + _int(m.get_string(6))
						n += 1
						want(absf(sum - (a + b) * 0.5) <= from * 0.005 + 1.6, "%s at %d: %s; reckoned %.1f of %.1f" % [id, l, m.get_string(0), sum, from])
	want(n > 200, "so many sums were tried: %d" % n)
	Sheet.make("Test", "warrior", {})
	Sheet.set_level(60)
	Sheet.outfit(60, "common", true)
	Sheet.known.w_bladestorm = 1
	Sheet.stale()
	var said_ := "%d %%" % int(Talents.rows().bladestorm.each[0])
	want("(%s weapon damage" % said_ in Rules.words("w_bladestorm"), "the talent Bladestorm says the percent of its skill: %s, %s" % [said_, Rules.words("w_bladestorm")])
static func _int(s: String) -> float: return float(s.replace(" ", ""))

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
	want(Sheet.unwear("legs") == "Your bag is full" and Sheet.gear.has("legs"), "with a full bag nothing is taken off")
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

## Two two-handed weapons (Warcrime).
func _two() -> void:
	Sheet.make("Test", "warrior", {})
	Sheet.set_level(60)
	var worn := func() -> String: return "%s %s" % [Sheet.gear.get("weapon", {}).get("id", "-"), Sheet.gear.get("offhand", {}).get("id", "-")]
	var L := ["greatsword_12", "greataxe_12", "greatmace_12", "sword_12", "shield_12"]
	Sheet.gear = {}
	for id: String in L: Sheet.give(Items.make(id, "rare", null, "flaming" if id == "greataxe_12" else ""))
	want(Sheet.wear(_place("greatsword_12")) == "" and not Sheet.two_great(), "one two-handed weapon")
	want(Sheet.wear(_place("greataxe_12"), "offhand") != "" and worn.call() == "greatsword_12 -", "a second one is refused without Warcrime: %s" % Sheet.no_second())
	var alone := Sheet.stats()
	want(alone.off == [] and Rules.element("offhand").is_empty() and Rules.numbers("w_attack").get("off", {}).is_empty(), "and nothing swings in his other hand")
	fill("berserker")
	want(Sheet.two_great() and Sheet.points_free() >= 0, "the Berserker comes to Warcrime")
	alone = Sheet.stats()
	want(Sheet.wear(_place("greataxe_12"), "offhand") == "" and worn.call() == "greatsword_12 greataxe_12" and Sheet.second().id == "greataxe_12", "with it the axe goes into the other hand: %s" % worn.call())
	var both := Sheet.stats()
	want(both.off.size() == 3 and is_equal_approx(both.off[2], Sheet.gear.offhand.speed) and both.strength > alone.strength and both.hp > alone.hp, "it swings by its own speed and brings its numbers")
	var share: float = float(Talents.rows().warcrime.each[0]) / 100.0
	want(absf((both.off[0] + both.off[1]) / (both.weapon[0] + both.weapon[1]) - share * Sheet.gear.offhand.speed / Sheet.gear.weapon.speed) < 0.03, "for %d %% of a blow" % roundi(share * 100.0))
	want(Rules.element("offhand").get("id", "") == "flaming" and Rules.element().is_empty() and Sheet.holds("axe", "offhand") and not Sheet.holds("axe"), "with its own element and kind")
	want(is_equal_approx(Rules.rage_swing(false, "offhand") * 2.0 * Sheet.stats().dps[2] / both.off[2], Rules.rage_swing(false)), "and half the rage")
	var N: Dictionary = Rules.numbers("w_attack")
	want(N.off.min > 0.0 and N.off.every > 0.0 and N.off.max > N.off.min, "the numbers of his attack have the second swing")
	var blow_: Dictionary = Rules.numbers("w_crushing_blow")
	want(Sheet.swap_hands() == "" and worn.call() == "greataxe_12 greatsword_12" and not is_equal_approx(Rules.numbers("w_crushing_blow").min, blow_.min), "they change hands, and the skills follow the main hand")
	want(Sheet.wear(_place("greatmace_12")) == "" and worn.call() == "greatmace_12 greatsword_12" and Sheet.count("greataxe_12") == 1, "a third one goes into the main hand, the second stays: %s" % worn.call())
	want(Sheet.unwear("weapon") == "" and worn.call() == "greatsword_12 -" and Sheet.count("greatmace_12") == 1, "the main hand emptied: the other one's weapon is his weapon now")
	want(Sheet.wear(_place("greatmace_12"), "offhand") == "" and Sheet.unwear("offhand") == "" and worn.call() == "greatsword_12 -", "and out of the other hand again")
	Sheet.wear(_place("greatmace_12"), "offhand")
	want(Sheet.wear(_place("sword_12")) == "" and worn.call() == "sword_12 -" and Sheet.count("greatsword_12") == 1 and Sheet.count("greatmace_12") == 1, "a sword for one hand sends both away: %s" % worn.call())
	want(Sheet.wear(_place("greatmace_12"), "offhand") == Sheet.no_second() and Sheet.no_second() != "", "beside a sword for one hand no second great one: %s" % Sheet.no_second())
	want(Sheet.wear(_place("greatsword_12")) == "" and Sheet.wear(_place("greatmace_12"), "offhand") == "" and Sheet.wear(_place("shield_12")) == "" and worn.call() == "- shield_12", "a shield sends both away: %s" % worn.call())
	Sheet.wear(_place("greatsword_12"))
	Sheet.wear(_place("greataxe_12"), "offhand")
	want(worn.call() == "greatsword_12 greataxe_12", "both again")
	# cards: against the weaker of the two
	want(Items.card(Items.make("greatmace_12", "epic")).hand == ("weapon" if Items.score(Sheet.gear.weapon) <= Items.score(Sheet.gear.offhand) else "offhand"), "a card compares with the weaker one")
	Sheet.gear.offhand = Items.make("greataxe_11", "common")
	Sheet.stale()
	var card := Items.card(Items.make("greatmace_12", "epic"))
	want(card.hand == "offhand" and card.with == Items.title(Sheet.gear.offhand), "the weaker one is in the other hand")
	var bag_: Array = Sheet.bag.duplicate()
	Sheet.bag.fill({})      # what lies in his bag he does not lack
	want(Loot.lags().has("offhand") and not Loot.lags().has("weapon"), "loot knows that he lacks the second one: %s" % str(Loot.lags()))
	Sheet.gear.offhand = Items.make("greataxe_12", "rare", null, "flaming")
	Sheet.stale()
	want(not Loot.lags().has("offhand"), "and that he lacks it no more")
	for i in bag_.size(): Sheet.bag[i] = bag_[i]
	# a scroll on the second one
	Sheet.give(Items.make("scroll_might_sure_6"))
	var blow2: float = Sheet.stats().off[0]
	want(Sheet.scroll(_place("scroll_might_sure_6"), {"gear": "offhand"}).get("took", false) and Sheet.stats().off[0] > blow2, "a scroll laid on the second one counts")
	# saved and opened again
	var was := var_to_str(Sheet._give())
	Sheet.make("Other", "magician", {})
	Sheet._take(str_to_var(was))
	want(var_to_str(Sheet._give()) == was and worn.call() == "greatsword_12 greataxe_12" and Sheet.stats().off.size() == 3 and Sheet.news.is_empty(), "a save keeps both in his hands")
	# the talent gone, the bag full: it stays, does nothing, is told once, and goes as soon as there is room
	for i in Sheet.bag.size(): if Sheet.bag[i].is_empty(): Sheet.bag[i] = {"item": Items.make("sword_01"), "n": 1}
	Sheet.reset_talents()
	want(worn.call() == "greatsword_12 greataxe_12" and Sheet.second().is_empty() and Sheet.stats().off == [] and Sheet.news.size() == 1, "talent gone, bag full: it stays and does nothing (%s)" % str(Sheet.news))
	want(Sheet.stats().strength < both.strength and Rules.element("offhand").is_empty() and not Sheet.holds("axe", "offhand"), "nothing at all")
	Sheet.stale()
	want(Sheet.news.size() == 1, "told once")
	was = var_to_str(Sheet._give())
	Sheet._take(str_to_var(was))
	want(worn.call() == "greatsword_12 greataxe_12" and Sheet.stats().off == [] and Sheet.count("greataxe_12") == 0, "nor is it lost through a save")
	Sheet.sell(_place("sword_01"))
	want(worn.call() == "greatsword_12 -" and Sheet.count("greataxe_12") == 1, "with room again it goes into the bag: %s, %d" % [worn.call(), Sheet.count("greataxe_12")])
	fill("berserker")
	want(Sheet.wear(_place("greataxe_12"), "offhand") == "" and worn.call() == "greatsword_12 greataxe_12", "and with Warcrime back into his hand")
	Sheet.sell(_place("sword_01"))
	Sheet.reset_talents()
	want(worn.call() == "greatsword_12 -" and Sheet.count("greataxe_12") == 1, "with room it goes at once")
	# a magician never
	Sheet.make("Test", "magician", {})
	want(not Sheet.two_great() and Sheet.no_second() != "", "one staff is enough for her")

## A save from before round 3 (2026-12-31), each tree full as it was then: what no longer stands comes back free, told once, and nothing else is touched.
const OLD_TREES := {
	"warlord": {"heavy_hand": 5, "deep_cuts": 3, "quick_study": 2, "bloodscent": 3, "long_stride": 2, "tactician": 3, "rolling_blows": 3, "opened_guard": 2, "mortal_wound": 1, "weapon_lore": 5, "ruin": 3, "merciless": 2, "gorestorm": 2, "executioner": 3, "red_harvest": 1},
	"berserker": {"fury": 5, "quick_hands": 3, "thick_blood": 2, "bloodthirst": 3, "battle_trance": 3, "wild_swings": 2, "frenzy": 5, "whirl": 2, "blood_frenzy": 1, "pain_is_fuel": 3, "rampage": 3, "unstoppable": 2, "steel_tempest": 3, "savage": 2, "endless_rage": 1},
	"guardian": {"toughness": 5, "shield_mastery": 3, "taunting_blows": 2, "thorns": 3, "steady": 3, "firm_grip": 2, "shield_slam": 1, "vitality": 5, "reprisal": 3, "living_wall": 2, "aftershock": 3, "second_skin": 2, "bulwark": 3, "colossus": 2, "aegis": 1},
	"pyromancer": {"kindling": 5, "slow_burn": 3, "quick_spark": 2, "scorched_earth": 3, "ember_heart": 3, "singe": 2, "cinderstorm": 2, "pyre": 5, "combustion": 1, "hot_streak": 3, "backdraft": 3, "flameskin": 2, "conflagration": 3, "sunfire": 2, "heart_of_the_phoenix": 1},
	"cryomancer": {"deep_cold": 5, "bitter_wind": 3, "thin_ice": 2, "shatter": 3, "hoarfrost": 3, "cold_blood": 2, "ice_barrier": 3, "icicles": 3, "ice_lance": 1, "permafrost": 2, "winters_reach": 2, "frozen_heart": 3, "avalanche": 3, "orbiter": 2, "absolute_zero": 1},
	"stormweaver": {"charged_air": 5, "static_field": 3, "quicksilver": 2, "arc": 3, "conductor": 3, "grounded": 2, "surge": 5, "flashover": 2, "overload": 1, "high_voltage": 3, "storm_cell": 3, "live_wire": 2, "thunderhead": 3, "superconductor": 2, "eye_of_the_storm": 1},
}
func _old_trees() -> void:
	for tr: String in OLD_TREES:
		var cls: String = Data.table("talents")[tr].cls
		Sheet.make("Old", cls, {})
		Sheet.set_level(60)
		Sheet.outfit(60, "rare")
		Sheet.learn_all()
		Sheet.give(Items.make("junk_slime_1"), 7)
		var d := Sheet._give()
		d.points = OLD_TREES[tr].duplicate()
		for id: String in Rules.abilities(cls): if Rules.ability(id).has("talent") and Rules.ability(id).talent in d.points: d.known[id] = 1
		Sheet._take(d)
		var had := 0
		for t: String in d.points: had += int(d.points[t])
		var has := 0
		for t: String in Sheet.points:
			has += int(Sheet.points[t])
			want(Talents.holds(t) and Sheet.points[t] == d.points[t], "%s: %s stands" % [tr, t])
		want(had - has <= 5 and Sheet.points_free() == 59 - has, "%s: %d of %d came back free" % [tr, had - has, had])
		want(Sheet.news.size() == (1 if had > has else 0), "%s: told once: %s" % [tr, str(Sheet.news)])
		want(Sheet.count("junk_slime_1") == 7 and Sheet.gear.size() >= 7, "%s: his things are whole" % tr)
		want(not Sheet.points.has("red_harvest") and not Sheet.points.has("endless_rage"), "%s: what is no more is gone" % tr)
		for id: String in Sheet.known: want(not Rules.ability(id).has("talent") or Sheet.talent(Rules.ability(id).talent) > 0, "%s: %s belongs to a talent he has" % [tr, id])
		var was := var_to_str(Sheet._give())
		Sheet._take(str_to_var(was))
		want(Sheet.news.is_empty() and var_to_str(Sheet._give()) == was, "%s: not told again" % tr)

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
			want(Sheet.talent(last) == 1 and n <= 45, "%s can be filled to its end (%d points)" % [tree, n])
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
		if i == 1: want("weapon" not in Loot.lags(), "the weapon among the first two")
	var low := 0
	Sheet.outfit(10, "common")
	Sheet.bag = Sheet.bag.map(func(_q: Variant) -> Dictionary: return {})
	Sheet.promise = {}
	for i in 60: for q: Dictionary in Loot.roll("green_slime", 5, "", dice).items: if q.slot not in ["", "trinket"]: low += 1
	want(low < 17, "but not from those far under him (%d in 60)" % low)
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
	want(got > 400 and got < 720 * maxf(1.0, float(Data.table("curves").falls)), "a piece in about eight (%d in 4000)" % got)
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

## A magician's own attack (Robin, 2026-12-31): the wand quick and light, the staff slow and heavy, both far below her spells.
func _shot() -> void:
	for l: int in [5, 20, 40, 60]:
		Sheet.make("Test", "magician", {})
		Sheet.set_level(l)
		Sheet.learn_all()
		var o := {}
		for staff: bool in [true, false]:
			Sheet.outfit(l, "common", staff)
			var n := Rules.numbers("m_wand")
			var basic := Rules.basic_spell()
			var q := {"one": (float(n.min) + float(n.max)) * 0.5, "every": n.every, "sec": Rules.a_second("m_wand"), "spell": Rules.a_second(basic), "basic": basic}
			o["staff" if staff else "wand"] = q
			q.share = q.sec / q.spell
			if "shot" in OS.get_cmdline_user_args(): print("SHOT %d %s: %.1f every %.2f s, %.2f a second; %s %.2f a second: %.1f %%   | %s" % [l, "staff" if staff else "wand", q.one, q.every, q.sec, basic, q.spell, q.share * 100.0, Rules.words("m_wand")])
			want(q.share >= 0.15 and q.share <= 0.2, "level %d, %s: her own attack is %.1f %% of %s, meant 15 to 20" % [l, "staff" if staff else "wand", q.share * 100.0, basic])
			want(not Rules.words("m_wand").contains("{"), "the card of her attack has all its numbers")
			want(absf((float(Sheet.stats().dps[0]) + float(Sheet.stats().dps[1])) * 0.5 - q.one) < 0.02 * q.one + 0.01, "the character sheet says the same harm as the card")
		want(o.staff.one / o.wand.one >= 2.0 and o.staff.one / o.wand.one <= 2.5, "level %d: one of the staff is %.2f of the wand's, meant 2 to 2.5" % [l, o.staff.one / o.wand.one])
		want(o.staff.sec > o.wand.sec and o.staff.sec < o.wand.sec * 1.35, "level %d: the staff does a little more a second (%.2f)" % [l, o.staff.sec / o.wand.sec])
		want(o.wand.every < o.staff.every, "the wand is the quicker one")

func _save() -> void:
	# a boss's plain blow on a magician (cloth in bosses.json): only that blow, only on her, only of a boss
	var me := Unit.new()
	me.id = "hero"
	me.level = 13
	var spider := Unit.new()
	spider.id = "vexweave"
	spider.level = 13
	var blow := {"id": "swing", "school": "nature"}
	for c: String in ["warrior", "magician"]:
		Sheet.make("Test", c, {})
		spider.rank = ""
		var bare: float = Rules.against(100.0, blow, spider, me).amount
		var told: float = Rules.against(100.0, {"id": "vexweave_venom", "school": "nature"}, spider, me).amount
		spider.rank = "boss"
		var much: float = float(Data.table("bosses").vexweave.cloth) if c == "magician" else 1.0
		want(much > 0.2 and is_equal_approx(Rules.against(100.0, blow, spider, me).amount, bare * much), "a boss's plain blow on a %s is %.2f of itself" % [c, much])
		want(is_equal_approx(Rules.against(100.0, {"id": "vexweave_venom", "school": "nature"}, spider, me).amount, told), "and what it tells beforehand is whole on a %s" % c)
	# Zithrael's sword is steel though it is black: mail holds it off, his sky it does not
	Sheet.make("Test", "warrior", {})
	Sheet.outfit(60, "uncommon", false)
	me.level = 60
	var king := Unit.new()
	king.id = "zithrael"
	king.level = 60
	king.rank = "boss"
	var sky: float = Rules.against(100.0, {"id": "zithrael_falling_sky", "school": "shadow"}, king, me).amount
	for w: String in ["swing", "zithrael_great_cleave"]: want(Rules.against(100.0, {"id": w, "school": "shadow"}, king, me).amount < sky * 0.8, "mail counts against Zithrael's %s" % w)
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

# ---------------------------------------------------------------- Robin's additions of 2026-12-30

func _all() -> Dictionary:      # what lies in the bag, counted; the hung ones too
	var o := {}
	for q: Dictionary in Sheet.bag: if q: o[q.item.id] = int(o.get(q.item.id, 0)) + int(q.n)
	for b: Dictionary in Sheet.bags: if b: o[b.id] = int(o.get(b.id, 0)) + 1
	return o

func _bags() -> void:
	Sheet.make("Test", "warrior", {})
	var told := [0, 0]
	var count_ := func() -> void: told[0] += 1
	Bus.it.bags_changed.connect(count_)
	want(Sheet.bag.size() == 48 and Sheet.windows().size() == 1 and Sheet.bags.size() == 4, "one main bag of 48 and four empty pegs")
	for id: String in ["bag_1", "bag_2", "bag_3", "bag_4", "bag_5"]: Sheet.give(Items.make(id))
	var had := _all()
	want(Sheet.hang(_place("sword_00") if Sheet.count("sword_00") else _place("food_1")) == "That is not a bag", "bread does not hang on a peg")
	for id: String in ["bag_2", "bag_1", "bag_3", "bag_4"]: want(Sheet.hang(_place(id)) == "", "%s is hung" % id)
	want(Sheet.bag.size() == 48 + 8 + 6 + 10 + 12 and told[0] == 4, "84 places (%d)" % Sheet.bag.size())
	want(str(Sheet.windows().map(func(w: Dictionary) -> int: return w["from"])) == str([0, 48, 56, 62, 72]), "five windows one after the other: %s" % str(Sheet.windows()))
	want(_all() == had, "nothing is lost by it")
	# the smallest gives way to a larger one, and what lay in it stays
	Sheet.give(Items.make("junk_slime_1"), 3)
	Sheet.move(_place("junk_slime_1"), 58)
	want(Sheet.bag[58].get("item", {}).get("id", "") == "junk_slime_1", "laid into the second peg's bag")
	had = _all()
	want(Sheet.hang(_place("bag_5")) == "" and Sheet.bags[1].id == "bag_5" and Sheet.count("bag_1") == 1, "the sack of 6 gives way to the chest of 14")
	want(Sheet.bag[58].get("item", {}).get("id", "") == "junk_slime_1" and Sheet.bag.size() == 48 + 8 + 14 + 10 + 12 and _all() == had, "and what lay in it lies there still")
	want(Sheet.hang(_place("bag_1")) == "The bags you have are no smaller", "but not to a smaller one")
	# pegs changed
	Sheet.swap_pegs(0, 1)
	want(Sheet.bags[0].id == "bag_5" and Sheet.bag[50].get("item", {}).get("id", "") == "junk_slime_1" and _all() == had, "two pegs change places with all that is in them")
	# taken off: what is in it goes elsewhere if there is room, else nothing happens
	want(Sheet.unhang(0) == "" and Sheet.bags[0].is_empty() and _all() == had and Sheet.bag.size() == 78, "taken off, and nothing lost")
	want(Sheet.unhang(0) == "Nothing there", "an empty peg gives nothing")
	while Sheet.bag_free() > 0: Sheet.give(Items.make("axe_00"))
	had = _all()
	var before := var_to_str(Sheet.bag)
	want(Sheet.unhang(1) == "Empty it first" and var_to_str(Sheet.bag) == before and Sheet.bags[1].id == "bag_2", "with no room it stays, and nothing has moved")
	want(Sheet.hang(_place("bag_1"), 3) == "Empty it first" and var_to_str(Sheet.bag) == before, "nor does a small one take a full larger one's peg")
	want(Sheet.hang(_place("bag_5"), 1) == "" and _all() == had, "a larger one does, even with a full bag")
	# through a save
	var was := var_to_str(Sheet._give())
	var row := var_to_str(Sheet.bag)
	Sheet.make("Other", "warrior", {})
	want(Sheet.bag.size() == 48 and Sheet.bags[1].is_empty(), "another hero has no bags")
	Sheet._take(str_to_var(was))
	want(var_to_str(Sheet._give()) == was and var_to_str(Sheet.bag) == row, "bags and all that lies in them come out of a save")
	var old: Dictionary = str_to_var(was)
	for k: String in ["bags", "felled", "brews"]: old.erase(k)
	old.bag = [[0, {"id": "food_1", "rarity": "common", "seed": 0, "element": ""}, 3], [47, {"id": "axe_00", "rarity": "common", "seed": 0, "element": ""}, 1]]
	Sheet._take(old)
	want(Sheet.bag.size() == 48 and Sheet.count("food_1") == 3 and not Sheet.bag[47].is_empty() and Sheet.felled.is_empty(), "a save from before there were bags opens as it was")
	Bus.it.bags_changed.disconnect(count_)

func _scrolls() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	Sheet.make("Test", "warrior", {})
	Sheet.set_level(60)
	Sheet.outfit(60, "uncommon")
	var plain: float = Sheet.stats().power
	want(Items.scrolls(Sheet.gear.chest).left == 5 and Items.title(Sheet.gear.chest) == Sheet.gear.chest.name, "five free places on what has never seen a scroll")
	Sheet.give(Items.make("scroll_heart_sure_6"), 6)
	var strength: float = Sheet.stats().strength
	var said := Items.scroll_said("scroll_heart_sure_6", Sheet.gear.chest)
	want(said.begins_with("+") and said.ends_with(" Strength"), "it is said beforehand what it gives: %s" % said)
	for i in 5: want(Sheet.scroll(_place("scroll_heart_sure_6"), {"gear": "chest"}, dice) == {"why": "", "took": true}, "a sure one takes")
	want(Items.title(Sheet.gear.chest).ends_with(" +5") and Sheet.stats().strength > strength and Items.scrolls(Sheet.gear.chest).left == 0, "+5, and stronger by it (%.0f, %.0f)" % [strength, Sheet.stats().strength])
	want(Sheet.scroll(_place("scroll_heart_sure_6"), {"gear": "chest"}).why == "It has no free place" and Sheet.count("scroll_heart_sure_6") == 1, "a sixth does not go on, and is kept")
	want(str(Items.whole(Items.thin(Sheet.gear.chest))) == str(Sheet.gear.chest), "a piece with scrolls comes out of a save as it went in")
	# who goes on what
	Sheet.give(Items.make("scroll_might_bold_1"))
	Sheet.give(Items.make("scroll_clean"), 2)
	want(Sheet.scroll_fits(Items.make("scroll_might_bold_6"), Sheet.gear.weapon) == "" and Sheet.scroll_fits(Items.make("scroll_might_bold_6"), Sheet.gear.head) == "That scroll is for weapons" and Sheet.scroll_fits(Items.make("scroll_wind_mad_6"), Sheet.gear.weapon) == "That scroll is for armour", "each on its own")
	want(Sheet.scroll_fits(Items.make("scroll_might_bold_1"), Sheet.gear.weapon).begins_with("Too strong"), "a small scroll does not serve a great sword")
	want(Sheet.scroll_fits(Items.make("scroll_heart_sure_6"), Items.make("trk_gloop_crown")) != "" and Sheet.scroll_fits(Items.make("scroll_clean"), Sheet.gear.chest) == "Nothing has failed on it", "no trinket, and no clean page for what is clean")
	# bold and mad ones: so often as they say, the piece never hurt, a clean page gives a place back
	for q: Array in [["bold", 0.6], ["mad", 0.1]]:
		var took := 0
		for i in 400:
			Sheet.gear.head = Items.make("warrior_head_12", "uncommon")
			Sheet.bag[40] = {"item": Items.make("scroll_vigour_%s_6" % q[0]), "n": 1}
			if Sheet.scroll(40, {"gear": "head"}, dice).took: took += 1
			else: want(Sheet.gear.head.stats == Items.make("warrior_head_12", "uncommon").stats and Items.scrolls(Sheet.gear.head).lost == 1, "a failed one leaves the piece as it was")
		want(absf(took / 400.0 - q[1]) < 0.06, "%s ones take %d of 400" % [q[0], took])
	while int(Items.scrolls(Sheet.gear.head).lost) == 0:
		Sheet.gear.head = Items.make("warrior_head_12", "uncommon")
		Sheet.bag[40] = {"item": Items.make("scroll_vigour_mad_6"), "n": 1}
		Sheet.scroll(40, {"gear": "head"}, dice)
	want(Sheet.scroll(_place("scroll_clean"), {"gear": "head"}).why == "" and Items.scrolls(Sheet.gear.head) == {"left": 5, "took": [], "lost": 0}, "a clean page gives the lost place back")
	# on a piece in the bag too
	Sheet.bag[41] = {"item": Items.make("warrior_feet_12"), "n": 1}
	Sheet.bag[42] = {"item": Items.make("scroll_stone_sure_6"), "n": 2}
	want(Sheet.scroll(42, {"bag": 41}).took and Items.plus(Sheet.bag[41].item) == 1 and int(Sheet.bag[42].n) == 1, "a piece in the bag takes one as well")
	# each is felt: whole points, a sure one 1 at the least, a bold one 2, a mad one 4; nowhere "+0"
	for c: String in ["warrior", "magician"]:
		Sheet.make("Test", c, {})
		for t in 13:
			for of: String in (["sword", "axe", "greatmace", "shield", "warrior_feet", "warrior_chest"] if c == "warrior" else ["wand", "staff", "orb", "magician_feet", "magician_chest"]):
				var i := Items.make("%s_%02d" % [of, t], "uncommon")
				for k: String in Items._sc().kinds:
					for q: Array in [["sure", 1], ["bold", 2], ["mad", 4]]:
						var id := "scroll_%s_%s_1" % [k, q[0]]
						var words_ := Items.scroll_said(id, i)
						if words_ == "": continue
						var th := Items.thin(i)
						th.scrolls = {"left": 4, "took": [id.trim_prefix("scroll_")], "lost": 0}
						var n := Items.whole(th)
						var stat := Items._stat_of(k, i)
						var more: float = float(n.dmg[0]) - float(i.dmg[0]) if stat == "dps" else float(n.stats.get(stat, 0.0)) - float(i.stats.get(stat, 0.0))
						want(more > 0.09 and (stat in ["crit", "haste"] or more >= q[1]) and not words_.begins_with("+0 "), "%s on %s: %.1f, it says %s" % [id, i.id, more, words_])
						if stat == "dps": want(n.dps > i.dps, "and more a second")
	want(Items.make("scroll_vigour_sure_1").icon == "scroll_heart", "the heart means Stamina")
	want(Items.said("stamina", 0.4) == "+0.4 Stamina" and Items.said("stamina", 3.0) == "+3 Stamina" and Items.said("stamina", 12.4) == "+12 Stamina" and Items.said("crit", 1.4) == "+1.4 % Critical", "the number shown is the number that counts: %s" % Items.said("stamina", 0.4))
	for id: String in Data.table("goods"): if id.begins_with("junk_"): want(Items.card(Items.make(id)).lines[0].l.begins_with("For the "), "%s: %s" % [id, Items.card(Items.make(id)).lines[0].l])
	Sheet.set_level(29)
	want(Sheet.why_not(Items.make("elixir_might_1")) == "" and Sheet.why_not(Items.make("elixir_might_2")) == "Needs level 30", "at 29 the small one serves")
	Sheet.set_level(60)
	want(Sheet.why_not(Items.make("elixir_might_1")) == "Works only up to level 29" and Sheet.why_not(Items.make("elixir_might_3")) == "" and Sheet.why_not(Items.make("elixir_bigly")) == "", "at 60 only the great one")
	# a whole suit of bold ones, three of five taken: about a tenth stronger from 30 on; below that the least a scroll gives (Roland, GD: the first one must be felt) makes it more
	for c: String in ["warrior", "magician"]:
		for l: int in [10, 20, 30, 40, 50, 60]:
			Sheet.make("Test", c, {})
			Sheet.set_level(l)
			Sheet.outfit(l, "uncommon")
			var a: float = Sheet.stats().power
			var hp: float = Sheet.stats().hp
			for s: String in Sheet.gear:
				var t := Items.thin(Sheet.gear[s])
				var k := "might" if s == "weapon" else "heart"
				t.scrolls = {"left": 0, "took": [k + "_bold_1", k + "_bold_1", k + "_bold_1"], "lost": 2}
				Sheet.gear[s] = Items.whole(t)
			Sheet.stale()
			var by: float = Sheet.stats().power / a
			want(by > 1.07 and by < float({10: 1.40, 20: 1.23}.get(l, 1.14)), "a suit of bold scrolls makes a %s of %d %.0f %% stronger" % [c, l, (by - 1.0) * 100.0])
	want(plain > 0.0, "")

func _craft() -> void:
	var G := Data.table("goods")
	var lives := {}      # material -> the levels of those who drop it
	for a: Dictionary in Data.table("zones").areas:
		for w: Dictionary in a.get("mobs", []):
			for l in range(int(w.levels[0]), int(w.levels[1]) + 1):
				var kind: String = Data.table("mobs")[w.id].loot
				for g: String in G: if G[g] is Dictionary and G[g].get("loot", "") == kind and l >= int(G[g].levels[0]) and l <= int(G[g].levels[1]): lives.get_or_add(g, {})[l] = true
	var asked := {}
	for who: String in ["smith", "tailor", "scribe"]:
		for id in Craft.ids(who):
			var i := Items.make(id)
			var at := Craft.at_level(id)
			want(Craft.who_makes(id) == who and i.name != "" and (i.kind == "bag" or i.rarity == "uncommon"), "%s makes %s" % [who, id])
			want(Craft.needs(id).size() in [2, 3] and Craft.coins(id) > 0, "%s wants two or three things" % id)
			for q: Dictionary in Craft.needs(id):
				asked[q.id] = true
				want(lives.has(q.id) and lives[q.id].keys().any(func(l: int) -> bool: return l >= at - 5 and l <= at + 4), "%s for %s (%d) falls from somebody of that level: %s" % [q.id, id, at, str(lives.get(q.id, {}).keys())])
				want(who in Craft.users(q.id) and id in Craft.made_of(q.id), "%s is known to go into %s" % [q.id, id])
	for g: String in G: if g.begins_with("junk_"): want(asked.has(g), "somebody wants %s" % g)
	for id in Items.made_ids():
		var i := Items.make(id)
		var found := Items.make(id.trim_prefix("made_"), "uncommon")
		want(Craft.who_makes(id) != "" and i.stats == found.stats and i.level == found.level and i.name != found.name, "%s is as strong as a green one of its tier" % id)
	for c: String in ["warrior", "magician"]:
		Sheet.make("Test", c, {})
		var who := "smith" if c == "warrior" else "tailor"
		var id := "made_%s_hands_02" % c
		want(Craft.make(id) == "Needs level 10", "too early for %s" % id)
		Sheet.set_level(10)
		want(Craft.make(id) == "Not enough materials", "no work without stuff")
		for q: Dictionary in Craft.needs(id): Sheet.give(Items.make(q.id), int(q.n) + 1)
		Sheet.coins = 0
		want(Craft.make(id) == "Not enough coins", "nor without coins")
		Sheet.coins = 9999
		var row: Dictionary = Craft.list(who, c).filter(func(r: Dictionary) -> bool: return r.id == id)[0]
		want(row.why == "" and row.item.id == id and row.needs[0].have == int(row.needs[0].n) + 1, "the list says he can")
		want(Craft.make(id) == "" and Sheet.count(id) == 1 and Sheet.coins == 9999 - Craft.coins(id) and Craft.needs(id).all(func(q: Dictionary) -> bool: return Sheet.count(q.id) == 1), "made, paid, and the rest left over")
		want(Sheet.wear(_place(id)) == "" and Sheet.gear.hands.id == id, "and worn")
	Sheet.make("Test", "warrior", {})
	want(Craft.make("made_magician_hands_02") == "Only a magician can use that" and Craft.list("scribe", "warrior").is_empty() and Craft.list("tailor", "warrior").size() == 6, "to a warrior the tailor sells bags only")

func _book() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 3
	Sheet.make("Test", "magician", {})
	Sheet.set_level(60)
	Sheet.outfit(60, "legendary")
	var slots := {}
	for table: String in ["mobs", "bosses"]:
		for m: String in Data.table(table):
			if m.begins_with("_"): continue
			var o := Loot.of(m)
			for k: String in ["level", "leans", "gear", "odds", "chance", "things", "own"]: want(o.has(k), "%s says its %s" % [m, k])
			want(o.gear.size() > 0 and int(o.level[0]) <= int(o.level[1]) and int(o.level[0]) > 0, "%s lives somewhere and leaves something" % m)
			for t: Dictionary in o.things: want(Items.make(t.id).name != "" and float(t.share) > 0.0, "%s leaves %s" % [m, t.id])
			for t: String in o.own: want(Items.make(t).id == t, "%s has its own %s" % [m, t])
			if table == "mobs":
				want(o.leans.size() >= 2 and o.things.size() > 0, "%s leans to something" % m)
				if Data.table("mobs")[m].get("rank", "") == "": for q: String in Data.table("mobs")[m].leans: for t in range(Items.tier_of(o.level[0]), Items.tier_of(o.level[1]) + 1): slots.get_or_add(t, {})[q] = true
	for t in range(0, 12): want(slots.get(t, {}).size() >= 4, "of tier %d one can go out for %s" % [t, str(slots.get(t, {}).keys())])
	# what the Book says is what falls
	var n := 0
	var leaned := 0
	var gear: Array = Loot.of("wild_boar").gear
	for i in 6000:
		for q: Dictionary in Loot.roll("wild_boar", 5, "", dice).items:
			if q.slot in ["", "trinket"]: continue
			n += 1
			if q.slot in ["hands", "feet"]: leaned += 1
			want(q.id in gear or int(q.tier) <= 1, "a boar leaves nothing the Book does not know: %s" % q.id)
	want(n > 500 and absf(float(leaned) / n - 0.7) < 0.08, "boars lean to hands and feet (%d of %d)" % [leaned, n])
	# nothing that he cannot wear, from nobody (Robin)
	for c: String in ["warrior", "magician"]:
		Sheet.make("Test", c, {})
		Sheet.set_level(30)
		for table: String in ["mobs", "bosses"]:
			for m: String in Data.table(table):
				if m.begins_with("_"): continue
				Sheet.promise = {}
				var r: String = Data.table(table)[m].get("rank", "")
				for i in 12: for q: Dictionary in Loot.roll(m, 30, r if r else "elite" if i % 2 else "", dice).items: want(q.get("cls", "") in ["", c], "%s leaves a %s nothing of the other's: %s" % [m, c, q.id])
				for q: String in Loot.of(m).gear: want(Items.make(q).cls == c, "nor does the Book say so: %s, %s" % [m, q])
	Sheet.make("Test", "magician", {})
	Sheet.set_level(60)
	Sheet.outfit(60, "legendary")
	var had_bag := 0
	Sheet.promise = {}
	for i in 3: for q: Dictionary in Loot.roll("king_gloop", 6, "", dice).items: if q.id == "bag_gloop": had_bag += 1
	want(had_bag >= 1, "the third Gloop at the latest gives his bag")
	for b: String in Data.table("bosses"):
		if b.begins_with("_"): continue
		for i in 40: for q: Dictionary in Loot.roll(b, int(Data.table("bosses")[b].level), "", dice).items: if q.slot != "": want(q.rarity in ["rare", "epic", "legendary"], "%s left a %s piece" % [b, q.rarity])
	# counted
	var u := Unit.new()
	u.id = "wild_boar"
	u.level = 5
	u.foe = true
	for i in 3: Sheet._felled(u, null)
	want(Sheet.felled == {"wild_boar": 3}, "three boars felled are three: %s" % str(Sheet.felled))

func _brews() -> void:
	for c: String in ["warrior", "magician"]:
		Sheet.make("Test", c, {})
		Sheet.set_level(50)
		Sheet.outfit(50, "uncommon")
		var plain := Sheet.stats()
		var h := Unit.new()
		for g: String in Data.table("goods"):
			if not g.begins_with("elixir_"): continue
			var u := Rules.use_of(g)
			want(u.has("aura") and float(u.lasts) in [600.0, 1800.0] and u.aura.has("icon") and float(u.aura.of) == float(u.lasts) and u.aura.good == g, "%s lays something" % g)
			want(not Items.card(Items.make(g)).text.contains("{"), "a hole in the words of %s" % g)
		h.auras = [Rules.use_of("elixir_might_3").aura]
		var was := Combat.hero
		Combat.hero = h
		Sheet.stale()
		var by: float = Sheet.stats().power / float(plain.power)
		want(by > 1.035 and by < 1.07, "an elixir of Might: %.1f %% stronger" % ((by - 1.0) * 100.0))
		h.auras = [Rules.use_of("elixir_lightfoot").aura]
		Sheet.stale()
		want(absf(Sheet.stats().run - float(plain.run) - 0.2) < 0.001, "light feet out of battle")
		h.in_fight = true
		Sheet.stale()
		want(absf(Sheet.stats().run - float(plain.run)) < 0.001, "and none in it")
		h.auras = [Rules.use_of("elixir_bigly").aura]
		Sheet.stale()
		want(absf(Sheet.stats().hp / float(plain.hp) - 1.05) < 0.002, "Bigly: a twentieth more health")
		h.auras[0].left = 77.0
		want(Sheet._give().brews == [["elixir_bigly", 77.0]], "a save knows what is left of it")
		Combat.hero = was
		Sheet.stale()

func _dragon() -> void:
	Sheet.make("Test", "magician", {})
	Sheet.set_level(60)
	Sheet.learn_all()
	want(not Sheet.known.has("m_dragon") and Sheet.can_learn(60).all(func(q: Dictionary) -> bool: return q.id != "m_dragon") and Rules.dragon().is_empty(), "nobody teaches the dragon")
	Sheet.make("Test", "magician", {})
	Sheet.set_level(30)
	Sheet.outfit(30, "uncommon")
	want(Sheet.gain_skill("m_dragon") == "" and Sheet.known.m_dragon == 1 and "m_dragon" in Sheet.bar, "a quest gives it")
	var a := Rules.dragon("fire")
	want(a.min > 0.0 and a.lays.size() == 1 and a.lays[0].dot > 0.0 and Rules.dragon("frost").lays[0].slow > 0.0 and Rules.dragon("thunder").jump.n == 1, "it burns, slows and leaps")
	Sheet.set_level(60)
	want(Sheet.known.m_dragon == 4 and Rules.dragon("fire").max > a.max, "and grows with her")
	want(Sheet.gain_skill("m_dragon") != "", "once only")
	# a tenth of her harm at every level; her own, out of the balance bot: so many seconds of her power each second against one foe
	for q: Array in [[30, 0.10, 3.2], [40, 0.108, 3.9], [50, 0.096, 4.5], [60, 0.09, 4.8]]:
		Sheet.make("Test", "magician", {})
		Sheet.set_level(q[0])
		Sheet.outfit(q[0], "uncommon")
		Sheet.gain_skill("m_dragon")
		var sum := 0.0
		for school: String in ["fire", "frost", "thunder"]:
			var d := Rules.dragon(school)
			var x: float = (d.min + d.max) * 0.5 * (1.0 + float(d.crit) / 100.0 * (float(d.crit_mult) - 1.0))
			for y: Dictionary in d.lays: if y.has("dot"): x += y.dot * float(y.of) / float(y.tick) * 0.5      # the next breath lights it anew
			sum += x / float(d.every) / 3.0
		var part: float = sum / (Sheet.stats().power * float(q[2]))
		want(absf(part - float(q[1])) < 0.015, "the dragon does %.1f %% of her harm at %d, wanted %.1f" % [part * 100.0, q[0], q[1] * 100.0])
	Sheet.make("Test", "warrior", {})
	want(Sheet.gain_skill("m_dragon") == "Not a skill of your class", "no dragon for a warrior")
