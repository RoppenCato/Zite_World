class_name FxDawn
extends RefCounted
## The Dawn Stair and the little dragon that comes from it. Owner: Stan.
##   Fx.play("dawn_answer", {"at": the small crystal's foot, "school": "fire", "to": the great one's heart})     a small crystal has been given what it wants: it answers, and a thread of its light goes over to the great one
##   Fx.play("dawn_light", {"at": the great one's foot, "from": [three places, or none], "opens": Callable, "falls": Callable, "left": Callable, "small": Callable})
##       the scene, 46 s, on the times of the song "dawn_opens"; the eye is not taken from him. It calls `opens` when the crystal's movement "open" shall begin, `falls` when something small falls out of its heart, and `left` if he
##       goes farther off than FAR before that: then it ends by itself and may be played again. `small` may say where the small one is. The sky reads Fx.gold (0 to 1, gold whatever the hour) and Fx.hush (0 to 1, the light is taken back).
##   Fx.play("dawnling_breath_fire", {"from": its mouth, "to": unit or place, "t": 0.22})    also _frost, _thunder
##   Fx.play("dawnling_come", {"at", "school"})        it is there. Its rim of light in the scene (dawnling_first) is put on by dawn_light. The light behind its wings (dawnling_wings) comes and goes by itself, with it

const SECS := 46.0
const OPENS := 4.0                ## its leaves begin to tremble (Percy, AD: 2.7 s later the way out is free)
const FREE := 6.7                 ## light goes out of it
const ANSWER := 12.0              ## the Zite answers
const BACK := 19.0                ## all of it comes back
const BEATS := [23.7, 24.9, 26.0]
const FALLS := 26.7
const CATCHES := 30.4
const FLIES := 33.3
const HEART := 3.4                ## so high its heart is
const FAR := 120.0                ## he has gone away
const HORIZON := 640.0
const PALE := Vector4(0.58, 0.68, 1.0, 0.7)      ## the light of the Zite where it falls on something: its own colour would be green on golden sand
const STONE := 3.7                ## so wide the stone is on which the great one stands: no sign is laid over its side
const SCHOOLS := ["fire", "frost", "thunder"]
const TALL := {"obelisk": 9.0, "rock_gate": 13.0, "temple_gate": 11.0, "pyramid": 26.0, "colossus": 16.0, "sphinx": 9.0, "ruin_column_a": 5.0}      ## what answers the wave, and how high its top is

# ---------------------------------------------------------------- the crystals

func dawn_answer(e: FxOne) -> void:
	e.unit = null
	e.down()
	var up := Vector3.UP
	var s := e.style()
	var h := up * 1.3
	e.ground(1, 2.3, 3.2, {"which": s.rune, "a": 0.9, "add": 0.32, "grow": 0.4, "turn": 0.5})
	e.ground(0, 3.6, 3.0, {"a": 0.8, "add": 0.32})
	e.ground(2, 3.4, 0.7, {"add": 0.32})
	e.flare(1, 0.5, 2.6, 0.55, {"at": h, "rays": 11.0, "turn": 0.4, "a": 0.8, "add": 0.32, "low": true})
	e.swarm(32, 8, 2.4, {"at": up * 0.3, "r0": 0.5, "r1": 1.3, "rise": 2.6, "turn": 2.0, "s0": 0.20, "s1": 0.04, "spin": 1.4, "spread": 0.5})
	match e.school:
		"fire":
			for i in 5:
				var a := TAU * i / 5.0
				e.flame(0.55, 1.5, 2.2, {"at": Vector3(sin(a) * 0.95, 0.1, cos(a) * 0.95), "d": 0.07 * i, "cards": 3})
			e.swarm(48, 1, 1.8, {"at": up * 0.4, "r0": 0.7, "r1": 0.9, "ball": 0.1, "rise": 4.4, "turn": 1.6, "s0": 0.07, "s1": 0.015, "stretch": 1.5, "spread": 0.5})
		"frost":
			e.ground(4, 2.6, 4.0, {"grow": 0.5, "add": 0.2})
			for i in 7:
				var a := TAU * i / 7.0 + 0.3
				e.ice("crystals5", Vector3(0.42, 0.42 + 0.12 * (i % 3), 0.42), 2.6, {"at": e.spot(sin(a) * 1.7, cos(a) * 1.7), "d": 0.12 + 0.05 * i, "quick": 0.14})
			e.swarm(32, 7, 2.6, {"at": h, "r0": 0.4, "r1": 1.9, "ball": 0.5, "turn": 2.6, "fall": 0.25, "s0": 0.20, "s1": 0.06, "spin": 1.2, "spread": 0.4})
		"thunder":
			for i in 3: e.later(0.16 * i, func() -> void:
				e.bolt(e.at + Vector3(randf_range(-2.5, 2.5), 13.0, randf_range(-2.5, 2.5)), e.at + h, 0.07, 0.30, {"wild": 0.14, "rate": 14.0, "forks": 0.8})
				e.flare(4, 0.2, 1.5, 0.3, {"at": h, "a": 0.7, "add": 0.32}))
			for i in 9: e.later(0.6 + 0.19 * i, func() -> void:
				var a := randf() * TAU
				e.bolt(e.at + h * randf_range(0.5, 1.5), e.at + Vector3(sin(a) * 1.9, 0.05, cos(a) * 1.9), 0.018, 0.20, {"wild": 0.22, "rate": 20.0, "forks": 0.4}))
			e.swarm(20, 15, 2.0, {"at": h, "r0": 0.4, "r1": 1.4, "s0": 0.24, "s1": 0.08, "turn": 1.5, "spread": 0.6})
	e.lamp(8.0, 3.2, 3.0, {"at": h})
	if e.o.has("to"): e.later(1.0, _thread.bind(e, e.at + h, e.to, 3.0, e.school))

