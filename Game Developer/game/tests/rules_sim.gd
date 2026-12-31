extends SceneTree
## The balance bot: every tree of both classes from 1 to 60 against mobs of its level in ordinary things, against packs, five levels under and over it, and every boss. Prints tables, and a line with !! for what is out of its bounds; ends with 1 if there is one.
##   sh tools/rules.sh sim            words after --: quick (every fifth level), only=warlord, mobs, trees, loot, coins (what an hour brings and what things cost), made (what smith, tailor and scribe make against what falls), all (everything at once against a tier of gear, not of itself: two minutes; with trinkets: each of them), bosses (not of itself: the real ones are tests/bosses.gd), boss=skarn, level=30, spell (what each skill does)
## Set aside since 2026-12-30: fit (the curves of mobs), fitmobs (each kind of mob), fitboss. They WRITE curves.json, mobs.json, bosses.json out of these sums, and what stands there now was measured in real fights (tools/survey.sh; the bosses by Curt, factors in minds.json). They run only with the word anyway. Trinkets are not weighed: most of them live in Combat.

const Bout := preload("res://tests/rules_fight.gd")
const Plays := preload("res://tests/plays.gd")
const TREES := ["warlord", "berserker", "guardian", "pyromancer", "cryomancer", "stormweaver"]
const SECOND := {"warlord": "berserker", "berserker": "warlord", "guardian": "berserker", "pyromancer": "cryomancer", "cryomancer": "pyromancer", "stormweaver": "pyromancer"}

var args := {}
var faults := 0
func fault(s: String) -> void:
	faults += 1
	print("!! ", s)

func _init() -> void:
	for a in OS.get_cmdline_user_args(): args[a.get_slice("=", 0)] = a.get_slice("=", 1) if "=" in a else "1"
	var all: bool = not (args.has("bosses") or args.has("trees") or args.has("mobs") or args.has("loot") or args.has("coins") or args.has("made") or args.has("all") or args.has("fit") or args.has("fitmobs") or args.has("fitboss"))
	var began := Time.get_ticks_msec()
	if (args.has("fit") or args.has("fitmobs") or args.has("fitboss")) and not args.has("anyway"):
		print("!! set aside: the numbers of mobs and bosses come from real fights now (tools/survey.sh, tests/bosses.gd); this would write sums over them. With the word anyway it does")
		quit(1)
		return
	if args.has("fit"): _fit()
	if args.has("fitmobs"): _fit_mobs()
	if all or args.has("loot"): _loot()
	if all or args.has("coins"): _coins()
	if all or args.has("made"): _made()
	if all or args.has("mobs"): _mobs()
	if all or args.has("trees"): _trees()
	if args.has("bosses"): _bosses()      # sums only: Curt's factors (minds.json, feet_*) lie over these numbers in the game
	if args.has("fitboss"): _fit_bosses()
	if args.has("all"): _alls()
	print("BALANCE: %d faults, %.0f s" % [faults, (Time.get_ticks_msec() - began) / 1000.0])
	quit(1 if faults else 0)

func trees() -> Array: return [args.only] if args.has("only") else TREES

# ---------------------------------------------------------------- what he finds

## Lives in numbers only: he fells what a level holds, does its quests, wears what is better. One level after each new tier (6, 11, 16 ...) he should wear mostly that tier, the weapon first; and new things should come all the way.
func _loot() -> void:
	var lives := 12
	print("\nTHINGS, the mean of %d lives. [so many levels after a tier] pieces of the tier (or epic ones just under it) of all he wears; kills until its weapon" % lives)
	for cls: String in ["warrior", "magician"]:
		var had := {}          # level -> [pieces of the tier, pieces]
		var weapon := {}       # tier -> kills until the weapon
		var colours := {}
		var better := 0
		var kills := 0
		var dice := RandomNumberGenerator.new()
		dice.seed = 77
		for life in lives:
			Sheet.make("Life%d" % life, cls, {})
			for level in range(1, 61):
				Sheet.level = level
				Sheet.stale()
				var tier := Items.tier_of(level)
				var since := 0
				for k in roundi(Rules.kills_in(mini(level, 59))):
					for i: Dictionary in Loot.roll("meadow_wolf", clampi(level + dice.randi_range(-1, 1), 1, 60), "", dice).items: if i.has("tier"): Sheet.give(i)
					since += 1
					kills += 1
					better += _wear_better()
					if not weapon.has("%d %d" % [life, tier]) and "weapon" not in Loot.lags(): weapon["%d %d" % [life, tier]] = since if level % 5 == 0 or level == 1 else since + 100
				for q: String in Data.table("quests").quests:
					var Q: Dictionary = Data.table("quests").quests[q]
					if int(Q.level) != level or Q.tasks.any(func(t: Dictionary) -> bool: return t.kind == "boss"): continue
					for x: Dictionary in Q.get("with", []) + Q.get("gift", []) + Q.get("pick", []).slice(0, 1): if x.has("slot"): Sheet.give(Quests.make(x, q))
				better += _wear_better()
				var H: Array = had.get_or_add(level, [0, 0])
				for g: String in Sheet.gear:
					if g.begins_with("trinket") or Sheet.gear[g].is_empty(): continue
					H[1] += 1
					if g not in Loot.lags(): H[0] += 1
					if level % 10 == 9: colours[Sheet.gear[g].rarity] = int(colours.get(Sheet.gear[g].rarity, 0)) + 1
		var line := "%-9s" % cls
		for t in range(0, 13):
			var l := maxi(1, t * 5)
			var w := 0.0
			for life in lives: w += float(weapon.get("%d %d" % [life, t], 999)) / lives
			var a: Array = had[l]
			var b: Array = had[mini(60, l + 1)]
			line += "\n   tier %2d (level %2d): after its first level %3.1f of %3.1f, after the second %3.1f; its weapon after %3.0f felled" % [t, l, float(a[0]) / lives, float(a[1]) / lives, float(b[0]) / lives, w]
			if t > 0 and float(a[0]) / a[1] < (0.4 if t == 1 else 0.5): fault("%s: at level %d only %d of a hundred of what he wears is of the new tier" % [cls, l + 1, 100 * a[0] / a[1]])
			if t > 0 and w > 20.0: fault("%s: the weapon of level %d comes after %.0f felled" % [cls, l, w])
		print(line)
		print("   something better every %.1f felled; worn on the way: %s" % [float(kills) / better, str(colours)])

