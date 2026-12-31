class_name FxMage
extends RefCounted
## The magician. _cast {unit, t} while he gathers; _fly {from, to, t}; _hit {at, crit, level}; _aura {unit} what stays on somebody until stop(); _area {at, r, t} a place.
## Static Charges: `var h := Fx.play("m_static_aura", {"unit": hero, "charges": 1})`, then h.set_n(3) ... h.set_n(0).

func _near(p: Vector3) -> bool: return p.y - Fx.ground(p.x, p.z) < 2.6
func _round(i: int, n: int, r: float, off := 0.0) -> Vector3: return Vector3(sin(TAU * i / n + off) * r, 0, cos(TAU * i / n + off) * r)

# ---------------------------------------------------------------- the small bolt of the staff

func m_wand_fly(e: FxOne) -> void:
	e.fly(30.0, 0.15)
	e.flare(0, 0.55, 0.55, 0.0, {"a": 0.5, "go": 0.1})
	e.flare(1, 0.26, 0.26, 0.0, {"turn": 5.0, "rays": 5.0, "go": 0.08})
	e.trail(1, 0.13, 0.22)
	e.emit(16.0, 8, {"life": 0.5, "s0": 0.10, "s1": 0.02, "wild": 0.3})

func m_wand_hit(e: FxOne) -> void:
	e.flare(1, 0.15, 0.6, 0.18, {"near": 0.3})
	e.flare(4, 0.15, 0.55, 0.26, {"near": 0.3})
	e.swarm(12, 8, 0.45, {"r1": 0.7, "s0": 0.12, "s1": 0.03, "spin": 3.0})
	e.lamp(4.0, 1.4, 0.22)

# ---------------------------------------------------------------- fire

func m_fireball_cast(e: FxOne) -> void:
	e.hold(0.22)
	var secs := maxf(e.num("t", 2.0), 0.3)
	e.flare(0, 0.9, 0.9, 0.0, {"on": "hands", "a": 0.6})
	var core := e.flare(2, 0.2, 0.2, 0.0, {"on": "hands", "turn": 2.0})
	var lick := e.flame(0.2, 0.3, 0.0, {"on": "hands", "at": Vector3(0, -0.10, 0), "cards": 5})
	e.each(func(_dt: float) -> void:
		var g := minf(e.t / secs, 1.0)
		FxOne.put(core, "F", Vector4(2, 0.09 + 0.20 * g, 0.3, 2.0))
		FxOne.put(lick, "F", Vector4(0.18 + 0.36 * g, 0.26 + 0.52 * g, 0, 0)))
	for h: String in ["hand_r", "hand_l"]: e.flame(0.18, 0.34, 0.0, {"on": h, "at": Vector3(0, -0.05, 0), "cards": 3, "a": 0.85})
	e.swarm(20, 1, -0.5, {"on": "hands", "r0": 1.0, "r1": 0.06, "ease": -1.8, "s0": 0.05, "s1": 0.025, "stretch": 1.3, "turn": 2.2})
	e.emit(14.0, 1, {"on": "hands", "wide": 0.2, "up": 1.1, "life": 0.9, "s0": 0.035, "s1": 0.012, "wild": 0.5, "fall": -0.6})
	e.ground(1, 1.2 + 0.3 * e.lv, 0.0, {"on": "feet", "which": 1, "a": 0.5 + 0.3 * e.lv, "grow": minf(secs, 1.6), "turn": 0.5})
	e.lamp(7.0, 2.2, 0.0, {"on": "hands", "at": Vector3.ZERO})

func m_fireball_fly(e: FxOne) -> void:
	e.fly(24.0, 0.4)
	e.flare(0, 1.15, 1.15, 0.0, {"a": 0.55, "go": 0.12})
	e.flare(2, 0.36, 0.36, 0.0, {"turn": 3.5, "go": 0.08})
	e.trail(0, 0.40, 0.42)
	e.trail(1, 0.12, 0.26, {"hot": 1.8})
	e.trail(4, 0.24, 0.85, {"c": "earth", "a": 0.35, "add": 0.0, "hot": 0.0})
	e.emit(46.0, 2, {"kinds": 2, "life": 0.42, "s0": 0.20, "s1": 0.05, "wild": 0.5, "up": 0.5, "wide": 0.12})
	e.emit(40.0, 1, {"life": 0.7, "s0": 0.045, "s1": 0.012, "wild": 1.5, "fall": 2.5, "stretch": 1.2, "of": 0})
	if e.lv >= 0.4: for i in 2: e.trail(1, 0.07, 0.34, {"at": Vector3(0, 0, 0), "f": func() -> Vector3: return e.at + e._basis * Vector3(cos(e.t * 8.0 + PI * i), sin(e.t * 8.0 + PI * i), 0) * 0.34 * e.k})
	e.lamp(9.0, 3.0, 0.0, {"at": Vector3.ZERO})

func m_fireball_hit(e: FxOne) -> void:
	e.flare(1, 0.4, 1.7, 0.17, {"near": 0.5, "rays": 11.0})
	e.flare(0, 1.4, 2.4, 0.38, {"a": 0.8})
	e.flare(3, 0.45, 1.35, 0.52, {"near": 0.3})
	e.flare(3, 0.30, 0.95, 0.46, {"near": 0.35, "at": Vector3(0.35, 0.35, 0), "d": 0.05})
	e.flare(3, 0.25, 0.80, 0.42, {"near": 0.35, "at": Vector3(-0.4, 0.1, 0.1), "d": 0.08})
	e.swarm(20, 2, 0.62, {"r0": 0.2, "r1": 1.35, "rise": 0.8, "kinds": 2.0, "s0": 0.30, "s1": 0.10})
	e.swarm(32 if not e.crit else 48, 1, 0.75, {"r1": 2.6, "s0": 0.06, "s1": 0.015, "stretch": 1.8, "fall": 7.0})
	e.puff(6, 1.1, "4a3630", {"r0": 0.2, "r1": 0.8, "rise": 1.3, "s0": 0.3, "s1": 0.85, "a": 0.45, "d": 0.12})
	if _near(e.at):
		e.ground(2, 2.4, 0.42, {"a": 0.8})
		e.ground(3, 1.25, 3.2, {"a": 0.8, "grow": 0.1})
	e.lamp(11.0, 5.0, 0.42)
	if e.crit:
		e.flare(4, 0.4, 2.2, 0.36, {"near": 0.4})
		e.ground(11, 2.6, 0.5, {"grow": 0.15, "a": 0.7})

## Somebody burns.
func m_fireball_aura(e: FxOne) -> void:
	e.hold(0.4)
	var h := e.unit.tall if e.unit else 1.8
	var w := (e.unit.r if e.unit else 0.5) * 2.0
	e.flame(w * 0.75, h * 0.42, 0.0, {"on": "mid", "cards": 5, "a": 0.85, "at": Vector3(0, -0.1, 0)})
	e.flame(w * 0.45, h * 0.30, 0.0, {"on": "chest", "cards": 3, "at": Vector3(0.18, 0.05, 0.1), "a": 0.8})
	e.flame(w * 0.45, h * 0.26, 0.0, {"on": "feet", "cards": 3, "at": Vector3(-0.2, 0.1, 0.15), "a": 0.8})
	e.swarm(12, 1, -1.1, {"on": "mid", "r0": 0.3, "r1": 0.5, "rise": 1.3, "s0": 0.035, "s1": 0.012, "wob": 0.15, "tall": h * 0.5})
	e.lamp(5.0, 1.2, 0.0, {"on": "mid"})

func m_cinderbrand_hit(e: FxOne) -> void:
	e.flare(4, 1.3, 0.35, 0.30, {"near": 0.4})
	e.flare(1, 0.3, 1.0, 0.22, {"near": 0.4, "d": 0.12})
	e.flare(3, 0.3, 0.8, 0.42, {"near": 0.3, "d": 0.12})
	e.swarm(20, 1, 0.55, {"r1": 1.5, "s0": 0.05, "stretch": 1.4, "fall": 3.0, "d": 0.12})
	e.lamp(6.0, 2.4, 0.4)

## A brand that glows on his breast, and small fires at his feet.
func m_cinderbrand_aura(e: FxOne) -> void:
	e.hold(0.4)
	e.ground(1, 0.95, 0.0, {"on": "feet", "which": 1, "a": 0.9, "turn": 0.8, "grow": 0.4})
	for i in 4: e.flame(0.24, 0.55, 0.0, {"on": "feet", "at": _round(i, 4, 0.62), "cards": 3, "turns": true, "a": 0.9})
	e.swarm(12, 1, -1.2, {"on": "feet", "r0": 0.6, "r1": 0.45, "ball": 0.0, "rise": 1.9, "s0": 0.035, "s1": 0.01, "turn": 2.5})
	e.flare(2, 0.16, 0.16, 0.0, {"on": "chest", "near": 0.5, "turn": 2.0})
	e.lamp(4.0, 1.0, 0.0, {"on": "feet"})

func m_wildfire_area(e: FxOne) -> void:
	var r: float = e.num("r", 9.0)
	e.k = 1.0
	e.down()
	e.flare(1, 0.5, 2.2, 0.2, {"near": 0.5})
	e.flare(3, 0.6, 1.9, 0.6, {"near": 0.3})
	e.ground(2, r, 0.7, {"a": 0.95, "at": Vector3.ZERO})
	for i in 24:
		var a := i * 2.4
		var d := r * sqrt((i + 1.0) / 24.0)
		e.flame(1.2, 2.1 * (0.7 + 0.5 * fposmod(i * 0.618, 1.0)), 0.8, {"at": Vector3(sin(a) * d, 0, cos(a) * d), "d": 0.55 * d / r, "cards": 3})
	e.swarm(48, 1, 0.9, {"r1": r * 0.8, "ball": 0.25, "s0": 0.07, "s1": 0.02, "stretch": 1.6, "rise": 0.6, "fall": 2.0})
	e.swarm(32, 2, 0.75, {"r0": 0.4, "r1": r * 0.7, "ball": 0.12, "kinds": 2.0, "s0": 0.42, "s1": 0.12, "rise": 0.5})
	e.lamp(16.0, 5.0, 0.6)

func m_combustion_aura(e: FxOne) -> void:
	e.hold(0.5)
	e.shell("tube", 4, Vector3(0.80, 1.15, 0.80), 0.0, {"on": "feet", "fine": 3.0, "flow": 1.3, "a": 0.5, "s0": 0.6})
	for i in 5: e.flame(0.34, 0.75, 0.0, {"on": "feet", "at": _round(i, 5, 0.75), "cards": 3})
	e.swarm(32, 1, -1.0, {"on": "feet", "r0": 0.7, "r1": 0.9, "ball": 0.0, "rise": 2.8, "turn": 3.0, "s0": 0.05, "s1": 0.015, "stretch": 0.8})
	e.ground(1, 1.6, 0.0, {"on": "feet", "which": 1, "turn": 1.2})
	e.ground(0, 2.4, 0.0, {"on": "feet", "a": 0.45})
	e.lamp(7.0, 1.3, 0.0, {"on": "feet", "at": Vector3(0, 0.5, 0)})

# ---- Meteor: a mark in signs, a burning rock with a tail out of the sky, earth and fire, a crater that glows

func m_meteor_cast(e: FxOne) -> void:
	m_fireball_cast(e)
	e.beam(2, e.place("hands"), e.place("hands") + Vector3(0, 7, 0), 0.35, 0.0, {"a": 0.55, "flow": 2.0})
	e.ground(0, 2.2, 0.0, {"on": "feet", "a": 0.5})

