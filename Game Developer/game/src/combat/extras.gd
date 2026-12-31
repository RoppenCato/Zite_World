class_name Extras
extends RefCounted
## All that bends the rules of an ability: talents that change how something behaves, the trinkets, burning, frozen and thundering weapons, and what is used that is no ability (a potion, a trinket's own
## power, a mount, the charm that brings him home). Combat, Does and the abilities ask here at fixed places; plain numbers are Rules' and Sheet's (Norm). What each does and its numbers: docs/state/rules.md;
## `on("bloodthirst")` is {} when he has it not. Harm done from here is marked "proc", so that nothing here answers itself.

static var _has := {}
static var _has_at := -1
static var _waits := {}            ## of potions, trinkets, the charm: [over at, of]
static var _again := {}            ## when a thing that works by itself may do so again
static var _free := false          ## Battle Trance: the next Crushing Blow costs nothing
static var _hot := 0               ## critical fire spells in a row
static var _at_once := false       ## Hot Streak: the next Fireball needs no casting
static var _ice := 0               ## icicles that wait beside him
static var _ice_fx: Fx.Handle
static var _skills := 0            ## that struck somebody: every so manyth roots (the silk spindle)
static var _last := ""             ## the skill used last
static var _unlike := {}           ## skills used after another one (the hollow star)
static var _sure := false          ## the next skill is critical (the night scale)
static var _sure_id := ""
static var _burnt := false
static var _leech := 0.0
static var _leech_t := 0.0
static var _still := 0.0
static var _wisp := 0.0
static var _used := 0              ## counts skills used, so that one that strikes ten is one skill
static var _counted := {}
static var _due := {}              ## Executioner: the main skill that has its gift, {"id", "w": percent of it that heals}. The harder blow comes with the aura (Rules.numbers)
static var _due_heals := 0.0
static var _stood := 0.0           ## seconds she has stood still
static var _spark_fx: Fx.Handle

static func let_go() -> void:
	Does.spark(-1)
	if _spark_fx: _spark_fx.stop()
	if _ice_fx: _ice_fx.stop()
	_spark_fx = null
	_ice_fx = null
	_ice = 0

static func start() -> void:
	_has = {}
	_has_at = -1
	_waits = {}
	_again = {}
	_free = false
	_hot = 0
	_at_once = false
	_ice = 0
	_ice_fx = null
	_skills = 0
	_last = ""
	_unlike = {}
	_sure = false
	_sure_id = ""
	_burnt = false
	_leech = 0.0
	_still = 0.0
	_used = 0
	_counted = {}
	_due = {}
	_due_heals = 0.0
	_stood = 0.0
	_spark_fx = null

## A talent or trinket he has, with its numbers, or {}.
static func on(id: String) -> Dictionary:
	if _has_at != Sheet.stamp:
		_has = {}
		_has_at = Sheet.stamp
	if not _has.has(id): _has[id] = Rules.hook(id)
	return _has[id]

static func _element(hand := "weapon") -> Dictionary:
	on("")
	if not _has.has("?" + hand): _has["?" + hand] = Rules.element(hand)
	return _has["?" + hand]

static func _luck(percent: float) -> bool: return Combat.dice.randf() * 100.0 < percent
## Not more often than once in so many seconds.
static func _once_in(id: String, secs: float) -> bool:
	if Combat.clock < float(_again.get(id, -1.0)): return false
	_again[id] = Combat.clock + secs
	return true
static func me() -> Unit: return Combat.hero
static func _harm(to: Unit, n: float, id: String, school: String, more := {}) -> float: return Combat.harm(me(), to, n, {"id": id, "school": school, "proc": true, "still": true, "spell": true}.merged(more, true))
static func _give(o: Dictionary) -> void: Combat.lay(me(), {"src": me()}.merged(o, true))

static func tick(dt: float) -> void:
	var h := me()
	if h.dead or dt <= 0.0: return
	if _leech > 0.0:
		_leech_t += dt
		if _leech_t > 0.6:
			Combat.heal(h, h, _leech, {"id": "leech", "quiet": true})
			_leech = 0.0
			_leech_t = 0.0
	if _other: _other.stand()
	if _due_heals > 0.0:
		Combat.heal(h, h, _due_heals, {"id": "executioner"})
		_due_heals = 0.0
	_stood = 0.0 if Hero.it.moves() or not Hero.it.ground or Hero.it.swim or not Hero.it.dash.is_empty() else _stood + dt
	if (not on("grounded").is_empty() and _stood >= float(on("grounded").still)) != h.has("grounded"):
		if h.has("grounded"): Combat.lift(h, "grounded")
		else: _give(on("grounded").aura.merged({"school": "thunder", "fx": Fx.play("grounded_aura", {"unit": h})}, true))
	var A := on("acorn_root")
	if A:
		_still = 0.0 if Hero.it.moves() or not Hero.it.ground else _still + dt
		if _still >= float(A.still) and not h.has("acorn_root"):
			_give({"id": "acorn_root", "name": "Rooted deep", "icon": "trk_hollow_acorn", "school": "nature", "tick": 1.0, "heal_pct": float(A.heal_pct), "mods": [{"to": "all", "what": "harm", "how": "%", "v": float(A.harm)}], "fx": Fx.play("acorn_root_aura", {"unit": h, "school": "nature"})})
		elif _still <= 0.0 and h.has("acorn_root"): Combat.lift(h, "acorn_root")
	elif h.has("acorn_root"): Combat.lift(h, "acorn_root")
	var W := on("wisp")
	if W and h.in_fight and h.target and h.target.foe and not h.target.dead and h.target.far(h) < float(W.r):
		_wisp += dt
		if _wisp >= float(W.every):
			_wisp = 0.0
			var to := h.target
			Called.bolt("wisp", h.head() + Vector3(0, 0.4, 0), to, 16.0, func() -> void: _harm(to, float(W.dmg), "wisp", "nature"), {"school": "nature"})

