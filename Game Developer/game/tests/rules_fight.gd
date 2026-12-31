extends RefCounted
## A fight in numbers only, for the balance bot (rules_sim.gd): the hero as Sheet has him against mobs out of Rules.mob, on a line of metres, every blow rolled and reckoned by the same functions Combat uses.
## He plays as a sensible person: charges in, keeps his bleed or burn up, spends what he has, drinks when it is late. `hand`: how many of the told blows he steps out of (0 to 1).

const DT := 0.1

class Mob1 extends RefCounted:
	var u := Unit.new()
	var m := {}
	var d := 0.0                    ## metres from him
	var next := 0.0                 ## until its next swing
	var told: Array = []            ## [{"left", "every", "x"}]: its specials
	var act := 0

var hero := Unit.new()
var dice := RandomNumberGenerator.new()
var hand := 0.67
var tree := ""
var foes: Array[Mob1] = []
var t := 0.0                        ## the fight's time
var clock := 0.0                    ## time of all fights: waits run on it
var waits := {}                     ## ability -> when it is ready
var gcd := 0.0
var busy := 0.0                     ## he steps aside, or runs
var casting := {}
var swing := 0.0
var swing2 := 0.0                   ## the second great weapon's
var phoenix := {}                   ## the wild one: {"f": whom it strikes, "next": until its next strike}
var charges := 0
var icicles := 0
var streak := 0
var instant := false
var free_blow := false
var going: Array[Dictionary] = []   ## what goes on by itself
var moved := false
var boss := false
var all_out := false                ## great skills with long waits too
var potions := 0
var potion_at := 0.0
var potion := ""
var par := 0.0                      ## so strong he thinks he is when he chooses a skill; 0: as strong as he is. With it two of unlike strength play alike and can be compared
var brews: Array = []               ## elixirs at work: goods' ids
var does := {}                      ## what his trinkets do by themselves: {id: true}
var uses: Array[String] = []        ## and those he uses
var last := ""                      ## the skill before this one (the hollow star)
var unlike := {}
var school := "fire"                ## the dragon's: of what he last cast
var breath := 2.4                   ## it goes only for one who is in the fight already, and has to fly there
var wisp := 0.0
var still := 0.0

# counted
var dealt := 0.0
var taken := 0.0
var healed := 0.0
var sure := false                   ## he fights on under nought (the fitting of bosses)
var blows := 0
var drunk := 0
var by_skill := {}

func _init(seed_: int) -> void:
	dice.seed = seed_
	hero.id = "hero"
	hero.foe = false
	Combat.hero = hero
	fresh()

## Whole again: before a new chain of fights.
func fresh() -> void:
	hero.auras.clear()
	hero.level = Sheet.level
	Sheet.trial_charges = 0
	does = {}
	uses.clear()
	for s: String in ["trinket1", "trinket2"]:
		if not Sheet.gear.has(s): continue
		var row: Dictionary = Data.table("trinkets").get(Sheet.gear[s].id, {})
		if row.has("does"): does[row.does.id] = true
		if row.has("use"): uses.append(Sheet.gear[s].id)
	Sheet.stale()
	for b: String in brews: _lay(hero, Rules.use_of(b).aura)
	charges = 0
	waits.clear()
	going.clear()
	casting = {}
	icicles = 0
	for b: String in ["w_war_cry", "m_kindled_mind"]: if Sheet.known.has(b): for a: Dictionary in Rules.numbers(b).own: _lay(hero, a)
	var S := Sheet.stats()
	hero.hp_max = S.hp
	hero.hp = S.hp
	hero.power_max = 100.0 if Sheet.cls == "warrior" else S.mana
	hero.power = 0.0 if Sheet.cls == "warrior" else S.mana
	hero.shield = 0.0

func foe(id: String, level: int, rank := "", at := 24.0) -> void:
	var f := Mob1.new()
	f.m = Rules.mob(id, level, rank)
	f.u.id = id
	f.u.level = level
	f.u.rank = f.m.rank
	f.u.hp_max = f.m.hp
	f.u.hp = f.m.hp
	f.d = at
	f.next = 0.3 + dice.randf() * 0.5
	if f.m.has("special") and float(f.m.special.x) > 0.0: f.told.append({"left": float(f.m.special.every) * dice.randf_range(0.35, 0.65), "every": float(f.m.special.every), "x": float(f.m.special.x)})
	for q: Dictionary in f.m.get("moves", []): if float(q.x) > 0.0: f.told.append({"left": float(q.every) * dice.randf_range(0.4, 1.0), "every": float(q.every), "x": float(q.x)})
	foes.append(f)

## The fight to its end: {"won", "t", "lost" (share of his health taken from him), "blows"}.
func run(most := 60.0) -> Dictionary:
	t = 0.0
	dealt = 0.0
	taken = 0.0
	healed = 0.0
	blows = 0
	drunk = 0
	by_skill = {}
	busy = 0.0
	gcd = 0.0
	swing = 0.0
	swing2 = 0.0
	phoenix = {}
	casting = {}
	moved = false
	breath = 2.4
	wisp = 0.0
	still = 0.0
	last = ""
	unlike = {}
	while t < most and (hero.hp > 0.0 or sure) and not foes.is_empty(): step()
	return {"won": hero.hp > 0.0 and foes.is_empty(), "t": t, "lost": taken / hero.hp_max, "blows": blows, "left": hero.hp / hero.hp_max, "power": hero.power / maxf(1.0, hero.power_max), "drunk": drunk}

