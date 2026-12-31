class_name Rules
extends RefCounted
## The rules as pure sums: no figure, no screen, no time but what is given. Owner: Norm. Numbers in data/classes.json, abilities.json, curves.json; words of a skill are filled from the same numbers it strikes with.
## What others may call is written here first, and stays. How it all hangs together, and what Combat does itself: docs/state/rules.md.
##
##   ability(id) numbers(id) words(id)          a skill as the hero has it now, talents, trinkets and auras reckoned in
##   strike(n, whom, dice)                      one blow of it rolled against somebody: {"amount", "crit", "school"}
##   against(amount, how, src, dst)             what of a blow comes through: level, armour, resistance, shield arm, talents: {"amount", "blocked"}
##   mob(id, level, rank)                       what a mob or boss of that level has
##   xp_to xp_for quest_xp quest_coins coins    what is given, what is asked
##   use_of(id) "aura", "lasts"                 an elixir: its aura whole, as Combat.lay wants it
##   dragon(school)                             the little dragon's breath
##   hook(id)                                   a talent or trinket that Combat plays itself: {} when he has it not, else its numbers
##   element(hand) use_of(id) charges_most()    the weapon's fire, frost or thunder ("offhand": that of the second one); what a trinket or potion does; how many Static Charges he can hold
##   a skill = so many percent of weapon damage (Sheet.stats().weapon) + so much by its rank; words(id) says both. docs/state/rules.md, "A better weapon is a better skill"

const MAX_LEVEL := 60
const SCHOOLS := {"physical": Color("e9d8b8"), "fire": Color("ff8a3c"), "frost": Color("7fd8ff"), "thunder": Color("b9a2ff"), "nature": Color("86e07a"), "shadow": Color("a56bff"), "holy": Color("ffe58a")}

# ---------------------------------------------------------------- curves

## The value of a curve of data/curves.json at a level: between two points it grows by the same share each level.
static func curve(name: String, x: float) -> float: return _curve(name, x, false)
## The same for a 'line': by the same sum each level.
static func line(name: String, x: float) -> float: return _curve(name, x, true)

## The plain multipliers at the top of curves.json, and what each lies on. his_harm lies on the weapon and on his main stat too (Items.make, Sheet.stats).
const TURNED := {"par_power": "his_harm", "rank_more": "his_harm", "mob_dps": "mobs_harm", "mob_hp": "mobs_health"}
static func his_harm() -> float: return _c("his_harm", 1.0)

static var _curves := {}
static func _curve(name: String, x: float, straight: bool) -> float:
	var key := name + ":" + str(x)
	if _curves.has(key): return _curves[key]
	var P: Array = Data.table("curves").get(name, [])
	var y := 0.0
	if not P.is_empty():
		var a: Array = P[0]
		var b: Array = P[P.size() - 1]
		if x <= float(a[0]): y = float(a[1])
		elif x >= float(b[0]): y = float(b[1])
		else:
			for i in P.size() - 1:
				if x >= float(P[i][0]) and x < float(P[i + 1][0]):
					var t := (x - float(P[i][0])) / (float(P[i + 1][0]) - float(P[i][0]))
					var p := float(P[i][1])
					var q := float(P[i + 1][1])
					y = lerpf(p, q, t) if straight or p <= 0.0 else p * pow(q / p, t)
					break
	if TURNED.has(name): y *= _c(TURNED[name], 1.0)
	_curves[key] = y
	return y

static func _c(name: String, or_else := 0.0) -> float: return float(Data.table("curves").get(name, or_else))

## Tests that change a table call this.
static func forget() -> void:
	_curves.clear()
	_cache.clear()
	_mobs.clear()

# ---------------------------------------------------------------- abilities

static func ability(id: String) -> Dictionary: return Data.table("abilities").get(id, {})

## All abilities of a class, those that talents give too, in the order he learns them.
static func abilities(cls: String) -> Array[String]:
	var l: Array[String] = []
	var T := Data.table("abilities")
	for k: String in T: if T[k] is Dictionary and T[k].get("cls", "") == cls: l.append(k)
	l.sort_custom(func(a: String, b: String) -> bool: return int(T[a].ranks[0].level) < int(T[b].ranks[0].level))
	return l

static var _cache := {}
static var _stamp := -1