# ---------------------------------------------------------------- before he uses one

static func tune(id: String, N: Dictionary) -> void:
	if id == "m_fireball" and _at_once: N.cast = 0.0
static func costless(id: String) -> bool: return id == "w_crushing_blow" and _free
## It has been paid for: what was free once is used up.
static func paid(id: String, cost: float) -> void:
	if id == "w_crushing_blow": _free = false
	if id == "m_fireball" and _at_once: _at_once = false; Sheet.stale()
	if cost > 0.0 and me().power_kind == "rage": spent(cost)
static func spent(rage: float) -> void:
	var P := on("pearl")
	if P and rage >= 1.0: Combat.heal(me(), me(), me().hp_max * float(P.rage_heal_pct) * rage / 100.0, {"id": "pearl", "quiet": true})
## It is his moment: the glass lights it up.
static func moment(id: String, N: Dictionary) -> bool:
	var to := Combat.target
	var there := to != null and to.foe and not to.dead
	if N.get("main", false) and me().has("executioner"): return true      # Executioner: whichever of the ten he takes
	match id:
		"w_headsman": return there and to.share() <= float(N.get("under", 0.25))
		"w_crushing_blow": return _free
		"w_shield_slam": return me().has("reprisal")
		"m_discharge": return Does.charges >= Does.most
		"m_fireball": return _at_once
		"m_ice_lance": return there and (Rules.is_so(to, "frozen") or _ice >= 4)
	return false
static func breaks_out(id: String) -> bool: return id in ["m_blink", "m_crystal_tomb"]      ## may be used stunned
static func sure_cast() -> bool: return false
static func sure_crit(N: Dictionary) -> bool: return _sure_id != "" and N.id == _sure_id
static func dodge_wait() -> float: return 1.0

## A skill begins to work, just before its deed.
static func first(id: String, N: Dictionary, _to: Unit, at: Vector3) -> void:
	_used += 1
	if _due.get("id", "") == id: _due = {}
	if N.get("main", false) and me().has("executioner"):      # it has the gift, all of its blows, and then it is gone
		_due = {"id": id, "w": me().aura("executioner").heals}
		Combat.lift(me(), "executioner")
	_unlike[id] = _last != "" and _last != id
	_last = id
	_sure_id = ""
	if _sure:
		_sure_id = id
		_sure = false
	var D := on("draw_in")
	if D and id in D.of:
		Fx.play("draw_in_area", {"at": at, "r": float(D.r), "t": 0.3, "school": N.school})
		for u in Combat.near(at, float(D.r)):
			var way := Vector3(u.at.x - at.x, 0, u.at.z - at.z)
			if way.length() > u.r + 1.4: Combat.shove(u, at + way.normalized() * (u.r + 1.0), 0.24)
	var Z := on("zite_wave")
	if Z and N.great: Combat.later(0.35, func() -> void:
		Fx.play("zite_wave_area", {"at": me().at, "r": float(Z.r), "t": 0.7, "school": "holy"})
		Feel.sound("zite_wave", null, 0.8, 1.0, "spell_grow")
		for u in Combat.near(me().at, float(Z.r)): _harm(u, float(Z.dmg), "zite_wave", "holy")
		Combat.heal(me(), me(), me().hp_max * float(Z.heal_pct) / 100.0, {"id": "zite_wave"}))

# ---------------------------------------------------------------- what he deals

static func weigh(_src: Unit, _dst: Unit, n: float, how: Dictionary) -> float:
	if how.get("proc") or how.dot: return n
	if _unlike.get(how.id, false) and on("hollow_star"): n *= 1.0 + float(on("hollow_star").harm) / 100.0
	return n

## What he struck with: the weapon in his main hand, or the other's (how.off).
static func _with(how: Dictionary, family: String) -> bool: return Sheet.holds(family, "offhand" if how.get("off") else "weapon")