## Between two fights: he walks on, breathes, eats or drinks when he is low. Gives the seconds.
func between(walk := 7.0) -> float:
	var S := Sheet.stats()
	var s := walk
	var calm := maxf(0.0, walk - float(S.regen.calm_after))
	hero.hp = minf(hero.hp_max, hero.hp + S.hp * float(S.regen.calm) * calm)
	if Sheet.cls == "magician": hero.power = minf(S.mana, hero.power + S.mana * float(S.regen.mana_calm) * calm)
	else: hero.power = maxf(0.0, hero.power - 1.6 * calm)
	while hero.hp < hero.hp_max * 0.65 or Sheet.cls == "magician" and hero.power < S.mana * 0.45:      # he sits down
		s += 1.0
		hero.hp = minf(hero.hp_max, hero.hp + S.hp * (float(S.regen.calm) + 0.07))
		if Sheet.cls == "magician": hero.power = minf(S.mana, hero.power + S.mana * (float(S.regen.mana_calm) + 0.07))
	clock += s
	_age(hero, s)
	going.clear()
	foes.clear()
	return s

# ---------------------------------------------------------------- a tenth of a second

func step() -> void:
	t += DT
	clock += DT
	var S := Sheet.stats()
	var mage := Sheet.cls == "magician"
	if mage: hero.power = minf(S.mana, hero.power + S.mana * float(S.regen.mana_fight) * DT)
	_auras(hero)
	for f in foes: _auras(f.u)
	_going()
	_dead()
	if foes.is_empty(): return
	_dragon()
	_trinkets()
	_dead()
	if foes.is_empty(): return
	_wild()
	_stand(mage)
	gcd -= DT
	busy -= DT
	swing -= DT
	swing2 -= DT
	for f in foes: _foe(f)
	if hero.hp <= 0.0 and not sure or foes.is_empty(): return
	_save_himself(S)
	if _has(hero, "still"): return
	# nearest first
	var f0 := foes[0]
	for f in foes: if f.d < f0.d or f.d == f0.d and f.u.hp < f0.u.hp: f0 = f
	if mage: _mage(f0, S)
	else: _warrior(f0, S)
	_dead()

func _has(u: Unit, key: String) -> bool:
	for a in u.auras: if a.has(key): return true
	return false

func _foe(f: Mob1) -> void:
	if f.u.hp <= 0.0: return
	var held := false
	var rooted := false
	var slow := 0.0
	for a in f.u.auras:
		if a.has("stun"): held = held or f.u.rank != "boss"
		if a.get("root", false): rooted = rooted or f.u.rank != "boss"
		slow = maxf(slow, float(a.get("slow", 0.0)))
	if f.u.rank == "boss": slow *= 0.5
	if held: return
	var reach := float(f.m.reach)
	var act := {"quick": 1.0, "dmg": 1.0}
	for a: Dictionary in f.m.get("acts", []): if f.u.share() <= float(a.at): act = a
	if f.d > reach:
		if not rooted: f.d = maxf(reach * 0.9, f.d - float(f.m.run) * (1.0 - slow) * DT)
		if reach < 10.0: return
	for q: Dictionary in f.told:
		q.left -= DT * float(act.quick)
		if q.left <= 0.0:
			q.left = q.every
			f.next = maxf(f.next, 1.0)
			if dice.randf() < hand: busy = maxf(busy, 0.8)      # he steps out of it
			else: _struck(f, float(f.m.dmg) * float(q.x) * float(act.dmg), true)
	f.next -= DT * float(act.quick)
	if f.next <= 0.0:
		f.next = f.m.swing
		if boss and Sheet.cls == "magician" and reach < 10.0 and dice.randf() < 0.55: busy = maxf(busy, 0.5)      # he keeps moving before a boss
		else: _struck(f, float(f.m.dmg) * float(act.dmg) * dice.randf_range(0.85, 1.15), reach > 10.0)

