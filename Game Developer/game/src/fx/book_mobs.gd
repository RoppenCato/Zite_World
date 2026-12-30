class_name FxMobs
extends RefCounted
## What mobs do. Most of it is a handful of shapes that they share (a slam, a sweep, a breath, a rush, a pool ...), each made of what its school is made of: stone breaks, slime splashes, frost stands up in crystals.
## Which name is drawn as which shape: data/fx.json, rows: "bog_troll_sweep": {"do": "sweep"}. What a row may say besides: of (what it is made of, MADE below), school, on, what. The few that are like nothing else stand at the end.
## Curt's calls (src/mobs/mob_moves.gd) give the true sizes: {at, r, yaw, wide, long, r0, t}; what is drawn is as large as what strikes. How a recipe is written: src/fx/fx_one.gd.

const MADE := {"physical": "rock", "earth": "rock", "steel": "rock", "fire": "fire", "danger": "fire", "frost": "ice", "thunder": "storm", "nature": "wood", "shadow": "dark", "void": "dark", "night": "dark", "hex": "dark", "blood": "dark", "ghost": "dark",
	"holy": "light", "gold": "light", "light": "light", "arcane": "light", "zite": "crystal", "petal": "petal", "poison": "wet", "slime": "wet", "honey": "wet", "water": "wet", "coral": "wet", "sand": "sand", "wind": "air", "toxic": "wet", "silk": "air"}

func _of(e: FxOne) -> String: return str(e.row.get("of", MADE.get(e.school, "rock")))
func _round(i: int, n: int, r: float, off := 0.0) -> Vector3: return Vector3(sin(TAU * i / n + off) * r, 0, cos(TAU * i / n + off) * r)
func _dice(i: int, q := 0.618) -> float: return fposmod(i * q + 0.37, 1.0)
## A place of its own (metres from its middle) as a place in the world.
func _there(e: FxOne, z: Vector3) -> Vector3: return e.at + e._basis * z
## How large he is who does it, against a man.
func _big(e: FxOne) -> float: return clampf(e.unit.tall / 1.9, 0.65, 3.0) if e.unit else 1.0

# ---------------------------------------------------------------- something comes down

## The ground at `z` where something strikes, as far as r: by what it is made of.
func _breaks(e: FxOne, r: float, z := Vector3.ZERO, d := 0.0, lasts := 1.0) -> void:
	var s := sqrt(maxf(r, 0.4))
	var up := z + Vector3(0, 0.45 * s, 0)
	match _of(e):
		"rock":
			e.ground(5, r * 0.85, 2.6 * lasts, {"at": z, "d": d, "grow": 0.07, "c": e.row.get("glow", "earth"), "hot": 0.9})
			e.ground(2, r * 1.06, 0.40, {"at": z, "d": d, "c": "physical", "a": 0.8})
			e.rock("rubble12", 0.40 * s, 1.0, {"at": z, "d": d, "out": r * 1.05, "up": 2.8 * s, "fall": 13.0, "stone": "7a6a58"})
			e.puff(20, 1.15, "c0a888", {"at": z, "d": d, "r0": r * 0.25, "r1": r * 1.02, "ball": 0.08, "rise": 0.5, "s0": 0.24 * s, "s1": 0.62 * s, "a": 0.5})
			e.puff(6, 1.0, "a08a70", {"at": z, "d": d, "r0": 0.2, "r1": r * 0.4, "rise": 1.1 * s, "s0": 0.22 * s, "s1": 0.6 * s, "a": 0.45})
			e.flare(1, 0.3 * s, 0.85 * s, 0.14, {"at": up, "d": d, "near": 0.4, "a": 0.8})
		"fire":
			e.flare(3, 0.30 * r, 0.62 * r, 0.50, {"at": up, "d": d, "near": 0.3})
			e.flare(1, 0.4 * s, 1.35 * s, 0.17, {"at": up, "d": d, "near": 0.5})
			e.flare(0, 0.6 * r, 1.0 * r, 0.35, {"at": up, "d": d, "a": 0.7})
			e.ground(3, r * 0.95, 2.8 * lasts, {"at": z, "d": d, "grow": 0.10})
			e.ground(2, r * 1.08, 0.42, {"at": z, "d": d})
			e.swarm(32, 1, 0.75, {"at": up, "d": d, "r1": r * 1.1, "s0": 0.05 * s, "s1": 0.015, "stretch": 1.8, "fall": 8.0})
			e.swarm(20, 2, 0.7, {"at": z, "d": d, "kinds": 2.0, "r0": r * 0.2, "r1": r * 0.85, "ball": 0.1, "rise": 0.9, "s0": 0.24 * s, "s1": 0.08, "spread": 0.2})
			e.puff(12, 1.5, "3c302e", {"at": up, "d": d + 0.12, "r0": 0.2 * r, "r1": r * 0.6, "rise": 1.2 * s, "s0": 0.3 * s, "s1": 0.85 * s, "a": 0.5})
			e.lamp(r * 2.4, 4.0, 0.45, {"at": up, "d": d})
		"ice", "crystal":
			e.ice("crystals9", Vector3(0.42, 0.72, 0.42) * r, 1.5 * lasts, {"at": z, "d": d, "quick": 0.09, "spread": 0.05})
			for i in 5: e.ice("crystals5", Vector3(0.24, 0.36 + 0.20 * _dice(i), 0.24) * r, 1.3 * lasts, {"c": "petal" if i % 2 and _of(e) == "crystal" else e.school, "at": z + _round(i, 5, r * 0.68, 0.4), "d": d + 0.04 + 0.03 * i, "quick": 0.09})
			if _of(e) == "ice": e.ground(4, r, 2.6 * lasts, {"at": z, "d": d, "grow": 0.16})
			else: e.ground(5, r * 0.9, 2.4 * lasts, {"at": z, "d": d, "grow": 0.08})
			e.ground(2, r * 1.06, 0.42, {"at": z, "d": d})
			e.swarm(20, 6, 0.7, {"at": up, "d": d, "r1": r * 0.95, "s0": 0.10 * s, "s1": 0.03, "fall": 7.0, "stretch": 0.5, "spin": 4.0, "add": 0.3})
			e.mist(12, 1.2, {"at": z, "d": d, "r0": r * 0.2, "r1": r * 0.95, "ball": 0.1, "rise": 0.4, "s0": 0.25 * s, "s1": 0.65 * s, "a": 0.36})
			e.flare(1, 0.3 * s, 1.0 * s, 0.16, {"at": up, "d": d, "near": 0.4})
			e.lamp(r * 2.2, 2.6, 0.45, {"at": up, "d": d})
		"storm":
			var g := _there(e, z)
			e.bolt(g + Vector3(1.6, 15.0, -1.0), g, 0.055 * s, 0.30, {"d": d, "wild": 0.07, "rate": 15.0, "forks": 0.9, "run": 0.03})
			e.bolt(g + Vector3(-1.0, 15.0, 1.4), g, 0.030 * s, 0.24, {"d": d + 0.10, "wild": 0.10, "rate": 20.0, "forks": 0.4, "run": 0.03})
			e.flare(1, 0.5 * s, 1.6 * s, 0.18, {"at": up, "d": d, "near": 0.4, "hot": 2.2})
			e.flare(0, 0.5 * r, 0.9 * r, 0.32, {"at": up, "d": d})
			e.ground(5, r * 0.9, 1.5 * lasts, {"at": z, "d": d, "grow": 0.06})
			e.ground(2, r * 1.08, 0.36, {"at": z, "d": d})
			e.swarm(12, 15, 0.45, {"at": z, "d": d, "r0": r * 0.2, "r1": r * 0.8, "ball": 0.2, "s0": 0.24 * s, "s1": 0.14 * s, "spin": 5.0})
			e.swarm(20, 1, 0.6, {"at": up, "d": d, "r1": r, "s0": 0.05 * s, "s1": 0.012, "stretch": 1.8, "fall": 8.0})
			e.lamp(r * 2.8, 5.0, 0.28, {"at": up, "d": d})
		"dark":
			e.flare(3, 0.22 * r, 0.55 * r, 0.55, {"at": up, "d": d, "near": 0.3})
			e.shell("dome", 0, Vector3(r, r * 0.55, r), 0.42, {"at": z, "d": d, "s0": 0.15, "s1": 1.0, "rim": 2.4, "a": 0.45, "fine": 1.6})
			e.ground(6, r * 0.95, 1.5 * lasts, {"at": z, "d": d, "grow": 0.12, "add": 0.25})
			e.ground(2, r * 1.06, 0.45, {"at": z, "d": d})
			e.swarm(20, 2, 0.9, {"at": z, "d": d, "kinds": 2.0, "r0": r * 0.2, "r1": r * 0.9, "ball": 0.1, "rise": 1.3, "turn": 1.2, "s0": 0.22 * s, "s1": 0.07, "spread": 0.2})
			e.swarm(20, 1, 0.6, {"at": up, "d": d, "r1": r, "s0": 0.05 * s, "s1": 0.012, "stretch": 1.6})
			e.mist(12, 1.3, {"at": z, "d": d, "r0": r * 0.2, "r1": r * 0.95, "ball": 0.1, "rise": 0.5, "s0": 0.25 * s, "s1": 0.65 * s, "a": 0.4, "add": 0.15})
			e.lamp(r * 2.2, 2.6, 0.45, {"at": up, "d": d})
		"light":
			e.shell("tube", 1, Vector3(r * 0.42, 2.4 + r * 0.9, r * 0.42), 0.55, {"at": z, "d": d, "foot": 0.02, "top": 0.85, "flow": 2.0, "a": 0.55, "s0": 0.5, "s1": 1.0})
			e.flare(1, 0.4 * s, 1.5 * s, 0.20, {"at": up, "d": d, "near": 0.5, "rays": 13.0})
			e.ground(11, r * 1.05, 1.0 * lasts, {"at": z, "d": d, "a": 0.9})
			e.ground(1, r * 0.92, 1.1 * lasts, {"at": z, "d": d, "which": e.style().rune, "grow": 0.12, "a": 0.7})
			e.ground(2, r * 1.06, 0.42, {"at": z, "d": d})
			e.swarm(12, 8, 0.9, {"at": up, "d": d, "r0": r * 0.2, "r1": r * 0.8, "rise": 1.0, "s0": 0.18 * s, "s1": 0.04, "spin": 1.5, "spread": 0.3})
			e.swarm(20, 1, 0.7, {"at": z, "d": d, "r0": r * 0.2, "r1": r * 0.8, "ball": 0.1, "rise": 2.4, "s0": 0.05 * s, "s1": 0.012, "stretch": 1.6})
			e.lamp(r * 2.4, 3.6, 0.45, {"at": up, "d": d})
		"wood":
			e.ice("crystals9", Vector3(0.44, 0.78, 0.44) * r, 1.4 * lasts, {"at": z, "d": d, "quick": 0.10, "spread": 0.06, "paint": "6e5236", "within": 0.0})
			for i in 4: e.ice("crystals5", Vector3(0.24, 0.46, 0.24) * r, 1.2 * lasts, {"at": z + _round(i, 4, r * 0.66, 0.6), "d": d + 0.05 + 0.03 * i, "quick": 0.10, "paint": "5e4630", "within": 0.0})
			e.ground(5, r * 0.92, 2.2 * lasts, {"at": z, "d": d, "grow": 0.08})
			e.ground(2, r * 1.05, 0.42, {"at": z, "d": d, "a": 0.8})
			e.bits(20, 10, 1.3, "7ec04a", {"at": z, "d": d, "r0": r * 0.2, "r1": r * 0.95, "dir": Vector3.UP, "tight": 0.45, "fall": 4.0, "s0": 0.13 * s, "s1": 0.09 * s, "add": 0.15})
			e.rock("rubble7", 0.36 * s, 0.9, {"at": z, "d": d, "out": r * 0.9, "up": 3.0 * s, "fall": 13.0, "stone": "5a4632"})
			e.puff(12, 1.0, "9a8464", {"at": z, "d": d, "r0": r * 0.2, "r1": r * 0.95, "ball": 0.1, "rise": 0.5, "s0": 0.24 * s, "s1": 0.6 * s, "a": 0.45})
			e.lamp(r * 1.8, 1.6, 0.5, {"at": up, "d": d})
		"petal":
			e.flare(0, 0.5 * r, 0.95 * r, 0.45, {"at": up, "d": d, "a": 0.8})
			e.flare(4, 0.2 * r, 0.9 * r, 0.40, {"at": up, "d": d, "near": 0.2, "a": 0.7})
			e.swarm(32, 9, 1.5, {"at": up, "d": d, "r0": 0.1, "r1": r, "fall": 1.2, "wob": 0.2, "s0": 0.14 * s, "s1": 0.10 * s, "spin": 2.5, "add": 0.1})
			e.swarm(12, 8, 1.0, {"at": up, "d": d, "r1": r * 0.8, "s0": 0.18 * s, "s1": 0.04, "spin": 1.5, "spread": 0.4})
			e.ground(2, r * 1.05, 0.45, {"at": z, "d": d, "a": 0.8})
			e.mist(12, 1.1, {"at": up, "d": d, "r1": r * 0.8, "s0": 0.25 * s, "s1": 0.7 * s, "a": 0.35})
			e.lamp(r * 2.0, 2.0, 0.5, {"at": up, "d": d})
		"wet":
			e.shell("horn", 5, Vector3(r * 0.80, 0.70 * s, r * 0.80), 0.48, {"at": z, "d": d, "s0": 0.35, "s1": 1.15, "foot": 0.05, "top": 0.75, "fine": 3.0, "a": 0.8})
			e.swarm(32, 12, 0.8, {"at": z + Vector3(0, 0.1, 0), "d": d, "r0": r * 0.15, "r1": r * 0.9, "dir": Vector3.UP, "tight": 0.45, "fall": 11.0, "s0": 0.17 * s, "s1": 0.09 * s, "add": 0.25})
			e.swarm(20, 1, 0.55, {"at": up, "d": d, "r1": r * 0.95, "dir": Vector3.UP, "tight": 0.3, "fall": 9.0, "s0": 0.06 * s, "s1": 0.02, "stretch": 1.2, "add": 0.3})
			e.ground(6, r * 0.95, 1.5 * lasts, {"at": z, "d": d, "grow": 0.14, "add": 0.12})
			e.ground(2, r * 1.06, 0.42, {"at": z, "d": d})
			e.mist(12, 0.9, {"at": z, "d": d, "r0": r * 0.2, "r1": r * 0.85, "ball": 0.2, "rise": 0.5, "s0": 0.22 * s, "s1": 0.6 * s, "a": 0.32})
			e.lamp(r * 1.8, 1.4, 0.4, {"at": up, "d": d})
		"sand":
			e.puff(32, 1.3, "e2be82", {"at": z, "d": d, "r0": r * 0.2, "r1": r * 1.05, "ball": 0.1, "rise": 0.7, "s0": 0.28 * s, "s1": 0.8 * s, "a": 0.62})
			e.puff(12, 1.2, "caa06a", {"at": z, "d": d, "r0": 0.2, "r1": r * 0.45, "rise": 1.7 * s, "s0": 0.24 * s, "s1": 0.7 * s, "a": 0.55})
			e.bits(48, 0, 0.9, "f0d090", {"at": z, "d": d, "r0": r * 0.1, "r1": r, "dir": Vector3.UP, "tight": 0.35, "fall": 9.0, "s0": 0.055, "s1": 0.04})
			e.ground(2, r * 1.08, 0.45, {"at": z, "d": d, "a": 0.9})
			e.ground(5, r * 0.7, 1.6 * lasts, {"at": z, "d": d, "grow": 0.08, "hot": 0.7})
		_:
			e.shell("tube", 3, Vector3(r * 0.8, 1.0 + 0.5 * r, r * 0.8), 0.6, {"at": z, "d": d, "s0": 0.3, "s1": 1.2, "flow": 2.4, "twist": 0.6, "a": 0.6})
			e.ground(2, r * 1.08, 0.42, {"at": z, "d": d})
			e.ground(10, r, 0.7, {"at": z, "d": d, "turn": 1.6, "a": 0.6})
			e.puff(20, 1.0, "e6e4da", {"at": z, "d": d, "r0": r * 0.2, "r1": r, "ball": 0.1, "turn": 1.2, "rise": 0.4, "s0": 0.22 * s, "s1": 0.6 * s, "a": 0.45})
			e.bits(12, 10, 1.1, "9ab85a", {"at": z, "d": d, "r0": r * 0.2, "r1": r, "ball": 0.2, "turn": 2.0, "rise": 1.0, "fall": 1.5, "s0": 0.12, "s1": 0.08})

