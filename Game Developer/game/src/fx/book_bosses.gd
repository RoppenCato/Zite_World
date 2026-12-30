class_name FxBosses
extends FxMobs
## The bosses' own. What they share with the mobs (a slam, a ring, a breath, a pool) is drawn as there, by its row in data/fx.json; here stands what fills a hall: lanes from wall to wall, the wave with its gap, the whirlpool,
## stars that fall, lances of night, a dome under which one lives. Curt's calls (src/mobs/boss.gd, src/mobs/bosses/) give the true places and sizes.

# ---------------------------------------------------------------- from wall to wall

## A whole lane at once, and it runs along it: what of: shells (fire bursts one after the other), snow, breath (dark fire), lances. {at: where it begins, yaw, long, wide}
func lane(e: FxOne) -> void:
	e.k = 1.0
	e.down()
	var L := e.num("long", 40.0)
	var w := e.num("wide", 4.0)
	var what: String = e.row.get("what", "breath")
	var n := clampi(int(L / maxf(3.6, w * 0.95)), 5, 13)
	var runs: float = {"shells": 0.55, "snow": 0.75, "breath": 0.5}.get(what, 0.28)
	var s := sqrt(w)
	match what:
		"shells":
			e.beam(5, _there(e, Vector3(0, 1.6, -4.0)), _there(e, Vector3(0, 0.8, L)), 0.10, 0.30, {"w1": 0.34})
			for i in n:
				var z := e.spot(w * 0.16 * sin(i * 2.3), (i + 0.5) * L / n)
				var d := runs * i / n
				e.flare(3, w * 0.20, w * 0.46, 0.50, {"at": z + Vector3(0, 0.8, 0), "d": d, "near": 0.3})
				e.ground(3, w * 0.46, 1.9, {"at": z, "d": d, "grow": 0.08})
				e.rock("rubble7", 0.42 * s, 1.0, {"at": z, "d": d, "out": 2.6, "up": 5.5, "fall": 13.0, "stone": "6e4a2c", "fire": 0.3})
				e.puff(6, 1.4, "4a4240", {"at": z + Vector3(0, 0.5, 0), "d": d + 0.08, "r1": w * 0.4, "rise": 1.7, "s0": 0.5, "s1": 1.4, "a": 0.5})
				e.swarm(12, 1, 0.7, {"at": z + Vector3(0, 0.6, 0), "d": d, "r0": 0.2, "r1": w * 0.5, "dir": Vector3.UP, "tight": 0.4, "rise": 1.8, "fall": 8.0, "s0": 0.09, "s1": 0.02, "stretch": 1.6})
				if i % 3 == 1: e.lamp(w * 2.6, 3.2, 0.35, {"at": z + Vector3(0, 1.0, 0), "d": d})
		"snow":
			for i in n:
				var z := e.spot(w * 0.14 * sin(i * 1.9), (i + 0.5) * L / n)
				var d := runs * i / n
				e.ground(4, w * 0.55, 2.6, {"at": z, "d": d, "grow": 0.14})
				e.puff(12, 1.35, "eef6ff", {"at": z + Vector3(0, 0.4, 0), "d": d, "r0": 0.3, "r1": w * 0.62, "dir": Vector3(0, 0.5, 1), "tight": 0.35, "rise": 1.1, "s0": 0.45 * s, "s1": 1.0 * s, "a": 0.6, "add": 0.08})
				if i % 2: e.swarm(12, 7, 1.5, {"at": z + Vector3(0, 1.2, 0), "d": d, "r0": w * 0.1, "r1": w * 0.55, "ball": 0.5, "fall": 1.0, "wob": 0.2, "s0": 0.15, "s1": 0.07})
				if i % 2 == 0: e.rock("rubble7", 0.55 * s, 0.9, {"at": z, "d": d, "out": 2.2, "up": 4.2, "fall": 11.0, "stone": "dcecff"})
				else: e.ice("crystals5", Vector3(0.9, 0.9, 0.9) * s * 0.7, 1.7, {"at": z, "d": d + 0.05, "quick": 0.1})
		"lances":
			for i in 3:
				var x := (i - 1) * w * 0.27
				var y := 1.1 + 0.35 * (i % 2)
				_lance(e, _there(e, Vector3(x, y, -5.0)), _there(e, Vector3(x, y * 0.7, L + 3.0)), 0.30, 0.05 * i, Vector3(0.55, 0.55, 5.0))
			e.ground(9, w * 0.44, 1.3, {"long": L, "grow": 0.30})
			for i in n:
				var z := e.spot(0, (i + 0.5) * L / n)
				e.mist(6, 0.9, {"at": z, "d": runs * i / n, "r1": w * 0.4, "ball": 0.2, "rise": 0.6, "s0": 0.4, "s1": 1.1, "a": 0.42, "add": 0.2})
				e.swarm(6, 8, 1.0, {"at": z + Vector3(0, 0.8, 0), "d": runs * i / n, "r0": 0.3, "r1": w * 0.45, "s0": 0.24, "s1": 0.05})
			e.lamp(w * 3.4, 2.0, 0.6, {"at": Vector3(0, 1.2, L * 0.35)})
			e.lamp(w * 3.4, 2.0, 0.6, {"at": Vector3(0, 1.2, L * 0.7), "d": 0.15})
		_:
			e.ground(9, w * 0.47, 2.2, {"long": L, "grow": 0.55})
			for i in n:
				var z := e.spot(w * 0.20 * sin(i * 2.6), (i + 0.5) * L / n)
				var d := runs * i / n
				e.flame(w * 0.42, w * (0.55 + 0.25 * _dice(i)), 1.0, {"at": z, "d": d, "cards": 5 if i % 2 else 3})
				e.mist(6, 1.2, {"at": z + Vector3(0, 0.6, 0), "d": d, "r1": w * 0.45, "rise": 1.5, "s0": 0.6, "s1": 1.5, "a": 0.4, "add": 0.2})
				e.swarm(12, 1, 0.9, {"at": z + Vector3(0, 0.4, 0), "d": d, "r0": 0.2, "r1": w * 0.4, "ball": 0.1, "rise": 3.6, "s0": 0.09, "s1": 0.02, "stretch": 1.2})
				if i % 3 == 1: e.lamp(w * 2.4, 2.4, 0.7, {"at": z + Vector3(0, 1.2, 0), "d": d})

## Something long and sharp that shoots from here to there, light behind it.
func _lance(e: FxOne, a: Vector3, b: Vector3, secs: float, d: float, size: Vector3) -> void:
	var q := e.ice("spear", size, d + secs, {"free": true, "there": true})
	var turn := Basis.looking_at(-(b - a).normalized(), Vector3.UP) * Basis.from_scale(size)
	RenderingServer.instance_set_transform(q.r, Transform3D(turn, a - Vector3(0, 200, 0)))
	e.each(func(_dt: float) -> void: if e.t >= d and e.t < d + secs: RenderingServer.instance_set_transform(q.r, Transform3D(turn, a.lerp(b, (e.t - d) / secs))))
	_streak(e, a, b, secs, d, size.x)