func _struck(f: Mob1, x: float, spell: bool) -> void:
	var near := 0
	for o in foes: if o.d < 8.0: near += 1
	var by := "physical" if f.m.way not in ["caster"] else "shadow"
	var r := Rules.against(x, {"school": by, "near": near, "spell": spell}, f.u, hero, dice)
	var a: float = r.amount
	if float(r.blocked) > 0.0:
		var h := Rules.hook("bulwark")
		if h: _heal(hero.hp_max * h.v / 100.0)
		h = Rules.hook("reprisal")
		if h: _lay(hero, {"id": "reprisal", "of": 8.0, "stacks": 1, "most": 1, "mods": [{"to": "w_shield_slam", "what": "harm", "how": "%", "v": h.v}]})
	if not spell:
		var h := Rules.hook("thorns")
		if h: _deal(f, {"amount": x * h.v / 100.0, "crit": false, "school": "holy"}, {"id": "thorns"})
		h = Rules.hook("flameskin")
		if h: _lay(f.u, {"id": "flameskin", "of": 4.0, "tick": 1.0, "dot": h.dmg / 4.0, "school": "fire", "stacks": 1, "most": 1})
	if _has(hero, "throws"): _deal(f, {"amount": x, "crit": false, "school": "holy"}, {"id": "w_aegis"})
	if hero.shield > 0.0:
		var s := minf(hero.shield, a)
		hero.shield -= s
		a -= s
	taken += a
	hero.hp -= a
	if Sheet.cls == "warrior": hero.power = minf(100.0, hero.power + Rules.rage_taken(a))

	if does.has("gloop_guard"):
		var G := Rules.hook("gloop_guard")
		if hero.share() * 100.0 < float(G.under) and hero.hp > 0.0 and float(waits.get("gloop_guard", 0.0)) <= clock:
			waits["gloop_guard"] = clock + float(G.every)
			_lay(hero, {"id": "gloop_guard", "of": float(G.of), "shield": hero.hp_max * float(G.shield_pct) / 100.0, "stacks": 1, "most": 1})
	if does.has("rime_mirror"):
		var R := Rules.hook("rime_mirror")
		if a > hero.hp_max * float(R.over) / 100.0 and float(waits.get("rime_mirror", 0.0)) <= clock:
			waits["rime_mirror"] = clock + float(R.every)
			for o in foes: if o.d < float(R.r): _lay(o.u, {"id": "rime_mirror", "of": float(R.freeze), "stun": true, "root": true, "frozen": true, "stacks": 1, "most": 1})

# ---------------------------------------------------------------- the little dragon and the trinkets (src/combat/dawnling.gd, extras.gd)

func _dragon() -> void:
	if not Sheet.known.has("m_dragon") or dealt + taken <= 0.0: return
	breath -= DT
	if breath > 0.0: return
	var B := Rules.dragon(school)
	breath = float(B.every)
	var f := _nearest()
	_deal(f, Rules.strike(B, f.u, dice), {"id": "m_dragon", "proc": true})
	for a: Dictionary in B.lays: if f.u.hp > 0.0: _lay(f.u, a)
	if B.jump.is_empty(): return
	var left := int(B.jump.n)
	for o in foes:
		if o == f or left <= 0 or absf(o.d - f.d) > float(B.jump.r): continue
		left -= 1
		var was := o.u.hp
		_deal(o, Rules.strike(B, o.u, dice, "", 0.0, float(B.jump.share)), {"id": "m_dragon", "proc": true})
		_overload(o, was)

func _par(S: Dictionary) -> float: return par if par > 0.0 else float(S.power)

func _nearest() -> Mob1:
	var f0 := foes[0]
	for f in foes: if f.d < f0.d: f0 = f
	return f0

func _proc(f: Mob1, x: float, id: String, of: String) -> void: _deal(f, {"amount": x, "crit": false, "school": of}, {"id": id, "proc": true})

func _trinkets() -> void:
	if does.is_empty() and uses.is_empty(): return
	var f := _nearest()
	if does.has("wisp"):
		var W := Rules.hook("wisp")
		wisp += DT
		if wisp >= float(W.every) and f.d < float(W.r):
			wisp = 0.0
			_proc(f, W.dmg, "wisp", "nature")
	if does.has("acorn_root"):
		var A := Rules.hook("acorn_root")
		var goes := busy > 0.0 or Sheet.cls == "warrior" and f.d > 2.6 or boss and dice.randf() < DT * (2.0 if Sheet.cls == "warrior" else 0.9)      # a boss keeps him going: in the real game he stood rooted for a hundredth of the fight, she for a sixth
		still = 0.0 if goes else still + DT
		if goes: hero.auras = hero.auras.filter(func(a: Dictionary) -> bool: return a.id != "acorn_root")
		elif still >= float(A.still) and hero.aura("acorn_root").is_empty(): _lay(hero, {"id": "acorn_root", "of": 300.0, "tick": 1.0, "heal_pct": float(A.heal_pct), "stacks": 1, "most": 1, "mods": [{"to": "all", "what": "harm", "how": "%", "v": float(A.harm)}]})
		if goes or still - float(A.still) < DT: Sheet.stale()
	if not (boss or all_out): return
	for id in uses:
		if float(waits.get(id, 0.0)) > clock or f.d > 20.0: continue
		var u := Rules.use_of(id)
		match u.id:
			"honey_jar", "frozen_tear": if hero.share() > 0.7: continue
			"sprite_dust": if hero.power > hero.power_max * 0.5: continue
			"sands": if waits.keys().filter(func(k: String) -> bool: return waits[k] > clock + 5.0 and Sheet.known.has(k) and float(Rules.numbers(k).cd) <= float(u.under)).size() < 3: continue
		waits[id] = clock + float(u.wait)
		if u.has("own"): _lay(hero, u.own)
		match u.id:
			"honey_jar": _lay(hero, {"id": "honey_jar", "of": float(u.of), "tick": 1.0, "heal_pct": float(u.heal_pct) / float(u.of), "stacks": 1, "most": 1})
			"sprite_dust": hero.power = minf(hero.power_max, hero.power + (float(u.rage) if Sheet.cls == "warrior" else hero.power_max * float(u.mana_pct) / 100.0))
			"sands": for k: String in waits.keys(): if Sheet.known.has(k) and float(Rules.numbers(k).cd) <= float(u.under): waits.erase(k)
			"volley": going.append({"id": "volley", "left": float(u.shots) * float(u.every) + 0.4, "next": 0.4, "every": float(u.every), "raw": u.dmg, "r": 40.0, "most": 10, "school": "fire"})

