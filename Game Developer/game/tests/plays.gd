extends RefCounted
## How each of the six trees is played: which points it takes, which skill it presses now, and what came of it. For the tests that fight by the keys (life.gd, bosses.gd). Owner: Norm.
##     const Plays := preload("res://tests/plays.gd")
##     Plays.points("warlord"); for id: String in Plays.turn("warlord", Plays.skills(), foe): ...; for l: String in Plays.told("warlord"): say(l)
## The same heads as in rules_fight.gd, which only reckons. A sensible player, no perfect one.

const MAIN := {"warrior": "berserker", "magician": "pyromancer"}
const SECOND := {"warlord": "berserker", "berserker": "warlord", "guardian": "berserker", "pyromancer": "cryomancer", "cryomancer": "pyromancer", "stormweaver": "pyromancer"}
const FILL := {"pyromancer": "m_fireball", "cryomancer": "m_frostbolt", "stormweaver": "m_thunderbolt"}
const LATE := {"w_second_wind": 0.5, "w_iron_skin": 0.5, "w_aegis": 0.75}      ## what he keeps until he has no more health than that
const NEVER := ["w_attack", "m_wand", "m_crystal_tomb", "m_blink", "w_hamstring", "m_dragon"]

## The tree that was asked for with tree=, or the main one of the class; "" for tree=none: no points at all.
static func tree(cls: String) -> String:
	var t := str(Main.args.get("tree", MAIN[cls]))
	return "" if t == "none" else t if Data.table("talents").get(t, {}).get("cls", "") == cls else str(MAIN[cls])
static func hands(t: String) -> bool: return t != "guardian" and str(Main.args.get("hands", "2")) == "2"      ## a weapon in both hands? The guardian has his shield

## All points he has: down his tree as deep as it lets him, first what something below needs, then the second tree. How many are left: 0, or something is wrong.
static func points(t: String) -> int:
	for tr: String in [t, SECOND[t]]:
		var l: Array = Data.table("talents")[tr].talents
		var leads := {}
		for q: Dictionary in l: if q.get("needs", "") != "": leads[q.needs] = true
		var by_row := {}
		for want: int in [0, 1, 2]:      # a new skill before all, then what leads on, then the rest
			for q: Dictionary in l: if (0 if q.has("gives") else 1 if leads.has(q.id) else 2) == want: by_row.get_or_add(int(q.row), []).append(q)
		var again := true
		while again and Sheet.points_free() > 0:
			again = false
			for r in range(6, -1, -1):
				for q: Dictionary in by_row.get(r, []):
					if Sheet.put_talent(q.id) == "":
						again = true
						break
				if again: break
	return Sheet.points_free()

static func skills() -> Array: return Sheet.known.keys().filter(func(k: String) -> bool: return Rules.ability(k).kind != "passive" and not k in NEVER)

## Of these skills those he wants now, the most wanted first.
static func turn(t: String, all: Array, to: Unit) -> Array:
	var h := Combat.hero
	var near := 0
	var many := 0
	for u in Mobs.list:
		if u.dead or not u.foe or not u.in_fight: continue
		if u.far(h) < 6.0: near += 1
		if u.far(h) < 30.0: many += 1
	var wish := {}
	for id: String in all:
		if h.share() > float(LATE.get(id, 1.0)): continue
		var w := _w(id, t, to, near) if id.begins_with("w_") else _m(id, t, to, near, many)
		if w > 0.0: wish[id] = w
	var l := wish.keys()
	l.sort_custom(func(a: String, b: String) -> bool: return wish[a] > wish[b])
	return l

static func _breaks(to: Unit) -> bool: return not to.cast.is_empty() and to.cast.get("can_break", true) and float(to.cast.get("t", 0.0)) > 0.4

static func _w(id: String, t: String, to: Unit, near: int) -> float:
	var h := Combat.hero
	var lasts: float = to.hp / float(Sheet.stats().power)      # so many seconds of plain harm are left in it
	var rage := h.power
	match id:
		"w_charge": return 99.0
		"w_pommel": return 98.0 if _breaks(to) else 0.0
		"w_aegis", "w_iron_skin": return 97.0
		"w_war_cry": return 96.0
		"w_second_wind": return 95.0
		"w_titan", "w_ancestors", "w_worldbreaker": return 94.0 if lasts > 5.0 or near > 2 else 0.0
		"w_steelstorm":
			if Sheet.talent("endless_rage") and h.has("w_titan") and near < 3: return 0.0      # first all that costs nothing now
			return 92.0 if lasts > 6.0 or near > 1 else 0.0
		"w_headsman": return 90.0
		"w_cyclone": return 88.0 if near > 2 or near > 1 and t == "warlord" else 78.0 if near > 1 else 55.0 if rage > 75.0 else 0.0
		"w_skyfall": return 87.0 if near > 2 else 70.0 if lasts > 3.0 else 0.0
		"w_faultline": return 86.0 if near > 2 else 60.0 if lasts > 3.0 and rage > 40.0 else 0.0
		"w_earthshaker": return 85.5 if near > 2 else 56.0 if near > 1 and rage > 50.0 else 0.0
		"w_shield_slam": return 85.0
		"w_blood_frenzy": return 84.0 if rage < 80.0 else 0.0
		"w_mortal_wound": return 83.0
		"w_open_wounds": return 80.0 if not Rules.is_so(to, "bleeding") and lasts > (7.0 if t == "warlord" else 12.0) else 0.0
		"w_armorbreaker":
			var a := to.aura(id)
			return 72.0 if to.rank != "" and (a.is_empty() or int(a.get("stacks", 1)) < 5 or float(a.get("left", 9.0)) < 4.0) else 0.0
		"w_crushing_blow": return 50.0
	return 1.0