## What an hour brings a person of a level who sells all he finds (coins, materials, pieces, quests), in coins of one fell of his level; and what he can spend it on, in hours of it.
func _hour(l: int) -> Dictionary:
	var dice := RandomNumberGenerator.new()
	dice.seed = 21
	Sheet.make("Rich", "warrior", {})
	Sheet.set_level(l)
	Sheet.outfit(l, "uncommon")
	var o := {"fells": Rules.kills_in(mini(l, 59)) / Rules.line("minutes", l) * 60.0, "coins": 0.0, "materials": 0.0, "pieces": 0.0, "quests": 0.0}
	for i in 3000:
		var r := Loot.roll(mob_for(l, i / 200), l, "", dice)
		o.coins += r.coins * float(o.fells) / 3000.0
		for q: Dictionary in r["items"]: o["materials" if q.kind == "material" else "pieces"] += q.worth * float(o.fells) / 3000.0
	for q: String in Data.table("quests").quests:
		var at := int(Data.table("quests").quests[q].level)
		if at >= l - 4 and at <= l + 2: o.quests += Rules.quest_coins(at) * 60.0 / (7.0 * Rules.line("minutes", l))
	o.sum = o.coins + o.materials + o.pieces + o.quests
	return o

func _coins() -> void:
	print("\n-- an hour of play in coins if he sells all he finds, and what things cost in minutes of it: five potions, two elixirs of Might, what the trainer teaches in that hour, a made chest, a bag, five bold scrolls on one piece, a whole suit of them (40); all of it together in hours")
	for l: int in [5, 10, 15, 20, 25, 30, 40, 45, 50, 60]:
		var H := _hour(l)
		var hour: float = H.sum
		var n := 1
		while n < 6 and int(Items._sc().sizes[n]) <= l: n += 1
		var p := {}
		p["potions"] = 5 * Items.price(Items.make(Loot.potion(l)))
		p["elixirs"] = 2 * Items.price(Items.make("elixir_might_%d" % (1 if l < 30 else 2 if l < 50 else 3))) if l >= 10 else 0
		p["trainer"] = 0.0
		var span := 60.0 / Rules.line("minutes", l)      # so many levels in that hour
		for a in Rules.abilities("warrior"): for r: Dictionary in Rules.ability(a).ranks: if int(r.level) > l - 5 and int(r.level) <= l and not Rules.ability(a).has("talent"): p.trainer += Rules.learn_cost(int(r.level)) * span / 5.0
		p["chest"] = Craft.coins("made_warrior_chest_%02d" % clampi(Items.tier_of(l), 1, 12))
		var bag := Loot.bag_for(l)
		p["bag"] = Craft.coins(bag) if bag else 0
		p["five"] = 5 * Items.price(Items.make("scroll_heart_bold_%d" % n))
		p["suit"] = 8 * int(p.five)
		var all_ := 0.0
		for k: String in p: if k != "five": all_ += p[k]
		var L: Array = p.keys().map(func(k: String) -> String: return "%s %.1f" % [k, p[k] / hour * 60.0])
		print("   %2d: %5.0f coins (%3.0f fells; coins %2.0f %%, materials %2.0f, pieces %2.0f, quests %2.0f) | %s | all %.1f h" % [l, hour, H.fells, H.coins / hour * 100.0, H.materials / hour * 100.0, H.pieces / hour * 100.0, H.quests / hour * 100.0, ", ".join(L), all_ / hour])
		if p.suit / hour < 0.6 or p.suit / hour > 1.75: fault("a suit of bold scrolls at %d costs %.1f hours" % [l, p.suit / hour])
		if all_ / hour < 1.0: fault("at %d an hour pays for everything there is (%.1f h)" % [l, all_ / hour])
		if (p.potions + p.elixirs + p.trainer + p.chest) / hour > 0.6: fault("at %d potions, elixirs, the trainer and one made piece eat %.0f %% of an hour" % [l, (p.potions + p.elixirs + p.trainer + p.chest) / hour * 100.0])

## What the makers make, against what falls: how good a piece is (Items.score) beside a white, a green and a blue one of its tier and a blue one of the tier before; and how many he fells for the stuff, beside how many until such a piece falls to him by itself.
func _made() -> void:
	print("\n-- made pieces: worth of one against what falls of its tier (white, green, blue; and the blue one of the tier before) | fells for its stuff | fells until that place has something as good by itself, the mean and the unlucky tenth | coins in minutes of play")
	for cls: String in ["warrior", "magician"]:
		for t: int in [2, 4, 6, 8, 10, 12]:
			var at := Items.tier_level(t)
			var than := [0.0, 0.0, 0.0, 0.0]
			var most := 0.0
			var n := 0
			for id in Items.made_ids():
				var i := Items.make(id)
				if i.cls != cls or int(i.tier) != t: continue
				n += 1
				var dice := RandomNumberGenerator.new()
				dice.seed = 5
				var of := id.trim_prefix("made_")
				for k in 4:
					var sum := 0.0
					var least := INF
					for j in 40:
						var x := Items.score(Items.make(of if k < 3 else of.left(-2) + "%02d" % (t - 1), ["common", "uncommon", "rare", "rare"][k], dice))
						sum += x / 40.0
						least = minf(least, x)
					than[k] += Items.score(i) / sum
					if k == 2: most = maxf(most, Items.score(i) / least)
			for k in 4: than[k] /= n
			var stuff := 0.0
			var alone: Array[int] = []
			var one := "made_%s_chest_%02d" % [cls, t]
			for life in 60:
				var dice := RandomNumberGenerator.new()
				dice.seed = 900 + life
				_wears(cls, at, t - 1)
				var have := {}
				for q: Dictionary in Craft.needs(one):      # he goes to those who carry it, one kind after the other
					var who := _who_drops(q.id, at)
					while int(have.get(q.id, 0)) < int(q.n):
						stuff += 1.0 / 60.0
						for x: Dictionary in Loot.roll(who, at, "", dice).items: have[x.id] = int(have.get(x.id, 0)) + 1
				_wears(cls, at, t - 1)
				var fells := 0
				while Items.score(Sheet.gear.chest) < Items.score(Items.make(one)) * 0.98 and fells < 400:
					fells += 1
					for x: Dictionary in Loot.roll(mob_for(at, fells / 6), at, "", dice).items: if x.has("tier"): Sheet.give(x)
					_wear_better()
				alone.append(fells)
			alone.sort()
			var mean: float = alone.reduce(func(a: int, b: int) -> int: return a + b, 0) / 60.0
			var hour := _hour(at)
			print("   %-9s tier %2d (level %2d): %.2f %.2f %.2f; %.2f | the chest: %2.0f fells | by itself %3.0f, %3d | %.1f minutes" % [cls, t, at, than[0], than[1], than[2], than[3], stuff, mean, alone[53], Craft.coins(one) / float(hour.sum) * 60.0])
			if than[0] < 1.03 or most > 1.001: fault("%s, tier %d: a made piece is %.2f of a white one, and at best %.2f of a blue one" % [cls, t, than[0], most])
			if stuff > alone[53]: fault("%s, tier %d: the stuff for a chest takes %.0f fells, an unlucky one finds a chest in %d" % [cls, t, stuff, alone[53]])

