class_name FxWorld
extends RefCounted
## Joy and the world: a new level, a thing done, what lies there to be taken, travelling, waking, a mount, chests, herbs, crystals, the gate of Evernight, fires. And what trinkets do about him who wears them.
## A new level, a quest done, something learned, waking after a fall: Fx hears of them by itself (Bus). The rest is called by name.

const STONE := Color("5ff0e0")             ## the light of waystones
const RARITY := ["e8e6df", "5fd35f", "4aa3ff", "b45cff", "ff9a2e"]
var rose := -9.0                           ## when he last stood up from a fall (clock)
var fell: Array[Vector4] = []              ## where the last pieces were thrown to, and when they are there (clock)

## A ribbon that winds up about him.  a: where it begins (radians), turns, high, secs, wide: how far from him
func _winds(e: FxOne, a: float, turns: float, high: float, secs: float, wide: float, w: float, p := {}) -> void:
	var on: String = p.get("on", "feet")
	e.trail(1, w, p.get("life", 0.55), {"secs": secs * 0.8, "f": func() -> Vector3:
		var u := minf(e.t / secs, 1.0)
		var b := a + turns * TAU * (1.0 - (1.0 - u) * (1.0 - u))
		return e.place(on) + Vector3(sin(b) * wide * (1.0 - 0.55 * u), 0.1 + high * u * u * (1.5 - 0.5 * u), cos(b) * wide * (1.0 - 0.55 * u)) * e.k}.merged(p))

# ---------------------------------------------------------------- joy

## A new level: a pillar of light stands on him, petals go up round it and come down again.  {unit}
func level_up(e: FxOne) -> void:
	e.k = 1.0
	e.ground(1, 3.2, 3.2, {"on": "feet", "which": 1, "grow": 0.45, "turn": 0.5, "a": 0.95})
	e.ground(11, 4.6, 2.6, {"on": "feet", "grow": 0.3, "a": 0.8})
	e.ground(0, 4.4, 3.4, {"on": "feet", "a": 0.7})
	for i in 3: e.ground(2, 5.2 + 1.3 * i, 0.9, {"on": "feet", "d": 0.16 * i, "a": 0.95 - 0.22 * i})
	e.shell("tube", 1, Vector3(0.80, 11.0, 0.80), 2.3, {"on": "feet", "s0": 0.35, "s1": 1.0, "foot": 0.01, "top": 0.92, "flow": 1.7, "fine": 2.4, "hot": 1.25, "a": 0.72})
	e.shell("tube", 1, Vector3(1.55, 6.0, 1.55), 2.6, {"on": "feet", "d": 0.08, "s0": 0.45, "s1": 1.0, "foot": 0.02, "top": 0.95, "flow": 1.1, "fine": 3.4, "a": 0.42, "c": "petal"})
	e.flare(1, 0.4, 1.9, 0.38, {"on": "mid", "near": 0.7, "rays": 11.0, "a": 0.9})
	for i in 3: _winds(e, i * TAU / 3.0, 2.2, 4.6 + 0.5 * i, 1.5, 1.7, 0.16, {"c": "petal" if i == 1 else e.school, "life": 0.7})
	# petals: up with the light, out over his head, and slowly down
	e.swarm(48, 9, 2.0, {"on": "feet", "c": "petal", "r0": 0.5, "r1": 1.5, "ball": 0.0, "rise": 4.6, "turn": 5.0, "ease": 1.6, "s0": 0.20, "s1": 0.13, "spin": 5.0, "spread": 0.35, "add": 0.25})
	e.swarm(32, 9, 3.4, {"on": "feet", "at": Vector3(0, 3.6, 0), "d": 0.9, "c": "petal", "r0": 0.4, "r1": 3.2, "ball": 0.15, "rise": 0.8, "fall": 0.9, "turn": 1.4, "wob": 0.35, "s0": 0.18, "s1": 0.13, "spin": 2.6, "spread": 0.35, "add": 0.2})
	e.swarm(48, 1, 1.7, {"on": "feet", "r0": 0.9, "r1": 1.5, "ball": 0.0, "rise": 6.5, "turn": 1.0, "s0": 0.10, "s1": 0.02, "stretch": 1.4, "spread": 0.55})
	e.swarm(32, 8, 2.4, {"on": "feet", "at": Vector3(0, 0.6, 0), "r0": 0.6, "r1": 2.3, "ball": 0.35, "rise": 2.4, "s0": 0.30, "s1": 0.05, "spin": 1.0, "spread": 0.6})
	e.lamp(12.0, 3.4, 2.2, {"on": "mid"})

## A thing well done: a round of gold, a few petals, light that goes up.  {unit}
func quest_done(e: FxOne) -> void:
	e.k = 1.0
	e.ground(1, 2.0, 1.9, {"on": "feet", "which": 6, "grow": 0.35, "turn": 0.5})
	for i in 2: e.ground(2, 3.0 + i, 0.7, {"on": "feet", "d": 0.12 * i, "a": 0.85 - 0.25 * i})
	e.shell("tube", 1, Vector3(1.0, 3.4, 1.0), 1.3, {"on": "feet", "s0": 0.6, "foot": 0.03, "top": 0.95, "flow": 1.5, "fine": 2.0, "a": 0.55})
	for i in 2: _winds(e, i * PI, 1.5, 2.7, 0.95, 1.05, 0.11)
	e.swarm(20, 8, 1.6, {"on": "feet", "at": Vector3(0, 0.3, 0), "r0": 0.5, "r1": 1.2, "ball": 0.2, "rise": 2.2, "s0": 0.26, "s1": 0.05, "spread": 0.5})
	e.swarm(20, 9, 1.9, {"on": "feet", "c": "petal", "r0": 0.4, "r1": 1.4, "ball": 0.1, "rise": 2.5, "fall": 1.0, "turn": 3.0, "s0": 0.16, "s1": 0.10, "spin": 4.0, "spread": 0.3, "add": 0.25})
	e.lamp(8.0, 2.4, 1.2, {"on": "mid"})

## Something new is known: signs go up out of his hands.  {unit, school}
func learned(e: FxOne) -> void:
	e.k = 1.0
	e.ground(1, 1.5, 1.5, {"on": "feet", "which": e.style().rune, "grow": 0.35, "turn": 0.7})
	e.swarm(12, 13, 1.7, {"on": "hands", "r0": 0.3, "r1": 0.95, "ball": 0.1, "rise": 1.5, "turn": 2.4, "s0": 0.24, "s1": 0.16, "spread": 0.45})
	e.swarm(20, 0, 1.3, {"on": "hands", "r0": 0.2, "r1": 0.8, "ball": 0.2, "rise": 1.6, "turn": 2.0, "s0": 0.08, "s1": 0.02, "spread": 0.4})
	e.flare(1, 0.2, 1.0, 0.30, {"on": "hands", "near": 0.3})
	e.lamp(6.0, 2.0, 0.9, {"on": "hands"})