static func _m(id: String, t: String, to: Unit, near: int, many: int) -> float:
	var h := Combat.hero
	var lasts: float = to.hp / float(Sheet.stats().power)
	var mana := h.power / maxf(1.0, h.power_max)
	var boss: bool = to.rank != ""
	var fill: String = FILL[t] if Sheet.known.has(FILL[t]) else "m_fireball"
	if id == fill: return 86.0 if float(Does.num(id).cast) <= 0.0 else 50.0
	match id:
		"m_hush": return 98.0 if _breaks(to) else 0.0
		"m_wellspring": return 97.0 if mana < 0.25 and (near == 0 or boss) else 0.0
		"m_kindled_mind": return 96.0
		"m_combustion": return 95.0 if lasts > 6.0 else 0.0
		"m_overload": return 95.0 if Combat.charges() <= 1 and (lasts > 6.0 or many > 1) else 0.0
		"m_stormcaller": return 94.0 if lasts > 6.0 else 0.0
		"m_time_warp": return 93.0 if lasts > 9.0 else 0.0
		"m_discharge": return 92.0 if Combat.charges() >= Does.most else 83.0 if Combat.charges() >= 3 and lasts < 3.5 else 0.0
		"m_cataclysm", "m_phoenix": return 90.0 if lasts > 8.0 or many > 2 else 0.0
		"m_frost_ward": return 88.0 if near > 0 and h.shield <= 0.0 else 0.0
		"m_frost_ring": return 87.0 if near > 1 or near > 0 and h.share() < 0.65 and to.share() > 0.2 else 79.0 if near > 0 and lasts > (5.0 if t == "cryomancer" else 4.0) and (t == "cryomancer" or not boss) else 0.0
		"m_ice_lance": return 85.0 if Rules.is_so(to, "frozen") else 75.0 if Rules.is_so(to, "slowed") and (Extras._ice > 0 or lasts < 3.0) else 0.0
		"m_blizzard": return 84.0 if t == "cryomancer" and many > (1 if Sheet.talent("absolute_zero") else 2) else 0.0
		"m_meteor": return 82.0 if (many > 2 or lasts > 9.0) and (t != "stormweaver" or many > 1 or boss) else 0.0
		"m_ball_lightning": return 80.0 if (t == "stormweaver" or boss) and (many > 1 or lasts > 7.0) else 0.0
		"m_glacier_orb": return 80.0 if (t == "cryomancer" or boss) and (many > 1 or lasts > 7.0) else 0.0
		"m_cinderbrand": return 78.0 if t == "pyromancer" and to.aura(id).is_empty() and lasts > 7.0 else 0.0
		"m_wildfire": return 76.0 if t == "pyromancer" and Rules.is_so(to, "burning") and lasts > 1.5 else 0.0
		"m_chain_lightning": return 70.0 if t == "stormweaver" and (many > 1 or mana > 0.4) else 60.0 if t == "pyromancer" and many > 2 else 0.0
	return 0.0

# ---------------------------------------------------------------- what came of it

static var did := {}          ## of each skill, talent or swing: [times used, harm]
static var mends := {}        ## what healed him: so many times his whole health
static var great := 0         ## how often the last talent of the tree did its work

static var _tree := ""

