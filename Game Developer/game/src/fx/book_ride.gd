class_name FxRide
extends RefCounted
## What is seen of the one who carries him, and of his own quick step aside. Owner: Stan.
## Nobody calls it: `_tick` looks at Mounts.on and at the animal's own bones. Each is more than the one before (Robin: "faster and cooler at 40 and fastest and coolest at 60"):
## 20, the Moonstag: silver dust and a pale print under each hoof, dust that falls from the moon in its antlers. 40, the Emberlion: every paw leaves a small fire, sparks from the mane, the tail burns behind it.
## 60, the Starwyrm: two bands of night and a river of stars behind it, light under its wings; when it is called a star falls out of the sky to where he stands.
## `ride_<mount>` stays while he rides, `step_<mount>` is one footfall, `here_<mount>` as it stands there, `gone_<mount>` as it leaves.

const FEET := ["fToL", "fToR", "hToL", "hToR"]
var on := ""
var _light: Fx.Handle
var _bones: Skeleton3D
var _at := {}                              ## name of a bone: its number
var _was := [0.0, 0.0, 0.0, 0.0]           ## how high each foot stood
var _low := [9.0, 9.0, 9.0, 9.0]           ## the lowest it has stood
var _falls := [false, false, false, false]
var _last := Vector3.ZERO

func _tick(dt: float) -> void:
	if Mounts.on != on: _changes(Mounts.on)
	if on == "" or not is_instance_valid(_bones): return
	_last = Hero.it.at
	if on == "mount_starwyrm" or dt <= 0.0: return      # its feet never touch the ground
	var run := Hero.it.speed
	for i in 4:
		var p := _bone(FEET[i])
		var y := (_bones.global_transform.affine_inverse() * p).y
		var v: float = (y - _was[i]) / dt
		_was[i] = y
		_low[i] = minf(_low[i] + dt * 0.03, y)
		if v < -0.4: _falls[i] = true
		elif _falls[i] and y < _low[i] + 0.09 and Hero.it.ground:
			_falls[i] = false
			if run > 1.0: Fx.play("step_" + on, {"at": Vector3(p.x, World.floor_at(p.x, p.z, p.y + 0.4), p.z), "yaw": Hero.it.yaw, "run": clampf(run / 8.0, 0.4, 1.3)})

func _changes(to: String) -> void:
	if _light: _light.stop()
	_light = null
	if on != "": Fx.play("gone_" + on, {"at": _last})
	on = to
	_bones = null
	_at.clear()
	if on == "": return
	_last = Hero.it.at
	if is_instance_valid(Mounts._node): _bones = _find(Mounts._node)
	_low = [9.0, 9.0, 9.0, 9.0]
	Fx.play("here_" + on, {"unit": Combat.hero})
	_light = Fx.play("ride_" + on, {"unit": Combat.hero})

func _find(n: Node) -> Skeleton3D:
	if n is Skeleton3D: return n
	for c in n.get_children():
		var s := _find(c)
		if s: return s
	return null

## Where a bone of the animal is, or a place that goes with it (off: against the bone).
func _bone(n: String, off := Vector3.ZERO) -> Vector3:
	if not is_instance_valid(_bones): return Hero.it.at + Vector3(0, 1.0, 0)
	if not _at.has(n): _at[n] = _bones.find_bone(n)
	if _at[n] < 0: return Hero.it.at + Vector3(0, 1.0, 0)
	return _bones.global_transform * (_bones.get_bone_global_pose(_at[n]) * off)

func _wet(p: Vector3) -> bool: return Fx.floor_ == null and World.water(p.x, p.z) > p.y - 0.05

# ---------------------------------------------------------------- 20: the Moonstag

func here_mount_moonstag(e: FxOne) -> void:
	e.k = 1.0
	e.flare(1, 0.3, 1.1, 0.5, {"at": Vector3(0, 2.4, 0), "near": 0.5, "rays": 7.0, "a": 0.7})
	e.swarm(32, 8, 2.0, {"at": Vector3(0, 2.4, 0), "r0": 0.3, "r1": 1.8, "ball": 0.5, "rise": -1.6, "s0": 0.20, "s1": 0.04, "spread": 0.5})