## An epic or legendary thing in his hands.  {unit, colour}
func treasure(e: FxOne) -> void:
	quest_done(e)
	e.beam(2, e.at, e.at + Vector3(0, 9.0, 0), 0.8, 1.7, {"a": 0.8})
	e.flare(1, 0.3, 1.7, 0.4, {"on": "chest", "near": 0.5, "rays": 9.0})
	e.swarm(32, 1, 1.0, {"on": "chest", "r0": 0.3, "r1": 2.4, "s0": 0.09, "s1": 0.02, "stretch": 1.5, "fall": 2.0})

## Its rank, 0 common to 4 legendary, and all of it in that colour. `add` 0.32 in what follows: half light, half paint, or a light is lost at noon on snow and on sand.
func _rank(e: FxOne) -> int:
	var best := clampi(int(e.o.get("rarity", roundi((float(e.o.get("scale", 1.0)) - 1.0) / 0.2))), 0, 4)
	e.dye(Color(e.o.colour) if e.o.has("colour") else Color(RARITY[best]))
	var q: Vector4 = e.pal[1]      # its heart is of its colour too, only lighter: white alone says nothing of its rank
	e.pal = [Vector4(lerpf(q.x, 1.0, 0.34), lerpf(q.y, 1.0, 0.34), lerpf(q.z, 1.0, 0.34), 1.35), q, Vector4(q.x * q.x * 0.42, q.y * q.y * 0.42, q.z * q.z * 0.42, 1.0)]
	e.k = 1.0
	return best

## A piece springs out of a body and the eye must find it at once, at noon too: it shines itself, in a ball of its colour, before a broad arc that stays in the air behind it. Just before the top all is drawn in, and at the top, at half its time,
## it opens (Melvin's sounds open there too). The legendary's arc stands whole until it lands and burns away from where it began. Common: hardly anything.
## {from, to, t: seconds in the air, high: metres, rarity, colour, node: the piece}; whoever throws it calls handle.move(place) each frame; without `node` it finds the way by itself.
func drop_fly(e: FxOne) -> void:
	var best := _rank(e)
	var secs := e.num("t", 0.8)
	var s := 0.55 + 0.25 * best
	if e.o.get("to") is Vector3:
		if fell.size() > 40: fell.pop_front()
		fell.append(Vector4(e.o.to.x, e.o.to.y, e.o.to.z, e.fx.clock + secs))
	e.unit = null
	e.at = e.from
	e.hold(0.3)
	# out of the body
	e.flare(1, 0.2 * s, 1.35 * s, 0.24 + 0.05 * best, {"fix": true, "near": 0.4, "rays": 7.0 + best, "turn": 0.6})
	e.swarm([6, 20, 32, 48, 72][best], 1, 0.55 + 0.12 * best, {"fix": true, "r0": 0.1, "r1": 0.8 + 0.45 * best, "dir": Vector3.UP, "tight": 0.45, "fall": 7.0, "s0": 0.06 + 0.012 * best, "s1": 0.02, "stretch": 1.8, "add": 0.5})
	if best >= 1: e.ground(2, 1.1 + 0.8 * best, 0.45 + 0.06 * best, {"fix": true, "at": Vector3(0, Fx.ground(e.from.x, e.from.z) - e.from.y, 0), "add": 0.32})
	if best >= 3: e.beam(2, e.from, e.from + Vector3(0, 3.5 * best - 5.0, 0), 0.30 * best, 0.9, {"a": 0.8, "add": 0.32})
	# what goes with it
	if best == 0:
		e.trail(1, 0.05, 0.22, {"add": 0.4, "a": 0.7})
		e.later(secs * 0.5, func() -> void: e.swarm(6, 8, 0.4, {"fix": true, "r0": 0.05, "r1": 0.25, "s0": 0.26, "s1": 0.04, "spin": 1.0, "add": 0.4}))
	else:
		if e.o.get("node") is Node3D: Fx.coat(e.o.node, ["steel", "nature", "frost", "shadow", "gold"][best], secs, 0.55 + 0.08 * best, 0.0)
		var r := 0.42 + 0.13 * best
		e.flare(2, r, r, 0.0, {"near": -0.55, "low": true, "turn": 1.2, "a": 0.9, "add": 0.22})      # behind the piece: one sees it dark or light before its colour
		e.flare(0, r * 2.1, r * 2.1, 0.0, {"near": -0.6, "low": true, "a": 0.9, "add": 0.35})
		e.flare(1, r * 1.9, r * 1.9, 0.0, {"near": -0.5, "low": true, "rays": 5.0 + best, "turn": 2.4, "a": 0.8, "add": 0.4})
		var way: float = e.from.distance_to(e.o.get("to", e.from)) + 2.2 * e.num("high", 1.4 + 0.7 * best)
		e.trail(5, [0.0, 0.17, 0.26, 0.36, 0.50][best], [0.0, 0.75, 1.0, 1.25, secs * 1.55][best], {"gap": maxf(0.06, way / 27.0), "add": 0.22, "a": 0.95})
		e.trail(1, 0.05 + 0.05 * best, 0.30 + 0.06 * best, {"add": 0.5})
		e.emit(26.0 + 22.0 * best, 1, {"life": 0.6 + 0.12 * best, "s0": 0.045 + 0.012 * best, "s1": 0.015, "wide": 0.10 + 0.05 * best, "wild": 0.7 + 0.15 * best, "fall": 6.0, "stretch": 1.6, "add": 0.45})
		e.emit(10.0 + 9.0 * best, 8, {"life": 0.7 + 0.16 * best, "s0": 0.14 + 0.035 * best, "s1": 0.02, "wide": 0.15 + 0.06 * best, "wild": 0.4, "fall": 1.0, "add": 0.5})
		e.lamp(3.5 + 1.2 * best, 1.1 + 0.7 * best, 0.0, {"at": Vector3.ZERO})
		if best >= 3: e.later(secs * 0.5 - 0.26, func() -> void: e.swarm(32, 1, 0.26, {"r0": 0.7 + 0.4 * best, "r1": 0.1, "ease": -2.0, "s0": 0.05, "s1": 0.09, "stretch": 1.5, "add": 0.45}))
		e.later(secs * 0.5, _opens.bind(e, best))
	if not e.o.has("node") and e.o.has("to"):
		var high := e.num("high", 1.4 + 0.7 * best)
		e.each(func(_dt: float) -> void:
			var u := minf(e.t / secs, 1.0)
			e.move(e.from.lerp(e.to, u) + Vector3(0, high * 4.0 * u * (1.0 - u), 0)))