## Only the light of it.
func _streak(e: FxOne, a: Vector3, b: Vector3, secs: float, d: float, w: float) -> void:
	var one := a + (b - a).normalized() * 0.1
	var glow := e.beam(1, a, one, w * 2.6, d + secs + 0.2, {"a": 0.6})
	var line := e.beam(0, a, one, w * 0.5, d + secs + 0.2, {"a": 0.7, "flow": 2.0})
	var L := a.distance_to(b)
	e.each(func(_dt: float) -> void:
		if e.t < d or e.t > d + secs + 0.2: return
		var u := minf((e.t - d) / secs, 1.0)
		var back := a.lerp(b, maxf(0.0, u - minf(0.8, 12.0 / L)))
		e.span(glow, back, a.lerp(b, u), w * 0.4, w * 2.6)
		e.span(line, back, a.lerp(b, u), 0.02, w * 0.6))

## The wave over the whole of the rock: it stands as broad as it is told, and beside it is the gap. {at, yaw, wide, t}; moved by move().
func thalassor_tidal_wave_wave(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.6)
	e._held = true
	var w := e.num("wide", 14.0)
	var n := maxi(1, roundi(w / 5.5))
	var part := w / n
	var h := 3.6
	for i in n:
		var x := -w * 0.5 + (i + 0.5) * part
		var y := 1.0 + 0.10 * sin(i * 2.2)
		e.shell("wave", 5, Vector3(part * 0.56, h * y, h * 0.85), 0.0, {"at": Vector3(x, 0, 0.25 * sin(i * 1.7)), "fine": 2.0, "flow": 1.3, "foot": 0.02, "top": 0.10, "s0": 0.1, "go": 0.5})
		e.shell("wave", 5, Vector3(part * 0.56, h * 0.62 * y, h * 0.75), 0.0, {"at": Vector3(x, 0, -h * 0.55), "fine": 2.6, "flow": 1.6, "foot": 0.02, "top": 0.10, "s0": 0.1, "a": 0.8, "go": 0.5})
	# pillars of spray at both its ends: there it ends, and there one may stand
	for side: float in [-1.0, 1.0]:
		e.emit(46.0, 4, {"at": Vector3(side * w * 0.49, h * 0.45, 0), "kinds": 2, "life": 0.8, "s0": 0.35, "s1": 1.0, "wide": 0.5, "wild": 0.9, "up": 2.2, "fall": 4.0, "a": 0.6, "add": 0.4})
		e.emit(24.0, 1, {"at": Vector3(side * w * 0.49, h * 0.3, 0), "life": 0.6, "s0": 0.09, "s1": 0.02, "wild": 1.4, "up": 4.5, "fall": 9.0, "stretch": 1.4, "of": 0})
	e.each(func(dt: float) -> void:
		if e.over < INF: return
		for i in int(26.0 * w * 0.4 * dt + randf()):
			var p := _there(e, Vector3(randf_range(-w, w) * 0.5, h * randf_range(0.75, 1.05), h * 0.25))
			e.fx.mote(p, e._basis * Vector3(randf() - 0.5, randf() * 2.6, 5.0 + randf() * 5.0), Color(0.8, 0.97, 1.0, 0.55), 4 + i % 2, 0.9, 0.30, 1.0, 6.0, 0.8, 0.35)
			e.fx.mote(p, e._basis * Vector3(randf_range(-1.5, 1.5), randf() * 4.0, 7.0 + randf() * 6.0), Color(0.75, 0.97, 1.0, 0.9), 12, 0.8, 0.12, 0.05, 11.0, 0.4, 0.3))
	var u := {"last": e.at}
	e.each(func(_dt: float) -> void:      # the rock is wet behind it
		if e.over < INF or e.at.distance_to(u.last) < 3.6: return
		u.last = e.at
		for i in n: e.ground(6, part * 0.62, 1.1, {"at": e.spot(-w * 0.5 + (i + 0.5) * part, -2.5), "fix": true, "grow": 0.1, "a": 0.5, "add": 0.3}))
	e.lamp(w * 0.9, 1.6, 0.0, {"at": Vector3(0, h, 2.0)})

## It turns, and draws one in; its heart is what drowns (3.4 m, told as every danger is). {at, r, t}
func thalassor_whirlpool_lie(e: FxOne) -> void:
	var r := e.wide(13.0)
	e.hold(0.8)
	e.ground(6, r * 0.42, 0.0, {"grow": 0.8, "a": 0.8, "add": 0.15})
	e.ground(10, r, 0.0, {"turn": 1.3, "a": 0.75, "grow": 0.8})
	e.ground(10, r * 0.36, 0.0, {"turn": 2.4, "over": true, "grow": 0.5})
	e.swarm(72, 1, -1.5, {"at": Vector3(0, 0.15, 0), "r0": r, "r1": r * 0.12, "ball": 0.0, "turn": 5.5, "ease": -1.3, "s0": 0.09, "s1": 0.05, "stretch": 1.6})
	e.swarm(20, 4, -1.7, {"at": Vector3(0, 0.15, 0), "kinds": 2.0, "r0": r * 0.9, "r1": r * 0.15, "ball": 0.0, "turn": 5.0, "ease": -1.2, "s0": 0.9, "s1": 0.4, "a": 0.4, "add": 0.4, "smoke": true})
	e.shell("horn", 3, Vector3(2.4, 3.2, 2.4), 0.0, {"flow": 2.4, "fine": 3.0, "twist": 1.8, "swell": 0.15, "s0": 0.2, "top": 0.5, "a": 0.7})
	e.keep(Fx.mark("circle", {"at": e.at, "r": 3.4}))
	e.lamp(9.0, 1.4, 0.0, {"at": Vector3(0, 1.5, 0)})

## He comes down through the nest along a line, and the storm with him. {at: its middle, from, to, long, wide, t}
func vyrathax_dive(e: FxOne) -> void:
	e.unit = null
	e.k = 1.0
	e.at = e.from
	e.down()
	var L := e.num("long", 44.0)
	var w := e.num("wide", 5.0)
	var secs := e.num("t", 0.6) + 0.35
	e.ground(9, w * 0.46, 1.7, {"long": L, "grow": secs * 1.3})
	var n := 10
	for i in n:
		var z := e.spot(0.0, (i + 0.5) * L / n)
		var d := secs * (i + 0.5) / n
		var g := _there(e, z)
		var x := w * 0.40 * (1.0 if i % 2 else -1.0)
		e.bolt(g + Vector3(0, 5.5, 0), _there(e, e.spot(x, (i + 0.9) * L / n)), 0.045, 0.22, {"d": d, "wild": 0.10, "rate": 20.0, "run": 0.02})
		e.puff(12, 1.1, "c8c4d4", {"at": z, "d": d, "r0": 0.4, "r1": w * 0.75, "ball": 0.06, "rise": 0.8, "s0": 0.45, "s1": 1.3, "a": 0.45})
		e.swarm(12, 15, 0.4, {"at": z, "d": d, "r0": 0.4, "r1": w * 0.45, "ball": 0.2, "s0": 0.4, "s1": 0.25, "spin": 5.0})
		if i % 3 == 1: e.lamp(12.0, 3.6, 0.3, {"at": z + Vector3(0, 2.0, 0), "d": d})
	for side: float in [-1.0, 1.0]: _streak(e, _there(e, Vector3(side * w * 0.45, 1.6, 0)), _there(e, Vector3(side * w * 0.45, 1.6, L)), secs, 0.0, 0.35)