## The numbers of an ability at a rank for the hero as he is now, talents and trinkets reckoned in:
## {"cost", "power" ("rage"/"mana"), "cast", "cd", "range", "min", "max", "school", "crit", "crit_mult", "dot": {"each", "every", "for"}, "aoe": {"r", "most"}, "slow", "for", ...}
## and what is ready to be laid: "lays" (auras on whoever is struck), "own" (auras on himself), each whole as Combat.lay wants it; "goes" and "burst" {"min", "max", "of", "every", "r", "most", "n"};
## "extra" {"each", "most"} (each further rage, each Static Charge), "gain", "uses", "heal" (percent), "shield", "ifs" (what hangs on whom it strikes; strike() knows them).
## "main": a main skill (the Executioner's); "off": of his own attack, with two great weapons: {"min", "max", "every"} of the second one's swing, all reckoned in. "worth": what one second of `per` is: {"one", "pct" of weapon damage, "plus", "of"}: for words().
static func numbers(id: String, rank := 0) -> Dictionary:
	if _stamp != Sheet.stamp:
		_stamp = Sheet.stamp
		_cache.clear()
	if rank <= 0: rank = maxi(1, int(Sheet.known.get(id, 1)))
	var key := id + ":" + str(rank)
	if _cache.has(key): return _cache[key]
	var row := ability(id)
	if row.is_empty(): return {}
	var ranks: Array = row.ranks
	rank = clampi(rank, 1, ranks.size())
	var R: Dictionary = row.merged(ranks[rank - 1], true)
	var T := Data.table("abilities")
	var S := Sheet.stats()
	var M := _mods(id, R)
	var harm := _m(1.0, "harm", M)
	var W := _worth_one(R)
	var one: float = W.one      # what one second of his power is worth to it
	var swing: bool = R.kind == "swing"
	if swing: one = S.power * float(S.dps[2]) * (Sheet.shot() if R.cls == "magician" else 1.0)
	var wide := 0.2 if swing else float(T._spread)
	var haste: float = 1.0 + S.haste / 100.0
	var mage: bool = R.cls == "magician"
	var n := {"id": id, "name": R.name, "rank": rank, "level": int(R.level), "kind": R.kind, "aim": R.aim, "school": R.school, "great": R.great, "icon": R.icon, "power": "mana" if mage else "rage", "main": R.get("main", false), "worth": W}
	var cost := float(R.get("cost", 0.0))
	if mage: cost = curve("par_mana", float(R.level)) * cost / 100.0 * float(Data.table("classes").magician.costs)
	n.cost = roundi(maxf(0.0, _m(cost, "cost", M)))
	n.gain = roundi(_m(float(R.get("gain", 0.0)), "gain", M))
	n.cast = maxf(0.0, _m(float(R.get("cast", 0.0)), "cast", M)) / haste
	n.cd = maxf(0.0, _m(float(R.get("wait", 0.0)), "wait", M))
	n.shared = R.get("shared", true)
	n.uses = int(_m(1.0, "uses", M))
	n.range = _m(float(R.range), "range", M) if float(R.range) > 0.0 else 0.0
	if n.range > 0.0 and n.range < 4.0: n.range += float(S.get("reach", 0.0))
	n.min_range = float(R.get("min_range", 0.0))
	n.crit = S.crit + _m(float(R.get("crit", 0.0)), "crit", M)
	n.crit_mult = S.crit_mult + _m(0.0, "crit_harm", M) / 100.0
	if R.has("per"): _span(n, float(R.per) * one * harm, wide)
	else:
		n.min = 0.0
		n.max = 0.0
	if swing:
		var quick: float = haste + (0.0 if mage else S.swing_haste / 100.0)
		n.every = float(S.dps[2]) / quick
		if S.off: n.off = {"min": float(S.off[0]) * harm, "max": float(S.off[1]) * harm, "every": float(S.off[2]) / quick}
	for k: String in ["speed", "len", "wide", "arc", "delay", "silence", "breaks", "frees", "spreads", "fills", "moves", "rise", "hits", "hit_every", "leech", "charge_each", "needs", "v", "talent"]:
		if R.has(k): n[k] = R[k]
	if R.has("under"): n.under = _m(float(R.under), "under", M)
	if R.has("charges"): n.charges = int(_m(float(R.charges), "charges", M))
	if R.has("jump"): n.jump = {"n": int(_m(float(R.jump.n), "jump", M)), "r": _m(float(R.jump.r), "jump_r", M), "share": float(R.jump.share)}
	if R.has("heal"): n.heal = _m(float(R.heal), "heal", M)
	if R.has("shield_per"): n.shield = roundf(_m(float(R.shield_per) * one / his_harm(), "shield", M))      # a shield stands against their harm, not his
	if R.has("aoe"): n.aoe = {"r": _m(float(R.aoe.r), "r", M), "most": int(_m(float(R.aoe.most), "most", M)), "fall": float(R.aoe.get("fall", 1.0))}
	if R.has("extra"): n.extra = {"each": float(R.extra.per) * one * harm, "most": int(_m(float(R.extra.most), "extra_most", M))}
	var more := int(_m(0.0, "more", M))
	if more > 0: n.more = more
	for k: String in ["goes", "burst"]:
		if not R.has(k): continue
		var g: Dictionary = R[k].duplicate()
		if g.has("of"): g.of = _m(float(g.of), "goes_for", M)
		if g.has("r") and not (k == "goes" and R.has("aoe")): g.r = _m(float(g.r), "r", M)
		if g.has("per"): _span(g, float(g.per) * one * harm, wide)
		n[k] = g
	n.lays = []
	n.own = []
	for a: Dictionary in R.get("lays", []): n.lays.append(_aura(a, R, n, M, one * harm, true))
	for a: Dictionary in R.get("own", []): n.own.append(_aura(a, R, n, M, one * harm, false))
	if R.has("full"): n.full = _aura(R.full, R, n, M, one, true)
	for a: Dictionary in n.lays:
		if a.has("dot") and not n.has("dot"): n.dot = {"each": a.dot, "every": a.tick, "for": a.of, "total": a.dot * a.of / a.tick}      # the last bite may be a part of one
		if a.has("slow") and not n.has("slow"):
			n.slow = a.slow
			n["for"] = a.of
	n.ifs = M.ifs
	_cache[key] = n
	return n

