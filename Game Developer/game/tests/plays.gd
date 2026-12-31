extends RefCounted
## How each of the six trees is played: which points it takes, which skill it presses now, and what came of it. For the tests that fight by the keys (life.gd, bosses.gd). Owner: Norm; how the skills are pressed since Robin's plan of 2026-12-31: Curt.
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

## What he likes of each tree, the dearest first: each point goes to the first of these that takes it (Robin's trees of 2026-12-31; the order is mine).
const LIKES := {
	"warlord": ["bladestorm", "mortal_wound", "bloodscent", "ruin", "weapon_lore", "merciless", "opened_guard", "gorestorm", "executioner", "rolling_blows", "heavy_hand", "deep_cuts", "tactician", "long_stride", "quick_study"],
	"berserker": ["warcrime", "blood_frenzy", "steel_tempest", "rampage", "savage", "pain_is_fuel", "bloodthirst", "frenzy", "fury", "quick_hands", "battle_trance", "wild_swings", "whirl", "unstoppable", "thick_blood"],
	"guardian": ["aegis", "shield_slam", "bulwark", "reprisal", "vitality", "steady", "shield_mastery", "toughness", "thorns", "living_wall", "second_skin", "colossus", "aftershock", "taunting_blows", "firm_grip"],
	"pyromancer": ["heart_of_the_phoenix", "combustion", "hot_streak", "pyre", "kindling", "quick_spark", "singe", "slow_burn", "ember_heart", "conflagration", "scorched_earth", "backdraft", "cinderstorm", "sunfire", "flameskin"],
	"cryomancer": ["absolute_zero", "ice_lance", "avalanche", "icicles", "shatter", "deep_cold", "bitter_wind", "cold_blood", "frozen_heart", "thin_ice", "permafrost", "ice_barrier", "orbiter", "hoarfrost", "winters_reach"],
	"stormweaver": ["eye_of_the_storm", "overload", "thunderhead", "storm_cell", "high_voltage", "surge", "charged_air", "conductor", "static_field", "arc", "static_overload", "grounded", "superconductor", "live_wire", "quicksilver", "flashover"],
}

## What she wants of the second tree before the rest of it: her own fire or thunder has nothing of more frost, but her ward holds half as much again.
const BESIDE := {
	"pyromancer": ["ice_barrier", "shatter", "bitter_wind", "thin_ice", "cold_blood"],
	"cryomancer": ["kindling", "scorched_earth", "singe", "slow_burn"],
	"stormweaver": ["kindling", "scorched_earth", "singe", "slow_burn"],
}

## All points he has: down his own tree as he likes it, then the second one. How many are left: 0, or something is wrong. points=rows: as before 2026-12-31, always the deepest row that is open, to compare.
static func points(t: String) -> int:
	for tr: String in [t, SECOND[t]]:
		var l: Array = _by_rows(tr) if Main.args.get("points", "") == "rows" else LIKES[tr] if tr == t else BESIDE.get(t, []) + LIKES[tr]
		for q: Dictionary in Data.table("talents")[tr].talents: if not q.id in l: l = l + [q.id]
		var again := true
		while again and Sheet.points_free() > 0:
			again = false
			for id: String in l:
				if Sheet.put_talent(id) == "":
					again = true
					break
	return Sheet.points_free()

## The deepest row first; in it a new skill before all, then what leads on, then the rest.
static func _by_rows(tr: String) -> Array:
	var l: Array = Data.table("talents")[tr].talents
	var leads := {}
	for q: Dictionary in l: if q.get("needs", "") != "": leads[q.needs] = true
	var o := []
	for row in range(6, -1, -1):
		for want: int in [0, 1, 2]:
			for q: Dictionary in l: if int(q.row) == row and (0 if q.has("gives") else 1 if leads.has(q.id) else 2) == want: o.append(q.id)
	return o

## With Warcrime he has a second great weapon in his other hand: the like of the first, as he has no better one. After points().
static func arms() -> void:
	if not Sheet.two_great() or not Sheet.second().is_empty() or int(Sheet.gear.get("weapon", {}).get("hands", 1)) != 2: return
	Sheet.gear.offhand = Items.whole(Items.thin(Sheet.gear.weapon))
	Sheet._changed()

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
	var gift := h.has("executioner")
	for id: String in all:
		if h.has(id) or h.share() > float(LATE.get(id, 1.0)): continue      # what is on him already he does not press again: Storm of Steel would end
		var w := _w(id, t, to, near) if id.begins_with("w_") else _m(id, t, to, near, many)
		if gift and Does.num(id).get("main", false) and (w > 0.0 or id != "w_worldbreaker"): w = 93.0 + minf(0.9, _blow(id, to) / float(Sheet.stats().power) * 0.01)      # Executioner: the next main skill has the gift, so the hardest that is ready takes it
		if w > 0.0: wish[id] = w
	var l := wish.keys()
	l.sort_custom(func(a: String, b: String) -> bool: return wish[a] > wish[b])
	return l