## o: to or at (where), r, t (how long it falls).
func m_meteor_fly(e: FxOne) -> void:
	var where: Vector3 = e.to if e.o.has("to") else e.at
	var r: float = e.num("r", 6.0)
	var secs: float = e.num("t", 1.1)
	var toward: Variant = e.o.get("from", where + Vector3(9, 0, 7))
	var side: Vector3 = ((toward if toward is Vector3 else (toward as Unit).at) - where) * Vector3(1, 0, 1)
	side = side.normalized() if side.length() > 0.5 else Vector3(0.7, 0, 0.7)
	side = side.rotated(Vector3.UP, 0.9)
	e.from = where + side * 15.0 + Vector3(0, 30, 0)
	e.to = where
	e.to_unit = null
	e.o = e.o.merged({"t": secs}, true)
	e.fly(30.0, 0.0)
	var s := 0.24 * r * 0.9
	e.rock("rock", s, 0.0, {"fire": 1.0, "stone": "3a2620", "turn": Vector2(3.1, 2.2), "go": 0.02})
	e.flare(0, s * 4.2, s * 4.2, 0.0, {"a": 0.75, "go": 0.08})
	e.flare(3, s * 1.7, s * 1.7, 0.0, {"go": 0.05, "low": true, "a": 0.9})
	e.trail(0, s * 1.75, 0.60, {"hot": 1.7})
	e.trail(0, s * 1.0, 0.38, {"hot": 2.0})
	e.trail(4, s * 1.3, 1.5, {"c": "earth", "a": 0.6, "add": 0.0, "hot": 0.1})
	e.emit(110.0, 2, {"kinds": 2, "wide": s * 0.7, "life": 0.55, "s0": s * 0.7, "s1": 0.1, "wild": 1.2})
	e.emit(70.0, 1, {"wide": s, "life": 0.9, "s0": 0.09, "s1": 0.02, "wild": 3.0, "stretch": 1.2, "of": 0})
	e.lamp(24.0, 6.0, 0.0, {"at": Vector3.ZERO})
	# where it will strike
	var h := Fx.play("meteor_sign", {"school": "fire", "at": Vector3(where.x, Fx.ground(where.x, where.z), where.z), "r": r, "t": secs})
	e.keep(h)

func meteor_sign(e: FxOne) -> void:
	var r: float = e.num("r", 6.0)
	var secs: float = e.num("t", 1.1)
	e.k = 1.0
	e.ground(1, r, secs + 0.05, {"which": 1, "grow": secs * 0.8, "turn": 0.7})
	e.ground(0, r, secs + 0.05, {"a": 0.5})
	e.swarm(32, 1, -0.7, {"r0": r * 0.95, "r1": r * 0.7, "ball": 0.0, "rise": 2.4, "s0": 0.05, "s1": 0.015, "stretch": 0.8})
	e.later(secs, e.stop)

## Where it came down the ground burns on: {at, r, t}
func m_meteor_area(e: FxOne) -> void:
	var r := e.wide(6.0)
	e.hold(1.0)
	e.ground(3, r * 0.95, 0.0, {"grow": 0.4, "go": 1.5})
	for i in 9: e.flame(0.9, 1.3 * (0.7 + 0.6 * fposmod(i * 0.618, 1.0)), 0.0, {"at": e.spot(sin(i * 2.4) * r * 0.8 * sqrt((i + 0.5) / 9.0), cos(i * 2.4) * r * 0.8 * sqrt((i + 0.5) / 9.0)), "cards": 3, "go": 0.8})
	e.swarm(32, 1, -1.8, {"r0": r * 0.2, "r1": r * 0.85, "ball": 0.0, "rise": 2.6, "s0": 0.05, "s1": 0.012, "wob": 0.4})
	e.lamp(r * 1.8, 1.8, 0.0, {"at": Vector3(0, 0.8, 0)})

func m_meteor_hit(e: FxOne) -> void:
	var r: float = e.num("r", 6.0)
	e.k = 1.0
	e.down()
	var q := r / 6.0
	e.flare(1, 1.5 * q, 7.0 * q, 0.22, {"near": 1.0, "rays": 13.0, "at": Vector3(0, 1.0, 0)})
	e.flare(0, 6.0 * q, 9.0 * q, 0.45, {"a": 0.7, "at": Vector3(0, 1.2, 0)})
	for i in 6:
		var p := _round(i, 6, 1.7 * q, 0.4) + Vector3(0, 0.9 + 0.8 * (i % 3), 0) * q
		e.flare(3, 0.9 * q, (2.7 + 0.8 * (i % 2)) * q, 0.44 + 0.06 * (i % 3), {"at": p, "d": 0.03 * i, "near": 0.4})
	e.flare(3, 1.4 * q, 3.9 * q, 0.62, {"at": Vector3(0, 3.6, 0) * q, "d": 0.05, "tall": 1.2})
	e.flame(4.4 * q, 7.5 * q, 0.75, {"cards": 9})
	for i in 9: e.flame(1.2 * q, 1.9 * q, 0.8, {"at": _round(i, 9, r * 0.8, 0.2), "cards": 3, "d": 0.05})      # then it stands in a ring about them, open in the middle
	e.ground(2, r * 1.7, 0.75, {})
	e.ground(2, r * 1.15, 0.6, {"d": 0.10, "hot": 2.0})
	e.ground(3, r * 0.95, 9.0, {"grow": 0.1})
	e.ground(5, r * 0.98, 7.5, {"grow": 0.22, "a": 1.0, "hot": 1.8})
	e.ground(0, r * 0.9, 3.0, {"a": 0.8})
	e.rock("rubble20", 2.6 * q, 1.5, {"out": 6.0, "up": 9.5, "fire": 0.8, "stone": "4a3428"})
	e.rock("rubble12", 1.8 * q, 1.2, {"out": 9.0, "up": 5.5, "stone": "5d4630"})
	e.swarm(72, 1, 1.25, {"r1": r * 1.25, "s0": 0.12, "s1": 0.02, "stretch": 1.7, "fall": 9.0, "dir": Vector3.UP, "tight": 0.45})
	e.swarm(32, 2, 0.75, {"r0": 0.6, "r1": r * 0.85, "ball": 0.4, "kinds": 2.0, "s0": 0.8 * q, "s1": 0.2, "rise": 1.6})
	e.puff(20, 1.8, "57443a", {"r0": r * 0.4, "r1": r * 1.15, "ball": 0.1, "rise": 1.0, "s0": 0.8 * q, "s1": 1.9 * q, "a": 0.42, "d": 0.10})
	e.puff(12, 2.4, "3a302e", {"at": Vector3(0, 2.6, 0) * q, "r0": 0.4, "r1": 1.6, "rise": 5.5 * q, "s0": 1.0 * q, "s1": 2.6 * q, "a": 0.5, "d": 0.2, "spread": 0.35})
	for i in 7: e.flame(0.8, 1.2 * (0.7 + 0.5 * fposmod(i * 0.618, 1.0)), 6.5 * (0.5 + 0.35 * fposmod(i * 0.37, 1.0)), {"at": _round(i, 7, r * (0.25 + 0.5 * fposmod(i * 0.618, 1.0)), 0.3), "cards": 3, "d": 0.3})
	e.swarm(20, 1, 6.5 * 0.8, {"r0": r * 0.2, "r1": r * 0.8, "ball": 0.0, "rise": 3.0, "s0": 0.045, "s1": 0.01, "spread": 1.0, "wob": 0.4, "d": 0.5})
	e.lamp(30.0, 9.0, 0.8, {"at": Vector3(0, 2.5, 0)})
	e.lamp(11.0, 2.2, 6.5, {"at": Vector3(0, 0.8, 0), "d": 0.3})

# ---- Phoenix

func m_phoenix_cast(e: FxOne) -> void:
	m_fireball_cast(e)
	e.bird(0.55, 0.0, {"on": "head", "at": Vector3(0, 0.9, 0), "beat": 7.0, "a": 0.8})
	e.ground(0, 2.4, 0.0, {"on": "feet", "a": 0.6})

## It flies its path: from, to, t. The ground burns under it.
func m_phoenix_fly(e: FxOne) -> void:
	e.to_unit = null
	e.fly(15.0, 0.6)
	e.bird(3.4, 0.0, {"beat": 7.0, "go": 0.3, "swing": 0.55})
	_bird_light(e, 3.4)
	e.trail(0, 0.9, 0.5)

## The ground burns under its way: {at, yaw, long, wide, t}
func m_phoenix_area(e: FxOne) -> void:
	var secs: float = e.num("t", 2.5)
	var L: float = e.num("long", 28.0)
	var w: float = e.num("wide", 6.0) * 0.5
	e.k = 1.0
	e.down()
	e.ground(9, w, secs + 1.2, {"long": L, "grow": 1.0})
	var n := int(L / 1.3)
	for i in n:
		var z := (i + 0.6) * L / n
		var s := 0.8 + 0.7 * fposmod(i * 0.618, 1.0)
		e.flame(0.9 * s, 1.5 * s, secs * (0.7 + 0.5 * fposmod(i * 0.37, 1.0)), {"at": e.spot(sin(i * 5.1) * w * 0.72, z), "d": 0.85 * z / L, "cards": 3})
	e.lamp(9.0, 2.5, secs, {"at": Vector3(0, 1, L * 0.5)})

func _bird_light(e: FxOne, s: float) -> void:
	e.flare(0, s * 1.15, s * 1.15, 0.0, {"a": 0.45, "on": "mid" if e.unit else ""})
	e.emit(60.0, 2, {"kinds": 2, "wide": s * 0.40, "life": 0.7, "s0": 0.30, "s1": 0.05, "wild": 0.6, "up": -0.4})
	e.emit(46.0, 1, {"wide": s * 0.6, "life": 1.2, "s0": 0.05, "s1": 0.012, "wild": 0.8, "fall": 1.0})
	e.emit(7.0, 14, {"wide": s * 0.4, "life": 1.8, "s0": 0.18, "s1": 0.10, "wild": 0.4, "fall": 0.7, "air": 2.5, "add": 0.7})
	e.lamp(16.0, 4.0, 0.0, {"at": Vector3.ZERO})

## It stays and fights: {unit} the called one, or {at} and move().
func m_phoenix_aura(e: FxOne) -> void:
	e.hold(0.6)
	e.bird(1.25, 0.0, {"on": "mid", "at": Vector3(0, 1.1, 0), "beat": 5.0, "go": 0.6})      # small enough that he sees past it
	_bird_light(e, 1.25)

func m_phoenix_hit(e: FxOne) -> void:
	m_fireball_hit(e)
	e.swarm(12, 14, 1.3, {"r1": 1.8, "s0": 0.24, "s1": 0.12, "fall": 1.2, "spin": 2.0})

# ---- the wild phoenix (Heart of the Phoenix): it springs out of a Fireball's burst and stays with whom it struck. The great one is gold, slow and as wide as a gate; this one is orange, no larger than an eagle, beats twice as fast and never flies straight

## {at, to}: out of the burst on `to`, wherever it is called from. The one that has just been called to circle waits until this one is up, and goes on from there.
func wild_phoenix_cast(e: FxOne) -> void:
	e.k = 1.0
	if e.to_unit: e.at = e.to_unit.chest()
	for q in e.fx.ones:
		if q.id != "wild_phoenix_aura" or q.over < INF or q.t > 0.2 or not q.o.has("wild"): continue
		q.o.wild.p = e.at + Vector3(0, 2.6, 0)
		q.o.wild.away = q.t + 0.60
		q.o.wild.waits = q.t + 0.55
	e.flare(3, 0.35, 1.0, 0.40, {"near": 0.3})
	e.swarm(20, 2, 0.75, {"r0": 1.0, "r1": 0.25, "ball": 0.0, "rise": 2.6, "turn": 7.0, "kinds": 2.0, "s0": 0.34, "s1": 0.10, "spread": 0.3})
	e.swarm(12, 14, 1.2, {"r0": 0.2, "r1": 1.4, "rise": 1.0, "fall": 1.4, "s0": 0.20, "s1": 0.10, "spin": 2.5})
	var b := e.bird(0.95, 0.75, {"beat": 15.0, "swing": 0.85})
	e.each(func(_dt: float) -> void:
		var u := clampf(e.t / 0.7, 0.0, 1.0)
		b.xf.origin = Vector3(0, 0.2 + 2.4 * (1.0 - pow(1.0 - u, 2.0)), 0)
		b.xf.basis = Basis(Vector3.UP, u * 2.6) * Basis(Vector3.RIGHT, -0.7 * (1.0 - u))
		e._moved = true)
	e.trail(0, 0.22, 0.35, {"secs": 0.7, "f": func() -> Vector3: return e.at + b.xf.origin})
	e.lamp(8.0, 3.0, 0.5)