## A thread of light that finds its way over from one crystal to the other, and stays a while.
func _thread(e: FxOne, a: Vector3, b: Vector3, secs: float, c: String) -> void:
	var q := e.beam(0, a, a, 0.16, secs + 1.2, {"c": c, "add": 0.4, "w1": 0.10, "wave": 0.10})
	var m := e.flare(1, 0.42, 0.42, 1.25, {"c": c, "free": true, "rays": 7.0, "turn": 2.0})
	var t0 := e.t
	e.each(func(_dt: float) -> void:
		var u := smoothstep(0.0, 1.0, clampf((e.t - t0) / 1.1, 0.0, 1.0))
		if e.t - t0 > 1.4: return
		var p := a.lerp(b, u) + Vector3(0, sin(u * PI) * 0.8, 0)
		e.span(q, a, p, 0.14, 0.10)
		RenderingServer.instance_set_transform(m.r, Transform3D(Basis.IDENTITY, p)))

# ---------------------------------------------------------------- the scene

## Its times are the song's (Melvin, SD: "dawn_opens", begun with it): 6.67 it opens, 26.7 something small falls, 30.4 it catches itself, 33.3 it flies, 46 silence.
func dawn_light(e: FxOne) -> void:
	e.unit = null
	e.k = 1.0
	e.down()
	var up := Vector3.UP
	var heart := up * HEART
	e.later(SECS, e.stop)
	e.at_end(func() -> void:      # the sky goes back by itself, slowly (Fx.tick)
		Fx.gold_to = 0.0
		Fx.hush_to = 0.0)
	var told := {"falls": false}
	e.each(func(_dt: float) -> void:
		if e.over < INF: return
		Fx.gold_to = smoothstep(1.5, FREE + 1.5, e.t) * (1.0 - 0.45 * smoothstep(BACK, FALLS - 1.5, e.t) * (1.0 - smoothstep(FALLS, FALLS + 2.5, e.t))) * (1.0 - smoothstep(41.0, SECS, e.t))
		Fx.hush_to = smoothstep(BACK, FALLS - 1.8, e.t) * (1.0 - smoothstep(FALLS + 0.2, FALLS + 3.0, e.t))
		var h := Combat.hero
		if h and Vector2(h.at.x - e.at.x, h.at.z - e.at.z).length() > FAR:      # he goes away in the middle of it: it ends as an evening does, and can be done again
			if not told.falls: _tell(e, "left")
			e.stop())
	_wakes(e, heart)
	e.later(OPENS, _tell.bind(e, "opens"))
	e.later(FREE - 0.3, _opens.bind(e, heart))
	e.later(FREE, _wave.bind(e, 5.0, true))
	e.later(ANSWER, _zite.bind(e, heart))
	e.later(BACK, _comes_back.bind(e, heart))
	for i in 3: e.later(BEATS[i], _beats.bind(e, heart, i))
	e.later(FALLS, func() -> void:
		told.falls = true
		_tell(e, "falls")
		_falls(e, heart)
		if Dawnling.it: Fx.play("dawnling_first", {"unit": Dawnling.it, "school": "gold", "t": SECS - FALLS}))
	e.later(CATCHES, func() -> void:
		var p := _small(e, heart * 0.55)
		e.flare(4, 0.2, 1.3, 0.5, {"at": p, "near": 0.3, "a": 0.8, "add": 0.32, "c": "gold"})
		e.swarm(32, 8, 1.5, {"at": p, "r0": 0.2, "r1": 1.3, "rise": 0.3, "fall": 0.7, "turn": 1.6, "s0": 0.20, "s1": 0.03, "spin": 1.5, "spread": 0.3, "c": "gold"}))
	e.later(FLIES, _flies.bind(e, heart))

