class_name RpgSheet
extends RefCounted
## The hero's sheet: who he is and what he has, as plain data (`d`), and what can happen to it. Nothing of it knows a screen, so all of it is tested headless (tests/rpg_sheet.gd).
##
## `d` is what is kept in a save. A new thing to keep: a line in fresh(); an older save gets it by itself, since whatever a save lacks or has wrong is taken from there (mend()).
## When something changes shape: VERSION one more, and a line in CHANGES that makes an older one into it.
## A piece is one dictionary that lies in one place only (worn, in the bag, in the warehouse); who changes it changes it where it lies.

const VERSION := 1
static var CHANGES := {}               ## version it comes from: func(d: Dictionary), which makes it one newer
const BELT := 8
const BACK := 8                        ## so many of the things sold last can be bought back

var D := RpgRules.data()
var d := {}
var r: RpgRules.Luck                   ## his luck: kept with him, so that a save read again gives the same
var buffs := []                        ## what is on him now: {id, gives, times, left}; not kept
var _s := {}

func _init(cls := "warden", seed_ := 1) -> void:
	d = fresh(D, cls, seed_)
	r = RpgRules.Luck.new(int(d.luck))

const SHIELDED := ["warden"]       ## who begins with a shield on his arm: a plain wooden one

static func fresh(D_: Dictionary, cls := "warden", seed_ := 1) -> Dictionary:
	var first := ""
	for s: Dictionary in D_.skills.skills:
		if s["class"] == cls and s.level == 1.0: first = s.id
	var r_ := RpgRules.Luck.new(seed_)
	var arm := RpgRules.roll_piece(D_, r_, {"level": 1, "cls": cls, "rarity": "common", "slot": "weapon"})
	var gear := {"weapon": arm}
	if cls in SHIELDED: gear["off"] = RpgRules.roll_piece(D_, r_, {"level": 1, "cls": cls, "rarity": "common", "slot": "off"})
	var belt := []
	belt.resize(BELT)
	belt.fill("")
	belt[0] = first
	var stats := {}
	for k: String in D_.by.classes[cls].start: stats[k] = 0
	return {"v": VERSION, "seed": seed_, "luck": r_.a, "cls": cls, "level": 1, "xp": 0.0, "gold": 30.0, "played": 0.0, "falls": 0,
		"by_hand": false, "own": stats,                  # points spent by his own hand, once he has taken them over
		"ranks": {first: 1}, "belt": belt,
		"gear": gear, "bag": [], "house": [], "back": [],      # worn, carried, in the warehouse, sold last
		"flasks": {"health": 6, "mana": 3, "recall": 1}, "stones": 0, "gems": {},      # gems: {gem_attack: [how many of each step]}
		"quests": {}, "small": {}, "track": [],          # quests: {id: {n, taken, done}};  small: the day's little ones
		"zone": "", "gates": [], "helper": "", "wishes": [],
		"book": {}, "beaten": [], "again": {},           # felled of each kind; bosses beaten; when a boss is back (in seconds played)
		"none": 0, "plain": 0,                           # beasts since the last piece, pieces since the last rare one
		"sold": {}}

# ---- kept and brought back ----

func give() -> Dictionary:
	d.luck = r.a
	return d.duplicate(true)

## Whatever a save gives, also nonsense: what is missing or cannot be is as in a new sheet, the rest stays. True if it was a sheet at all.
func take(v: Variant) -> bool:
	var was: bool = v is Dictionary and v.has("cls")
	d = mend(D, v if was else {})
	r = RpgRules.Luck.new(int(d.luck))
	buffs = []
	changed()
	return was