## {unit}: the called one itself, or whom it is after: then it circles over his head.
func wild_phoenix_aura(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.45)
	var u := {"p": e.unit.chest() if e.unit else e.at + Vector3(0, 2.6, 0), "yaw": e.yaw, "roll": 0.0, "away": 0.0, "waits": 0.0, "seen": 0.0}
	e.o.wild = u
	var rnd := randf() * 9.0
	var b := e.bird(1.0, 0.0, {"free": true, "beat": 11.0, "swing": 0.80, "go": 0.4})
	e.each(func(dt: float) -> void:
		if e.over < INF: return
		u.seen = move_toward(u.seen, 0.0 if e.t < float(u.away) else 1.0, dt * 9.0)      # while it springs up or stoops it is not here too
		if e.t < float(u.waits):
			RenderingServer.instance_set_transform(b.r, Transform3D(Basis.from_scale(Vector3.ONE * 0.001), u.p))
			return
		var at := _wild_at(e, e.t + rnd)
		var v: Vector3 = (at - (u.p as Vector3)) / maxf(dt, 0.001)
		u.p = (u.p as Vector3).lerp(at, 1.0 - exp(-9.0 * dt)) if e.t > 0.05 or float(u.waits) > 0.0 else at
		var turn := 0.0
		if Vector2(v.x, v.z).length() > 0.3:
			var to := atan2(v.x, v.z)
			turn = wrapf(to - float(u.yaw), -PI, PI)
			u.yaw = lerp_angle(u.yaw, to, 1.0 - exp(-8.0 * dt))
		u.roll = lerpf(u.roll, clampf(turn * 2.2, -0.75, 0.75), 1.0 - exp(-6.0 * dt))
		RenderingServer.instance_set_transform(b.r, Transform3D(Basis(Vector3.UP, u.yaw) * Basis(Vector3.BACK, -float(u.roll)) * Basis.from_scale(Vector3.ONE * maxf(0.001, u.seen)), u.p)))
	e.trail(0, 0.24, 0.55, {"f": func() -> Vector3: return u.p})
	e.emit(26.0, 2, {"kinds": 2, "f": func() -> Vector3: return u.p, "wide": 0.32, "life": 0.5, "s0": 0.20, "s1": 0.04, "wild": 0.7, "up": -0.2})
	e.emit(20.0, 1, {"f": func() -> Vector3: return u.p, "wide": 0.45, "life": 0.9, "s0": 0.045, "s1": 0.012, "wild": 1.2, "fall": 1.6})
	e.emit(2.5, 14, {"f": func() -> Vector3: return u.p, "wide": 0.3, "life": 1.4, "s0": 0.15, "s1": 0.08, "wild": 0.4, "fall": 0.8, "air": 2.5, "add": 0.6})
	e.lamp(8.0, 2.0, 0.0, {"on": "mid", "at": Vector3(0, 1.4, 0)})
## Where it is: a loop that never closes, now wide, now near, with a drop in it.
func _wild_at(e: FxOne, t: float) -> Vector3:
	if e.unit == null: return e.at + Vector3(sin(t * 3.1) * 0.6, 2.6 + 0.3 * sin(t * 4.3), cos(t * 3.1) * 0.6)
	var on_foe: bool = e.unit.foe and e.unit.tall > 0.0
	var r := (e.unit.r + 0.9 if on_foe else 0.35) * (1.0 + 0.30 * sin(t * 1.7))
	var mid := e.unit.head() + Vector3(0, 0.75, 0) if on_foe else e.unit.chest()
	return mid + Vector3(sin(t * 3.3) * r, 0.32 * sin(t * 4.7) + 0.16 * sin(t * 7.9), cos(t * 3.3) * r)

## It stoops with its wings laid back: {from, to, t}. The one that circles is this one: it is not seen twice.
func wild_phoenix_fly(e: FxOne) -> void:
	e.k = 1.0
	for q in e.fx.ones:
		if q.id != "wild_phoenix_aura" or q.over < INF or not q.o.has("wild"): continue
		if q.unit != null and q.unit == e.to_unit or (q.o.wild.p as Vector3).distance_to(e.from) < 5.0:
			e.from = q.o.wild.p
			q.o.wild.away = q.t + e.num("t", 0.3) + 0.35
	e.fly(20.0, 0.25)
	e.bird(1.1, 0.0, {"beat": 4.0, "swing": 0.25, "fold": 0.65, "go": 0.08})
	e.flare(0, 0.9, 0.9, 0.0, {"a": 0.5, "go": 0.1})
	e.trail(0, 0.36, 0.34)
	e.trail(1, 0.11, 0.24, {"hot": 1.7})
	e.emit(50.0, 2, {"kinds": 2, "life": 0.4, "s0": 0.18, "s1": 0.05, "wild": 0.7, "wide": 0.12})
	e.lamp(7.0, 2.4, 0.0, {"at": Vector3.ZERO})

func wild_phoenix_hit(e: FxOne) -> void:
	e.k = 0.9
	e.flare(1, 0.3, 1.25, 0.15, {"near": 0.45, "rays": 7.0})
	e.flare(3, 0.35, 1.05, 0.42, {"near": 0.3})
	e.swarm(12, 2, 0.5, {"r0": 0.15, "r1": 1.0, "rise": 0.9, "kinds": 2.0, "s0": 0.26, "s1": 0.08})
	e.swarm(20, 1, 0.6, {"r1": 1.9, "s0": 0.055, "s1": 0.014, "stretch": 1.8, "fall": 7.0})
	e.swarm(6, 14, 1.1, {"r1": 1.2, "s0": 0.18, "s1": 0.09, "fall": 1.4, "spin": 2.5})
	e.lamp(8.0, 3.2, 0.32)

## He rises out of his ashes.
func m_phoenix_rise(e: FxOne) -> void:
	e.down()
	e.flame(1.9, 4.2, 1.7, {"cards": 9})
	e.bird(2.1, 2.0, {"at": Vector3(0, 3.0, 0), "beat": 5.0, "swing": 0.75, "d": 0.15})
	e.flare(0, 3.5, 5.0, 1.4, {"at": Vector3(0, 1.6, 0), "a": 0.8})
	e.ground(1, 3.0, 2.2, {"which": 1, "grow": 0.5, "turn": 1.0})
	e.ground(2, 5.0, 0.8, {})
	e.ground(3, 2.0, 5.0, {})
	e.swarm(72, 1, 1.8, {"r0": 0.4, "r1": 1.8, "ball": 0.1, "rise": 5.0, "turn": 4.0, "s0": 0.08, "s1": 0.02, "spread": 0.5, "stretch": 0.8})
	e.swarm(20, 14, 2.4, {"r0": 0.4, "r1": 2.4, "rise": 2.0, "fall": 0.9, "s0": 0.24, "s1": 0.12, "turn": 2.0, "spread": 0.4})
	e.lamp(18.0, 6.0, 1.8, {"at": Vector3(0, 2, 0)})

# ---------------------------------------------------------------- frost

## Cold Blood: her breath is cold and gives her mana back. Breath before her mouth, a few flakes that rise slowly, no shell round her.  {unit, t}
func cold_blood_aura(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.6)
	if e.num("t", 0.0) > 0.0: e.later(e.num("t", 10.0), e.stop)
	e.mist(6, -1.7, {"on": "head", "at": Vector3(0, -0.02, 0.16), "r0": 0.02, "r1": 0.42, "dir": Vector3(0, -0.28, 1), "tight": 0.85, "s0": 0.06, "s1": 0.26, "rise": -0.08, "a": 0.30})
	e.swarm(12, 7, -2.8, {"on": "feet", "r0": 0.40, "r1": 0.62, "ball": 0.0, "rise": 1.7, "turn": 1.6, "s0": 0.075, "s1": 0.06, "spin": 1.2, "a": 0.9})
	e.swarm(6, 8, -2.0, {"on": "chest", "r0": 0.25, "r1": 0.5, "ball": 0.6, "rise": 0.4, "s0": 0.12, "s1": 0.02, "spin": 1.0, "a": 0.8})
	e.ground(0, 1.1, 0.0, {"on": "feet", "a": 0.35})

func m_frostbolt_cast(e: FxOne) -> void:
	e.hold(0.22)
	var secs := maxf(e.num("t", 1.8), 0.3)
	e.flare(0, 0.85, 0.85, 0.0, {"on": "hands", "a": 0.55})
	var core := e.flare(5, 0.4, 0.4, 0.0, {"on": "hands", "rays": 3.0, "a": 0.9})
	var gem := e.ice("spear", Vector3.ONE * 0.4, 0.0, {"on": "hands", "there": true, "tilt": Vector3(-0.35, 0, 0), "go": 0.05})
	e.each(func(_dt: float) -> void:
		var g := minf(e.t / secs, 1.0)
		FxOne.put(core, "F", Vector4(5, 0.25 + 0.25 * g, 0.5, 0.0))
		gem.xf.basis = Basis.from_euler(Vector3(-0.35, 0, e.t * 2.5)) * Basis.from_scale(Vector3(0.5, 0.5, 0.8) * (0.1 + 0.75 * g) * e.k)
		e._moved = true)
	e.swarm(20, 7, -0.8, {"on": "hands", "r0": 0.95, "r1": 0.08, "ease": -1.5, "s0": 0.07, "s1": 0.04, "turn": 2.8, "spin": 2.0})
	e.mist(6, -1.2, {"on": "hands", "r0": 0.1, "r1": 0.4, "rise": -0.5, "s0": 0.12, "s1": 0.30, "a": 0.35})
	e.ground(1, 1.2 + 0.3 * e.lv, 0.0, {"on": "feet", "which": 2, "a": 0.55 + 0.3 * e.lv, "grow": minf(secs, 1.5), "turn": 0.3})
	e.lamp(6.0, 1.7, 0.0, {"on": "hands", "at": Vector3.ZERO})

func m_frostbolt_fly(e: FxOne) -> void:
	e.fly(27.0, 0.2)
	e.flare(0, 0.95, 0.95, 0.0, {"a": 0.5, "go": 0.12})
	e.ice("spear", Vector3(0.75, 0.75, 1.15), 0.0, {"there": true, "go": 0.02, "within": 1.4})
	e.trail(1, 0.24, 0.40)
	e.trail(4, 0.20, 0.75, {"c": "frost", "a": 0.4, "add": 0.25, "hot": 0.2})
	e.emit(34.0, 7, {"life": 0.9, "s0": 0.09, "s1": 0.05, "wild": 0.5, "wide": 0.12, "fall": 0.6})
	e.emit(26.0, 6, {"life": 0.5, "s0": 0.07, "s1": 0.03, "wild": 0.9, "fall": 3.0, "add": 0.4, "of": 0})
	if e.lv >= 0.4:
		for i in 3:
			var q := e.ice("spear", Vector3(0.3, 0.3, 0.5), 0.0, {"there": true, "go": 0.02})
			e.each(func(_dt: float) -> void: q.xf.origin = Vector3(cos(e.t * 9.0 + TAU * i / 3.0), sin(e.t * 9.0 + TAU * i / 3.0), -0.8) * 0.34 * e.k)
	e.lamp(7.0, 2.2, 0.0, {"at": Vector3.ZERO})