func ride_mount_moonstag(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.8)
	var moon := func() -> Vector3: return _bone("moon")
	e.emit(14.0, 8, {"f": moon, "wide": 0.25, "wild": 0.3, "fall": 0.6, "air": 1.6, "life": 1.8, "s0": 0.19, "s1": 0.03, "add": 0.35})
	e.emit(7.0, 0, {"f": moon, "wide": 0.25, "wild": 0.15, "fall": 0.35, "air": 1.6, "life": 2.0, "s0": 0.07, "s1": 0.02, "add": 0.5})
	e.lamp(5.0, 0.7, 0.0, {"on": "head"})
func step_mount_moonstag(e: FxOne) -> void:
	e.k = 1.0
	var r := e.num("run", 1.0)
	e.ground(0, 0.80, 1.7, {"hot": 1.6})
	e.ground(2, 0.75 + 0.50 * r, 0.65, {"a": 0.8})
	e.puff(12, 1.2, "b4c6f6", {"at": Vector3(0, 0.12, 0), "r0": 0.05, "r1": 0.95 * r, "ball": 0.15, "rise": 0.45, "s0": 0.14, "s1": 0.55, "a": 0.34, "add": 0.35})
	e.swarm(12, 8, 1.4, {"at": Vector3(0, 0.15, 0), "r0": 0.05, "r1": 0.85, "ball": 0.6, "rise": 1.0, "s0": 0.22, "s1": 0.03, "spread": 0.35})
func gone_mount_moonstag(e: FxOne) -> void: _leaves(e, 8)

# ---------------------------------------------------------------- 40: the Emberlion

func here_mount_emberlion(e: FxOne) -> void:
	e.k = 1.0
	for i in 9:
		var a := TAU * i / 9.0
		e.flame(0.55, 1.0 + 0.3 * (i % 2), 1.1 + 0.1 * (i % 3), {"at": Vector3(sin(a), 0, cos(a)) * 1.9, "cards": 3, "d": 0.03 * i})
	e.ground(3, 2.4, 2.4, {"grow": 0.2})
	e.ground(2, 4.6, 0.6)
	e.swarm(48, 1, 1.4, {"on": "feet", "r0": 1.4, "r1": 2.0, "ball": 0.1, "rise": 3.6, "turn": 1.6, "s0": 0.08, "s1": 0.02, "stretch": 1.2, "spread": 0.4})
	e.lamp(10.0, 2.6, 1.2, {"on": "mid"})
func ride_mount_emberlion(e: FxOne) -> void:
	e.k = 1.0
	e.hold(0.8)
	var crown := {"maneT": Vector3(0.1, 0.75, -1.2), "maneSL": Vector3(0.4, 0.6, -0.95), "maneSR": Vector3(-0.58, 0.5, -0.85)}      # the tips of its long flames (Percy, AD)
	for b: String in crown:
		var f := func() -> Vector3: return _bone(b, crown[b])
		e.emit(11.0, 1, {"f": f, "wide": 0.28, "wild": 0.7, "up": 1.1, "fall": -0.6, "air": 1.2, "life": 0.95, "s0": 0.075, "s1": 0.018, "stretch": 1.2})
	e.emit(14.0, 2, {"f": func() -> Vector3: return _bone("maneT", Vector3(0.05, 0.4, -0.6)), "kinds": 2, "wide": 0.16, "wild": 0.3, "up": 0.8, "fall": -0.8, "air": 1.4, "life": 0.5, "s0": 0.17, "s1": 0.05, "a": 0.8})
	var tail := func() -> Vector3: return _bone("tail5", Vector3(0, 0.80, -0.70))
	e.trail(0, 0.10, 0.42, {"f": tail, "a": 0.9})
	e.emit(12.0, 1, {"f": tail, "wide": 0.10, "wild": 0.6, "up": 0.5, "fall": 0.8, "air": 1.0, "life": 1.3, "s0": 0.07, "s1": 0.018, "stretch": 1.0})
	e.lamp(7.0, 1.2, 0.0, {"on": "mid"})
func step_mount_emberlion(e: FxOne) -> void:
	e.k = 1.0
	var r := e.num("run", 1.0)
	if _wet(e.at):      # the water takes it: a hiss of steam
		e.puff(6, 0.8, "f2f4f4", {"r0": 0.05, "r1": 0.4, "ball": 0.2, "rise": 0.9, "s0": 0.10, "s1": 0.38, "a": 0.55})
		return
	e.ground(3, 0.50, 2.6, {"grow": 0.08})
	e.ground(0, 1.05, 1.5, {"a": 0.8})
	e.flame(0.50, 0.50 + 0.32 * r, 1.5, {"cards": 5})
	e.swarm(6, 1, 0.75, {"r0": 0.05, "r1": 0.7, "ball": 0.5, "rise": 1.3, "fall": 2.0, "s0": 0.07, "s1": 0.018, "stretch": 1.4, "spread": 0.2})
