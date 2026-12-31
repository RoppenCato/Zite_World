class_name FxWarrior
extends RefCounted
## The warrior's effects, what a blade throws up when it strikes (by what it strikes), the elements on a weapon, and the extras of items. Sizes in metres. How a recipe is written: src/fx/fx_one.gd.
## Steel is drawn as strokes of a brush, never as sparks alone; every great blow leaves something on the ground.

func _round(i: int, n: int, r: float, off := 0.0) -> Vector3: return Vector3(sin(TAU * i / n + off) * r, 0, cos(TAU * i / n + off) * r)

# ---------------------------------------------------------------- what is struck

## race or id -> what flies: [sprite, colour, dust, how many more kinds of the sprite]
const OF := {
	"slime": [12, "6fe05a", "8fe07a", 1], "plant": [11, "7a5632", "8a7048", 1], "elemental": [11, "8f8a86", "a09890", 1], "construct": [1, "ffc46a", "8c8578", 1], "undead": [11, "e2d6b8", "a89a84", 1], "shadow": [5, "5a3a8c", "4a3468", 1],
	"fae": [9, "ff9ad0", "ffc4e2", 1], "insect": [11, "6a4a2c", "9a8a60", 1], "dragon": [11, "6a5a68", "8a7a70", 1],
	"ice_elemental": [6, "a6e2ff", "d4f0ff", 1], "isolde": [6, "a6e2ff", "d4f0ff", 1], "ice_wolf": [6, "bfe8ff", "e4f4ff", 1], "water_elemental": [12, "58c8ea", "9adcf0", 1], "sand_spirit": [4, "e4b45a", "e4c07a", 2], "sekhar": [11, "c8903c", "e4c07a", 1],
	"frost_wraith": [0, "9ae0ff", "b4e4ff", 1], "dark_knight": [1, "ffd08a", "5a5060", 1], "queen_honeymaw": [12, "ffb41c", "ffd870", 1], "mummy": [10, "d8c8a0", "c8b88c", 1], "mummy_priest": [10, "d8c8a0", "c8b88c", 1], "ankhamet": [10, "e8d49a", "c8b88c", 1],
	"dummy": [10, "d8b45a", "c8a868", 1], "treant": [10, "8a9a3c", "8a7048", 1], "elderbark": [10, "8a9a3c", "8a7048", 1]}

func _made(u: Unit) -> Array:
	if u == null: return []
	return OF.get(u.id, OF.get("dummy" if "dummy" in u.id else u.race, []))

## Light, dust and pieces of it: never blood. hard: 1 a plain blow, 2 a great one.
func _struck(e: FxOne, hard := 1.0) -> void:
	var m := _made(e.unit)
	var big := hard * (1.35 if e.crit else 1.0)
	e.flare(1, 0.12, 0.48 * big, 0.13, {"near": 0.45, "rays": 7.0, "c": "steel" if e.school == "physical" else e.school})
	e.swarm(12 if not e.crit else 20, 1, 0.32, {"r0": 0.05, "r1": 0.95 * big, "s0": 0.05, "s1": 0.012, "stretch": 1.8, "fall": 5.0, "dir": Vector3(0, 0.35, 1), "tight": 0.45, "c": "gold"})
	if m.size():
		var soft: bool = m[0] in [0, 4, 5]
		e.bits(12 if hard < 1.5 else 20, m[0], 0.62, m[1], {"kinds": float(m[3]) if m.size() > 3 else 1.0, "r1": 1.15 * big, "s0": 0.13 * sqrt(big), "s1": 0.09, "fall": 0.0 if soft else 8.0, "dir": Vector3(0, 0.6, 0.8), "tight": 0.35, "add": 0.35 if m[0] in [0, 1, 6, 12] else 0.0})
		e.puff(6, 0.55, m[2], {"r0": 0.1, "r1": 0.55 * big, "s0": 0.22, "s1": 0.55, "a": 0.42})
	else: e.puff(6, 0.45, "e8d8c0", {"r0": 0.1, "r1": 0.5 * big, "s0": 0.18, "s1": 0.45, "a": 0.30})
	if e.crit: _crit(e)

## A blow that sat: a golden star and a ring of sparks.
func _crit(e: FxOne) -> void:
	e.flare(1, 0.3, 1.15, 0.22, {"near": 0.5, "rays": 5.0, "c": "gold", "turn": 1.0})
	e.flare(4, 0.25, 1.05, 0.26, {"near": 0.4, "c": "gold", "a": 0.8})
	e.swarm(20, 1, 0.5, {"r1": 1.9, "s0": 0.075, "s1": 0.015, "stretch": 2.0, "fall": 9.0, "c": "gold"})
	e.swarm(6, 8, 0.55, {"r0": 0.3, "r1": 1.0, "s0": 0.26, "s1": 0.05, "spin": 2.0, "c": "gold"})
	e.lamp(6.0, 2.6, 0.22, {"c": "gold"})

## A stroke of steel across the place that is struck, its broad side to him who strikes: roll: which way it is drawn (0 over the top, PI / 2 down one side); r: how large.
func _cut(e: FxOne, roll: float, r: float, secs := 0.24, p := {}) -> void:
	var b := Basis(Vector3.BACK, roll) * Basis(Vector3.RIGHT, -1.25)
	var way := 1.0 if randf() < 0.5 else -1.0
	e.slash(-1.45 * way, 1.45 * way, r * 0.50, r, secs, {"at": b * Vector3(0, 0, -r * 0.62) + Vector3(0, 0, -0.25) + (p.get("off", Vector3.ZERO) as Vector3), "basis": b, "crescent": true, "run": 0.85, "tail": 0.9, "grows": 1.15, "stand": 0.0}.merged(p, true))

func swing_hit(e: FxOne) -> void:
	_cut(e, randf_range(-1.0, 1.0), 1.05, 0.24, {"c": "steel", "a": 0.8})
	_struck(e)

# ---------------------------------------------------------------- the blows

## The weapon draws a line of light in the colour of the blow, and glints as it begins.
func _raise(e: FxOne, c: String, secs := 0.45, kind := 1, w := 0.12) -> void:
	e.trail(kind, w, 0.22, {"on": "weapon", "c": c})
	e.flare(1, 0.5, 0.15, 0.20, {"on": "weapon", "c": c, "rays": 5.0, "near": 0.2})
	e.later(secs, e.stop)

func w_attack_cast(e: FxOne) -> void: e.later(0.3, e.stop)
func w_crushing_blow_cast(e: FxOne) -> void: _raise(e, "gold", 0.5, 0, 0.18)
func w_crushing_blow_hit(e: FxOne) -> void:
	_cut(e, PI / 2.0 - 0.25, 1.75, 0.32, {"c": "gold"})
	_cut(e, PI / 2.0 - 0.05, 1.35, 0.26, {"c": "steel", "d": 0.03})
	_struck(e, 1.7)
	e.flare(4, 0.3, 1.25, 0.26, {"near": 0.4, "c": "gold", "a": 0.55})
	e.lamp(7.0, 3.0, 0.25, {"c": "gold"})
	_broken(e, 1.5, 1.6)

## The ground gives: cracks, a wave of dust, pieces.
func _broken(e: FxOne, r: float, secs: float, c := "gold") -> void:
	var z := e.foot() + Vector3(0, 0, 0.3)
	e.ground(5, r, secs, {"grow": 0.07, "c": c, "at": z})
	e.ground(2, r * 1.15, 0.36, {"c": "physical", "a": 0.7, "at": z})
	e.rock("rubble7", r * 0.8, 0.9, {"out": r * 1.6, "up": 3.6, "fall": 12.0, "at": z, "stone": "7a6a58"})
	e.puff(12, 0.9, "b8a288", {"r0": r * 0.2, "r1": r, "ball": 0.1, "rise": 0.5, "s0": 0.35, "s1": 0.9, "a": 0.42, "at": z})

func w_war_cry_cast(e: FxOne) -> void:
	for i in 3: e.flare(4, 0.3, 2.4 + i * 0.6, 0.55, {"on": "head", "d": i * 0.12, "a": 0.7 - i * 0.15, "tall": 0.30})
	e.ground(2, 6.0, 0.6, {"on": "feet"})
	e.ground(2, 4.4, 0.6, {"on": "feet", "d": 0.14, "a": 0.7})
	e.ground(1, 1.9, 1.3, {"on": "feet", "which": 4, "grow": 0.15, "turn": 0.8, "a": 0.55, "hot": 0.8})
	e.shell("tube", 1, Vector3(0.9, 2.8, 0.9), 1.0, {"on": "feet", "top": 0.8, "foot": 0.05, "flow": 2.2, "a": 0.40, "s1": 1.25})
	e.swarm(32, 1, 0.9, {"on": "feet", "r0": 0.4, "r1": 1.2, "ball": 0.0, "rise": 3.0, "s0": 0.06, "s1": 0.02, "stretch": 1.6, "spread": 0.4})
	e.swarm(12, 0, 1.4, {"on": "feet", "r0": 0.5, "r1": 0.9, "ball": 0.0, "rise": 2.4, "s0": 0.10, "s1": 0.03, "spread": 0.5, "turn": 2.0})
	e.lamp(10.0, 3.0, 0.7, {"on": "mid"})

func w_charge_cast(e: FxOne) -> void:
	e.down()
	e.puff(20, 0.9, "c4b090", {"r0": 0.2, "r1": 1.7, "ball": 0.12, "rise": 0.5, "s0": 0.35, "s1": 1.0, "a": 0.5})
	e.ground(2, 2.2, 0.35, {"c": "gold"})
	e.flare(4, 0.4, 1.5, 0.28, {"at": Vector3(0, 0.9, 0), "c": "gold", "a": 0.6, "tall": 0.35})