## A slam, a leap that lands, a bomb that bursts, roots that come up: all of it round one place. {at, r}
func slam(e: FxOne) -> void: _breaks(e, e.wide(3.0))

## A heap of sharp things in a ring round a safe place. {at, r0, r}
func ring_out(e: FxOne) -> void:
	var r := e.wide(8.0)
	_ring(e, e.num("r0", 0.0), r)
func _ring(e: FxOne, r0: float, r: float, d := 0.0) -> void:
	if r0 < 0.3:
		_breaks(e, r, Vector3.ZERO, d)
		return
	var mid := (r0 + r) * 0.5
	var half := (r - r0) * 0.5
	var n := clampi(int(TAU * mid / (half * 1.25)), 6, 18)
	var of := _of(e)
	var s := sqrt(half)
	for i in 2: e.slash(-PI, PI, r0 + half * 0.2 * i, r - half * 0.2 * i, 0.55, {"at": Vector3(0, 0.25 + 0.25 * i, 0), "d": d + 0.05 * i, "run": 0.35, "tail": 1.6, "stand": 0.0, "grows": 1.0, "a": 0.85 - 0.3 * i, "tilt": Vector3(0, i * 2.1, 0)})
	for i in n:
		var p := _round(i, n, mid, 0.3 * _dice(i))
		var z := e.spot(p.x, p.z)
		var w := d + 0.16 * float(i) / n
		e.ground({"ice": 4, "fire": 3, "wet": 6, "dark": 6, "light": 11}.get(of, 5), half * 1.0, 1.4, {"at": z, "d": w, "grow": 0.10, "a": 0.9})
		if of in ["ice", "crystal", "wood"]:
			var p2 := {"c": "petal" if i % 2 and of == "crystal" else e.school, "at": e.spot(p.x * (1.0 + 0.10 * (_dice(i, 0.77) - 0.5)), p.z), "d": w, "quick": 0.09, "spread": 0.05}
			if of == "wood": p2.merge({"paint": "6e5236", "within": 0.0})
			e.ice("crystals9" if i % 2 else "crystals5", Vector3(0.62, 0.85 + 0.6 * _dice(i), 0.62) * half * 0.9, 1.1, p2)
		elif of == "fire": e.flame(half * 0.8, half * 1.1, 0.8, {"at": z, "d": w, "cards": 3})
		elif of == "storm": e.bolt(_there(e, z) + Vector3(1, 12, 0), _there(e, z), 0.05, 0.26, {"d": w, "wild": 0.09, "run": 0.03})
		elif of in ["light", "dark"]: e.shell("tube", 1, Vector3(half * 0.45, 1.4 + half * 1.2, half * 0.45), 0.6, {"at": z, "d": w, "foot": 0.02, "top": 0.9, "flow": 1.8, "a": 0.32})
		elif of == "rock":
			if i % 2: e.rock("rubble7", 0.4 * s, 0.9, {"at": z, "d": w, "out": half * 0.9, "up": 3.4 * s, "fall": 13.0})
			e.puff(6, 1.0, "c0a888", {"at": z, "d": w, "r1": half * 0.9, "ball": 0.1, "rise": 0.8, "s0": 0.24 * s, "s1": 0.7 * s, "a": 0.5})
	if of in ["ice", "crystal", "light", "dark", "wet"]: e.mist(32, 1.2, {"d": d + 0.05, "r0": r0 + half * 0.4, "r1": r, "ball": 0.0, "rise": 0.7, "s0": 0.3 * s, "s1": 0.8 * s, "a": 0.32})
	e.swarm(48, 1, 0.8, {"d": d, "r0": r0 + half * 0.3, "r1": r, "ball": 0.0, "rise": 2.2, "s0": 0.07, "s1": 0.02, "stretch": 1.6})
	e.lamp(r * 1.8, 3.0, 0.5, {"at": Vector3(0, 1.4, 0), "d": d})

# ---------------------------------------------------------------- it is seen coming