func gone_mount_emberlion(e: FxOne) -> void:
	_leaves(e, 1)
	e.flame(1.3, 1.6, 0.7, {"cards": 5})
	e.puff(12, 1.3, "5b4a44", {"at": Vector3(0, 0.8, 0), "r0": 0.4, "r1": 1.2, "ball": 0.5, "rise": 1.0, "s0": 0.3, "s1": 0.9, "a": 0.4})

# ---------------------------------------------------------------- 60: the Starwyrm

## While he calls: a star comes over the hills before him, low enough to be seen, and is there when the wyrm is.
static func _star(e: FxOne) -> void:
	var secs := maxf(0.4, e.num("t", 1.2)) * 0.92
	var a := (Main.it.view.yaw if Main.it and Main.it.view else e.yaw) - 0.42
	var out := Vector3(sin(a), 0, cos(a))
	var way := func() -> Vector3:
		var u := clampf(e.t / secs, 0.0, 1.0)
		var w := 1.0 - pow(u, 1.5)
		return e.place("feet") + out * 120.0 * w + Vector3(out.z, 0, -out.x) * 9.0 * sin(w * PI) + Vector3(0, 24.0 * pow(w, 0.8) + 0.7, 0)
	e.trail(6, 1.1, 0.60, {"f": way, "gap": 2.6, "c": "night"})
	e.trail(1, 0.30, 0.75, {"f": way, "gap": 2.6, "c": "zite", "hot": 1.7})
	e.emit(80.0, 8, {"f": way, "wide": 0.6, "wild": 1.2, "fall": 1.0, "air": 1.0, "life": 1.3, "s0": 0.55, "s1": 0.05, "c": "night"})
	var head := e.flare(1, 1.6, 0.9, 0.0, {"c": "zite", "rays": 7.0, "free": true})
	e.each(func(_dt: float) -> void: RenderingServer.instance_set_transform(head.r, Transform3D(Basis.IDENTITY, way.call())))
	e.ground(11, 5.5, 0.0, {"on": "feet", "grow": secs, "c": "night", "a": 0.7})
	e.swarm(32, 8, -1.2, {"on": "feet", "c": "night", "r0": 4.2, "r1": 0.8, "ball": 0.0, "rise": 1.2, "turn": 2.4, "s0": 0.10, "s1": 0.24})
func here_mount_starwyrm(e: FxOne) -> void:
	e.k = 1.0
	for i in 3: e.ground(2, 6.5 + 3.0 * i, 0.9 + 0.15 * i, {"on": "feet", "d": 0.10 * i, "a": 1.0 - 0.2 * i, "c": "zite" if i == 1 else "night"})
	e.ground(11, 8.5, 2.6, {"on": "feet", "grow": 0.2, "a": 0.9})
	e.ground(0, 6.5, 2.8, {"on": "feet", "a": 0.5})
	e.shell("tube", 1, Vector3(1.5, 17.0, 1.5), 1.5, {"on": "feet", "s0": 0.35, "s1": 1.15, "foot": 0.01, "top": 0.95, "flow": 2.0, "fine": 2.4, "a": 0.60})
	e.swarm(72, 8, 2.4, {"on": "mid", "r0": 0.6, "r1": 7.5, "ball": 0.55, "rise": 2.2, "fall": 1.5, "ease": 1.6, "s0": 0.42, "s1": 0.05, "spin": 0.8, "spread": 0.2})
	e.swarm(48, 1, 1.1, {"on": "mid", "c": "zite", "r0": 0.5, "r1": 6.0, "ball": 0.7, "s0": 0.10, "s1": 0.02, "stretch": 2.0, "spread": 0.12})
	e.lamp(16.0, 3.4, 2.0, {"on": "mid"})