## A skill that is not the one before it.
func _star(id: String) -> float: return 1.0 + float(Rules.hook("hollow_star").harm) / 100.0 if does.has("hollow_star") and unlike.get(id, false) else 1.0

func _heal(x: float) -> void:
	healed += x
	hero.hp = minf(hero.hp_max, hero.hp + x)

func _auras(u: Unit) -> void:
	var gone := false
	for a in u.auras:
		a.left -= DT
		if a.has("tick"):
			a.next -= DT
			if a.next <= 0.0:
				a.next += float(a.tick)
				if a.has("dot"):
					var f := _of(u)
					if f:
						_deal(f, Rules.bite(a, dice), {"id": a.id, "dot": true, "bleed": a.get("bleed", false)})
						if a.get("school", "") == "fire":
							var h := Rules.hook("ember_heart")
							if h: hero.power = minf(hero.power_max, hero.power + hero.power_max * h.v / 100.0)
				if a.has("heal_pct"): _heal(hero.hp_max * float(a.heal_pct) / 100.0)
		if a.left <= 0.0:
			gone = true
			var part: float = (float(a.tick) - float(a.next)) / float(a.tick) if a.has("dot") else 0.0      # the last bite of a burn may be a part of one
			if part > 0.06 and _of(u): _deal(_of(u), Rules.bite(a, dice, part), {"id": a.id, "dot": true, "bleed": a.get("bleed", false)})
	if gone:
		if u == hero: for a in u.auras: if a.left <= 0.0 and a.has("shield"): hero.shield = 0.0
		u.auras = u.auras.filter(func(a: Dictionary) -> bool: return a.left > 0.0)
		if u == hero: Sheet.stale()

func _age(u: Unit, s: float) -> void:
	for a in u.auras: a.left -= s
	u.auras = u.auras.filter(func(a: Dictionary) -> bool: return a.left > 0.0 or a.of > 200.0)
	Sheet.stale()

func _of(u: Unit) -> Mob1:
	for f in foes: if f.u == u: return f
	return null

func _lay(u: Unit, a: Dictionary) -> void:
	for o in u.auras:
		if o.id != a.id: continue
		o.stacks = mini(int(a.get("most", 1)), int(o.get("stacks", 1)) + 1)
		o.left = a.of
		if a.has("dot"): o.dot = a.dot
		if a.has("shield"): hero.shield = a.shield
		if u == hero: Sheet.stale()
		return
	var n := a.duplicate(true)
	n.left = float(n.of)
	n.stacks = 1
	if n.has("tick"): n.next = float(n.tick)
	if n.has("shield"): hero.shield = float(n.shield)
	u.auras.append(n)
	if u == hero: Sheet.stale()

func _dead() -> void:
	for i in range(foes.size() - 1, -1, -1):
		if foes[i].u.hp > 0.0: continue
		var f := foes[i]
		foes.remove_at(i)
		var h := Rules.hook("executioner")
		if h and float(waits.get("executioner", 0.0)) <= clock:
			waits["executioner"] = clock + float(h.every)
			_lay(hero, h.aura)
		h = Rules.hook("conflagration")
		if h and Rules.is_so(f.u, "burning"): for o in foes: if o.d < 10.0: _deal(o, {"amount": f.u.hp_max * h.v / 100.0, "crit": false, "school": "fire"}, {"id": "conflagration"})

func _deal(f: Mob1, r: Dictionary, how: Dictionary) -> void:
	if f.u.hp <= 0.0: return
	how.school = r.school
	var a: float = Rules.against(r.amount, how, hero, f.u).amount
	a = minf(a, f.u.hp)
	f.u.hp -= a
	dealt += a
	by_skill[how.id] = float(by_skill.get(how.id, 0.0)) + a
	var S := Sheet.stats()
	if S.leech > 0.0: _heal(a * S.leech / 100.0)
	if r.school == "frost" and Sheet.talent("cold_blood") > 0:
		var h := Rules.hook("cold_blood")
		if dice.randf() * 100.0 < float(h.chance): _lay(hero, h.aura)
	if r.crit and not how.get("dot", false) and not how.get("proc", false): _critical(f, r, how, a)

## The wild phoenix strikes its target for what a Fireball does, until it falls.
func _wild() -> void:
	if phoenix.is_empty(): return
	if phoenix.f.u.hp <= 0.0 or not phoenix.f in foes:
		phoenix = {}
		return
	phoenix.next -= DT
	if phoenix.next > 0.0: return
	phoenix.next += float(Rules.hook("heart_of_the_phoenix").every)
	_deal(phoenix.f, Rules.strike(Rules.numbers("m_fireball"), phoenix.f.u, dice), {"id": "wild_phoenix", "proc": true})

## Grounded: as long as she does not step aside.
func _stand(mage: bool) -> void:
	if not mage or Sheet.talent("grounded") <= 0: return
	var on := not hero.aura("grounded").is_empty()
	if busy > 0.0 and on:
		hero.auras = hero.auras.filter(func(a: Dictionary) -> bool: return a.id != "grounded")
		Sheet.stale()
	elif busy <= -0.5 and not on: _lay(hero, Rules.hook("grounded").aura.merged({"of": 9999.0}, true))