## What one second of `per` is worth to a skill: so many percent of weapon damage and so much by its rank. Shield Slam (by_shield) takes the armour of his shield instead; without one, that of a plain one of his level, so that its card always says something.
static func _worth_one(R: Dictionary) -> Dictionary:
	var share := float(Data.table("abilities")._share)
	var plus := curve("rank_more", float(R.level))
	var from := Sheet.weapon_damage()
	var part := share / Sheet.blow()
	if R.has("by_shield"):
		var s: Dictionary = Sheet.gear.get("offhand", {})
		if s.get("kind", "") != "shield": s = Items.make("shield_%02d" % Items.tier_of(Sheet.level))
		from = float(s.stats.armour)
		part = share * float(R.by_shield) * his_harm()
	return {"one": from * part + plus, "pct": part * 100.0, "plus": plus, "of": "of your shield's armour" if R.has("by_shield") else "weapon damage"}

## So much damage in percent of weapon damage and what is added: "75 % weapon damage and 14 more"; short: "33 % and 1 more".
static func _is(x: float, W: Dictionary, short := false) -> String:
	var k := x / maxf(0.0001, float(W.one))
	var plus := num(k * float(W.plus))
	return "%s %%%s%s" % [num(k * float(W.pct)), "" if short else " " + str(W.of), "" if plus == "0" else " and %s more" % plus]
## The same for what hangs on his power alone (a talent's or a trinket's deed, his own swing): "30 % weapon damage".
static func is_weapon(x: float) -> String: return "%s %% weapon damage" % num(100.0 * x / maxf(0.0001, Sheet.weapon_damage()))

static func _span(o: Dictionary, mean: float, wide: float) -> void:
	o.min = mean * (1.0 - wide)
	o.max = mean * (1.0 + wide)

## An aura as Combat.lay wants it, its numbers reckoned.
static func _aura(a: Dictionary, R: Dictionary, n: Dictionary, M: Dictionary, one: float, bad: bool) -> Dictionary:
	var o := {"name": R.name, "icon": R.icon, "school": R.school, "bad": bad, "stacks": 1, "most": 1, "from": R.get("id", n.id)}
	o.merge(a, true)
	o.of = float(n.goes.of) if a.of is String else float(a.of)      # "goes": as long as the skill goes on
	if a.has("per"):
		o.tick = float(a.tick)
		var bites := roundf(o.of / o.tick)
		o.dot = _m(float(a.per) * one / bites, "dot", M)
		o.of = maxf(1.0, _m(o.of, "dot_for", M))      # every second counts: the last bite may be a part of one (bite)
		o.most = int(_m(float(a.get("most", 1)), "dot_most", M))
		o.erase("per")
	if a.has("slow"): o.slow = minf(0.8, _m(float(a.slow), "slow", M))
	if a.get("armour") is String: o.armour = float(R.v) / 100.0
	if a.has("mods"): o.mods = _filled(a.mods, float(R.get("v", 0.0)))
	if a.has("shield"): o.shield = n.shield
	if a.has("heal_pct"): o.heal_pct = float(n.heal) / roundf(o.of / float(o.tick))      # percent of his health each tick
	for k: String in ["stats", "takes"]:
		if a.has(k):
			o[k] = {}
			for s: String in a[k]:
				var v := float(R.v) if a[k][s] is String else float(a[k][s])
				o[k][s] = v / 100.0 if k == "takes" else v
	return o

## Changes of abilities that an aura brings: where they say "v" stands the number of the rank or of the talent.
static func _filled(L: Array, v: float) -> Array: return L.map(func(m: Dictionary) -> Dictionary: return m.merged({"v": v}, true) if m.get("v") is String else m)

# ---------------------------------------------------------------- what changes an ability: talents, trinkets, auras

## All changes that concern an ability, summed: {what: [added, percent, times]} and "ifs", those that hang on whom it strikes.
static func _mods(id: String, R: Dictionary) -> Dictionary:
	var M := {"ifs": []}
	var T := Talents.rows()
	for t: String in Sheet.points:
		var p := int(Sheet.points[t])
		if p <= 0 or not T.has(t): continue
		for m: Dictionary in T[t].get("mods", []):
			var L: Array = T[t].get("also" if m.get("use", "") == "also" else "each")
			_mod(M, m, float(m.get("v", L[mini(p, L.size()) - 1])), id, R)
	for s: String in ["trinket1", "trinket2"]:
		if Sheet.gear.has(s): for m: Dictionary in Data.table("trinkets").get(Sheet.gear[s].id, {}).get("mods", []): _mod(M, m, float(m.v), id, R)
	for a: Dictionary in Sheet.auras():
		for m: Dictionary in a.get("mods", []): _mod(M, m, float(m.v) * float(a.get("stacks", 1)), id, R)
	for m: Dictionary in R.get("mods", []): _mod(M, m, float(m.v), id, R)
	return M