## A wedge of wind before him, bands of steel behind.
func w_charge_aura(e: FxOne) -> void:
	e.hold(0.3)
	e.later(1.6, e.stop)
	e.shell("dome", 3, Vector3(0.85, 1.5, 0.85), 0.0, {"at": Vector3(0, 1.0, 0.1), "tilt": Vector3(PI / 2.0, 0, 0), "flow": 2.6, "fine": 2.0, "c": "gold", "a": 0.55, "go": 0.15})
	e.trail(3, 0.42, 0.34, {"on": "chest", "c": "gold"})
	e.trail(1, 0.16, 0.42, {"on": "hand_l", "c": "steel"})
	e.trail(1, 0.16, 0.42, {"on": "weapon", "c": "steel"})
	e.emit(40.0, 4, {"on": "feet", "at": Vector3(0, 0.15, 0), "kinds": 2, "paint": "c4b090", "add": 0.0, "life": 0.7, "s0": 0.35, "s1": 0.95, "wide": 0.25, "wild": 0.7, "up": 0.6, "a": 0.4})
	e.emit(30.0, 1, {"on": "mid", "wide": 0.6, "life": 0.35, "s0": 0.05, "s1": 0.02, "stretch": 2.0})
	e.lamp(6.0, 1.6, 0.0, {"on": "chest", "c": "gold"})
func w_charge_hit(e: FxOne) -> void:
	_struck(e, 1.6)
	e.flare(4, 0.3, 1.9, 0.32, {"near": 0.4, "c": "gold"})
	e.flare(1, 0.4, 1.7, 0.18, {"near": 0.5, "c": "gold"})
	e.lamp(8.0, 3.5, 0.25, {"c": "gold"})
	_stars(e, 1.3)
	_broken(e, 1.9, 1.2)
## Little stars that go round a head: dazed.
func _stars(e: FxOne, secs: float) -> void:
	e.swarm(6, 8, secs, {"on": "head", "at": Vector3(0, 0.25 if e.unit else 0.7, 0), "r0": 0.42, "r1": 0.48, "ball": 0.0, "turn": 6.0, "s0": 0.20, "s1": 0.15, "spin": 1.0, "spread": 0.0, "c": "gold"})
	e.flare(5, 0.34, 0.34, secs, {"on": "head", "at": Vector3(0, 0.3 if e.unit else 0.75, 0), "c": "gold", "a": 0.35, "turn": 3.0, "tall": 0.35})
func mob_dazed(e: FxOne) -> void: _stars(e, e.num("t", 2.0))
func dazed_aura(e: FxOne) -> void: _stars(e, e.num("t", 1.5))

func w_open_wounds_cast(e: FxOne) -> void: _raise(e, "blood")
func w_open_wounds_hit(e: FxOne) -> void:
	for i in 3: _cut(e, 0.75 - 0.10 * i, 1.15 + 0.08 * i, 0.34, {"d": i * 0.045, "off": Vector3(0, 0.30 - 0.28 * i, 0), "c": "blood"})
	_struck(e)
	e.swarm(12, 0, 0.8, {"r1": 0.8, "s0": 0.10, "s1": 0.03, "fall": 5.0, "c": "blood"})
## Light runs out of him, and falls.
func w_open_wounds_aura(e: FxOne) -> void:
	e.hold(0.4)
	e.swarm(12, 0, -1.0, {"on": "chest", "r0": 0.2, "r1": 0.42, "fall": 2.4, "s0": 0.09, "s1": 0.04, "c": "blood"})
	e.swarm(6, 1, -0.9, {"on": "chest", "r0": 0.2, "r1": 0.4, "fall": 3.4, "s0": 0.05, "s1": 0.03, "stretch": 1.6, "c": "blood"})
	e.ground(0, 0.8, 0.0, {"on": "feet", "c": "blood", "a": 0.35})

func w_hamstring_cast(e: FxOne) -> void: _raise(e, "steel")
func w_hamstring_hit(e: FxOne) -> void:
	_struck(e)
	var f := e.foot()
	e.slash(-1.9, 1.9, 0.75, 1.55, 0.34, {"at": f + Vector3(0, 0.45, -0.4), "tilt": Vector3(-0.2, 0, 0), "run": 0.8, "tail": 0.9, "c": "steel"})
	e.puff(6, 0.6, "c4b090", {"at": f, "r1": 1.0, "ball": 0.1, "s0": 0.25, "s1": 0.6, "a": 0.4})
	e.ground(1, 0.95, 1.6, {"at": f, "which": 4, "turn": -1.6, "c": "steel", "a": 0.7})
func w_hamstring_aura(e: FxOne) -> void:
	e.hold(0.4)
	e.ground(1, 0.9, 0.0, {"on": "feet", "which": 4, "turn": -0.8, "c": "steel", "a": 0.5})
	e.swarm(6, 1, -1.0, {"on": "feet", "r0": 0.45, "r1": 0.5, "ball": 0.0, "turn": -4.0, "at": Vector3(0, 0.25, 0), "s0": 0.05, "s1": 0.04, "stretch": 1.4, "c": "steel"})

## Cyclone Slash: ribbons of steel and wind, three of them, one after the other round him.
func w_cyclone_cast(e: FxOne) -> void: _raise(e, "steel", 0.4)
func w_cyclone_area(e: FxOne) -> void:
	var r := e.wide(5.5)
	for i in 3:
		var a := i * 2.1 - 0.6
		e.slash(a, a + 6.0, r * (0.42 + 0.10 * i), r * (0.80 + 0.10 * i), 0.62, {"at": Vector3(0, 1.45 - 0.42 * i, 0), "d": i * 0.055, "run": 0.62, "tail": 0.62, "climb": 0.5 - 0.35 * i, "tilt": Vector3(0.10 * (1 - i), 0, 0.08 * (i - 1)), "stand": 0.15, "a": 0.78, "c": "steel" if i != 1 else "wind"})
	e.slash(0.4, 6.4, r * 0.92, r * 1.04, 0.55, {"at": Vector3(0, 0.85, 0), "run": 0.6, "tail": 0.5, "stand": 0.1, "c": "gold", "a": 0.9})
	e.shell("horn", 3, Vector3(r * 0.62, 2.6, r * 0.62), 0.55, {"flow": 2.4, "fine": 2.5, "twist": 1.6, "a": 0.38, "s0": 0.5, "s1": 1.1, "c": "wind", "foot": 0.05, "top": 0.5})
	e.ground(2, r * 1.06, 0.5, {"c": "steel", "a": 0.85})
	e.ground(10, r * 0.9, 0.7, {"c": "wind", "a": 0.28, "turn": 5.0})
	e.puff(20, 0.95, "c4b494", {"r0": r * 0.35, "r1": r * 0.98, "ball": 0.05, "turn": 2.2, "rise": 0.5, "s0": 0.4, "s1": 1.1, "a": 0.38})
	e.swarm(20, 10, 1.1, {"r0": r * 0.3, "r1": r * 0.85, "ball": 0.1, "turn": 4.5, "rise": 1.8, "s0": 0.17, "s1": 0.09, "spin": 6.0, "paint": "9aa85a", "add": 0.0})
	e.swarm(32, 1, 0.5, {"at": Vector3(0, 0.9, 0), "r0": r * 0.5, "r1": r * 1.1, "ball": 0.0, "turn": 2.4, "s0": 0.07, "s1": 0.02, "stretch": 2.2, "c": "gold"})
	e.lamp(r * 1.6, 2.2, 0.4, {"at": Vector3(0, 1.0, 0), "c": "steel"})
func w_cyclone_hit(e: FxOne) -> void:
	_cut(e, randf_range(-0.25, 0.25), 1.15, 0.22, {"c": "steel"})
	_struck(e, 1.2)

func w_pommel_cast(e: FxOne) -> void: _raise(e, "arcane", 0.35)
func w_pommel_hit(e: FxOne) -> void:
	e.flare(1, 0.2, 1.1, 0.18, {"near": 0.5, "rays": 6.0, "c": "steel"})
	e.flare(4, 0.2, 1.2, 0.28, {"near": 0.4, "c": "arcane"})
	e.flare(4, 0.7, 0.22, 0.6, {"on": "head", "c": "arcane", "d": 0.08, "a": 0.8})      # his words close
	e.swarm(12, 13, 0.8, {"on": "head", "r0": 0.15, "r1": 0.8, "s0": 0.20, "s1": 0.05, "spin": 3.0, "fall": 3.0, "c": "arcane"})
	_struck(e, 0.9)
	e.lamp(6.0, 2.5, 0.25, {"c": "arcane"})

func w_earthshaker_cast(e: FxOne) -> void: _raise(e, "earth", 0.4)
func w_earthshaker_area(e: FxOne) -> void:
	var r := e.wide(7.0)
	e.ground(5, r * 0.92, 2.6, {"grow": 0.16, "c": "fire", "hot": 1.0})
	e.ground(12, r * 0.6, 2.6, {"a": 0.6, "c": "earth"})
	for i in 3: e.ground(2, r * 1.05, 0.62, {"d": i * 0.11, "c": "gold" if i == 0 else "physical", "a": 1.0 - 0.25 * i})
	# the ground jumps in three rings, one after the other
	for i in 3:
		var q := r * (0.28 + 0.27 * i)
		for j in 5 + 2 * i:
			var p := _round(j, 5 + 2 * i, q, i * 0.5)
			var at := e.spot(p.x, p.z)
			var s := 0.55 + 0.25 * fposmod(j * 0.618 + i * 0.3, 1.0)
			e.rock("rubble7", s, 0.95, {"at": at, "d": 0.05 + i * 0.10, "out": 1.0, "up": 4.6 - i * 0.7, "fall": 13.0, "stone": "7a6248"})
	e.puff(32, 1.25, "b89a74", {"r0": r * 0.15, "r1": r, "ball": 0.06, "rise": 0.9, "s0": 0.6, "s1": 1.7, "a": 0.5})
	e.puff(12, 1.0, "d8c09a", {"r0": 0.2, "r1": 1.4, "rise": 1.8, "s0": 0.5, "s1": 1.3, "a": 0.4})
	e.flare(1, 0.6, 2.2, 0.2, {"at": Vector3(0, 0.5, 0), "near": 0.4, "c": "gold"})
	e.swarm(20, 11, 0.9, {"r0": 0.4, "r1": r * 0.6, "ball": 0.4, "rise": 2.2, "fall": 9.0, "s0": 0.16, "s1": 0.12, "spin": 5.0, "paint": "6a5240", "add": 0.0})
	e.lamp(r * 1.7, 3.0, 0.5, {"at": Vector3(0, 0.6, 0), "c": "gold"})
