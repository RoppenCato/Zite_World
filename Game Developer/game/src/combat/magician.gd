class_name Magician
extends RefCounted
## The magician's abilities, each a function of its own name: (N: its numbers, to: whom, at: where). Something cast comes here when the cast is through; what is held on (a channel) comes at its beginning,
## then <name>_beat every N.every seconds and <name>_end when it is over or broken. Costs, harm and what is laid on somebody: data/abilities.json. Effects <id>_cast _fly _hit _area _aura, sounds the same names.

static func me() -> Unit: return Combat.hero

# ---------------------------------------------------------------- the common parts

## to null: into the air, the way she looks.
static func spark(W: Dictionary, to: Unit) -> void:
	if to == null:
		var way: float = Main.it.view.yaw
		var u := Vector3(sin(way), 0, cos(way))
		Moves.play("swing", {"to": me().at + u * 10.0, "on": func() -> void:
			var from := Hero.it.spot("tip")
			var far := 14.0 * World.clear(from, from + u * 14.0)
			Feel.sound("m_wand_cast", null, 0.5, 1.0, "spark")
			Fx.play("m_wand_fly", {"from": from, "to": from + u * far, "t": far / float(W.get("speed", 24.0)), "level": Sheet.level, "school": W.school})})
		return
	Moves.play("swing", {"to": to, "on": func() -> void:
		if to.dead: return
		Feel.sound("m_wand_cast", null, 0.5, 1.0, "spark")
		Called.bolt("m_wand", Hero.it.spot("tip"), to, float(W.get("speed", 24.0)), func() -> void:
			var n := Does.hit(W, to, 1.0, {"id": "m_wand", "still": false})
			Extras.swung(to, n), {"school": W.school})})

## Thrown at somebody; as it comes there it does its harm and lays what it lays. more: func(to, n, crit)
static func bolt(N: Dictionary, to: Unit, more := Callable(), o := {}) -> void:
	var id: String = N.id
	Moves.play(str(o.get("move", "throw")), {"to": to, "on": func() -> void:
		if to.dead: return
		Feel.sound(id + "_go", null, 1.0, 1.0, "spell_go")
		Called.bolt(id, Hero.it.spot("tip"), to, float(N.get("speed", 28.0)), func() -> void:
			var n := Does.hit(N, to, float(o.get("k", 1.0)), {"from": me().at})
			var crit := Does.crit
			Warrior.lays(N, to)
			if more.is_valid(): more.call(to, n, crit), {"school": N.school, "level": N.level, "scale": o.get("scale", 1.0)})})

static func own(N: Dictionary, move := "", more := {}) -> void:
	var id: String = N.id
	Moves.play(move if move else id)
	Warrior.own(N, more)
	Feel.gleam(id + "_cast", {"unit": me(), "at": me().at, "level": N.level, "school": N.school, "t": 0.8}, 0.8)
	Feel.sound(id + "_cast", null, 1.0, 1.0, "spell_ready")

static func _goes(N: Dictionary) -> Dictionary: return N.merged({"min": N.goes.min, "max": N.goes.max, "aoe": N.goes, "great": false}, true)

# ---------------------------------------------------------------- bolts

func m_fireball(N: Dictionary, to: Unit, _at: Vector3) -> void:
	var P := Extras.eighth()
	bolt(N, to, func(u: Unit, _n: float, _crit: bool) -> void:
		Extras.landed("m_fireball", N, u.at, u)
		if P.is_empty(): return
		Fx.play("heart_of_the_phoenix_area", {"at": u.at, "r": float(P.w), "t": 0.8, "school": "fire"})
		for q in Combat.near(u.at, float(P.w)): if q != u: Does.hit(N, q, 1.0 + float(P.v) / 100.0, {"from": u.at, "among": 1}), {"k": 1.0 + float(P.get("v", 0.0)) / 100.0, "scale": 1.6 if P else 1.0})
func m_frostbolt(N: Dictionary, to: Unit, _at: Vector3) -> void: bolt(N, to, func(u: Unit, _n: float, _crit: bool) -> void: Extras.ice("m_frostbolt", u))
func m_ice_lance(N: Dictionary, to: Unit, _at: Vector3) -> void: bolt(N, to, func(u: Unit, _n: float, _crit: bool) -> void: Extras.ice("m_ice_lance", u))