static func mend(D_: Dictionary, v: Dictionary) -> Dictionary:
	v = v.duplicate(true)
	var n := int(v.get("v", VERSION)) if _number(v.get("v", 0)) else VERSION
	while n < VERSION:
		if CHANGES.has(n): CHANGES[n].call(v)
		n += 1
	var cls: Variant = v.get("cls")
	var o := fresh(D_, cls if cls is String and D_.by.classes.has(cls) else "warden", int(v.seed) if _number(v.get("seed")) else 1)
	for k: String in o:
		var q: Variant = v.get(k)
		if k == "v" or k == "cls" or q == null: continue
		if _number(q) and _number(o[k]): o[k] = int(q) if o[k] is int else float(q)
		elif typeof(q) == typeof(o[k]): o[k] = q
	o.level = clampi(o.level, 1, int(D_.levels.cap))
	o.xp = maxf(0.0, o.xp) if is_finite(o.xp) else 0.0
	o.gold = maxf(0.0, o.gold) if is_finite(o.gold) else 0.0
	var gear := {}
	for slot: Variant in o.gear: if slot in D_.items.slots and whole(D_, o.gear[slot]) and o.gear[slot].slot == slot: gear[slot] = o.gear[slot]
	o.gear = gear
	for k: String in ["bag", "house", "back"]: o[k] = o[k].filter(func(p: Variant) -> bool: return whole(D_, p))
	var ranks := {}
	for s: Variant in o.ranks: if D_.by.skills.has(s) and D_.by.skills[s]["class"] == o.cls and _number(o.ranks[s]): ranks[s] = clampi(int(o.ranks[s]), 0, int(D_.skills.ranks))
	o.ranks = ranks
	o.belt.resize(BELT)
	for i in BELT: if not (o.belt[i] is String and ranks.has(o.belt[i])): o.belt[i] = ""
	for k: String in ["health", "mana", "recall"]: o.flasks[k] = clampi(int(o.flasks[k]), 0, 999) if _number(o.flasks.get(k)) else 0
	for k: String in D_.by.classes[o.cls].start: o.own[k] = maxi(0, int(o.own[k])) if _number(o.own.get(k)) else 0
	for k: Variant in o.gems.keys(): if not D_.by.gems.has(k) or not o.gems[k] is Array or o.gems[k].size() != D_.by.gems[k].steps.size(): o.gems.erase(k)
	for k: Variant in o.quests.keys(): if not D_.by.quests.has(k) or not o.quests[k] is Dictionary or not _number(o.quests[k].get("n")): o.quests.erase(k)
	return o

static func _number(v: Variant) -> bool: return v is int or v is float

## A piece with everything it needs, of a kind there is.
static func whole(D_: Dictionary, p: Variant) -> bool:
	return p is Dictionary and D_.by.kinds.has(p.get("kind")) and D_.items.rarities.has(p.get("rarity")) and p.get("slot") == D_.by.kinds[p.kind].slot and _number(p.get("level")) and _number(p.get("plus")) and _number(p.get("warm")) and p.get("gives") is Dictionary and p.get("gem", {}) is Dictionary

# ---- what he is ----

## Everything he is now, reckoned once after each change: attack, hp, mana, crit, armour, haste, dodge, stat, sum (RpgRules.hero_stats).
func stats() -> Dictionary:
	if _s.is_empty(): _s = with({})
	return _s

## Call it when anything he wears, knows or is has changed.
func changed() -> void: _s = {}

## What he would be with this worn instead: {slot: piece}.
func with(other: Dictionary) -> Dictionary:
	var h := {"cls": d.cls, "level": d.level, "gear": d.gear.merged(other, true), "ranks": d.ranks}
	if d.by_hand: h["own"] = d.own
	return RpgRules.hero_stats(D, h, buffs)

## One number for how good he is: what the simulator dresses its heroes by. For "better" and "worse" beside a piece.
func power(S: Dictionary) -> float:
	return S.attack * (1.0 + S.crit * 0.8) * S.haste * (1.0 + S.sum.leech * 4.0) * sqrt(S.hp / RpgRules.through(S.armour, d.level)) * (1.0 + S.sum.gold * 0.1 + S.sum.mana * 0.08)

## How much better a piece makes him than what he wears there: 0.05 is five in a hundred.
func better(p: Dictionary) -> float: return power(with({p.slot: p})) / power(stats()) - 1.0

func row() -> Dictionary: return D.by.classes[d.cls]
func need() -> float: return D.levels.levels[d.level - 1].xp      ## to the next level
func capped() -> bool: return d.level >= int(D.levels.cap)

## Returns how many levels it brought.
func gain(n: float) -> int:
	var up := 0
	if capped(): return 0
	d.xp += n
	while not capped() and d.xp >= need():
		d.xp -= need()
		d.level += 1
		up += 1
	if capped(): d.xp = 0.0
	if up: changed()
	return up

## He has fallen: the twentieth part of the gold he carries, nothing else. What lies in the warehouse is safe.
func fall() -> float:
	var lost: float = floorf(d.gold * 0.05)
	d.gold -= lost
	d.falls += 1
	buffs = []
	changed()
	return lost

# ---- points and skills ----