func _wears(cls: String, level: int, tier: int) -> void:
	Sheet.make("Made", cls, {})
	Sheet.set_level(level)
	Sheet.outfit(tier * 5, "uncommon")

func _who_drops(material: String, level: int) -> String:
	var g: Dictionary = Data.table("goods")[material]
	var best := ""
	var off := 99
	for a: Dictionary in Data.table("zones").areas:
		for w: Dictionary in a.get("mobs", []):
			var m: Dictionary = Data.table("mobs")[w.id]
			if m.loot != g.loot or m.get("rank", "") != "": continue
			var d := maxi(int(w.levels[0]) - level, level - int(w.levels[1]))
			if d < off:
				off = d
				best = w.id
	return best

func _wear_better() -> int:
	var n := 0
	for p in Sheet.bag.size():
		var q: Dictionary = Sheet.bag[p]
		if q.is_empty(): continue
		var i: Dictionary = q.item
		if i.get("cls", "") != Sheet.cls or not i.has("tier") or int(i.level) > Sheet.level: continue
		var slot := str(i.slot)
		if slot == "offhand" and int(Sheet.gear.get("weapon", {}).get("hands", 1)) == 2 or slot == "weapon" and int(i.hands) != int(Sheet.gear.get("weapon", {}).get("hands", i.hands)): continue
		if Items.score(i) > Items.score(Sheet.gear.get(slot, {})) * 1.01:
			Sheet.gear[slot] = i
			n += 1
	for p in Sheet.bag.size():      # what is for later he keeps, the rest is sold
		var q: Dictionary = Sheet.bag[p]
		if q and not (q.item.get("cls", "") == Sheet.cls and int(q.item.get("level", 1)) > Sheet.level): Sheet.bag[p] = {}
	Sheet.stale()
	return n

# ---------------------------------------------------------------- who he is

## The hero of a level as he is on the way: things of the tier he has mostly got together (each place lags a little behind), white and green with a blue one here and there. good: as he goes to a boss, green and blue, all of the tier.
func stand(tree: String, level: int, good := false) -> void:
	var cls: String = Data.table("talents")[tree].cls
	Sheet.make("Bot", cls, {})
	Sheet.level = level
	var two := tree != "guardian"
	var L := ["weapon", "chest", "legs", "head", "shoulders", "hands", "feet", "offhand"]
	Sheet.gear = {}
	for i in L.size():
		var s: String = L[i]
		if s == "offhand" and two: continue
		var lag: float = 0.0 if good else [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 2.0][i]
		var tier := Items.tier_of(maxi(1, floori(level - lag)))
		var r: String = (["rare", "uncommon", "rare", "uncommon", "uncommon", "rare", "uncommon", "uncommon"] if good else ["uncommon", "common", "uncommon", "common", "uncommon", "common", "rare", "common"])[i]
		if level < 4 and not good:
			if s in ["head", "shoulders", "hands"]: continue
			r = "common"
		var id: String = "%s_%s_%02d" % [cls, s, tier]
		if s == "weapon": id = "%s_%02d" % [("greatsword" if two else "sword") if cls == "warrior" else "staff", tier]
		if s == "offhand": id = "%s_%02d" % ["shield" if cls == "warrior" else "orb", tier]
		Sheet.gear[s] = Items.make(id, r)
	if level >= 20: Sheet.gear.trinket1 = Items.make("trk_old_medal")
	if level >= 46: Sheet.gear.trinket1 = Items.make("trk_giants_belt_buckle")
	spend(tree)
	if Sheet.two_great() and not args.has("one"): Sheet.gear.offhand = Items.make(Sheet.gear.weapon.id, Sheet.gear.weapon.rarity)      # the word one: without it
	Sheet.learn_all()
	if args.has("without"): Sheet.known.erase(args.without)      # without=w_bladestorm: what a skill is worth to him
	Sheet.stale()

## Points as a sensible player sets them: down his tree as deep as it lets him, in each row first what something below needs, then what is left of it, then the second tree.
const BEST := ["quick_spark"]      ## what nobody would leave out: a fifth off every Fireball's casting
func spend(tree: String) -> void:
	for tr: String in [tree, SECOND[tree]]:
		var L: Array = Data.table("talents")[tr].talents
		var leads := {}
		for q: Dictionary in L: if q.get("needs", "") != "": leads[q.needs] = true
		var by_row := {}
		for first: int in [0, 1, 2]:
			for q: Dictionary in L: if (0 if q.id in BEST else 1 if leads.has(q.id) else 2) == first: by_row.get_or_add(int(q.row), []).append(q)
		var again := true
		while again and Sheet.points_free() > 0:
			again = false
			for r in range(6, -1, -1):
				for q: Dictionary in by_row.get(r, []):
					if Sheet.put_talent(q.id) == "":
						again = true
						break
				if again: break