func _tell(e: FxOne, what: String) -> void:
	var c: Variant = e.o.get(what)
	if c is Callable and (c as Callable).is_valid(): (c as Callable).call()
## Where the small one is, from the crystal's foot; nobody says: about there.
func _small(e: FxOne, other: Vector3) -> Vector3:
	var c: Variant = e.o.get("small")
	if c is Callable and (c as Callable).is_valid():
		var p: Variant = (c as Callable).call()
		if p is Vector3: return (p as Vector3) - e.at
	return other

## 0 to 6.6: the three give it their light, signs open on the stone, and light is drawn in out of the air.
func _wakes(e: FxOne, heart: Vector3) -> void:
	var from: Variant = e.o.get("from")
	if from is Array: for i in (from as Array).size(): e.later(1.7 * i, _thread.bind(e, (from as Array)[i], e.at + heart, 6.0 - 1.7 * i, SCHOOLS[i % 3]))
	e.ground(1, 7.0, SECS - 4.0, {"which": 1, "hole": STONE, "d": 1.0, "grow": 5.0, "turn": 0.10, "a": 0.9, "add": 0.32, "c": "gold"})
	e.ground(1, 10.5, SECS - 5.0, {"which": 5, "hole": 6.9, "d": 2.7, "grow": 3.5, "turn": -0.05, "a": 0.6, "add": 0.32, "c": "gold"})
	e.swarm(72, 1, 5.0, {"at": heart, "d": 1.2, "r0": 9.0, "r1": 0.3, "ball": 0.7, "ease": -1.6, "turn": 1.6, "s0": 0.10, "s1": 0.03, "stretch": 1.5, "spread": 0.45, "c": "gold"})
	e.flare(0, 0.5, 2.4, 5.8, {"at": heart, "d": 1.0, "a": 0.35, "add": 0.32, "c": "gold"})

## 6.7: the leaves are apart and light goes out between them, as a morning does: slowly, and not into his eyes.
func _opens(e: FxOne, heart: Vector3) -> void:
	var up := Vector3.UP
	for i in 2: e.later(0.7 + 0.8 * i, _ring.bind(e, 26.0 + 12.0 * i, 2.8 + 0.6 * i, 1.0 - 0.3 * i))
	e.beam(2, e.at + heart * 0.8, e.at + up * 150.0, 1.4, 13.5, {"a": 0.85, "add": 0.32, "c": "gold"})
	e.beam(1, e.at, e.at + up * 80.0, 5.0, 13.0, {"a": 0.25, "c": "gold"})
	e.flare(1, 2.6, 9.0, 13.0, {"at": heart, "rays": 15.0, "turn": 0.07, "a": 0.5, "add": 0.32, "low": true, "c": "gold"})
	e.ground(0, 13.0, 13.0, {"hole": STONE, "a": 0.7, "add": 0.32, "c": "gold"})
	for i in 3: e.swarm(48, 8, 5.5, {"at": heart, "d": 0.3 + 0.7 * i, "r0": 0.6, "r1": 12.0 + 4.0 * i, "ball": 0.35, "rise": 2.0, "fall": 0.30, "s0": 0.30, "s1": 0.06, "spin": 1.0, "spread": 0.25, "c": SCHOOLS[i]})
	e.lamp(24.0, 4.5, 13.0, {"at": heart, "c": "gold"})

