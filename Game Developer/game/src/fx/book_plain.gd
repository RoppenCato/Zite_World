class_name FxPlain
extends RefCounted
## The recipes that serve every school: what a name not made yet falls back on, and what the books of the mobs are built from. Each reads the school's own shapes (data/fx.json, schools).

func _near(p: Vector3) -> bool: return p.y - Fx.ground(p.x, p.z) < 2.6

## Power that gathers in the hands: it is drawn in, and grows until it is let go. o.t: how long the cast takes.
func cast(e: FxOne) -> void:
	var s := e.style()
	var hand: String = e.row.get("on", "hands" if e.row.get("both", true) else "hand_r")
	e.hold(0.25)
	e.flare(0, 0.75, 0.75, 0.0, {"on": hand, "a": 0.6})
	var core := e.flare(2, 0.24, 0.24, 0.0, {"on": hand, "turn": 1.4})
	var secs := maxf(e.num("t", 1.6), 0.3)
	e.each(func(_dt: float) -> void: FxOne.put(core, "F", Vector4(2, 0.10 + 0.17 * minf(e.t / secs, 1.0), 0.3, 1.4)))
	e.swarm(16, s.mote, -0.55, {"on": hand, "r0": 0.85, "r1": 0.05, "ease": -1.6, "s0": 0.045, "s1": 0.02, "stretch": 1.0 if int(s.mote) == 1 else 0.0, "turn": 2.4, "spin": 2.0})
	e.swarm(6, s.bit, -0.7, {"on": hand, "r0": 0.15, "r1": 0.32, "rise": 0.35, "s0": 0.11, "s1": 0.05, "kinds": s.kinds, "spin": 3.0 if int(s.bit) in [6, 8, 15] else 0.0})
	e.ground(1, 1.15, 0.0, {"on": "feet", "which": s.rune, "a": 0.55, "grow": minf(secs, 1.4), "turn": 0.5})
	e.lamp(6.0, 1.6, 0.0, {"on": hand, "at": Vector3.ZERO})

## A bolt: a head, its tail, what falls off it.
func fly(e: FxOne) -> void:
	var s := e.style()
	e.fly(e.num("speed", 24.0), e.num("high", 0.3), 0.0)
	var b: float = e.num("big", 0.26)
	e.flare(0, b * 3.6, b * 3.6, 0.0, {"a": 0.55, "go": 0.12})
	e.flare(2, b, b, 0.0, {"turn": 3.0, "go": 0.10})
	e.trail(int(e.num("trail", 0 if e.school in ["fire", "shadow", "void"] else 2 if e.school == "thunder" else 1)), b * 1.15, e.num("tail", 0.32))
	e.emit(34.0, s.bit, {"kinds": s.kinds, "life": 0.5, "s0": 0.10, "s1": 0.03, "wild": 0.6, "add": 0.8})
	e.lamp(7.0, 2.0, 0.0, {"at": Vector3.ZERO})

## It strikes.
func burst(e: FxOne) -> void:
	var s := e.style()
	var r: float = e.num("r", 1.0)
	e.flare(1, 0.3 * r, 1.25 * r, 0.20, {"near": 0.3})
	e.flare(0, 1.0 * r, 1.7 * r, 0.32, {"a": 0.8})
	if e.school in ["fire", "shadow", "void", "danger"]: e.flare(3, 0.4 * r, 1.05 * r, 0.45, {"near": 0.2})
	else: e.flare(4, 0.25 * r, 1.05 * r, 0.32, {"near": 0.2})
	e.swarm(20, s.bit, 0.6, {"r1": 1.35 * r, "kinds": s.kinds, "s0": 0.15 * r, "s1": 0.04, "fall": 5.0 if int(s.bit) in [6, 11, 12, 10, 9] else 0.0, "spin": 5.0, "add": 0.3 if int(s.bit) in [6, 11, 10, 9] else 0.8})
	e.swarm(20, 1, 0.45, {"r1": 1.7 * r, "s0": 0.055, "s1": 0.02, "stretch": 1.6, "fall": 5.0})
	if _near(e.at): e.ground(2, 1.8 * r, 0.42, {"a": 0.7})
	e.lamp(8.0, 3.4, 0.32)

## He is wrapped in it. n or a strength o.strong 0..1.
func aura(e: FxOne) -> void:
	var s := e.style()
	e.hold(0.5)
	var m: float = e.num("strong", 0.6)
	e.swarm(20, s.mote, -1.6, {"on": "feet", "r0": 0.55, "r1": 0.62, "rise": 1.9, "ball": 0.0, "turn": 1.8, "s0": 0.06, "s1": 0.03, "wob": 0.1, "a": 0.5 + 0.5 * m})
	e.swarm(6, s.bit, -1.3, {"on": "mid", "r0": 0.45, "r1": 0.6, "rise": 0.5, "s0": 0.11, "s1": 0.05, "kinds": s.kinds, "spin": 1.5, "a": 0.4 + 0.6 * m})
	e.ground(0, 1.3, 0.0, {"on": "feet", "a": 0.4 * m + 0.15})
	e.lamp(4.0, 0.8 * m, 0.0, {"on": "mid", "at": Vector3.ZERO})