func w_earthshaker_hit(e: FxOne) -> void:
	_struck(e, 1.1)
	e.puff(6, 0.8, "b89a74", {"at": e.foot(), "r1": 0.8, "rise": 0.9, "s0": 0.3, "s1": 0.8, "a": 0.5})
	e.rock("rubble7", 0.7, 0.8, {"at": e.foot(), "out": 1.2, "up": 4.2, "stone": "7a6248"})
## Broken ground that stays (Aftershock).
func aftershock_area(e: FxOne) -> void:
	var r := e.wide(7.0)
	e.hold(1.0)
	e.ground(5, r * 0.95, 0.0, {"grow": 0.4, "c": "fire", "go": 1.2, "hot": 0.8})
	e.ground(12, r * 0.8, 0.0, {"c": "earth", "a": 0.5, "go": 1.2})
	e.puff(12, -2.4, "b89a74", {"r0": r * 0.2, "r1": r * 0.85, "ball": 0.0, "rise": 0.9, "s0": 0.4, "s1": 1.0, "a": 0.25})
	e.swarm(20, 1, -1.8, {"r0": r * 0.1, "r1": r * 0.85, "ball": 0.0, "rise": 1.6, "s0": 0.05, "s1": 0.015, "c": "fire"})

## Headsman's Due: an axe of dark red light comes down on him.
func w_headsman_cast(e: FxOne) -> void:
	_raise(e, "blood", 0.55, 0, 0.22)
	e.ground(0, 1.6, 0.5, {"on": "feet", "c": "blood"})
func w_headsman_hit(e: FxOne) -> void:
	_cut(e, PI / 2.0, 2.7, 0.46, {"c": "blood", "run": 0.6, "off": Vector3(0, 0.6, 0)})
	_cut(e, PI / 2.0 + 0.10, 2.2, 0.34, {"c": "gold", "run": 0.6, "off": Vector3(0, 0.5, 0), "d": 0.02})
	_struck(e, 2.1)
	e.flare(1, 0.6, 2.4, 0.24, {"near": 0.5, "rays": 5.0, "c": "blood"})
	e.flare(3, 0.4, 1.15, 0.45, {"c": "blood", "near": 0.2, "d": 0.03, "a": 0.7})
	e.swarm(32, 1, 0.65, {"r1": 2.6, "s0": 0.08, "s1": 0.02, "stretch": 2.0, "fall": 7.0, "c": "blood"})
	e.lamp(10.0, 4.0, 0.4, {"c": "blood"})
	_broken(e, 2.3, 2.0, "blood")
	e.ground(8, 0.9, 1.8, {"long": 3.4, "c": "blood", "grow": 0.1, "at": e.foot() + Vector3(0, 0, -1.0)})

## Skyfall Leap: up in a column of dust, down in a ring of cracks.
func w_skyfall_cast(e: FxOne) -> void:
	e.down()
	e.puff(20, 1.0, "c4b090", {"r0": 0.2, "r1": 2.2, "ball": 0.08, "rise": 0.4, "s0": 0.4, "s1": 1.1, "a": 0.5})
	e.ground(2, 2.8, 0.4, {})
	e.ground(5, 1.5, 1.4, {"grow": 0.05})
	e.shell("tube", 3, Vector3(0.6, 4.5, 0.6), 0.45, {"flow": 3.0, "fine": 2.0, "a": 0.5, "s0": 1.0, "s1": 0.5, "top": 0.8, "c": "wind"})
	e.rock("rubble7", 0.8, 0.8, {"out": 1.5, "up": 4.0})
	e.trail(3, 0.45, 0.5, {"f": func() -> Vector3: return e.unit.chest() if e.unit else e.at})
	e.later(1.1, e.stop)
func w_skyfall_area(e: FxOne) -> void:
	var r := e.wide(6.0)
	e.flare(1, 0.8, 3.0, 0.24, {"at": Vector3(0, 0.7, 0), "near": 0.5, "rays": 11.0})
	e.shell("dome", 0, Vector3(r, r * 0.55, r), 0.42, {"s0": 0.15, "s1": 1.0, "rim": 2.2, "a": 0.45, "fine": 1.6})
	e.ground(5, r * 0.95, 3.2, {"grow": 0.10, "hot": 1.8})
	e.ground(3, r * 0.42, 2.4, {"grow": 0.08, "c": "fire", "a": 0.9})
	e.ground(2, r * 1.15, 0.50, {})
	e.ground(2, r * 0.8, 0.45, {"d": 0.08, "c": "physical"})
	e.ground(11, r * 1.1, 0.7, {"a": 0.7})
	e.rock("rubble20", r * 0.42, 1.25, {"out": 5.5, "up": 7.5, "fall": 15.0, "stone": "7a6a58", "fire": 0.12})
	e.rock("rubble12", r * 0.6, 1.1, {"out": 2.5, "up": 5.0, "fall": 13.0, "stone": "8a7a66"})
	e.puff(32, 1.6, "c0a888", {"r0": r * 0.15, "r1": r * 1.05, "ball": 0.07, "rise": 1.0, "s0": 0.7, "s1": 2.0, "a": 0.5})
	e.puff(12, 1.5, "a08a70", {"r0": 0.2, "r1": 1.4, "rise": 2.8, "s0": 0.6, "s1": 1.7, "a": 0.42, "spread": 0.2})
	e.swarm(48, 1, 0.8, {"at": Vector3(0, 0.4, 0), "r1": r * 0.8, "s0": 0.09, "s1": 0.02, "stretch": 2.2, "rise": 2.0, "fall": 9.0})
	e.lamp(r * 2.2, 5.0, 0.6, {"at": Vector3(0, 0.8, 0)})
func w_skyfall_hit(e: FxOne) -> void: _struck(e, 1.4)

func w_second_wind_cast(e: FxOne) -> void:
	e.ground(1, 1.6, 1.4, {"on": "feet", "which": 6, "c": "nature"})
	e.ground(2, 2.4, 0.5, {"on": "feet", "c": "nature"})
	e.flare(0, 1.5, 0.8, 0.6, {"on": "chest", "c": "holy"})
	e.lamp(7.0, 2.2, 0.8, {"on": "mid", "c": "nature"})
func w_second_wind_aura(e: FxOne) -> void:
	e.hold(0.5)
	e.later(e.num("t", 6.0), e.stop)
	# he breathes: BREATH seconds each, in for two fifths of it, out for the rest. In: light rises about him to his breast and gathers there; out: it goes from his mouth as a warm breath, and sinks
	for i in 2:
		var c: String = ["nature", "holy"][i]
		e.trail(1, 0.12, 0.95, {"c": c, "a": 0.85, "f": func() -> Vector3:
			var a := e.t * TAU / BREATH + i * PI
			var h := _breath(e.t)
			return e.place("feet") + Vector3(sin(a) * (0.86 - 0.26 * h), 0.15 + 1.25 * h, cos(a) * (0.86 - 0.26 * h))})
	var glow := e.flare(0, 0.8, 0.8, 0.0, {"on": "chest", "c": "holy", "a": 0.55})
	e.each(func(_dt: float) -> void:
		var h := _breath(e.t)
		FxOne.put(glow, "F", Vector4(0, 0.45 + 0.75 * h, 0.8, 0.0)))
	for i in ceili(e.num("t", 6.0) / BREATH):
		e.later(BREATH * (i + 0.45), func() -> void: e.mist(6, 1.5, {"on": "head", "at": Vector3(0, -0.02, 0.22), "fix": true, "r0": 0.03, "r1": 0.75, "dir": Vector3(0, -0.10, 1), "tight": 0.86, "s0": 0.10, "s1": 0.42, "rise": 0.12, "spread": 0.45, "c": "silk", "a": 0.24}))
	e.swarm(12, 10, -2.4, {"on": "feet", "r0": 0.6, "r1": 0.75, "ball": 0.0, "rise": 1.7, "turn": 1.8, "s0": 0.13, "s1": 0.07, "spin": 1.5, "c": "nature", "add": 0.35})
	e.ground(0, 1.3, 0.0, {"on": "feet", "c": "nature", "a": 0.4})
	e.lamp(5.0, 1.0, 0.0, {"on": "mid", "c": "nature"})
## 0 breathed out, 1 full.
const BREATH := 3.0
func _breath(t: float) -> float:
	var u := fmod(t, BREATH) / BREATH
	return smoothstep(0.0, 0.4, u) * (1.0 - smoothstep(0.42, 1.0, u))