## A thunder spell has jumped to this one: a bolt from the sky besides, now and then.
func _overload(f: Mob1, was: float) -> void:
	var h := Rules.hook("static_overload")
	if h and f.u.hp > 0.0 and dice.randf() * 100.0 < h.v: _proc(f, (was - f.u.hp) * h.w / 100.0, "static_overload", "thunder")

func _critical(f: Mob1, r: Dictionary, how: Dictionary, a: float) -> void:
	if does.has("venom"):
		var V := Rules.hook("venom")
		_lay(f.u, {"id": "venom", "of": float(V.of), "tick": float(V.tick), "dot": float(V.dot), "most": int(V.most), "school": "nature", "stacks": 1})
	if Sheet.cls == "warrior":
		var h := Rules.hook("bloodthirst")
		if h: _heal(hero.hp_max * h.v / 100.0)
		h = Rules.hook("battle_trance")
		if h and dice.randf() * 100.0 < h.v: free_blow = true
		h = Rules.hook("frenzy")
		if h: _lay(hero, {"id": "frenzy", "of": 8.0, "stacks": 1, "most": 1, "stats": {"swing_haste": h.v}})
		h = Rules.hook("weapon_lore")
		if h and Sheet.holds("axe"): _lay(f.u, {"id": "weapon_lore", "of": 6.0, "tick": 2.0, "dot": a * h.w / 300.0, "bleed": true, "school": "physical", "stacks": 1, "most": 1})

# ---------------------------------------------------------------- what he can do

func can(id: String) -> bool:
	if not Sheet.known.has(id): return false
	var n := Rules.numbers(id)
	if float(waits.get(id, 0.0)) > clock: return false
	if n.shared and gcd > 0.0: return false
	if n.has("needs") and not Sheet.holds(n.needs): return false
	return hero.power >= float(n.cost) or id == "w_crushing_blow" and free_blow

func use(id: String, f: Mob1) -> bool:
	if not can(id): return false
	var n := Rules.numbers(id)
	if n.shared: gcd = Rules.wait_shared()
	var c: float = n.cast
	if id == "m_fireball" and instant:
		c = 0.0
		instant = false
	if n.kind == "channel" and Sheet.cls == "magician": casting = {"id": id, "left": float(n.goes.of), "f": f, "channel": true}
	elif c > 0.0:
		casting = {"id": id, "left": c, "f": f}
		return true
	_land(id, f)
	return true