## The top of the arc: it opens. A star of rays, a ring, sparks that rain out of it; for the legendary a blossom of gold and stars that sink to the ground.
func _opens(e: FxOne, best: int) -> void:
	var s: float = [0.0, 1.2, 1.9, 2.8, 4.6][best]
	var secs := 0.34 + 0.11 * best
	e.flare(3, s * 0.12, s * 0.42, secs * 0.9, {"fix": true, "near": -0.4, "low": true, "add": 0.15})      # painted: this is what one sees before a pale sky
	e.flare(1, s * 0.55, s, secs, {"fix": true, "near": 0.3, "rays": 7.0 + 2.0 * best, "turn": 0.35, "add": 0.35})
	e.flare(0, s * 0.5, s * 0.9, secs, {"fix": true, "near": -0.5, "low": true, "a": 0.7, "add": 0.4})
	if best >= 2: e.flare(4, s * 0.45, s * 0.95, secs * 0.8, {"fix": true, "a": 0.6, "add": 0.22})      # outside the star, or the two are a wheel
	e.swarm(6, 8, secs + 0.1, {"fix": true, "r0": 0.02, "r1": s * 0.14, "s0": 0.35 + 0.22 * best, "s1": 0.05, "spin": 0.7, "add": 0.35})
	e.swarm([0, 20, 32, 48, 110][best], 1, 0.7 + 0.14 * best, {"fix": true, "r0": 0.1, "r1": s * 0.62, "fall": 5.0, "s0": 0.05 + 0.012 * best, "s1": 0.015, "stretch": 2.0, "add": 0.4})
	e.lamp(5.0 + 2.5 * best, 1.5 + 1.0 * best, secs, {"at": Vector3.ZERO})
	if best >= 4:
		e.swarm(32, 8, 1.7, {"fix": true, "r0": 0.3, "r1": 3.0, "fall": 2.2, "s0": 0.42, "s1": 0.08, "spin": 1.4, "add": 0.35, "c": "gold"})
		e.flare(4, 0.3, 4.6, 0.75, {"fix": true, "a": 0.7, "add": 0.22, "c": "gold"})

## Has a piece just come down here? If not it has lain there: a save was loaded, or he comes back to it.
func _new(e: FxOne) -> bool:
	for q in fell: if absf(e.fx.clock - q.w) < 1.5 and Vector3(q.x, q.y, q.z).distance_to(e.at) < 1.0: return true
	return false

## What lies there for him, in the colour of its rarity, from its first touch of the ground until it is taken. Common: a glint. Uncommon: a soft light. Rare: rays that turn, sparks that rise. Epic: a pillar one sees over the hill, signs on the ground.
## Legendary: gold and orange; for two seconds the ground is lit ten metres round and stars come down into it, then the tallest pillar of all stays.  {at, r, rarity 0 to 4 (or scale: 1 + .2 for each step), colour, old: true: it has lain there before and only stands; left out: it is new if a drop_fly has just come down there}
func loot_glow(e: FxOne) -> void:
	var best := _rank(e)
	var old: bool = e.o.get("old", not _new(e))
	e.hold(0.7)
	var r := clampf(e.num("r", 0.5), 0.45, 1.6)
	var up := Vector3.UP
	if best == 0:
		e.ground(0, r + 0.55, 0.0, {"a": 0.55, "paint": "6a7cae"})      # a shade under it: white on snow is nothing
		e.ground(0, r + 0.25, 0.0, {"a": 0.35, "add": 0.32, "over": true})
		e.swarm(6, 8, -2.6, {"at": up * 0.30, "r0": r * 0.2, "r1": r * 0.6, "s0": 0.38, "s1": 0.06, "spin": 0.8, "add": 0.45})
		return
	e.ground(0, r + [0.0, 1.1, 1.4, 1.9, 2.6][best], 0.0, {"a": [0.0, 0.85, 0.75, 0.65, 0.85][best], "add": 0.32})
	e.lamp([0.0, 4.0, 5.0, 6.5, 9.0][best], [0.0, 1.1, 1.5, 2.0, 2.8][best], 0.0, {"at": up * 0.8})
	e.swarm(12, 8, -1.9, {"at": up * 0.15, "r0": r * 0.3, "r1": r * 0.95, "ball": 0.1, "rise": 0.7 + 0.3 * best, "s0": 0.18 + 0.02 * best, "s1": 0.03, "spin": 1.0})
	match best:
		1:
			e.shell("tube", 1, Vector3(0.46, 2.6, 0.46), 0.0, {"foot": 0.02, "top": 0.98, "flow": 0.5, "fine": 1.6, "a": 0.8, "add": 0.32})
			e.flare(0, 1.25, 1.25, 0.0, {"at": up * 0.45, "a": 0.85, "add": 0.32})
			e.swarm(12, 0, -2.4, {"r0": 0.55, "r1": 0.35, "ball": 0.0, "rise": 1.7, "turn": 1.2, "s0": 0.08, "s1": 0.03, "add": 0.5})
		2:
			e.flare(1, 2.0, 2.0, 0.0, {"at": up * 0.5, "turn": 0.45, "rays": 9.0, "a": 0.75, "add": 0.32, "low": true})
			e.ground(0, r + 1.5, 0.0, {"a": 0.6, "paint": "1f52d6"})
			e.ground(11, r + 1.7, 0.0, {"turn": 0.5, "a": 1.0, "add": 0.2, "paint": "2f7bff", "hot": 1.4})
			e.beam(2, e.at, e.at + up * 5.2, 0.36, 0.0, {"a": 1.0, "add": 0.25, "go": 0.5})
			e.swarm(20, 1, -1.7, {"r0": r * 0.8, "r1": r * 0.4, "ball": 0.0, "rise": 3.2, "turn": 1.0, "s0": 0.075, "s1": 0.02, "stretch": 1.5, "add": 0.5})
			e.swarm(12, 0, -2.2, {"r0": r * 0.9, "r1": r * 0.5, "ball": 0.0, "rise": 2.0, "turn": 3.0, "s0": 0.08, "s1": 0.02})
		3:
			_pillar(e, 19.0, 0.46, 0.44)
			e.ground(1, r + 1.7, 0.0, {"which": 6, "a": 1.0, "turn": 0.35, "add": 0.32, "hot": 1.6})
			e.ground(1, r + 0.65, 0.0, {"which": 3, "a": 0.9, "turn": -0.6, "add": 0.32})
			e.swarm(12, 13, -2.8, {"r0": 0.9, "r1": 0.7, "ball": 0.0, "rise": 4.0, "turn": 2.4, "s0": 0.22, "s1": 0.12, "add": 0.5})
			e.swarm(20, 1, -2.0, {"r0": r * 0.9, "r1": r * 0.5, "ball": 0.0, "rise": 6.0, "turn": 1.2, "s0": 0.08, "s1": 0.02, "stretch": 1.4})
			_circles(e, r * 0.9, 2)
		4:
			_pillar(e, 34.0, 0.62, 0.62)
			e.beam(1, e.at, e.at + up * 24.0, 1.7, 0.0, {"a": 0.30, "go": 0.5, "c": "gold"})
			e.flare(1, 1.9, 1.9, 0.0, {"at": up * 0.6, "turn": 0.35, "rays": 13.0, "a": 0.6, "add": 0.32, "low": true, "c": "gold"})
			e.ground(1, r + 2.3, 0.0, {"which": 1, "a": 1.0, "turn": 0.35, "add": 0.32, "paint": "e25a08"})
			e.ground(1, r + 1.0, 0.0, {"which": 6, "a": 0.9, "turn": -0.5, "add": 0.32, "paint": "c84404"})
			e.ground(11, r + 3.2, 0.0, {"turn": 0.3, "a": 0.9, "add": 0.32})
			e.swarm(32, 1, -2.6, {"r0": r * 0.9, "r1": r * 0.5, "ball": 0.0, "rise": 10.0, "turn": 1.2, "s0": 0.10, "s1": 0.02, "stretch": 1.3, "c": "gold"})
			e.swarm(12, 9, -3.0, {"at": up * 0.2, "c": "gold", "r0": r * 0.4, "r1": r + 0.8, "ball": 0.1, "rise": 2.6, "turn": 2.0, "wob": 0.2, "s0": 0.15, "s1": 0.08, "spin": 3.0})
			_circles(e, r * 1.1, 3)
			if not old: _stars_come(e)
	if best < 4 and not old:      # it touches the ground
		e.ground(2, 1.0 + 0.9 * best, 0.5 + 0.08 * best, {"add": 0.32})
		e.swarm(12 * best, 1, 0.5 + 0.1 * best, {"at": up * 0.1, "r1": 0.6 + 0.4 * best, "dir": up, "tight": 0.4, "fall": 8.0, "s0": 0.07, "s1": 0.02, "stretch": 1.6})
		if best == 3: e.flare(4, 0.4, 2.2, 0.5, {"at": up * 0.5, "a": 0.7, "add": 0.32})