func m_frostbolt_hit(e: FxOne) -> void:
	e.flare(1, 0.3, 1.35, 0.18, {"near": 0.4, "rays": 7.0})
	e.flare(0, 1.1, 1.9, 0.35, {"a": 0.7})
	e.flare(4, 0.3, 1.3, 0.34, {"near": 0.3})
	e.swarm(20 if not e.crit else 32, 6, 0.75, {"r0": 0.1, "r1": 1.7, "s0": 0.20, "s1": 0.07, "stretch": 0.7, "fall": 6.0, "add": 0.25})
	e.swarm(20, 7, 1.1, {"r1": 1.3, "s0": 0.12, "s1": 0.05, "fall": 1.0, "spin": 2.0})
	e.mist(6, 0.9, {"r0": 0.2, "r1": 1.0, "s0": 0.3, "s1": 0.75, "a": 0.4})
	if _near(e.at):
		e.ground(4, 1.5, 2.4, {"grow": 0.25, "a": 0.85})
		e.ice("crystals5", Vector3(0.8, 0.75, 0.8), 0.9, {"at": Vector3(0, -(e.at.y - Fx.ground(e.at.x, e.at.z)) / e.k, 0)})
	e.lamp(8.0, 3.2, 0.36)
	if e.crit: e.ground(2, 2.4, 0.4, {})

## Slowed: rime at his feet, cold smoke about his legs.
func m_frostbolt_aura(e: FxOne) -> void:
	e.hold(0.6)
	e.ground(4, 0.95, 0.0, {"on": "feet", "grow": 0.5, "a": 0.8})
	e.mist(6, -1.6, {"on": "feet", "r0": 0.3, "r1": 0.7, "ball": 0.1, "rise": 0.25, "s0": 0.22, "s1": 0.42, "a": 0.32, "turn": 1.2})
	e.swarm(12, 7, -1.8, {"on": "mid", "r0": 0.6, "r1": 0.5, "turn": 2.6, "rise": -0.5, "tall": 0.9, "s0": 0.07, "s1": 0.04, "spin": 1.5})
	if e.unit and e.unit.node:
		Fx.coat(e.unit.node, "frost", 0.0, 0.5, 0.015)
		e.at_end(func() -> void: Fx.uncoat(e.unit.node))

## Frozen fast: crystals stand about him. {unit}
func m_frost_ring_aura(e: FxOne) -> void:
	e.hold(0.5)
	var w := (e.unit.r if e.unit else 0.5) * 2.1
	e.ice("crystals9", Vector3(w, 1.15, w), 0.0, {"on": "feet", "quick": 0.14, "spread": 0.12, "round": true})
	e.ground(4, 1.3, 0.0, {"on": "feet", "grow": 0.3})
	e.swarm(6, 8, -1.4, {"on": "mid", "r0": 0.4, "r1": 0.7, "tall": 0.8, "s0": 0.14, "s1": 0.03})
	if e.unit and e.unit.node:
		Fx.coat(e.unit.node, "frost", 0.0, 0.8, 0.02)
		e.at_end(func() -> void: Fx.uncoat(e.unit.node))

func m_frost_ring_area(e: FxOne) -> void:
	var r: float = e.num("r", 8.0)
	e.k = 1.0
	e.down()
	e.ground(4, r, 3.2, {"grow": 0.45})
	e.ground(2, r * 1.05, 0.55, {})
	e.ground(1, r * 0.55, 0.9, {"which": 2, "grow": 0.2, "turn": 0.6})
	e.flare(0, 2.0, 3.2, 0.45, {"a": 0.7, "at": Vector3(0, 0.6, 0)})
	for ring in 3:
		var n := 7 + ring * 5
		var d: float = r * [0.34, 0.62, 0.90][ring]
		for i in n:
			var p := _round(i, n, d, ring * 0.7)
			var s: float = [0.55, 1.0, 1.7][ring]      # low about her, tall at the rim; what stands before the eye stays low by itself (ice.gdshaderinc)
			e.ice("crystals5", Vector3(s, s * (1.0 + 0.45 * fposmod(i * 0.618, 1.0)), s) * 0.95, 1.0, {"at": p, "d": 0.07 + 0.11 * ring, "quick": 0.12, "spread": 0.10, "tilt": Vector3(0.35, 0, 0).rotated(Vector3.UP, TAU * i / n + ring * 0.7)})
	e.swarm(48, 6, 0.8, {"r0": 0.5, "r1": r, "ball": 0.12, "s0": 0.16, "s1": 0.05, "stretch": 1.0, "rise": 0.8, "fall": 3.0, "add": 0.3})
	e.swarm(48, 7, 1.6, {"r0": 0.5, "r1": r * 0.95, "ball": 0.15, "s0": 0.12, "s1": 0.05, "rise": 0.9, "spin": 2.0, "fall": 0.4})
	e.mist(20, 1.3, {"r0": 0.8, "r1": r * 0.95, "ball": 0.06, "s0": 0.5, "s1": 1.3, "a": 0.36})
	e.lamp(15.0, 4.0, 0.6, {"at": Vector3(0, 1, 0)})

func m_frost_ward_aura(e: FxOne) -> void:
	e.hold(0.45)
	e.shell("gem", 0, Vector3(0.88, 1.14, 0.88), 0.0, {"on": "mid", "at": Vector3(0, 0.05, 0), "rim": 1.5, "fine": 2.0, "flow": 0.6, "a": 0.42, "s0": 0.5})
	e.shell("ball", 0, Vector3(0.84, 1.10, 0.84), 0.0, {"on": "mid", "at": Vector3(0, 0.05, 0), "rim": 3.0, "fine": 3.0, "a": 0.3, "s0": 0.5})
	for i in 6:
		var q := e.ice("spear", Vector3(0.42, 0.42, 0.62), 0.0, {"on": "mid", "there": true, "tilt": Vector3(-PI / 2, 0, 0)})
		e.each(func(_dt: float) -> void: q.xf = Transform3D(Basis(Vector3.UP, e.t * 0.9 + TAU * i / 6.0) * Basis.from_euler(Vector3(-PI / 2, 0, 0)) * Basis.from_scale(Vector3(0.42, 0.42, 0.62) * e.k), Vector3(sin(e.t * 0.9 + TAU * i / 6.0) * 1.2, 0.1 * sin(e.t * 2.0 + i), cos(e.t * 0.9 + TAU * i / 6.0) * 1.2) * e.k))
	e.each(func(_dt: float) -> void: e._moved = true)
	e.swarm(12, 7, -2.0, {"on": "mid", "r0": 1.1, "r1": 1.2, "turn": 2.0, "tall": 1.4, "ball": 0.2, "s0": 0.08, "s1": 0.05, "spin": 1.0})
	e.ground(1, 1.3, 0.0, {"on": "feet", "which": 2, "a": 0.6})
	e.lamp(5.0, 1.1, 0.0, {"on": "mid"})

## The ward breaks.
func m_frost_ward_hit(e: FxOne) -> void:
	e.flare(4, 0.8, 1.8, 0.35, {})
	e.swarm(48, 6, 0.9, {"r0": 0.9, "r1": 2.4, "s0": 0.24, "s1": 0.06, "fall": 7.0, "stretch": 0.5, "add": 0.25})
	e.flare(1, 0.6, 1.5, 0.2, {})
	e.lamp(8.0, 3.0, 0.35)

func m_ice_lance_fly(e: FxOne) -> void:
	e.fly(38.0, 0.05)
	e.ice("spear", Vector3(0.95, 0.95, 2.1), 0.0, {"there": true, "go": 0.02, "within": 1.6})
	e.flare(0, 1.0, 1.0, 0.0, {"a": 0.5, "go": 0.1})
	e.trail(1, 0.34, 0.34, {"hot": 1.6})
	e.emit(50.0, 6, {"life": 0.5, "s0": 0.09, "s1": 0.03, "wild": 1.0, "fall": 3.0, "add": 0.4, "of": 0})
	e.lamp(8.0, 2.5, 0.0, {"at": Vector3.ZERO})
func m_ice_lance_hit(e: FxOne) -> void:
	m_frostbolt_hit(e)
	e.swarm(32, 6, 0.6, {"r1": 2.6, "s0": 0.28, "s1": 0.06, "stretch": 1.5, "fall": 4.0, "add": 0.3})

# ---- Blizzard: {at, r, t} or until stop()

func m_blizzard_cast(e: FxOne) -> void:
	m_frostbolt_cast(e)
	e.shell("horn", 3, Vector3(1.4, 2.6, 1.4), 0.0, {"on": "feet", "flow": 0.8, "fine": 2.0, "twist": 1.2, "a": 0.14, "foot": 0.05, "top": 0.5})

func m_blizzard_area(e: FxOne) -> void:
	var r: float = e.num("r", 8.0)
	var secs: float = e.num("t", 0.0)
	e.k = 1.0
	e.hold(0.8)
	if secs > 0.0: e.later(secs, e.stop)
	e.ground(4, r, 0.0, {"grow": 1.4, "go": 1.8})
	e.ground(1, r, 0.0, {"which": 2, "grow": 0.5, "a": 0.7, "turn": 0.25, "go": 0.5})
	# the cloud it falls from, turning
	e.puff(32, -4.0, "9dbcf4", {"add": 0.18, "hot": 0.5, "at": Vector3(0, 8.6, 0), "r0": r * 0.4, "r1": r * 0.95, "ball": 0.10, "turn": 1.6, "s0": 2.4, "s1": 3.4, "a": 0.75, "go": 1.2})
	e.puff(20, -3.4, "dcecff", {"add": 0.22, "hot": 0.5, "at": Vector3(0, 9.3, 0), "r0": r * 0.1, "r1": r * 0.7, "ball": 0.12, "turn": 1.2, "s0": 1.9, "s1": 2.8, "a": 0.7, "go": 1.2})
	e.swarm(110, 7, -1.5, {"at": Vector3(0, 7.5, 0), "r0": r * 0.3, "r1": r * 1.05, "ball": 0.05, "rise": -9.0, "turn": 1.3, "s0": 0.20, "s1": 0.14, "spin": 2.0, "wob": 0.4})
	e.swarm(110, 1, -0.55, {"at": Vector3(1.6, 8.0, 0), "r0": r * 0.25, "r1": r * 1.0, "ball": 0.0, "rise": -9.0, "s0": 0.075, "s1": 0.06, "stretch": 3.0, "a": 0.85})
	e.shell("tube", 3, Vector3(r * 0.98, 7.5, r * 0.98), 0.0, {"flow": 0.35, "fine": 3.0, "twist": 0.8, "a": 0.28, "foot": 0.1, "top": 0.4})
	# lances of ice that come down one after the other and stand a moment
	var u := {"n": 0.0}
	e.each(func(dt: float) -> void:
		if e.over < INF: return
		u.n += dt * (7.0 + 5.0 * e.lv)
		while u.n >= 1.0:
			u.n -= 1.0
			_shard(e, r))
	e.lamp(r * 2.0, 1.8, 0.0, {"at": Vector3(0, 3.0, 0)})