func _land(id: String, f: Mob1) -> void:
	var n := Rules.numbers(id)
	blows += 1
	unlike[id] = last != "" and last != id
	last = id
	if n.school in ["fire", "frost", "thunder"]: school = n.school
	if does.has("zite_wave") and n.great:
		var Z := Rules.hook("zite_wave")
		for o: Mob1 in foes.duplicate(): if o.d < float(Z.r): _proc(o, Z.dmg, "zite_wave", "holy")
		_heal(hero.hp_max * float(Z.heal_pct) / 100.0)
	if does.has("ember_ground") and id in Rules.hook("ember_ground").of:
		var E := Rules.hook("ember_ground")
		going.append({"id": "ember_ground", "left": float(E["for"]) + 0.05, "next": float(E.tick), "every": float(E.tick), "raw": E.dmg, "r": 40.0, "most": 10, "school": "fire"})
	if does.has("pearl"):
		var P := Rules.hook("pearl")
		if Sheet.cls == "warrior": _heal(hero.hp_max * float(P.rage_heal_pct) * (minf(hero.power, float(n.cost) + float(n.extra.most)) if id == "w_headsman" else float(n.cost)) / 100.0)
		elif id == "m_discharge": _heal(hero.hp_max * float(P.charge_heal_pct) * charges / 100.0)
	if id == "w_crushing_blow" and free_blow: free_blow = false
	else: hero.power -= float(n.cost)
	hero.power = minf(hero.power_max, hero.power + float(n.gain))
	if float(n.cd) > 0.0: waits[id] = clock + float(n.cd)
	for a: Dictionary in n.own: _lay(hero, a)
	var hit: Array[Mob1] = []
	if n.aim in ["foe"] and not n.has("aoe"): hit = [f]
	elif n.has("aoe"):
		var r: float = n.aoe.r
		for o in ([f] as Array[Mob1]) + foes.filter(func(q: Mob1) -> bool: return q != f):
			if hit.size() >= int(n.aoe.most): break
			if n.aim == "round" and o.d > r or n.aim != "round" and absf(o.d - f.d) > r: continue
			hit.append(o)
	var add := 0.0
	match id:
		"w_headsman":
			var more := minf(hero.power, n.extra.most)
			add = more * n.extra.each
			hero.power -= more
		"m_discharge":
			add = charges * n.extra.each
			var most := Rules.charges_most()
			if charges >= most:
				var h := Rules.hook("thunderhead")
				if h: _deal(f, {"amount": h.dmg * (n.crit_mult if dice.randf() * 100.0 < n.crit else 1.0), "crit": false, "school": "thunder"}, {"id": "thunderhead"})
				h = Rules.hook("eye_of_the_storm")
				charges = floori(charges * h.v / 100.0) if h else 0
			else: charges = 0
			Sheet.trial_charges = charges
		"m_overload":
			charges = Rules.charges_most()
			Sheet.trial_charges = charges
		"m_fireball":
			var h := Rules.hook("heart_of_the_phoenix")
			if h and phoenix.is_empty() and f.u.share() * 100.0 < h.w and dice.randf() * 100.0 < h.v: phoenix = {"f": f, "next": float(h.every) * 0.5}
	var before := dealt
	if float(n.max) > 0.0:
		var share := 1.0
		for o in hit:
			var full := o.u.hp
			for k in int(n.get("hits", 1)):
				var r := Rules.strike(n, o.u, dice, "", add, share * _star(id))
				var was := o.u.hp
				_deal(o, r, {"id": id})
				if n.has("leech"): _heal((was - o.u.hp) * float(n.leech))
				if n.has("jump") and r.crit:
					var left := int(n.jump.n)
					for q in foes:
						if q != o and left > 0 and absf(q.d - o.d) < n.jump.r:
							left -= 1
							var q0 := q.u.hp
							_deal(q, Rules.strike(n, q.u, dice, "", 0.0, n.jump.share), {"id": id})
							_overload(q, q0)
				if n.school == "fire":
					streak = streak + 1 if r.crit else 0
					var h := Rules.hook("hot_streak")
					if h and streak >= 2:
						streak = 0
						if dice.randf() * 100.0 < h.v: instant = true
			share *= float(n.get("aoe", {}).get("fall", 1.0))
			if id == "m_chain_lightning" and o != f: _overload(o, full)
	if n.main and not hero.aura("executioner").is_empty():      # used up by it
		_heal((dealt - before) * float(Rules.hook("executioner").w) / 100.0)
		hero.auras = hero.auras.filter(func(a: Dictionary) -> bool: return a.id != "executioner")
		Sheet.stale()
	for o in hit: for a: Dictionary in n.lays: if o.u.hp > 0.0: _lay(o.u, a)
	if n.has("charges"):
		var c := int(n.charges) * (hit.size() if n.get("charge_each", false) else 1)
		var h := Rules.hook("static_field")
		if h and dice.randf() * 100.0 < h.v: c += 1
		charges = mini(Rules.charges_most(), charges + c)
		Sheet.trial_charges = charges
	match id:
		"m_frostbolt", "m_ice_lance":
			var h := Rules.hook("icicles")
			if h:
				if icicles > 0: _deal(f, {"amount": icicles * h.dmg * (n.crit_mult if dice.randf() * 100.0 < n.crit else 1.0), "crit": false, "school": "frost"}, {"id": "icicles"})
				icicles = int(h.v) if id == "m_frostbolt" else 0
		"m_cinderbrand":
			var left := int(n.get("more", 0))
			for o in foes:
				if o != f and left > 0:
					left -= 1
					_lay(o.u, n.lays[0])
		"m_wildfire":
			for a in f.u.auras: if a.has("dot") and a.get("school", "") == "fire": for o in hit: if o != f: _lay(o.u, a)
		"w_cyclone":
			var h := Rules.hook("gorestorm")
			if h and Sheet.known.has("w_open_wounds"): for o in hit: if dice.randf() * 100.0 < h.v: _lay(o.u, Rules.numbers("w_open_wounds").lays[0])
		"w_earthshaker":
			var h := Rules.hook("aftershock")
			if h: going.append({"id": "aftershock", "left": 5.0, "next": 1.0, "every": 1.0, "raw": h.dmg, "r": 7.0, "most": 10})
		"w_shield_slam":
			hero.auras = hero.auras.filter(func(a: Dictionary) -> bool: return a.id != "reprisal")
			Sheet.stale()
		"m_frost_ring":
			var h := Rules.hook("absolute_zero")
			if h: going.append({"id": "absolute_zero", "left": 3.05, "next": 3.0, "every": 9.0, "raw": h.dmg, "r": 10.0, "most": 12, "school": "frost"})
		"m_wellspring": hero.power = minf(hero.power_max, hero.power + hero.power_max * 0.6)
	if n.has("goes") and n.goes.has("min") and not n.goes.has("on"):
		var g: Dictionary = n.goes
		going.append({"id": id, "left": float(g.of) + 0.05, "next": float(g.every), "every": float(g.every), "r": float(g.r), "most": int(g.most), "n": int(g.get("n", 1)), "lays": n.lays})
	if n.has("burst"): going.append({"id": id, "left": float(n.goes.of) + 0.1, "next": float(n.goes.of), "every": 99.0, "r": float(n.burst.r), "most": int(n.burst.most), "part": "burst"})
	if Sheet.cls == "warrior":
		var h := Rules.hook("rampage")
		if h and not hit.is_empty(): _lay(hero, {"id": "rampage", "of": 5.0, "most": 5, "stacks": 1, "mods": [{"to": "all", "what": "harm", "how": "%", "v": h.v}]})