## His harm has gone through, of any kind.
static func gave(to: Unit, n: float, how: Dictionary, died: bool) -> void:
	var h := me()
	var S := Combat.stats()
	if S.leech > 0.0 and h.hp < h.hp_max: _leech += n * S.leech / 100.0
	if died: _burnt = Rules.is_so(to, "burning")
	if how.school == "frost" and n > 0.0: _cold_blood()
	if how.dot:
		if how.school == "fire" and on("ember_heart"): Combat.gain(h.power_max * float(on("ember_heart").v) / 100.0)
		return
	if how.get("proc"): return
	if _due.get("id", "") == how.id:
		_due_heals += n * float(_due.w) / 100.0
		if not _due.has("heard"): Heard.play("executioner_blow", to.chest())      # once, however many it strikes
		_due.heard = true
	if not died and n > 0.0 and how.school == "physical" and on("weapon_lore") and _with(how, "mace") and _luck(float(on("weapon_lore").v)):
		Combat.lay(to, {"id": "dazed", "name": "Dazed", "icon": "weapon_lore", "of": float(on("weapon_lore").stun), "stun": true, "bad": true, "src": h})
	var skill: bool = how.id != "swing" and how.id != "m_wand"
	if how.crit: _crit(to, n, how)
	elif how.school == "fire" and skill: _hot = 0
	if not died: _burns(to, n, how)
	if not skill: return
	if how.id == "w_cyclone" and not died and on("gorestorm") and Does.known("w_open_wounds") and _luck(float(on("gorestorm").v)): Warrior.lays(Does.num("w_open_wounds"), to)
	if _counted.get(how.id) == _used: return      # the rest is once for each skill, however many it strikes
	_counted[how.id] = _used
	if on("rampage"): _give({"id": "rampage", "name": "Rampage", "icon": "rampage", "of": 5.0, "most": 5, "mods": [{"to": "all", "what": "harm", "how": "%", "v": float(on("rampage").v)}]})
	var W := on("silk_web")
	if W:
		_skills += 1
		if _skills >= int(W.nth) and not died:
			_skills = 0
			Combat.lay(to, {"id": "silk_web", "name": "Webbed", "icon": "trk_silk_spindle", "of": float(W.root), "root": true, "bad": true, "src": h, "fx": Fx.play("silk_web_aura", {"unit": to})})
	var P := on("prism")
	if P and Rules.ability(how.id).get("aim", "") == "foe":
		var q := Magician._next(to.at, float(P.r), [to])
		if q:
			Called.arc("prism", to, q, how.school)
			_harm(q, how.raw * float(P.share), how.id, how.school)

static func _crit(to: Unit, n: float, how: Dictionary) -> void:
	var h := me()
	if how.school == "physical" and on("weapon_lore") and _with(how, "axe"):
		Combat.lay(to, {"id": "deep_cut", "name": "Deep Cut", "icon": "weapon_lore", "of": 6.0, "tick": 2.0, "dot": n * float(on("weapon_lore").w) / 300.0, "bleed": true, "bad": true, "src": h})
	if on("bloodthirst"): Combat.heal(h, h, h.hp_max * float(on("bloodthirst").v) / 100.0, {"id": "bloodthirst"})
	if on("battle_trance") and _luck(float(on("battle_trance").v)): _free = true
	if on("frenzy"): _give({"id": "frenzy", "name": "Frenzy", "icon": "frenzy", "of": 8.0, "stats": {"swing_haste": float(on("frenzy").v)}})
	if how.school == "fire" and how.id != "m_wand":
		_hot += 1
		if _hot >= 2 and on("hot_streak"):
			_hot = 0
			if _luck(float(on("hot_streak").v)):
				_at_once = true
				Sheet.stale()
				Feel.sound("hot_streak", null, 0.6, 1.2, "spell_ready")
	var V := on("venom")
	if V: Combat.lay(to, {"id": "venom", "name": "Stinger's Venom", "icon": "trk_stinger_vial", "of": float(V.of), "tick": float(V.tick), "dot": float(V.dot), "most": int(V.most), "school": "nature", "bad": true, "src": h})

## The fire, frost or thunder on his weapon goes over with the blow.
static func _burns(to: Unit, n: float, how: Dictionary) -> void:
	var E := _element("offhand" if how.get("off") else "weapon")
	if E.is_empty() or int(how.get("among", 0)) > 3: return
	match E.id:
		"flaming":
			if not to.has("flaming"): Combat.lay(to, {"id": "flaming", "name": "Aflame", "icon": "flaming", "of": float(E.of), "tick": float(E.tick), "dot": float(E.dot), "school": "fire", "bad": true, "src": me(), "fx": Fx.play("flaming_aura", {"unit": to})})
		"frozen":
			_harm(to, n * float(E.harm), "frozen", "frost", {"quiet": true})
			if to.dead: return
			Combat.lay(to, {"id": "frozen", "name": "Frosted", "icon": "frozen", "of": float(E.of), "slow": float(E.slow), "school": "frost", "bad": true, "src": me()})
			if Combat.clock > float(_again.get("frozen", 0.0)) and _luck(float(E.freeze) * 100.0) and _once_in("frozen", float(E.every)): _freeze(to, float(E.freeze_for))
		"thundering":
			if int(how.get("among", 0)) > 0 or not _luck(float(E.chance) * 100.0): return
			var from := to
			for i in int(E.most):
				var q := to if i == 0 else Magician._next(to.at, float(E.r), [to])
				if q == null: break
				Called.arc("thundering", me() if i == 0 else from, q)
				_harm(q, float(E.dmg), "thundering", "thunder")
			Feel.sound("thundering_hit", to.at, 0.6, 1.1, "spell_bolt")