func mob_for(level: int, i: int) -> String:
	var can: Array[String] = []
	for a: Dictionary in Data.table("zones").areas:
		for m: Dictionary in a.get("mobs", []): if level >= int(m.levels[0]) and level <= int(m.levels[1]) and Data.table("mobs")[m.id].get("rank", "") == "" and not m.id in can: can.append(m.id)
	if can.is_empty(): return "wild_boar"
	return can[i % can.size()]

func fight_one(F: Bout, id: String, level: int) -> Dictionary:
	F.foes.clear()
	for i in int(Data.table("mobs")[id].get("pack", 1)): F.foe(id, level, "", 24.0 + i)
	return F.run()

# ---------------------------------------------------------------- mobs

var pace := {}
func _mobs() -> void:
	print("\n-- mobs of his level, one camp after the other: seconds to fell one, percent of his health it takes, percent of the time he rests, felled a minute")
	print("level  " + "  ".join(trees().map(func(s: String) -> String: return s.left(11).rpad(18))))
	var step := 5 if args.has("quick") else 1
	var levels: Array[int] = []
	for l in range(1, 61): if l == 1 or l % step == 0 or l == 3 or l == 8: levels.append(l)
	if args.has("level"): levels = [int(args.level)]
	var sums := {}
	for l in levels:
		var row := "%5d  " % l
		pace[l] = []
		for tr: String in trees():
			stand(tr, l)
			var F := Bout.new(l * 100 + tr.length())
			F.tree = tr
			var secs := 0.0
			var lost := 0.0
			var rest := 0.0
			var n := 0
			var died := 0
			for i in 14:
				var r := fight_one(F, mob_for(l, i), l)
				secs += r.t
				lost += r.lost
				n += 1
				if not r.won:
					died += 1
					F.fresh()
				rest += F.between()
			var kpm := n / (secs + rest) * 60.0
			pace[l].append(kpm)
			row += "%4.1fs %3.0f%% %3.0f%% %3.1f  " % [secs / n, lost / n * 100.0, (rest - n * 7.0) / (secs + rest) * 100.0, kpm]
			var q: Array = sums.get_or_add(tr, [0.0, 0.0, 0, 0])
			q[0] += secs / n
			q[1] += lost / n
			q[2] += 1
			q[3] += died
			if secs / n < 2.0 and l > 4 or secs / n > 17.0: fault("level %d %s: a mob takes %.1f s" % [l, tr, secs / n])
			if lost / n > 0.6 and l > 4: fault("level %d %s: a mob takes %.0f %% of his health" % [l, tr, lost / n * 100.0])
			if died > 4: fault("level %d %s fell %d times in 14 fights" % [l, tr, died])
		print(row)
	for tr: String in sums:
		var q: Array = sums[tr]
		var s: float = float(q[0]) / q[2]
		var lo: float = float(q[1]) / q[2]
		print("  %-12s mean %.1f s, %.0f %% health, fell %d times" % [tr, s, lo * 100.0, q[3]])
		if s < 5.0 or s > 11.0: fault("%s: %.1f s on the mean, wanted 5 to 11" % [tr, s])      # in the real game it is 9 to 16 with the way to it (tools/survey.sh): sums walk nowhere and turn to nobody
		if lo < 0.05 or lo > 0.45: fault("%s: %.0f %% health on the mean" % [tr, lo * 100.0])
	_others()
	_hours()

## Five under him, five over him, packs.
func _others() -> void:
	print("\n-- others: blows and seconds for one 5 levels under him | one 5 levels over him: won of 12, health it takes | a pack of two: won of 12, health | three, with all he has: won, health | five, with all he has: won")
	var sums := {}
	for l: int in [10, 20, 30, 40, 50, 60]:
		if args.has("level") and l != int(args.level): continue
		var row := "%5d  " % l
		for tr: String in trees():
			var o := [0.0, 0.0, 0, 0.0, 0, 0.0, 0, 0.0, 0]
			for i in 12:
				stand(tr, l)
				var F := Bout.new(l * 77 + i)
				F.tree = tr
				F.foe(mob_for(l - 5, i), l - 5)
				var r := F.run()
				o[0] += float(r.blows) / 12.0
				o[1] += r.t / 12.0
				var id := mob_for(l, i)
				var alone: int = Data.table("mobs")[id].pack
				for w: Array in [[2, 1, 5, false], [4, 2, 0, false], [6, 3, 0, true], [8, 5, 0, true]]:
					F.foes.clear()
					F.fresh()
					F.potions = 1
					F.potion_at = 0.0
					F.potion = "potion_health_%d" % Loot.size(l)
					F.all_out = w[3]
					for k in int(w[1]) * alone: F.foe(id, l + int(w[2]), "", 21.0 + k)
					r = F.run()
					o[w[0]] += 1 if r.won else 0
					if w[0] < 8: o[int(w[0]) + 1] += r.lost / 12.0
			row += "%-6s %3.1f %3.1fs |%2d %3.0f%% |%2d %3.0f%% |%2d %3.0f%% |%2d   " % [tr.left(6), o[0], o[1], o[2], o[3] * 100.0, o[4], o[5] * 100.0, o[6], o[7] * 100.0, o[8]]
			var q: Array = sums.get_or_add(tr, [0.0, 0, 0, 0, 0])
			q[0] += o[0]
			for k in 4: q[k + 1] += o[[2, 4, 6, 8][k]]
			if o[4] < 6: fault("level %d %s: a pack of two is won %d times of 12" % [l, tr, o[4]])
		print(row)
	for tr: String in sums:
		var q: Array = sums[tr]
		if not args.has("level"):
			print("  %-12s %.1f blows for one five under him; won of 72: one five over him %d, two %d, three %d, five %d" % [tr, float(q[0]) / 6.0, q[1], q[2], q[3], q[4]])
			if float(q[0]) / 6.0 > 6.0: fault("%s needs %.1f blows for a mob five levels under him" % [tr, float(q[0]) / 6.0])
			if q[1] > (60 if tr == "guardian" else 45): fault("%s fells one five levels over him %d times of 72" % [tr, q[1]])