static func _mod(M: Dictionary, m: Dictionary, v: float, id: String, R: Dictionary) -> void:
	if not _means(m.to, id, R) or m.has("with") and not Sheet.holds(m["with"]): return
	if m.has("while") and not Sheet.auras().any(func(a: Dictionary) -> bool: return a.id in m["while"]): return
	v *= float(m.get("by", 1.0))
	if m.has("if"):
		M.ifs.append({"if": m["if"], "what": m.what, "v": v})
		return
	if not M.has(m.what): M[m.what] = [0.0, 0.0, 1.0]
	match m.how:
		"+": M[m.what][0] += v
		"-": M[m.what][0] -= v
		"%": M[m.what][1] += v
		"-%": M[m.what][1] -= v
		"x": M[m.what][2] *= v

static func _means(to: Variant, id: String, R: Dictionary) -> bool:
	if to is Array: return id in to
	var t: String = to
	if t == "all" or t == id: return true
	if t == "great": return R.great
	if t == "main": return R.get("main", false)
	if t == "swing": return R.kind == "swing"
	return t.begins_with("school:") and t.substr(7) == R.school

static func _m(x: float, what: String, M: Dictionary) -> float:
	if not M.has(what): return x
	var q: Array = M[what]
	return (x + q[0]) * (1.0 + q[1] / 100.0) * q[2]

# ---------------------------------------------------------------- a blow

## What an aura or a state is called in talents ("if"): asked of whoever is struck.
static func is_so(dst: Unit, what: String) -> bool:
	if dst == null: return false
	match what:
		"boss": return dst.rank != ""
		"bleeding": return dst.auras.any(func(a: Dictionary) -> bool: return a.get("bleed", false))
		"burning": return dst.auras.any(func(a: Dictionary) -> bool: return a.has("dot") and a.get("school", "") == "fire")
		"slowed": return dst.auras.any(func(a: Dictionary) -> bool: return a.has("slow") or a.get("root", false))
		"frozen": return dst.auras.any(func(a: Dictionary) -> bool: return a.get("frozen", false))
		"dazed": return dst.auras.any(func(a: Dictionary) -> bool: return a.get("stun", false))
	return dst.has(what)

## One blow of an ability, rolled: {"amount", "crit", "school"}. n: numbers(id). part: "" its own blow, "goes" or "burst". add: harm on top (extra.each times rage or charges), times: a share (the third jump, half a jump), sure: critical for certain.
## What of it comes through is asked of against().
static func strike(n: Dictionary, dst: Unit, dice: RandomNumberGenerator, part := "", add := 0.0, times := 1.0, sure := false) -> Dictionary:
	var o: Dictionary = n if part == "" else n[part]
	var x: float = lerpf(o.min, o.max, dice.randf()) + add
	var crit: float = n.crit
	var pct := 0.0
	for q: Dictionary in n.ifs:
		if q["if"] == "hurt": pct += q.v * (1.0 - (Combat.hero.share() if Combat.hero else 1.0))
		elif is_so(dst, q["if"]):
			if q.what == "crit": crit += q.v
			else: pct += q.v
	x *= times * (1.0 + pct / 100.0)
	var hard := sure or dice.randf() * 100.0 < crit
	if hard: x *= n.crit_mult
	return {"amount": x, "crit": hard, "school": n.school}

## How much the levels between two do: over 1 when the first stands higher.
static func gap(of: int, against_: int) -> float:
	var G: Array = Data.table("curves").gap
	var d := of - against_
	var g := float(G[mini(absi(d), G.size() - 1)])
	return g if d >= 0 else 1.0 / g