func ride_mount_starwyrm(e: FxOne) -> void:
	e.k = 1.0
	e.hold(1.6)
	for s: String in ["L", "R"]:
		var tip := func() -> Vector3: return _bone("r2" + s, Vector3(0, -0.02, -1.0))      # out of the end of the ribbon at its wing (Percy, AD)
		e.trail(6, 0.40, 1.80, {"f": tip, "gap": 0.8, "add": 0.22})
		e.emit(12.0, 8, {"f": tip, "wide": 0.15, "wild": 0.3, "fall": 0.7, "air": 1.0, "life": 1.8, "s0": 0.20, "s1": 0.03})
	var tail := func() -> Vector3: return _bone("tail8", Vector3(0, 0.45, -1.4))
	e.emit(44.0, 8, {"f": tail, "wide": 0.55, "wild": 0.5, "flat": 0.4, "fall": 0.25, "air": 1.2, "life": 2.8, "s0": 0.34, "s1": 0.05, "add": 0.7})
	e.emit(26.0, 0, {"f": tail, "wide": 0.65, "wild": 0.4, "flat": 0.4, "fall": 0.2, "air": 1.2, "life": 3.0, "s0": 0.11, "s1": 0.03, "c": "zite"})
	e.trail(1, 0.07, 1.10, {"f": tail, "gap": 0.8, "c": "zite", "a": 0.6})
	e.ground(0, 4.6, 0.0, {"on": "feet", "a": 0.55})
	e.ground(11, 4.3, 0.0, {"on": "feet", "a": 0.45, "c": "zite"})
	e.lamp(9.0, 1.4, 0.0, {"on": "mid"})
func gone_mount_starwyrm(e: FxOne) -> void:
	_leaves(e, 8)
	e.trail(1, 0.35, 0.7, {"secs": 1.1, "gap": 0.6, "f": func() -> Vector3: return e.at + Vector3(sin(e.t * 5.0) * (0.6 + e.t), 0.8 + 16.0 * e.t * e.t, cos(e.t * 5.0) * (0.6 + e.t))})
	e.ground(2, 5.0, 0.7)

func _leaves(e: FxOne, sprite: int) -> void:
	e.k = 1.0
	e.ground(2, 2.6, 0.5, {"a": 0.8})
	e.swarm(32, sprite, 1.2, {"at": Vector3(0, 1.0, 0), "r0": 0.7, "r1": 1.7, "ball": 0.7, "rise": 1.3, "s0": 0.20, "s1": 0.03, "spread": 0.3})
	e.lamp(5.0, 1.2, 0.5, {"at": Vector3(0, 1.0, 0)})

# ---------------------------------------------------------------- his quick step aside

## A streak and a little dust, over in half a second, in the colour of what he is.  {unit, way: along which he goes, far: metres, t: how long, air, wet}
func dodge(e: FxOne) -> void:
	e.k = 1.0
	var w: Vector3 = e.o.get("way", Vector3(sin(e.yaw), 0, cos(e.yaw)))
	if not e.o.has("colour"): e.dye(Color(str(UiSaveTools.class_of(Sheet.cls).get("colour", "f4dfb2"))))
	var secs := maxf(0.12, e.num("t", 0.3))
	var side := Vector3(w.z, 0, -w.x)
	# one broad band out of his back and two thin ones, none as long as the other; they begin inside him, so that no end of them is seen
	for i in 3: e.trail(1, [0.56, 0.15, 0.12][i], [0.46, 0.34, 0.24][i], {"secs": secs, "a": 1.0, "add": 0.15, "on": "mid",
		"f": func() -> Vector3: return e.place("mid") + w * 0.42 + side * [0.0, 0.16, -0.22][i] + Vector3(0, [-0.02, 0.27, -0.40][i], 0)})
	e.swarm(12, 1, 0.34, {"on": "mid", "fix": true, "r0": 0.3, "r1": 1.6, "dir": -w, "tight": 0.8, "s0": 0.07, "s1": 0.015, "stretch": 2.0, "spread": 0.3})
	if e.o.get("wet", false) or _wet(e.at): e.bits(20, 12, 0.6, "dff6ff", {"on": "feet", "fix": true, "r1": 1.2, "dir": (-w + Vector3.UP).normalized(), "tight": 0.6, "fall": 7.0})
	elif e.o.get("air", false): e.flare(1, 0.2, 0.8, 0.2, {"on": "feet", "fix": true, "rays": 6.0, "a": 0.6})
	else:
		e.puff(20, 0.75, "cdb994", {"on": "feet", "fix": true, "r0": 0.15, "r1": 1.7, "dir": (-w + Vector3.UP * 0.25).normalized(), "tight": 0.35, "rise": 0.25, "s0": 0.12, "s1": 0.42, "a": 0.5})