## A pillar that is seen from far off: a hard heart and a body of light.
func _pillar(e: FxOne, high: float, thick: float, wide: float) -> void:
	e.beam(2, e.at, e.at + Vector3(0, high, 0), thick, 0.0, {"a": 1.0, "add": 0.32, "go": 0.5})
	e.shell("tube", 1, Vector3(wide, high * 0.30, wide), 0.0, {"foot": 0.02, "top": 0.95, "flow": 0.9, "fine": 2.2, "a": 0.5, "add": 0.32, "go": 0.5})
## Ribbons that go round it.
func _circles(e: FxOne, r: float, n: int) -> void:
	for i in n: e.trail(1, 0.09, 0.9, {"add": 0.4, "f": func() -> Vector3:
		var a := e.t * 3.0 + TAU * i / n
		return e.at + Vector3(sin(a) * r, 0.9 + 0.7 * sin(e.t * 1.3 + TAU * i / n), cos(a) * r)})
## Two seconds that nobody forgets: rounds of light run out ten metres, the ground is gold, stars come down into it from all round. Nothing is laid over the picture, and the eye stands still.
func _stars_come(e: FxOne) -> void:
	var up := Vector3.UP
	e.ground(0, 13.0, 2.5, {"a": 1.0, "add": 0.32})
	e.ground(11, 10.0, 2.5, {"turn": 0.25, "a": 1.0, "add": 0.32, "c": "gold"})
	e.ground(1, 6.0, 2.4, {"which": 1, "grow": 0.55, "turn": 0.5, "a": 0.95, "add": 0.32, "c": "gold"})
	for i in 4: e.ground(2, 10.0, 1.25, {"d": 0.30 * i, "a": 1.0 - 0.12 * i, "add": 0.32, "c": "gold" if i % 2 == 0 else e.school})
	for i in 11:      # the stars: each from a place of its own on a ring, and where it lands it bursts
		var a := i * 2.39996
		var d := 0.10 + 0.115 * i
		var far := 3.4 + 2.6 * fposmod(i * 0.618, 1.0)
		var to := e.at + Vector3(sin(a), 0, cos(a)) * (0.5 + 0.9 * fposmod(i * 0.377, 1.0))
		var from := e.at + Vector3(sin(a) * far, 11.0 + 4.0 * fposmod(i * 0.71, 1.0), cos(a) * far)
		var star := e.flare(1, 0.62, 0.62, 0.52, {"d": d, "free": true, "rays": 5.0, "turn": 3.0, "c": "gold"})
		var tail := e.beam(5, from, to, 0.26, 0.52, {"d": d, "c": "gold", "add": 0.4, "w1": 0.26})
		e.each(func(_dt: float) -> void:
			if e.t < d - 0.1 or e.t > d + 0.6: return
			var u := clampf((e.t - d) / 0.40, 0.0, 1.0)
			var p := from.lerp(to, u * u)
			RenderingServer.instance_set_transform(star.r, Transform3D(Basis.IDENTITY, p))
			e.span(tail, from.lerp(to, maxf(0.0, u * u - 0.34)), p, 0.02, 0.26))
		e.swarm(12, 1, 0.6, {"at": to - e.at + up * 0.1, "d": d + 0.40, "r1": 1.1, "dir": up, "tight": 0.35, "fall": 7.0, "s0": 0.09, "s1": 0.02, "stretch": 1.6, "c": "gold"})
	e.flare(1, 0.6, 3.0, 1.7, {"at": up * 0.8, "d": 0.05, "turn": 0.4, "rays": 13.0, "a": 0.8, "low": true, "c": "gold"})
	e.beam(2, e.at, e.at + up * 38.0, 1.5, 2.3, {"a": 0.95, "add": 0.32, "c": "gold"})
	e.swarm(48, 8, 2.2, {"at": up * 0.3, "r0": 0.4, "r1": 4.5, "ball": 0.25, "rise": 3.0, "s0": 0.34, "s1": 0.05, "spin": 1.0, "spread": 0.5, "c": "gold"})
	e.lamp(16.0, 6.5, 2.4, {"at": up * 2.0})

## He takes it: its light goes out where it lay and is drawn together into the piece, which flies to him; half a second later it is his.  {at, rarity, colour}
func drop_taken(e: FxOne) -> void:
	var best := _rank(e)
	var s := 0.7 + 0.18 * best
	e.flare(4, 1.2 * s, 0.12, 0.30, {"a": 0.8, "add": 0.32})
	e.swarm([12, 20, 32, 32, 48][best], 1, 0.36, {"r0": 1.3 * s, "r1": 0.05, "ease": -1.8, "turn": 2.2, "s0": 0.07, "s1": 0.02, "stretch": 1.4})
	e.flare(1, 0.15, 1.0 * s, 0.26, {"d": 0.10, "near": 0.3, "rays": 7.0})
	e.swarm(12, 8, 0.8, {"d": 0.08, "r0": 0.15, "r1": 0.8 * s, "rise": 0.9, "s0": 0.18 + 0.03 * best, "s1": 0.03, "spin": 1.5, "spread": 0.25})
	if best >= 2: e.ground(2, 1.2 + 0.8 * best, 0.5, {"at": e.foot(), "add": 0.32})
	e.lamp(3.0 + best, 1.2 + 0.5 * best, 0.45)
	e.later(0.5, func() -> void: if Combat.hero: Fx.play("drop_his", {"unit": Combat.hero, "rarity": best, "colour": e.o.get("colour", Color(RARITY[best]))}))