## What of a blow comes through. how: as in Bus.hit, and "bleed" (no armour helps), "near": how many foes stand by him, "spell": it was cast. dice: for the shield arm (none: it is not asked).
## Gives {"amount", "blocked"}. A shield of ice (Unit.shield) is taken off by Combat after it.
static func against(amount: float, how: Dictionary, src: Unit, dst: Unit, dice: RandomNumberGenerator = null) -> Dictionary:
	var x := amount
	var me: bool = dst != null and dst.id == "hero"
	var by: String = how.get("school", "physical")
	var from := src.level if src else dst.level
	x *= gap(from, dst.level)
	var bleed: bool = how.get("bleed", false)
	var arm := 1.0
	var takes := 0.0
	for a in dst.auras:
		if a.has("armour"): arm -= float(a.armour) * float(a.get("stacks", 1))
		if a.has("takes"):
			var t: Dictionary = a.takes if a.takes is Dictionary else {"all": a.takes}
			for k: String in t:
				if k == "all" or k == by and not bleed or k == "bleed" and bleed: takes += float(t[k]) * float(a.get("stacks", 1))
	if me:
		var S := Sheet.stats()
		if by == "physical" and not bleed or is_steel(src, str(how.get("id", ""))): x *= share_through(S.armour * maxf(0.0, arm), from)
		if src and src.rank == "boss" and how.get("id", "") == "swing": x *= on_cloth(src.id)
		x *= 1.0 - minf(60.0, S.guard) / 100.0
		if by != "physical": x *= 1.0 - minf(60.0, S.guard_spell) / 100.0
		for a in dst.auras: if a.has("guard"): x *= 1.0 - float(a.guard)
		if int(how.get("near", 0)) >= 2: x *= 1.0 - Talents.of("steady") / 100.0
		if src and Talents.of("permafrost") > 0.0 and is_so(src, "slowed"): x *= 1.0 - Talents.of("permafrost") / 100.0
	else:
		var m := mob(dst.id, dst.level, dst.rank)
		if by == "physical" and not bleed: x *= share_through(float(m.armour) * maxf(0.0, arm), from)
		if dst.resist.is_empty(): x *= 1.0 - float(m.get("resist", {}).get(by, 0.0))      # one that lives in the world has it on itself, and Combat.harm takes it off: never twice
	x *= 1.0 + takes
	var blocked := 0.0
	if me and dice and x > 0.0 and by == "physical" and not how.get("dot", false) and not how.get("spell", false):
		var B: Dictionary = Sheet.stats().block
		if B.chance > 0.0 and dice.randf() * 100.0 < B.chance:
			blocked = x * B.share
			x -= blocked
	return {"amount": maxf(0.0, x), "blocked": blocked}

## How much of a boss's plain blow meets a magician: `cloth` in its row of data/bosses.json, 1 where nothing stands. She has neither mail nor shield nor anything that mends her, and it is at her nearly as long as at a warrior.
static func on_cloth(boss: String) -> float: return float(_row(boss).get("cloth", 1.0)) if Sheet.cls == "magician" else 1.0

## Whether a blow of a boss comes from a blade though it has a school of its own: `steel` in its row of data/bosses.json names them. Armour holds them off as any other blow of steel.
static func is_steel(src: Unit, what: String) -> bool: return src != null and src.rank == "boss" and what in _row(src.id).get("steel", [])

## What comes through so much armour, struck by somebody of a level.
static func share_through(armour: float, from_level: int) -> float:
	var k := curve("armour_k", float(from_level))
	return k / (k + maxf(0.0, armour))

## Harm of one bite of a burn or a bleed laid from numbers().lays; critical only with the Hydra's Tooth. part: when it ends between two bites (Slow Burn), the last one is only so much of one: the seconds since the last / tick.
static func bite(a: Dictionary, dice: RandomNumberGenerator, part := 1.0) -> Dictionary:
	var x: float = float(a.dot) * float(a.get("stacks", 1)) * part
	var hard := false
	if Sheet.wears("trk_hydra_tooth"):
		var S := Sheet.stats()
		hard = dice.randf() * 100.0 < S.crit
		if hard: x *= S.crit_mult
	return {"amount": x, "crit": hard, "school": a.get("school", "physical")}

## Rage of a swing that landed, and of harm taken. hand "offhand": of the second great weapon, which gives half.
static func rage_swing(crit: bool, hand := "weapon") -> float:
	var r: Dictionary = Data.table("classes").warrior.rage
	var S := Sheet.stats()
	var secs: float = float(S.dps[2]) if hand == "weapon" else float(S.off[2]) * 0.5 if S.off else 0.0
	return float(r.swing) * secs * (float(r.crit) if crit else 1.0) * (1.0 + float(S.rage_swing) / 100.0)
static func rage_taken(amount: float) -> float:
	var S := Sheet.stats()
	return float(Data.table("classes").warrior.rage.taken) * amount / maxf(1.0, S.hp) * (1.0 + float(S.rage_taken) / 100.0)

static func charges_most() -> int:
	var n := numbers("m_discharge")
	return int(n.extra.most)

static func wait_shared() -> float:
	var C := Data.table("classes")
	return maxf(float(C.shared_least), float(C.shared) / (1.0 + float(Sheet.stats().haste) / 100.0))

# ---------------------------------------------------------------- what Combat plays itself

## A talent or a trinket's deed that is played by Combat: {} when he has it not, else its numbers: a talent's "v" and "w" and "dmg", what stands under `does` in its row, and "aura": what it lays, whole as Combat.lay wants it; a trinket's own ("dmg", "dot" reckoned from `per`). The list: docs/state/rules.md.
static func hook(id: String) -> Dictionary:
	var S := Sheet.stats()
	var p := Sheet.talent(id)
	if p > 0:
		var t: Dictionary = Talents.rows().get(id, {})
		if t.is_empty(): return {}
		var o := {"v": _nth(t.each, p), "w": _nth(t.get("also", [0.0]), p)}
		if t.has("per"): o.dmg = float(o[t.per]) * S.power
		o.merge(t.get("does", {}))
		if t.has("aura"):
			var a: Dictionary = {"name": t.name, "icon": t.icon, "school": "holy", "bad": false, "stacks": 1, "most": 1, "text": Talents.words(id)}
			a.merge(t.aura, true)
			if a.has("mods"): a.mods = _filled(a.mods, o.v)
			if a.has("mana_pct"):      # points each tick, as Combat.lay knows it ("power")
				a.power = S.mana * o.v / 100.0 * float(a.tick) / float(a.of)
				a.erase("mana_pct")
			o.aura = a
		return o
	for s: String in ["trinket1", "trinket2"]:
		if not Sheet.gear.has(s): continue
		var d: Dictionary = Data.table("trinkets").get(Sheet.gear[s].id, {}).get("does", {})
		if d.get("id", "") == id: return _worth(d)
	return {}