func w_armorbreaker_cast(e: FxOne) -> void: _raise(e, "fire", 0.45)
## A shield of light over him goes to pieces.
func w_armorbreaker_hit(e: FxOne) -> void:
	_cut(e, -0.8, 1.4, 0.28, {"c": "steel"})
	_struck(e, 1.2)
	e.swarm(20, 6, 0.75, {"r0": 0.35, "r1": 1.6, "s0": 0.26, "s1": 0.16, "spin": 6.0, "fall": 9.0, "paint": "a8b4c4", "add": 0.0, "hot": 0.6})
	e.swarm(20, 1, 0.6, {"r1": 2.0, "s0": 0.07, "s1": 0.015, "stretch": 1.8, "fall": 9.0, "c": "fire"})
	e.shell("ball", 0, Vector3.ONE * 0.95, 0.30, {"c": "steel", "s0": 0.8, "s1": 1.35, "eat": 0.6, "a": 0.7})
	e.lamp(7.0, 2.8, 0.25, {"c": "fire"})
func w_armorbreaker_aura(e: FxOne) -> void:
	e.hold(0.4)
	e.swarm(6, 6, -1.4, {"on": "chest", "r0": 0.4, "r1": 0.5, "fall": 1.2, "s0": 0.12, "s1": 0.09, "spin": 2.0, "paint": "a8b4c4", "add": 0.0})

## Storm of Steel: he is the middle of a whirlwind of blades for as long as it lasts.
func w_steelstorm_cast(e: FxOne) -> void: _raise(e, "steel", 0.4)
func w_steelstorm_aura(e: FxOne) -> void:
	var r: float = e.num("r", 5.5)
	e.k = 1.0
	e.hold(0.5)
	if e.num("t", 0.0) > 0.0: e.later(e.num("t", 5.0) + 0.3, e.stop)
	var u := {"n": 1.0, "i": 0}
	var many := 9.0 + 3.0 * e.lv
	e.each(func(dt: float) -> void:
		if e.over < INF: return
		u.n += dt * many
		while u.n >= 1.0:
			u.n -= 1.0
			u.i += 1
			var i: int = u.i
			var a := i * 2.4
			var q := 0.62 + 0.40 * fposmod(i * 0.618, 1.0)
			e.slash(a, a + 5.2, r * q * 0.66, r * q, 0.66, {"on": "feet", "at": Vector3(0, 0.35 + 1.7 * fposmod(i * 0.381, 1.0), 0), "turns": false, "run": 0.62, "tail": 0.6, "climb": randf_range(-0.6, 0.6), "tilt": Vector3(randf_range(-0.16, 0.16), 0, randf_range(-0.16, 0.16)), "stand": 0.2, "c": ["steel", "wind", "steel", "gold"][i % 4], "a": 0.8}))
	e.shell("horn", 3, Vector3(r * 0.72, 3.4, r * 0.72), 0.0, {"on": "feet", "flow": 2.6, "fine": 2.5, "twist": 1.8, "a": 0.30, "c": "wind", "foot": 0.05, "top": 0.5, "s0": 0.4})
	e.ground(10, r * 0.95, 0.0, {"on": "feet", "c": "wind", "a": 0.30, "turn": 6.0, "go": 0.4})
	e.puff(32, -0.9, "c4b494", {"on": "feet", "r0": r * 0.4, "r1": r * 0.95, "ball": 0.03, "turn": 3.0, "rise": 0.6, "s0": 0.4, "s1": 1.0, "a": 0.32})
	e.swarm(32, 10, -1.3, {"on": "feet", "r0": r * 0.3, "r1": r * 0.8, "ball": 0.1, "turn": 6.0, "rise": 2.8, "s0": 0.16, "s1": 0.10, "spin": 6.0, "paint": "9aa85a", "add": 0.0})
	e.swarm(48, 1, -0.6, {"on": "mid", "r0": r * 0.5, "r1": r * 0.95, "ball": 0.1, "tall": 1.4, "turn": 3.0, "s0": 0.06, "s1": 0.02, "stretch": 2.2, "c": "gold"})
	e.lamp(r * 1.8, 1.8, 0.0, {"on": "feet", "at": Vector3(0, 3.6, 0)})
func w_steelstorm_hit(e: FxOne) -> void: w_cyclone_hit(e)

## Bladestorm: what Storm of Steel is in strokes of a brush, this is in swords: three rounds of them fly about him, point ahead, the widest low, the narrowest over his head, so that he is seen in the middle. The ground is drawn in to him.
## Its edge on the ground is gold, broken and empty: what is red and filled there is a warning. Red are only the swords.  {unit, r, t: or until stop()}
func w_bladestorm_cast(e: FxOne) -> void:
	e.k = 1.0
	e.trail(1, 0.24, 0.32, {"on": "weapon"})
	e.flare(1, 0.6, 0.2, 0.28, {"on": "weapon", "rays": 5.0, "near": 0.2, "c": "gold"})
	e.puff(20, 0.65, "b89c78", {"on": "feet", "r0": 5.4, "r1": 0.9, "ease": -1.7, "ball": 0.03, "turn": 2.4, "s0": 0.5, "s1": 1.0, "a": 0.36})
	e.swarm(32, 1, 0.55, {"on": "mid", "r0": 4.2, "r1": 0.3, "ease": -1.9, "ball": 0.2, "turn": 2.0, "s0": 0.07, "s1": 0.03, "stretch": 1.8, "c": "gold"})
	e.lamp(8.0, 2.2, 0.5, {"on": "mid"})
	e.later(0.5, e.stop)

func w_bladestorm_aura(e: FxOne) -> void:
	var r: float = e.num("r", 6.5)
	e.k = 1.0
	e.hold(0.5)
	if e.num("t", 0.0) > 0.0: e.later(e.num("t", 8.0) + 0.2, e.stop)
	e.blades(7, r * 0.80, 0.0, {"high": 0.75, "fast": 6.2, "lean": 0.40, "long": 3.0, "wide": 0.48, "band": 6.4, "bob": 0.20})
	e.blades(6, r * 0.56, 0.0, {"high": 1.85, "fast": 7.6, "lean": 0.70, "long": 2.4, "wide": 0.40, "band": 5.0, "bob": 0.24})
	e.blades(5, r * 0.34, 0.0, {"high": 3.1, "fast": 9.4, "lean": 0.9, "long": 1.8, "wide": 0.31, "band": 3.4, "bob": 0.18})
	e.shell("horn", 3, Vector3(r * 0.62, 4.0, r * 0.62), 0.0, {"on": "feet", "flow": 3.0, "fine": 2.5, "twist": 2.0, "a": 0.24, "foot": 0.05, "top": 0.5, "s0": 0.4})
	e.ground(13, r / 0.955, 0.0, {"on": "feet", "c": "gold", "turn": 3.4, "go": 0.4, "turns": false})
	e.puff(32, -1.1, "b89c78", {"on": "feet", "r0": r * 1.12, "r1": r * 0.42, "ease": -1.5, "ball": 0.03, "turn": 2.2, "rise": 0.5, "s0": 0.45, "s1": 1.15, "a": 0.32})
	e.swarm(32, 10, -1.5, {"on": "feet", "r0": r * 1.05, "r1": r * 0.35, "ease": -1.4, "ball": 0.05, "turn": 4.2, "rise": 2.6, "s0": 0.17, "s1": 0.10, "spin": 6.0, "paint": "9aa85a", "add": 0.0})
	e.swarm(48, 1, -0.55, {"on": "mid", "r0": r * 0.55, "r1": r * 0.92, "ball": 0.12, "tall": 1.8, "turn": 3.2, "s0": 0.07, "s1": 0.02, "stretch": 2.4, "c": "gold"})
	e.trail(1, 0.30, 0.30, {"on": "weapon"})
	e.lamp(r * 1.7, 1.9, 0.0, {"on": "feet", "at": Vector3(0, 3.6, 0)})      # over him: within him it burned his head white
	e.at_end(func() -> void: if e.unit and not e.gone: Fx.play("w_bladestorm_end", {"unit": e.unit, "r": r}))
## The swords have flown out; the dust falls.
func w_bladestorm_end(e: FxOne) -> void:
	var r: float = e.num("r", 6.5)
	e.k = 1.0
	e.ground(2, r * 1.25, 0.55, {"on": "feet", "c": "gold", "fix": true, "a": 0.8})
	e.puff(20, 1.1, "b89c78", {"on": "feet", "fix": true, "r0": r * 0.4, "r1": r * 1.15, "ball": 0.04, "turn": 1.0, "rise": 0.4, "s0": 0.6, "s1": 1.4, "a": 0.34})
	e.swarm(20, 10, 1.3, {"on": "feet", "fix": true, "r0": r * 0.3, "r1": r * 1.0, "ball": 0.25, "rise": 1.2, "fall": 1.6, "s0": 0.17, "s1": 0.12, "spin": 4.0, "paint": "9aa85a", "add": 0.0})
## Twenty of these a second when ten stand round him: little and quick.
func w_bladestorm_hit(e: FxOne) -> void:
	_cut(e, randf_range(-0.6, 0.6), 1.15, 0.22, {"a": 0.9})
	var m := _made(e.unit)
	e.swarm(12, 1, 0.34, {"r0": 0.05, "r1": 1.05, "s0": 0.06, "s1": 0.012, "stretch": 2.0, "fall": 5.0, "dir": Vector3(0, 0.35, 1), "tight": 0.4, "c": "gold"})
	if m.size(): e.bits(6, m[0], 0.55, m[1], {"kinds": float(m[3]) if m.size() > 3 else 1.0, "r1": 1.0, "s0": 0.12, "s1": 0.08, "fall": 0.0 if m[0] in [0, 4, 5] else 8.0, "dir": Vector3(0, 0.6, 0.8), "tight": 0.35, "add": 0.35 if m[0] in [0, 1, 6, 12] else 0.0})