func _going() -> void:
	for g in going:
		g.left -= DT
		g.next -= DT
		if g.next > 0.0: continue
		g.next += float(g.every)
		var n: Dictionary = {} if g.has("raw") else Rules.numbers(g.id)
		for k in int(g.get("n", 1)):
			var left := int(g.most)
			for f in foes:
				if left <= 0 or f.u.hp <= 0.0: continue
				if Sheet.cls == "warrior" and g.id != "w_ancestors" and f.d > float(g.r): continue
				left -= 1
				if g.has("raw"): _deal(f, {"amount": g.raw, "crit": false, "school": g.get("school", "physical")}, {"id": g.id})
				else:
					_deal(f, Rules.strike(n, f.u, dice, g.get("part", "goes"), 0.0, _star(g.id)), {"id": g.id})
					for a: Dictionary in g.get("lays", []): _lay(f.u, a)
					if g.id == "m_blizzard":
						var h := Rules.hook("avalanche")
						if h and dice.randf() * 100.0 < h.v: _lay(f.u, {"id": "avalanche", "of": 2.0, "root": true, "frozen": true, "stacks": 1, "most": 1})
	going = going.filter(func(g: Dictionary) -> bool: return g.left > 0.0)

func _save_himself(S: Dictionary) -> void:
	var s := hero.share()
	hero.hp_max = S.hp
	var hard := boss or foes.size() > 1 or all_out
	if s < 0.5 and can("w_second_wind"): use("w_second_wind", foes[0])
	if s < 0.55 and hard and can("w_iron_skin"): use("w_iron_skin", foes[0])
	elif s < 0.45 and can("w_aegis"): use("w_aegis", foes[0])
	if s < 0.3 and hard and can("m_crystal_tomb"): use("m_crystal_tomb", foes[0])
	if potions > 0 and clock >= potion_at and (s < 0.4 or Sheet.cls == "magician" and boss and s < 0.55):
		var u := Rules.use_of(potion)
		potion_at = clock + float(u.wait)
		potions -= 1
		drunk += 1
		_heal(float(u.heal))
	if Sheet.cls == "warrior" and hero.hp <= 0.0 and Sheet.known.has("w_unbroken") and float(waits.get("w_unbroken", 0.0)) <= clock:
		waits["w_unbroken"] = clock + float(Rules.numbers("w_unbroken").cd)
		hero.hp = hero.hp_max * 0.2

# ---------------------------------------------------------------- the warrior's head

func _warrior(f: Mob1, S: Dictionary) -> void:
	if not casting.is_empty(): casting = {}
	var reach := 2.6 + float(S.reach)
	if f.d > reach:
		if f.d >= 6.0 and f.d <= 25.0 and use("w_charge", f):
			f.d = 1.0
			return
		f.d = maxf(1.0, f.d - 5.4 * DT)
		if f.d > reach: return
	if busy > 0.0: return
	var whirling := false
	for a in hero.auras: if a.id in ["w_steelstorm", "w_bladestorm"]: whirling = true
	if swing2 <= 0.0 and not whirling and Sheet.second():
		var n: Dictionary = Rules.numbers("w_attack").duplicate()
		swing2 = n.off.every
		var r := Rules.strike(n, f.u, dice, "off")
		_deal(f, r, {"id": "swing2"})
		hero.power = minf(100.0, hero.power + Rules.rage_swing(r.crit, "offhand"))
		_mace(f, r)
		_element(f, "offhand")
	if swing <= 0.0 and not whirling:
		var n := Rules.numbers("w_attack")
		swing = n.every
		var r := Rules.strike(n, f.u, dice)
		blows += 1
		_deal(f, r, {"id": "swing"})
		hero.power = minf(100.0, hero.power + Rules.rage_swing(r.crit))
		_mace(f, r)
		if does.has("storm_swing"):
			var s := Rules.hook("storm_swing")
			if dice.randf() < float(s.chance):
				var left := int(s.most)
				for o: Mob1 in [f] + foes.filter(func(q: Mob1) -> bool: return q != f and absf(q.d - f.d) < float(s.r)):
					if left > 0: _proc(o, s.dmg, "storm_swing", "thunder")
					left -= 1
		if Sheet.auras().any(func(a: Dictionary) -> bool: return a.id == "w_titan"):
			var T := Rules.numbers("w_titan")
			for o in foes: if o.d < 7.0: _deal(o, Rules.strike(T, o.u, dice, "goes"), {"id": "w_titan"})
		_element(f)
	if gcd > 0.0 or whirling: return
	var near := 0
	for o in foes: if o.d < 5.5: near += 1
	var big := boss or all_out
	var rage := hero.power
	var long: bool = f.u.hp > _par(S) * 12.0        # it will stand for a while yet
	if big:
		use("w_titan", f)
		if use("w_worldbreaker", f) or use("w_ancestors", f) or use("w_bladestorm", f): return
	if Sheet.known.has("w_headsman") and f.u.share() < float(Rules.numbers("w_headsman").under) and use("w_headsman", f): return
	if near >= 3 and long and (use("w_bladestorm", f) or use("w_steelstorm", f)): return
	if near >= 3 and (use("w_cyclone", f) or use("w_skyfall", f) or use("w_faultline", f) or use("w_earthshaker", f)): return
	if use("w_shield_slam", f) or rage < 80.0 and use("w_blood_frenzy", f) or use("w_mortal_wound", f): return
	if long and not Rules.is_so(f.u, "bleeding") and use("w_open_wounds", f): return
	if near >= 2 and use("w_cyclone", f): return
	if f.u.hp > _par(S) * 3.0 and use("w_skyfall", f): return
	if boss and Sheet.known.has("w_armorbreaker"):
		var a := f.u.aura("w_armorbreaker")
		if (a.is_empty() or float(a.left) < 3.0) and use("w_armorbreaker", f): return
	if f.u.hp > _par(S) * 3.0 and rage > 40.0 and use("w_faultline", f): return
	if rage > 75.0 and use("w_cyclone", f): return
	use("w_crushing_blow", f)