static func _nth(L: Array, p: int) -> float: return float(L[clampi(p, 1, L.size()) - 1])

static func _worth(d: Dictionary) -> Dictionary:
	var o := d.duplicate(true)
	if d.has("per"):
		o.dmg = float(d.per) * float(Sheet.stats().power)
		if d.has("tick") and not d.has("for"): o.dot = o.dmg / roundf(float(d.of) / float(d.tick))      # each bite
	return o

## The fire, frost or thunder on his weapon: {} or {"id", "name", "school", "dmg", "dot" ...}: flaming: a burn "dot" each "tick" for "of" s, one at a time; frozen: "harm" more as frost, "slow" for "of", "freeze" chance of "freeze_for" s, not more often than "every"; thundering: "chance" of "dmg" to "most" within "r".
## hand "offhand": that of the second great weapon.
static func element(hand := "weapon") -> Dictionary:
	var e: String = Sheet.gear.get(hand, {}).get("element", "")
	if e == "" or hand == "offhand" and Sheet.stats().off.is_empty(): return {}
	var o := _worth(Data.table("items").gear.elements[e])
	o.id = e
	return o

## What using a trinket or a potion does: {"wait", "shared", "heal", "mana" (points), "heal_pct", "mana_pct", "rage", "own": an aura whole, "dmg", ...}; {} when it cannot be used.
static func use_of(id: String) -> Dictionary:
	var t: Dictionary = Data.table("trinkets").get(id, {})
	var S := Sheet.stats()
	if t.has("use"):
		var o := _worth(t.use)
		if o.has("own"):
			var a := {"name": t.name, "icon": id, "school": "holy", "bad": false, "stacks": 1, "most": 1}
			a.merge(o.own, true)
			if a.has("shield_pct"): a.shield = roundf(S.hp * float(a.shield_pct) / 100.0)
			o.own = a
		return o
	var g: Dictionary = Data.table("goods").get(id, {})
	if not g.has("use"): return {}
	var u: Dictionary = g.use.duplicate(true)
	var l := float(g.level) + 5.0
	var more := 1.0
	if g.kind == "potion" and hook("scarab_brooch"):
		var b := hook("scarab_brooch")
		more += float(b.potion) / 100.0
		u.wait = float(u.wait) - float(b.wait)
	if u.has("heal_par"): u.heal = roundf(curve("par_hp", l) * float(u.heal_par) * more)
	if u.has("mana_par"): u.mana = roundf(curve("par_mana", l) * float(u.mana_par) * more)
	if u.has("aura"): u.aura = _brew(id, g, u)
	return u

## What an elixir lays on him, whole as Combat.lay wants it. "good": out of which bottle; "keeps": it stays through a save.
static func _brew(id: String, g: Dictionary, u: Dictionary) -> Dictionary:
	var a := {"name": g.name, "icon": Items.picture(g, id), "school": "nature", "bad": false, "stacks": 1, "most": 1, "of": float(u.lasts), "good": id}
	a.merge(u.aura, true)
	if a.has("stats") and a.stats.has("main_pct"):
		var st: Dictionary = a.stats.duplicate()
		st["strength_pct" if Sheet.cls == "warrior" else "intellect_pct"] = st.main_pct
		st.erase("main_pct")
		a.stats = st
	return a

## The little dragon's breath for the school its friend last cast: {"min", "max", "crit", "crit_mult", "every" (seconds from breath to breath), "range", "school", "lays": [auras for whom it strikes], "jump": {} or {"n", "r", "share"}}.
## One breath rolled: strike(dragon(school), whom, dice). {} when he has not befriended it.
static func dragon(school := "fire") -> Dictionary:
	if int(Sheet.known.get("m_dragon", 0)) <= 0: return {}
	var n := numbers("m_dragon")
	var sun := hook("sunfire")      # a dragon of flame: whatever she casts it breathes fire, and whom it breathes on takes more from all her fire
	if sun: school = "fire"
	var o := {"id": "m_dragon", "name": n.name, "icon": n.icon, "kind": "instant", "school": school, "min": n.goes.min, "max": n.goes.max, "crit": n.crit, "crit_mult": n.crit_mult, "ifs": [], "every": float(n.goes.every), "range": n.range, "lays": [], "jump": {}}
	var B: Dictionary = ability("m_dragon").breath.get(school, {})
	if B.has("jump"): o.jump = (B.jump as Dictionary).duplicate()
	if B.has("lays"):
		var a: Dictionary = {"name": n.name, "icon": n.icon, "school": school, "bad": true, "stacks": 1, "most": 1, "from": "m_dragon"}
		a.merge(B.lays, true)
		if a.has("share"):      # so much of the breath burns on
			a.dot = (float(o.min) + float(o.max)) * 0.5 * float(a.share) / roundf(float(a.of) / float(a.tick))
			a.erase("share")
		o.lays.append(a)
	if sun: o.lays.append({"id": "sunfire", "name": "Sunfire", "icon": "sunfire", "school": "fire", "bad": true, "stacks": 1, "most": 1, "from": "m_dragon", "of": o.every * 2.0, "takes": {"fire": float(sun.v) / 100.0}})
	return o