static var _glow: Fx.Handle
## The weapon in his hand is another: it burns, frosts or sparks (weapon_flaming, weapon_frozen, weapon_thundering, along the weapon of the unit).
## in the other: that of the great weapon in his left hand.
static func glow(element: String, in_other := "") -> void:
	for f: Fx.Handle in [_glow, _glow_l]: if f: f.stop()
	_glow = _shines(element, me())
	_glow_l = _shines(in_other, other())
static func _shines(element: String, on_: Unit) -> Fx.Handle: return Fx.play("weapon_" + element, {"unit": on_, "school": {"flaming": "fire", "frozen": "frost", "thundering": "thunder"}.get(element, "holy")}) if element and Combat.hero else null

static var _glow_l: Fx.Handle
static var _other: Other
## His left hand, as an effect that lies along the weapon of a unit asks for it.
static func other() -> Unit:
	if _other == null: _other = Other.new()
	_other.stand()
	return _other
class Other extends Unit:
	func stand() -> void:
		var h := Combat.hero
		if h == null: return
		at = h.at
		yaw = h.yaw
		tall = h.tall
		r = h.r
		node = h.node
	func spot(what: String) -> Vector3: return Hero.it.spot({"weapon": "tip_l", "tip": "tip_l", "hand_r": "hand_l", "hand": "hand_l"}.get(what, what)) if Hero.it else super(what)

static func _freeze(to: Unit, secs: float, stun := false) -> void:
	Combat.lay(to, {"id": "frozen_fast", "name": "Frozen", "icon": "m_frost_ring", "of": secs, "root": true, "stun": stun, "frozen": true, "school": "frost", "bad": true, "src": me(), "fx": Fx.play("m_frost_ring_aura", {"unit": to, "t": secs})})

static func swung(to: Unit, _n: float) -> void:
	var S := on("storm_swing")
	if S and not to.dead and _luck(float(S.chance) * 100.0):
		var done := [to]
		Called.arc("storm_swing", me(), to)
		_harm(to, float(S.dmg), "storm_swing", "thunder")
		for i in int(S.most) - 1:
			var q := Magician._next(to.at, float(S.r), done)
			if q == null: break
			Called.arc("storm_swing", done.back(), q)
			done.append(q)
			_harm(q, float(S.dmg), "storm_swing", "thunder")

static func _out(f: Fx.Handle) -> void: if f: f.stop()

static func felled(u: Unit, _how: Dictionary) -> void:
	var X := on("executioner")
	if X and _once_in("executioner", float(X.every)):
		Heard.play("executioner_ready")
		var on_l := Fx.play("executioner_aura", {"unit": other()}) if Hero.it.twin else null
		_give(X.aura.merged({"on_end": func(_u: Unit, _how: String) -> void: _out(on_l), "school": "physical", "heals": float(X.w), "fx": Fx.play("executioner_aura", {"unit": me()}),
		"text": "Your next main ability does %s %% more damage and heals you for %s %% of it." % [Rules.num(float(X.v)), Rules.num(float(X.w))]}, true))
	if _burnt and on("conflagration") and Combat.clock > float(_again.get("conflagration", 0.0)):
		_again.conflagration = Combat.clock + 0.05
		Fx.play("conflagration_area", {"at": u.at, "r": 8.0, "t": 0.7, "school": "fire"})
		Feel.sound("conflagration", u.at, 0.9, 1.0, "spell_fire")
		for q in Combat.near(u.at, 8.0): _harm(q, u.hp_max * float(on("conflagration").v) / 100.0, "conflagration", "fire")
	var N := on("night_scale")
	if N:
		_run("night_scale", "Night Scale", "trk_night_scale", float(N.run), float(N.of))
		_sure = true

static func _run(id: String, name: String, icon: String, percent: float, secs: float) -> void: _give({"id": id, "name": name, "icon": icon, "of": secs, "stats": {"run": percent}, "fx": Fx.play("quick_aura", {"unit": me(), "t": secs})})

## A deed has come to where it was meant for: Charge there, Earthshaker down, a Fireball on somebody, Blink (at: where he left).
static func landed(id: String, _N: Dictionary, at: Vector3, _to: Unit = null) -> void:
	if id in ["w_charge", "m_blink"] and on("horseshoe"): _run("horseshoe", "Lucky Horseshoe", "trk_horseshoe", float(on("horseshoe").run), float(on("horseshoe").of))
	if id == "w_charge" and on("unstoppable"): _give({"id": "unstoppable", "name": "Unstoppable", "icon": "unstoppable", "of": float(on("unstoppable").v), "free": true})
	if id == "m_blink":
		_stood = 0.0
		if on("quicksilver"): _run("quicksilver", "Quicksilver", "quicksilver", float(on("quicksilver").v), 3.0)
		if on("flashover"):
			Fx.play("flashover_area", {"at": at, "r": 6.0, "t": 0.5, "school": "thunder"})
			for u in Combat.near(at, 6.0): _harm(u, float(on("flashover").dmg), "flashover", "thunder")
	if id == "w_earthshaker" and on("aftershock"):
		var A := on("aftershock")
		Called.ground("aftershock", at, 7.0, 5.0, 1.0, func() -> void: for u in Combat.near(at, 7.0): _harm(u, float(A.dmg), "aftershock", "physical", {"dot": true}), {"school": "physical"})
	var E := on("ember_ground")
	if E and id in E.of: Called.ground("ember_ground", at, float(E.r), float(E["for"]), float(E.tick), func() -> void: for u in Combat.near(at, float(E.r)): _harm(u, float(E.dmg), "ember_ground", "fire", {"dot": true}))