## A round of light goes over the land, dune by dune, out to the horizon in so many seconds; or from there home. What stands high in the desert answers with a glint as it passes.
func _wave(e: FxOne, secs: float, out: bool) -> void:
	var q := _front(e, HORIZON, "gold", 1.2)
	var t0 := e.t
	var high := _high(e) if out else []
	e.each(func(_dt: float) -> void:
		if e.t > t0 + secs + 3.0: return
		var u := clampf((e.t - t0) / secs, 0.0, 1.0)
		var r := lerpf(3.0, HORIZON, pow(u, 1.8)) if out else lerpf(HORIZON, 3.0, 1.0 - pow(1.0 - u, 2.4))
		_front_at(q, r, (6.0 + r * 0.20) * (1.0 if out else -1.0), 0.8 + r * 0.025, (1.0 + 0.5 * smoothstep(40.0, 300.0, r)) * smoothstep(0.0, 0.05, u) * (1.0 - smoothstep(0.88, 1.0, u)))
		while high.size() and float(high[0].d) < r:
			var g: Dictionary = high.pop_front()
			var s := clampf(float(g.d) * 0.016, 1.6, 9.0)
			e.flare(1, s * 0.3, s, 1.5, {"free": true, "rays": 5.0, "turn": 0.3, "c": "gold", "a": 0.9})
			RenderingServer.instance_set_transform(e.parts[-1].r, Transform3D(Basis.IDENTITY, g.at)))

## A wave of light that lights what it goes over (front.gdshader): made once, and told where its front is.
func _front(e: FxOne, wide: float, c: String, go: float) -> FxOne.Part:
	var q := e.part("front", "box", Transform3D.IDENTITY, 0.0, {"c": c, "go": go})
	if c == "zite": FxOne.put(q, "c1", PALE * 1.5)
	RenderingServer.instance_set_custom_aabb(q.r, AABB(Vector3(-wide, -200, -wide) * 1.3, Vector3(wide, 200, wide) * 2.6))
	_front_at(q, 0.0, 1.0, 1.0, 0.0)
	return q
func _front_at(q: FxOne.Part, r: float, behind: float, soft: float, strong: float) -> void:
	var b := r + absf(behind) * 5.0 + soft * 3.0
	FxOne.put(q, "H", Vector4(b, 200.0, b, 0.0))
	FxOne.put(q, "F", Vector4(r, behind, soft, strong))

## A small one of them, from the crystal out over the stone.
func _ring(e: FxOne, wide: float, secs: float, strong: float) -> void:
	var q := _front(e, wide * 1.8, "gold", 0.3)
	var t0 := e.t
	e.each(func(_dt: float) -> void:
		var u := (e.t - t0) / secs
		if u > 1.2: return
		var a := clampf(u, 0.0, 1.0)
		_front_at(q, lerpf(1.5, wide, 1.0 - pow(1.0 - a, 2.0)), 0.6 + wide * 0.10 * a, 0.25 + wide * 0.02 * a, strong * smoothstep(0.0, 0.08, a) * (1.0 - smoothstep(0.35, 1.0, a))))

## What stands high in the desert round about, the nearest first.  [{"at", "d"}]
func _high(e: FxOne) -> Array:
	var l: Array = []
	for f: String in ["wild_goldsands", "deathstalker_pit"]:
		var t: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://world/places/%s.json" % f)) if FileAccess.file_exists("res://world/places/%s.json" % f) else null
		if t is Dictionary: for q: Dictionary in t.get("things", []):
			var tall := float(TALL.get(str(q.m).get_file(), 0.0)) * float(q.get("s", 1.0))
			if tall <= 0.0: continue
			var x := float(q.x)
			var z := float(q.z)
			l.append({"at": Vector3(x, World.height(x, z) + float(q.get("y", 0.0)) + tall, z), "d": Vector2(x - e.at.x, z - e.at.z).length()})
	l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.d < b.d)
	return l