## What a plain blow, a spark or a spell cast over and over does a second, criticals not reckoned; the burn it keeps up is in it.
static func a_second(id: String) -> float:
	var n := numbers(id)
	if n.is_empty(): return 0.0
	var each: float = maxf(0.4, float(n.get("every", n.cast)))
	return (float(n.min) + float(n.max)) * 0.5 / each + (float(n.dot.total) / maxf(float(n.dot["for"]), each) if n.has("dot") else 0.0)
## The spell a magician casts over and over: of the three the one that does most a second with what she has.
static func basic_spell() -> String:
	var best := "m_fireball"
	for id: String in ["m_frostbolt", "m_thunderbolt"]: if Sheet.known.has(id) and a_second(id) > a_second(best): best = id
	return best

# ---------------------------------------------------------------- words

## Its text with the numbers in it.
static func words(id: String, rank := 0) -> String:
	var row := ability(id)
	if row.is_empty(): return ""
	var n := numbers(id, rank)
	var W: Dictionary = n.worth
	var f := {"dmg": span(n), "cost": num(n.cost), "gain": num(n.gain), "range": _short(n.range), "v": _short(float(n.get("v", 0.0)))}
	if n.kind == "swing": f.speed = _short(n.every)
	if n.has("off"): f.speed += ", and the other hand's {off} every {off_speed}".format({"off": span(n.off), "off_speed": _short(n.off.every)})
	if id == "m_wand":
		var basic := basic_spell()
		f.basic = ability(basic).name
		f.share = num(100.0 * a_second(id) / maxf(0.001, a_second(basic)))
	elif n.has("speed"): f.speed = _short(float(n.speed))
	if n.has("dot"):
		f.dot = num(n.dot.total)
		f.dot_for = _short(n.dot["for"])
		f.dot_is = float(n.dot.total)
	if n.has("slow"):
		f.slow = num(n.slow * 100.0)
		f.slow_for = _short(n["for"])
	for a: Dictionary in n.lays:
		if a.has("stun"): f.stun = _short(a.of)
		if a.has("root"): f.root = _short(a.of)
		if a.has("takes"): f.bleed = _short(float(a.takes.get("bleed", 0.0)) * 100.0)
	if n.has("aoe"):
		f.r = _short(n.aoe.r)
		f.most = str(n.aoe.most)
	if n.has("extra"):
		f.extra = num(n.extra.each)
		f.extra_is = float(n.extra.each)
		f.extra_all = num(n.extra.each * n.extra.most)
		f.extra_most = str(n.extra.most)
	if n.has("jump"): f.jump = str(n.jump.n)
	if n.has("under"): f.under = num(n.under * 100.0)
	if n.has("heal"): f.heal = num(n.heal)
	if n.has("shield"):
		f.shield = num(n.shield)
		f.shield_is = float(n.shield)
	if n.has("silence"): f.silence = _short(float(n.silence))
	if n.has("leech"): f.leech = num(float(n.leech) * 100.0)
	if n.has("len"): f.len = _short(float(n.len))
	if n.has("goes"):
		if n.goes.has("min"):
			f.goes = span(n.goes)
			f.goes_is = (n.goes.min + n.goes.max) * 0.5
		f.goes_for = _short(float(n.goes.get("of", 0.0)))
		f.goes_of = f.goes_for
		f.goes_r = _short(float(n.goes.get("r", 0.0)))
	if n.has("burst"):
		f.burst = span(n.burst)
		f.burst_is = (n.burst.min + n.burst.max) * 0.5
	if n.max > 0.0: f.dmg_is = (n.min + n.max) * 0.5
	var first := true      # the first of them says weapon damage, those after it only the numbers
	for q in RegEx.create_from_string("\\{(\\w+_is)\\}").search_all(str(row.text)):
		var k := q.get_string(1)
		if not f.get(k) is float: continue
		f[k] = is_weapon(f[k]) if n.kind == "swing" else _is(f[k], W, not first)
		first = false
	return str(row.text).format(f)

## "120 to 140", or one number where both are the same.
static func span(o: Dictionary) -> String:
	var a := num(o.min)
	var b := num(o.max)
	return a if a == b else a + " to " + b

## A number as it stands in a sentence: whole, 12 450 from ten thousand on.
static func num(x: float) -> String:
	var s := str(roundi(absf(x)))
	if s.length() > 4:
		var o := ""
		for i in s.length():
			if i > 0 and (s.length() - i) % 3 == 0: o += " "
			o += s[i]
		s = o
	return ("-" if x <= -0.5 else "") + s