# ---- the magician's

static func more_sparks(n: int) -> int: return n + 1 if on("static_field") and _luck(float(on("static_field").v)) else n
static func sparks(n: int) -> void:
	if _spark_fx: _spark_fx.stop()
	_spark_fx = Fx.play("static_charges", {"unit": Combat.hero, "n": n, "school": "thunder"}) if n > 0 else null
static func discharged(n: int, to: Unit) -> void:
	var full := n >= Does.most
	if on("pearl"): Combat.heal(me(), me(), me().hp_max * float(on("pearl").charge_heal_pct) * n / 100.0, {"id": "pearl"})
	if full and on("thunderhead") and to and not to.dead: _harm(to, float(on("thunderhead").dmg), "thunderhead", "thunder")
	if full and on("eye_of_the_storm"): Does.spark(roundi(n * float(on("eye_of_the_storm").v) / 100.0))

## Heart of the Phoenix: a Fireball has come to one who is badly hurt, and now and then a wild phoenix comes after it. It strikes that one as hard as a Fireball, until it has fallen, or she has. One at a time.
static func wild(to: Unit) -> void:
	var P := on("heart_of_the_phoenix")
	if P.is_empty() or to.dead or to.share() * 100.0 >= float(P.w) or Called.has("wild_phoenix") or not _luck(float(P.v)): return
	Called.add(Called.Wild.new(me().at + Vector3(0, 7.0, 0), to, float(P.every)))
	Feel.gleam("wild_phoenix_cast", {"at": me().at, "to": to, "school": "fire", "level": Sheet.level}, 1.0)
	Feel.sound("wild_phoenix_cast", to.at, 1.0, 1.0, "m_phoenix")

## Static Overload: her thunder has leapt over to this one, and now and then the sky strikes it too, for so much of what the leap did (rolled: before its armour). It calls nothing further.
static func overload(to: Unit, rolled: float) -> void:
	var O := on("static_overload")
	if O.is_empty() or to.dead or not _luck(float(O.v)): return
	Combat.later(0.12, func() -> void:
		if to.dead: return
		Fx.play("static_overload_hit", {"at": to.at, "unit": to, "school": "thunder", "level": Sheet.level})
		Feel.sound("static_overload_hit", to.at, 0.8, 1.0, "m_stormcaller_hit")
		_harm(to, rolled * float(O.w) / 100.0, "static_overload", "thunder"))

## Cold Blood: her frost gives her of her mana back; again and again anew, never twice over.
static func _cold_blood() -> void:
	var C := on("cold_blood")
	if C.is_empty() or not _luck(float(C.chance)): return
	var h := me()
	var a := h.aura("cold_blood")
	if a:
		a.left = a.of
		return
	Heard.play("cold_blood_on")
	_give(C.aura.merged({"school": "frost", "fx": Fx.play("cold_blood_aura", {"unit": h, "t": 0.0}),
		"text": "%s %% of your mana comes back over %s s.%s" % [Rules.num(float(C.v)), Rules.num(float(C.of)), " Frozen Heart: %s %% more armour." % Rules.num(Talents.of("frozen_heart")) if Sheet.talent("frozen_heart") > 0 else ""]}, true))

## A Frostbolt has struck: icicles gather beside him. What waited there flies with this one.
static func ice(id: String, to: Unit) -> void:
	var I := on("icicles")
	if I.is_empty(): return
	var n := _ice
	_ice = int(I.v) if id == "m_frostbolt" else 0
	for i in n:
		var from := me().chest() + Vector3(sin(i * 2.1) * 0.7, 0.5 + 0.2 * (i % 3), cos(i * 2.1) * 0.7)
		Combat.later(0.06 * i, func() -> void: if not to.dead: Called.bolt("icicle", from, to, 34.0, func() -> void: _harm(to, float(I.dmg), "icicles", "frost"), {"school": "frost"}))
	if _ice_fx: _ice_fx.stop()
	_ice_fx = Fx.play("icicles_aura", {"unit": me(), "n": _ice, "school": "frost"}) if _ice > 0 else null

static func chills(to: Unit) -> void: if on("avalanche") and not to.dead and _luck(float(on("avalanche").v)): _freeze(to, 2.0)

## Frost Ring, and Blizzard as it ends: they stand frozen, then the ice bursts.
static func zero(l: Array[Unit]) -> void:
	var Z := on("absolute_zero")
	if Z.is_empty(): return
	for u in l:
		_freeze(u, float(Z.v), true)
		Combat.later(float(Z.v), func() -> void:
			if u.dead: return
			Fx.play("absolute_zero_hit", {"at": u.chest(), "unit": u, "school": "frost"})
			Feel.sound("absolute_zero", u.at, 0.7, 1.0, "gbreak")
			_harm(u, float(Z.dmg), "absolute_zero", "frost"))