func points() -> int: return (d.level - 1) * int(D.classes.points.stat_per_level)
## How many he has to spend; none as long as they are spent by themselves, as his class suggests.
func points_left() -> int:
	if not d.by_hand: return 0
	var n := points()
	for k: String in d.own: n -= int(d.own[k])
	return n
## He takes the points over: they lie as they did, in whole ones, and what is over is his to spend.
func own_points(yes := true) -> void:
	d.by_hand = yes
	if yes: for k: String in d.own: d.own[k] = int(points() * float(row().spend.get(k, 0.0)))
	changed()
func spend(stat: String, n := 1) -> bool:
	if not d.own.has(stat) or points_left() < n or d.own[stat] + n < 0: return false
	d.own[stat] += n
	changed()
	return true

func skills() -> Array: return D.skills.skills.filter(func(s: Dictionary) -> bool: return s["class"] == d.cls)
func rank(id: String) -> int: return int(d.ranks.get(id, 0))
func skill_points() -> int:
	var n := RpgRules.skill_points(D, d.level)
	for k: String in d.ranks: n -= int(d.ranks[k])
	return n
## Why he cannot put a point there; "" if he can.
func lacks(id: String) -> String:
	var s: Dictionary = D.by.skills[id]
	if d.level < s.level: return "at level %d" % s.level
	if rank(id) >= int(D.skills.ranks): return "all of it is learnt"
	return "" if skill_points() > 0 else "no point to spend"
## A point into a skill. A new one that is used by a key goes to the first free place of the belt.
func learn(id: String) -> bool:
	if lacks(id): return false
	d.ranks[id] = rank(id) + 1
	if d.ranks[id] == 1 and D.by.skills[id].kind != "passive" and not id in d.belt:
		var i: int = d.belt.find("")
		if i >= 0: d.belt[i] = id
	changed()
	return true
func unlearn_all() -> void:
	d.ranks = {}
	d.belt.fill("")
	changed()
## A skill to a place of the belt; whatever lay there takes its old place.
func lay(id: String, i: int) -> void:
	var was: int = d.belt.find(id)
	if was >= 0: d.belt[was] = d.belt[i]
	d.belt[i] = id

func buff(id: String, gives: Dictionary, times: float, secs: float) -> void:
	buffs = buffs.filter(func(b: Dictionary) -> bool: return b.id != id)
	buffs.append({"id": id, "gives": gives, "times": times, "left": secs, "of": secs})
	changed()
func pass_time(dt: float) -> void:
	d.played += dt
	var n := buffs.size()
	for b: Dictionary in buffs: b.left -= dt
	if n: buffs = buffs.filter(func(b: Dictionary) -> bool: return b.left > 0.0)
	if n != buffs.size(): changed()

## The oaths his bosses have earned him: 0 to 3 (classes.json, deeds; the numbers in its words).
const OATHS := [[2, 6, 22], [4, 27, 45], [1, 60, 60]]
func oaths() -> int:
	var n := 0
	for i in OATHS.size():
		var got := 0
		for b: String in d.beaten: if D.by.beasts.has(b) and D.by.beasts[b].level >= OATHS[i][1] and D.by.beasts[b].level <= OATHS[i][2]: got += 1
		if d.level >= D.classes.deeds[i].level and got >= OATHS[i][0] and n == i: n += 1
	return n

# ---- what he wears and carries ----

## Why he cannot wear it; "" if he can.
func unfit(p: Dictionary) -> String:
	var K: Dictionary = D.by.kinds[p.kind]
	if K.has("class") and not d.cls in K["class"]: return "not for a %s" % row().name.to_lower()
	if d.level < p.level: return "at level %d" % p.level
	var S: Dictionary = stats().stat
	if p.slot == "weapon" and S[row().main] < minf(2.0 * p.level + 6.0, 1e9): return "%d %s" % [2 * int(p.level) + 6, row().main]
	if p.kind == "mail" and S.vigour < p.level + 5.0: return "%d vigour" % (int(p.level) + 5)
	return ""

## Puts on what lies in the bag; what he wore there goes into the bag instead.
func wear(p: Dictionary) -> bool:
	var i := _at(d.bag, p)
	if i < 0 or unfit(p): return false
	d.bag.remove_at(i)
	if d.gear.has(p.slot): d.bag.insert(i, d.gear[p.slot])
	d.gear[p.slot] = p
	changed()
	return true