## Executioner: a kill waits on his blade. A dark red gleam in the steel with a thin gold edge, until the next great blow takes it. Quiet: it may lie there for 20 seconds, again and again.
func executioner_aura(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.35)
	var round_it := e.beam(1, _along(e, 0.1), _along(e, 1.0), 0.40, 0.0, {"a": 0.55, "go": 0.3})
	var body := e.beam(1, _along(e, 0.1), _along(e, 1.0), 0.22, 0.0, {"a": 0.60, "go": 0.3})
	var edge := e.beam(1, _along(e, 0.1), _along(e, 1.05), 0.03, 0.0, {"a": 0.9, "go": 0.3, "c": "gold"})
	e.each(func(_dt: float) -> void:
		var b := 0.86 + 0.14 * sin(e.t * 2.4)      # slow, as a heart that waits
		var p := _along(e, 0.14)
		var q := _along(e, 1.05)
		var eye := View.cam.global_position if View.cam and View.cam.is_inside_tree() else p + Vector3.UP
		var to := (eye - (p + q) * 0.5).normalized() * 0.16      # before the steel, or the blade hides it
		var side := (q - p).cross(to).normalized() * 0.085
		e.span(round_it, p, q, 0.42 * b, 0.30 * b)
		e.span(body, p + to, q + to, 0.24 * b, 0.16 * b)
		e.span(edge, p + to + side, q + to + side * 0.4, 0.034, 0.014))
	e.trail(1, 0.09, 0.20, {"on": "weapon", "a": 0.75})
	e.emit(5.0, 0, {"f": func() -> Vector3: return _along(e, randf_range(0.25, 1.0)), "wide": 0.03, "wild": 0.05, "up": -0.12, "fall": 0.25, "life": 0.9, "s0": 0.055, "s1": 0.01, "add": 0.3})

func w_iron_skin_cast(e: FxOne) -> void:
	e.shell("gem", 0, Vector3(1.0, 1.35, 1.0), 0.6, {"on": "mid", "s0": 1.5, "s1": 0.8, "a": 0.7, "rim": 1.4})
	e.ground(1, 1.5, 1.2, {"on": "feet", "which": 4, "grow": 0.12, "a": 0.5, "hot": 0.8})
	e.swarm(12, 8, 0.8, {"on": "mid", "r0": 0.4, "r1": 0.7, "s0": 0.26, "s1": 0.05, "spread": 0.5, "spin": 1.0})
	e.lamp(6.0, 2.4, 0.4, {"on": "mid"})
func w_iron_skin_aura(e: FxOne) -> void:
	e.hold(0.4)
	e.later(e.num("t", 8.0) + 0.5, e.stop)
	if e.unit and e.unit.node:
		Fx.coat(e.unit.node, "steel", 0.0, 0.55, 0.016)
		e.at_end(func() -> void: Fx.uncoat(e.unit.node))
	for i in 4: e.ice("gem", Vector3(0.16, 0.26, 0.05), 0.0, {"on": "mid", "there": true, "free": true, "go": 0.3, "paint": "7c93b2", "hot": 1.0, "within": 0.5})
	var l: Array = e.parts.slice(-4)
	e.each(func(_dt: float) -> void:
		for i in 4:
			var a := e.t * 1.7 + i * PI / 2.0
			RenderingServer.instance_set_transform((l[i] as FxOne.Part).r, Transform3D(Basis(Vector3.UP, a) * Basis.from_scale(Vector3(0.15, 0.25, 0.035) * minf(1.0, e.t * 4.0)), e.place("mid") + Vector3(sin(a) * 0.85, 0.08 * sin(e.t * 2.0 + i), cos(a) * 0.85))))
	e.swarm(6, 8, -1.6, {"on": "mid", "r0": 0.35, "r1": 0.5, "s0": 0.20, "s1": 0.04, "spin": 1.0})
	e.ground(1, 1.3, 0.0, {"on": "feet", "which": 4, "a": 0.45, "turn": 0.4})

## Titan's Wrath: he stands in gold, and so does the ground he stands on.
func w_titan_cast(e: FxOne) -> void:
	e.shell("tube", 1, Vector3(1.4, 7.0, 1.4), 1.2, {"on": "feet", "top": 0.8, "foot": 0.03, "flow": 2.4, "a": 0.55, "s0": 0.4, "s1": 1.2})
	e.flare(1, 0.6, 3.0, 0.3, {"on": "mid", "near": 0.4})
	e.ground(5, 3.6, 2.4, {"on": "feet", "grow": 0.12})
	for i in 2: e.ground(2, 6.0, 0.6, {"on": "feet", "d": 0.12 * i})
	e.rock("rubble12", 1.8, 1.3, {"on": "feet", "out": 2.0, "up": 5.0, "fall": 8.0})
	e.puff(20, 1.3, "d8bc84", {"on": "feet", "r0": 0.4, "r1": 3.2, "ball": 0.06, "rise": 0.8, "s0": 0.5, "s1": 1.4, "a": 0.4})
	e.swarm(48, 1, 1.0, {"on": "feet", "r0": 0.4, "r1": 1.8, "ball": 0.0, "rise": 5.0, "s0": 0.08, "s1": 0.02, "stretch": 1.8, "spread": 0.4})
	e.lamp(16.0, 5.0, 0.9, {"on": "mid"})
func w_titan_aura(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.6)
	if e.unit and e.unit.node:
		Fx.coat(e.unit.node, "gold", 0.0, 0.6, 0.03)
		e.at_end(func() -> void: Fx.uncoat(e.unit.node))
	e.ground(1, 2.3, 0.0, {"on": "feet", "which": 4, "turn": 0.5, "a": 0.6, "hot": 0.9})
	e.ground(0, 3.4, 0.0, {"on": "feet", "a": 0.55})
	e.shell("tube", 4, Vector3(1.15, 2.4, 1.15), 0.0, {"on": "feet", "fine": 2.0, "flow": 1.0, "a": 0.20, "s0": 0.6})
	e.flare(0, 2.3, 2.3, 0.0, {"on": "chest", "a": 0.40})
	e.swarm(48, 1, -1.5, {"on": "feet", "r0": 1.1, "r1": 1.4, "ball": 0.0, "rise": 3.6, "turn": 1.2, "s0": 0.07, "s1": 0.02, "stretch": 1.0})
	e.swarm(12, 11, -1.9, {"on": "feet", "r0": 1.2, "r1": 1.6, "ball": 0.0, "rise": 1.5, "s0": 0.11, "s1": 0.09, "spin": 1.5, "paint": "8a7048", "add": 0.0})
	e.trail(1, 0.22, 0.35, {"on": "weapon"})
	e.lamp(10.0, 2.4, 0.0, {"on": "chest"})
## What each of his swings sends out: {at, yaw, r, wide}
func w_titan_area(e: FxOne) -> void:
	var r := e.wide(8.0)
	var a: float = e.num("wide", 2.4) * 0.5
	for i in 2: e.slash(-a, a, r * (0.46 - 0.1 * i), r * (0.78 - 0.14 * i), 0.46, {"at": Vector3(0, 0.6, 0), "d": 0.05 * i, "run": 0.75, "tail": 1.0, "grows": 1.32, "crescent": true, "stand": 0.9, "tilt": Vector3(-0.24, 0, 0), "a": 1.0 - 0.3 * i})
	e.swarm(20, 1, 0.5, {"at": Vector3(0, 0.6, r * 0.4), "r0": r * 0.1, "r1": r * 0.55, "ball": 0.2, "s0": 0.09, "s1": 0.02, "stretch": 2.0, "dir": Vector3(0, 0.2, 1), "tight": 0.6})
	for i in 5:
		var b := lerpf(-a, a, (i + 0.5) / 5.0) * 0.85
		e.puff(6, 0.8, "d0b888", {"at": e.spot(sin(b) * r * 0.75, cos(b) * r * 0.75), "d": 0.1, "r1": 0.8, "ball": 0.2, "rise": 0.7, "s0": 0.35, "s1": 0.95, "a": 0.4})
	e.lamp(r * 1.4, 2.6, 0.35, {"at": Vector3(0, 1.0, r * 0.4)})
func w_titan_hit(e: FxOne) -> void: _struck(e, 1.4)

## Faultline: the ground tears open ahead and light stands in it. {at, yaw, long, wide}
func w_faultline_cast(e: FxOne) -> void: _raise(e, "fire", 0.5, 0, 0.2)
func w_faultline_area(e: FxOne) -> void:
	e.k = 1.0
	e.down()
	var L: float = e.num("long", 18.0)
	var w: float = e.num("wide", 4.0)
	e.ground(8, w * 0.5, 3.0, {"long": L, "grow": 0.42})
	e.ground(5, w * 0.8, 2.6, {"at": Vector3(0, 0, 0.6), "grow": 0.1})
	var n := int(L / 1.2)
	for i in n:
		var z := (i + 0.7) * L / n
		var d := 0.42 * z / L
		var x := sin(i * 2.7) * w * 0.12
		var at := e.spot(x, z)
		e.flame(0.8 + 0.4 * fposmod(i * 0.618, 1.0), 2.0 + 1.3 * fposmod(i * 0.381, 1.0), 0.95, {"at": at, "d": d, "cards": 3})
		if i % 2 == 0:
			e.rock("rubble7", 1.05, 1.1, {"at": at, "d": d, "out": 2.4, "up": 6.5, "fall": 14.0, "stone": "6a5444", "fire": 0.35})
			e.puff(6, 1.3, "8a705a", {"at": at, "d": d + 0.05, "r0": 0.3, "r1": w * 0.45, "ball": 0.2, "rise": 1.4, "s0": 0.5, "s1": 1.4, "a": 0.42})
			e.ice("crystals5", Vector3(1.0, 1.25, 1.0), 2.0, {"at": e.spot(x + (w * 0.42 if i % 4 else -w * 0.42), z), "d": d, "c": "earth", "quick": 0.10})
		if i % 3 == 0: e.lamp(7.0, 3.0, 0.7, {"at": at + Vector3(0, 0.8, 0), "d": d})
	e.swarm(72, 1, 1.4, {"at": Vector3(0, 0, L * 0.5), "r0": L * 0.12, "r1": L * 0.48, "ball": 0.0, "rise": 4.5, "s0": 0.07, "s1": 0.02, "stretch": 0.8, "spread": 0.5, "dir": Vector3(0, 0, 1)})