# ---------------------------------------------------------------- out of the sky

## A star, a burning stone, a comb of honey: what falls. {from, to, t, scale}
func comet(e: FxOne) -> void:
	var big := clampf(e.num("scale", 1.0), 1.0, 3.0)
	e.k = 1.0 + (big - 1.0) * 0.6
	var g := e.to
	e.fly(20.0, 0.0)
	var of := _of(e)
	var s := e.style()
	e.flare(0, 1.5, 1.5, 0.0, {"a": 0.6, "go": 0.06})
	e.flare(1, 1.15, 1.15, 0.0, {"turn": 2.2, "go": 0.05, "rays": 7.0})
	if of == "fire": e.rock("rock", 0.48, 0.0, {"stone": "4a3028", "fire": 1.0, "turn": Vector2(3.0, 2.0), "go": 0.02})
	else: e.flare(2, 0.42, 0.42, 0.0, {"turn": 3.0, "go": 0.05})
	e.trail(0 if of in ["fire", "dark"] else 1, 0.75, 0.42)
	e.trail(1, 0.20, 0.62, {"at": Vector3(0.25, 0.1, 0)})
	e.trail(1, 0.16, 0.55, {"at": Vector3(-0.28, -0.1, 0)})
	e.emit(54.0, s.bit, {"kinds": s.kinds, "life": 0.9, "s0": 0.24, "s1": 0.05, "wild": 0.9, "wide": 0.3})
	e.emit(30.0, 1, {"life": 0.6, "s0": 0.08, "s1": 0.02, "wild": 2.2, "stretch": 1.5, "of": 0})
	e.lamp(9.0, 2.6, 0.0, {"at": Vector3.ZERO})
	e.keep(Fx.play("comet_sign", {"at": g, "t": e.flight, "school": e.school, "scale": e.k}))
## Its light comes before it, on the ground.
func comet_sign(e: FxOne) -> void:
	var secs := e.num("t", 1.0)
	e.ground(0, 2.6, secs + 0.05, {"a": 0.5})
	e.ground(11, 2.4, secs + 0.05, {"grow": secs, "a": 0.6})

func zithrael_falling_sky(e: FxOne) -> void:
	var r := e.wide(3.4)
	_breaks(e, r)
	var s := sqrt(r)
	e.flare(1, 0.6 * s, 2.0 * s, 0.24, {"at": Vector3(0, 0.6 * s, 0), "near": 0.6, "rays": 9.0, "hot": 1.8})
	e.swarm(20, 8, 1.5, {"at": Vector3(0, 0.4, 0), "r0": 0.3, "r1": r * 0.95, "rise": 1.5, "s0": 0.30, "s1": 0.05, "spin": 1.5, "spread": 0.35})
	e.ground(1, r * 0.9, 1.5, {"which": 7, "grow": 0.12, "a": 0.7})
	if r > 6.0:      # the great one
		e.beam(2, e.at, e.at + Vector3(0, 34, 0), 2.2, 0.8, {"a": 0.6})
		e.shell("dome", 0, Vector3(r * 1.15, r * 0.6, r * 1.15), 0.6, {"s0": 0.1, "s1": 1.0, "rim": 2.2, "a": 0.5})
		e.rock("rubble20", r * 0.34, 1.5, {"out": 6.0, "up": 9.0, "fall": 15.0, "stone": "3c3454", "fire": 0.0})
		for i in 2: e.ground(2, r * 1.25, 0.7, {"d": 0.12 * (i + 1), "a": 0.7})
		e.ground(5, r, 3.4, {"grow": 0.12})

# ---------------------------------------------------------------- one by one

## King Gloop falls into three, or flows together.  {at, r}
func gloop_burst(e: FxOne) -> void:
	var r := maxf(3.0, e.wide(4.2))
	_breaks(e, r)
	e.flare(7, r * 0.2, r * 0.55, 0.4, {"at": Vector3(0, r * 0.35, 0), "turn": 3.0})
	e.bits(48, 12, 1.1, "7ce86a", {"at": Vector3(0, r * 0.3, 0), "r1": r * 1.3, "dir": Vector3.UP, "tight": 0.25, "fall": 10.0, "s0": 0.42, "s1": 0.22, "add": 0.2})
	for i in 7:
		var p := _round(i, 7, r * lerpf(0.9, 1.4, _dice(i)))
		e.ground(6, r * 0.16, 2.2, {"at": e.spot(p.x, p.z), "d": 0.3 + 0.1 * _dice(i), "grow": 0.1, "add": 0.12})

## A stone post of the arena goes to pieces.  {at, r}
func breaks_up(e: FxOne) -> void:
	e.k = 1.0
	e.rock("rubble20", 0.9, 1.3, {"out": 3.6, "up": 5.0, "fall": 12.0, "stone": "8a8076"})
	e.rock("rubble12", 0.6, 1.1, {"out": 2.0, "up": 3.0, "fall": 12.0, "stone": "6e665e"})
	e.puff(32, 1.7, "c0b09a", {"r0": 0.3, "r1": 2.8, "ball": 0.4, "rise": 0.8, "s0": 0.6, "s1": 1.8, "a": 0.6})
	e.ground(2, 3.6, 0.5, {"at": e.foot(), "c": "physical", "a": 0.8})
	e.ground(5, 2.6, 2.4, {"at": e.foot(), "c": "earth", "grow": 0.08})

## An egg opens.
func vexweave_eggs_hatch(e: FxOne) -> void:
	e.wide(1.0)
	e.shell("horn", 5, Vector3(0.9, 0.8, 0.9), 0.45, {"s0": 0.3, "s1": 1.2, "top": 0.7})
	e.swarm(32, 12, 0.8, {"at": Vector3(0, 0.6, 0), "r1": 1.7, "dir": Vector3.UP, "tight": 0.4, "fall": 9.0, "s0": 0.17, "s1": 0.08, "add": 0.2})
	e.swarm(20, 1, 0.8, {"at": Vector3(0, 0.6, 0), "c": "silk", "r1": 1.8, "s0": 0.05, "s1": 0.03, "stretch": 2.4, "fall": 3.0})
	e.puff(12, 0.9, "eef0f4", {"at": Vector3(0, 0.5, 0), "r1": 1.2, "s0": 0.3, "s1": 0.8, "a": 0.5})
	e.ground(6, 1.5, 1.9, {"grow": 0.12, "add": 0.12})
	e.lamp(6.0, 2.0, 0.4)