## What he sees leaves him some seconds: nothing on the ground where he stands, nothing red about him that has yet to go off, and none of them at one of its great blows. Then he may begin what he cannot break off (Bladestorm), or what makes him slow (Second Wind).
static func clear() -> bool:
	var h := Combat.hero
	if Trial.danger(h.at) > 0.0: return false
	for r: Dictionary in Trial.reds:
		if r.misses or r.until <= Mobs.clock or r.shape == "but": continue
		if not r.q.at is Vector3 or (r.q.at as Vector3).distance_to(h.at) < float(r.q.get("r", r.q.get("long", 6.0))) + 3.0: return false
	for u in Mobs.list: if u is Mob and not u.dead and u.in_fight and u.far(h) < 30.0 and (u as Mob).move != null: return false
	return true

## What a main skill does now, on all whom it reaches.
static func _blow(id: String, to: Unit) -> float:
	var N := Does.num(id)
	var n := 1
	if N.has("aoe"): for u in Mobs.list: if u != to and not u.dead and u.foe and u.in_fight and u.far(Combat.hero) < float(N.aoe.r): n += 1
	return (float(N.min) + float(N.max)) * 0.5 * mini(n, int(N.get("aoe", {}).get("most", 1)))

## So many seconds of his plain harm are left in all of them who stand at him together.
static func _all_last(within: float) -> float:
	var n := 0.0
	for u in Mobs.list: if not u.dead and u.foe and u.in_fight and u.far(Combat.hero) < within: n += u.hp
	return n / float(Sheet.stats().power)

static func _breaks(to: Unit) -> bool: return not to.cast.is_empty() and to.cast.get("can_break", true) and float(to.cast.get("t", 0.0)) > 0.4

static func _w(id: String, t: String, to: Unit, near: int) -> float:
	var h := Combat.hero
	var lasts: float = to.hp / float(Sheet.stats().power)      # so many seconds of plain harm are left in it
	var rage := h.power
	match id:
		"w_charge": return 0.0 if h.has("w_second_wind") else 99.0      # it would end his breathing
		"w_pommel": return 98.0 if _breaks(to) else 0.0
		"w_aegis", "w_iron_skin": return 97.0
		"w_war_cry": return 96.0
		"w_second_wind": return 95.0 if clear() else 0.0      # 60 % slower for 6 s, and a dodge ends it: only when there is nothing to run from
		"w_titan", "w_ancestors", "w_worldbreaker": return 94.0 if lasts > 5.0 or near > 2 else 0.0
		"w_bladestorm":      # 8 s, nothing ends it: among three and more at once; on a great one its armour and its wounds first, and never into what it is about to do
			if near > 2: return 92.5 if _all_last(6.0) > 12.0 and Trial.danger(h.at) <= 0.0 else 0.0
			return 79.0 if to.rank != "" and lasts > 14.0 and clear() else 0.0
		"w_steelstorm": return 92.0 if near > 1 and _all_last(5.0) > 5.0 and not h.has("w_bladestorm") else 0.0      # every 10 s; on one alone two plain blows and two skills are worth as much
		"w_headsman": return 90.0
		"w_cyclone": return 88.0 if near > 2 or near > 1 and t == "warlord" else 78.0 if near > 1 else 55.0 if rage > 75.0 else 0.0
		"w_skyfall": return 87.0 if near > 2 else 70.0 if lasts > 3.0 else 0.0
		"w_faultline": return 86.0 if near > 2 else 60.0 if lasts > 3.0 and rage > 40.0 else 0.0
		"w_earthshaker": return 85.5 if near > 2 else 56.0 if near > 1 and rage > 50.0 else 0.0
		"w_shield_slam": return 85.0
		"w_blood_frenzy": return 84.0 if rage < 80.0 else 0.0
		"w_mortal_wound": return 83.0
		"w_open_wounds": return 80.0 if not Rules.is_so(to, "bleeding") and lasts > (7.0 if t == "warlord" else 12.0) else 0.0
		"w_armorbreaker": return 84.5 if to.rank != "" and lasts > 10.0 and float(to.aura(id).get("left", 0.0)) < 1.5 else 0.0      # once in 30 s, and first of all: every blow after it goes deeper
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
		"m_cinderbrand": return 78.0 if t == "pyromancer" and to.aura(id).is_empty() and lasts > 0.5 * float(Does.num(id).lays[0].of) else 0.0      # Slow Burn makes it longer: not before the last has burnt out, and not on one who falls before it has burnt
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
			"warlord": works = id == "w_bladestorm"
			"guardian": works = id == "w_aegis"
			"stormweaver": works = Sheet.talent("eye_of_the_storm") > 0 and id == "m_discharge" and Combat.charges() >= Does.most
		if works: great += 1)
	Bus.it.hit.connect(func(s: Unit, _u: Unit, n: float, how: Dictionary) -> void:
		if s != Combat.hero: return
		var id := str(how.get("id", "?"))
		(did.get_or_add(id, [0, 0.0]) as Array)[1] += n
		if id in ["absolute_zero", "wild_phoenix"] or how.get("off", false): great += 1)      # the cold that comes of itself, a strike of the wild phoenix, a blow of the second great weapon
	Bus.it.healed.connect(func(_s: Unit, u: Unit, n: float, how: Dictionary) -> void:
		if u != Combat.hero: return
		var id := str(how.get("id", "?"))
		mends[id] = float(mends.get(id, 0.0)) + n / u.hp_max)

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