func w_faultline_hit(e: FxOne) -> void:
	_struck(e, 1.4)
	e.flare(3, 0.3, 1.2, 0.5, {"c": "fire"})

## Call of Ancestors: a horn's call in blue, and where each of them rises the ground gives light.
func w_ancestors_cast(e: FxOne) -> void:
	for i in 3: e.flare(4, 0.4, 3.0 + i * 0.7, 0.8, {"on": "head", "d": i * 0.16, "a": 0.55 - 0.12 * i, "tall": 0.30})
	e.ground(1, 3.6, 2.0, {"on": "feet", "which": 4, "grow": 0.5, "a": 0.26, "hot": 0.6})
	for i in 2: e.ground(2, 6.5, 0.9, {"on": "feet", "d": 0.2 * i, "a": 0.8})
	e.mist(20, 1.8, {"on": "feet", "r0": 0.4, "r1": 4.0, "ball": 0.02, "rise": 0.5, "turn": 1.0, "s0": 0.6, "s1": 1.7, "a": 0.35})
	e.lamp(13.0, 3.5, 1.2, {"on": "mid"})
func w_ancestors_area(e: FxOne) -> void:
	e.wide()
	e.ground(1, 1.5, 1.6, {"which": 4, "grow": 0.25, "a": 0.4, "hot": 0.8})
	e.ground(6, 1.1, 1.3, {"grow": 0.2, "a": 0.7, "add": 0.5})
	e.shell("tube", 1, Vector3(0.75, 3.4, 0.75), 1.1, {"top": 0.85, "foot": 0.03, "flow": 1.6, "a": 0.55, "s0": 0.3, "s1": 1.0})
	e.swarm(32, 0, 1.2, {"r0": 0.9, "r1": 0.35, "ball": 0.0, "rise": 2.6, "turn": 5.0, "s0": 0.10, "s1": 0.03, "spread": 0.4})
	e.mist(12, 1.4, {"r0": 0.2, "r1": 1.2, "ball": 0.1, "rise": 1.0, "s0": 0.4, "s1": 1.1, "a": 0.42})
	e.lamp(8.0, 3.0, 0.9, {"at": Vector3(0, 1, 0)})
func w_ancestors_aura(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.6)
	e.mist(12, -1.4, {"on": "feet", "r0": 0.15, "r1": 0.6, "ball": 0.1, "rise": 0.8, "s0": 0.3, "s1": 0.6, "a": 0.28})
	e.swarm(12, 0, -1.5, {"on": "feet", "r0": 0.3, "r1": 0.5, "ball": 0.0, "rise": 2.4, "turn": 1.5, "s0": 0.08, "s1": 0.02})
	e.ground(0, 1.4, 0.0, {"on": "feet", "a": 0.45})
	e.trail(1, 0.14, 0.30, {"on": "weapon"})
	e.lamp(5.0, 1.0, 0.0, {"on": "mid"})
func w_ancestors_hit(e: FxOne) -> void:
	_cut(e, randf_range(-0.9, 0.9), 1.25, 0.26)
	e.flare(1, 0.2, 0.8, 0.16, {"near": 0.4})
	e.swarm(12, 0, 0.5, {"r1": 0.9, "s0": 0.10, "s1": 0.02})
	e.lamp(5.0, 1.8, 0.2)

func w_unbroken_cast(e: FxOne) -> void:
	e.ground(11, 6.0, 1.6, {"on": "feet"})
	e.ground(1, 2.6, 2.0, {"on": "feet", "which": 5, "grow": 0.2})
	for i in 2: e.ground(2, 6.0, 0.7, {"on": "feet", "d": 0.15 * i})
	e.shell("tube", 1, Vector3(1.0, 6.0, 1.0), 1.7, {"on": "feet", "top": 0.85, "foot": 0.03, "flow": 1.5, "a": 0.55})
	e.flare(1, 0.7, 2.6, 0.4, {"on": "chest", "near": 0.4, "rays": 13.0})
	e.swarm(48, 0, 1.8, {"on": "feet", "r0": 0.3, "r1": 1.6, "ball": 0.0, "rise": 3.4, "turn": 2.0, "s0": 0.12, "s1": 0.03, "spread": 0.4})
	e.swarm(20, 8, 1.6, {"on": "mid", "r0": 0.4, "r1": 1.8, "rise": 1.0, "s0": 0.28, "s1": 0.05, "spin": 1.2, "spread": 0.4})
	e.lamp(16.0, 5.0, 1.3, {"on": "mid"})

# ---- Worldbreaker: a blade of light as tall as a tower

## The way it stands to the eye, so that one sees its breadth.
func w_worldbreaker_cast(e: FxOne) -> void:
	var secs := e.num("t", 1.2)
	e.hold(0.3)
	e.flare(2, 0.3, 0.3, 0.0, {"on": "weapon", "turn": 2.0})
	e.flare(1, 0.9, 0.9, 0.0, {"on": "weapon", "turn": 1.5, "a": 0.8})
	e.swarm(32, 1, -0.6, {"on": "weapon", "r0": 2.6, "r1": 0.05, "ease": -1.8, "s0": 0.07, "s1": 0.02, "stretch": 1.4})
	e.ground(1, 2.2, 0.0, {"on": "feet", "which": 5, "grow": 0.4})
	e.lamp(9.0, 3.0, 0.0, {"on": "weapon", "at": Vector3.ZERO})
	e.each(func(_dt: float) -> void: if e.t > secs and e.over == INF: e.stop())
func w_worldbreaker_area(e: FxOne) -> void:
	var r := e.wide(9.0)
	var secs := maxf(0.5, e.num("t", 1.2))
	e.to_eye()
	e.ground(1, r, secs + 0.2, {"which": 5, "grow": secs * 0.5, "turn": 0.6})
	e.ground(11, r * 1.1, secs + 0.1, {"grow": secs, "a": 0.6})
	e.ground(0, r, secs + 0.1, {"a": 0.6, "grow": secs})
	e.beam(2, e.at, e.at + Vector3(0, 40, 0), 1.6, secs, {"a": 0.55})
	var tall := 10.0
	var q := e.ice("blade", Vector3(tall * 0.72, tall, tall * 0.72), secs + 0.02, {"free": true, "there": true, "within": 1.4})
	var glow := e.beam(1, e.at, e.at + Vector3(0, 1, 0), 3.4, secs + 0.02, {"a": 0.45})
	var fall := 0.42
	e.each(func(_dt: float) -> void:
		var u := clampf((e.t - (secs - fall)) / fall, 0.0, 1.0)
		var y := lerpf(6.5, -1.2, u * u * u)
		var s := tall * smoothstep(0.0, maxf(0.2, secs - fall), e.t)
		var p := e.at + Vector3(0, y + (tall - s) * 0.5, 0)
		RenderingServer.instance_set_transform(q.r, Transform3D(e._basis * Basis.from_scale(Vector3(s * 0.72, s, s * 0.72)), p))
		e.span(glow, p, p + Vector3(0, s * 0.98, 0), s * 0.12, s * 0.09))
	e.swarm(72, 1, -0.8, {"at": Vector3(0, 5, 0), "r0": r * 0.9, "r1": r * 0.1, "ball": 0.2, "rise": 9.0, "ease": -1.4, "s0": 0.10, "s1": 0.03, "stretch": 1.4})
	e.later(secs, e.stop)
	e.lamp(r * 2.4, 3.0, 0.0, {"at": Vector3(0, 5, 0)})
func w_worldbreaker_hit(e: FxOne) -> void:
	var r := e.wide(9.0)
	var tall := 10.0
	e.to_eye()
	e.ice("blade", Vector3(tall * 0.72, tall, tall * 0.72), 1.5, {"at": Vector3(0, -1.2, 0), "there": true, "within": 1.6})
	e.beam(1, e.at + Vector3(0, -1.0, 0), e.at + Vector3(0, tall * 0.92, 0), 1.7, 1.4, {"w1": 1.2, "a": 0.42})
	e.beam(2, e.at, e.at + Vector3(0, 40, 0), 2.4, 0.7, {"a": 0.5})
	e.flare(1, 1.2, 5.5, 0.34, {"at": Vector3(0, 1.2, 0), "near": 1.0, "rays": 15.0})
	e.shell("dome", 0, Vector3(r * 1.25, r * 0.7, r * 1.25), 0.55, {"s0": 0.12, "s1": 1.0, "rim": 2.0, "a": 0.5, "fine": 1.5})
	e.ground(5, r * 1.0, 5.0, {"grow": 0.14, "hot": 2.0})
	e.ground(3, r * 0.5, 4.5, {"grow": 0.1, "c": "fire"})
	e.ground(11, r * 1.5, 1.2, {})
	for i in 3: e.ground(2, r * 1.35, 0.75, {"d": i * 0.12, "a": 1.0 - 0.25 * i})
	e.rock("rubble20", r * 0.5, 1.7, {"out": 8.0, "up": 11.0, "fall": 16.0, "stone": "8a7860", "fire": 0.2})
	e.rock("rubble20", r * 0.75, 1.5, {"out": 4.0, "up": 7.0, "fall": 14.0, "stone": "7a6a58"})
	e.puff(48, 2.2, "d8c4a0", {"r0": r * 0.15, "r1": r * 1.3, "ball": 0.05, "rise": 1.6, "s0": 1.0, "s1": 3.0, "a": 0.48})
	e.puff(20, 2.4, "a8927a", {"r0": 0.4, "r1": 2.6, "rise": 5.0, "s0": 1.0, "s1": 2.8, "a": 0.42, "spread": 0.25})
	e.swarm(110, 1, 1.2, {"at": Vector3(0, 0.6, 0), "r1": r * 1.1, "s0": 0.13, "s1": 0.03, "stretch": 2.2, "rise": 4.0, "fall": 9.0})
	e.swarm(48, 8, 2.2, {"at": Vector3(0, 1.0, 0), "r0": 1.0, "r1": r * 0.8, "tall": 6.0, "rise": 2.0, "s0": 0.40, "s1": 0.08, "spin": 1.0, "spread": 0.5})
	e.lamp(r * 3.0, 7.0, 1.0, {"at": Vector3(0, 2.0, 0)})