## Before he strikes: what gathers where the blow will come from, and a glint that says: now. {unit, t}. on: hands hand_r weapon mouth feet chest.
func tell(e: FxOne) -> void:
	var secs := maxf(e.num("t", 1.0), 0.3)
	var on: String = e.row.get("on", "hands")
	var of := _of(e)
	var s := e.style()
	e.k = _big(e)
	e.hold(0.2)
	e.later(secs, e.stop)
	var up := Vector3(0, e.num("up", 0.0), 0)      # the top of the staff over the hand that holds it, where the model has no mark for it
	if on == "hand_r" and e.unit is Mob and e.unit.spot("weapon").distance_to(e.unit.spot("hand_r")) > 0.3 * e.k:      # a tip of its own (else "weapon" is the hand itself)
		on = "weapon"
		up = Vector3.ZERO
	if of in ["rock", "air", "sand"]:
		e.swarm(12, 1, -0.5, {"on": on, "r0": 0.9, "r1": 0.05, "ease": -1.6, "s0": 0.04, "s1": 0.015, "stretch": 1.2, "a": 0.7})
		e.puff(6, -0.9, "c4b08c" if of != "sand" else "e2be82", {"on": "feet", "r0": 0.2, "r1": 0.8, "ball": 0.1, "rise": 0.3, "s0": 0.18, "s1": 0.45, "a": 0.35})
	else:
		# a small dense light in his hand or on his staff: he himself keeps his own colours, or one sees nobody
		var halo := e.flare(0, 0.5, 0.5, 0.0, {"on": on, "at": up, "a": 0.38})
		var core := e.flare(2, 0.1, 0.1, 0.0, {"on": on, "at": up, "turn": 1.6, "near": 0.15})
		e.each(func(_dt: float) -> void:
			var u := minf(e.t / secs, 1.0)
			FxOne.put(core, "F", Vector4(2, 0.08 + 0.15 * u, 0.3, 1.6))
			FxOne.put(halo, "F", Vector4(0, 0.24 + 0.26 * u, 0.3, 0.0)))
		e.swarm(20, s.mote, -0.55, {"on": on, "at": up, "r0": 1.0, "r1": 0.05, "ease": -1.7, "s0": 0.05, "s1": 0.02, "stretch": 1.0 if int(s.mote) == 1 else 0.0, "turn": 2.4})
		e.swarm(6, s.bit, -0.7, {"on": on, "at": up, "r0": 0.15, "r1": 0.4, "rise": 0.35, "s0": 0.12, "s1": 0.05, "kinds": s.kinds, "spin": 3.0})
		e.ground(0, 1.3, 0.0, {"on": "feet", "a": 0.4})
		e.lamp(4.0, 0.5, 0.0, {"on": on, "at": up * e.k + Vector3(0, 0.35, 0)})
	var glint := maxf(0.0, secs - 0.26)
	e.flare(4, 0.60, 0.10, 0.24, {"on": on, "at": up, "d": glint, "near": 0.3, "a": 0.7})
	e.flare(1, 0.15, 0.55, 0.22, {"on": on, "at": up, "d": glint, "near": 0.3, "rays": 5.0, "hot": 1.8})

## Dust under his feet and wind before him while he runs. {unit}
func rush(e: FxOne) -> void:
	var m := _big(e) if e.unit else 1.0
	e.k = clampf(e.unit.r / 0.55, 0.7, 3.0) if e.unit else 1.0
	e.hold(0.3)
	e.later(e.num("secs", 1.6), e.stop)
	var of := _of(e)
	var dust: String = {"sand": "e2be82", "ice": "e8f4ff", "wet": "e8c060"}.get(of, "c4b090")
	e.shell("dome", 3, Vector3(0.75, 1.25, 0.75), 0.0, {"at": Vector3(0, 0.75, 0.25), "tilt": Vector3(PI / 2.0, 0, 0), "flow": 2.6, "fine": 2.0, "a": 0.55, "go": 0.15})
	e.trail(3 if of in ["rock", "air", "sand"] else 1, 0.55, 0.36, {"on": "chest", "a": 0.8})
	e.trail(1, 0.12, 0.45, {"on": "chest", "at": Vector3(0.45, 0.25, 0)})
	e.trail(1, 0.12, 0.45, {"on": "chest", "at": Vector3(-0.45, 0.25, 0)})
	e.emit(38.0, 4, {"on": "feet", "at": Vector3(0, 0.15, 0), "kinds": 2, "paint": dust, "add": 0.0, "life": 0.8, "s0": 0.3, "s1": 0.95, "wide": 0.3, "wild": 0.8, "up": 0.7, "a": 0.5})
	e.emit(16.0, 11 if of == "rock" else 0 if of == "sand" else int(e.style().bit), {"on": "feet", "at": Vector3(0, 0.15, 0), "paint": "7a6248", "add": 0.0, "life": 0.7, "s0": 0.09, "s1": 0.06, "wide": 0.3, "wild": 1.8, "up": 2.2, "fall": 9.0} if of in ["rock", "sand"] else {"on": "chest", "wide": 0.4, "life": 0.7, "s0": 0.12, "s1": 0.03, "wild": 0.8, "kinds": e.style().kinds})
	if not of in ["rock", "air", "sand"]: e.lamp(6.0 * m, 1.5, 0.0, {"on": "chest"})

## He is run over, bitten, struck. {at: his breast}
func knock(e: FxOne) -> void:
	var hard: float = e.row.get("hard", 1.3)
	e.k = 1.0
	e.flare(1, 0.3, 1.0 * hard, 0.18, {"near": 0.5})
	e.flare(4, 0.25, 0.95 * hard, 0.28, {"near": 0.4, "a": 0.7})
	e.swarm(20, 1, 0.45, {"r1": 1.3 * hard, "s0": 0.06, "s1": 0.015, "stretch": 1.8, "fall": 6.0})
	e.swarm(6, 8, 0.6, {"r0": 0.3, "r1": 0.95 * hard, "s0": 0.22, "s1": 0.05, "spin": 2.0, "c": "gold"})
	var of := _of(e)
	if of in ["rock", "air", "sand"]: e.puff(12, 0.7, "e2be82" if of == "sand" else "d8c8ac", {"r1": 0.95 * hard, "s0": 0.25, "s1": 0.7, "a": 0.42})
	else:
		var s := e.style()
		e.flare(0, 0.7 * hard, 1.2 * hard, 0.3, {})
		e.swarm(12, s.bit, 0.65, {"r1": 1.1 * hard, "kinds": s.kinds, "s0": 0.16, "s1": 0.05, "spin": 4.0, "fall": 5.0 if int(s.bit) in [6, 11, 12, 10, 9] else 0.0, "add": 0.3})
		e.mist(6, 0.7, {"r1": 0.8 * hard, "s0": 0.25, "s1": 0.6, "a": 0.35})
	e.lamp(6.0, 2.4, 0.25)

# ---------------------------------------------------------------- it swings, it breathes

## A wide swing over the ground before him, as far as it strikes. {at, yaw, wide, r, n}
func sweep(e: FxOne) -> void:
	var r := e.wide(5.0)
	var a := clampf(e.num("wide", 2.0) * 0.5, 0.3, PI)
	var way := -1.0 if e.n % 2 == 0 else 1.0
	var of := _of(e)
	var steel := of in ["rock", "air", "sand"]
	var high := r * 0.30 + 0.2
	for i in 2: e.slash(-a * way, a * way, r * (0.40 - 0.10 * i), r * (0.98 - 0.16 * i), 0.44, {"at": Vector3(0, high, 0), "d": 0.04 * i, "run": 0.62, "tail": 1.0, "grows": 1.04, "crescent": true, "stand": -0.25 * high, "tilt": Vector3(0.27, 0, 0.10 * way), "a": 1.0 - 0.3 * i, "c": "steel" if steel and i == 0 else e.school})
	var n := clampi(int(a * 2.0 * r / 2.4), 3, 9)
	var s := sqrt(r) * 0.62
	for i in n:
		var b := lerpf(-a, a, (i + 0.5) / n) * way
		var z := e.spot(sin(b) * r * 0.74, cos(b) * r * 0.74)
		var d := 0.04 + 0.12 * float(i) / n
		match of:
			"ice", "crystal":
				e.ice("crystals5", Vector3(0.75, 0.70 + 0.4 * _dice(i), 0.75) * s, 1.0, {"at": z, "d": d, "quick": 0.08})
				e.ground(4, r * 0.24, 1.8, {"at": z, "d": d, "grow": 0.1})
			"dark", "fire":
				e.flame(0.8 * s, 1.0 * s, 0.6, {"at": z, "d": d, "cards": 3})
				if i % 2 == 0: e.ground(3, r * 0.24, 1.8, {"at": z, "d": d, "grow": 0.1})
			"wet": e.swarm(12, 12, 0.7, {"at": z, "d": d, "r1": r * 0.22, "dir": Vector3(sin(b), 0.9, cos(b)), "tight": 0.5, "fall": 9.0, "s0": 0.13, "s1": 0.06, "add": 0.2})
			_: e.puff(6, 0.9, "e2be82" if of == "sand" else "c4b090", {"at": z, "d": d, "r1": r * 0.18, "ball": 0.2, "rise": 0.7, "s0": 0.32 * s, "s1": 0.85 * s, "a": 0.45})
	if steel: e.swarm(20, 1, 0.4, {"at": Vector3(0, high, 0), "r0": r * 0.5, "r1": r, "ball": 0.0, "s0": 0.05, "s1": 0.012, "stretch": 1.8, "dir": Vector3(0, 0.1, 1), "tight": clampf(1.0 - a / PI, 0.0, 0.8), "c": "gold"})
	else:
		e.mist(12, 0.9, {"at": Vector3(0, 0.3, r * 0.45), "r1": r * 0.5, "ball": 0.15, "s0": 0.3 * s, "s1": 0.8 * s, "a": 0.32})
		e.lamp(r * 1.6, 2.4, 0.3, {"at": Vector3(0, 1.0, r * 0.5)})

## Three claws at once through the air before him. {at, yaw, r}
func claws(e: FxOne) -> void:
	var r := e.wide(3.0)
	var b := Basis(Vector3.BACK, 0.72) * Basis(Vector3.RIGHT, -1.2)
	for i in 3:      # their broad side to him who stands before it
		var off := Vector3(0.75, -0.65, 0) * (i - 1) * 0.48 * sqrt(r / 3.0)
		e.slash(-1.15, 1.15, r * 0.36, r * 0.56, 0.32, {"at": b * Vector3(0, 0, -r * 0.40) + Vector3(0, 1.15, r * 0.62) + off, "basis": b, "d": 0.03 * i, "run": 0.7, "tail": 0.9, "crescent": true, "stand": 0.0, "grows": 1.12})
	e.flare(1, 0.3, 1.0, 0.16, {"at": Vector3(0, 1.0, r * 0.6), "near": 0.4})
	if _of(e) == "rock": e.puff(6, 0.6, "c4b090", {"at": Vector3(0, 0.1, r * 0.6), "r1": 0.8, "ball": 0.1, "s0": 0.2, "s1": 0.6, "a": 0.4})
	else:
		var s := e.style()
		e.swarm(12, s.bit, 0.6, {"at": Vector3(0, 0.9, r * 0.6), "kinds": s.kinds, "r1": r * 0.6, "s0": 0.18, "s1": 0.05, "spin": 3.0, "fall": 4.0 if int(s.bit) == 6 else 0.0})
		e.mist(12, 0.8, {"at": Vector3(0, 0.5, r * 0.6), "r1": r * 0.5, "s0": 0.3, "s1": 0.8, "a": 0.4, "add": 0.2})
		if _of(e) == "ice":
			e.ground(4, r * 0.7, 1.8, {"at": Vector3(0, 0, r * 0.55), "grow": 0.12})
			for i in 5: e.ice("crystals5", Vector3(0.6, 0.6, 0.6), 1.0, {"at": e.spot((i - 2) * r * 0.24, r * (0.8 - 0.06 * absf(i - 2))), "d": 0.05, "quick": 0.08})
		e.lamp(r * 2.0, 2.2, 0.3, {"at": Vector3(0, 1.0, r * 0.5)})