func m_thunderbolt(N: Dictionary, to: Unit, _at: Vector3) -> void:
	bolt(N, to, func(u: Unit, _n: float, crit: bool) -> void:
		Does.spark(int(N.get("charges", 1)))
		if not crit: return
		var J: Dictionary = N.jump
		var done := [u]
		for i in int(J.n):
			var q := _next(u.at, float(J.r), done)
			if q == null: return
			done.append(q)
			Called.arc("m_thunderbolt", u, q)
			Heard.play("m_thunderbolt_jump", q.at)
			Does.hit(N, q, float(J.share), {"from": u.at, "among": 1}))

## The nearest within r that has not been struck yet.
static func _next(at: Vector3, r: float, done: Array) -> Unit:
	var best: Unit = null
	var m := INF
	for u in Combat.near(at, r):
		if u in done: continue
		var d := u.at.distance_to(at)
		if d < m:
			m = d
			best = u
	return best

## From one to the next, each leap seen and heard.
func m_chain_lightning(N: Dictionary, to: Unit, _at: Vector3) -> void:
	Moves.play("throw", {"to": to, "on": func() -> void:
		Feel.sound("m_chain_lightning_go", null, 1.2, 1.0, "spell_bolt")
		Called.arc("m_chain_lightning", Hero.it.spot("tip"), to)
		_leaps(N, to, [], 1.0)})

func _leaps(N: Dictionary, to: Unit, done: Array, k: float) -> void:
	done.append(to)
	var A: Dictionary = N.aoe
	Does.hit(N, to, k, {"from": (done[-2] as Unit).at if done.size() > 1 else me().at, "feel": 0.04, "great": done.size() == 1})
	Warrior.lays(N, to)
	if N.get("charge_each", true) or done.size() == 1: Does.spark(int(N.get("charges", 1)))
	if done.size() >= int(A.most): return
	var q := _next(to.at, float(A.r), done)
	if q == null: return
	Combat.later(0.11, func() -> void:
		if q.dead: return
		Called.arc("m_chain_lightning", to, q)
		_leaps(N, q, done, k * float(A.get("fall", 0.85))))

# ---------------------------------------------------------------- at once, on one

func m_cinderbrand(N: Dictionary, to: Unit, _at: Vector3) -> void:
	Moves.play("throw", {"to": to, "quick": 1.3, "on": func() -> void:
		if to.dead: return
		Fx.play("m_cinderbrand_hit", {"at": to.chest(), "unit": to, "level": N.level})
		Feel.sound("m_cinderbrand_hit", to.at, 1.0, 1.0, "spell_fire")
		if float(N.max) > 0.0: Does.hit(N, to, 1.0, {"quiet": true})
		var all := [to]
		for i in int(N.get("more", 0)):
			var q := _next(to.at, 10.0, all)
			if q: all.append(q)
		for u: Unit in all:
			Warrior.lays(N, u)
			for a in u.auras: if a.id == "m_cinderbrand" and not a.has("fx"): a.fx = Fx.play("m_cinderbrand_aura", {"unit": u})})

func m_hush(N: Dictionary, to: Unit, _at: Vector3) -> void:
	Moves.play("throw", {"to": to, "quick": 1.6})
	Fx.play("m_hush_hit", {"at": to.head(), "unit": to, "level": N.level})
	Feel.sound("m_hush_hit", to.at, 1.0, 1.0, "shield_stop")
	if float(N.max) > 0.0: Does.hit(N, to, 1.0, {"quiet": true})
	Combat.break_cast(to, float(N.get("silence", 4.0)))
	Combat._began(me(), to)

## The fire on somebody bursts, and every burn he bears leaps to all round him.
func m_wildfire(N: Dictionary, to: Unit, _at: Vector3) -> void:
	Moves.play("m_wildfire", {"to": to, "on": func() -> void:
		var at := to.at
		Fx.play("m_wildfire_area", {"at": at, "r": float(N.aoe.r), "t": 0.8, "level": N.level})
		Feel.sound("m_wildfire_hit", at, 1.2, 1.0, "spell_fire")
		var burns := to.auras.filter(func(a: Dictionary) -> bool: return a.has("dot") and a.school == "fire" and a.get("src") == me())
		for u in Does.burst(N, at, float(N.aoe.r), 1.0, {"feel": 0.06}):
			if u == to: continue
			for a: Dictionary in burns:
				var b := a.duplicate()
				for k: String in ["fx", "left", "t"]: b.erase(k)
				Combat.lay(u, b)})

