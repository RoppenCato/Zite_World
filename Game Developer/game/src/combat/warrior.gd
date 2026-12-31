class_name Warrior
extends RefCounted
## The warrior's abilities, each a function of its own name: (N: its numbers, to: whom, at: where). What they cost, how hard they hit and what they lay on somebody stands in data/abilities.json;
## here is what happens: the movement, when it lands, how it throws them, and what is special about it. Effects <id>_cast _hit _area _aura, sounds the same names.

const PUSH := {"w_crushing_blow": 0.9, "w_mortal_wound": 1.2, "w_shield_slam": 2.2, "w_headsman": 0.8}

static func me() -> Unit: return Combat.hero
static func him() -> Hero: return Hero.it

# ---------------------------------------------------------------- the common parts of a blow

## off: the great weapon in his other hand strikes (Warcrime), by its own numbers, with its own sound and its own fire.
static func swing(W: Dictionary, to: Unit, off := false) -> void:
	var of := Does.off_of if off else Does.swing_of
	var quick := clampf(3.2 / maxf(0.8, of), 0.85, 1.6) if Hero.it.grip == "2h" or Hero.it.twin else clampf(2.4 / maxf(0.6, of), 0.85, 1.7)
	Heard.swing(0.7, Moves.play("swing", {"to": to, "quick": quick, "off": off, "on": func() -> void: _swung(W, to, off)}), off)
	_close(to)

static func _swung(W: Dictionary, to: Unit, off: bool) -> void:
	if not _there(to): return
	var n := Does.hit(W, to, 1.0, {"id": "swing", "off": true, "part": "off"} if off else {"id": "swing"})
	Does.swung(n, off)
	Extras.swung(to, n)
	var T := me().aura("w_titan")
	if T: titan_wave(T, 0.5 if off else 1.0)

## He is still close enough as the blow lands.
static func _there(to: Unit) -> bool: return to != null and not to.dead and to.far(me()) < Does.reach() + 2.2

## Standing, the blow carries him the last step to whom he strikes.
static func _close(to: Unit) -> void:
	if him().moves() or not him().ground: return
	var gap := clampf(to.far(me()) - 0.75, 0.0, 1.1)
	if gap > 0.05: him().shove = Vector3(to.at.x - me().at.x, 0, to.at.z - me().at.z).normalized() * gap * 8.0

## One blow at one foe: the movement, and what it does as it lands. more: func(to, n) afterwards.
static func blow(N: Dictionary, to: Unit, more := Callable(), o := {}) -> float:
	var id: String = N.id
	_close(to)
	Feel.gleam(id + "_cast", {"unit": me(), "to": to, "level": N.level, "school": N.school}, 0.45)
	var lands := Moves.play(id, {"to": to, "on": func() -> void:
		if not _there(to): return
		var n := Does.hit(N, to, float(o.get("k", 1.0)), {"heavy": true, "from": me().at})
		lays(N, to)
		if PUSH.has(id): Combat.throw(to, me().at, PUSH[id])
		if more.is_valid(): more.call(to, n)}.merged(o))
	Heard.swing(0.9, lands)
	return lands

static func lays(N: Dictionary, to: Unit) -> void:
	if to.dead: return
	for a: Dictionary in N.lays: Combat.lay(to, a.merged({"src": me()}))

## What an ability gives himself.
static func own(N: Dictionary, more := {}) -> void:
	for a: Dictionary in N.own: Combat.lay(me(), a.merged({"src": me()}).merged(more, true))

static func shout(N: Dictionary, more := {}) -> void:
	var id: String = N.id
	Moves.play(id, {"slow": 1.0})
	own(N, more)
	Feel.gleam(id + "_cast", {"unit": me(), "at": me().at, "level": N.level, "school": N.school, "r": N.get("aoe", {}).get("r", 5.0)}, 0.8)
	Feel.sound(id + "_cast", null, 1.0, 1.0, "shout_charge")

## Around him, all at once: a hard short hold, and they are thrown.
static func round_(N: Dictionary, k: float, metres: float, up: float, what := {}) -> Array[Unit]:
	var at := me().at
	var l := Does.burst(N, at, float(N.get("aoe", {}).get("r", 5.5)) * _reach(), k, what)
	for u in l:
		lays(N, u)
		if metres > 0.0 or up > 0.0: Combat.throw(u, at, metres, up)
	return l