## A handful of something flung before him: stones, sand, brew. {at, yaw, wide, r, from}
func spray(e: FxOne) -> void:
	var r := e.wide(6.0)
	var a := clampf(e.num("wide", 1.2) * 0.5, 0.2, 1.4)
	var of := _of(e)
	var way := Vector3(0, 0.12, 1)
	var tight := clampf(1.0 - a / 1.7, 0.1, 0.85)
	var mouth := Vector3(0, 0.6, 0.4)
	match of:
		"rock":
			e.bits(48, 11, 0.75, "8a7660", {"at": mouth, "r0": 0.2, "r1": r, "dir": way, "tight": tight, "fall": 7.0, "s0": 0.20, "s1": 0.16, "spin": 6.0})
			e.puff(32, 0.95, "c0a888", {"at": mouth, "r0": 0.2, "r1": r * 0.95, "dir": way, "tight": tight, "ball": 0.4, "s0": 0.35, "s1": 1.1, "a": 0.55})
			e.ground(5, r * 0.32, 1.6, {"at": Vector3(0, 0, 0.6), "c": "earth", "grow": 0.07})
		"sand":
			e.puff(48, 1.15, "e2be82", {"at": mouth, "r0": 0.2, "r1": r, "dir": way, "tight": tight, "ball": 0.4, "s0": 0.4, "s1": 1.35, "a": 0.62})
			e.bits(72, 0, 0.7, "f6dca0", {"at": mouth, "r0": 0.2, "r1": r * 1.05, "dir": way, "tight": tight, "fall": 3.0, "s0": 0.05, "s1": 0.035, "stretch": 1.2})
		_:
			e.shell("cone", 2, Vector3(tan(a) * r * 0.75, r * 0.22, r), 0.55, {"at": mouth, "tilt": Vector3(0.05, 0, 0), "flow": 1.6, "fine": 2.0, "s0": 0.4, "s1": 1.0})
			e.swarm(48, 12, 0.7, {"at": mouth, "r0": 0.2, "r1": r, "dir": way, "tight": tight, "fall": 6.0, "s0": 0.20, "s1": 0.10, "add": 0.2})
			for i in 5:
				var b := lerpf(-a, a, _dice(i)) * 0.8
				var l := r * lerpf(0.35, 0.85, _dice(i, 0.41))
				e.ground(6, r * 0.17, 1.8, {"at": e.spot(sin(b) * l, cos(b) * l), "d": 0.12 + 0.2 * l / r, "grow": 0.12, "add": 0.12})
			e.lamp(r * 1.5, 1.8, 0.4, {"at": Vector3(0, 1.0, r * 0.5)})

## Breath: it stands out of his mouth as long as he breathes, and what it touches goes on burning. {at, yaw, wide, r, from: his mouth, t}; it may be turned while it lasts.
func breath(e: FxOne) -> void:
	var r := e.wide(8.0)
	var secs := e.num("t", 1.4)
	var a := clampf(e.num("wide", 1.0) * 0.5, 0.15, 1.05)
	var mouth: Vector3 = e._basis.inverse() * (e.from - e.at) if e.o.has("from") else Vector3(0, 1.5, 0.8)
	if mouth.length() > r * 0.6: mouth = Vector3(0, 1.5, 0.8)
	mouth.z = maxf(mouth.z, 0.2)
	var long := maxf(2.0, r - mouth.z)
	var dip := atan2(mouth.y - 0.5, long)
	var L := long / cos(dip)
	var w := tan(a) * r * 0.86
	var tall := minf(w * 0.55, 1.0 + r * 0.16)
	var of := _of(e)
	var s := e.style()
	e.hold(0.35)
	if not e.id.ends_with("_cast"): e.later(secs, e.stop)
	for i in 2: e.shell("cone", 2, Vector3(w * (1.0 - 0.42 * i), tall * (1.0 - 0.35 * i), L * (1.0 - 0.12 * i)), 0.0, {"at": mouth, "tilt": Vector3(dip, 0, 0), "flow": 1.0 + 0.7 * i, "fine": 2.0 + i, "s0": 0.15, "a": 0.95, "go": 0.3, "eat": 0.10})
	e.flare(0, 0.9, 0.9, 0.0, {"at": mouth, "a": 0.7, "go": 0.2})
	e.flare(1, 0.55, 0.55, 0.0, {"at": mouth, "turn": 5.0, "go": 0.2})
	var v := L / 0.55
	var ahead := Vector3(0, -sin(dip), cos(dip)) * v
	var p := {"at": mouth, "v": ahead, "local": true, "wild": v * tan(a) * 0.62, "flat": 0.35, "life": 0.55, "wide": 0.15, "air": 0.4}
	match of:
		"fire": e.emit(90.0, 2, p.merged({"kinds": 2, "s0": 0.28, "s1": 0.75, "a": 0.75}))
		"ice": e.emit(60.0, 4, p.merged({"kinds": 2, "s0": 0.3, "s1": 1.0, "a": 0.4, "add": 0.5}))
		"dark": e.emit(90.0, 2, p.merged({"kinds": 2, "s0": 0.30, "s1": 0.9, "a": 0.8, "add": 0.6}))
		"wet": e.emit(70.0, 4, p.merged({"kinds": 2, "s0": 0.25, "s1": 0.9, "a": 0.5, "add": 0.25}))
		"storm": e.emit(60.0, 15, p.merged({"s0": 0.45, "s1": 0.8, "life": 0.35}))
	e.emit(80.0, 1 if of != "ice" else 6, p.merged({"s0": 0.09, "s1": 0.04, "stretch": 1.6 if of != "ice" else 0.4, "of": 0}, true))
	if of == "storm":
		e.each(func(dt: float) -> void:
			if e.over < INF or randf() > dt * 16.0: return
			var b := randf_range(-a, a)
			var l := r * randf_range(0.6, 1.0)
			var to := _there(e, Vector3(sin(b) * l, 0.1, cos(b) * l))
			to.y = Fx.ground(to.x, to.z) + 0.1
			e.bolt(_there(e, mouth), to, 0.05, 0.16, {"wild": 0.10, "rate": 20.0, "run": 0.03})
			e.swarm(6, 15, 0.3, {"at": e._basis.inverse() * (to - e.at), "r1": 0.8, "s0": 0.35, "s1": 0.2, "fix": true}))
	var u := {"n": 0.0}
	e.each(func(dt: float) -> void:      # what it leaves on the ground
		if e.over < INF: return
		u.n += dt / 0.13
		if u.n < 1.0: return
		u.n -= 1.0
		var b := randf_range(-a, a) * 0.85
		var l := r * sqrt(randf_range(0.10, 0.80))
		e.ground({"fire": 3, "ice": 4, "wet": 6, "storm": 5}.get(of, 3), r * randf_range(0.12, 0.19), 1.7, {"at": e.spot(sin(b) * l, cos(b) * l), "fix": true, "grow": 0.18, "a": 0.85}))
	e.mist(12, -0.8, {"at": Vector3(0, 0.4, r * 0.7), "r1": w * 0.8, "ball": 0.15, "rise": 0.8, "s0": 0.3, "s1": 1.0, "a": 0.3})
	e.lamp(r * 1.7, 3.2, 0.0, {"at": Vector3(0, 1.4, r * 0.45)})
	e.lamp(5.0, 2.0, 0.0, {"at": mouth})

# ---------------------------------------------------------------- it is thrown, it is shot

## Thrown in a high bow: what: stone jar keg glob snow spore. {from, to, t, arc}
func lob(e: FxOne) -> void:
	e.k = clampf(e.num("scale", 1.0), 1.0, 2.4)
	e.fly(16.0, 2.6)
	var what: String = e.row.get("what", "stone")
	match what:
		"stone":
			e.rock("rock", 0.42, 0.0, {"stone": "8a7e70", "turn": Vector2(5.0, 3.4)})
			e.trail(4, 0.32, 0.3, {"c": "earth", "a": 0.35})      # thin: whoever threw it stands behind it
			e.emit(12.0, 4, {"kinds": 2, "paint": "b8a48a", "add": 0.0, "life": 0.5, "s0": 0.14, "s1": 0.34, "wild": 0.3, "a": 0.26})
			e.emit(10.0, 11, {"paint": "7a6a58", "add": 0.0, "life": 0.7, "s0": 0.08, "s1": 0.06, "wild": 0.9, "fall": 9.0})
		"jar", "keg":
			var big := 0.20 if what == "jar" else 0.34
			e.rock("rock", big, 0.0, {"stone": "8a5a34" if what == "jar" else "6e4a2c", "turn": Vector2(7.0, 4.0), "fire": 0.0})
			e.flare(1, 0.42, 0.42, 0.0, {"at": Vector3(0, big + 0.05, 0), "turn": 9.0, "go": 0.05, "c": "fire"})
			e.flare(0, 0.9, 0.9, 0.0, {"a": 0.5, "go": 0.1, "c": "fire"})
			e.emit(70.0, 1, {"at": Vector3(0, big, 0), "life": 0.4, "s0": 0.045, "s1": 0.012, "wild": 2.2, "stretch": 1.4, "fall": 5.0, "c": "fire", "of": 0})
			e.trail(4, 0.20, 0.55, {"c": "earth", "a": 0.45})
			e.lamp(6.0, 1.8, 0.0, {"at": Vector3.ZERO, "c": "fire"})
		"snow":
			e.rock("rock", 0.36, 0.0, {"stone": "f0f8ff", "turn": Vector2(6.0, 3.0)})
			e.emit(40.0, 7, {"life": 0.8, "s0": 0.10, "s1": 0.04, "wild": 0.7, "fall": 1.0})
			e.trail(4, 0.30, 0.4, {"a": 0.5})
		_:
			e.flare(7, 0.34, 0.34, 0.0, {"turn": 2.0, "go": 0.05})
			e.flare(0, 0.85, 0.85, 0.0, {"a": 0.45, "go": 0.1})
			e.trail(1, 0.26, 0.34, {"add": 0.2})
			e.emit(36.0, 12, {"life": 0.6, "s0": 0.12, "s1": 0.06, "wild": 0.7, "fall": 7.0, "add": 0.2})
			e.lamp(5.0, 1.2, 0.0, {"at": Vector3.ZERO})

## An arrow: a shaft, a thin line of air behind it. {from, to, t}
func arrow(e: FxOne) -> void:
	e.k = 1.0
	e.fly(32.0, 0.15)
	e.ice("spear", Vector3(0.045, 0.045, 1.0), 0.0, {"there": true, "paint": "8a6238", "within": 0.0, "go": 0.02})
	e.ice("spear", Vector3(0.075, 0.075, 0.26), 0.0, {"at": Vector3(0, 0, 0.5), "there": true, "c": "steel", "go": 0.02})
	e.trail(1, 0.10, 0.16, {"c": "steel", "a": 0.8})
	e.flare(1, 0.16, 0.16, 0.0, {"at": Vector3(0, 0, 0.7), "c": "steel", "go": 0.03, "a": 0.8})
func arrow_hit(e: FxOne) -> void:
	e.k = 1.0
	e.flare(1, 0.12, 0.55, 0.14, {"near": 0.4, "c": "steel"})
	e.swarm(12, 1, 0.35, {"r1": 0.8, "s0": 0.045, "s1": 0.012, "stretch": 1.6, "fall": 6.0, "c": "gold"})
	e.puff(6, 0.45, "e0d2ba", {"r1": 0.45, "s0": 0.16, "s1": 0.42, "a": 0.4})