## A line of web is drawn through the hall, and stays.  {at, yaw, long, wide, from, to, t}
func vexweave_web_lines(e: FxOne) -> void:
	e.k = 1.0
	var a := e.from + Vector3(0, 1.2, 0)
	var b := e.to + Vector3(0, 1.2, 0)
	for i in 3: _lance(e, a + Vector3(0, 0.4 * i, 0), b + Vector3(0, 0.3 * i, 0), 0.26, 0.04 * i, Vector3(0.10, 0.10, 2.0))
	e.at = (a + b) * 0.5
	e.down()
	var L := e.num("long", 30.0)
	for i in 6: e.puff(6, 0.8, "eef0f4", {"at": e.spot(0, L * ((i + 0.5) / 6.0 - 0.5)), "d": 0.04 * i, "r1": 0.9, "ball": 0.2, "rise": 0.4, "s0": 0.25, "s1": 0.7, "a": 0.4})
func vexweave_web_lines_lie(e: FxOne) -> void:
	e.k = 1.0
	e.down()
	e.hold(0.6)
	var L := e.num("long", 30.0)
	var w := e.num("wide", 1.2)
	var n := maxi(3, int(L / 4.0))
	e.ground(9, w * 0.55, 0.0, {"long": L, "grow": 0.4, "a": 0.42})
	for i in n:      # threads that sag from post to post, two and two crossed
		var z0 := i * L / n
		var z1 := (i + 1) * L / n
		for side: float in [-1.0, 1.0]:
			var x0 := side * w * 0.42 * (1.0 if i % 2 else 0.5)
			e.beam(4, _there(e, e.spot(x0, z0)) + Vector3(0, 0.30, 0), _there(e, e.spot(-x0 * 0.7, z1)) + Vector3(0, 0.30, 0), 0.028, 0.0, {"wave": 0.14, "go": 0.5})
		e.ground(7, w * (0.95 + 0.35 * _dice(i)), 0.0, {"at": e.spot(w * 0.25 * sin(i * 2.4), (z0 + z1) * 0.5), "grow": 0.3, "a": 0.95})

## Frost that shoots out along a line and stands there.  {at, yaw, long, wide, from: his mouth}
func frost_line(e: FxOne) -> void:
	e.k = 1.0
	e.down()
	var L := e.num("long", 24.0)
	var w := e.num("wide", 2.2)
	var a := e.from if e.o.has("from") else _there(e, Vector3(0, 1.6, 0))
	var b := _there(e, e.spot(0, L)) + Vector3(0, 0.4, 0)
	e.beam(0, a, b, 0.25, 0.42, {"w1": w * 0.42, "flow": 2.6})
	e.beam(1, a, b, 0.5, 0.5, {"w1": w * 0.8, "a": 0.55})
	e.ground(9, w * 0.5, 1.9, {"long": L, "grow": 0.22})
	var n := maxi(4, int(L / 2.4))
	for i in n:
		var z := e.spot(w * 0.2 * sin(i * 2.4), (i + 0.7) * L / n)
		var d := 0.05 + 0.22 * i / n
		e.ice("crystals5" if i % 2 else "crystals9", Vector3(0.8, 0.9 + 0.7 * _dice(i), 0.8) * w * 0.42, 1.5, {"at": z, "d": d, "quick": 0.08})
		if i % 2 == 0: e.mist(6, 1.1, {"at": z, "d": d, "r1": w * 0.6, "ball": 0.2, "rise": 0.7, "s0": 0.35, "s1": 1.0, "a": 0.36})
	e.lamp(12.0, 2.8, 0.45, {"at": Vector3(0, 1.2, L * 0.4)})

## A great lance of ice, one of a fan.  {from, to, t}
func isolde_frost_lances_fly(e: FxOne) -> void:
	e.k = 1.0
	var a := e.from
	var b := e.to
	var secs := e.num("t", 0.35)
	e.at = a
	_lance(e, a, b, secs, 0.0, Vector3(0.42, 0.42, 2.6))
	e.flare(1, 0.4, 1.3, 0.18, {"near": 0.2})
	var L := a.distance_to(b)
	for i in 5:
		var p := a.lerp(b, (i + 1.0) / 5.0)
		var z := e._basis.inverse() * (Vector3(p.x, Fx.ground(p.x, p.z), p.z) - e.at)
		e.ground(4, 0.95, 1.5, {"at": z, "d": secs * (i + 1.0) / 5.0, "grow": 0.1, "a": 0.8})
		e.ice("crystals5", Vector3(0.6, 0.6, 0.6), 1.0, {"at": z, "d": secs * (i + 1.0) / 5.0, "quick": 0.08})
		e.swarm(6, 6, 0.6, {"at": z + Vector3(0, 0.6, 0), "d": secs * (i + 1.0) / 5.0, "r1": 1.1, "s0": 0.16, "s1": 0.05, "fall": 5.0, "spin": 4.0})
	e.lamp(9.0, 2.4, 0.3, {"at": Vector3(0, 0, L * 0.3)})

## Ice that grows over the floor: as Lies tells it, 0.6 m a second up to 8.  {at, r, t}
func isolde_ice_floor_lie(e: FxOne) -> void:
	var r := e.wide(3.0)
	e.hold(1.2)
	var q := e.ground(4, 8.0, 0.0, {"grow": 0.05})
	var rim := e.ground(0, 9.0, 0.0, {"a": 0.35})
	var u := {"n": 0.0}
	var size := func() -> float: return minf(8.0, r + 0.6 * e.t)
	e.each(func(dt: float) -> void:
		var now: float = size.call()
		FxOne.put(q, "H", Vector4(now, 6.4, now, 0.0))
		FxOne.put(rim, "H", Vector4(now * 1.2, 6.4, now * 1.2, 0.0))
		if e.over < INF: return
		u.n += dt / (0.5 if now < 8.0 else 1.6)
		if u.n < 1.0: return
		u.n = 0.0
		var a := randf() * TAU
		e.ice("crystals5", Vector3.ONE * randf_range(0.5, 0.95), 2.4, {"at": e.spot(sin(a) * now * 0.93, cos(a) * now * 0.93), "quick": 0.4}))
	e.mist(20, -2.4, {"r0": 0.4, "r1": 3.6, "ball": 0.0, "rise": 0.35, "turn": 0.5, "s0": 0.5, "s1": 1.3, "a": 0.2})
	e.swarm(20, 8, -1.7, {"at": Vector3(0, 0.1, 0), "r0": 0.4, "r1": 4.0, "ball": 0.0, "rise": 0.4, "s0": 0.17, "s1": 0.03})
	e.lamp(12.0, 0.9, 0.0)