## Every charge at once. Five of them daze.
func m_discharge(N: Dictionary, to: Unit, _at: Vector3) -> void:
	var c := Does.charges
	var E: Dictionary = N.get("extra", {})
	var add := c * float(E.get("each", 0.0))
	var at := to.at if to else me().at
	var full := c >= Does.most
	Does.spark(-1)
	Moves.play("m_discharge", {"to": to, "quick": 1.4})
	Called.arc("m_discharge", Hero.it.spot("tip"), to if to else me())
	Fx.play("m_discharge_area", {"at": at, "r": float(N.aoe.r), "t": 0.6, "level": N.level, "scale": 0.7 + 0.12 * c})
	Feel.sound("m_discharge_hit", at, 0.8 + 0.1 * c, 1.15 - 0.05 * c, "thunder" if full else "spell_bolt")
	for u in Does.burst(N.merged({"min": N.min + add, "max": N.max + add, "great": full}, true), at, float(N.aoe.r), 1.0, {}):
		if c >= 5 and N.has("full"): Combat.lay(u, (N.full as Dictionary).merged({"src": me()}))
	Extras.discharged(c, to)

# ---------------------------------------------------------------- round him, on him

func m_frost_ring(N: Dictionary, _to: Unit, _at: Vector3) -> void:
	var at := me().at
	Moves.play("m_frost_ring", {"quick": 1.4})
	Fx.play("m_frost_ring_area", {"at": at, "r": float(N.aoe.r), "t": 1.0, "level": N.level})
	Feel.sound("m_frost_ring_cast", null, 1.1, 1.0, "spell_ice")
	var i := 0
	var l := Combat.near(at, float(N.aoe.r)).slice(0, int(N.aoe.most))
	Combat.later(0.3, func() -> void: Extras.zero(l))
	for u in l:
		i += 1
		var j := i
		Combat.later(u.at.distance_to(at) / 34.0, func() -> void:
			if float(N.max) > 0.0: Does.hit(N, u, 1.0, {"from": at, "among": j})
			Warrior.lays(N, u)
			for a in u.auras: if a.id == "m_frost_ring" and not a.has("fx"): a.fx = Fx.play("m_frost_ring_aura", {"unit": u}))

func m_dragon(_N: Dictionary, _to: Unit, _at: Vector3) -> void: pass      # Dawnling hears Bus.used and comes, or goes (dawnling.gd; Curt)
func m_kindled_mind(N: Dictionary, _to: Unit, _at: Vector3) -> void: own(N)
func m_frost_ward(N: Dictionary, _to: Unit, _at: Vector3) -> void: own(N, "", {"fx": Fx.play("m_frost_ward_aura", {"unit": me()})})
func m_combustion(N: Dictionary, _to: Unit, _at: Vector3) -> void: own(N, "", {"fx": Fx.play("m_combustion_aura", {"unit": me()})})
func m_time_warp(N: Dictionary, _to: Unit, _at: Vector3) -> void: own(N, "", {"fx": Fx.play("m_time_warp_aura", {"unit": me()})})
func m_overload(N: Dictionary, _to: Unit, _at: Vector3) -> void:
	own(N, "", {"fx": Fx.play("m_overload_aura", {"unit": me()})})
	Does.spark(Does.most)

func m_crystal_tomb(N: Dictionary, _to: Unit, _at: Vector3) -> void:
	Does.attacking = false
	for a in me().auras.duplicate(): if a.get("bad") and (a.get("stun") or a.get("root") or a.get("slow") or a.has("dot")): Combat.lift(me(), a.id)
	Warrior.own(N, {"sealed": true, "still": true, "fx": Fx.play("m_crystal_tomb_aura", {"unit": me(), "t": float(N.own[0].of), "level": N.level}),
		"on_end": func(_u: Unit, _how: String) -> void:
			Fx.play("m_crystal_tomb_hit", {"at": me().at, "unit": me()})
			Heard.off("m_crystal_tomb_loop")
			Feel.sound("m_crystal_tomb_hit", me().at, 1.0, 1.0, "gbreak")})
	Feel.sound("m_crystal_tomb_cast", null, 1.0, 1.0, "spell_ice")
	Heard.on("m_crystal_tomb_loop")