## A ball out of a barrel: too quick to see, but for its streak and the smoke where it came from.
func shot(e: FxOne) -> void:
	e.k = 1.0
	var a := e.from
	e.fly(46.0, 0.0)
	e.flare(2, 0.09, 0.09, 0.0, {"go": 0.03, "c": "fire"})
	e.trail(1, 0.09, 0.12, {"c": "fire"})
	var way := e._basis * Vector3(0, 0, 1)
	for i in 12: e.fx.mote(a + way * 0.3, way * randf_range(1.0, 5.0) + Vector3(randf() - 0.5, randf() * 0.7, randf() - 0.5) * 1.6, Color("cfc6ba", 0.55).srgb_to_linear(), 4 + i % 2, 0.9 + randf() * 0.5, 0.16, 0.75, -0.3, 2.6, 0.0)
	for i in 14: e.fx.mote(a + way * 0.3, way * randf_range(4.0, 12.0) + Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5) * 5.0, Color("ffb040").srgb_to_linear(), 1, 0.25, 0.05, 0.01, 4.0, 2.0, 1.0, 1.6)
	Fx.light(a + way * 0.4, Color("ffb060"), 3.0, 6.0, 0.14)

## An arrow drawn long, let go all at once along a line. {from, to, at, yaw, long}
func long_shot(e: FxOne) -> void:
	e.k = 1.0
	var way := (e.to - e.from).normalized()
	e.beam(5, e.from, e.to + Vector3(0, 0.4, 0), 0.05, 0.30, {"w1": 0.13, "c": "steel"})
	var arrow_: bool = e.row.get("what", "") == "arrow"      # a great arrow has no fire at its mouth
	e.beam(1, e.from, e.to + Vector3(0, 0.4, 0), 0.35, 0.34, {"a": 0.5, "c": "steel" if arrow_ else "gold"})
	e.at = e.from
	if not arrow_: e.flare(1, 0.3, 0.9, 0.16, {"c": "gold", "near": 0.2})
	e.flare(4, 0.15, 0.8, 0.26, {"c": "steel", "a": 0.7})
	var L := e.from.distance_to(e.to)
	for i in int(L / 2.5):
		var p := e.from + way * (i + 0.8) * 2.5
		e.puff(6, 0.7, "d6c8ae", {"at": e._basis.inverse() * (Vector3(p.x, Fx.ground(p.x, p.z) + 0.15, p.z) - e.at), "d": 0.012 * i, "r1": 0.55, "ball": 0.1, "s0": 0.16, "s1": 0.5, "a": 0.35})
	if not arrow_: e.lamp(6.0, 2.0, 0.2, {"at": Vector3.ZERO, "c": "gold"})

## A bolt of a school: a head, its tail. As the plain one, larger with him who throws it. {from, to, t}
func dart(e: FxOne) -> void:
	e.k = clampf(e.num("scale", 1.0), 1.0, 1.6)
	e.fly(20.0, 0.25)
	var s := e.style()
	var of := _of(e)
	e.flare(0, 0.95, 0.95, 0.0, {"a": 0.55, "go": 0.12})
	if of in ["ice", "crystal"]: e.ice("spear", Vector3(0.30, 0.30, 0.85), 0.0, {"there": true, "go": 0.03})
	else: e.flare(7 if of == "wet" else 2, 0.25, 0.25, 0.0, {"turn": 3.0, "go": 0.08})
	e.trail(0 if of in ["fire", "dark"] else 2 if of == "storm" else 1, 0.30, 0.36, {"add": 0.2} if of == "wet" else {})
	e.emit(40.0, s.bit, {"kinds": s.kinds, "life": 0.6, "s0": 0.12, "s1": 0.04, "wild": 0.7, "fall": 4.0 if int(s.bit) in [12, 11] else 0.0, "add": 0.3 if int(s.bit) in [9, 10, 11, 12] else 0.8})
	e.lamp(6.5, 1.8, 0.0, {"at": Vector3.ZERO})
## It is there. {at: his breast}
func dart_hit(e: FxOne) -> void:
	e.k = 1.0
	var s := e.style()
	e.flare(1, 0.25, 1.1, 0.18, {"near": 0.4})
	e.flare(0, 0.6, 1.1, 0.28, {"a": 0.45})
	if _of(e) in ["fire", "dark"]: e.flare(3, 0.3, 0.85, 0.42, {"near": 0.2})
	else: e.flare(4, 0.2, 0.95, 0.32, {"near": 0.2, "a": 0.7})
	e.swarm(20, s.bit, 0.65, {"r1": 1.2, "kinds": s.kinds, "s0": 0.15, "s1": 0.05, "spin": 4.0, "fall": 6.0 if int(s.bit) in [6, 11, 12, 10, 9] else 0.0, "add": 0.3})
	e.swarm(12, 1, 0.42, {"r1": 1.4, "s0": 0.05, "s1": 0.012, "stretch": 1.6, "fall": 4.0})
	e.mist(6, 0.8, {"r1": 0.7, "s0": 0.25, "s1": 0.65, "a": 0.35})
	e.lamp(6.0, 1.0, 0.3)

## Something rolls or runs along the ground, moved by whoever sent it: move(). what: snow wave blade.  {at, r: half as broad as it is}
func roller(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.3)
	e._held = true
	e._looks = true
	var r := e.num("r", 1.3)
	match str(e.row.get("what", "wave")):
		"snow":
			e.rock("ball", r * 0.92, 0.0, {"at": Vector3(0, r * 0.85, 0), "stone": "f4faff", "turn": Vector2(0.0, 0.0)})
			var ball := e.parts[-1]
			e.each(func(_dt: float) -> void:
				var p := e.at + Vector3(0, r * 0.85, 0)
				RenderingServer.instance_set_transform(ball.r, Transform3D(e._basis * Basis(Vector3.RIGHT, e.t * 9.0) * Basis.from_scale(Vector3.ONE * r * 0.92), p)))
			ball.free = true
			e.emit(60.0, 4, {"at": Vector3(0, 0.2, -r * 0.4), "kinds": 2, "paint": "f0f8ff", "add": 0.1, "life": 1.0, "s0": 0.4, "s1": 1.3, "wide": r * 0.5, "wild": 0.9, "up": 0.9, "a": 0.55})
			e.emit(50.0, 7, {"at": Vector3(0, r, 0), "life": 0.9, "s0": 0.12, "s1": 0.05, "wide": r * 0.7, "wild": 2.0, "up": 1.5, "fall": 6.0})
			_leaves_track(e, 4, r * 0.8, 1.8)
		"wave":
			var h := clampf(r * 0.62, 1.1, 3.2)
			e.shell("wave", 5, Vector3(r, h, h * 0.9), 0.0, {"fine": 1.0 + r * 0.6, "flow": 1.2, "foot": 0.02, "top": 0.12, "s0": 0.2, "go": 0.35})
			e.shell("wave", 5, Vector3(r * 0.92, h * 0.62, h * 0.7), 0.0, {"at": Vector3(0, 0, -h * 0.55), "fine": 1.6 + r * 0.5, "flow": 1.5, "foot": 0.02, "top": 0.12, "s0": 0.2, "a": 0.7, "go": 0.35})
			var per := 14.0 * r
			e.each(func(dt: float) -> void:      # foam along its crest, spray before it
				if e.over < INF: return
				var m := int(per * dt + randf())
				for i in m:
					var x := randf_range(-r, r)
					var p := _there(e, Vector3(x, h * randf_range(0.75, 1.0), h * 0.2))
					e.fx.mote(p, e._basis * Vector3(randf() - 0.5, randf() * 2.2, randf() * 3.5), Color(0.75, 0.95, 1.0, 0.5), 4 + i % 2, 0.7, 0.22, 0.7, 5.0, 1.4, 0.35)
					e.fx.mote(p, e._basis * Vector3(randf_range(-1.5, 1.5), randf() * 3.5, randf_range(1.0, 5.0)), Color(0.7, 0.95, 1.0, 0.9), 12, 0.7, 0.10, 0.05, 10.0, 0.6, 0.3))
			_leaves_track(e, 6, r * 0.55, 1.1)
			e.lamp(r * 2.4, 1.2, 0.0, {"at": Vector3(0, h, 0)})
		_: pass
func _leaves_track(e: FxOne, kind: int, r: float, secs: float) -> void:
	var u := {"last": e.at}
	e.each(func(_dt: float) -> void:
		if e.over < INF or e.at.distance_to(u.last) < r * 1.1: return
		u.last = e.at
		e.ground(kind, r, secs, {"fix": true, "grow": 0.2, "a": 0.6, "add": 0.15 if kind == 6 else 0.3}))

## Straight through whatever stands ahead: a sting, a tail. {at, yaw, long, wide}
func thrust(e: FxOne) -> void:
	e.k = 1.0
	e.down()
	var L := e.num("long", 7.0)
	var w := e.num("wide", 1.5)
	var h := 1.1
	e.beam(5, _there(e, Vector3(0, h + 0.5, 0)), _there(e, Vector3(0, 0.4, L)), w * 0.10, 0.28, {"w1": w * 0.34})
	e.beam(1, _there(e, Vector3(0, h + 0.5, 0)), _there(e, Vector3(0, 0.4, L)), w * 0.6, 0.32, {"a": 0.5})
	e.ground(8, w * 0.42, 1.8, {"long": L, "grow": 0.10})
	var n := maxi(2, int(L / 1.9))
	for i in n:
		var z := e.spot(0.0, (i + 0.8) * L / (n + 0.3))
		e.puff(6, 0.8, "c0a888", {"at": z, "d": 0.03 * i, "r1": w * 0.55, "ball": 0.1, "rise": 0.5, "s0": 0.25, "s1": 0.7, "a": 0.42})
		if _of(e) == "wet": e.swarm(12, 12, 0.65, {"at": z, "d": 0.03 * i, "r1": w * 0.6, "dir": Vector3.UP, "tight": 0.5, "fall": 10.0, "s0": 0.12, "s1": 0.06, "add": 0.2})
	_breaks(e, w * 0.95, e.spot(0.0, L * 0.94), 0.05, 0.6)

# ---------------------------------------------------------------- what stays