## Ice closes over a place.  {at, r}
func isolde_ice_tomb(e: FxOne) -> void:
	var r := e.wide(2.6)
	_breaks(e, r)
	e.ice("crystals16", Vector3(r * 0.5, r * 1.25, r * 0.5), 1.4, {"quick": 0.12, "spread": 0.04})
	for i in 7: e.ice("spear", Vector3(0.45, 0.45, 1.6), 1.2, {"at": _round(i, 7, r * 0.75) + Vector3(0, 0.3, 0), "tilt": Vector3(-1.05, TAU * i / 7.0 + PI, 0), "d": 0.03 * i, "there": true})
	e.shell("gem", 0, Vector3(1.5, 1.9, 1.5), 1.0, {"at": Vector3(0, 1.3, 0), "s0": 1.5, "s1": 1.0, "rim": 2.2, "a": 0.6})

## His axe turns through the air.  {from, to, t}
func hrimgar_axe_throw_fly(e: FxOne) -> void:
	e.k = 1.0
	e.fly(40.0, 0.0)
	var l: Array = []
	for i in 2: l.append(e.ice("blade", Vector3.ONE * 2.4, 0.0, {"free": true, "there": true, "within": 1.2, "go": 0.05}))
	e.flare(0, 2.2, 2.2, 0.0, {"a": 0.55, "go": 0.1})
	for i in 2: e.trail(1, 0.42, 0.34, {"f": func() -> Vector3: return e.at + Vector3(sin(e.t * 26.0 + PI * i), 0.0, cos(e.t * 26.0 + PI * i)) * 1.9})
	e.each(func(_dt: float) -> void:
		for i in 2:
			var b := Basis(Vector3.UP, e.t * 26.0 + PI * i) * Basis(Vector3.RIGHT, PI / 2.0) * Basis.from_scale(Vector3.ONE * 2.4)
			RenderingServer.instance_set_transform((l[i] as FxOne.Part).r, Transform3D(b, e.at)))
	e.emit(60.0, 7, {"life": 0.9, "s0": 0.16, "s1": 0.05, "wide": 1.0, "wild": 1.5, "fall": 2.0})
	e.emit(30.0, 4, {"kinds": 2, "life": 0.8, "s0": 0.4, "s1": 1.0, "wide": 0.8, "wild": 0.6, "a": 0.3, "add": 0.4})
	e.lamp(10.0, 2.2, 0.0, {"at": Vector3.ZERO})

## The hook flies out on its chain and comes back.  {from, to, at, yaw, long}
func dreadmoor_pistol_hook(e: FxOne) -> void:
	e.k = 1.0
	var a := e.from
	var b := e.to
	var chain := e.beam(4, a, a, 0.05, 0.75, {"c": "steel", "wave": 0.10})
	var glow := e.beam(1, a, a, 0.35, 0.75, {"a": 0.5})
	var head := e.flare(1, 0.5, 0.5, 0.75, {"free": true, "turn": 8.0, "c": "steel"})
	e.each(func(_dt: float) -> void:
		if e.t > 0.72: return
		var u := minf(e.t / 0.16, 1.0) if e.t < 0.24 else maxf(0.0, 1.0 - (e.t - 0.24) / 0.46)
		var p := a.lerp(b, u)
		e.span(chain, a, p, 0.05, 0.06)
		e.span(glow, a, p, 0.2, 0.4)
		RenderingServer.instance_set_transform(head.r, Transform3D(Basis.IDENTITY, p)))
	Fx.light(a.lerp(b, 0.5), Color("8fc0ff"), 2.0, 9.0, 0.4)

## The stars go out: over the arena stands a night of its own as long as he gathers it.  {unit, t}
func nyxaroth_darkness_cast(e: FxOne) -> void:
	var secs := e.num("t", 4.0)
	e.k = 1.0
	e.hold(0.8)
	e.later(secs, e.stop)
	e.shell("dome", 6, Vector3(44.0, 34.0, 44.0), 0.0, {"on": "feet", "s0": 1.0, "a": 0.72, "fine": 3.0, "rim": 1.4, "foot": 0.05, "top": 0.01, "go": 1.0, "turns": false})
	e.ground(1, 9.0, 0.0, {"on": "feet", "which": 7, "grow": secs, "turn": 0.4})
	for i in 2: e.swarm(48, 1, -1.1, {"on": "mid", "r0": 14.0, "r1": 0.6, "ball": 0.15, "ease": -1.8, "turn": 1.6, "s0": 0.12, "s1": 0.03, "stretch": 1.6})
	e.swarm(32, 2, -1.2, {"on": "feet", "kinds": 2.0, "r0": 2.6, "r1": 3.6, "ball": 0.0, "rise": 5.0, "turn": 1.5, "s0": 0.9, "s1": 0.3})
	var core := e.flare(2, 0.5, 0.5, 0.0, {"on": "mouth", "turn": 2.0})
	var halo := e.flare(0, 2.0, 2.0, 0.0, {"on": "mouth"})
	e.each(func(_dt: float) -> void:
		var u := minf(e.t / secs, 1.0)
		FxOne.put(core, "F", Vector4(2, 0.3 + 1.1 * u, 1.0, 2.0))
		FxOne.put(halo, "F", Vector4(0, 1.2 + 3.0 * u, 1.0, 0.0)))
	e.lamp(16.0, 2.2, 0.0, {"on": "mouth", "at": Vector3.ZERO})
## Here one lives: a pale dome that nobody can take for a danger.  {at, r, t}
func nyxaroth_darkness_safe(e: FxOne) -> void:
	var r := e.wide(4.0)
	e.hold(0.5)
	e.shell("dome", 0, Vector3(r, r * 0.85, r), 0.0, {"rim": 2.0, "fine": 1.4, "flow": 0.5, "a": 0.5, "s0": 0.2})
	e.ground(1, r, 0.0, {"which": 5, "grow": 0.5, "turn": 0.4})
	e.ground(0, r * 1.15, 0.0, {"a": 0.8})
	e.beam(2, e.at, e.at + Vector3(0, 16, 0), 1.3, 0.0, {"a": 0.5, "go": 0.5})
	e.swarm(20, 0, -1.8, {"r0": r * 0.3, "r1": r * 0.9, "ball": 0.0, "rise": 2.4, "s0": 0.12, "s1": 0.03, "wob": 0.1})
	e.lamp(r * 3.0, 2.8, 0.0, {"at": Vector3(0, 2.0, 0)})