## Further on, the way he goes; he stands before what is in the way. From the water it goes along the top of it, and out on a shore; from the land not into it.
func m_blink(N: Dictionary, _to: Unit, _at: Vector3) -> void:
	var h := Hero.it
	var I: Hands = Main.it.hands
	var way := h.yaw
	if I.run.length() > 0.1: way = Main.it.view.yaw + atan2(-I.run.x, I.run.y)
	var u := Vector3(sin(way), 0, cos(way))
	var from := h.at
	var to := from
	var left := float(N.get("len", 16.0))
	while left > 0.0:
		var n := to + u * 0.5
		n.y = maxf(World.floor_at(n.x, n.z, to.y + 0.6), World.height(n.x, n.z))
		if h.swim: n.y = maxf(n.y, World.water(n.x, n.z) - 1.18 * h.grown)
		if World.clear(to + Vector3(0, 1.0, 0), Vector3(n.x, to.y + 1.0, n.z)) < 0.99 or n.y - to.y > 0.9 or n.y - to.y < -4.0 or World.water(n.x, n.z) - n.y > 1.2: break
		var p := World.push(n, Hero.MOVE.r)
		if p.distance_to(n) > 0.35: break
		to = n
		left -= 0.5
	for a in me().auras.duplicate(): if a.get("bad") and (a.get("root") or a.get("slow") or a.get("stun")): Combat.lift(me(), a.id)
	Feel.gleam("m_blink_cast", {"at": from + Vector3(0, 1, 0), "from": from, "to": to, "yaw": way, "level": N.level}, 0.5)
	Feel.sound("m_blink_cast", null, 1.0, 1.0, "spell_go")
	h.place(to, way)
	h.gone = 1.0
	if h.fig.has_clip("blink_in"): h.act("blink_in", {"dur": 0.30, "hit": 0.4, "k": 70.0})
	Extras.landed("m_blink", N, from)
	Combat.later(0.07, func() -> void:
		h.gone = 0.0
		Fx.play("m_blink_hit", {"at": h.at + Vector3(0, 1, 0), "unit": me(), "level": N.level}))

# ---------------------------------------------------------------- held on

func m_blizzard(N: Dictionary, _to: Unit, at: Vector3) -> void:
	_storm = Fx.play("m_blizzard_area", {"at": at, "r": float(N.goes.r), "t": float(N.goes.of), "level": N.level, "school": "frost"})
	Heard.on("m_blizzard_loop", 1.0, at)
var _storm: Fx.Handle
func m_blizzard_beat(N: Dictionary, _to: Unit, at: Vector3) -> void:
	Feel.sound("m_blizzard_hit", at, 0.9, 1.0, "spell_ice")
	for u in Does.burst(_goes(N), at, float(N.goes.r), 1.0, {"still": true}):
		Warrior.lays(N, u)
		Extras.chills(u)
func m_blizzard_end(N: Dictionary, _to: Unit, at: Vector3) -> void:
	if _storm: _storm.stop()
	Heard.off("m_blizzard_loop")
	Extras.zero(Combat.near(at, float(N.goes.r)))

func m_wellspring(N: Dictionary, _to: Unit, _at: Vector3) -> void:
	_storm = Fx.play("m_wellspring_aura", {"unit": me(), "t": float(N.goes.of), "level": N.level})
	Heard.on("m_wellspring_loop")
func m_wellspring_beat(N: Dictionary, _to: Unit, _at: Vector3) -> void: Combat.gain(me().power_max * float(N.goes.get("mana_pct", 12.0)) / 100.0)
func m_wellspring_end(_N: Dictionary, _to: Unit, _at: Vector3) -> void:
	if _storm: _storm.stop()
	Heard.off("m_wellspring_loop")
	if me().power > me().power_max * 0.95: Heard.play("m_wellspring_end")

# ---------------------------------------------------------------- the great ones

## A burning rock out of the sky, and the ground burns on where it came down.
func m_meteor(N: Dictionary, _to: Unit, at: Vector3) -> void:
	var wait := float(N.get("delay", 0.9))
	var r := float(N.aoe.r)
	var from := at + Vector3(sin(me().yaw + 2.2) * 9.0, 26.0, cos(me().yaw + 2.2) * 9.0)
	Moves.play("m_meteor", {"to": at})
	Fx.play("m_meteor_fly", {"from": from, "to": at, "t": wait, "r": r, "level": N.level})
	Feel.sound("m_meteor_fly", at, 1.2, 1.0, "spell_go")
	Combat.later(wait, func() -> void:
		Fx.play("m_meteor_hit", {"at": at, "r": r, "level": N.level})
		Feel.sound("m_meteor_hit", at, 1.6, 0.85, "leap_slam")
		for u in Does.burst(N, at, r, 1.0, {"great": true, "quiet": true}):
			Warrior.lays(N, u)
			Combat.throw(u, at, 2.6, 6.0)
		Feel.hold(0.13, 0.0)
		Feel.nudge(0.45)
		if not N.has("goes"): return
		var M := _goes(N)
		Called.ground("m_meteor", at, float(N.goes.get("r", r)), float(N.goes.of), float(N.goes.every), func() -> void: Does.burst(M, at, float(N.goes.get("r", r)), 1.0, {"dot": true, "quiet": true})))