## 5, 1.5, 0.25: no noughts at the end.
static func _short(x: float) -> String:
	var s := "%.2f" % x
	while s.contains(".") and (s.ends_with("0") or s.ends_with(".")): s = s.left(-1)
	return s

# ---------------------------------------------------------------- levels, mobs, pay

## From this level to the next.
static func xp_to(level: int) -> int:
	if level >= MAX_LEVEL: return 0
	var l := float(level)
	var x := line("minutes", l) * line("kills", l) * curve("mob_xp", l) / (1.0 - _c("quest_share"))
	var by := 5.0 if x < 500.0 else 25.0 if x < 5000.0 else 100.0
	return int(roundf(x / by) * by)

## So many mobs of his level he fells in a level, about (the rest of it comes from quests).
static func kills_in(level: int) -> float: return line("minutes", float(level)) * line("kills", float(level)) / _c("experience", 1.0)

## What one ordinary mob of a level gives him; the rank: "", "elite", "rare", "boss". Sheet multiplies it by how heavy the mob is (weight).
static func xp_for(mob_level: int, hero_level: int, rank := "") -> int:
	var d := mob_level - hero_level
	var x := curve("mob_xp", float(mob_level)) * float(_rank(rank).get("xp", 1.0))
	if d > 0: x *= 1.0 + _c("xp_up") * float(mini(d, 5))
	else:
		var D: Array = Data.table("curves").xp_down
		x *= float(D[mini(-d, D.size() - 1)])
	return roundi(x * _c("experience", 1.0))

## How much of an ordinary mob one is worth: heavy ones more, one of a pack less.
static func weight(id: String) -> float:
	var r := _row(id)
	return sqrt(float(r.get("hp", 1.0)) * float(r.get("dmg", 1.0))) if r.get("rank", "") != "boss" else 1.0

## What a quest gives. size 1: an ordinary one ("fell eight"), 0.5: a word brought, 1.6: a boss.
static func quest_xp(level: int, size := 1.0) -> int: return int(roundf(float(xp_to(mini(level, MAX_LEVEL - 1))) * _c("quest_level_share") * size / 5.0) * 5.0)
static func quest_coins(level: int, size := 1.0) -> int: return roundi(coins(level) * 6.0 * size)
## What one mob of a level has on it, about. Prices are said in this.
static func coins(level: int) -> float: return curve("coins", float(level))
## What a trainer asks for a rank learnt at a level.
static func learn_cost(level: int) -> int: return roundi(coins(level) * _c("learn_kills"))

static func _rank(rank: String) -> Dictionary: return Data.table("curves").rank.get(rank, {})
static func _row(id: String) -> Dictionary:
	var r: Dictionary = Data.table("mobs").get(id, {})
	return r if r else Data.table("bosses").get(id, {})

static var _mobs := {}
## What a mob of that level has: its row in data/mobs.json or bosses.json with "hp", "dmg" (one plain swing before armour, on the mean; roll it by `spread`), "armour" (points), "xp", "coins" for the level. rank "": the row's own.
static func mob(id: String, level: int, rank := "") -> Dictionary:
	var key := "%s:%d:%s" % [id, level, rank]
	if _mobs.has(key): return _mobs[key]
	var r := _row(id)
	if rank == "": rank = r.get("rank", "")
	var K := _rank(rank)
	var l := float(level)
	var swing := float(r.get("swing", 2.0))
	var o := r.duplicate(true)
	var held := minf(0.6, float(r.get("armour", 0.0)) * float(K.get("armour", 1.0)))
	o.merge({"id": id, "level": level, "rank": rank, "swing": swing, "spread": 0.15,
		"hp": roundf(curve("mob_hp", l) * float(r.get("hp", 1.0)) * float(K.get("hp", 1.0))),
		"dmg": curve("mob_dps", l) * float(r.get("dmg", 1.0)) * float(K.get("dmg", 1.0)) * swing,
		"armour": curve("armour_k", l) * held / (1.0 - held),
		"xp": roundi(curve("mob_xp", l) * float(K.get("xp", 1.0)) * weight(id) * _c("experience", 1.0)),
		"coins": roundi(coins(level) * float(K.get("coins", 1.0)) * _c("falls", 1.0))}, true)
	if rank == "boss":
		var more := boss_more(id, level)
		o.hp = roundf(o.hp * more.hp)
		o.dmg *= float(more.blows)
		o.patience = float(more.patience)
	_mobs[key] = o
	return o

## What a boss has more, since one who comes to it has his points and plays them: {"hp": times, "blows": times, "patience": seconds until it grows angry}. In curves.json, boss_more; mob() has it in already.
static func boss_more(id: String, level: int) -> Dictionary:
	var B: Dictionary = Data.table("curves").boss_more
	var o := {"hp": 1.0, "blows": 1.0, "patience": float(B.patience_below)}
	if level < int(B.from): return o
	o = {"hp": minf(float(B.most), 1.0 + float(B.level) * (level - float(B.over))), "blows": float(B.blows), "patience": float(B.patience)}
	o.merge(B.own.get(id, {}), true)
	return o