func _shard(e: FxOne, r: float) -> void:
	var p := Vector3(sin(randf() * TAU), 0, 0).rotated(Vector3.UP, randf() * TAU).normalized() * r * sqrt(randf()) * 0.95
	var s := 0.85 + randf() * 0.7
	var g := e.at + p
	g.y = Fx.ground(g.x, g.z)
	var from := g + Vector3(1.6, 9.0, 0.4)
	var q := e.ice("spear", Vector3(s, s, s * 1.5), 0.30, {"free": true, "there": true})
	var way := (g - from).normalized()
	var b := Basis.looking_at(-way, Vector3.RIGHT) * Basis.from_scale(Vector3(s, s, s * 1.5))
	var at := {"t": 0.0}
	RenderingServer.instance_set_transform(q.r, Transform3D(b, from))
	e.each(func(dt: float) -> void:
		if at.t > 0.28: return
		at.t += dt
		RenderingServer.instance_set_transform(q.r, Transform3D(b, from.lerp(g, minf(at.t / 0.26, 1.0))))
		if at.t > 0.26:
			at.t = 1.0
			var loc := g - e.at
			e.ice("crystals5", Vector3(0.75, 0.75, 0.75) * s, 0.9, {"at": loc, "turns": false, "quick": 0.08, "spread": 0.05})
			e.swarm(12, 6, 0.5, {"at": loc + Vector3(0, 0.2, 0), "turns": false, "r1": 1.2 * s, "s0": 0.14, "s1": 0.04, "fall": 5.0, "stretch": 0.7, "add": 0.3})
			e.flare(0, 0.7, 1.4, 0.25, {"at": loc + Vector3(0, 0.3, 0), "turns": false})
			e.mist(6, 0.7, {"at": loc, "turns": false, "r1": 0.9, "s0": 0.25, "s1": 0.6, "a": 0.35, "ball": 0.3}))

# ---- Glacier Orb: {from, to, t}, then _hit

func m_glacier_orb_aura(e: FxOne) -> void:
	e.hold(0.3)
	var q := e.ice("gem", Vector3.ONE * 0.72, 0.0, {"there": true, "within": 1.6, "go": 0.05})
	e.each(func(_dt: float) -> void: q.xf.basis = Basis(Vector3.RIGHT, e.t * 5.0) * Basis.from_scale(Vector3.ONE * 0.72 * e.k))
	e.shell("ball", 0, Vector3.ONE * 1.05, 0.0, {"rim": 2.2, "fine": 2.5, "flow": 2.0, "a": 0.75, "s0": 0.6})
	e.flare(0, 2.3, 2.3, 0.0, {"a": 0.55})
	e.trail(4, 0.7, 1.1, {"c": "frost", "a": 0.4, "add": 0.2, "hot": 0.2})
	e.swarm(20, 6, -0.7, {"r0": 0.8, "r1": 3.0, "ball": 0.3, "s0": 0.24, "s1": 0.10, "stretch": 1.3, "add": 0.3})
	e.swarm(20, 7, -1.0, {"r0": 0.7, "r1": 1.5, "turn": 5.0, "s0": 0.12, "s1": 0.05, "spin": 2.0})
	var u := {"n": 0.4}
	e.each(func(dt: float) -> void:
		if e.over < INF: return
		u.n -= dt
		if u.n < 0.0:
			u.n = 0.16
			Fx.play("ice_track", {"at": Vector3(e.at.x, Fx.ground(e.at.x, e.at.z), e.at.z), "school": "frost"}))
	e.lamp(10.0, 3.0, 0.0, {"at": Vector3.ZERO})

func ice_track(e: FxOne) -> void:
	e.ground(4, 1.25, 2.2, {"grow": 0.3})
	e.ice("crystals5", Vector3(0.6, 0.6, 0.6), 0.9, {"tilt": Vector3(0, randf() * 6.0, 0)})

func m_glacier_orb_area(e: FxOne) -> void:
	e.also("m_frost_ring_area", {"at": Vector3(e.at.x, Fx.ground(e.at.x, e.at.z), e.at.z), "r": e.num("r", 5.0)})
	e.flare(1, 0.8, 3.0, 0.22, {"near": 0.5})
	e.swarm(48, 6, 0.9, {"r0": 0.5, "r1": 4.5, "ball": 0.6, "s0": 0.36, "s1": 0.10, "stretch": 1.2, "fall": 4.0, "add": 0.3})
	e.lamp(14.0, 5.0, 0.4)

# ---- Crystal Tomb: {unit} until stop()

func m_crystal_tomb_aura(e: FxOne) -> void:
	e.hold(0.6)
	e.ice("crystals16", Vector3(1.5, 1.7, 1.5), 0.0, {"on": "feet", "quick": 0.16, "spread": 0.2, "within": 1.2, "round": true})
	e.shell("gem", 0, Vector3(0.95, 1.55, 0.95), 0.0, {"on": "mid", "at": Vector3(0, 0.15, 0), "rim": 1.8, "fine": 2.0, "flow": 0.4, "a": 0.62, "add": 0.35, "s0": 0.4})
	e.shell("gem", 0, Vector3(0.80, 1.35, 0.80), 0.0, {"on": "mid", "at": Vector3(0, 0.15, 0), "tilt": Vector3(0, 0.5, 0), "rim": 2.8, "fine": 1.4, "a": 0.4, "s0": 0.4})
	e.ground(4, 2.2, 0.0, {"on": "feet", "grow": 0.4})
	e.ground(1, 2.0, 0.0, {"on": "feet", "which": 2, "a": 0.8})
	e.swarm(12, 8, -1.5, {"on": "mid", "r0": 0.8, "r1": 1.1, "tall": 1.8, "s0": 0.20, "s1": 0.04})
	e.swarm(12, 0, -1.6, {"on": "feet", "r0": 0.9, "r1": 0.5, "ball": 0.0, "rise": 2.4, "s0": 0.07, "s1": 0.03, "c": "holy"})
	e.lamp(7.0, 0.8, 0.0, {"on": "feet", "at": Vector3(0, 0.3, 0)})      # at her feet: in the middle it burned her white
	e.at_end(func() -> void: Fx.play("m_frost_ward_hit", {"at": e.place("mid"), "scale": 1.3, "school": "frost"}))

# ---------------------------------------------------------------- thunder

func m_thunderbolt_cast(e: FxOne) -> void:
	e.hold(0.15)
	var secs := maxf(e.num("t", 1.8), 0.3)
	e.flare(0, 0.9, 0.9, 0.0, {"on": "hands", "a": 0.6})
	var core := e.flare(2, 0.2, 0.2, 0.0, {"on": "hands", "turn": 5.0, "hot": 2.0})
	e.each(func(_dt: float) -> void: FxOne.put(core, "F", Vector4(2, 0.08 + 0.15 * minf(e.t / secs, 1.0), 0.3, 5.0)))
	var hands := e.bolt(e.place("hand_r"), e.place("hand_l"), 0.012, 0.0, {"wild": 0.22, "rate": 18.0, "forks": 0.4})
	e.each(func(_dt: float) -> void: e.span(hands, e.place("hand_r"), e.place("hand_l"), 0.012 * e.k, 0.22))
	_arcs(e, "hands", 5.0 + 5.0 * e.lv, 0.55, 1.1, 0.011)
	e.swarm(12, 15, -0.35, {"on": "hands", "r0": 0.15, "r1": 0.45, "s0": 0.17, "s1": 0.10, "spin": 4.0})
	e.swarm(16, 1, -0.45, {"on": "hands", "r0": 1.0, "r1": 0.05, "ease": -2.0, "s0": 0.045, "s1": 0.02, "stretch": 1.6})
	e.ground(1, 1.2 + 0.3 * e.lv, 0.0, {"on": "feet", "which": 3, "a": 0.55 + 0.3 * e.lv, "grow": minf(secs, 1.4), "turn": 1.1})
	e.lamp(7.0, 2.2, 0.0, {"on": "hands", "at": Vector3.ZERO})

## Small lightning that leaps about a place: so many a second, how far from it they begin and end.
func _arcs(e: FxOne, on: String, per: float, r0: float, r1: float, w: float, down := false) -> void:
	var u := {"n": 0.0, "per": per}
	e.each(func(dt: float) -> void:
		if e.over < INF: return
		u.n += dt * (u.per as float) * (0.4 + 1.2 * randf())
		while u.n >= 1.0:
			u.n -= 1.0
			var c := e.place(on)
			var d := Vector3(randf() - 0.5, (randf() - 0.35) * 0.9, randf() - 0.5).normalized()
			var a := c + d * r0 * 0.5 * e.k
			var b := c + d.rotated(Vector3.UP, 0.5 + randf()) * r1 * e.k
			if down: b.y = Fx.ground(b.x, b.z) + 0.03
			e.bolt(a, b, w, 0.16, {"wild": 0.20, "rate": 24.0, "forks": 0.5})
			if down: e.flare(0, 0.25, 0.4, 0.18, {"free": true, "at": Vector3.ZERO}).xf = Transform3D.IDENTITY
			if down: RenderingServer.instance_set_transform(e.parts[-1].r, Transform3D(Basis.from_scale(Vector3.ONE * e.k), b)))

func m_thunderbolt_fly(e: FxOne) -> void:
	if e.o.get("t", 1.0) <= 0.15 and e.from.distance_to(e.to) > 4.0 or e.o.get("from") is Unit: return _leap(e, 0.032)      # it springs from one to the next
	e.fly(38.0, 0.1)
	e.flare(0, 1.05, 1.05, 0.0, {"a": 0.6, "go": 0.1})
	e.flare(2, 0.28, 0.28, 0.0, {"turn": 8.0, "hot": 2.2, "go": 0.06})
	e.flare(1, 0.5, 0.5, 0.0, {"turn": 11.0, "rays": 6.0, "go": 0.06, "a": 0.8})
	e.trail(2, 0.36, 0.30, {"hot": 2.2})
	e.trail(2, 0.22, 0.22, {"hot": 2.2})
	e.trail(1, 0.16, 0.24)
	e.emit(40.0, 15, {"life": 0.24, "s0": 0.20, "s1": 0.12, "wild": 0.8, "wide": 0.15})
	_arcs(e, "", 16.0 + 14.0 * e.lv, 0.2, 0.75, 0.012)
	e.lamp(10.0, 3.4, 0.0, {"at": Vector3.ZERO})

func m_thunderbolt_hit(e: FxOne) -> void:
	e.flare(1, 0.5, 1.8, 0.15, {"near": 0.5, "rays": 9.0, "hot": 2.2})
	e.flare(0, 1.5, 2.3, 0.28, {"a": 0.85})
	e.flare(4, 0.3, 1.5, 0.26, {"near": 0.3})
	var n := 5 if not e.crit else 9
	for i in n:
		var d := Vector3(sin(TAU * i / n + 0.4), 0, cos(TAU * i / n + 0.4))
		var b := e.at + d * (1.1 + 0.8 * randf()) * e.k
		b.y = Fx.ground(b.x, b.z) + 0.03 if _near(e.at) else e.at.y + (randf() - 0.5) * 1.6
		e.bolt(e.at, b, 0.022, 0.26, {"wild": 0.17, "rate": 20.0, "forks": 0.7, "d": 0.02 * i})
	e.swarm(20, 15, 0.38, {"r0": 0.3, "r1": 1.2, "s0": 0.32, "s1": 0.18, "spin": 5.0})
	e.swarm(32, 1, 0.6, {"r1": 2.2, "s0": 0.055, "s1": 0.012, "stretch": 1.8, "fall": 8.0})
	if _near(e.at):
		e.ground(2, 2.1, 0.32, {"a": 0.8})
		e.ground(5, 1.3, 1.1, {"grow": 0.08, "a": 0.8})
	e.lamp(11.0, 5.5, 0.26)
	if e.crit:
		var top := e.at + Vector3(1.6, 13.0, -1.0)
		e.bolt(top, e.at - Vector3(0, 0.6, 0), 0.07, 0.34, {"wild": 0.075, "rate": 14.0, "forks": 1.0})
		e.ground(11, 3.0, 0.4, {"grow": 0.1, "a": 0.8})