## A pool or a burning patch, as long as it lies there. {at, r, t}
func pool(e: FxOne) -> void:
	var r := e.wide(2.5)
	var of := _of(e)
	var s := sqrt(r)
	e.hold(0.7)
	match of:
		"fire":
			e.ground(3, r, 0.0, {"grow": 0.4})
			var n := clampi(int(r * 2.2), 4, 9)
			for i in n:
				var p := _round(i, n, r * (0.36 if i % 2 else 0.72), 0.7)
				e.flame(0.55 * s, (0.65 + 0.35 * _dice(i)) * s, 0.0, {"at": e.spot(p.x, p.z), "cards": 3, "d": 0.05 * i})
			e.swarm(20, 1, -1.3, {"r0": r * 0.2, "r1": r * 0.85, "ball": 0.0, "rise": 2.0, "wob": 0.2, "s0": 0.05, "s1": 0.015})
			e.puff(6, -1.8, "3c302e", {"at": Vector3(0, 0.6, 0), "r0": r * 0.2, "r1": r * 0.6, "ball": 0.0, "rise": 1.9, "s0": 0.3 * s, "s1": 0.8 * s, "a": 0.32})
			e.lamp(r * 2.6, 1.8, 0.0, {"at": Vector3(0, 0.9, 0)})
		"ice":
			e.ground(4, r, 0.0, {"grow": 0.5})
			e.mist(12, -2.0, {"r0": r * 0.2, "r1": r * 0.8, "ball": 0.0, "rise": 0.4, "turn": 0.5, "s0": 0.3 * s, "s1": 0.7 * s, "a": 0.26})
			e.swarm(12, 8, -1.5, {"r0": r * 0.1, "r1": r * 0.85, "ball": 0.0, "rise": 0.4, "s0": 0.14, "s1": 0.03})
			e.lamp(r * 1.8, 0.8, 0.0)
		"wood":
			e.ground(5, r, 0.0, {"grow": 0.3})
			for i in 5:
				var p := _round(i, 5, r * 0.6, 0.3)
				e.ice("crystals5", Vector3(0.5, 0.55, 0.5) * s, 0.0, {"at": e.spot(p.x, p.z), "paint": "6e5236", "within": 0.0, "d": 0.04 * i})
		_:      # what is wet, what is dark
			e.ground(6, r, 0.0, {"grow": 0.35, "add": 0.10 if of == "wet" else 0.28})
			e.ground(0, r * 1.3, 0.0, {"a": 0.35})
			e.swarm(12, 12 if of == "wet" else 0, -1.5, {"r0": r * 0.1, "r1": r * 0.85, "ball": 0.0, "rise": 0.55, "s0": 0.07 * s, "s1": 0.13 * s, "add": 0.3, "wob": 0.05})
			e.mist(12, -1.9, {"r0": r * 0.2, "r1": r * 0.8, "ball": 0.0, "rise": 0.8, "turn": 0.6, "s0": 0.24 * s, "s1": 0.7 * s, "a": 0.26, "add": 0.35})
			if of != "wet": e.swarm(12, 2, -1.1, {"kinds": 2.0, "r0": r * 0.2, "r1": r * 0.85, "ball": 0.0, "rise": 0.9, "s0": 0.22 * s, "s1": 0.08})
			e.lamp(r * 2.0, 0.9, 0.0)

## A wind that walks: sand in it, or dust, or stars. It is moved by who sent it. {at, r, t}
func whirlwind(e: FxOne) -> void:
	var r := e.wide(1.9)
	e.hold(0.5)
	e._held = true
	var h := r * 1.9
	for i in 2: e.shell("horn", 3, Vector3(r * (1.0 - 0.32 * i), h * (1.0 + 0.12 * i), r * (1.0 - 0.32 * i)), 0.0, {"flow": 1.5 + 0.8 * i, "fine": 2.0 + i, "twist": 1.6, "swell": 0.12, "s0": 0.2, "foot": 0.03, "top": 0.35, "a": 0.9 - 0.2 * i})
	e.ground(10, r * 1.15, 0.0, {"turn": 1.8, "a": 0.8})
	e.swarm(48, 1, -0.9, {"r0": r * 0.45, "r1": r * 1.05, "ball": 0.0, "rise": h * 0.95, "turn": 7.0, "s0": 0.06, "s1": 0.03, "stretch": 1.4})
	e.puff(12, -0.9, "d8b478" if _of(e) == "sand" else "c8c0b0", {"r0": r * 0.4, "r1": r * 1.15, "ball": 0.0, "rise": 0.5, "turn": 2.4, "s0": 0.3, "s1": 0.85, "a": 0.5})
	e.bits(12, 11, -1.1, "a07a48", {"r0": r * 0.4, "r1": r * 0.9, "ball": 0.0, "rise": h * 0.8, "turn": 6.0, "s0": 0.10, "s1": 0.08, "fall": 0.0})
## A dark star that comes after him. {at (the ground), r, t}
func orb(e: FxOne) -> void:
	var r := e.wide(1.0)
	e.hold(0.25)
	e._held = true
	var up := Vector3(0, 1.0, 0)
	e.flare(0, r * 1.7, r * 1.7, 0.0, {"at": up, "a": 0.7})
	e.flare(2, r * 0.46, r * 0.46, 0.0, {"at": up, "turn": 2.6})
	e.flare(5, r * 0.95, r * 0.95, 0.0, {"at": up, "turn": 2.0, "a": 0.7})
	e.swarm(20, 1, -0.6, {"at": up, "r0": r * 1.3, "r1": 0.05, "ease": -1.7, "turn": 2.2, "s0": 0.05, "s1": 0.015, "stretch": 1.2})
	e.trail(0, r * 0.62, 0.55, {"at": up})
	e.ground(0, r * 1.5, 0.0, {"a": 0.6})
	e.lamp(r * 5.0, 1.4, 0.0, {"at": up})

# ---------------------------------------------------------------- not where one thought

## Gone, or there again: smoke and light drawn into one point, or out of it. {at, r}
func vanish(e: FxOne) -> void:
	e.k = clampf(e.num("r", 0.8) / 0.75, 0.8, 3.0)
	e.flare(5, 1.3, 0.15, 0.36, {"turn": 5.0})
	e.flare(0, 1.4, 0.3, 0.36, {})
	e.swarm(32, 1, 0.38, {"r0": 1.7, "r1": 0.05, "ease": -2.0, "turn": 2.5, "s0": 0.06, "s1": 0.02, "stretch": 1.4})
	e.mist(20, 0.9, {"r0": 0.2, "r1": 1.15, "s0": 0.35, "s1": 0.9, "a": 0.55, "add": 0.15})
	e.swarm(12, 2, 0.6, {"kinds": 2.0, "d": 0.12, "r1": 0.9, "rise": 1.0, "s0": 0.26, "s1": 0.08})
	e.flare(1, 0.2, 0.9, 0.16, {"d": 0.26, "near": 0.3})
	e.ground(0, 1.6, 0.6, {"at": e.foot()})
	e.lamp(6.0, 2.2, 0.4)
func appear(e: FxOne) -> void:
	e.k = clampf(e.num("r", 0.8) / 0.75, 0.8, 3.0)
	e.flare(1, 0.3, 1.5, 0.20, {"near": 0.3})
	e.flare(5, 0.3, 1.6, 0.45, {"turn": -4.0})
	e.swarm(32, 1, 0.5, {"r0": 0.1, "r1": 1.8, "turn": 1.6, "s0": 0.06, "s1": 0.015, "stretch": 1.4})
	e.mist(20, 1.0, {"r0": 0.3, "r1": 1.4, "s0": 0.4, "s1": 1.0, "a": 0.55, "add": 0.15})
	e.ground(2, 2.0, 0.42, {"at": e.foot()})
	e.lamp(7.0, 2.8, 0.35)

# ---------------------------------------------------------------- beams, songs, what drinks

## A beam that burns where it goes, laid anew each frame by reach(). {from, to, t, wide}
func ray(e: FxOne) -> void:
	e.hold(0.25)
	e.unit = null
	e.k = 1.0
	var w := e.num("wide", 1.8)
	var of := _of(e)
	var water := of == "wet"
	var a := e.beam(3 if water else 0, e.from, e.to, w * 0.24, 0.0, {"w1": w * 0.30, "flow": 2.2, "go": 0.2})
	var b := e.beam(1, e.from, e.to, w * 0.52, 0.0, {"a": 0.5, "go": 0.2})
	var c := e.beam(0, e.from, e.to, w * 0.40, 0.0, {"a": 0.4, "flow": 1.3, "wave": 0.10, "go": 0.2})
	var mouth := e.flare(1, w * 0.62, w * 0.62, 0.0, {"free": true, "turn": 4.0, "go": 0.2})
	var halo := e.flare(0, w * 0.95, w * 0.95, 0.0, {"free": true, "go": 0.2, "a": 0.8})
	var end_ := e.flare(1, w * 0.75, w * 0.75, 0.0, {"free": true, "turn": -6.0, "go": 0.2})
	var u := {"n": 0.0, "k": 0.0}
	var s := e.style()
	e.each(func(dt: float) -> void:
		if e.to_unit: e.to = e.to_unit.chest()
		var grow := minf(1.0, e.t / 0.18)
		var there := e.from.lerp(e.to, grow)
		e.span(a, e.from, there, w * 0.24, w * 0.30)
		e.span(b, e.from, there, w * 0.52, w * 0.60)
		e.span(c, e.from, there, w * 0.40, w * 0.50)
		RenderingServer.instance_set_transform(mouth.r, Transform3D(Basis.IDENTITY, e.from))
		RenderingServer.instance_set_transform(halo.r, Transform3D(Basis.IDENTITY, e.from))
		RenderingServer.instance_set_transform(end_.r, Transform3D(Basis.IDENTITY, there))
		if e.over < INF: return
		u.n += dt / 0.09
		if u.n >= 1.0 and grow >= 1.0:
			u.n = 0.0
			u.k += 1.0
			var l := 1.0 - 0.32 * _dice(int(u.k))      # it scorches along its last third
			var g := e.from.lerp(e.to, l)
			var z := e._basis.inverse() * (Vector3(g.x, Fx.ground(g.x, g.z), g.z) - e.at)
			e.ground(6 if water else 4 if of == "ice" else 3, w * randf_range(0.42, 0.62), 1.3, {"at": z, "fix": true, "grow": 0.08, "a": 0.8}))
	e.emit(70.0, 1, {"f": func() -> Vector3: return e.to, "life": 0.5, "wild": 3.0, "up": 2.5, "s0": 0.08, "s1": 0.02, "stretch": 1.4, "fall": 9.0})
	e.emit(26.0, s.bit, {"f": func() -> Vector3: return e.to, "kinds": s.kinds, "life": 0.7, "wild": 1.6, "up": 1.6, "s0": 0.2, "s1": 0.06, "fall": 5.0 if water else 0.0})
	e.emit(24.0, 4, {"f": func() -> Vector3: return e.to, "kinds": 2, "life": 0.8, "wild": 0.9, "up": 1.2, "s0": 0.25, "s1": 0.8, "a": 0.18, "add": 0.5})
	e.lamp(9.0, 2.6, 0.0, {"at": Vector3.ZERO})
	e.each(func(_dt: float) -> void: if e.over == INF and fmod(e.t, 0.1) < 0.02: Fx.light(e.to + Vector3(0, 0.6, 0), Color(e.pal[1].x, e.pal[1].y, e.pal[1].z).linear_to_srgb(), 2.4, 7.0, 0.16))