static func _way(at: Vector3) -> float: return atan2(at.x - me().at.x, at.z - me().at.z) if Vector2(at.x - me().at.x, at.z - me().at.z).length() > 0.4 else me().yaw

## It drifts ahead and strikes at whoever is near it, again and again.
func m_ball_lightning(N: Dictionary, _to: Unit, at: Vector3) -> void:
	var way := _way(at)
	var u := Vector3(sin(way), 0, cos(way))
	var G: Dictionary = N.goes
	var M := _goes(N)
	Moves.play("throw", {"to": at if at != me().at else null, "on": func() -> void:
		Feel.sound("m_ball_lightning_cast", null, 1.0, 1.0, "spell_bolt")
		var b := Called.Drift.new("m_ball_lightning", me().at + u * 1.0, u * float(N.get("speed", 3.4)), float(G.of), 1.25)
		b.every = float(G.every)
		b.t = 0.25
		b.on = func(me_: Called.Drift) -> void:
			var l := Combat.near(me_.at, float(G.r))
			l.sort_custom(func(p: Unit, q: Unit) -> bool: return p.at.distance_squared_to(me_.at) < q.at.distance_squared_to(me_.at))
			for i in mini(l.size(), int(G.most)):
				Called.arc("m_ball_lightning", me_, l[i])
				Does.hit(M, l[i], 1.0, {"from": me_.at, "among": i, "still": true})
		Called.add(b)})

## Old ice rolls ahead and throws shards at all near it; at the end it bursts.
func m_glacier_orb(N: Dictionary, _to: Unit, at: Vector3) -> void:
	var way := _way(at)
	var u := Vector3(sin(way), 0, cos(way))
	var G: Dictionary = N.goes
	var M := _goes(N)
	Moves.play("throw", {"to": at if at != me().at else null, "on": func() -> void:
		Feel.sound("m_glacier_orb_cast", null, 1.0, 1.0, "spell_ice")
		var b := Called.Drift.new("m_glacier_orb", me().at + u * 1.0, u * float(N.get("speed", 6.0)), float(G.of), 1.1)
		b.every = float(G.every)
		b.t = 0.2
		b.on = func(me_: Called.Drift) -> void:
			var i := 0
			for q in Combat.near(me_.at, float(G.r)):
				i += 1
				if i > int(G.most): break
				var w := q
				if i == 1: Heard.play("m_glacier_orb_shard", me_.at)
				Called.bolt("m_glacier_orb", me_.chest(), q, 26.0, func() -> void:
					Does.hit(M, w, 1.0, {"from": w.at - u, "still": true, "among": 1})
					Warrior.lays(N, w), {"school": "frost"})
		b.last = func(me_: Called.Drift) -> void:
			var B: Dictionary = N.burst
			Fx.play("m_glacier_orb_area", {"at": me_.at, "r": float(B.r), "t": 0.9, "level": N.level})
			Feel.sound("m_glacier_orb_hit", me_.at, 1.3, 0.9, "gbreak")
			for q in Does.burst(N.merged({"min": B.min, "max": B.max, "aoe": B, "great": true}, true), me_.at, float(B.r), 1.0, {"quiet": true}):
				Warrior.lays(N, q)
				Combat.throw(q, me_.at, 1.5, 3.5)
		Called.add(b)})