static func _reach() -> float: return 1.25 if me().has("w_titan") else 1.0      # a giant's arms

# ---------------------------------------------------------------- one after the other

func w_crushing_blow(N: Dictionary, to: Unit, _at: Vector3) -> void: blow(N, to)
func w_open_wounds(N: Dictionary, to: Unit, _at: Vector3) -> void: blow(N, to, Callable(), {"heavy": false})
func w_hamstring(N: Dictionary, to: Unit, _at: Vector3) -> void: blow(N, to, Callable(), {"heavy": false})
func w_armorbreaker(N: Dictionary, to: Unit, _at: Vector3) -> void: blow(N, to)
func w_mortal_wound(N: Dictionary, to: Unit, _at: Vector3) -> void: blow(N, to)
func w_shield_slam(N: Dictionary, to: Unit, _at: Vector3) -> void: blow(N, to, func(_u: Unit, _n: float) -> void: Combat.lift(me(), "reprisal"))

func w_pommel(N: Dictionary, to: Unit, _at: Vector3) -> void:
	blow(N, to, func(u: Unit, _n: float) -> void: Combat.break_cast(u, float(N.get("silence", 4.0))), {"heavy": false})

## The more rage is left the harder it falls; it takes that rage with it.
func w_headsman(N: Dictionary, to: Unit, _at: Vector3) -> void:
	var E: Dictionary = N.get("extra", {})
	var used := minf(me().power, float(E.get("most", 50.0)))
	var add := used * float(E.get("each", 0.0))
	Combat.gain(-used)
	Extras.spent(used)
	blow(N.merged({"min": N.min + add, "max": N.max + add, "great": N.get("great", false) or used >= 40.0}, true), to)

func w_war_cry(N: Dictionary, _to: Unit, _at: Vector3) -> void:
	Heard.play("hero_%s_cry" % Heard.sex(), null, 0.8)
	shout(N)
func w_iron_skin(N: Dictionary, _to: Unit, _at: Vector3) -> void: shout(N, {"fx": Fx.play("w_iron_skin_aura", {"unit": me()})})
## He walks, slower than anything else makes him, and breathes. Nothing takes that off him; Charge and the dodge end it, and the healing with it (Extras.dodged).
const BREATHES := 2.4              ## seconds a breath takes, as in his walk (breathe_walk, Percy, AD: in 0.96 s, out from 1.1)
func w_second_wind(N: Dictionary, _to: Unit, _at: Vector3) -> void:
	var air := "w_second_wind_breath" + ("_f" if Heard.sex() == "f" else "")
	shout(N, {"text": "You get your breath back: you heal, and walk 60 % slower. Charge or a dodge ends it.", "fx": Fx.play("w_second_wind_aura", {"unit": me(), "t": float(N.own[0].of)}), "on_end": func(_u: Unit, how: String) -> void:
		Combat.never("breath")
		if how != "over": Snd.cut(air, 0.15)})
	for i in roundi(float(N.own[0].of) / BREATHES): Combat.later(0.05 + i * BREATHES, func() -> void: Heard.play(air, null, 1.0 - 0.12 * i, 1.0, "water_breath"), "breath")      # each calmer than the last
func w_aegis(N: Dictionary, _to: Unit, _at: Vector3) -> void: shout(N, {"fx": Fx.play("w_aegis_aura", {"unit": me(), "r": 1.9})})

## He is there: over the ground, not through it. What stops him on the way takes the blow from him, not the rage.
func w_charge(N: Dictionary, to: Unit, _at: Vector3) -> void:
	var fx := Fx.play("w_charge_aura", {"unit": me(), "to": to, "level": N.level})
	Feel.gleam("w_charge_cast", {"at": me().at, "unit": me(), "to": to, "level": N.level}, 0.6)
	Feel.sound("w_charge_cast", null, 1.0, 1.0, "shout_charge")
	Combat.lift(me(), "w_second_wind")
	Combat.lay(me(), {"id": "charging", "name": "Charge", "icon": "w_charge", "of": 2.6, "free": true, "hidden": true})
	Hero.it.rush_to(to, float(N.get("speed", 22.0)), 0.75, func(there: bool) -> void:
		fx.stop()
		Combat.lift(me(), "charging")
		if not there: return
		Does.hit(N, to, 1.0, {"heavy": true, "great": true, "from": me().at, "feel": 0.095})
		lays(N, to)
		Combat.throw(to, me().at, 1.4)
		Moves.play("w_charge", {"to": to})
		Hero.it.one.t = Hero.it.one.dur * Hero.it.one.hit * 0.75
		Bits.cloud(to.at, 1.4)
		Extras.landed("w_charge", N, to.at, to)
		Does.swing_t = Does.swing_of)