## A thread of power from one to the other as long as both stand: what it heals or guards. {from, to}
func link(e: FxOne) -> void:
	e.hold(0.4)
	e.unit = null
	e.k = 1.0
	var a := e.beam(0, e.from, e.to, 0.09, 0.0, {"flow": 1.4, "wave": 0.22})
	var b := e.beam(1, e.from, e.to, 0.42, 0.0, {"a": 0.4})
	e.each(func(dt: float) -> void:
		if e.to_unit: e.to = e.to_unit.chest()
		e.span(a, e.from, e.to, 0.09, 0.15)
		e.span(b, e.from, e.to, 0.35, 0.6)
		if e.over < INF or randf() > dt * 14.0: return
		e.fx.mote(e.from + Vector3(randf() - 0.5, randf() - 0.5, randf() - 0.5) * 0.5, (e.to - e.from) / 0.9, Color(e.pal[0].x, e.pal[0].y, e.pal[0].z), 0, 0.9, 0.16, 0.06, 0.0, 0.0))
	e.ground(0, 1.4, 0.0, {"at": Vector3(0, -0.8, 0), "a": 0.5})

## Life drawn out of him along threads. {from, to: him}
func drink(e: FxOne) -> void:
	e.hold(0.3)
	e.unit = null
	e.k = 1.0
	var l: Array = []
	for i in 3: l.append(e.beam(0, e.from, e.to, 0.05, 0.0, {"flow": -1.6 - 0.3 * i, "wave": 0.20 + 0.14 * i, "a": 1.0 if i == 0 else 0.7}))
	var glow := e.beam(1, e.from, e.to, 0.4, 0.0, {"a": 0.45})
	e.flare(2, 0.24, 0.24, 0.0, {"turn": 3.0})
	e.flare(0, 0.9, 0.9, 0.0, {"a": 0.7})
	var u := {"n": 0.0}
	e.each(func(dt: float) -> void:
		if e.to_unit: e.to = e.to_unit.chest()
		for q: FxOne.Part in l: e.span(q, e.from, e.to, 0.09, 0.04)
		e.span(glow, e.from, e.to, 0.4, 0.3)
		if e.over < INF: return
		u.n += dt * 46.0
		while u.n >= 1.0:
			u.n -= 1.0
			var p := e.to + Vector3(randf() - 0.5, randf() - 0.7, randf() - 0.5) * 0.9
			var c: Vector4 = e.pal[0 if randf() < 0.3 else 1]
			e.fx.mote(p, (e.from - p) / 0.7 + Vector3(randf() - 0.5, randf() - 0.2, randf() - 0.5) * 1.6, Color(c.x, c.y, c.z), 0, 0.7, 0.12, 0.04, 0.0, 0.0))
	e.lamp(6.0, 1.8, 0.0, {"at": Vector3.ZERO})

## A cry that goes out all round. {at, r}
func wail(e: FxOne) -> void:
	var r := e.wide(10.0)
	for i in 4: e.flare(4, 0.5, r * (1.0 - 0.1 * i), 0.75, {"at": Vector3(0, 1.5, 0), "d": 0.11 * i, "tall": 0.24, "a": 0.8 - 0.14 * i})
	for i in 3: e.ground(2, r * 1.05, 0.85, {"d": 0.12 * i, "a": 0.9 - 0.2 * i})
	e.shell("dome", 0, Vector3(r, r * 0.6, r), 0.6, {"s0": 0.08, "s1": 1.0, "rim": 2.6, "a": 0.32, "fine": 1.4})
	e.swarm(32, 2, 0.95, {"at": Vector3(0, 1.1, 0), "kinds": 2.0, "r0": 0.4, "r1": r * 0.9, "ball": 0.12, "s0": 0.5, "s1": 0.16, "stretch": 0.7, "spread": 0.3})
	e.mist(32, 1.3, {"at": Vector3(0, 0.5, 0), "r0": 0.5, "r1": r * 0.9, "ball": 0.06, "rise": 0.5, "s0": 0.6, "s1": 1.9, "a": 0.32, "add": 0.2, "spread": 0.2})
	e.lamp(r * 1.8, 3.2, 0.7, {"at": Vector3(0, 1.5, 0)})

## A song that draws him near: a ribbon of light and signs from her mouth to him. {from, to: him, t}
func song(e: FxOne) -> void:
	var secs := e.num("t", 2.0)
	e.hold(0.35)
	e.later(secs, e.stop)
	e.unit = null
	e.k = 1.0
	var l: Array = []
	for i in 3: l.append(e.beam(0, e.from, e.to, 0.11 - 0.03 * i, 0.0, {"flow": -1.0 - 0.4 * i, "wave": 0.35 + 0.22 * i, "a": 0.85 - 0.2 * i}))
	e.each(func(dt: float) -> void:
		if e.to_unit: e.to = e.to_unit.chest()
		for q: FxOne.Part in l: e.span(q, e.from, e.to, 0.05, 0.13)
		if e.over < INF or randf() > dt * 22.0: return
		var p := e.to + Vector3(randf() - 0.5, randf() - 0.3, randf() - 0.5) * 1.2
		e.fx.mote(p, (e.from - p) / 1.3 + Vector3(randf() - 0.5, 0.9 * randf(), randf() - 0.5), Color(e.pal[0].x, e.pal[0].y, e.pal[0].z), 13 if randf() < 0.5 else 12, 1.2, 0.17, 0.08, 0.0, 0.0))
	for i in 5: e.flare(4, 0.2, 1.3, 0.8, {"d": i * secs / 5.0, "a": 0.4})
	e.lamp(6.0, 0.5, 0.0, {"at": Vector3(0, 0.4, 0)})

## He is bewitched. {at: his breast}
func hexed(e: FxOne) -> void:
	e.k = 1.0
	e.flare(5, 1.5, 0.3, 0.55, {"turn": 5.0})
	e.flare(0, 1.3, 1.7, 0.6, {"a": 0.8})
	e.swarm(20, 13, 1.0, {"r0": 0.3, "r1": 1.1, "turn": 3.5, "rise": 0.8, "s0": 0.22, "s1": 0.10, "spread": 0.3})
	e.mist(20, 1.1, {"r0": 0.1, "r1": 1.0, "rise": 0.5, "turn": 1.5, "s0": 0.35, "s1": 0.9, "a": 0.55, "add": 0.2})
	e.swarm(20, 1, 0.6, {"r0": 1.5, "r1": 0.1, "ease": -1.6, "turn": 2.0, "s0": 0.05, "s1": 0.015, "stretch": 1.3})
	e.ground(1, 1.5, 1.3, {"at": e.foot(), "which": 7, "grow": 0.2})
	e.lamp(6.5, 2.4, 0.5)

# ---------------------------------------------------------------- like nothing else

## A web flung along a line. {at, yaw, long, wide}; or a ball of it that is moved along the line.
func giant_spider_web_fly(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.15)
	e._held = true
	e._looks = true
	var r := e.num("r", 0.8)
	var up := Vector3(0, 0.9, 0)
	e.flare(0, r * 1.3, r * 1.3, 0.0, {"at": up, "a": 0.5})
	e.swarm(20, 1, -0.35, {"at": up, "r0": 0.05, "r1": r * 1.1, "s0": 0.05, "s1": 0.03, "stretch": 2.2, "dir": Vector3(0, 0, 1), "tight": 0.2})
	for i in 4: e.trail(1, 0.05, 0.5, {"at": up + Vector3(cos(i * TAU / 4) * r * 0.6, sin(i * TAU / 4) * r * 0.45, 0)})
	e.trail(1, 0.16, 0.4, {"at": up})
	e.emit(20.0, 1, {"at": up, "life": 0.6, "s0": 0.05, "s1": 0.03, "stretch": 2.0, "wild": 0.8, "wide": r * 0.4})
func giant_spider_web_hit(e: FxOne) -> void:
	var r := maxf(1.2, e.wide(1.2))
	e.ground(7, r * 1.5, 1.6, {"grow": 0.10})
	e.flare(1, 0.3, 1.2, 0.18, {"at": Vector3(0, 0.8, 0), "near": 0.3})
	e.swarm(20, 1, 0.6, {"at": Vector3(0, 0.6, 0), "r1": r * 1.3, "s0": 0.05, "s1": 0.03, "stretch": 2.4, "fall": 3.0})
	e.puff(12, 0.8, "eef0f4", {"at": Vector3(0, 0.4, 0), "r1": r, "s0": 0.2, "s1": 0.6, "a": 0.45})

## Fae pollen.
func forest_sprite_pollen_burst_fly(e: FxOne) -> void:
	dart(e)
	e.emit(26.0, 9, {"life": 1.1, "s0": 0.13, "s1": 0.09, "wild": 0.6, "fall": 0.8, "add": 0.1})
func forest_sprite_pollen_burst_hit(e: FxOne) -> void:
	e.k = 1.0
	_breaks(e, 1.5, Vector3(0, -0.4, 0))

## Arrows out of the sky into one place for as long as it lasts. {at, r, t}
func bandit_archer_arrow_rain_lie(e: FxOne) -> void:
	var r := e.wide(3.6)
	var secs := e.num("t", 2.6)
	e.hold(0.8)
	var u := {"n": 0.0, "i": 0}
	e.each(func(dt: float) -> void:
		if e.over < INF: return
		u.n += dt * 17.0
		while u.n >= 1.0:
			u.n -= 1.0
			u.i += 1
			_falls(e, r * sqrt(randf()) * 0.96, randf() * TAU, 0.9))
	e.ground(0, r, 0.0, {"c": "danger", "a": 0.25})
	e.later(secs, e.stop)
func _falls(e: FxOne, l: float, a: float, stands: float) -> void:
	var g := _there(e, e.spot(sin(a) * l, cos(a) * l))
	var from := g + Vector3(2.2 + randf(), 10.0, 1.0)
	var way := (g - from).normalized()
	var b := Basis.looking_at(-way, Vector3.RIGHT)
	var q := e.ice("spear", Vector3(0.05, 0.05, 1.0), 0.22 + stands, {"free": true, "there": true, "paint": "8a6238", "within": 0.0})
	var t := {"t": 0.0}
	var bb := b * Basis.from_scale(Vector3(0.05, 0.05, 1.0))
	RenderingServer.instance_set_transform(q.r, Transform3D(bb, from))
	e.beam(5, from, g, 0.02, 0.22, {"w1": 0.07, "c": "steel", "a": 0.7})
	e.each(func(dt: float) -> void:
		if t.t > 0.5: return
		t.t += dt
		RenderingServer.instance_set_transform(q.r, Transform3D(bb, from.lerp(g - way * 0.35, minf(t.t / 0.2, 1.0))))
		if t.t > 0.2:
			t.t = 1.0
			for i in 3: e.fx.mote(g + Vector3(0, 0.1, 0), Vector3(randf() - 0.5, randf() * 1.4, randf() - 0.5) * 1.8, Color("d0c0a0", 0.5).srgb_to_linear(), 4 + i % 2, 0.6, 0.12, 0.4, 0.0, 2.0, 0.0))