## The levels in minutes: what the bot fells a minute, a person less, ways and quests besides.
const PERSON := 0.58
func _hours() -> void:
	if args.has("only") or args.has("level"): return
	print("\n-- how long: a person is reckoned to fell %.0f %% of what the bot does (less while he learns), ways, quests and looking about in it; quests give %.0f %% of the experience" % [PERSON * 100.0, float(Data.table("curves").quest_share) * 100.0])
	var at := 0.0
	var row := ""
	var marks := {}
	for l in range(1, 60):
		var near := 1
		for k: int in pace: if k <= l: near = k
		var kpm := 0.0
		for x: float in pace[near]: kpm += x / pace[near].size()
		var kills := Rules.xp_to(l) * (1.0 - float(Data.table("curves").quest_share)) / Rules.curve("mob_xp", l)
		at += kills / (kpm * lerpf(0.42, PERSON, clampf((l - 1) / 9.0, 0.0, 1.0)))
		marks[l + 1] = at
		if (l + 1) in [2, 5, 10, 20, 30, 40, 50, 60]: row += "level %d: %s   " % [l + 1, "%.0f min" % at if at < 100.0 else "%.1f h" % (at / 60.0)]
	print(row)
	if marks[2] > 4.0 or marks[10] > 80.0 or marks[60] < 12.0 * 60.0 or marks[60] > 17.0 * 60.0: fault("the way to 60 is not what was meant (3 min, 70 min, 12 to 17 h)")      # the pace of a person is a guess, and the bosses are not in it

# ---------------------------------------------------------------- the curves worked out from what is wanted

## `fit`: works out mob_hp and mob_dps of curves.json so that a mob of his level lasts and hurts as WANT says, on the mean of all trees, and writes them there. Run it after abilities, talents or things have changed; then look at the tables.
const WANT := [[1, 5.5, 0.08], [3, 6.8, 0.14], [6, 7.6, 0.18], [10, 8.0, 0.2], [15, 8.0, 0.21], [20, 8.0, 0.21], [25, 8.0, 0.21], [30, 8.0, 0.21], [35, 8.0, 0.21], [40, 8.0, 0.21], [45, 8.0, 0.21], [50, 8.0, 0.21], [55, 8.0, 0.21], [60, 8.2, 0.22]]
func _fit() -> void:
	var C := Data.table("curves")
	var hp := []
	var dps := []
	for w: Array in WANT:
		hp.append([w[0], Rules.curve("mob_hp", w[0])])
		dps.append([w[0], Rules.curve("mob_dps", w[0])])
	for again in 5:
		C.mob_hp = hp + [[66, hp[-1][1] * 1.45]]
		C.mob_dps = dps + [[66, dps[-1][1] * 1.45]]
		Rules.forget()
		var row := ""
		for i in WANT.size():
			var l: int = WANT[i][0]
			var secs := 0.0
			var lost := 0.0
			var n := 0
			for tr: String in TREES:
				for k: int in ([0, 1] if l == 1 else [-1, 0, 1] if l < 60 else [-1, 0]):
					stand(tr, l + k)
					var F := Bout.new(l * 100 + tr.length() + again)
					F.tree = tr
					for j in 10:
						var r := fight_one(F, mob_for(l + k, j), l + k)
						secs += r.t
						lost += r.lost
						n += 1
						F.fresh()
			hp[i][1] *= pow(float(WANT[i][1]) / (secs / n), 0.9)
			dps[i][1] *= pow(float(WANT[i][2]) / maxf(0.01, lost / n), 0.8)
			row += "%d: %.1fs %.0f%%  " % [l, secs / n, lost / n * 100.0]
		print(row)
	for again in 6:      # smooth: no bump from one kind of mob; what is left of it is taken out of the mobs (fitmobs)
		for L: Array in [hp, dps]:
			var was: Array = L.map(func(q: Array) -> float: return log(q[1]))
			for i in range(1, L.size() - 1):
				var w := float(L[i][0] - L[i - 1][0]) / float(L[i + 1][0] - L[i - 1][0])
				L[i][1] = exp(lerpf(was[i], lerpf(was[i - 1], was[i + 1], w), 0.6))
	hp.append([66, hp[-1][1] * 1.45])
	dps.append([66, dps[-1][1] * 1.45])
	C.mob_hp = hp
	C.mob_dps = dps
	Rules.forget()
	var f := "res://data/curves.json"
	var out := PackedStringArray()
	for line: String in FileAccess.get_file_as_string(f).split("\n"):
		if line.begins_with("\t\"mob_hp\""): line = "\t\"mob_hp\": [%s]," % ", ".join(hp.map(func(q: Array) -> String: return "[%d, %d]" % [q[0], roundi(q[1])]))
		if line.begins_with("\t\"mob_dps\""): line = "\t\"mob_dps\": [%s]," % ", ".join(dps.map(func(q: Array) -> String: return "[%d, %s]" % [q[0], str(snappedf(q[1], 0.1))]))
		out.append(line)
	var w := FileAccess.open(f, FileAccess.WRITE)
	w.store_string("\n".join(out))