## 12: the great Zite over Aurenhal, far in the west, answers with a thread of its light; and gold rises out of the desert everywhere, wherever he stands.
func _zite(e: FxOne, heart: Vector3) -> void:
	var Z: Array = Landmarks.ZITE
	var z := Vector3(Z[0], World.height(Z[0], Z[1]) + float(Z[2]) + 95.0 * float(Z[3]), Z[1])
	var h := e.at + heart
	var L := z.distance_to(h)
	e.flare(1, 20.0, L * 0.09, 6.5, {"free": true, "rays": 11.0, "turn": 0.05, "a": 0.6, "add": 0.4, "low": true, "c": "zite"})
	RenderingServer.instance_set_transform(e.parts[-1].r, Transform3D(Basis.IDENTITY, z))
	var q := e.beam(2, h, h, 0.30, 0.0, {"c": "zite", "a": 1.0, "add": 0.4, "go": 0.8})
	var bright: Array[FxOne.Part] = []
	for i in 5: bright.append(e.flare(1, 0.5, 0.5, 0.0, {"free": true, "rays": 5.0, "turn": 1.0, "c": "zite" if i % 2 else "gold", "go": 0.3}))
	var t0 := e.t
	var till := BACK + 2.0 - ANSWER
	e.each(func(_dt: float) -> void:
		var t := e.t - t0
		if t > till + 1.0: return
		var a := smoothstep(0.0, 1.0, t / 1.6)                    # so far it has come from the Zite
		var b := smoothstep(till - 1.6, till, t)                  # and so far its end has followed
		e.span(q, z.lerp(h, a), z.lerp(h, b), 0.34, 0.34 + L * 0.0025 * (1.0 - b))
		for i in bright.size():      # drops of light run down it
			var u := fposmod(t * 0.42 + i * 0.2, 1.0)
			var p := z.lerp(h, 1.0 - pow(1.0 - u, 2.0))
			var s := maxf(0.5, p.distance_to(View.cam.global_position if View.cam else h) * 0.012) * (1.0 if u < a and u > b and t < till else 0.0)
			RenderingServer.instance_set_transform(bright[i].r, Transform3D(Basis.from_scale(Vector3.ONE * maxf(s, 0.0001) * 2.0), p)))
	Fx.play("dawn_west", {"at": Vector3(z.x, e.at.y, z.z), "to": e.at, "t": 1.7})
	for i in 7:      # he stands with his back to it: first his back is lit, then his shoulders, then the stones before him
		var p := h + (z - h).normalized() * (39.0 - 6.0 * i)
		e.later(0.95 + 0.11 * i, func() -> void: e.lamp(17.0, 3.4, 0.55, {"at": p - e.at, "rgb": PALE}))
	e.later(1.6, func() -> void:
		e.flare(4, 0.5, 2.6, 0.8, {"at": heart, "a": 0.7, "add": 0.32, "c": "zite"})
		e.ground(2, 9.0, 1.2, {"hole": STONE, "add": 0.32, "c": "zite"}))
	for q2: Array in [[26.0, 0, 0.10, 3.0, 26.0], [12.0, 8, 0.22, 3.0, 26.0], [60.0, 8, 1.1, 45.0, 210.0]]:      # about him, and in the desert below
		e.emit(q2[0], q2[1], {"f": _somewhere.bind(e, q2[3], q2[4]), "secs": e.t + BACK - ANSWER + 1.0, "c": "gold", "wide": 0.3, "wild": 0.15, "up": 1.5 + 5.0 * float(q2[2]), "fall": -0.15, "life": 4.2, "s0": q2[2], "s1": 0.02, "add": 0.5})

## The front of its light on the land: from behind him over the sand, under his feet and on to the crystal. It is a great round about the Zite, and only its last part is seen.   {at: under the Zite, to: the crystal, t: until it is there}
func dawn_west(e: FxOne) -> void:
	e.unit = null
	e.k = 1.0
	var L := Vector2(e.to.x - e.at.x, e.to.z - e.at.z).length()
	var secs := e.num("t", 1.7)
	var q := _front(e, L + 60.0, "zite", 0.4)
	e.each(func(_dt: float) -> void:
		var u := e.t / secs
		_front_at(q, L - 420.0 * maxf(0.0, 1.0 - u) + 16.0 * maxf(0.0, u - 1.0), 18.0, 2.6, 1.25 * smoothstep(0.0, 0.25, u) * (1.0 - smoothstep(1.0, 1.4, u))))
	e.later(secs * 1.4, e.stop)

## A place on the ground round him, wherever he goes meanwhile, so near and so far.
func _somewhere(e: FxOne, near: float, far: float) -> Vector3:
	var m := Combat.hero.at if Combat.hero else e.at
	var a := randf() * TAU
	var r := near + (far - near) * sqrt(randf())
	var p := m + Vector3(sin(a) * r, 0, cos(a) * r)
	return Vector3(p.x, maxf(Fx.ground(p.x, p.z), World.floor_at(p.x, p.z, m.y + 1.0) if Fx.floor_ == null else -INF) + 0.1, p.z)