# ---- what the talents give

func w_mortal_wound_cast(e: FxOne) -> void: _raise(e, "blood", 0.5, 0, 0.18)
func w_mortal_wound_hit(e: FxOne) -> void:
	_cut(e, 0.78, 2.0, 0.40, {"c": "blood"})
	_cut(e, -0.78, 2.0, 0.40, {"c": "blood", "d": 0.07})
	_struck(e, 1.6)
	e.flare(3, 0.3, 0.9, 0.42, {"c": "blood", "d": 0.08, "a": 0.7})
	e.swarm(20, 0, 1.0, {"r1": 1.2, "s0": 0.12, "s1": 0.03, "fall": 5.0, "c": "blood"})
	e.lamp(8.0, 3.0, 0.35, {"c": "blood"})
func w_mortal_wound_aura(e: FxOne) -> void: w_open_wounds_aura(e)
func w_blood_frenzy_cast(e: FxOne) -> void:
	_raise(e, "blood", 0.9, 0, 0.16)
	e.trail(1, 0.12, 0.25, {"on": "hand_l"})
	e.ground(0, 1.6, 0.9, {"on": "feet"})
	e.swarm(20, 1, -0.6, {"on": "mid", "r0": 0.3, "r1": 1.1, "s0": 0.06, "s1": 0.02, "stretch": 1.5})
func w_blood_frenzy_hit(e: FxOne) -> void:
	_cut(e, randf_range(-1.3, 1.3), 1.3, 0.22, {"c": "blood"})
	_struck(e, 0.9)
func w_shield_slam_cast(e: FxOne) -> void: e.flare(1, 0.5, 0.15, 0.2, {"on": "hand_l", "rays": 5.0})
func w_shield_slam_hit(e: FxOne) -> void:
	e.flare(1, 0.3, 1.6, 0.2, {"near": 0.5, "rays": 9.0})
	for i in 2: e.shell("dome", 0, Vector3(0.9, 0.55, 0.9), 0.34, {"tilt": Vector3(PI / 2.0, 0, 0), "s0": 0.35, "s1": 1.5 + 0.4 * i, "d": 0.05 * i, "rim": 1.6, "a": 0.8 - 0.3 * i})
	e.flare(4, 0.3, 1.7, 0.3, {"near": 0.3})
	_struck(e, 1.5)
	e.lamp(8.0, 3.2, 0.3)
## Aegis: a dome of gold that throws all back.
func w_aegis_cast(e: FxOne) -> void:
	e.ground(2, 4.0, 0.5, {"on": "feet"})
	e.flare(1, 0.5, 2.0, 0.24, {"on": "mid", "near": 0.3})
	e.swarm(20, 8, 0.9, {"on": "mid", "r0": 2.6, "r1": 1.7, "s0": 0.24, "s1": 0.06, "spread": 0.3})
	e.lamp(10.0, 3.5, 0.5, {"on": "mid"})
func w_aegis_aura(e: FxOne) -> void:
	var r: float = e.num("r", 1.9)
	e.k = 1.0
	e.hold(0.4)
	e.later(e.num("t", 6.0) + 0.3, e.stop)
	e.shell("ball", 0, Vector3(r, r * 0.98, r), 0.0, {"on": "mid", "rim": 2.8, "fine": 1.4, "flow": 0.6, "a": 0.24, "s0": 0.3})
	e.shell("gem", 0, Vector3(r * 0.97, r * 0.95, r * 0.97), 0.0, {"on": "mid", "rim": 3.0, "fine": 1.0, "flow": 0.2, "a": 0.07, "s0": 0.3})
	e.ground(1, r * 1.05, 0.0, {"on": "feet", "which": 4, "turn": 0.5, "a": 0.5, "hot": 0.8})
	e.swarm(12, 8, -1.8, {"on": "mid", "r0": r * 0.95, "r1": r, "turn": 0.6, "s0": 0.22, "s1": 0.05})
	e.lamp(7.0, 1.8, 0.0, {"on": "mid"})
func w_aegis_hit(e: FxOne) -> void:
	e.flare(4, 0.2, 1.0, 0.3, {"near": 0.3})
	e.flare(1, 0.2, 0.9, 0.16, {"near": 0.4})
	e.swarm(12, 1, 0.45, {"r1": 1.5, "s0": 0.07, "s1": 0.02, "stretch": 2.0})

# ---------------------------------------------------------------- the elements on a weapon

## Along the blade from the hand to its tip: 0 .. 1.
func _along(e: FxOne, s: float) -> Vector3: return e.unit.spot("hand_r").lerp(e.unit.spot("weapon"), s) if e.unit else e.at + Vector3(0, s * 1.2, 0)
func _blade_glow(e: FxOne, w: float, a := 0.8) -> void:
	var q := e.beam(1, _along(e, 0.1), _along(e, 1.05), w, 0.0, {"a": a, "go": 0.25})
	e.each(func(_dt: float) -> void: e.span(q, _along(e, 0.12), _along(e, 1.06), w * e.k, w * 0.7 * e.k))

func weapon_flaming(e: FxOne) -> void:
	e.hold(0.4)
	_blade_glow(e, 0.17)
	for i in 3:
		var f := e.flame(0.24 - 0.03 * i, 0.46 - 0.05 * i, 0.0, {"free": true, "cards": 3, "a": 0.95})
		e.each(func(_dt: float) -> void: RenderingServer.instance_set_transform(f.r, Transform3D(Basis.from_scale(Vector3.ONE * e.k), _along(e, 0.42 + 0.27 * i) - Vector3(0, 0.05, 0))))
	e.trail(0, 0.17, 0.26, {"on": "weapon"})
	e.emit(16.0, 1, {"f": func() -> Vector3: return _along(e, randf_range(0.3, 1.0)), "wide": 0.04, "wild": 0.3, "up": 1.1, "life": 0.7, "s0": 0.035, "s1": 0.008, "stretch": 0.7})
	e.emit(9.0, 2, {"f": func() -> Vector3: return _along(e, randf_range(0.3, 1.0)), "kinds": 2, "wide": 0.03, "wild": 0.15, "up": 0.9, "life": 0.4, "s0": 0.13, "s1": 0.03})
	e.lamp(4.5, 1.1, 0.0, {"on": "weapon", "at": Vector3.ZERO})
func weapon_frozen(e: FxOne) -> void:
	e.hold(0.4)
	_blade_glow(e, 0.15, 0.9)
	e.trail(1, 0.15, 0.30, {"on": "weapon"})
	e.emit(9.0, 4, {"f": func() -> Vector3: return _along(e, randf_range(0.3, 1.0)), "kinds": 2, "wide": 0.04, "wild": 0.12, "up": -0.45, "life": 0.9, "s0": 0.10, "s1": 0.26, "a": 0.30, "add": 0.5})
	e.emit(8.0, 7, {"f": func() -> Vector3: return _along(e, randf_range(0.3, 1.0)), "wide": 0.06, "wild": 0.25, "up": -0.4, "life": 1.0, "s0": 0.075, "s1": 0.03})
	e.emit(4.0, 8, {"f": func() -> Vector3: return _along(e, randf_range(0.3, 1.0)), "wide": 0.03, "wild": 0.02, "life": 0.4, "s0": 0.15, "s1": 0.02, "of": 0})
	e.lamp(4.0, 0.9, 0.0, {"on": "weapon", "at": Vector3.ZERO})
func weapon_thundering(e: FxOne) -> void:
	e.hold(0.3)
	_blade_glow(e, 0.14)
	var b := e.bolt(_along(e, 0.1), _along(e, 1.05), 0.016, 0.0, {"wild": 0.12, "rate": 13.0, "forks": 0.5})
	var u := {"n": 0.0}
	e.each(func(dt: float) -> void:
		e.span(b, _along(e, 0.1), _along(e, 1.06), 0.016 * e.k, 0.12)
		if e.over < INF: return
		u.n -= dt
		if u.n <= 0.0:      # now and then it springs off the blade
			u.n = randf_range(0.18, 0.55)
			var p := _along(e, randf_range(0.35, 1.0))
			e.bolt(p, p + Vector3(randf_range(-1, 1), randf_range(-0.8, 0.8), randf_range(-1, 1)).normalized() * randf_range(0.25, 0.5), 0.012, 0.16, {"wild": 0.22, "rate": 20.0, "forks": 0.3}))
	e.trail(2, 0.17, 0.22, {"on": "weapon"})
	e.emit(10.0, 1, {"f": func() -> Vector3: return _along(e, randf_range(0.3, 1.0)), "wide": 0.03, "wild": 1.4, "life": 0.3, "s0": 0.035, "s1": 0.01, "stretch": 1.6, "fall": 3.0})
	e.lamp(4.0, 1.0, 0.0, {"on": "weapon", "at": Vector3.ZERO})