## `fitmobs`: then every kind of mob at the middle of its levels: its hp and dmg in mobs.json so that it lasts and hurts as its first numbers meant (FIRST: heavy ones longer and harder, never out of the bounds).
func _fit_mobs() -> void:
	var M := Data.table("mobs")
	var at := {}
	for a: Dictionary in Data.table("zones").areas:
		for m: Dictionary in a.get("mobs", []): at.get_or_add(m.id, []).append_array([int(m.levels[0]), int(m.levels[1])])
	var got := {}
	for id: String in M:
		if id.begins_with("_") or M[id].has("rank") or not at.has(id): continue
		var lo: int = at[id].min()
		var hi: int = at[id].max()
		var heavy := {"treant": 1.2, "mountain_troll": 1.2, "stone_golem": 1.2, "bog_troll": 1.15, "yeti": 1.15, "frost_giant": 1.25, "fallen_guardian": 1.25, "dark_knight": 1.12, "sea_serpent": 1.15, "mummy": 1.1, "young_wyvern": 1.08, "giant_scorpion": 1.08, "green_slime": 0.85, "giant_bee": 0.9}.get(id, 1.0) as float
		var n := 0
		for again in 6:
			Rules.forget()
			var secs := 0.0
			var lost := 0.0
			n = 0
			for tr: String in TREES:
				for l: int in [lo, hi]:
					stand(tr, l)
					var F := Bout.new(l * 100 + tr.length() + again)
					F.tree = tr
					for j in 4:
						var r := fight_one(F, id, l)
						secs += r.t
						lost += r.lost
						n += 1
						F.fresh()
			var easy := clampf(lo / 8.0, 0.0, 1.0)      # the first levels are gentler
			var want_t := lerpf(5.6, 8.0, easy) * heavy
			var want_l := lerpf(0.09, 0.2, easy) * heavy
			M[id].hp = clampf(float(M[id].hp) * pow(want_t / (secs / n), 0.8), 0.2, 2.5)
			M[id].dmg = clampf(float(M[id].dmg) * pow(want_l / maxf(0.01, lost / n), 0.7), 0.2, 2.5)
			if again == 5: print("  %-18s %2d-%2d  %.1f s  %2.0f %%   hp %.2f  dmg %.2f" % [id, lo, hi, secs / n, lost / n * 100.0, M[id].hp, M[id].dmg])
		got[id] = [snappedf(M[id].hp, 0.01), snappedf(M[id].dmg, 0.01)]
	for id: String in M: if M[id] is Dictionary and M[id].has("like"): got[id] = [snappedf(float(got[M[id].like][0]) * float(M[M[id].like].pack), 0.01), snappedf(float(got[M[id].like][1]) * float(M[M[id].like].pack), 0.01)]
	_write_rows("res://data/mobs.json", got)

func _write_rows(f: String, got: Dictionary) -> void:
	var out := PackedStringArray()
	for line: String in FileAccess.get_file_as_string(f).split("\n"):
		for b: String in got:
			if line.begins_with("\t\"%s\"" % b):
				var i := line.find("\"hp\":")
				line = line.left(i) + "\"hp\": %s, \"dmg\": %s" % [got[b][0], got[b][1]] + line.substr(line.find(", \"armour\""))
		out.append(line)
	FileAccess.open(f, FileAccess.WRITE).store_string("\n".join(out))

## `fitboss`: health and blows of each boss so that a sensible hand needs the wanted time and wins with a third of its health left, on the mean of the trees.
func _fit_bosses() -> void:
	var B := Data.table("bosses")
	var got := {}
	for b: String in B:
		if b.begins_with("_"): continue
		var l := int(B[b].level)
		var want_t := 235.0 if b == "zithrael" else lerpf(68.0, 95.0, clampf((l - 6) / 45.0, 0.0, 1.0))
		for again in 7:
			Rules.forget()
			var secs := 0.0
			var took := 0.0
			var back := 0.0
			var n := 0
			for tr: String in TREES:
				for i in 4:
					stand(tr, l, true)
					var F := _at_boss(b, l, tr, l * 13 + i * 7 + again, 0.7)
					F.sure = true
					var r := F.run(600.0)
					secs += r.t
					took += F.taken / F.hero.hp_max
					back += F.healed / F.hero.hp_max
					n += 1
			var t := secs / n
			var h := took / n
			var end := (took - back) / n
			B[b].hp = clampf(float(B[b].hp) * pow(want_t / t, 0.95), 0.1, 12.0)
			B[b].dmg = clampf(float(B[b].dmg) * pow((0.7 + back / n) / maxf(0.05, h), 0.8), 0.1, 4.0)
			if again == 6: print("%-16s %2d  %.0f s, takes %.2f times his health, %.2f of it for good; hp %.2f dmg %.2f" % [b, l, t, h, end, B[b].hp, B[b].dmg])
		got[b] = [snappedf(B[b].hp, 0.01), snappedf(B[b].dmg, 0.01)]
	_write_rows("res://data/bosses.json", got)

func _at_boss(b: String, l: int, tr: String, seed_: int, hand: float) -> Bout:
	var F := Bout.new(seed_)
	F.tree = tr
	F.boss = true
	F.hand = hand
	F.potions = 3
	F.potion = "potion_health_%d" % Loot.size(l)
	F.foe(b, l, "boss", 20.0)
	return F

# ---------------------------------------------------------------- everything at once

const BOSS := {20: "gorrok", 30: "ankhamet", 40: "mawgrim", 50: "dreadmoor", 60: "zithrael"}

## Pieces of one colour and one tier in every place, his points, his skills, nothing else.
func plain(tree: String, level: int, tier: int, rarity := "rare") -> void:
	Sheet.make("Bot", Data.table("talents")[tree].cls, {})
	Sheet.level = level
	Sheet.gear = {}
	Sheet.outfit(tier * 5, rarity, tree != "guardian")
	spend(tree)
	Sheet.learn_all()
	Sheet.stale()

func _bout(tree: String, seed_: int, brews: Array) -> Bout:
	var F := Bout.new(seed_)
	F.tree = tree
	F.brews = brews
	F.fresh()
	F.all_out = true
	F.par = par
	return F

const STANDS := {"warrior": 80.0, "magician": 100.0}      ## a boss of the real game takes his whole health off him once in about so many seconds (tests/bosses.gd how=real, fourteen bosses); in the sums each strikes as hard as makes that true for the plain one
var par := 0.0
var hard := 1.0

func _holds_out(tree: String, l: int, boss: String, brews: Array, n: int) -> float:
	var t := 0.0
	for i in n:
		var F := _bout(tree, 400 + i, brews)
		F.boss = true
		F.hand = 0.7
		F.foe(boss, l, "boss", 20.0)
		var f := F.foes[0]
		f.u.hp_max *= 1000.0
		f.u.hp = f.u.hp_max
		f.m = f.m.duplicate()
		f.m.dmg = float(f.m.dmg) * hard
		t += F.run(600.0).t / n
	return t