## And then it breaks over everything else.  {at, r, safe: [places]}
func nyxaroth_darkness(e: FxOne) -> void:
	var r := e.wide(26.0)
	var safe: Array = e.o.get("safe", [])
	var n := 34
	for i in n:
		var l := r * sqrt((i + 0.5) / n)
		var a := i * 2.39996
		var z := e.spot(sin(a) * l, cos(a) * l)
		var g := _there(e, z)
		if safe.any(func(q: Vector3) -> bool: return Vector2(q.x - g.x, q.z - g.z).length() < 6.4): continue
		var d := 0.22 * l / r
		if i % 2 == 0: e.flame(2.6, 4.2 + 2.0 * _dice(i), 1.0, {"at": z, "d": d, "cards": 5})
		else: e.flare(3, 0.9, 2.2, 0.7, {"at": z + Vector3(0, 1.3, 0), "d": d})
		e.ground(3, 3.0, 1.8, {"at": z, "d": d, "grow": 0.12})
	for i in 2: e.swarm(110, 1, 1.1, {"at": Vector3(0, 0.5, 0), "r0": 2.0, "r1": r, "ball": 0.03, "rise": 5.0 + 3.0 * i, "s0": 0.14, "s1": 0.03, "stretch": 1.6})
	e.mist(48, 1.7, {"at": Vector3(0, 0.6, 0), "r0": 2.0, "r1": r, "ball": 0.02, "rise": 1.6, "s0": 1.2, "s1": 3.0, "a": 0.4, "add": 0.15})
	e.lamp(26.0, 3.0, 0.7, {"at": Vector3(0, 4.0, 0)})
## Before him the wind of a wing.  {at, yaw, wide, r}
func nyxaroth_wing_gust(e: FxOne) -> void:
	var r := e.wide(20.0)
	var a := e.num("wide", 1.5) * 0.5
	for i in 2: e.slash(-a, a, r * 0.13, r * 0.30, 0.7, {"at": Vector3(0, 0.5 + 0.9 * i, 0.5), "d": 0.12 * i, "run": 0.35, "tail": 1.6, "grows": 3.2, "tilt": Vector3(0, 0, 0.10 * (i - 0.5)), "a": 0.45})
	for i in 2: e.puff(32, 1.2, "d8d8e0", {"at": Vector3(0, 0.5, 0.5), "d": 0.10 * i, "r0": 1.0, "r1": r * (0.7 + 0.25 * i), "dir": Vector3(0, 0.10, 1), "tight": 1.0 - a / 1.7, "ball": 0.3, "rise": 0.8, "s0": 0.5, "s1": 1.9, "a": 0.30})
	e.swarm(72, 1, 0.7, {"at": Vector3(0, 1.0, 0.5), "r0": 1.0, "r1": r * 1.1, "dir": Vector3(0, 0.05, 1), "tight": 1.0 - a / 1.7, "ball": 0.2, "s0": 0.10, "s1": 0.05, "stretch": 2.6})
	e.bits(32, 10, 1.3, "8a8a5a", {"at": Vector3(0, 0.4, 1.0), "r0": 1.0, "r1": r, "dir": Vector3(0, 0.15, 1), "tight": 1.0 - a / 1.7, "ball": 0.2, "fall": 1.5, "s0": 0.16, "s1": 0.12})

## A cleave of the King: a crescent of night as far as it cuts, and the floor opens under it.  {at, yaw, wide, r, n}
func zithrael_great_cleave(e: FxOne) -> void:
	sweep(e)
	var r := e.num("r", 7.0)
	var a := clampf(e.num("wide", 2.0) * 0.5, 0.3, PI)
	var n := clampi(int(a * 2.2), 2, 7)
	for i in n:
		var b := lerpf(-a, a, (i + 0.5) / n)
		e.ground(5, r * 0.30, 2.0, {"at": e.spot(sin(b) * r * 0.64, cos(b) * r * 0.64), "grow": 0.08, "d": 0.03 * i})
	e.swarm(20, 8, 1.0, {"at": Vector3(0, 0.8, 0), "r0": r * 0.4, "r1": r * 0.95, "ball": 0.1, "s0": 0.28, "s1": 0.05, "spin": 1.5, "spread": 0.2})
## A blade of night that runs from his sword; moved by move().  {at, r, t}
func zithrael_sword_wave_fly(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.25)
	e._held = true
	e._looks = true
	var up := Vector3(0, 1.5, 0)
	e.flare(0, 2.4, 2.4, 0.0, {"at": up, "a": 0.6, "go": 0.15})
	var l: Array[FxOne.Part] = []
	for i in 3: l.append(e.flare(6, 2.0 - 0.25 * i, 2.0 - 0.25 * i, 0.0, {"at": up + Vector3(0, 0, -0.55 * i), "tall": 1.15, "hot": 1.15 - 0.2 * i, "a": 1.0 - 0.28 * i, "go": 0.2}))
	e.each(func(_dt: float) -> void:      # its back is turned the way it goes, from wherever one looks
		var c := e.fx.get_viewport().get_camera_3d()
		var side := 0.5 if c and c.global_basis.x.dot(e._basis.z) >= 0.0 else 0.0
		for q in l: FxOne.put(q, "G", Vector4(side, 0.0, 1.15, 9.0)))
	for h: float in [-1.5, 0.0, 1.5]: e.trail(1, 0.30, 0.22, {"at": up + Vector3(0, h, -0.3 * absf(h))})
	e.trail(0, 0.9, 0.42, {"at": up + Vector3(0, -0.9, -0.6)})
	e.emit(50.0, 8, {"at": up, "life": 0.6, "s0": 0.24, "s1": 0.04, "wide": 0.7, "wild": 1.0})
	e.emit(40.0, 2, {"at": Vector3(0, 0.3, -0.4), "kinds": 2, "life": 0.6, "s0": 0.4, "s1": 0.1, "wide": 0.4, "wild": 0.6, "up": 1.4})
	_leaves_track(e, 3, 0.95, 1.2)
	e.lamp(9.0, 2.2, 0.0, {"at": up})

# ---------------------------------------------------------------- how they come, how they change

## A boss wakes, and nothing stands before him: the light runs out over the ground from his feet, sparks no higher than his knee, dust to his two sides, and a thin rim of light behind him. Over in 1.2 s.  {at, r: his breadth, school}
func boss_enter(e: FxOne) -> void:
	var b := e.num("r", 4.0) * 0.5
	var r := clampf(e.wide(4.0) * 1.3, 4.0, 13.0)
	var he := e.who()
	var tall: float = he.tall if he else b * 2.6
	var knee := clampf(tall * 0.16, 0.45, 1.4)
	var dust: String = {"frost": "e6f2fc", "water": "cfe4ea", "shadow": "8f86b8", "night": "8f86b8", "arcane": "a79cc8"}.get(str(e.o.get("school", "")), "b8a890")
	e.to_eye()
	e.ground(1, r, 1.2, {"which": e.style().rune, "grow": 0.35, "turn": 0.5})
	e.ground(0, r * 1.2, 1.2, {"a": 0.6})
	for i in 3: e.ground(2, r * 1.9, 0.85, {"d": 0.15 * i, "a": 0.95 - 0.2 * i})
	e.swarm(72, 1, 1.1, {"r0": b * 1.1, "r1": r * 1.5, "ball": 0.0, "tall": 0.1, "rise": knee * 0.7, "s0": 0.11, "s1": 0.03, "stretch": 1.6, "spread": 0.12})
	for s: float in [-1.0, 1.0]:
		e.puff(32, 1.15, dust, {"at": Vector3(s * (b * 1.5 + 0.6), 0.05, -b * 0.6), "dir": Vector3(s, 0.03, -0.1), "tight": 0.45, "ball": 0.05, "r0": 0.4, "r1": b * 2.0 + 2.6, "rise": knee * 0.35, "s0": 0.35, "s1": 0.7 + 0.22 * b, "a": 0.26, "spread": 0.2})
	e.rock("rubble20", 0.8, 1.1, {"out": 5.5, "up": 3.4, "fall": 13.0, "stone": "7a6e62"})
	var behind := Vector3(0, tall * 0.52, -b * 1.5)
	e.flare(0, tall * 0.85, tall * 1.25, 1.2, {"at": behind, "hot": 1.3})
	e.flare(4, tall * 0.45, tall * 0.80, 0.8, {"at": behind, "a": 0.38, "low": true})
	if he and he.node and not he.node.has_meta("fx_coat"): Fx.coat(he.node, str(e.o.get("school", "light")), 0.8, 0.0, 0.03)
	e.lamp(r * 2.4, 4.2, 1.1, {"at": behind + Vector3(0, tall * 0.25, -0.5)})