# ---------------------------------------------------------------- what he takes

static func dodges() -> float: return 0.0
static func shrugs(a: Dictionary) -> bool: return (me().is_("free") or me().is_("sealed")) and (a.get("slow") or a.get("root") or a.get("stun") or a.get("fear") or a.get("frog"))
static func stands() -> bool: return me().is_("free") or me().is_("still")      ## nobody throws him
static func taken(_src: Unit, n: float, _how: Dictionary) -> float: return n
static func dodged() -> void: Combat.lift(me(), "w_second_wind")

## A blow has come to him, through or not.
static func struck(src: Unit, n: float, how: Dictionary) -> void:
	var h := me()
	var G := on("gloop_guard")
	if G and h.share() * 100.0 < float(G.under) and not h.dead and _once_in("gloop_guard", float(G.every)):
		_give({"id": "gloop_guard", "name": "Gloop Guard", "icon": "trk_gloop_crown", "of": float(G.of), "shield": h.hp_max * float(G.shield_pct) / 100.0, "school": "nature", "fx": Fx.play("gloop_guard_aura", {"unit": h, "t": float(G.of), "school": "nature"})})
	var R := on("rime_mirror")
	if R and n > h.hp_max * float(R.over) / 100.0 and _once_in("rime_mirror", float(R.every)):
		Fx.play("rime_mirror_area", {"at": h.at, "r": float(R.r), "t": 0.6, "school": "frost"})
		Feel.sound("rime_mirror", null, 0.9, 1.0, "spell_ice")
		for u in Combat.near(h.at, float(R.r)): _freeze(u, float(R.freeze))
	if how.blocked > 0.0:
		if on("bulwark"): Combat.heal(h, h, h.hp_max * float(on("bulwark").v) / 100.0, {"id": "bulwark"})
		if on("reprisal"): _give({"id": "reprisal", "name": "Reprisal", "icon": "reprisal", "of": 8.0, "mods": [{"to": "w_shield_slam", "what": "harm", "how": "%", "v": float(on("reprisal").v)}]})
	if src == null or src.dead or not src.foe or how.dot or how.get("proc"): return
	if h.is_("throws"): _harm(src, how.raw * h.sum("throws"), "w_aegis", how.school)
	if how.get("spell") or src.far(h) > 4.5 or src.dead: return
	if on("thorns"): _harm(src, how.raw * float(on("thorns").v) / 100.0, "thorns", "physical", {"quiet": true})
	if on("flameskin") and not src.dead: Combat.lay(src, {"id": "flameskin", "name": "Flameskin", "icon": "flameskin", "of": 4.0, "tick": 1.0, "dot": float(on("flameskin").dmg) / 4.0, "school": "fire", "bad": true, "src": h})

## A blow that would fell him: Unbroken leaves him standing.
static func saved(_src: Unit, _n: float) -> bool:
	if Does.known("w_unbroken") <= 0 or Does.wait_left("w_unbroken") > 0.0: return false
	var N := Does.num("w_unbroken")
	var h := me()
	Does.wait("w_unbroken", float(N.cd))
	h.hp = maxf(2.0, h.hp_max * float(N.get("v", 20.0)) / 100.0)
	_give({"id": "w_unbroken", "name": "Unbroken", "icon": "w_unbroken", "of": 1.0, "guard": 1.0})
	Feel.gleam("w_unbroken_cast", {"unit": h, "at": h.at, "school": "holy"}, 1.2)
	Feel.sound("w_unbroken_cast", null, 1.2, 1.0, "shield_stop")
	Feel.slow(0.4, 0.3)
	return true

## The phoenix lives: he comes back out of its ashes.
static func rises_again(_by: Unit) -> bool:
	var h := me()
	var a := h.aura("m_phoenix")
	if a.is_empty(): return false
	Combat.lift(h, "m_phoenix")
	Called.clear("m_phoenix")
	for b in h.auras.duplicate(): if b.get("bad"): Combat.lift(h, b.id)
	h.hp = h.hp_max * float(a.get("rises", 0.4))
	Fx.play("m_phoenix_rise", {"unit": h, "at": h.at, "r": 5.0, "school": "fire"})
	Feel.sound("m_phoenix_rise", null, 1.4, 1.0, "spell_fire")
	Feel.slow(0.4, 0.3)
	_give({"id": "ashes", "name": "Out of the Ashes", "icon": "m_phoenix", "of": 1.5, "guard": 1.0})
	return true

# ---------------------------------------------------------------- what is no ability: "item:<trinket>" "potion:<id>" "food:<id>" "mount:<id>" "home"

## The two potion keys of the bar are called this: they take the best he has and may drink, and show it. What he lays there himself is a potion by its own name; when it is used up its place becomes the key.
const HEALS := "potion:potion_health"
const FILLS := "potion:potion_mana"