## ... and it has come to him.  {unit, rarity, colour}
func drop_his(e: FxOne) -> void:
	var best := _rank(e)
	var s := 0.55 + 0.12 * best
	e.flare(0, 0.5 * s, 1.1 * s, 0.35, {"on": "chest", "a": 0.7, "add": 0.4})
	e.swarm(12, 8, 0.7, {"on": "chest", "r0": 0.2, "r1": 0.95 * s, "rise": 0.5, "s0": 0.16 + 0.02 * best, "s1": 0.03, "spin": 1.5})
	if best >= 1: _winds(e, 0.0, 1.0, 1.7, 0.55, 0.75, 0.05 + 0.015 * best, {"life": 0.35})

# ---------------------------------------------------------------- travelling and waking

## A waystone comes to know him: rounds of light go out from it, signs climb up it.  {at: its foot}
func waystone_touch(e: FxOne) -> void:
	e.dye(STONE)
	e.k = 1.0
	e.ground(1, 3.4, 2.8, {"which": 0, "grow": 0.6, "turn": 0.45})
	for i in 4: e.ground(2, 5.5 + i, 1.0, {"d": 0.24 * i, "a": 0.9 - 0.17 * i})
	e.beam(2, e.at, e.at + Vector3(0, 22, 0), 1.2, 2.6, {"d": 0.1, "a": 0.9})
	e.shell("tube", 1, Vector3(1.5, 5.0, 1.5), 2.2, {"s0": 0.5, "foot": 0.02, "top": 0.95, "flow": 1.6, "fine": 2.6, "a": 0.5})
	e.swarm(20, 13, 2.4, {"r0": 1.1, "r1": 1.4, "ball": 0.0, "rise": 4.4, "turn": 3.2, "s0": 0.36, "s1": 0.22, "spread": 0.55})
	e.swarm(48, 0, 2.2, {"r0": 1.0, "r1": 2.2, "ball": 0.05, "rise": 4.0, "turn": 2.2, "s0": 0.10, "s1": 0.02, "spread": 0.55})
	e.swarm(20, 8, 2.0, {"at": Vector3(0, 1.4, 0), "r0": 0.7, "r1": 2.4, "rise": 1.0, "s0": 0.32, "s1": 0.05, "spread": 0.55})
	e.lamp(12.0, 2.8, 2.0, {"at": Vector3(0, 2.2, 0)})

## He goes: he is wound into light and drawn up. The picture goes dark after six tenths of a second.  {at, unit}
func waystone_go(e: FxOne) -> void:
	e.dye(STONE)
	e.k = 1.0
	e._held = true      # it stays where he was
	e.ground(1, 2.4, 1.5, {"which": 0, "grow": 0.25, "turn": 1.2})
	e.ground(2, 3.6, 0.6, {"a": 0.9})
	e.shell("tube", 1, Vector3(1.05, 7.0, 1.05), 1.3, {"s0": 1.2, "s1": 0.35, "foot": 0.01, "top": 0.95, "flow": 2.6, "fine": 2.6, "a": 0.75})
	e.beam(2, e.at, e.at + Vector3(0, 26, 0), 0.9, 1.0, {"d": 0.35, "a": 0.9})
	for i in 3: _winds(e, i * TAU / 3.0, 2.4, 6.0, 0.95, 1.5, 0.14)
	e.swarm(48, 1, 1.0, {"r0": 1.6, "r1": 0.3, "ball": 0.0, "rise": 6.5, "turn": 3.4, "ease": -1.2, "s0": 0.11, "s1": 0.03, "stretch": 1.3, "spread": 0.4})
	e.swarm(12, 13, 1.1, {"r0": 0.9, "r1": 1.1, "ball": 0.0, "rise": 3.2, "turn": 3.0, "s0": 0.26, "s1": 0.14, "spread": 0.3})
	e.lamp(9.0, 2.8, 1.0, {"at": Vector3(0, 1.4, 0)})
## And comes: light sets him down.  {at, unit}. After a fall it is the waking.
func waystone_come(e: FxOne) -> void:
	if e.fx.clock - rose < 0.6: return waking(e)
	e.dye(STONE)
	e.k = 1.0
	e.beam(2, e.at, e.at + Vector3(0, 26, 0), 1.0, 1.1, {"a": 0.9})
	e.shell("tube", 1, Vector3(1.1, 6.0, 1.1), 1.4, {"on": "feet", "s0": 0.35, "s1": 1.15, "foot": 0.01, "top": 0.95, "flow": -2.2, "fine": 2.6, "a": 0.7})
	e.ground(1, 2.6, 2.2, {"on": "feet", "which": 0, "grow": 0.3, "turn": -0.8})
	for i in 3: e.ground(2, 4.0 + i, 0.8, {"on": "feet", "d": 0.12 + 0.13 * i, "a": 0.9 - 0.2 * i})
	e.swarm(48, 0, 1.6, {"on": "feet", "at": Vector3(0, 3.8, 0), "r0": 0.4, "r1": 1.9, "ball": 0.1, "fall": 2.2, "turn": 2.6, "s0": 0.10, "s1": 0.03, "spread": 0.4})
	e.swarm(20, 8, 1.7, {"on": "mid", "r0": 0.4, "r1": 1.7, "rise": 0.5, "s0": 0.27, "s1": 0.05, "spread": 0.45})
	e.lamp(9.0, 2.6, 1.3, {"on": "mid"})