## How hard that boss must strike for the one who stands there now, and how strong he is: what the others are measured by.
func _yard(tree: String, l: int, boss: String) -> void:
	par = Sheet.stats().power
	hard = 1.0
	for i in 5: hard *= pow(_holds_out(tree, l, boss, [], 8) / float(STANDS[Sheet.cls]), 0.8)

## How he does as he stands there, against those of a level: seconds for an ordinary one, an elite, the boss, and how long he stands before the boss without a potion; what share of his harm came from what.
func _does(tree: String, l: int, boss: String, brews := [], n := 20) -> Dictionary:
	var o := {"mob": 0.0, "elite": 0.0, "boss": 0.0, "stands": 0.0, "by": {}}
	n *= int(args.get("bouts", 1))      # bouts=4: four times as many, for a surer figure
	for i in n * 2:
		var F := _bout(tree, 100 + i, brews)
		F.all_out = false
		F.sure = true
		F.foe(mob_for(l, i), l)
		o.mob += F.run(60.0).t / (n * 2.0)
	for i in n:
		var F := _bout(tree, 200 + i, brews)
		F.sure = true
		F.foe(mob_for(l, i), l, "elite")
		o.elite += F.run(200.0).t / n
	for i in n:
		var F := _bout(tree, 300 + i, brews)
		F.sure = true
		F.boss = true
		F.hand = 0.7
		F.foe(boss, l, "boss", 20.0)
		o.boss += F.run(900.0).t / n
		for k: String in F.by_skill: o.by[k] = float(o.by.get(k, 0.0)) + F.by_skill[k] / F.dealt / n
	o.stands = _holds_out(tree, l, boss, brews, n)
	return o

## [how much more harm, how much longer he stands] than o.
func _than(a: Dictionary, o: Dictionary) -> Array: return [pow(o.mob / a.mob * o.elite / a.elite * o.boss / a.boss, 1.0 / 3.0), a.stands / o.stands]

func _alls() -> void:
	print("\n-- everything at once, against rare pieces of his tier and nothing else: how many times as quick an ordinary one, an elite and the boss of his level fall, and how many times as long he stands before that boss; in brackets what both together are worth in tiers of gear")
	for tr: String in ([args.only] if args.has("only") else TREES if args.has("trees") else ["berserker", "pyromancer"]):
		for l: int in [20, 30, 40, 50, 60]:
			if args.has("level") and l != int(args.level): continue
			var t := Items.tier_of(l)
			plain(tr, l, t)
			_yard(tr, l, BOSS[l])
			var o := _does(tr, l, BOSS[l])
			plain(tr, l, t - 1)
			var low := _does(tr, l, BOSS[l])
			var step := _than(o, low)
			var one := log(step[0] * step[1])
			print("%s %d: an ordinary one %.1f s, an elite %.1f, %s %.0f; he stands %.0f s (it strikes %.2f times as hard as in its row)" % [tr, l, o.mob, o.elite, BOSS[l], o.boss, o.stands, hard])
			_says("a tier of gear", o, low, one)
			var m := mini(l, 55)      # five levels: he and what he wears, against the same foes
			if m != l:
				plain(tr, m, Items.tier_of(m))
				_yard(tr, m, BOSS[l])
			var a := o if m == l else _does(tr, m, BOSS[l])
			plain(tr, m + 5, Items.tier_of(m + 5))
			_says("five levels", _does(tr, m, BOSS[l]), a, one)
			if m != l:
				plain(tr, l, t)
				_yard(tr, l, BOSS[l])
			var best: Array = []
			for id: String in Data.table("trinkets"):
				if not id.begins_with("trk_") or int(Data.table("trinkets")[id].level) > l: continue
				plain(tr, l, t)
				Plays.trinkets([id])
				var w := _than(_does(tr, l, BOSS[l], [], 10), o)
				best.append([w[0] * w[1], id, w])
			best.sort_custom(func(x: Array, y: Array) -> bool: return x[0] > y[0])
			if args.has("trinkets"): for q: Array in best: print("      %-24s harm %.2f, stands %.2f" % [q[1], q[2][0], q[2][1]])
			var two: Array = [best[0][1], best[1][1]]
			var with: Array = [["bold scrolls, all five taken", 1], ["Might and Bigly", 2], ["%s, %s" % two, 4]]
			if Sheet.cls == "magician" and l >= 30: with.append(["the dragon", 8])
			with.append(["everything", 15])
			for q: Array in with:
				plain(tr, l, t)
				if q[1] & 1: Plays.scrolled()
				if q[1] & 4: Plays.trinkets(two)
				if q[1] & 8 and Sheet.cls == "magician" and l >= 30: Sheet.gain_skill("m_dragon")
				var x := _does(tr, l, BOSS[l], Plays.brews() if q[1] & 2 else [])
				var worth := _says(q[0], x, o, one)
				if q[1] == 15 and (worth > (1.8 if l == 60 else 1.55) or worth < 0.6): fault("everything together is worth %.1f tiers to the %s at %d" % [worth, tr, l])
				if q[1] == 8:
					var part := 0.0
					var top := 0.0
					for k: String in x.by:
						if k.begins_with("m_dragon"): part += x.by[k]
						else: top = maxf(top, x.by[k])
					print("      the dragon: %.1f of a hundred of all the harm at the boss; the best of her own skills %.0f" % [part * 100.0, top * 100.0])
					if part < 0.075 or part > 0.125 or part > top: fault("the dragon does %.1f %% of the %s's harm at %d" % [part * 100.0, tr, l])

func _says(what: String, a: Dictionary, o: Dictionary, one: float) -> float:
	var w := _than(a, o)
	var worth: float = log(w[0] * w[1]) / one
	print("   %-44s %.2f  %.2f  %.2f   stands %.2f   (%.1f)" % [what, o.mob / a.mob, o.elite / a.elite, o.boss / a.boss, w[1], worth])
	return worth

# ---------------------------------------------------------------- the trees beside each other