## Green rain in which wounds close. {at, r, t}
func lizardman_shaman_healing_rain_lie(e: FxOne) -> void:
	var r := e.wide(5.0)
	e.hold(0.8)
	e.ground(1, r, 0.0, {"which": 6, "grow": 0.6, "a": 0.7})
	e.ground(0, r, 0.0, {"a": 0.4})
	e.swarm(72, 1, -0.6, {"at": Vector3(0, 5.0, 0), "r0": r * 0.95, "r1": r * 0.95, "ball": 0.0, "rise": -5.0, "ease": 1.0, "s0": 0.05, "s1": 0.05, "stretch": 1.0, "a": 0.8})
	for i in 2: e.swarm(20, 0, -1.6, {"r0": r * 0.1, "r1": r * (0.5 + 0.4 * i), "ball": 0.0, "rise": 1.3, "s0": 0.09, "s1": 0.03, "wob": 0.1})
	e.swarm(12, 10, -2.2, {"at": Vector3(0, 0.2, 0), "r0": r * 0.3, "r1": r * 0.8, "ball": 0.0, "rise": 1.6, "turn": 1.4, "s0": 0.12, "s1": 0.09, "spin": 1.5})
	e.mist(12, -1.5, {"at": Vector3(0, 5.2, 0), "r0": r * 0.2, "r1": r * 0.8, "ball": 0.0, "s0": 1.0, "s1": 1.7, "a": 0.25})
	e.lamp(r * 1.8, 1.2, 0.0, {"at": Vector3(0, 1.5, 0)})

## The golem turns to stone before it stamps. {unit, t}
func golem_skin(e: FxOne) -> void:
	e.k = _big(e)
	e.hold(0.4)
	e.later(maxf(0.5, e.num("t", 2.0)), e.stop)
	if e.unit and e.unit.node:
		Fx.coat(e.unit.node, "steel", 0.0, 0.7, 0.02)
		e.at_end(func() -> void: Fx.uncoat(e.unit.node))
	e.shell("gem", 0, Vector3(0.95, 1.05, 0.95), 0.0, {"on": "mid", "rim": 2.4, "fine": 1.2, "flow": 0.2, "a": 0.3, "s0": 1.4, "c": "steel"})
	e.bits(12, 11, -1.6, "8f8a86", {"on": "feet", "r0": 0.8, "r1": 1.1, "ball": 0.0, "rise": 1.4, "turn": 2.0, "s0": 0.13, "s1": 0.11, "fall": 0.0})
	e.swarm(12, 1, -0.7, {"on": "mid", "r0": 1.4, "r1": 0.6, "ease": -1.4, "s0": 0.05, "s1": 0.02, "stretch": 1.3, "c": "gold"})

## The drowned one lies there, and water gathers under him: he will stand up again. {unit, at, r, t}
func drowned_dead_rise_again_cast(e: FxOne) -> void:
	e.k = 1.0
	var secs := e.num("t", 2.6)
	e.hold(0.4)
	e.later(secs, e.stop)
	var r := maxf(1.0, e.num("r", 1.0))
	e.ground(6, r * 1.5, 0.0, {"on": "feet", "c": "ghost", "grow": secs, "add": 0.35})
	e.ground(1, r * 1.35, 0.0, {"on": "feet", "c": "ghost", "which": 7, "grow": secs * 0.9, "a": 0.7})
	e.swarm(32, 0, -0.9, {"on": "feet", "c": "ghost", "r0": r * 1.9, "r1": 0.1, "ball": 0.0, "ease": -1.5, "turn": 2.2, "rise": 0.4, "s0": 0.10, "s1": 0.04})
	e.mist(12, -1.3, {"on": "feet", "c": "ghost", "r0": 0.2, "r1": r, "ball": 0.0, "rise": 1.0, "s0": 0.3, "s1": 0.7, "a": 0.35})
	e.lamp(6.0, 1.6, 0.0, {"on": "feet", "c": "ghost"})

# ---------------------------------------------------------------- for all of them

## One comes into the world: a breath of light where it stands, never a bang.  {at, r, school}
func mob_spawn(e: FxOne) -> void:
	e.k = clampf(e.num("r", 0.5) / 0.5, 0.7, 3.0)
	e.mist(12, 1.1, {"r0": 0.1, "r1": 0.8, "ball": 0.2, "rise": 0.8, "s0": 0.25, "s1": 0.7, "a": 0.32})
	e.swarm(20, 0, 1.2, {"r0": 0.7, "r1": 0.35, "ball": 0.0, "rise": 1.5, "turn": 2.5, "s0": 0.08, "s1": 0.02, "spread": 0.4})
	e.ground(0, 1.2, 1.0, {"a": 0.5})
## It goes: what it was made of rises as light in its own colour.  {at, r, tint}
func mob_die(e: FxOne) -> void:
	e.k = clampf(e.num("r", 0.5) / 0.5, 0.7, 3.2)
	var up := Vector3(0, 0.45, 0)
	e.swarm(32, 0, 1.6, {"at": up, "r0": 0.35, "r1": 0.75, "ball": 0.4, "rise": 1.7, "turn": 1.2, "wob": 0.12, "s0": 0.10, "s1": 0.02, "spread": 0.45})
	e.swarm(6, 8, 1.3, {"at": up, "r0": 0.2, "r1": 0.7, "rise": 1.3, "s0": 0.20, "s1": 0.04, "spread": 0.4})
	e.puff(12, 1.0, "d8d0c0", {"at": Vector3(0, 0.15, 0), "r0": 0.2, "r1": 0.95, "ball": 0.1, "rise": 0.4, "s0": 0.25, "s1": 0.65, "a": 0.38})
	e.flare(0, 0.9, 1.3, 0.6, {"at": up, "a": 0.5})
	e.ground(0, 1.3, 0.9, {"a": 0.5})
	e.lamp(4.0, 1.2, 0.6)

## An elite: a thin golden round under its feet and a few sparks: it is to be known from afar, and never in the way.  {unit, r}
func elite_aura(e: FxOne) -> void: _marked(e, "gold", 4)
func rare_aura(e: FxOne) -> void:
	_marked(e, "steel", 0)
	e.swarm(6, 8, -1.8, {"on": "mid", "r0": 0.6, "r1": 0.95, "rise": 0.5, "s0": 0.20, "s1": 0.04, "c": "arcane"})
func _marked(e: FxOne, c: String, rune: int) -> void:
	e.k = 1.0
	e.hold(0.6)
	var r := clampf(e.num("r", 0.8), 0.7, 3.0)
	e.ground(1, r * 1.25, 0.0, {"on": "feet", "which": rune, "c": c, "a": 0.42, "hot": 0.8, "turn": 0.25})
	e.ground(0, r * 1.5, 0.0, {"on": "feet", "c": c, "a": 0.22})
	e.swarm(6, 1, -2.0, {"on": "feet", "c": c, "r0": r * 0.95, "r1": r, "ball": 0.0, "rise": 1.6, "turn": 0.8, "s0": 0.05, "s1": 0.015})

## It is out of its mind now: red heat over it and out of it.  {unit, r}
func enrage(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.8)
	var r := clampf(e.num("r", 1.0), 0.6, 3.4)
	if e.unit and e.unit.node:
		Fx.coat(e.unit.node, "danger", 0.0, 0.45, 0.02)
		e.at_end(func() -> void: Fx.uncoat(e.unit.node))
	e.flare(1, r * 0.6, r * 2.4, 0.35, {"on": "mid", "near": 0.5, "c": "danger"})
	e.ground(2, r * 3.4, 0.6, {"on": "feet", "c": "danger"})
	e.swarm(32, 1, -0.9, {"on": "feet", "c": "danger", "r0": r * 0.8, "r1": r * 1.2, "ball": 0.0, "rise": 2.4 * r, "s0": 0.07, "s1": 0.02, "stretch": 1.2})
	e.swarm(12, 2, -0.9, {"on": "mid", "c": "danger", "kinds": 2.0, "r0": r * 0.6, "r1": r * 1.1, "rise": 1.2 * r, "s0": 0.24 * r, "s1": 0.08})
	e.ground(0, r * 2.2, 0.0, {"on": "feet", "c": "danger", "a": 0.45})
	e.lamp(4.0 + 3.0 * r, 1.8, 0.0, {"on": "mid", "c": "danger"})

func mob_heal(e: FxOne) -> void:
	e.k = _big(e)
	(e.fx.books[0] as FxPlain).mend(e)
func mob_shield(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.4)
	var r := (e.unit.r * 1.2 + 0.5) if e.unit else 1.1
	var h := (e.unit.tall * 0.62) if e.unit else 1.2
	e.shell("gem", 0, Vector3(r, h, r), 0.0, {"on": "mid", "rim": 2.4, "fine": 1.6, "flow": 0.6, "a": 0.5, "s0": 1.5})
	e.swarm(12, 8, -1.5, {"on": "mid", "r0": r, "r1": r * 1.1, "turn": 0.8, "s0": 0.18, "s1": 0.04})
	e.ground(0, r * 1.6, 0.0, {"on": "feet", "a": 0.4})
	e.lamp(5.0, 1.2, 0.0, {"on": "mid"})
## The troll sits down and his wounds close.  {unit, r}
func regrow(e: FxOne) -> void:
	e.k = clampf(e.num("r", 0.8) / 0.55, 0.8, 2.6)
	e.hold(0.6)
	e.swarm(20, 0, -1.5, {"on": "feet", "c": "nature", "r0": 0.5, "r1": 0.8, "ball": 0.0, "rise": 1.9, "turn": 1.5, "s0": 0.10, "s1": 0.03})
	e.swarm(6, 10, -1.8, {"on": "feet", "c": "nature", "r0": 0.5, "r1": 0.8, "ball": 0.0, "rise": 1.6, "turn": 2.0, "s0": 0.13, "s1": 0.09, "spin": 1.5})
	e.ground(1, 1.3, 0.0, {"on": "feet", "c": "nature", "which": 6, "a": 0.6})
	e.lamp(5.0, 1.2, 0.0, {"on": "mid", "c": "nature"})
## A keg of powder: fire, a black cloud, staves of wood about one's ears. {at, r}
func keg(e: FxOne) -> void:
	var r := e.wide(4.2)
	_breaks(e, r)
	e.flare(3, 0.35 * r, 0.8 * r, 0.7, {"at": Vector3(0, 0.5 * r, 0), "d": 0.05, "near": 0.4})
	e.puff(20, 2.2, "2e2624", {"at": Vector3(0, 0.6, 0), "d": 0.1, "r0": 0.2 * r, "r1": 0.8 * r, "rise": 3.2, "s0": 0.8, "s1": 2.2, "a": 0.6})
	e.bits(20, 11, 1.3, "6e4a2c", {"at": Vector3(0, 0.5, 0), "r0": 0.2, "r1": r * 1.25, "dir": Vector3.UP, "tight": 0.4, "fall": 10.0, "s0": 0.22, "s1": 0.18, "stretch": 0.8, "spin": 7.0})
	e.swarm(48, 1, 0.95, {"at": Vector3(0, 0.6, 0), "r1": r * 1.4, "s0": 0.10, "s1": 0.02, "stretch": 2.0, "fall": 10.0})