## And at his new act: a cry of light out of him.  {unit, at, r, school}
func boss_act(e: FxOne) -> void:
	var r := clampf(e.wide(4.0), 3.0, 12.0)
	var up := Vector3(0, minf(3.0, r * 0.5), 0)
	e.flare(1, r * 0.25, r * 0.95, 0.40, {"at": up, "near": 0.8, "rays": 13.0, "a": 0.85})
	e.flare(4, r * 0.2, r * 1.5, 0.75, {"at": up, "a": 0.8})
	e.shell("dome", 0, Vector3(r * 2.2, r * 1.3, r * 2.2), 0.8, {"s0": 0.08, "s1": 1.0, "rim": 2.2, "a": 0.45, "fine": 1.6})
	for i in 3: e.ground(2, r * 2.4, 0.95, {"d": 0.13 * i, "a": 0.95 - 0.22 * i})
	e.ground(5, r * 1.1, 3.0, {"grow": 0.15})
	e.ground(11, r * 1.7, 1.5, {"a": 0.8})
	e.swarm(72, 1, 1.2, {"at": up, "r0": 0.4, "r1": r * 1.8, "s0": 0.11, "s1": 0.02, "stretch": 1.8, "fall": 3.0})
	e.swarm(32, e.style().bit, 1.5, {"at": up, "kinds": e.style().kinds, "r1": r * 1.4, "rise": 1.5, "s0": 0.34, "s1": 0.08, "spin": 3.0, "spread": 0.25})
	e.puff(32, 1.4, "b0a090", {"r0": r * 0.9, "r1": r * 2.1, "ball": 0.04, "rise": 0.4, "s0": 0.5, "s1": 1.3, "a": 0.36})      # low, and away from him
	e.lamp(r * 2.8, 4.0, 0.9, {"at": up})

## The King's second act: the hall is open to the night. {at, r: the hall}
func zithrael_act_2(e: FxOne) -> void:
	var r := e.wide(22.0)
	e.shell("dome", 6, Vector3(r + 26.0, r + 14.0, r + 26.0), 5.0, {"s0": 1.0, "a": 0.72, "fine": 3.0, "rim": 1.4, "foot": 0.05, "top": 0.01, "turns": false})
	e.ground(1, r, 2.8, {"which": 7, "grow": 1.2, "turn": 0.25, "a": 0.40})      # faint and soon gone: his first lances are told on top of it
	for i in 3: e.ground(2, r * 1.2, 1.5, {"d": 0.35 * i, "a": 0.9 - 0.2 * i})
	for i in 8:
		var p := _round(i, 8, r * 0.95)
		var z := e.spot(p.x, p.z)
		e.beam(2, _there(e, z), _there(e, z) + Vector3(0, 26, 0), 1.0, 2.4, {"d": 0.3 + 0.08 * i, "a": 0.8})
		e.ground(11, 3.6, 2.2, {"at": z, "d": 0.3 + 0.08 * i, "grow": 0.3})
	for i in 2: e.swarm(110, 8, 4.2, {"at": Vector3(0, 7.0, 0), "r0": r * 0.3, "r1": r, "ball": 0.25, "fall": 0.7, "s0": 0.5, "s1": 0.08, "spin": 0.6, "spread": 0.6, "c": "night" if i else "arcane"})
	e.mist(48, 3.4, {"at": Vector3(0, 0.4, 0), "r0": 2.0, "r1": r, "ball": 0.0, "rise": 1.4, "turn": 0.6, "s0": 1.4, "s1": 3.4, "a": 0.34, "add": 0.2, "spread": 0.4})
	e.lamp(r * 1.4, 2.4, 3.6, {"at": Vector3(0, 6.0, 0)})
## His third: his heart shows, and its light goes through the hall in waves.
func zithrael_act_3(e: FxOne) -> void:
	var r := e.wide(22.0)
	var up := Vector3(0, 3.2, 0)
	for i in 4:      # it beats
		var d := i * 0.62
		e.flare(4, 1.0, r * 0.75, 1.0, {"at": up, "d": d, "c": "light", "a": 0.6})
		e.ground(2, r * 1.15, 1.2, {"d": d, "c": "light"})
		e.flare(1, 1.2, 4.2, 0.45, {"at": up, "d": d, "c": "light", "near": 0.8, "rays": 11.0})
		e.lamp(r * 1.5, 3.6, 0.55, {"at": up, "d": d, "c": "light"})
	e.ground(1, r * 0.9, 4.2, {"which": 5, "grow": 1.2, "c": "light", "turn": -0.3})
	e.ground(5, r * 0.8, 5.0, {"grow": 1.0, "c": "light"})
	e.shell("tube", 1, Vector3(3.0, 16.0, 3.0), 3.2, {"c": "light", "s0": 0.3, "s1": 1.0, "foot": 0.02, "top": 0.9, "flow": 1.8, "a": 0.6})
	e.swarm(110, 1, 3.0, {"r0": 2.0, "r1": r, "ball": 0.0, "rise": 9.0, "s0": 0.14, "s1": 0.03, "stretch": 1.2, "spread": 0.6, "c": "light"})
	e.swarm(48, 2, 2.6, {"kinds": 2.0, "r0": 1.5, "r1": r * 0.8, "ball": 0.0, "rise": 3.0, "turn": 0.8, "s0": 0.9, "s1": 0.3, "spread": 0.5, "c": "night"})

# ---------------------------------------------------------------- shapes only bosses have