## 19: all of it comes home, quick from afar and slower and slower, and goes into the heart of the flower; it grows still, and almost dark.
func _comes_back(e: FxOne, heart: Vector3) -> void:
	_wave(e, 5.6, false)
	e.swarm(110, 1, 6.2, {"at": heart * 0.6, "r0": 34.0, "r1": 0.2, "ball": 0.16, "ease": -1.5, "turn": 1.1, "s0": 0.16, "s1": 0.03, "stretch": 1.6, "spread": 0.45, "c": "gold"})
	for i in 3: e.swarm(32, 8, 5.4, {"at": heart, "d": 0.4 * i, "r0": 14.0, "r1": 0.2, "ball": 0.4, "ease": -1.7, "turn": 2.4, "s0": 0.24, "s1": 0.05, "spin": 1.0, "spread": 0.4, "c": SCHOOLS[i]})
	e.flare(0, 5.0, 0.7, 6.6, {"at": heart, "a": 0.55, "add": 0.32, "c": "gold"})
	var core := e.flare(2, 0.5, 0.5, 0.0, {"at": heart, "turn": 0.5, "a": 0.9, "c": "gold", "go": 0.25})
	var t0 := e.t
	e.each(func(_dt: float) -> void:
		if e.t > FALLS + 0.5: return
		var beat := 0.0
		for b: float in BEATS: beat += exp(-pow((e.t - b) * 5.0, 2.0))
		FxOne.put(core, "F", Vector4(2, lerpf(0.15, 0.42, smoothstep(0.0, 5.0, e.t - t0)) + 0.20 * beat if e.t < FALLS else 0.0, 1.0, 0.5)))

## The heart beats: three times, and the third is the one.
func _beats(e: FxOne, heart: Vector3, i: int) -> void:
	e.flare(0, 0.8, 2.0 + 0.5 * i, 0.75, {"at": heart, "a": 0.6, "add": 0.32, "c": "gold"})
	_ring(e, 9.0 + 3.0 * i, 1.0, 1.6 + 0.5 * i)

## 26.7: and out of it falls something small, feathers of light about it. The morning comes back.
func _falls(e: FxOne, heart: Vector3) -> void:
	e.flare(1, 0.4, 2.6, 0.8, {"at": heart, "rays": 11.0, "turn": 0.3, "a": 0.8, "add": 0.32, "low": true, "c": "gold"})
	e.flare(4, 0.3, 1.8, 0.7, {"at": heart, "near": 0.3, "a": 0.7, "add": 0.32, "c": "gold"})
	e.swarm(48, 8, 3.2, {"at": heart, "r0": 0.2, "r1": 1.2, "fall": 0.9, "s0": 0.20, "s1": 0.04, "spin": 1.2, "spread": 0.6, "c": "gold"})
	e.swarm(20, 14, 6.5, {"at": heart, "r0": 0.4, "r1": 2.4, "fall": 0.17, "wob": 0.5, "s0": 0.24, "s1": 0.18, "spin": 0.7, "spread": 0.4, "c": "gold"})
	e.ground(0, 9.0, SECS - FALLS, {"hole": STONE, "a": 0.55, "add": 0.32, "c": "gold"})
	e.lamp(12.0, 2.6, SECS - FALLS - 3.0, {"at": heart, "c": "gold"})