## A bird of fire burns its way ahead, comes back and fights beside him; while it lives he rises again out of its ashes.
func m_phoenix(N: Dictionary, _to: Unit, at: Vector3) -> void:
	var way := _way(at)
	var u := Vector3(sin(way), 0, cos(way))
	var from := me().at
	var long := float(N.get("len", 28.0))
	var wide := float(N.get("wide", 6.0))
	var G: Dictionary = N.goes
	Moves.play("up")
	Fx.play("m_phoenix_fly", {"from": from + Vector3(0, 1.6, 0), "to": from + u * long + Vector3(0, 2.2, 0), "t": 0.9, "wide": wide, "level": N.level})
	Fx.play("m_phoenix_area", {"at": from, "yaw": way, "long": long, "wide": wide, "t": 2.5, "level": N.level})
	Feel.sound("m_phoenix_go", null, 1.5, 1.0, "spell_fire")
	Feel.nudge(0.35)
	for q in Combat.near(from, long + 1.0):
		var d := q.at - from
		var along := d.dot(u)
		if along < -0.5 or along > long + q.r or absf(d.x * u.z - d.z * u.x) > wide * 0.5 + q.r: continue
		Combat.later(maxf(0.0, along) / long * 0.9, func() -> void:
			Does.hit(N, q, 1.0, {"from": q.at - u, "feel": 0.05, "great": true})
			Combat.throw(q, q.at - u, 1.8, 3.0))
	Warrior.own(N, {"rises": float(N.get("rise", 0.4))})
	Combat.later(0.9, func() -> void:
		var b := Called.Friend.new("m_phoenix", from + u * long, float(G.of) - 0.9, 0, true)
		b.every = float(G.every)
		b.reach = 3.0
		b.runs = 13.0
		var M := _goes(N)
		b.on = func(q: Unit) -> void:
			Fx.play("m_phoenix_hit", {"at": q.chest(), "unit": q, "r": float(G.r), "level": N.level})
			Heard.play("m_phoenix_attack", q.at)
			Does.burst(M, q.at, float(G.r), 1.0, {"still": true})
		Called.add(b))

## A storm stands over him: every second it finds somebody.
func m_stormcaller(N: Dictionary, _to: Unit, _at: Vector3) -> void:
	var G: Dictionary = N.goes
	var M := _goes(N)
	own(N, "", {"fx": Fx.play("m_stormcaller_aura", {"unit": me(), "t": float(G.of), "level": N.level})})
	Feel.sound("m_stormcaller_go", null, 1.3, 1.0, "thunder")
	var g := Called.ground("m_stormcaller", me().at, 0.0, float(G.of), float(G.every), func() -> void:
		var l := Combat.near(me().at, minf(24.0, float(G.r))).filter(func(q: Unit) -> bool: return q.in_fight or q == Combat.target)
		if l.is_empty(): return
		for i in mini(int(G.get("most", 1)), l.size()):
			var q: Unit = Combat.target if i == 0 and Combat.target in l else l[randi() % l.size()]
			Fx.play("m_stormcaller_hit", {"at": q.at, "unit": q, "level": N.level})
			Does.hit(M, q, 1.0, {"from": q.at + Vector3(0.1, 0, 0), "still": true, "id": "m_stormcaller"}), {"part": "_sky", "school": "thunder", "first": 0.6})
	g.foe = false

## The sky breaks open: rocks, spears of ice and lightning on one great piece of ground.
func m_cataclysm(N: Dictionary, _to: Unit, at: Vector3) -> void:
	var G: Dictionary = N.goes
	var r := float(G.r)
	Moves.play("m_cataclysm", {"to": at})
	Feel.sound("thunder", at, 1.6, 0.9)
	Feel.nudge(0.6)
	var S: Array = G.get("schools", ["fire", "frost", "thunder"])
	var n := [0]
	Called.ground("m_cataclysm", at, r, float(G.of), float(G.every), func() -> void:
		var school: String = S[n[0] % S.size()]
		n[0] += 1
		for i in 3:
			var a := randf() * TAU
			var p := at + Vector3(sin(a), 0, cos(a)) * r * sqrt(randf())
			p.y = maxf(World.height(p.x, p.z), World.water(p.x, p.z))
			Fx.play("m_cataclysm_hit", {"at": p, "r": 3.0, "school": S[(n[0] + i) % S.size()], "level": N.level})
		Feel.sound({"fire": "m_meteor_hit", "frost": "m_blizzard_hit", "thunder": "m_stormcaller_hit"}[school], at, 1.2, randf_range(0.8, 1.1))
		Feel.hold(0.03)
		for u in Does.burst(_goes(N).merged({"school": school}, true), at, r, 1.0, {"still": true, "quiet": true}): if randf() < 0.35: Combat.throw(u, at, 0.4, 3.6), {"first": 0.35})