func w_cyclone(N: Dictionary, _to: Unit, _at: Vector3) -> void:
	Hero.it.finish()
	Hero.it.whirl(0.46)
	Fx.play("w_cyclone_area", {"unit": me(), "at": me().at, "r": float(N.aoe.r) * _reach(), "t": 0.5, "level": N.level})
	Feel.sound("w_cyclone_cast", null, 1.0, 1.0, "swish_great")
	Combat.later(0.16, func() -> void:
		var l := round_(N, 1.0, 1.5, 0.0, {"great": true})
		if l: Feel.nudge(0.25))

func w_earthshaker(N: Dictionary, _to: Unit, _at: Vector3) -> void:
	var lands := Moves.play("w_earthshaker", {"on": func() -> void:
		var at := me().at
		Fx.play("w_earthshaker_area", {"at": at, "r": float(N.aoe.r), "t": 0.9, "level": N.level})
		Feel.sound("w_earthshaker_hit", at, 1.2, 1.0, "leap_slam")
		Bits.cloud(at, 2.0)
		round_(N, 1.0, 0.4, 4.2, {"quiet": true, "heavy": true})
		Extras.landed("w_earthshaker", N, at)
		Feel.hold(0.07)
		Feel.nudge(0.22)})
	Heard.swing(0.7, lands)

## Up, over them and down among them.
func w_skyfall(N: Dictionary, _to: Unit, at: Vector3) -> void:
	var h := Hero.it
	var d := Vector2(at.x - h.at.x, at.z - h.at.z).length()
	Feel.gleam("w_skyfall_cast", {"at": h.at, "unit": me(), "level": N.level}, 0.6)
	Feel.sound("w_skyfall_cast", null, 1.0, 1.0, "shout_charge")
	Bits.cloud(h.at, 1.2)
	Moves.play("w_skyfall")
	Combat.lay(me(), {"id": "leaping", "of": 1.6, "free": true, "hidden": true})
	h.leap(at, 0.55 + d * 0.017, 2.4 + d * 0.13, func() -> void:
		Combat.lift(me(), "leaping")
		var p := h.at
		Fx.play("w_skyfall_area", {"at": p, "r": float(N.aoe.r), "t": 1.2, "level": N.level})
		Feel.sound("w_skyfall_hit", p, 1.4, 0.95, "leap_slam")
		Bits.cloud(p, 2.0)
		round_(N, 1.0, 2.6, 5.0, {"great": true, "quiet": true})
		Feel.hold(0.10, 0.0)
		Feel.nudge(0.45))

## Round and round for as long as it goes, wherever he runs; nothing holds or slows him. Pressed again it ends (Does.STOPS).
func w_steelstorm(N: Dictionary, _to: Unit, _at: Vector3) -> void: _storms(N, 0.022, 0.35, "You whirl and strike all round you. Nothing holds or slows you. Press it again and it ends.")

## The greater one goes on to its end, whatever he does: no other skill, no dodge, no jump meanwhile (Does.why_not, Hero), and he turns as wide as a heavy thing in motion does (Hero.HEFT).
func w_bladestorm(N: Dictionary, _to: Unit, _at: Vector3) -> void:
	Feel.gleam("w_bladestorm_cast", {"unit": me(), "at": me().at, "level": N.level}, 0.8)
	Heard.play("hero_%s_cry" % Heard.sex(), null, 0.8)
	_storms(N, 0.016, 0.2, "A storm of steel that nothing holds or slows, and that nothing ends before its time. You turn wide.")