## He wakes after a fall: a warm light opens over him like a flower, feathers of it come down.  {unit}
func waking(e: FxOne) -> void:
	e.dye(Color("ffd98a"))
	e.k = 1.0
	e.ground(1, 2.6, 3.0, {"on": "feet", "which": 5, "grow": 0.8, "turn": 0.25})
	e.ground(0, 3.8, 3.2, {"on": "feet", "a": 0.75})
	e.ground(2, 5.0, 1.3, {"on": "feet", "a": 0.7})
	e.shell("horn", 1, Vector3(1.9, 6.5, 1.9), 2.6, {"on": "feet", "s0": 0.5, "s1": 1.1, "foot": 0.01, "top": 0.95, "flow": -0.8, "fine": 2.0, "a": 0.6})
	e.swarm(20, 14, 3.0, {"on": "feet", "at": Vector3(0, 4.4, 0), "r0": 0.3, "r1": 1.7, "ball": 0.1, "fall": 0.85, "turn": 1.6, "wob": 0.3, "s0": 0.34, "s1": 0.24, "spin": 1.2, "spread": 0.45, "c": "light", "add": 0.4})
	e.swarm(32, 0, 2.6, {"on": "feet", "r0": 0.5, "r1": 1.6, "ball": 0.05, "rise": 3.0, "turn": 1.4, "s0": 0.10, "s1": 0.02, "spread": 0.6})
	e.swarm(20, 9, 2.8, {"on": "feet", "at": Vector3(0, 0.2, 0), "c": "petal", "r0": 0.4, "r1": 2.0, "ball": 0.0, "rise": 1.3, "turn": 2.0, "s0": 0.15, "s1": 0.10, "spin": 3.0, "spread": 0.5, "add": 0.25})
	e.lamp(10.0, 2.6, 2.4, {"on": "mid", "at": Vector3(0, 1.0, 0)})

## The charm that brings him home, while he holds it.  {unit, t}
func homeward_cast(e: FxOne) -> void:
	e.dye(STONE)
	var secs := e.num("t", 5.0)
	e.k = 1.0
	e.hold(0.4)
	e.ground(1, 1.9, 0.0, {"on": "feet", "which": 0, "grow": secs * 0.8, "turn": 0.6})
	e.ground(0, 2.4, 0.0, {"on": "feet", "a": 0.5})
	e.flare(0, 0.6, 0.6, 0.0, {"on": "hand_r"})
	e.flare(1, 0.45, 0.45, 0.0, {"on": "hand_r", "turn": 1.2, "rays": 6.0})
	e.swarm(20, 0, -1.9, {"on": "feet", "r0": 1.3, "r1": 0.7, "ball": 0.0, "rise": 2.6, "turn": 2.6, "s0": 0.09, "s1": 0.02})
	e.swarm(6, 13, -2.4, {"on": "feet", "r0": 1.1, "r1": 1.0, "ball": 0.0, "rise": 2.2, "turn": 2.0, "s0": 0.24, "s1": 0.12})
	for i in 2: e.trail(1, 0.09, 0.8, {"f": func() -> Vector3:
		var a := e.t * 2.6 + PI * i
		var u := minf(e.t / secs, 1.0)
		return e.place("feet") + Vector3(sin(a) * 1.15, 0.2 + 1.9 * u + 0.25 * sin(e.t * 1.9 + i * 2.0), cos(a) * 1.15)})
	e.lamp(6.0, 1.4, 0.0, {"on": "hand_r", "at": Vector3.ZERO})

## He whistles for his mount.  {unit, t}
func mount_cast(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.3)
	if e.unit and str(e.unit.cast.get("icon", "")) == "mount_starwyrm": FxRide._star(e)
	e.ground(1, 2.2, 0.0, {"on": "feet", "which": 6, "grow": maxf(0.8, e.num("t", 1.5) * 0.9), "turn": 0.6, "a": 0.8})
	e.swarm(20, 8, -1.5, {"on": "feet", "r0": 2.1, "r1": 1.7, "ball": 0.0, "rise": 1.2, "turn": 2.0, "s0": 0.18, "s1": 0.03})
	for i in 2: e.trail(1, 0.12, 0.6, {"f": func() -> Vector3:
		var a := e.t * 4.4 + PI * i
		return e.place("feet") + Vector3(sin(a) * 1.8, 0.35 + 0.2 * sin(e.t * 3.0 + i), cos(a) * 1.8)})
	e.lamp(5.0, 1.0, 0.0, {"on": "mid"})
## It stands there under him: out of a whirl of light in its own colour.  {at, unit, tint}
func mount_up(e: FxOne) -> void:
	e.k = 1.0
	e.ground(1, 3.0, 1.7, {"on": "feet", "which": 6, "grow": 0.2, "turn": 0.9})
	for i in 2: e.ground(2, 4.4 + i, 0.6, {"on": "feet", "d": 0.1 * i, "a": 0.9 - 0.25 * i})
	e.shell("horn", 3, Vector3(2.1, 2.7, 2.1), 0.75, {"on": "feet", "s0": 0.6, "s1": 1.15, "top": 0.75, "flow": 2.2, "fine": 2.4, "a": 0.7})
	e.flare(1, 0.5, 2.1, 0.30, {"on": "mid", "near": 0.9, "a": 0.8})
	e.swarm(32, 8, 1.4, {"on": "mid", "r0": 0.7, "r1": 2.5, "ball": 0.6, "rise": 0.9, "s0": 0.30, "s1": 0.05, "spread": 0.3})
	e.swarm(32, 0, 1.3, {"on": "feet", "r0": 1.8, "r1": 1.0, "ball": 0.0, "rise": 3.0, "turn": 4.0, "s0": 0.11, "s1": 0.02, "spread": 0.35})
	e.puff(20, 1.0, "d8ccb4", {"on": "feet", "r0": 0.7, "r1": 2.3, "ball": 0.05, "rise": 0.5, "s0": 0.3, "s1": 0.9, "a": 0.45})
	e.lamp(8.0, 2.4, 0.8, {"on": "mid"})

# ---------------------------------------------------------------- found

## The lid goes up and light pours out.  {at}
func chest_open(e: FxOne) -> void:
	e.k = 1.0
	var up := Vector3(0, 0.45, 0)
	e.shell("horn", 1, Vector3(1.1, 2.8, 1.1), 1.8, {"at": up, "s0": 0.35, "s1": 1.0, "foot": 0.01, "top": 0.95, "flow": 1.4, "fine": 2.2, "a": 0.8})
	e.flare(1, 0.3, 1.3, 0.35, {"at": up, "near": 0.4, "rays": 9.0})
	e.flare(0, 1.3, 1.6, 1.6, {"at": up, "a": 0.7})
	e.swarm(32, 8, 1.5, {"at": up, "r0": 0.15, "r1": 1.2, "dir": Vector3.UP, "tight": 0.6, "rise": 1.1, "fall": 1.6, "s0": 0.25, "s1": 0.05, "spread": 0.45})
	e.bits(20, 0, 0.95, "ffce5a", {"at": up, "r1": 1.7, "dir": Vector3.UP, "tight": 0.62, "fall": 9.0, "s0": 0.09, "s1": 0.07, "add": 0.5, "hot": 1.2, "spread": 0.3})
	e.puff(12, 1.2, "cbb48c", {"at": Vector3(0, 0.1, 0), "r0": 0.4, "r1": 1.4, "ball": 0.05, "rise": 0.4, "s0": 0.2, "s1": 0.6, "a": 0.4})
	e.ground(11, 2.2, 1.7, {"grow": 0.25, "a": 0.8})
	e.lamp(7.0, 2.6, 1.3, {"at": Vector3(0, 0.9, 0)})