## Light that leaps from one crystal to another.  {from, to, t, wide}
func crystal_beam(e: FxOne) -> void:
	e.k = 1.0
	var w := e.num("wide", 2.2)
	var secs := e.num("t", 0.6)
	var a := e.from
	var b := e.to
	e.at = a
	e.beam(0, a, b, w * 0.34, secs, {"flow": 2.6})
	e.beam(1, a, b, w * 0.7, secs + 0.2, {"a": 0.55})
	for i in 2: e.beam(0, a, b, w * 0.10, secs + 0.1, {"c": "frost" if i else "zite", "wave": 0.55 + 0.25 * i, "flow": -1.8 - i})
	for p: Vector3 in [a, b]:
		var z := e._basis.inverse() * (p - e.at)
		e.flare(1, w * 0.4, w * 1.2, secs, {"at": z, "turn": 2.0, "rays": 7.0})
		e.flare(0, w * 1.4, w * 1.4, secs + 0.2, {"at": z})
		e.swarm(20, 6, 0.9, {"at": z, "r1": w, "s0": 0.24, "s1": 0.08, "spin": 5.0, "fall": 6.0, "c": "frost"})
	var L := a.distance_to(b)
	var n := clampi(int(L / 3.0), 3, 9)
	for i in n:
		var p := a.lerp(b, (i + 0.5) / n)
		var z := e._basis.inverse() * (p - e.at)
		e.swarm(6, 8, 0.8, {"at": z, "d": 0.03 * i, "r1": w * 0.6, "s0": 0.30, "s1": 0.05, "spin": 1.5})
		e.ground(0, w * 0.9, secs + 0.3, {"at": z + Vector3(0, Fx.ground(p.x, p.z) - p.y, 0), "a": 0.75})
		if i % 3 == 1: e.lamp(w * 4.0, 2.6, secs, {"at": z})

## His shield of crystals breaks.  {at, r}
func shield_off(e: FxOne) -> void:
	var r := e.wide(2.4)
	var up := Vector3(0, r, 0)
	e.shell("gem", 0, Vector3(r * 1.1, r * 1.3, r * 1.1), 0.4, {"at": up, "s0": 1.0, "s1": 1.35, "rim": 2.4})
	e.flare(1, r * 0.4, r * 1.7, 0.32, {"at": up, "near": 0.8, "rays": 11.0, "hot": 1.9})
	for i in 2: e.swarm(32, 6, 1.3, {"at": up, "r0": r * 0.7, "r1": r * 2.4, "s0": 0.55 - 0.2 * i, "s1": 0.14, "fall": 9.0, "spin": 6.0, "c": "frost" if i else "zite", "add": 0.35})
	e.swarm(20, 8, 1.2, {"at": up, "r0": r * 0.5, "r1": r * 2.0, "s0": 0.4, "s1": 0.06, "spread": 0.3})
	for i in 2: e.ground(2, r * 3.0, 0.7, {"d": 0.1 * i, "a": 0.85})
	e.lamp(r * 5.0, 3.6, 0.5, {"at": up})

## He goes into the sand, or comes up out of it: it is thrown up all round him.  {at, r}
func spray_all(e: FxOne) -> void:
	var r := e.wide(3.5)
	_breaks(e, r)
	e.shell("horn", 3, Vector3(r * 0.75, r * 1.0, r * 0.75), 0.6, {"paint": "e2be82", "s0": 0.35, "s1": 1.1, "top": 0.8, "flow": 2.4, "a": 0.75})
	for i in 2: e.puff(48, 1.5, "e6c68c", {"at": Vector3(0, 0.2, 0), "d": 0.05 * i, "r0": r * 0.25, "r1": r * (1.05 - 0.3 * i), "dir": Vector3.UP, "tight": 0.45 + 0.3 * i, "rise": 1.4 + 1.6 * i, "fall": 3.0, "s0": 0.5, "s1": 1.6, "a": 0.6})
	e.bits(72, 11, 1.1, "c89a5e", {"at": Vector3(0, 0.3, 0), "r0": r * 0.2, "r1": r * 1.3, "dir": Vector3.UP, "tight": 0.4, "fall": 10.0, "s0": 0.16, "s1": 0.10})
	e.ground(10, r * 1.1, 1.8, {"grow": 0.2, "a": 0.8})

## A blow all round him with a blade of a ghost.  {at, r}
func sweep_round(e: FxOne) -> void:
	var r := e.wide(4.6)
	for i in 3: e.slash(-PI + i * 2.1, PI + i * 2.1, r * 0.40, r * (0.98 - 0.12 * i), 0.55, {"at": Vector3(0, 0.7 + 0.5 * i, 0), "d": 0.06 * i, "run": 0.7, "tail": 1.4, "crescent": true, "tilt": Vector3(0.10 * (i - 1), 0, 0.08), "c": "steel" if i == 0 else e.school})
	_ring(e, 0.0, r)
	e.mist(20, 1.1, {"r0": r * 0.4, "r1": r, "ball": 0.05, "rise": 0.8, "turn": 1.5, "s0": 0.5, "s1": 1.3, "a": 0.4})
	e.lamp(r * 2.2, 2.6, 0.4, {"at": Vector3(0, 1.2, 0)})

## The heart in his breast gathers light before it beats.  {unit, t}
func heart_gathers(e: FxOne) -> void:
	var secs := e.num("t", 4.0)
	e.k = _big(e)
	e.hold(0.4)
	e.later(secs, e.stop)
	var core := e.flare(2, 0.3, 0.3, 0.0, {"on": "chest", "turn": 1.0, "near": 0.5})
	var halo := e.flare(0, 1.2, 1.2, 0.0, {"on": "chest", "near": 0.4, "a": 0.6})
	var rays := e.flare(1, 0.8, 0.8, 0.0, {"on": "chest", "turn": 0.5, "rays": 11.0, "near": 0.4, "a": 0.7})
	e.each(func(_dt: float) -> void:
		var beat := pow(maxf(0.0, sin(e.t * TAU / 1.35)), 6.0) + 0.6 * pow(maxf(0.0, sin(e.t * TAU / 1.35 - 0.9)), 6.0)
		FxOne.put(core, "F", Vector4(2, 0.26 + 0.20 * beat, 1.0, 1.0))
		FxOne.put(halo, "F", Vector4(0, 0.8 + 0.5 * beat, 1.0, 0.0))
		FxOne.put(rays, "F", Vector4(1, 0.5 + 0.8 * beat, 1.0, 0.5)))
	e.swarm(32, 1, -1.0, {"on": "chest", "r0": 3.2, "r1": 0.2, "ease": -1.7, "s0": 0.07, "s1": 0.02, "stretch": 1.4, "turn": 1.4})
	e.swarm(12, 8, -1.4, {"on": "chest", "r0": 0.5, "r1": 1.6, "rise": 0.8, "s0": 0.22, "s1": 0.04})
	e.ground(1, 2.6, 0.0, {"on": "feet", "which": 5, "grow": 1.0, "turn": 0.4, "a": 0.8})
	e.lamp(11.0, 2.2, 0.0, {"on": "chest", "at": Vector3.ZERO})