## Jumps from one to the next: {from, to}
func _leap(e: FxOne, w: float) -> void:
	var a := e.from
	var b := e.to
	e.at = b
	e.k = maxf(1.0, e.k)
	e.bolt(a, b, w, 0.34, {"wild": 0.07, "rate": 16.0, "run": 0.06, "forks": 0.8})
	e.bolt(a, b, w * 0.45, 0.28, {"wild": 0.11, "rate": 21.0, "run": 0.06, "forks": 0.3})
	e.flare(0, 0.7, 1.3, 0.28, {})
	e.lamp(7.0, 2.8, 0.25)

# ---- Static Charges

func m_static_aura(e: FxOne) -> void:
	e.hold(0.4)
	var kept: Array[Fx.Handle] = []
	var fresh := func() -> void:
		for h in kept: h.stop()
		kept.clear()
		if e.n > 0 and e.over == INF: kept.append(e.keep(Fx.play("static_%d" % clampi(e.n, 1, 8), {"unit": e.unit, "school": e.school} if e.unit else {"at": e.at, "school": e.school})))
	e.set_ = fresh
	fresh.call()

## A bead for each charge, circling the hand that casts, thin arcs from hand to hand and about the staff's head; her body stays clear (first hour, 17). Full: the arcs leap to the ground now and then, a thin ring at her feet.
func _static(e: FxOne, n: int) -> void:
	e.hold(0.25)
	var m := minf(n / 5.0, 1.3)
	for i in n:
		var q := e.flare(2, 0.055, 0.07, 0.0, {"on": "hand_r", "turn": 6.0, "hot": 2.0, "go": 0.12})
		e.each(func(_dt: float) -> void:
			var a := e.fx.clock * (2.4 + 0.25 * n) + TAU * i / n
			q.xf.origin = Vector3(sin(a) * 0.24, 0.10 + 0.07 * sin(a * 1.7 + i), cos(a) * 0.24)
			e._moved = true)
	for on: String in ["hand_r", "hand_l"]: _arcs(e, on, 0.5 + 0.5 * n, 0.10, 0.26 + 0.08 * m, 0.006 + 0.002 * m)
	if n >= 3: _arcs(e, "tip", 0.8 * (n - 2), 0.12, 0.34, 0.008)
	if n >= 5:
		_arcs(e, "hand_l", 0.7, 0.2, 0.8, 0.008, true)
		e.ground(1, 0.95, 0.0, {"on": "feet", "which": 3, "a": 0.30, "turn": 1.2, "go": 0.2})
	e.lamp(2.2 + 0.8 * m, 0.25 + 0.45 * m, 0.0, {"on": "hand_r"})

func static_1(e: FxOne) -> void: _static(e, 1)
func static_2(e: FxOne) -> void: _static(e, 2)
func static_3(e: FxOne) -> void: _static(e, 3)
func static_4(e: FxOne) -> void: _static(e, 4)
func static_5(e: FxOne) -> void: _static(e, 5)
func static_6(e: FxOne) -> void: _static(e, 6)
func static_7(e: FxOne) -> void: _static(e, 7)
func static_8(e: FxOne) -> void: _static(e, 8)

## Lets them all go: {at or unit, charges, r}
func m_discharge_area(e: FxOne) -> void:
	var c := clampi(e.n if e.n > 0 else 1, 1, 8)
	var r: float = e.num("r", 3.0 + 1.1 * c)
	var m := c / 5.0
	e.k = 1.0
	e.down()
	var mid := e.at + Vector3(0, 1.0, 0)
	e.flare(1, 0.6 + 0.6 * m, 1.8 + 2.6 * m, 0.18, {"at": Vector3(0, 1, 0), "near": 0.6, "hot": 2.2, "rays": 11.0})
	e.flare(0, 2.0 + 1.5 * m, 3.2 + 2.6 * m, 0.34, {"at": Vector3(0, 1, 0)})
	e.shell("ball", 0, Vector3.ONE * r, 0.34, {"at": Vector3(0, 0.8, 0), "s0": 0.15, "s1": 0.85, "rim": 2.4, "fine": 3.0, "a": 0.7})
	e.ground(2, r * 1.05, 0.42, {})
	e.ground(5, r * 0.75, 1.3, {"grow": 0.12})
	if c >= 3: e.ground(1, r * 0.8, 0.7, {"which": 3, "grow": 0.1, "turn": 2.5})
	for i in 5 + c * 2:
		var a := TAU * i / (5 + c * 2) + randf() * 0.3
		var d := r * (0.6 + 0.4 * randf())
		var b := e.at + Vector3(sin(a) * d, 0, cos(a) * d)
		b.y = Fx.ground(b.x, b.z) + 0.03
		e.bolt(mid, b, 0.018 + 0.020 * m, 0.30 + 0.08 * randf(), {"wild": 0.13, "rate": 18.0, "forks": 0.8, "d": 0.03 * randf()})
	e.swarm(32 + 8 * c, 1, 0.65, {"at": Vector3(0, 1, 0), "r1": r * 0.95, "s0": 0.07, "s1": 0.015, "stretch": 1.8, "fall": 6.0})
	e.swarm(20, 15, 0.42, {"at": Vector3(0, 0.8, 0), "r0": 0.6, "r1": r * 0.8, "ball": 0.3, "s0": 0.5, "s1": 0.25, "spin": 4.0})
	if c >= 5:
		for i in 3:
			var g := e.at + _round(i, 3, r * 0.55, 0.6)
			g.y = Fx.ground(g.x, g.z)
			e.bolt(g + Vector3(1.2, 14.0, -0.8), g, 0.075, 0.36, {"wild": 0.07, "rate": 13.0, "forks": 1.0, "d": 0.05 * i})
	e.lamp(10.0 + 8.0 * m, 4.0 + 4.0 * m, 0.34, {"at": Vector3(0, 1.5, 0)})

func m_chain_lightning_cast(e: FxOne) -> void:
	m_thunderbolt_cast(e)
	_arcs(e, "feet", 6.0, 0.5, 1.7, 0.014, true)
	e.swarm(20, 1, -0.6, {"on": "feet", "r0": 1.8, "r1": 0.3, "ball": 0.0, "rise": 1.3, "ease": -1.5, "s0": 0.05, "s1": 0.02, "stretch": 1.3})

## One leap: {from, to, n: which}; each a little after the other. It strikes at `to` by itself.
func m_chain_lightning_fly(e: FxOne) -> void:
	var a := e.from
	var b := e.to
	e.at = b
	e.k = 1.0
	e.bolt(a, b, 0.050, 0.46, {"wild": 0.055, "rate": 14.0, "forks": 1.0, "run": 0.08})
	e.bolt(a, b, 0.022, 0.40, {"wild": 0.095, "rate": 18.0, "forks": 0.7, "run": 0.08})
	e.bolt(a, b, 0.014, 0.34, {"wild": 0.14, "rate": 22.0, "forks": 0.3, "run": 0.08, "d": 0.04})
	e.beam(1, a, b, 0.55, 0.34, {"a": 0.55})
	for q: Vector3 in [a - b, Vector3.ZERO]: e.flare(0, 0.9, 1.7, 0.34, {"at": q, "turns": false, "a": 0.9})
	e.lamp(10.0, 4.0, 0.3)

func m_chain_lightning_hit(e: FxOne) -> void: chain_strike(e)

func chain_strike(e: FxOne) -> void:
	e.flare(1, 0.4, 1.6, 0.17, {"near": 0.4, "hot": 2.2})
	e.flare(0, 1.2, 1.9, 0.3, {})
	e.swarm(12, 15, 0.36, {"r0": 0.2, "r1": 0.9, "s0": 0.32, "s1": 0.2, "spin": 5.0})
	e.swarm(20, 1, 0.55, {"r1": 1.8, "s0": 0.055, "s1": 0.012, "stretch": 1.8, "fall": 8.0})
	if _near(e.at): e.ground(5, 1.2, 0.9, {"grow": 0.06, "a": 0.8})
	e.lamp(8.0, 4.0, 0.25)

## It is moved by whoever sent it: {unit}, or {at} and move().
func m_ball_lightning_aura(e: FxOne) -> void:
	e.hold(0.3)
	_ball(e)
func _ball(e: FxOne) -> void:
	e.flare(0, 1.9, 1.9, 0.0, {"a": 0.6})
	e.flare(2, 0.62, 0.62, 0.0, {"turn": 4.0, "hot": 2.0})
	e.shell("ball", 0, Vector3.ONE * 0.62, 0.0, {"rim": 1.8, "fine": 3.0, "flow": 5.0, "a": 0.8, "s0": 0.5})
	e.swarm(12, 15, -0.3, {"r0": 0.45, "r1": 0.75, "s0": 0.32, "s1": 0.2, "spin": 5.0})
	e.trail(2, 0.4, 0.45)
	_arcs(e, "", 15.0, 0.6, 1.3, 0.014)
	_arcs(e, "", 5.0, 0.6, 1.5, 0.018, true)
	e.ground(0, 1.8, 0.0, {"a": 0.5})
	e.lamp(10.0, 3.0, 0.0, {"at": Vector3.ZERO})
## A spark from the ball to somebody near.
func m_ball_lightning_fly(e: FxOne) -> void: _leap(e, 0.028)

# ---- Stormcaller: a small thundercloud over him; `m_stormcaller_hit` {from: unit or place, to} each time it strikes

func m_stormcaller_aura(e: FxOne) -> void:
	e.hold(0.9)
	var top := Vector3(0, 2.2, 0)
	e.puff(20, -2.6, "4a4672", {"on": "head", "at": top, "r0": 0.5, "r1": 1.25, "ball": 0.22, "turn": 2.6, "s0": 0.70, "s1": 0.95, "a": 0.85, "go": 0.8})
	e.puff(12, -2.2, "8880bc", {"on": "head", "at": top + Vector3(0, 0.35, 0), "r0": 0.2, "r1": 0.9, "ball": 0.3, "turn": 2.0, "s0": 0.55, "s1": 0.8, "a": 0.7, "go": 0.8})
	e.flare(0, 1.7, 1.7, 0.0, {"on": "head", "at": top - Vector3(0, 0.2, 0), "a": 0.4, "low": false})
	e.swarm(12, 15, -0.45, {"on": "head", "at": top - Vector3(0, 0.15, 0), "r0": 0.6, "r1": 1.2, "ball": 0.25, "s0": 0.42, "s1": 0.25, "spin": 3.0})
	e.swarm(20, 1, -0.5, {"on": "head", "at": top - Vector3(0, 0.3, 0), "r0": 0.3, "r1": 0.95, "ball": 0.0, "rise": -3.8, "s0": 0.028, "s1": 0.028, "stretch": 3.0, "a": 0.55, "c": "water"})
	var u := {"n": 0.5}
	e.each(func(dt: float) -> void:
		if e.over < INF: return
		u.n -= dt
		if u.n < 0.0:
			u.n = 0.25 + randf() * 0.5
			var c := e.place("head") + top * e.k
			var a := randf() * TAU
			var b := e.at + Vector3(sin(a), 0, cos(a)) * (1.0 + randf())
			b.y = Fx.ground(b.x, b.z) + 0.03
			e.bolt(c, b, 0.022, 0.22, {"wild": 0.11, "rate": 20.0}))
	e.shell("horn", 3, Vector3(1.15, 3.4, 1.15), 0.0, {"on": "feet", "flow": 0.9, "fine": 2.0, "twist": 1.0, "a": 0.30, "top": 0.3, "s0": 0.8})
	e.ground(1, 2.0, 0.0, {"on": "feet", "which": 3, "a": 0.8, "turn": 1.2})
	e.ground(0, 2.6, 0.0, {"on": "feet", "a": 0.4})
	e.lamp(10.0, 2.4, 0.0, {"on": "head", "at": Vector3(0, 1.2, 0)})