## A herb does him good: leaves and light go up round him.  {at, unit}
func herb_heal(e: FxOne) -> void:
	e.k = 1.0
	e.ground(1, 1.3, 1.6, {"on": "feet", "which": 6, "grow": 0.35, "turn": 0.6})
	for i in 2: _winds(e, i * PI, 1.4, 2.3, 1.0, 0.85, 0.10, {"c": "gold" if i else "nature"})
	e.swarm(20, 10, 1.5, {"on": "feet", "r0": 0.4, "r1": 0.8, "ball": 0.0, "rise": 2.4, "turn": 4.0, "s0": 0.15, "s1": 0.09, "spin": 3.0, "spread": 0.35, "add": 0.3})
	e.swarm(20, 8, 1.4, {"on": "feet", "at": Vector3(0, 0.3, 0), "r0": 0.4, "r1": 0.9, "ball": 0.1, "rise": 2.0, "s0": 0.19, "s1": 0.04, "spread": 0.5, "c": "gold"})
	e.lamp(5.0, 1.6, 0.9, {"on": "mid"})
## Somebody is healed, whatever by.  {unit}
func healed(e: FxOne) -> void: e.also("mend", {"school": "nature"})

# ---------------------------------------------------------------- what stands in the land, until told (Chuck, Keith)

## A crystal hums: its light comes and goes, motes climb out of the ground round it.  {at, r, colour}
func crystal_hum(e: FxOne) -> void:
	e.k = 1.0
	e.hold(1.0)
	var r := e.num("r", 1.5)
	var halo := e.flare(0, r * 1.6, r * 1.6, 0.0, {"at": Vector3(0, r * 0.9, 0), "a": 0.45})
	e.ground(0, r * 1.9, 0.0, {"a": 0.45})
	e.swarm(12, 0, -3.2, {"r0": r * 0.9, "r1": r * 0.7, "ball": 0.0, "rise": r * 1.9, "turn": 1.2, "wob": 0.12, "s0": 0.08, "s1": 0.02})
	e.swarm(6, 8, -2.6, {"at": Vector3(0, r * 0.8, 0), "r0": r * 0.4, "r1": r * 0.9, "s0": 0.24, "s1": 0.03, "spin": 0.6})
	var u := {"n": 1.0 + randf() * 2.0}
	e.each(func(dt: float) -> void:
		FxOne.put(halo, "F", Vector4(0, r * (1.5 + 0.22 * sin(e.t * 1.7)), 1.0, 0.0))
		u.n -= dt
		if u.n > 0.0 or e.over < INF: return
		u.n = 3.6
		e.ground(2, r * 2.6, 1.7, {"a": 0.45}))
	e.lamp(r * 4.0, 1.0, 0.0, {"at": Vector3(0, r, 0)})

## The gate of Evernight: a tall round of night that turns in its frame, stars in it, and light is drawn in at the rim.  {at: its foot, yaw, r}
func portal_evernight(e: FxOne) -> void:
	e.k = 1.0
	e.hold(1.0)
	var r := e.num("r", 2.4)
	var up := Vector3(0, r * 1.15, 0)
	var flat := Vector3(PI / 2.0, 0, 0)
	e.shell("dome", 6, Vector3(r, r * 0.16, r * 1.12), 0.0, {"at": up, "tilt": flat, "s0": 0.3, "add": 0.0, "eat": 0.42, "fine": 1.6, "rim": 2.4, "foot": 0.0, "top": 0.0})
	e.shell("dome", 6, Vector3(r, r * 0.16, r * 1.12), 0.0, {"at": up, "tilt": -flat, "s0": 0.3, "add": 0.0, "eat": 0.42, "fine": 1.6, "rim": 2.4, "foot": 0.0, "top": 0.0})
	e.shell("tube", 1, Vector3(r * 1.04, 0.30, r * 1.16), 0.0, {"at": up - Vector3(0, 0, 0.15), "tilt": flat, "foot": 0.2, "top": 0.8, "flow": 0.8, "fine": 3.0, "a": 0.9})
	for i in 3: e.trail(1, 0.16 - 0.03 * i, 1.0, {"c": "night" if i == 1 else "arcane", "f": func() -> Vector3:
		var a := e.t * (1.5 + 0.3 * i) + TAU * i / 3.0
		return e.at + e._basis * (up + Vector3(sin(a) * r * 1.04, cos(a) * r * 1.16, 0.06 * i))})
	e.swarm(32, 8, -2.6, {"at": up, "r0": r * 1.7, "r1": r * 0.1, "ball": 0.5, "ease": -1.6, "turn": 1.0, "s0": 0.20, "s1": 0.05, "c": "arcane"})
	e.swarm(20, 1, -1.8, {"at": up, "r0": r * 1.9, "r1": r * 0.3, "ball": 0.4, "ease": -1.8, "s0": 0.08, "s1": 0.03, "stretch": 1.5})
	e.mist(12, -3.4, {"at": Vector3(0, 0.15, 0), "r0": r * 0.3, "r1": r * 1.7, "ball": 0.0, "rise": 0.3, "s0": 0.5, "s1": 1.3, "a": 0.28})
	e.ground(1, r * 1.35, 0.0, {"which": 7, "turn": 0.25, "a": 0.85})
	e.lamp(r * 4.0, 1.7, 0.0, {"at": up})

## Fires for whoever needs one where Lamps stands not (src/world/lamps.gd has the land's own): they crackle too.  {at, scale}
func fire_camp(e: FxOne) -> void:
	_burns(e)
	for i in 3: e.flame(0.62 - 0.12 * i, 1.15 - 0.22 * i, 0.0, {"cards": 5, "at": Vector3(sin(i * 2.1) * 0.16, 0.10, cos(i * 2.1) * 0.16)})
	e.ground(3, 0.62, 0.0, {"a": 0.9})
	e.swarm(12, 1, -1.7, {"at": Vector3(0, 0.5, 0), "r0": 0.15, "r1": 0.55, "ball": 0.1, "rise": 2.6, "wob": 0.16, "s0": 0.05, "s1": 0.015})
	e.puff(12, -3.2, "8a8490", {"at": Vector3(0, 1.1, 0), "r0": 0.1, "r1": 0.7, "ball": 0.0, "rise": 3.2, "s0": 0.25, "s1": 0.9, "a": 0.18})
	e.lamp(9.0, 1.7, 0.0, {"at": Vector3(0, 0.9, 0)})
func fire_torch(e: FxOne) -> void:
	_burns(e)
	e.flame(0.20, 0.46, 0.0, {"cards": 3})
	e.swarm(6, 1, -1.2, {"at": Vector3(0, 0.2, 0), "r0": 0.04, "r1": 0.18, "ball": 0.0, "rise": 1.1, "wob": 0.06, "s0": 0.03, "s1": 0.01})
	e.flare(0, 0.55, 0.55, 0.0, {"at": Vector3(0, 0.2, 0), "a": 0.5})
	e.lamp(6.0, 1.2, 0.0, {"at": Vector3(0, 0.3, 0)})