func _storms(N: Dictionary, feel: float, metres: float, text: String) -> void:
	var id: String = N.id
	var G: Dictionary = N.goes
	var M := N.merged({"min": G.min, "max": G.max, "aoe": {"r": G.r, "most": G.get("most", 15)}}, true)
	for a in me().auras.duplicate(): if a.get("bad") and (a.get("root") or a.get("slow")): Combat.lift(me(), a.id)
	Hero.it.finish()
	Hero.it.whirl(float(G.of), id == "w_bladestorm")
	var fx := Fx.play(id + "_aura", {"unit": me(), "r": float(G.r) * _reach(), "t": float(G.of), "level": N.level})
	Feel.sound(id + "_cast", null, 1.0, 1.0, "shout_charge")
	var loop := id + "_loop" if Snd.has(id + "_loop") else "w_steelstorm_loop"
	Heard.on(loop)
	var ticks := roundi(float(G.of) / float(G.every))
	var beat := [0]      # one turn of the blade to each beat, loudest a hair before the blow; so with Snd.play, at its own pitch
	if Snd.has(id + "_turn"): Snd.play(id + "_turn", 0.9)
	own(N, {"of": float(G.of), "tick": float(G.every), "free": true, "spins": true, "text": text, "fx": fx,
		"on_tick": func(_u: Unit, _a: Dictionary) -> void:
			beat[0] += 1
			if Snd.has(id + "_turn") and beat[0] < ticks: Snd.play(id + "_turn", 0.9)
			for q in round_(M, 1.0, 0.0, 0.0, {"feel": feel}): Combat.throw(q, me().at, metres),
		"on_end": func(_u: Unit, _how: String) -> void:
			Heard.off(loop)
			if Snd.has(id + "_end"): Heard.play(id + "_end")
			Hero.it.whirls = minf(Hero.it.whirls, 0.05)})

func w_titan(N: Dictionary, _to: Unit, _at: Vector3) -> void:
	var G: Dictionary = N.goes
	shout(N, {"wave": G, "fx": Fx.play("w_titan_aura", {"unit": me(), "t": float(G.of), "level": N.level}), "on_end": func(_u: Unit, _how: String) -> void:
		Heard.play("w_titan_end")
		Hero.it.grow(1.0)})
	Hero.it.grow(float(N.own[0].get("big", 1.2)))      # the eye stays where it is, or nobody sees it (Robin, 2026-12-31: "visibly 20% in size")
	for u in Combat.near(me().at, 6.0): Combat.throw(u, me().at, 1.5)

## While he is a giant every swing sends out a wave.
static func titan_wave(T: Dictionary, k := 1.0) -> void:
	var G: Dictionary = T.get("wave", {})
	if G.is_empty(): return
	var h := me()
	var r := float(G.get("r", 6.0))
	Heard.play("w_titan_wave", null, 0.9)
	Fx.play("w_titan_area", {"at": h.at, "yaw": h.yaw, "r": r, "wide": deg_to_rad(float(G.get("arc", 140.0))), "t": 0.4, "level": h.level})
	var N := Does.num("w_titan")
	var i := 0
	for u in Combat.near(h.at, r):
		if absf(angle_difference(h.yaw, atan2(u.at.x - h.at.x, u.at.z - h.at.z))) > deg_to_rad(float(G.get("arc", 140.0))) * 0.5: continue
		Does.hit(N.merged({"min": G.min, "max": G.max}, true), u, k, {"among": 1 + i, "still": true})
		Combat.throw(u, h.at, 0.5)
		i += 1
		if i >= int(G.get("most", 6)): break

## The ground opens before him, and runs on.
func w_faultline(N: Dictionary, _to: Unit, at: Vector3) -> void:
	var h := me()
	var way := atan2(at.x - h.at.x, at.z - h.at.z) if at.distance_to(h.at) > 0.3 else h.yaw
	Hero.it.turn_to = way
	var lands := Moves.play("w_faultline", {"on": func() -> void:
		Hero.it.turn_to = null
		var from := h.at
		var long := float(N.get("len", 18.0))
		var wide := float(N.get("wide", 4.0))
		Fx.play("w_faultline_area", {"at": from, "yaw": way, "long": long, "wide": wide, "t": 1.4, "level": N.level})
		Feel.sound("w_faultline_hit", from, 1.3, 1.0, "leap_slam")
		Feel.nudge(0.25)
		Feel.hold(0.05)
		var u := Vector3(sin(way), 0, cos(way))
		var i := 0
		for q in Combat.near(from, long + 1.0):
			var d := q.at - from
			var along := d.dot(u)
			if along < -0.5 or along > long + q.r or absf(d.x * u.z - d.z * u.x) > wide * 0.5 + q.r: continue
			i += 1
			if i > int(N.get("aoe", {}).get("most", 10)): break
			Combat.later(maxf(0.0, along) / 42.0, func() -> void:
				Does.hit(N, q, 1.0, {"from": q.at - u, "feel": 0.045, "heavy": true})
				lays(N, q)
				Combat.throw(q, q.at - u, 0.8, 6.4))
		for j in range(0, int(long), 3): Combat.later(j / 42.0, func() -> void: Bits.cloud(from + u * (j + 1.0), 1.2))})
	Heard.swing(0.8, lands)