func take_off(slot: String) -> bool:
	if not d.gear.has(slot): return false
	d.bag.append(d.gear[slot])
	d.gear.erase(slot)
	changed()
	return true

func weighs() -> float:
	var W: Dictionary = D.items.weight
	var n := 0.0
	for p: Dictionary in d.bag: n += W[p.slot]
	for k: String in d.flasks: n += d.flasks[k] * W.potion
	return n + d.stones * W.stone
## 60 and two for every might, and 40 for every bag more he has bought (mine)
func carries() -> float: return 60.0 + 2.0 * floorf(stats().stat.might) + 40.0 * d.wishes.filter(func(w: Variant) -> bool: return str(w).ends_with(" bag")).size()
func light() -> bool: return weighs() < carries() * 0.5
func room(p: Dictionary) -> bool: return weighs() + D.items.weight[p.slot] <= carries()

## Which place the very same piece lies in: two pieces may look alike.
static func _at(l: Array, p: Dictionary) -> int:
	for i in l.size(): if is_same(l[i], p): return i
	return -1

## From the bag into the warehouse, or back.
func store(p: Dictionary) -> bool: return _move(p, d.bag, d.house)
func fetch(p: Dictionary) -> bool: return _move(p, d.house, d.bag) if room(p) else false
func _move(p: Dictionary, a: Array, b: Array) -> bool:
	var i := _at(a, p)
	if i < 0: return false
	a.remove_at(i)
	b.append(p)
	return true

## Sorts the bag: what he could wear first, by place, then the best first.
func sort() -> void:
	var order: Array = D.items.slots
	var rare: Array = D.items.rarities.keys()
	d.bag.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		if a.slot != b.slot: return order.find(a.slot) < order.find(b.slot)
		if a.rarity != b.rarity: return rare.find(a.rarity) > rare.find(b.rarity)
		return a.level > b.level)

func add_gem(id: String, step: int, n := 1) -> void:
	if not d.gems.has(id):
		var l := []
		l.resize(D.by.gems[id].steps.size())
		l.fill(0)
		d.gems[id] = l
	d.gems[id][step] += n

## The flask drunk: how much of him it fills, over how many seconds. Empty if there is none left. How long until the next is his belt's to know.
func drink(of: String) -> Dictionary:
	if d.flasks.get(of, 0) < 1: return {}
	d.flasks[of] -= 1
	var P: Dictionary = D.items.potions[of]
	return {"share": P.get("heals", P.get("fills", 0.0)), "over": P.get("over", 0.0), "wait": P.get("wait", 0.0)}

# ---- in words ----

## "Keen Copper Sword of the Oak +3"
func title(p: Dictionary) -> String:
	var plus := " +%d" % p.plus if p.plus else ""
	if p.has("named"): return D.by.named[p.named].name + plus
	var before := ""
	var after := ""
	for a: Dictionary in D.items.affixes:
		if not p.gives.has(a.gives): continue
		if a.name.begins_with("of "): after = " " + a.name if after == "" else after
		elif before == "": before = a.name + " "
	return "%s%s %s%s%s" % [before, RpgRules.tier_of(D, p.level).name, D.by.kinds[p.kind].name, after, plus]
const SAYS := {"attack": "damage", "crit": "critical blows", "armour": "armour", "hp": "health", "mana": "mana", "haste": "speed", "leech": "of the damage comes back as health", "gold": "gold", "dodge": "dodge", "regen": "of his health a second", "mana_back": "mana comes back", "call": "for what he calls"}
static func say(gives: Dictionary, times := 1.0) -> Array[String]:
	var o: Array[String] = []
	for k: String in gives:
		var n: float = gives[k] * times * 100.0
		o.append("%s%s %% %s" % ["+" if n > 0.0 else "", String.num(n, 1 if absf(n) < 10.0 and absf(n - roundf(n)) > 0.04 else 0), SAYS.get(k, k)])
	return o
## What the piece is by itself: [["Attack", 24], ["Armour", 9]]
func plain(p: Dictionary) -> Array:
	var K: Dictionary = D.by.kinds[p.kind]
	var worth: float = D.items.rarities[p.rarity].stat * (1.0 + D.items.forge.adds * p.plus)
	var o := []
	if p.slot == "weapon": o.append(["Attack", RpgRules.weapon(p.level) * worth])
	if K.has("armour"): o.append(["Armour", RpgRules.armour(p.level) * K.armour * worth])
	return o