func fire_brazier(e: FxOne) -> void:
	_burns(e)
	for i in 2: e.flame(0.42 - 0.1 * i, 0.85 - 0.2 * i, 0.0, {"cards": 5})
	e.swarm(6, 1, -1.5, {"at": Vector3(0, 0.3, 0), "r0": 0.1, "r1": 0.35, "ball": 0.0, "rise": 1.9, "wob": 0.12, "s0": 0.04, "s1": 0.012})
	e.lamp(8.0, 1.5, 0.0, {"at": Vector3(0, 0.6, 0)})
func _burns(e: FxOne) -> void:
	e.hold(0.8)
	var p := e.at
	Snd.fires.append(p)
	e.at_end(func() -> void: Snd.fires.erase(p))
## A lamp with a light of the Zite in it.  {at, colour}
func magic_lamp(e: FxOne) -> void:
	e.hold(0.6)
	e.flare(2, 0.13, 0.13, 0.0, {"turn": 0.8})
	e.flare(0, 0.55, 0.55, 0.0, {"a": 0.7})
	e.swarm(6, 0, -2.4, {"r0": 0.1, "r1": 0.35, "rise": 0.4, "s0": 0.04, "s1": 0.01, "wob": 0.06})
	e.lamp(5.5, 1.1, 0.0, {"at": Vector3.ZERO})
## Smoke of a chimney.  {at, scale}
func chimney(e: FxOne) -> void:
	e.hold(2.0)
	e.puff(32, -6.5, "c9c4cc", {"r0": 0.06, "r1": 0.7, "ball": 0.0, "rise": 4.8, "wob": 0.25, "s0": 0.20, "s1": 1.0, "a": 0.30})

# ---------------------------------------------------------------- his trinkets

## Time runs back: sand goes round him and up.  {unit}
func sands_cast(e: FxOne) -> void:
	e.k = 1.0
	e.ground(1, 1.9, 1.3, {"on": "feet", "which": 1, "grow": 0.2, "turn": -3.0})
	for i in 3: _winds(e, i * TAU / 3.0, -1.8, 2.4, 0.9, 1.2, 0.13, {"c": "sand" if i else "gold"})
	e.swarm(48, 0, 1.2, {"on": "feet", "r0": 1.3, "r1": 0.5, "ball": 0.0, "rise": 2.7, "turn": -5.0, "s0": 0.07, "s1": 0.03, "spread": 0.35})
	e.swarm(12, 8, 1.1, {"on": "mid", "r0": 0.4, "r1": 1.3, "s0": 0.24, "s1": 0.04, "spread": 0.3, "c": "gold"})
	e.flare(4, 1.6, 0.2, 0.5, {"on": "mid", "near": 0.4})
	e.lamp(6.0, 2.0, 0.8, {"on": "mid"})
## A horn, a drum: it goes out from him in rings.  {unit}
func call_out(e: FxOne) -> void:
	e.k = 1.0
	var on: String = e.row.get("on", "mouth")
	for i in 3:
		e.flare(4, 0.2, 2.3 + 0.5 * i, 0.60, {"on": on, "d": 0.13 * i, "a": 0.8 - 0.2 * i})
		e.ground(2, 4.0 + 1.2 * i, 0.7, {"on": "feet", "d": 0.13 * i, "a": 0.9 - 0.2 * i})
	e.swarm(20, e.style().bit, 0.8, {"on": on, "kinds": e.style().kinds, "r0": 0.3, "r1": 2.2, "s0": 0.20, "s1": 0.05, "spin": 3.0})
	e.lamp(7.0, 2.2, 0.4, {"on": on})
## Dust of the sprites falls over him.  {unit}
func sprite_dust_cast(e: FxOne) -> void:
	e.k = 1.0
	e.swarm(72, 0, 1.6, {"on": "head", "at": Vector3(0, 0.7, 0), "r0": 0.2, "r1": 0.95, "ball": 0.15, "fall": 1.8, "turn": 3.0, "s0": 0.07, "s1": 0.02, "spread": 0.4})
	e.swarm(20, 9, 1.6, {"on": "head", "at": Vector3(0, 0.5, 0), "r0": 0.2, "r1": 1.1, "ball": 0.1, "fall": 1.5, "turn": 2.6, "s0": 0.16, "s1": 0.10, "spin": 3.0, "spread": 0.4, "add": 0.3})
	e.swarm(12, 8, 1.3, {"on": "mid", "r0": 0.4, "r1": 1.0, "rise": 0.4, "s0": 0.24, "s1": 0.04, "spread": 0.5})
	e.ground(1, 1.4, 1.4, {"on": "feet", "which": 5, "grow": 0.3})
	e.lamp(5.0, 1.8, 0.9, {"on": "mid"})
## He has struck root: a wreath on the ground, leaves that go round.  {unit}
func acorn_root_aura(e: FxOne) -> void:
	e.hold(0.5)
	e.ground(1, 1.7, 0.0, {"on": "feet", "which": 6, "grow": 0.6, "turn": 0.25, "a": 0.8})
	e.ground(5, 1.4, 0.0, {"on": "feet", "grow": 0.5, "a": 0.7})
	e.swarm(12, 10, -2.4, {"on": "feet", "r0": 1.2, "r1": 1.0, "ball": 0.0, "rise": 1.5, "turn": 2.2, "s0": 0.15, "s1": 0.08, "spin": 2.0, "add": 0.3})
	e.swarm(12, 0, -1.8, {"on": "feet", "c": "gold", "r0": 0.6, "r1": 0.7, "ball": 0.0, "rise": 1.8, "s0": 0.06, "s1": 0.02})
	e.lamp(4.0, 0.8, 0.0, {"on": "mid"})
## Quick feet: wind goes with him.  {unit}
func quick_aura(e: FxOne) -> void:
	e.hold(0.3)
	for i in 2: e.trail(1, 0.12, 0.40, {"f": func() -> Vector3:
		var a := e.t * 7.0 + PI * i
		return e.place("feet") + Vector3(sin(a) * 0.42, 0.28 + 0.14 * sin(e.t * 5.0 + i), cos(a) * 0.42)})
	e.emit(14.0, 1, {"on": "mid", "life": 0.45, "wide": 0.4, "wild": 0.3, "s0": 0.05, "s1": 0.01, "stretch": 1.4})
	e.swarm(6, 14, -1.6, {"on": "feet", "r0": 0.5, "r1": 0.7, "ball": 0.0, "rise": 0.8, "turn": 3.0, "s0": 0.15, "s1": 0.08, "spin": 1.5})