func _trees() -> void:
	print("\n-- the trees: harm a second in seconds of his power (so that levels can be laid side by side): one foe for two minutes, all he has; three foes and five for 25 s; how long he would stand before three of his level (his health against what comes through)")
	print("level  " + "  ".join(trees().map(func(s: String) -> String: return s.left(11).rpad(24))))
	for l: int in [15, 25, 35, 45, 60]:
		if args.has("level") and l != int(args.level): continue
		var row := "%5d  " % l
		var one := {}
		var many := {}
		for tr: String in trees():
			stand(tr, l, true)
			var P: float = Sheet.stats().power
			var a := _dps(tr, l, 1, 120.0) / P
			var b := _dps(tr, l, 3, float(args.get("secs", "25"))) / P
			var c := _dps(tr, l, 5, float(args.get("secs", "25"))) / P
			one[tr] = a * P
			many[tr] = (b + c) * P
			row += "%4.2f %5.2f %5.2f %4.0fs   " % [a, b, c, _stands(l)]
			if args.has("spell"): print("      %s %d: power %.1f, one %.0f, three %.0f, five %.0f" % [tr, l, P, a * P, b * P, c * P])
		print(row)
		if args.has("only"): continue
		for cls: Array in [["warlord", "berserker"], ["pyromancer", "cryomancer", "stormweaver"]]:
			var best := 0.0
			var bestm := 0.0
			for tr: String in cls:
				best = maxf(best, one[tr])
				bestm = maxf(bestm, many[tr])
			for tr: String in cls:
				if one[tr] < best * 0.85 and many[tr] < bestm * 0.85: fault("level %d %s: %.0f %% of the best on one, %.0f %% on many" % [l, tr, one[tr] / best * 100.0, many[tr] / bestm * 100.0])
				elif one[tr] < best * 0.75: fault("level %d %s: only %.0f %% of the best on one foe" % [l, tr, one[tr] / best * 100.0])

func _dps(tr: String, l: int, n: int, secs: float) -> float:
	var sum := 0.0
	var K := 3
	for k in K:
		var F := Bout.new(l * 31 + k)
		F.tree = tr
		F.all_out = true
		F.boss = n == 1
		F.hand = 1.0
		for i in n:
			F.foe("green_slime", l, "", 3.0)
			var f := F.foes[i]
			f.m = f.m.duplicate()
			f.m.dmg = 0.0001 if n == 1 else float(f.m.dmg) * 0.0001
			f.told.clear()
			f.u.hp_max = 1e9
			f.u.hp = 1e9
		# he is struck for nothing, but gets the rage of it
		while F.t < secs:
			F.step()
			if Sheet.cls == "warrior": F.hero.power = minf(100.0, F.hero.power + 2.6 * Bout.DT * minf(2.5, n))
			F.hero.hp = F.hero.hp_max
			if secs > 60.0: for f in F.foes: f.u.hp = 1e9 * (0.9 if F.t < secs * 0.75 else 0.2)
		sum += F.dealt / secs
		if args.has("spell") and k == 0:
			var s := ""
			var ids: Array = F.by_skill.keys()
			ids.sort_custom(func(x: String, y: String) -> bool: return F.by_skill[x] > F.by_skill[y])
			for q: String in ids: s += "%s %.0f%%  " % [q, F.by_skill[q] / F.dealt * 100.0]
			print("      %s %d x%d: %s| mana left %.0f %%" % [tr, l, n, s, F.hero.power / F.hero.power_max * 100.0])
	return sum / K

func _stands(l: int) -> float:
	var S := Sheet.stats()
	var m := Rules.mob("wild_boar", l)
	var u := Unit.new()
	u.id = "wild_boar"
	u.level = l
	var me := Unit.new()
	me.id = "hero"
	me.level = l
	Combat.hero = me
	var x: float = Rules.against(m.dmg, {"school": "physical", "near": 3}, u, me).amount * (1.0 - S.block.chance / 100.0 * S.block.share)
	return S.hp / (x / float(m.swing) * 3.0)

# ---------------------------------------------------------------- bosses

func _bosses() -> void:
	print("\n-- bosses at their level, green and blue things, three potions: won of 8 by a careless hand (steps out of 4 in 10), a sensible one (7 in 10), a good one (9 in 10); seconds; potions")
	var B := Data.table("bosses")
	for b: String in B:
		if b.begins_with("_") or args.has("boss") and args.boss != b: continue
		var l := int(B[b].level)
		var row := "%-16s %2d  " % [b, l]
		var means: Array[float] = []
		for tr: String in trees():
			var w := [0, 0, 0]
			var secs := 0.0
			var ends := 0
			var dr := 0
			for h in 3:
				for i in 8:
					stand(tr, l, true)
					var F := _at_boss(b, l, tr, l * 13 + i * 7 + h, [0.4, 0.7, 0.9][h])
					var r := F.run(500.0)
					if r.won:
						w[h] += 1
						if h == 2 and w[1] == 0 or h == 1:      # a sensible hand's time; a good one's where no sensible one wins
							secs += r.t
							ends += 1
					if h == 1: dr += r.drunk
			row += "%s %d %d %d %4.0fs %.1f  " % [tr.left(5), w[0], w[1], w[2], secs / maxi(1, ends), dr / 8.0]
			var s := secs / maxi(1, ends)
			if w[2] < 6: fault("%s: a good hand (%s) wins %d of 8" % [b, tr, w[2]])
			if ends and b != "zithrael" and (s < 50.0 or s > 135.0): fault("%s: %s takes %.0f s" % [b, tr, s])
			if ends: means.append(s)
			if ends and b == "zithrael" and (s < 160.0 or s > 320.0): fault("%s: %s takes %.0f s, wanted within 160 to 320" % [b, tr, s])
		if b == "zithrael" and means.size() == 6:
			var mean: float = means.reduce(func(x: float, y: float) -> float: return x + y, 0.0) / 6.0
			row += " mean %.0f s" % mean
			if mean < 210.0 or mean > 270.0: fault("zithrael takes %.0f s on the mean, wanted about four minutes" % mean)
		print(row)