func _mace(f: Mob1, r: Dictionary) -> void:
	var h := Rules.hook("weapon_lore")
	if h and Sheet.holds("mace") and dice.randf() * 100.0 < h.v:
		_lay(f.u, {"id": "dazed", "of": float(h.stun), "stun": true, "stacks": 1, "most": 1})

func _element(f: Mob1, hand := "weapon") -> void:
	var e := Rules.element(hand)
	if e.is_empty(): return
	match e.id:
		"flaming": _lay(f.u, {"id": "flaming", "of": e.of, "tick": e.tick, "dot": e.dot, "school": "fire", "stacks": 1, "most": 1})
		"frozen": _lay(f.u, {"id": "frozen", "of": e.of, "slow": e.slow, "stacks": 1, "most": 1})
		"thundering": if dice.randf() < e.chance: _deal(f, {"amount": e.dmg, "crit": false, "school": "thunder"}, {"id": "thundering"})

# ---------------------------------------------------------------- the magician's head

func _mage(f: Mob1, S: Dictionary) -> void:
	if busy > 0.0:
		if not casting.is_empty() and not casting.get("channel", false): casting.left += DT * 0.5      # some casts are lost, some are only late
		return
	if not casting.is_empty():
		casting.left -= DT
		if casting.left <= 0.0:
			var q := casting
			casting = {}
			if q.get("channel", false): pass
			else:
				var g: Mob1 = q.f
				_land(q.id, g if g.u.hp > 0.0 else f)
				_element(f)
		return
	if gcd > 0.0: return
	var near := 0
	for o in foes: if o.d < 7.0: near += 1
	var many := foes.size()
	var big := boss or all_out
	var mana := hero.power / maxf(1.0, S.mana)
	var fill := {"pyromancer": "m_fireball", "cryomancer": "m_frostbolt", "stormweaver": "m_thunderbolt"}[tree] as String
	if not Sheet.known.has(fill): fill = "m_fireball"
	var stays: bool = f.u.hp > _par(S) * 9.0
	if mana < 0.25 and boss and use("m_wellspring", f): return
	if near > 0 and hero.shield <= 0.0 and use("m_frost_ward", f): return
	if big:
		use("m_time_warp", f)
		if tree == "pyromancer": use("m_combustion", f)
		if tree == "stormweaver" or boss: use("m_stormcaller", f)
		if use("m_cataclysm", f) or use("m_phoenix", f): return
	if (near >= 2 or near >= 1 and hero.share() < 0.65 and f.u.share() > 0.2) and use("m_frost_ring", f):
		if not boss:      # and away from them while they stand fast
			for o in foes: if o.d < 8.0: o.d = 14.0 if can("m_blink") else 6.0
			busy = 0.4 if can("m_blink") else 1.0
			if can("m_blink"): waits["m_blink"] = clock + 12.0
		return
	if (many >= 3 or stays) and (tree != "stormweaver" or many > 1 or boss) and use("m_meteor", f): return
	if (many >= 2 or boss or stays and mana > 0.6) and (use("m_ball_lightning", f) if tree == "stormweaver" else false): return
	if (many >= 2 or boss or stays and mana > 0.6) and (use("m_glacier_orb", f) if tree == "cryomancer" else false): return
	if boss and (use("m_ball_lightning", f) or use("m_glacier_orb", f)): return
	match tree:
		"pyromancer":
			if instant and use("m_fireball", f): return
			if stays and f.u.aura("m_cinderbrand").is_empty() and use("m_cinderbrand", f): return
			if (many >= 2 or boss or f.d < 12.0 and f.u.hp > _par(S) * 2.0) and Rules.is_so(f.u, "burning") and use("m_wildfire", f): return
			if many >= 3 and use("m_chain_lightning", f): return
		"cryomancer":
			if many >= 3 and use("m_blizzard", f): return
			if Rules.is_so(f.u, "frozen") and use("m_ice_lance", f): return
			if Rules.is_so(f.u, "slowed") and icicles > 0 and use("m_ice_lance", f): return
			if Rules.is_so(f.u, "slowed") and f.u.hp < _par(S) * 3.0 and use("m_ice_lance", f): return
			if near >= 1 and (boss or f.u.hp > _par(S) * 5.0) and use("m_frost_ring", f): return
		"stormweaver":
			var most := Rules.charges_most()
			if charges <= 1 and (stays or many > 1) and use("m_overload", f): pass
			if (charges >= most or charges >= 3 and f.u.hp < _par(S) * 3.5) and use("m_discharge", f): return
			if (many >= 2 or mana > 0.4) and use("m_chain_lightning", f): return
	if use(fill, f): return
	# no mana left: sparks
	if swing <= 0.0:
		var n := Rules.numbers("m_wand")
		swing = n.every
		_deal(f, Rules.strike(n, f.u, dice), {"id": "m_wand"})