## Three of old come out of the light and fight beside him.
func w_ancestors(N: Dictionary, _to: Unit, _at: Vector3) -> void:
	var G: Dictionary = N.goes
	Feel.gleam("w_ancestors_cast", {"unit": me(), "at": me().at, "level": N.level}, 1.4)
	Feel.sound("w_ancestors_cast", null, 1.0, 1.0, "spell_grow")
	Combat.lay(me(), {"id": "w_ancestors", "of": float(G.of), "src": me()})
	Moves.play("w_ancestors", {"on": func() -> void:
		var h := me()
		Feel.nudge(0.3)
		for i in int(G.get("n", 3)):
			var a: float = h.yaw + PI + (i - 1) * 0.9
			var p := h.at + Vector3(sin(a), 0, cos(a)) * 2.2
			p.y = maxf(World.floor_at(p.x, p.z, h.at.y + 1.0), World.water(p.x, p.z))
			Fx.play("w_ancestors_area", {"at": p, "r": 1.0, "t": 0.8, "level": N.level})
			var f := Called.Friend.new("w_ancestors", p, float(G.of), i)
			f.every = float(G.every)
			f.on = func(u: Unit) -> void: Does.hit(N.merged({"min": G.min, "max": G.max, "great": false}, true), u, 1.0, {"from": f.at, "feel": 0.02, "still": true})
			Called.add(f)})

## A blade of light as large as a tower. It is a while on its way, and everybody sees it come.
func w_worldbreaker(N: Dictionary, _to: Unit, at: Vector3) -> void:
	var r := float(N.aoe.r)
	var wait := float(N.get("delay", 1.2))
	Hero.it.turn_to = atan2(at.x - me().at.x, at.z - me().at.z)
	Feel.sound("w_worldbreaker_cast", null, 1.2, 1.0, "spell_grow")
	Feel.gleam("w_worldbreaker_cast", {"unit": me(), "to": at, "t": wait, "level": N.level}, 1.2)
	Fx.play("w_worldbreaker_area", {"at": at, "r": r, "t": wait, "level": N.level})
	Moves.play("w_worldbreaker", {"quick": 0.62, "on": func() -> void: Hero.it.turn_to = null})
	Combat.later(wait, func() -> void:
		Fx.play("w_worldbreaker_hit", {"at": at, "r": r, "level": N.level})
		Feel.sound("w_worldbreaker_hit", at, 1.6, 0.8, "leap_slam")
		for u in Does.burst(N, at, r, 1.0, {"great": true, "quiet": true}):
			lays(N, u)
			Combat.lay(u, {"id": "dazed", "name": "Dazed", "of": 1.5, "stun": true, "bad": true, "src": me()})
			Combat.throw(u, at, 4.0, 7.5)
		Feel.hold(0.16, 0.0)
		Feel.slow(0.45, 0.25)
		Feel.nudge(0.6))

func w_blood_frenzy(N: Dictionary, to: Unit, _at: Vector3) -> void:
	var many := int(N.get("hits", 4))
	var every := float(N.get("hit_every", 0.2))
	Feel.gleam("w_blood_frenzy_cast", {"unit": me(), "to": to, "level": N.level}, 0.9)
	for i in many:
		Combat.later(i * every, func() -> void:
			if to.dead or me().dead: return
			var left := Hero.it.twin and i % 2 == 1
			if i == 0: Heard.play("w_blood_frenzy")      # his blood is up: once, and each blow only cuts and bites
			Heard.swing(0.6, Moves.play("w_blood_frenzy", {"to": to, "quick": 2.4, "off": left, "on": func() -> void:
				if not _there(to): return
				var n := Does.hit(N, to, 1.0, {"feel": 0.03 if i < many - 1 else 0.07, "from": me().at, "heard": true})
				if N.has("leech"): Combat.heal(me(), me(), n * float(N.leech), {"id": "w_blood_frenzy"})}), left))

func w_unbroken(_N: Dictionary, _to: Unit, _at: Vector3) -> void: pass