func m_stormcaller_hit(e: FxOne) -> void:
	var a := e.from + (Vector3(0, 2.6, 0) if e.o.has("from") else Vector3(0.6, 9.0, 0.3))
	var b := e.to if e.o.has("to") else e.at
	e.k = 1.0
	e.at = b
	e.bolt(a, b, 0.05, 0.36, {"wild": 0.09, "rate": 15.0, "forks": 1.0})
	e.bolt(a, b, 0.020, 0.30, {"wild": 0.16, "rate": 19.0})
	Fx.play("chain_strike", {"at": b, "school": e.school})

## Static Overload: a thread out of the sky on whom a thunder spell has just leapt to. Many may fall at once: four parts, over in a quarter of a second. Thunderhead's is twice as thick, has a second beside it and breaks the ground.
func static_overload_hit(e: FxOne) -> void:
	e.k = 1.0
	if e.unit: e.at = e.unit.chest()
	var a := e.at + Vector3(randf_range(-0.9, 0.9), 8.0, randf_range(-0.9, 0.9))
	e.bolt(a, e.at, 0.016, 0.20, {"wild": 0.055, "rate": 22.0, "forks": 0.3})
	e.flare(1, 0.16, 0.62, 0.13, {"near": 0.4, "hot": 1.9, "rays": 7.0})
	e.swarm(12, 1, 0.36, {"r1": 0.9, "s0": 0.045, "s1": 0.01, "stretch": 1.8, "fall": 7.0})
	e.lamp(4.5, 1.6, 0.18)

## Grounded: she stands, and what would strike her runs off through her feet. Thin arcs over the ground, nothing higher than her ankles.
func grounded_aura(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.3)
	var u := {"n": 1.0}
	e.each(func(dt: float) -> void:
		if e.over < INF: return
		u.n += dt * 7.0 * (0.5 + randf())
		while u.n >= 1.0:
			u.n -= 1.0
			var a := randf() * TAU
			var f := e.place("feet")
			var p := f + Vector3(sin(a), 0, cos(a)) * 0.18 + Vector3(0, 0.16, 0)
			a += randf_range(-0.7, 0.7)
			var q := f + Vector3(sin(a), 0, cos(a)) * randf_range(0.6, 1.05)
			q.y = Fx.ground(q.x, q.z) + 0.04
			e.bolt(p, q, 0.010, 0.20, {"wild": 0.16, "rate": 20.0, "forks": 0.3, "a": 0.9}))
	e.swarm(6, 15, -0.7, {"on": "feet", "at": Vector3(0, 0.08, 0), "r0": 0.25, "r1": 0.75, "ball": 0.0, "s0": 0.14, "s1": 0.08, "spin": 4.0, "a": 0.7})
	e.ground(0, 1.05, 0.0, {"on": "feet", "a": 0.45})

func m_overload_aura(e: FxOne) -> void:
	e.hold(0.4)
	e.shell("ball", 0, Vector3(0.80, 1.08, 0.80), 0.0, {"on": "mid", "rim": 2.4, "fine": 3.0, "flow": 6.0, "a": 0.30, "s0": 0.5})
	e.swarm(20, 15, -0.32, {"on": "mid", "r0": 0.6, "r1": 0.95, "tall": 1.5, "s0": 0.30, "s1": 0.18, "spin": 5.0})
	if e.unit and e.unit.node:
		Fx.coat(e.unit.node, "thunder", 0.0, 0.45, 0.02)
		e.at_end(func() -> void: Fx.uncoat(e.unit.node))
	_arcs(e, "mid", 14.0, 0.9, 1.5, 0.013)
	_arcs(e, "mid", 6.0, 0.8, 2.0, 0.016, true)
	e.ground(1, 1.9, 0.0, {"on": "feet", "which": 3, "turn": 2.0})
	e.lamp(8.0, 2.4, 0.0, {"on": "mid"})
func m_overload_hit(e: FxOne) -> void: m_thunderbolt_hit(e)

# ---------------------------------------------------------------- the rest

## He goes: {from, to}. A tear of light from there to here.
func m_blink_cast(e: FxOne) -> void:
	e.k = 1.0
	_blink(e, 1.5, 0.2)
	e.shell("tube", 1, Vector3(0.6, 2.8, 0.6), 0.5, {"s0": 1.2, "s1": 0.2, "top": 0.7, "foot": 0.05})
	if e.o.has("to"):
		var up := Vector3(0, 1.1, 0)
		e.beam(0, e.from + up, e.to + up, 0.55, 0.42, {"flow": 3.0})
		e.beam(1, e.from + up, e.to + up, 1.3, 0.36, {"a": 0.6})
		for i in 5: e.ground(0, 0.8, 0.5, {"at": e.spot(0, e.from.distance_to(e.to) * (i + 0.5) / 5.0), "d": 0.02 * i})
## He is there: {at, unit}
func m_blink_hit(e: FxOne) -> void:
	e.k = 1.0
	_blink(e, 0.3, 1.5)
func _blink(e: FxOne, a: float, b: float) -> void:
	e.down()
	var up := Vector3(0, 1.1, 0)
	e.flare(5, a, b, 0.45, {"at": up, "rays": 4.0, "near": 0.3})
	e.flare(1, 0.4, 1.7, 0.24, {"at": up, "near": 0.3})
	e.ground(1, 1.5, 0.9, {"which": 0, "grow": 0.12, "turn": 2.2})
	e.ground(2, 2.4, 0.4, {})
	e.swarm(32, 8, 0.8, {"at": up, "r0": 0.3, "r1": 1.4, "tall": 1.4, "s0": 0.17, "s1": 0.03, "spin": 2.0})
	e.lamp(8.0, 3.0, 0.4, {"at": up})

func m_hush_hit(e: FxOne) -> void:
	e.flare(4, 1.6, 0.25, 0.32, {"near": 0.4})
	e.flare(5, 0.9, 0.3, 0.45, {"near": 0.4, "rays": 5.0})
	e.flare(1, 0.3, 1.0, 0.2, {"near": 0.4, "d": 0.24})
	e.swarm(12, 13, 0.7, {"r0": 0.3, "r1": 1.2, "s0": 0.20, "s1": 0.08, "spin": 2.0, "d": 0.24})
	e.lamp(6.0, 2.2, 0.35)
## Silenced: signs that go round his mouth.
func m_hush_aura(e: FxOne) -> void:
	e.hold(0.3)
	e.swarm(6, 13, -1.6, {"on": "head", "at": Vector3(0, 0.12, 0), "r0": 0.45, "r1": 0.45, "ball": 0.0, "turn": 5.0, "s0": 0.13, "s1": 0.13})
	e.flare(4, 0.42, 0.42, 0.0, {"on": "head", "at": Vector3(0, 0.12, 0), "a": 0.7})

func m_kindled_mind_cast(e: FxOne) -> void:
	e.shell("tube", 1, Vector3(0.8, 2.6, 0.8), 1.1, {"on": "feet", "s0": 0.6, "s1": 1.1, "top": 0.8, "foot": 0.05, "flow": 1.6, "a": 0.7})
	e.ground(1, 1.7, 1.4, {"on": "feet", "which": 0, "grow": 0.4, "turn": 0.8})
	e.swarm(12, 13, 1.3, {"on": "feet", "r0": 0.7, "r1": 0.8, "ball": 0.0, "rise": 2.6, "turn": 3.2, "s0": 0.15, "s1": 0.09, "spread": 0.6})
	e.swarm(20, 8, 1.2, {"on": "mid", "r0": 0.3, "r1": 1.0, "rise": 1.2, "s0": 0.15, "s1": 0.03, "spread": 0.6})
	e.flare(1, 0.4, 1.6, 0.35, {"on": "head", "at": Vector3(0, 0.3, 0), "d": 0.5, "rays": 7.0})
	e.lamp(7.0, 2.4, 1.0, {"on": "mid"})

func m_wellspring_aura(e: FxOne) -> void:
	e.hold(0.6)
	e.ground(6, 1.7, 0.0, {"on": "feet", "c": "zite", "grow": 0.7, "a": 0.42, "add": 0.5})
	e.ground(1, 2.0, 0.0, {"on": "feet", "which": 0, "grow": 0.6, "turn": 0.4})
	e.shell("tube", 1, Vector3(1.3, 3.2, 1.3), 0.0, {"on": "feet", "top": 0.8, "foot": 0.05, "flow": 1.0, "a": 0.15, "s0": 0.6})
	e.swarm(32, 0, -1.5, {"on": "feet", "r0": 1.6, "r1": 0.25, "ball": 0.0, "rise": 1.6, "turn": 4.0, "ease": -1.3, "s0": 0.09, "s1": 0.05})
	e.swarm(12, 12, -1.8, {"on": "feet", "r0": 0.4, "r1": 1.2, "ball": 0.0, "rise": 2.2, "s0": 0.12, "s1": 0.07, "wob": 0.15})
	e.flare(0, 1.4, 1.4, 0.0, {"on": "chest", "a": 0.45})
	e.lamp(7.0, 1.8, 0.0, {"on": "mid"})

func m_time_warp_cast(e: FxOne) -> void:
	e.flare(4, 0.4, 3.4, 0.55, {"at": Vector3(0, 1.1, 0)})
	e.flare(5, 0.4, 2.0, 0.8, {"at": Vector3(0, 1.1, 0), "rays": 3.0})
	e.ground(1, 3.2, 1.6, {"which": 5, "grow": 0.35, "turn": 2.6})
	e.ground(2, 5.0, 0.6, {})
	e.swarm(32, 8, 1.2, {"at": Vector3(0, 1, 0), "r1": 2.4, "ball": 0.4, "turn": 3.0, "s0": 0.18, "s1": 0.03})
	e.lamp(10.0, 3.5, 0.7, {"at": Vector3(0, 1.2, 0)})
## Time runs quicker about him: hands of light that turn on the ground, dust of gold that is behind him.
func m_time_warp_aura(e: FxOne) -> void:
	e.hold(0.5)
	e.ground(1, 1.5, 0.0, {"on": "feet", "which": 5, "turn": 2.4, "a": 0.8})
	e.swarm(20, 0, -1.2, {"on": "mid", "r0": 0.75, "r1": 0.85, "ball": 0.1, "tall": 1.4, "turn": 5.0, "s0": 0.05, "s1": 0.03})
	for i in 2: e.trail(1, 0.07, 0.5, {"f": func() -> Vector3: return e.place("mid") + Vector3(sin(e.t * 5.0 + PI * i) * 0.8, 0.7 * sin(e.t * 1.6 + PI * i), cos(e.t * 5.0 + PI * i) * 0.8)})
	e.lamp(5.0, 1.0, 0.0, {"on": "mid"})

# ---- Cataclysm: {at, r 14, t 8}: meteors, spears of ice and lightning, all at once

func m_cataclysm_cast(e: FxOne) -> void:
	m_fireball_cast(e)
	for q: Array in [["frost", 0.0], ["thunder", 2.1], ["fire", 4.2]]:
		var p := e.flare(2, 0.20, 0.20, 0.0, {"on": "chest", "c": q[0], "turn": 3.0})
		var g := e.flare(0, 0.6, 0.6, 0.0, {"on": "chest", "c": q[0], "a": 0.7})
		var off: float = q[1]
		e.each(func(_dt: float) -> void:
			var s := maxf(0.35, 1.5 - e.t * 0.5)
			p.xf.origin = Vector3(sin(e.t * 4.5 + off) * s, 0.4 + 0.3 * sin(e.t * 2.0 + off), cos(e.t * 4.5 + off) * s)
			g.xf.origin = p.xf.origin
			e._moved = true)
		e.trail(1, 0.12, 0.45, {"c": q[0], "f": func() -> Vector3: return e.place("chest") + e._basis * p.xf.origin})
	e.ground(1, 3.0, 0.0, {"on": "feet", "which": 0, "c": "arcane", "grow": 1.8, "turn": 0.8})
	e.beam(2, e.place("chest"), e.place("chest") + Vector3(0, 12, 0), 0.6, 0.0, {"c": "arcane", "a": 0.7, "flow": 2.5})