## Five scrolls or more have taken: a faint light of its own along it. From +5 a pale gleam that runs up it now and then, from +10 blue, from +16 violet, from +22 gold with a few stars (thirty is the most there is).  {unit, n: the number}
func weapon_plus(e: FxOne) -> void:
	e.hold(0.4)
	var n := clampi(e.n, 5, 30)
	var u := (n - 5) / 25.0
	var c: String = "steel" if n < 10 else "frost" if n < 16 else "arcane" if n < 22 else "gold"
	var glow := e.beam(1, _along(e, 0.1), _along(e, 1.05), 0.24 + 0.10 * u, 0.0, {"a": 0.42 + 0.33 * u, "add": 0.4, "go": 0.3, "c": c})      # broader than the broadest blade: it is seen round it
	var gleam := e.flare(1, 0.16 + 0.10 * u, 0.16 + 0.10 * u, 0.0, {"free": true, "c": c, "rays": 5.0, "turn": 1.5, "a": 0.9, "near": 0.25})
	var every := lerpf(3.4, 1.5, u)
	e.each(func(_dt: float) -> void:
		e.span(glow, _along(e, 0.12), _along(e, 1.06), (0.24 + 0.10 * u) * e.k, (0.17 + 0.08 * u) * e.k)
		var s := fmod(e.t, every) / 0.55      # it runs up the blade and goes out at the tip
		RenderingServer.instance_set_transform(gleam.r, Transform3D(Basis.from_scale(Vector3.ONE * maxf(0.001, sin(clampf(s, 0.0, 1.0) * PI))), _along(e, 0.15 + 0.9 * clampf(s, 0.0, 1.0)))))
	e.trail(1, 0.05 + 0.05 * u, 0.16 + 0.08 * u, {"on": "weapon", "c": c, "a": 0.4 + 0.3 * u})
	if n >= 10: e.emit(2.0 + 7.0 * u, 8 if n >= 22 else 0, {"f": func() -> Vector3: return _along(e, randf_range(0.2, 1.0)), "c": c, "wide": 0.03, "wild": 0.08, "up": 0.18, "life": 0.8, "s0": 0.06 + 0.06 * u, "s1": 0.01})
	if n >= 16: e.lamp(3.0, 0.35 + 0.35 * u, 0.0, {"on": "weapon", "at": Vector3.ZERO, "c": c})
func elem_flaming(e: FxOne) -> void: weapon_flaming(e)
func elem_frozen(e: FxOne) -> void: weapon_frozen(e)
func elem_thundering(e: FxOne) -> void: weapon_thundering(e)

## What the elements do to him who is struck.
func flaming_aura(e: FxOne) -> void:
	e.hold(0.4)
	for i in 3: e.flame(0.34, 0.75, 0.0, {"on": "feet", "at": _round(i, 3, 0.30) + Vector3(0, 0.25 + 0.35 * i, 0), "cards": 3, "c": "fire"})
	e.swarm(12, 1, -0.9, {"on": "feet", "r0": 0.3, "r1": 0.5, "ball": 0.0, "rise": 2.2, "s0": 0.05, "s1": 0.012, "c": "fire"})
	e.lamp(4.0, 1.0, 0.0, {"on": "mid", "c": "fire"})
func ember_ground_area(e: FxOne) -> void:
	var r := e.wide(2.5)
	e.hold(0.8)
	e.ground(3, r, 0.0, {"grow": 0.4, "c": "fire"})
	for i in 5: e.flame(0.55, 0.85, 0.0, {"at": e.spot(sin(i * 2.4) * r * 0.62 * sqrt((i + 0.5) / 5.0), cos(i * 2.4) * r * 0.62 * sqrt((i + 0.5) / 5.0)), "cards": 3, "c": "fire"})
	e.lamp(r * 2.0, 1.2, 0.0, {"c": "fire"})

# ---------------------------------------------------------------- the extras of items

func silk_web_aura(e: FxOne) -> void:
	e.hold(0.4)
	e.ground(7, 1.5, 0.0, {"on": "feet", "c": "wind", "grow": 0.2})
	for i in 5:
		var a := _round(i, 5, 1.3)
		e.beam(4, e.place("chest"), Vector3(e.at.x + a.x, Fx.ground(e.at.x + a.x, e.at.z + a.z), e.at.z + a.z), 0.022, 0.0, {"c": "wind", "wave": 0.12})
func honey_jar_area(e: FxOne) -> void:
	var r := e.wide(4.0)
	e.hold(0.8)
	e.ground(6, r, 0.0, {"c": "honey", "grow": 0.5, "add": 0.1})
	e.swarm(12, 12, -1.6, {"r0": 0.3, "r1": r * 0.8, "ball": 0.0, "rise": 0.7, "s0": 0.14, "s1": 0.08, "c": "honey", "add": 0.3})
func gloop_guard_aura(e: FxOne) -> void:
	e.hold(0.4)
	e.shell("ball", 5, Vector3(1.05, 1.25, 1.05), 0.0, {"on": "mid", "c": "slime", "a": 0.55, "flow": 0.5, "s0": 0.3})
	e.swarm(12, 12, -1.6, {"on": "mid", "r0": 0.6, "r1": 0.9, "rise": 0.6, "s0": 0.12, "s1": 0.07, "c": "slime", "add": 0.3})
func icicles_aura(e: FxOne) -> void:
	e.hold(0.2)
	var l: Array = []
	for i in clampi(e.n, 1, 8): l.append(e.ice("spear", Vector3(0.45, 0.45, 0.55), 0.0, {"free": true, "there": true, "c": "frost"}))
	e.each(func(_dt: float) -> void:
		for i in l.size():
			var a := e.t * 1.4 + TAU * i / l.size()
			RenderingServer.instance_set_transform((l[i] as FxOne.Part).r, Transform3D(Basis(Vector3.UP, e.yaw) * Basis.from_scale(Vector3(0.45, 0.45, 0.55)), e.place("head") + Vector3(sin(a) * 0.62, 0.05 + 0.08 * sin(a * 2.0), cos(a) * 0.62))))
	e.swarm(6, 7, -1.4, {"on": "head", "r0": 0.5, "r1": 0.7, "s0": 0.09, "s1": 0.03, "fall": 0.6, "c": "frost"})
func zite_wave_area(e: FxOne) -> void:
	var r := e.wide(8.0)
	e.shell("dome", 0, Vector3(r, r * 0.5, r), 0.75, {"s0": 0.08, "s1": 1.0, "rim": 2.0, "a": 0.5, "c": "zite"})
	for i in 2: e.ground(2, r, 0.75, {"c": "zite", "d": 0.10 * i})
	e.ground(1, r * 0.5, 1.2, {"which": 0, "c": "zite"})
	e.swarm(48, 8, 1.1, {"at": Vector3(0, 0.8, 0), "r0": 0.4, "r1": r * 0.9, "ball": 0.3, "s0": 0.26, "s1": 0.05, "spin": 1.0, "c": "zite"})
	e.lamp(r * 1.8, 3.5, 0.7, {"at": Vector3(0, 1, 0), "c": "zite"})
func draw_in_area(e: FxOne) -> void:
	var r := e.wide(8.0)
	e.ground(10, r, 0.6, {"c": "wind", "turn": -8.0, "a": 0.7})
	e.swarm(48, 1, 0.45, {"at": Vector3(0, 0.6, 0), "r0": r, "r1": 0.5, "ball": 0.1, "ease": -1.6, "turn": 2.5, "s0": 0.08, "s1": 0.03, "stretch": 2.0, "c": "wind"})
	e.puff(20, 0.6, "c4b494", {"r0": r * 0.9, "r1": 0.8, "ball": 0.05, "ease": -1.4, "turn": 1.8, "s0": 0.7, "s1": 0.4, "a": 0.35})
func rime_mirror_area(e: FxOne) -> void: e.also("m_frost_ring_area", {"at": e.at, "r": e.num("r", 5.0), "school": "frost"})
func absolute_zero_hit(e: FxOne) -> void:
	e.ice("gem", Vector3(0.9, 1.15, 0.9), 0.5, {"on": "mid", "there": true, "c": "frost"})
	e.also("m_crystal_tomb_hit", {"at": e.at - Vector3(0, 1.1, 0), "school": "frost", "d": 0.4})
func conflagration_area(e: FxOne) -> void: e.also("m_wildfire_area", {"at": e.at, "r": e.num("r", 8.0), "school": "fire"})
func heart_of_the_phoenix_area(e: FxOne) -> void: e.also("m_wildfire_area", {"at": e.at, "r": e.num("r", 3.0), "school": "fire"})
func flashover_area(e: FxOne) -> void: e.also("m_discharge_area", {"at": e.at, "r": e.num("r", 6.0), "school": "thunder"})
func volley_fly(e: FxOne) -> void:
	e.fly(30.0, 0.0)
	e.trail(0, 0.34, 0.24, {"c": "fire"})
	e.flare(2, 0.22, 0.22, 0.0, {"c": "fire", "go": 0.05})
	e.lamp(6.0, 1.8, 0.0, {"at": Vector3.ZERO, "c": "fire"})
func volley_hit(e: FxOne) -> void:
	e.down()
	e.flare(3, 0.5, 1.9, 0.6, {"at": Vector3(0, 0.8, 0), "c": "fire"})
	e.flare(1, 0.3, 1.4, 0.18, {"at": Vector3(0, 0.6, 0), "near": 0.3, "c": "fire"})
	e.ground(3, 1.4, 2.2, {"grow": 0.1, "c": "fire"})
	e.ground(2, 2.4, 0.4, {"c": "fire"})
	e.rock("rubble7", 0.8, 0.9, {"out": 1.8, "up": 4.5, "fire": 0.3})
	e.lamp(8.0, 3.0, 0.4, {"c": "fire"})
func potion_cast(e: FxOne) -> void:
	e.swarm(20, 12, 1.0, {"on": "feet", "r0": 0.3, "r1": 0.55, "ball": 0.0, "rise": 2.3, "turn": 3.0, "spread": 0.4, "s0": 0.13, "s1": 0.06})
	e.also("mend", {"school": e.school})