## 33.3: it has never flown before, and now it does. Three bands go up out of the flower and round one another, fire, frost and thunder.
func _flies(e: FxOne, heart: Vector3) -> void:
	var t0 := e.t
	for i in 3: e.trail(1, 0.34, 1.7, {"c": SCHOOLS[i], "a": 1.0, "add": 0.4, "secs": t0 + 6.5, "f": func() -> Vector3:
		var u := clampf((e.t - t0) / 6.0, 0.0, 1.0)
		var a := TAU * i / 3.0 + u * 15.0
		return e.at + heart * 0.8 + Vector3(sin(a), 0, cos(a)) * (1.6 + 1.6 * u) + Vector3(0, 42.0 * pow(u, 1.5), 0)})
	e.beam(2, e.at + heart, e.at + Vector3.UP * 110.0, 0.8, 8.5, {"a": 0.7, "add": 0.32, "c": "gold"})
	for i in 2: e.later(0.01 + 0.6 * i, _ring.bind(e, 30.0 + 30.0 * i, 3.0 + 0.8 * i, 1.0))
	for i in 3: e.swarm(32, 8, 5.5, {"at": heart, "d": 0.25 * i, "r0": 0.5, "r1": 7.0, "ball": 0.4, "rise": 4.0, "fall": 0.35, "s0": 0.28, "s1": 0.05, "spin": 1.0, "spread": 0.35, "c": SCHOOLS[i]})
	e.swarm(20, 14, 8.0, {"at": heart * 1.8, "r0": 1.0, "r1": 5.0, "fall": 0.14, "wob": 0.6, "s0": 0.26, "s1": 0.18, "spin": 0.6, "spread": 0.4, "c": "gold"})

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

## Its first rounds, in the scene: a warm rim of light on it, a small sun behind it and glints that it leaves in the air, so that the eye finds it before a golden sky and on the stones. It wears off with the song.
func dawnling_first(e: FxOne) -> void:
	e.hold(1.5)
	Fx.coat(e.unit.node, "gold", 0.0, 0.0, 0.010)
	e.at_end(func() -> void: if e.unit: Fx.uncoat(e.unit.node))
	e.each(func(_dt: float) -> void: if Dawnling.it != e.unit: e.stop())
	e.flare(0, 1.5, 1.5, 0.0, {"on": "chest", "near": -0.6, "low": true, "a": 0.55, "add": 0.35})
	e.emit(16.0, 8, {"on": "chest", "wide": 0.25, "wild": 0.25, "fall": 0.35, "life": 1.3, "s0": 0.17, "s1": 0.03, "add": 0.35})
	e.lamp(3.5, 0.5, 0.0, {"on": "chest", "at": Vector3.ZERO})

## It is there: a small star that opens.
func dawnling_come(e: FxOne) -> void:
	_wings(e)
	e.flare(1, 0.2, 1.1, 0.35, {"near": 0.3, "rays": 9.0, "turn": 1.0})
	e.flare(4, 0.15, 0.9, 0.45, {"near": 0.2, "a": 0.8, "add": 0.35})
	e.swarm(20, 8, 1.1, {"r0": 0.1, "r1": 1.0, "rise": 0.3, "fall": 0.6, "turn": 1.5, "s0": 0.18, "s1": 0.03, "spin": 1.5, "spread": 0.3})
	e.swarm(12, 1, 0.5, {"r1": 1.3, "s0": 0.05, "s1": 0.015, "stretch": 1.6, "c": "gold"})
	e.lamp(4.0, 1.4, 0.6)

# ---- Sunfire: it turns into a dragon of flame

## where a flame stands on it: between which two bones and how far, how wide, how tall, so far out of its back (m). From its nape along the spine to a torch at the tail; then along the front of either wing
const BURNS := [["neck", "head", 0.3, 0.11, 0.20, 0.075], ["chest", "neck", 0.3, 0.13, 0.26, 0.10], ["spine", "chest", 0.4, 0.14, 0.29, 0.105], ["hips", "spine", 0.3, 0.13, 0.26, 0.10], ["tail1", "tail2", 0.2, 0.11, 0.22, 0.07], ["tail2", "tail3", 0.4, 0.10, 0.20, 0.055], ["tail4", "tail5", 0.2, 0.10, 0.20, 0.03], ["tail5", "tail5", 0.0, 0.16, 0.34, 0.0],
	["wingL", "tin1L", 0.45, 0.08, 0.15, 0.03], ["wingR", "tin1R", 0.45, 0.08, 0.15, 0.03], ["wingL", "tin1L", 0.95, 0.09, 0.19, 0.03], ["wingR", "tin1R", 0.95, 0.09, 0.19, 0.03]]