## What lies there: the key's best potion (of none the one for his level), and everything else as it is.
static func shown(id: String) -> String:
	if id != HEALS and id != FILLS: return id
	var G := Data.table("goods")
	var best := id + "_1"
	var has := false
	var i := 1
	while G.has("%s_%d" % [id.trim_prefix("potion:"), i]):
		var n := "%s_%d" % [id, i]
		var mine := Sheet.count(n.trim_prefix("potion:")) > 0
		if int(G[n.trim_prefix("potion:")].get("level", 1)) <= Sheet.level and (mine or not has):
			best = n
			has = mine
		i += 1
	return best

## How many he has: of the key all of its sort that he may drink.
static func many(id: String) -> int:
	if id != HEALS and id != FILLS: return Sheet.count(id.get_slice(":", 1))
	var n := 0
	var i := 1
	var G := Data.table("goods")
	while G.has("%s_%d" % [id.trim_prefix("potion:"), i]):
		var p := "%s_%d" % [id.trim_prefix("potion:"), i]
		if int(G[p].get("level", 1)) <= Sheet.level: n += Sheet.count(p)
		i += 1
	return n

## A potion he laid on the bar himself is used up: from now on its place takes the best he has.
static func used_up() -> void:
	var gone := false
	for i in Sheet.bar.size():
		for key: String in [HEALS, FILLS]:
			if str(Sheet.bar[i]).begins_with(key + "_") and Sheet.count(str(Sheet.bar[i]).trim_prefix("potion:")) == 0:
				Sheet.bar[i] = key
				gone = true
	if gone: Bus.it.bar_changed.emit()

static func ready(id: String, o: Dictionary) -> Dictionary:
	var all := many(id)
	id = shown(id)
	var k := id.get_slice(":", 0)
	var n := id.get_slice(":", 1)
	var w: Array = _waits.get(_key(id), [0.0, 0.0])
	o.left = maxf(0.0, float(w[0]) - Combat.clock)
	o.of = float(w[1])
	if id == "home" or n == "homeward_charm":      # its wait is Folk's
		var c := Folk.charm()
		o.left = float(c.get("left", 0.0))
		o.of = float(c.get("of", 0.0))
	if k in ["potion", "food", "drink"]:
		o.charges = all
		if o.charges <= 0:
			o.can = false
			o.why = "You have none left"
		else:
			var g: Dictionary = Data.table("goods").get(n, {})      # what the bag says of it (Sheet.why_not), without making the thing in every frame
			var why := "Needs level %d" % int(g.get("level", 1)) if int(g.get("level", 1)) > Sheet.level else "Works only up to level %d" % int(g.upto) if k == "potion" and g.get("kind", "") == "elixir" and g.has("upto") and int(g.upto) < Sheet.level else ""
			if why:
				o.can = false
				o.why = why
	elif k == "item" and Data.table("trinkets").has(n) and not Sheet.wears(n):
		o.can = false
		o.why = "You do not wear it"
	elif k == "item" and Hero.it.under:
		o.can = false
		o.why = "Not under water"
	return o

## Potions wait together; elixirs wait with each other, not with them ("shared" in data/goods.json).
static func _key(id: String) -> String: return str(Data.table("goods").get(id.get_slice(":", 1), {}).get("use", {}).get("shared", "potion")) if id.begins_with("potion:") else id
## The long ones, in seconds that are left: for the save (Does).
static func waits() -> Dictionary:
	var o := {}
	for id: String in _waits: if float(_waits[id][1]) >= Does.LONG and float(_waits[id][0]) > Combat.clock: o[id] = [float(_waits[id][0]) - Combat.clock, _waits[id][1]]
	return o
static func take_waits(d: Dictionary) -> void:
	_waits = {}
	for id: String in d: _waits[id] = [Combat.clock + float(d[id][0]), float(d[id][1])]
static func _wait(id: String, secs: float) -> void: if secs > 0.0: _waits[_key(id)] = [Combat.clock + secs, secs]

static func use(id: String) -> bool:
	var h := me()
	if h.dead: return Does.no("You have fallen")
	id = shown(id)
	var k := id.get_slice(":", 0)
	var n := id.get_slice(":", 1)
	if n == "homeward_charm":
		k = "home"
		id = "home"
	elif k == "item" and Data.table("goods").has(n):      # laid on the bar out of the bag, whatever it is
		k = str(Data.table("goods")[n].get("kind", k))
		id = k + ":" + n
	if k == "elixir":
		k = "potion"
		id = "potion:" + n
	var r := ready(id, {"left": 0.0, "of": 0.0, "can": true, "why": "", "near": true, "charges": 0, "glow": false})
	if not r.can: return Does.no(r.why)
	if r.left > 0.0: return Does.no("Not ready yet")
	if not h.can_act(): return Does.no("You cannot do that now")
	if k != "potion" and h.has("w_bladestorm"): return Does.no("Not while you spin")
	match k:
		"home":
			if h.in_fight: return Does.no("Not in a fight")
			Folk.home()
			return true
		"mount":
			if h.in_fight: return Does.no("Not in a fight")
			Folk.mount("" if Folk.riding() else n)
			return true
		"potion": return _drink(id, n)
		"food", "drink": return _eat(id, n)
		"item": return _trinket(id, n)
	return Does.no("Nothing happens")