func m_cataclysm_area(e: FxOne) -> void:
	var r: float = e.num("r", 14.0)
	var secs: float = e.num("t", 8.0)
	e.k = 1.0
	e.hold(1.5)
	e.later(secs, e.stop)
	e.ground(1, r, 0.0, {"which": 0, "c": "arcane", "grow": 1.0, "turn": 0.15, "a": 0.9, "go": 1.0})
	e.ground(1, r * 0.62, 0.0, {"which": 3, "c": "thunder", "grow": 1.2, "turn": -0.3, "a": 0.7, "go": 1.0})
	e.puff(48, -5.0, "3c2f52", {"at": Vector3(0, 13.5, 0), "r0": r * 0.3, "r1": r * 1.0, "ball": 0.06, "turn": 1.4, "s0": 3.0, "s1": 4.2, "a": 0.72, "go": 1.5})
	e.puff(32, -4.4, "8a4a5c", {"at": Vector3(0, 12.6, 0), "r0": r * 0.1, "r1": r * 0.8, "ball": 0.05, "turn": 1.9, "s0": 2.2, "s1": 3.2, "a": 0.5, "go": 1.5})
	e.swarm(72, 1, -1.6, {"r0": r * 0.3, "r1": r * 0.95, "ball": 0.0, "rise": 5.0, "s0": 0.07, "s1": 0.02, "turn": 0.8, "stretch": 0.6})
	e.lamp(r * 2.2, 2.6, 0.0, {"at": Vector3(0, 6, 0)})

## One of them comes down: {at, r, school}
func m_cataclysm_hit(e: FxOne) -> void:
	e.k = 1.0
	match str(e.o.get("school", "fire")):
		"frost": e.also("cata_ice", {"school": "frost"})
		"thunder": e.also("cata_bolt", {"school": "thunder"})
		_: e.also("cata_rock", {"school": "fire"})

func cata_rock(e: FxOne) -> void:
	var where := e.at
	var top := where + Vector3(5.0 + randf() * 3.0, 15.0, -3.0 + randf() * 3.0)
	var p := e.rock("rock", 0.62, 0.33, {"free": true, "fire": 1.0, "stone": "3a2620", "turn": Vector2(4, 3)})
	var at := {"p": top}
	e.trail(0, 0.75, 0.45, {"f": func() -> Vector3: return at.p})
	e.trail(4, 0.6, 1.0, {"c": "earth", "a": 0.5, "add": 0.0, "f": func() -> Vector3: return at.p})
	e.each(func(_dt: float) -> void:
		at.p = top.lerp(where, minf(e.t / 0.30, 1.0))
		RenderingServer.instance_set_transform(p.r, Transform3D(Basis.from_scale(Vector3.ONE * 0.55), at.p)))
	e.later(0.30, func() -> void:
		e.flare(1, 0.6, 2.8, 0.2, {"at": Vector3(0, 0.6, 0), "near": 0.5})
		for i in 3: e.flare(3, 0.6, 1.9, 0.55 + 0.1 * i, {"at": _round(i, 3, 0.8) + Vector3(0, 0.7, 0), "near": 0.3, "d": 0.04 * i})
		e.ground(2, 3.6, 0.5, {})
		e.ground(3, 2.0, 4.0, {})
		e.rock("rubble12", 1.2, 0.9, {"out": 5.0, "up": 6.0, "fire": 0.6, "stone": "4a3428"})
		e.swarm(32, 1, 0.8, {"r1": 3.4, "s0": 0.08, "s1": 0.02, "stretch": 1.7, "fall": 8.0})
		e.puff(6, 1.4, "57443a", {"r1": 1.6, "rise": 1.2, "s0": 0.6, "s1": 1.4, "a": 0.45, "d": 0.1})
		for q in e.trails: q.live = false
		e.lamp(12.0, 5.0, 0.4, {"at": Vector3(0, 1, 0)}))

func cata_bolt(e: FxOne) -> void:
	var top := e.at + Vector3(-2.0 + randf() * 4.0, 13.5, -2.0 + randf() * 4.0)
	e.bolt(top, e.at, 0.10, 0.40, {"wild": 0.075, "rate": 13.0, "forks": 1.0})
	e.bolt(top, e.at, 0.035, 0.32, {"wild": 0.13, "rate": 18.0})
	e.flare(1, 0.5, 2.2, 0.17, {"at": Vector3(0, 0.4, 0), "near": 0.4, "hot": 2.2})
	e.flare(0, 1.6, 2.8, 0.34, {"at": Vector3(0, 0.6, 0)})
	e.ground(2, 3.0, 0.36, {})
	e.ground(5, 2.0, 1.4, {"grow": 0.07})
	e.swarm(32, 1, 0.6, {"r1": 2.8, "s0": 0.06, "s1": 0.015, "stretch": 1.8, "fall": 8.0})
	e.lamp(13.0, 6.0, 0.26, {"at": Vector3(0, 2, 0)})

func cata_ice(e: FxOne) -> void:
	var g := e.at
	var from := g + Vector3(2.2, 13.0, 0.8)
	var s := Vector3(1.9, 1.9, 3.0)
	var q := e.ice("spear", s, 0.28, {"free": true, "there": true})
	var b := Basis.looking_at(-(g - from).normalized(), Vector3.RIGHT) * Basis.from_scale(s)
	RenderingServer.instance_set_transform(q.r, Transform3D(b, from))
	e.each(func(_dt: float) -> void: if e.t < 0.30: RenderingServer.instance_set_transform(q.r, Transform3D(b, from.lerp(g, minf(e.t / 0.26, 1.0)))))
	e.later(0.26, func() -> void:
		e.ice("crystals9", Vector3(1.3, 1.5, 1.3), 1.0, {"quick": 0.1, "spread": 0.1})
		e.ground(4, 2.2, 3.0, {"grow": 0.2})
		e.ground(2, 2.8, 0.4, {})
		e.flare(0, 1.6, 2.6, 0.35, {"at": Vector3(0, 0.6, 0)})
		e.swarm(32, 6, 0.8, {"r1": 2.8, "s0": 0.26, "s1": 0.07, "stretch": 0.9, "fall": 6.0, "add": 0.3})
		e.mist(6, 1.0, {"r1": 1.7, "s0": 0.5, "s1": 1.1, "a": 0.4, "ball": 0.3})
		e.lamp(9.0, 3.5, 0.35, {"at": Vector3(0, 1, 0)}))

## Trinkets and talents that lean on the magician's own.

# ---------------------------------------------------------------- by the names they are called

## How many charges he carries: {unit, n}; a new one for each number.
func static_charges(e: FxOne) -> void: _static(e, clampi(e.n, 1, 8))

func m_crystal_tomb_hit(e: FxOne) -> void:
	e.also("m_frost_ward_hit", {"at": e.at + Vector3(0, 1.1, 0), "scale": 1.5})
	e.down()
	e.ground(2, 4.0, 0.5, {})
	e.ground(4, 2.4, 2.0, {"grow": 0.2})

func m_blizzard_hit(e: FxOne) -> void:
	e.swarm(12, 6, 0.45, {"r1": 0.9, "s0": 0.13, "s1": 0.04, "fall": 5.0, "stretch": 0.6, "add": 0.3})
	e.flare(0, 0.5, 0.9, 0.22, {"a": 0.8})
	e.mist(6, 0.6, {"r1": 0.6, "s0": 0.2, "s1": 0.5, "a": 0.3})
func m_frost_ring_hit(e: FxOne) -> void:
	m_blizzard_hit(e)
	e.flare(4, 0.3, 1.0, 0.3, {"near": 0.3})
## A splinter the orb throws, and where it strikes.
func m_glacier_orb_fly(e: FxOne) -> void:
	e.fly(26.0, 0.1)
	e.ice("spear", Vector3(0.4, 0.4, 0.75), 0.0, {"there": true, "go": 0.02})
	e.trail(1, 0.11, 0.24)
	e.flare(0, 0.45, 0.45, 0.0, {"a": 0.5, "go": 0.1})
func m_glacier_orb_hit(e: FxOne) -> void: m_blizzard_hit(e)
func m_wildfire_hit(e: FxOne) -> void: small_fire(e)
func small_fire(e: FxOne) -> void:
	e.flare(3, 0.25, 0.85, 0.42, {"near": 0.3})
	e.flare(1, 0.2, 0.8, 0.16, {"near": 0.4})
	e.swarm(12, 1, 0.5, {"r1": 1.1, "s0": 0.045, "stretch": 1.4, "fall": 4.0})
func m_discharge_hit(e: FxOne) -> void: small_spark(e)
func m_ball_lightning_hit(e: FxOne) -> void: small_spark(e)
func small_spark(e: FxOne) -> void:
	e.flare(1, 0.2, 0.9, 0.14, {"near": 0.4, "hot": 2.0})
	e.swarm(12, 15, 0.3, {"r0": 0.15, "r1": 0.6, "s0": 0.24, "s1": 0.14, "spin": 5.0})
	e.swarm(12, 1, 0.45, {"r1": 1.2, "s0": 0.045, "s1": 0.01, "stretch": 1.8, "fall": 8.0})
func m_discharge_fly(e: FxOne) -> void: _leap(e, 0.045)

func m_combustion_cast(e: FxOne) -> void:
	e.down()
	e.flare(1, 0.5, 2.0, 0.24, {"on": "mid", "near": 0.4})
	e.flare(3, 0.5, 1.5, 0.42, {"on": "mid", "low": true})
	e.flame(1.7, 2.8, 0.55, {"on": "feet", "cards": 9})
	e.ground(2, 4.0, 0.55, {"on": "feet"})
	e.swarm(48, 1, 0.9, {"on": "mid", "r1": 2.6, "s0": 0.07, "stretch": 1.6, "rise": 1.0, "fall": 3.0})
	e.lamp(11.0, 4.0, 0.6, {"on": "mid"})
func m_overload_cast(e: FxOne) -> void:
	e.bolt(e.at + Vector3(1.4, 12.0, -0.8), e.at + Vector3(0, 1.6, 0), 0.06, 0.42, {"wild": 0.07, "rate": 13.0, "forks": 1.0})
	e.flare(1, 0.5, 2.0, 0.2, {"on": "mid", "near": 0.4, "hot": 2.2})
	e.ground(2, 3.6, 0.42, {"on": "feet"})
	e.ground(5, 2.0, 1.2, {"on": "feet", "grow": 0.08})
	e.swarm(32, 15, 0.5, {"on": "mid", "r0": 0.4, "r1": 1.8, "s0": 0.36, "s1": 0.2, "spin": 5.0})
	e.lamp(12.0, 5.0, 0.4, {"on": "mid"})
func m_stormcaller_cast(e: FxOne) -> void: m_overload_cast(e)
func m_frost_ward_cast(e: FxOne) -> void:
	e.flare(4, 1.9, 0.9, 0.4, {"on": "mid"})
	e.ground(2, 2.4, 0.45, {"on": "feet"})
	e.swarm(20, 7, 0.9, {"on": "mid", "r0": 1.8, "r1": 0.9, "turn": 3.0, "s0": 0.12, "s1": 0.06, "spin": 2.0})
	e.lamp(7.0, 2.5, 0.5, {"on": "mid"})
func m_crystal_tomb_cast(e: FxOne) -> void:
	m_frost_ward_cast(e)
	e.mist(12, 1.0, {"on": "feet", "r0": 0.4, "r1": 1.8, "ball": 0.05, "s0": 0.4, "s1": 1.0, "a": 0.4})