## Fire along its spine, its wings and its tail, embers behind it, a warm rim. Its face stays free: it is the same friendly little thing.  {unit}
func dawnling_sunfire_aura(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.45)
	var own: bool = e.unit != null and e.unit.spot("tail3").distance_to(e.unit.spot("no such bone")) > 0.05      # a figure without such bones burns about its middle
	var l: Array[FxOne.Part] = []
	for q: Array in BURNS: l.append(e.flame(q[3], q[4], 0.0, {"free": true, "cards": 3, "go": 0.4}))
	var u := {"was": Vector3.INF, "v": Vector3.ZERO, "back": Vector3.UP}
	var where := func(i: int) -> Vector3:
		var q: Array = BURNS[i]
		if own: return e.unit.spot(q[0]).lerp(e.unit.spot(q[1]), q[2]) + (u.back as Vector3) * float(q[5])
		return e.place("mid") + e._basis * Vector3([-0.3, 0.3, -0.5, 0.5][i - 8] if i > 7 else 0.0, 0.1, 0.3 - 0.12 * i if i < 8 else 0.0)
	e.each(func(dt: float) -> void:
		var c := e.place("mid")
		if u.was != Vector3.INF and dt > 0.0: u.v = (u.v as Vector3).lerp((c - (u.was as Vector3)) / dt, 1.0 - exp(-8.0 * dt))
		u.was = c
		if own:      # which way its back looks, however it hovers or banks: the flames stand on it, not in it
			var b := (e.unit.spot("neck") - e.unit.spot("hips")).cross(e.unit.spot("wingL") - e.unit.spot("wingR"))
			if b.length() > 0.001: u.back = b.normalized()
		var away: Vector3 = -(u.v as Vector3).limit_length(9.0) * 0.040      # the way it flies bends them
		for i in l.size():
			var q: Array = BURNS[i]
			var lean: Vector3 = away + (u.back as Vector3) * float(q[4]) * (0.45 if i < 7 else 0.0)
			RenderingServer.instance_set_transform(l[i].r, Transform3D(Basis.IDENTITY, where.call(i)))
			FxOne.put(l[i], "F", Vector4(q[3], q[4], lean.x, lean.z)))
	e.trail(0, 0.085, 0.36, {"f": where.bind(7), "a": 0.8})
	for i: int in [10, 11]:
		e.trail(1, 0.022, 0.20, {"f": where.bind(i), "a": 0.7})
		e.emit(9.0, 2, {"kinds": 2, "f": where.bind(i), "wide": 0.04, "life": 0.42, "s0": 0.12, "s1": 0.03, "wild": 0.15, "up": 0.35})
	e.emit(20.0, 1, {"f": func() -> Vector3: return where.call(randi() % 8), "wide": 0.06, "life": 1.1, "s0": 0.040, "s1": 0.010, "wild": 0.35, "up": 0.5, "fall": -0.3, "stretch": 0.6})
	e.emit(9.0, 2, {"kinds": 2, "f": where.bind(7), "wide": 0.06, "life": 0.6, "s0": 0.13, "s1": 0.03, "wild": 0.25, "up": 0.3})
	e.flare(0, 0.95, 0.95, 0.0, {"on": "mid", "near": -0.5, "low": true, "a": 0.40})
	e.lamp(5.0, 1.1, 0.0, {"on": "mid", "at": Vector3.ZERO})
	if e.unit and e.unit.node:
		Fx.coat(e.unit.node, "fire", 0.0, 0.03, 0.008)
		e.at_end(func() -> void: if e.unit: Fx.uncoat(e.unit.node))

## Whom it is at burns, for a whole boss's fight if need be: a few small flames low about him, one on his shoulder, no smoke and nothing before his face.  {unit}
func sunfire_burn_aura(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.5)
	var r := e.unit.r if e.unit else 0.5
	var s := clampf(sqrt(r / 0.5), 0.8, 2.4)
	for i in 4:
		var a := TAU * i / 4.0 + 0.7
		e.flame(0.24 * s, 0.40 * s * [1.0, 0.75, 0.9, 0.65][i], 0.0, {"on": "feet", "at": Vector3(sin(a), 0, cos(a)) * r * 0.85, "cards": 3})
	e.flame(0.17 * s, 0.28 * s, 0.0, {"on": "chest", "at": Vector3(r * 0.45, 0.12 * s, -0.05), "cards": 3, "a": 0.85})
	e.swarm(6, 1, -1.6, {"on": "feet", "r0": r * 0.6, "r1": r * 0.95, "ball": 0.0, "rise": 1.1 * s, "s0": 0.038, "s1": 0.010, "wob": 0.12})
	e.ground(0, r * 1.9, 0.0, {"on": "feet", "a": 0.35})
	e.lamp(3.5, 0.6, 0.0, {"on": "feet"})