static func mount_key() -> void:
	if Folk.riding(): Folk.mount("")
	elif me().in_fight: Does.no("Not in a fight")
	else: Folk.mount("any")

static func _drink(id: String, n: String) -> bool:
	var u := Rules.use_of(n)
	var h := me()
	if u.is_empty() or not Sheet.take(n): return Does.no("You have none left")
	Moves.play("drink", {"slow": 1.0})
	if u.has("heal"): Combat.heal(h, h, float(u.heal), {"id": n, "school": "nature"})
	if u.has("mana") and h.power_kind == "mana": Combat.gain(float(u.mana))
	if u.has("aura"):
		if u.aura.has("size"): for a in h.auras.duplicate(): if a.has("size") and a.has("good") and a.id != u.aura.id: Combat.lift(h, a.id)      # large or small, not both
		Combat.lay(h, u.aura)
	_wait(id, float(u.get("wait", 60.0)))
	Feel.gleam("potion_cast", {"unit": h, "school": "nature" if u.has("heal") else "frost"}, 0.9)
	Feel.sound("elixir" if n.begins_with("elixir") else "potion", null, 1.0, 1.0, "pop")
	Bus.it.used.emit(id)
	return true

## Bread and water: he sits down with it, and what is left of it is lost when he stands up. Both go together.
static func _eat(id: String, n: String) -> bool:
	var h := me()
	if h.in_fight: return Does.no("Not in a fight")
	if Hero.it.swim or Hero.it.moves() or not Hero.it.ground: return Does.no("Stand still for it")      # or it would be gone, and he not sitting
	var u := Rules.use_of(n)
	if u.is_empty() or not Sheet.take(n): return Does.no("You have none left")
	Mounts.off()
	Hero.it.finish()      # the flask he is still putting away would have him stand up again
	Hero.it.sit()
	var of := float(u.get("of", 15.0))
	var row: Dictionary = Data.table("goods").get(n, {})
	_give({"id": "eating" if u.has("heal") else "drinking", "name": row.get("name", "Eating"), "icon": n, "of": of, "tick": 1.0, "school": "nature",
		"on_tick": func(_u: Unit, a: Dictionary) -> void:
			if not Hero.it.sits() or h.in_fight: return Combat.lift(h, a.id)
			h.hp = minf(h.hp_max, h.hp + float(u.get("heal", 0.0)) / of)
			if h.power_kind == "mana": Combat.gain(float(u.get("mana", 0.0)) / of)})
	Feel.sound("eat", null, 1.0, 1.0, "take")
	Bus.it.used.emit(id)
	return true

static func _trinket(id: String, n: String) -> bool:
	var u := Rules.use_of(n)
	if u.is_empty(): return Does.no("It works by itself")
	var h := me()
	var to := Combat.target
	if u.id == "volley" and (to == null or to.dead or not to.foe or to.far(h) > 30.0): return Does.no("You have no target" if to == null else "Too far away")
	_wait(id, float(u.wait))
	Feel.gleam(str(u.id) + "_cast", {"unit": h, "school": u.get("school", "holy"), "r": u.get("r", 4.0)}, 0.8)
	Feel.sound(u.id, null, 1.0, 1.0, "spell_ready")
	if u.has("own"): _give(u.own.merged({"src": h}).merged({"fx": Fx.play(str(u.id) + "_aura", {"unit": h, "t": float(u.own.of)})}, true))
	match u.id:
		"honey_jar":
			var at := h.at
			var beats := float(u.of)
			Called.ground("honey_jar", at, float(u.r), float(u.of), 1.0, func() -> void:
				if h.at.distance_to(at) < float(u.r) + 0.5: Combat.heal(h, h, h.hp_max * float(u.heal_pct) / 100.0 / beats, {"id": n, "school": "nature"})
				for q in Combat.near(at, float(u.r)): Combat.lay(q, {"id": "honey_jar", "name": "Stuck in honey", "icon": n, "of": 1.3, "slow": float(u.slow), "bad": true, "src": h}), {"school": "nature", "first": 0.1})
		"sands":
			for q: String in Does.waits.keys(): if float(Does.num(q).cd) <= float(u.under): Does.waits.erase(q)
		"sprite_dust": Combat.gain(float(u.rage) if h.power_kind == "rage" else h.power_max * float(u.mana_pct) / 100.0)
		"volley":
			for i in int(u.shots): Combat.later(i * float(u.every), func() -> void:
				var p := to.at + Vector3(randf_range(-1.5, 1.5), 0, randf_range(-1.5, 1.5))
				Fx.play("volley_fly", {"from": h.at + Vector3(0, 14, 0), "to": p, "t": 0.4, "school": "fire"})
				Combat.later(0.4, func() -> void:
					Fx.play("volley_hit", {"at": p, "r": float(u.r), "school": "fire"})
					Feel.sound("volley_hit", p, 1.0, 1.0, "leap_slam")
					for q in Combat.near(p, float(u.r)): _harm(q, float(u.dmg), "volley", "fire")))
	Bus.it.used.emit(id)
	return true