## A place that is full of it. o.r, o.t (none: until told).
func area(e: FxOne) -> void:
	var s := e.style()
	var r: float = e.num("r", 4.0)
	var secs: float = e.num("t", 0.0)
	if secs <= 0.0: e.hold(0.6)
	e.ground(1, r, secs, {"which": s.rune, "grow": 0.5, "a": 0.85})
	e.ground(0, r * 1.05, secs, {"a": 0.4})
	e.swarm(32, s.mote, -1.5 if secs <= 0.0 else secs, {"r0": r * 0.2, "r1": r * 0.9, "rise": 1.4, "ball": 0.0, "s0": 0.08, "s1": 0.03, "spread": 0.9, "turn": 0.5})
	e.lamp(r * 2.0, 1.4, secs, {"at": Vector3(0, 1.0, 0)})

## What stays on the ground: a pool. o.r, o.t.
func lie(e: FxOne) -> void:
	var s := e.style()
	var r: float = e.num("r", 2.0)
	var secs: float = e.num("t", 0.0)
	if secs <= 0.0: e.hold(0.8)
	var kind: int = {"fire": 3, "frost": 4, "ice": 4}.get(e.school, 6)
	e.ground(int(e.num("kind", kind)), r, secs, {"grow": 0.5, "a": 0.92, "add": 0.12 if kind == 6 else 0.4})
	if e.school == "fire":
		for i in 5: e.flame(0.6 * sqrt(r), 0.75 * sqrt(r), secs, {"cards": 3, "at": Vector3(sin(i * 2.4), 0, cos(i * 2.4)) * r * 0.55 * sqrt((i + 0.4) / 5.0), "d": i * 0.06, "a": 0.9})
	else: e.swarm(12, s.mote, -1.4, {"r0": r * 0.1, "r1": r * 0.8, "rise": 0.7, "ball": 0.0, "s0": 0.09, "s1": 0.05, "wob": 0.1, "a": 0.8})
	e.ground(0, r * 1.35, secs, {"a": 0.3})
	e.lamp(r * 2.2, 0.9, secs)

## From here to there, as long as it is held. o.from, o.to; Handle.reach lays it anew.
func beam(e: FxOne) -> void:
	e.hold(0.2)
	if e.unit: e.unit = null
	var w: float = e.num("wide", 0.30)
	var kind := int(e.num("kind", 0))
	var a := e.beam(kind, e.from, e.to, w, 0.0, {"flow": e.num("flow", 1.2), "wave": e.num("wave", 0.0), "go": 0.2})
	var b := e.beam(1, e.from, e.to, w * 2.6, 0.0, {"a": 0.35, "go": 0.2})
	var s := e.style()
	var mouth := e.flare(0, w * 3.0, w * 3.0, 0.0, {"free": true, "a": 0.8, "go": 0.2})
	var end_ := e.flare(1, w * 3.2, w * 3.2, 0.0, {"free": true, "turn": 6.0, "go": 0.2})
	e.emit(46.0, int(s.mote), {"f": func() -> Vector3: return e.to, "life": 0.5, "wild": 2.4, "s0": 0.09, "s1": 0.02, "stretch": 1.0, "fall": 4.0})
	e.each(func(_dt: float) -> void:
		if e.to_unit: e.to = e.to_unit.chest()
		e.span(a, e.from, e.to, w, w)
		e.span(b, e.from, e.to, w * 2.6, w * 2.6)
		RenderingServer.instance_set_transform(mouth.r, Transform3D(Basis.from_scale(Vector3.ONE * e.k), e.from))
		RenderingServer.instance_set_transform(end_.r, Transform3D(Basis.from_scale(Vector3.ONE * e.k), e.to)))
	e.lamp(6.0, 2.0, 0.0, {"at": Vector3.ZERO})

## Somebody is made whole: light rises about him.
func mend(e: FxOne) -> void:
	var s := e.style()
	e.shell("tube", 1, Vector3(0.75, 2.4, 0.75), 0.95, {"foot": 0.05, "top": 0.8, "flow": 1.6, "fine": 1.5, "a": 0.6, "on": "feet"})
	e.swarm(20, 0, 1.0, {"on": "feet", "r0": 0.3, "r1": 0.65, "ball": 0.0, "rise": 2.1, "spread": 0.5, "s0": 0.09, "s1": 0.03, "turn": 2.2})
	e.swarm(12, 8, 0.9, {"on": "mid", "r0": 0.3, "r1": 0.8, "rise": 0.7, "spread": 0.7, "s0": 0.16, "s1": 0.05, "spin": 1.0})
	e.ground(1, 1.1, 1.0, {"on": "feet", "which": s.rune, "grow": 0.3, "a": 0.8})
	e.lamp(6.0, 2.0, 0.8, {"on": "mid"})

## The band behind his weapon while he swings. o.t, o.school, o.wide.
func swing(e: FxOne) -> void:
	var secs: float = e.num("t", 0.3)
	e.hold(0.2)
	e.later(secs, e.stop)
	var kind := 3
	e.trail(kind, 0.24, e.num("life", 0.17), {"blade": true, "low": 0.30, "add": 0.35 if e.school == "physical" else 0.6, "a": e.num("a", 0.9)})
	if e.school in ["fire", "frost", "thunder"]:
		e.trail(0 if e.school == "fire" else 1 if e.school == "frost" else 2, 0.20, 0.30, {"on": "weapon"})
		var s := e.style()
		e.emit(60.0, s.bit, {"on": "weapon", "kinds": s.kinds, "life": 0.45, "s0": 0.10, "s1": 0.03, "wild": 0.9})
