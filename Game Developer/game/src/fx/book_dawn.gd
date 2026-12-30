class_name FxDawn
extends RefCounted
## The little dragon of the Dawn Stair. Owner: Stan.
##   Fx.play("dawnling_breath_fire", {"from": its mouth, "to": unit or place, "t": 0.22})    also _frost, _thunder
##   Fx.play("dawnling_come", {"at", "school"})        it is there. The light behind its wings (dawnling_wings) comes and goes by itself, with it

const SCHOOLS := ["fire", "frost", "thunder"]

# ---------------------------------------------------------------- the little dragon

## Its three breaths have one shape: a small jet from its mouth that opens like a flower where it lands, and a ring as of a smoker who is proud of it. Six metres are far for it.
func _breath(e: FxOne) -> Vector3:
	e.unit = null
	e.at = e.from
	_wings(e)
	var L := maxf(0.3, e.from.distance_to(e.to))
	var d := (e.to - e.from) / L
	e.flare(1, 0.12, 0.42, 0.20, {"near": 0.2, "rays": 7.0})
	e.flare(4, 0.10, 0.46, 0.50, {"at": e._basis.inverse() * d * 0.35 / e.k, "near": 0.1, "a": 0.7, "add": 0.35})
	return e._basis.inverse() * d
## Where it lands: at `to`, seen from `from`, in the effect's own measure.
func _there(e: FxOne) -> Vector3: return e._basis.inverse() * (e.to - e.from) / e.k

func dawnling_breath_fire(e: FxOne) -> void:
	var d := _breath(e)
	var L := e.from.distance_to(e.to) / e.k
	var secs := e.num("t", 0.22)
	e.swarm(48, 2, secs + 0.20, {"r0": 0.1, "r1": L, "dir": d, "tight": 0.94, "ease": 1.0, "kinds": 2.0, "s0": 0.12, "s1": 0.40, "spin": 1.0, "spread": 0.55})
	e.swarm(20, 1, secs + 0.25, {"r0": 0.1, "r1": L * 1.05, "dir": d, "tight": 0.90, "s0": 0.05, "s1": 0.015, "stretch": 1.6, "spread": 0.5, "of": 0})
	e.beam(0, e.from, e.to, 0.05, secs + 0.10, {"w1": 0.30 * e.k, "a": 0.26, "flow": 2.0, "add": 0.35})
	var z := _there(e)
	e.flare(3, 0.16, 0.55, 0.42, {"at": z, "d": secs, "near": 0.4})
	e.swarm(12, 1, 0.6, {"at": z, "d": secs, "r1": 0.8, "s0": 0.05, "s1": 0.012, "stretch": 1.5, "fall": 5.0})
	e.lamp(4.0, 1.4, 0.5, {"at": d * L * 0.5})

func dawnling_breath_frost(e: FxOne) -> void:
	var d := _breath(e)
	var L := e.from.distance_to(e.to) / e.k
	var secs := e.num("t", 0.22)
	e.swarm(32, 7, secs + 0.24, {"r0": 0.1, "r1": L, "dir": d, "tight": 0.93, "ease": 1.0, "s0": 0.12, "s1": 0.26, "spin": 2.0, "spread": 0.55})
	e.swarm(20, 6, secs + 0.16, {"r0": 0.1, "r1": L, "dir": d, "tight": 0.95, "ease": 1.0, "s0": 0.10, "s1": 0.07, "stretch": 1.4, "spread": 0.5})
	e.mist(20, secs + 0.35, {"r0": 0.1, "r1": L * 0.95, "dir": d, "tight": 0.94, "s0": 0.10, "s1": 0.46, "a": 0.45, "spread": 0.5})
	e.beam(0, e.from, e.to, 0.05, secs + 0.12, {"w1": 0.28 * e.k, "a": 0.26, "flow": 1.4, "add": 0.35})
	var z := _there(e)
	e.flare(4, 0.10, 0.55, 0.36, {"at": z, "d": secs, "near": 0.4, "add": 0.35})
	e.swarm(6, 7, 0.9, {"at": z, "d": secs, "r0": 0.05, "r1": 0.55, "s0": 0.26, "s1": 0.10, "spin": 0.8, "fall": 0.6})
	e.lamp(4.0, 1.2, 0.5, {"at": d * L * 0.5})

func dawnling_breath_thunder(e: FxOne) -> void:
	_breath(e)
	var secs := e.num("t", 0.22)
	for i in 3: e.later(0.07 * i, func() -> void: e.bolt(e.from, e.to, 0.022 - 0.004 * i, 0.13, {"wild": 0.10, "rate": 22.0, "forks": 0.35}))
	e.beam(1, e.from, e.to, 0.12 * e.k, secs + 0.10, {"a": 0.45})
	var z := _there(e)
	e.flare(1, 0.12, 0.55, 0.20, {"at": z, "d": 0.05, "near": 0.4, "rays": 7.0})
	e.swarm(6, 15, 0.45, {"at": z, "d": 0.05, "r0": 0.1, "r1": 0.5, "s0": 0.24, "s1": 0.10, "spin": 2.0})
	e.swarm(12, 1, 0.4, {"at": z, "d": 0.05, "r1": 0.9, "s0": 0.045, "s1": 0.012, "stretch": 1.8, "fall": 4.0})
	e.lamp(4.0, 1.8, 0.35, {"at": z * 0.7})

## It shall have them wherever it came from (the spell, a save, the crystal): asked for each time it comes and each time it breathes.
func _wings(e: FxOne) -> void:
	var d := Dawnling.it
	if d == null or e.fx.ones.any(func(q: FxOne) -> bool: return q.id == "dawnling_wings" and q.unit == d and q.over == INF): return
	Fx.play("dawnling_wings", {"unit": d, "school": Dawnling.school})

## Two thin bands of light behind the tips of its wings, in the colour of what she last cast. They live by its way: when it hovers there is nothing. They end with it.
func dawnling_wings(e: FxOne) -> void:
	e.hold(0.5)
	e.each(func(_dt: float) -> void: if Dawnling.it != e.unit or e.o.get("school") != Dawnling.school: e.stop())
	for b: String in ["L", "R"]:
		var tip := func() -> Vector3:
			var u := e.unit
			var p := u.spot("tin1" + b)
			var side := 1.0 if b == "L" else -1.0
			return p if p.distance_to(u.spot("tin1x")) > 0.1 else u.chest() + Vector3(cos(u.yaw), 0.1, -sin(u.yaw)) * 0.42 * side      # no such bone in this figure: about there
		e.trail(1, 0.045, 0.50, {"f": tip, "a": 0.7, "add": 0.35})
		e.trail(1, 0.014, 0.75, {"f": tip, "a": 0.8, "hot": 1.6})

## It is there: a small star that opens.
func dawnling_come(e: FxOne) -> void:
	_wings(e)
	e.flare(1, 0.2, 1.1, 0.35, {"near": 0.3, "rays": 9.0, "turn": 1.0})
	e.flare(4, 0.15, 0.9, 0.45, {"near": 0.2, "a": 0.8, "add": 0.35})
	e.swarm(20, 8, 1.1, {"r0": 0.1, "r1": 1.0, "rise": 0.3, "fall": 0.6, "turn": 1.5, "s0": 0.18, "s1": 0.03, "spin": 1.5, "spread": 0.3})
	e.swarm(12, 1, 0.5, {"r1": 1.3, "s0": 0.05, "s1": 0.015, "stretch": 1.6, "c": "gold"})
	e.lamp(4.0, 1.4, 0.6)