static func listen(t: String) -> void:
	var first := _tree == ""
	_tree = t
	did = {}
	mends = {}
	great = 0
	if not first: return
	Bus.it.used.connect(func(id: String) -> void:
		(did.get_or_add(id, [0, 0.0]) as Array)[0] += 1
		var h := Combat.hero
		var works := false
		match _tree:
			"berserker": works = Sheet.talent("endless_rage") > 0 and id.begins_with("w_") and (h.has("w_titan") or h.has("w_steelstorm")) and not id in ["w_titan", "w_steelstorm"]
			"guardian": works = id == "w_aegis"
			"pyromancer": works = Sheet.talent("heart_of_the_phoenix") > 0 and id == "m_fireball" and int(did[id][0]) % 8 == 0
			"stormweaver": works = Sheet.talent("eye_of_the_storm") > 0 and id == "m_discharge" and Combat.charges() >= Does.most
		if works: great += 1)
	Bus.it.hit.connect(func(s: Unit, _u: Unit, n: float, how: Dictionary) -> void:
		if s != Combat.hero: return
		var id := str(how.get("id", "?"))
		(did.get_or_add(id, [0, 0.0]) as Array)[1] += n
		if id == "absolute_zero": great += 1)
	Bus.it.healed.connect(func(_s: Unit, u: Unit, n: float, how: Dictionary) -> void:
		if u != Combat.hero: return
		var id := str(how.get("id", "?"))
		mends[id] = float(mends.get(id, 0.0)) + n / u.hp_max
		if id == "red_harvest": great += 1)

## "w_crushing_blow 31 (28 %) ...": how often he used each and its share of all his harm, what he never used, and how often the last talent worked; then it counts anew.
static func told(t: String) -> Array:
	var all := 0.0
	for k: String in did: all += did[k][1]
	var l := did.keys()
	l.sort_custom(func(a: String, b: String) -> bool: return did[a][1] > did[b][1])
	var o := ", ".join(l.map(func(k: String) -> String: return "%s %d (%.0f %%)" % [k, did[k][0], did[k][1] / maxf(1.0, all) * 100.0]))
	var idle := skills().filter(func(k: String) -> bool: return not did.has(k))
	var last := ""
	for q: Dictionary in Data.table("talents")[t].talents: if int(q.row) == 6: last = "%s (%s) worked %d times" % [q.id, "has it" if Sheet.talent(q.id) else "not yet", great]
	var m := mends.keys()
	m.sort_custom(func(a: String, b: String) -> bool: return mends[a] > mends[b])
	var by := ", ".join(m.map(func(k: String) -> String: return "%s %.2f" % [k, mends[k]]))
	did = {}
	mends = {}
	great = 0
	return [last + "; healed by: " + by, "pressed: " + o, "never used: " + ", ".join(idle)]

# ---------------------------------------------------------------- everything at once (rules_sim.gd all; bosses.gd all=1)

## Scrolls that took, n on each piece he wears: Might on the weapon, Heart on the rest, of the size for his level.
static func scrolled(how := "bold", n := 5, weapon := "might", armour := "heart") -> void:
	var size := 1
	while size < 6 and int(Items._sc().sizes[size]) <= Sheet.level: size += 1
	for s: String in Sheet.gear.keys():
		if not Items.takes_scrolls(Sheet.gear[s]): continue
		var t := Items.thin(Sheet.gear[s])
		var took := []
		for i in n: took.append("%s_%s_%d" % [weapon if s == "weapon" else armour, how, size])
		t.scrolls = {"left": int(Items._sc().places) - n, "took": took, "lost": 0}
		Sheet.gear[s] = Items.whole(t)
	Sheet.stale()

## The elixirs that may be on together and help in a fight: one of the strong ones, and Bigly.
static func brews(strong := "might") -> Array: return ["elixir_%s_%d" % [strong, 1 if Sheet.level < 30 else 2 if Sheet.level < 50 else 3], "elixir_bigly"]

## Two trinkets on him; none for none.
static func trinkets(L: Array) -> void:
	for i in 2:
		if i < L.size(): Sheet.gear["trinket%d" % (i + 1)] = Items.make(L[i])
		else: Sheet.gear.erase("trinket%d" % (i + 1))
	Sheet._changed()

## In the game itself: scrolls, trinkets and the dragon on him who stands there, then his elixirs.
static func everything(trk: Array) -> void:
	scrolled()
	trinkets(trk)
	if Sheet.cls == "magician" and Sheet.level >= 30: Sheet.gain_skill("m_dragon")
	Dawnling.out = Sheet.known.has("m_dragon")
	Sheet._changed()
static func drinks() -> void: for b: String in brews(): Combat.lay(Combat.hero, Rules.use_of(b).aura)

## Uses a trinket that is ready and helps now.
static func presses() -> void:
	var h := Combat.hero
	for s: String in ["trinket1", "trinket2"]:
		var id := str(Sheet.gear.get(s, {}).get("id", ""))
		if id == "" or not Data.table("trinkets")[id].has("use") or Combat.ready("item:" + id).left > 0.0: continue
		if id in ["trk_honey_jar", "trk_frozen_tear"] and h.share() > 0.7 or id == "trk_sprite_dust" and h.power > h.power_max * 0.5: continue
		Combat.use("item:" + id)
