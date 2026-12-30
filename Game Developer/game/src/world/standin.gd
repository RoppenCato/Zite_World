class_name StandIn
extends RefCounted
## A plant, a rock or a ruin made by rule for a name that has no model yet, in the manner of the real ones (Percy, AD): puffy crowns set with single leaves, colours in the corners, their alpha the glow, normals out from the whole crown.
## StandIn.mesh("nature/sunblossom/oak_b"). It goes the day the last model has come.

const TREE := {      # crown low, crown high, bark
	"sunblossom": ["#2f7a34", "#a6d94a", "#7a5238"], "moonwhisper": ["#1c5c70", "#4cd4c4", "#5a4468"], "dragonspine": ["#24584c", "#7cb86c", "#6e5248"], "crownlands": ["#4a8c40", "#b8e060", "#8c6a54"], "goldsands": ["#4c7c38", "#b8c858", "#a87850"],
	"mistveil": ["#48581c", "#a8a840", "#584c3c"], "frostfang": ["#305c74", "#8cc0cc", "#5c5468"], "stormcoast": ["#20584c", "#68a878", "#645c58"], "evernight": ["#2c30a0", "#7c9cff", "#483868"]}
const STONE := {"sunblossom": ["#7c7684", "#c8c0b4"], "moonwhisper": ["#50547c", "#8c90b4"], "dragonspine": ["#6a5a8c", "#c0aac8"], "crownlands": ["#9c9094", "#e4dccc"], "goldsands": ["#a86444", "#f0b880"], "mistveil": ["#4c5850", "#8c9480"], "frostfang": ["#5c78ac", "#d4e4fc"],
	"stormcoast": ["#50586c", "#a0a8ac"], "evernight": ["#3c3068", "#8874b8"]}
const BLOOM := {"daisy": ["#ffffff", "#ffc830"], "poppy": ["#ff5440", "#402030"], "bluebell": ["#6c74f0", "#a8b0ff"], "buttercup": ["#ffd42c", "#ffa820"], "tulip": ["#ff6c9c", "#ffd45c"], "clover": ["#f0a0d8", "#ffffff"], "sunflower": ["#ffc420", "#6c4020"], "moonflower": ["#c8b0ff", "#8cf4ff"],
	"nightrose": ["#e060f0", "#ffb0ff"], "starflower": ["#8cd8ff", "#ffffff"], "frostflower": ["#a8e4ff", "#ffffff"], "thrift": ["#ff9cc4", "#ffd8e8"], "desertrose": ["#ff7c94", "#ffe0a0"], "alpine": ["#c08cff", "#fff0a0"], "flowerbed": ["#ff9cc8", "#ffe880"], "heather": ["#c078d0", "#e8a8e0"], "aloe": ["#ff9c50", "#ffd070"],
	"pitcher": ["#a0e850", "#e060a0"], "glowmoss": ["#90ff90", "#d0ffb0"]}

static var _all := {}
var at := PackedVector3Array()
var no := PackedVector3Array()
var co := PackedColorArray()
var uv := PackedVector2Array()
var ix := PackedInt32Array()
var R := RandomNumberGenerator.new()

static func mesh(id: String) -> ArrayMesh:
	if not _all.has(id): _all[id] = StandIn.new()._make(id)
	return _all[id]

static func col(c: Variant, glow := 0.0) -> Color:
	var q := (c as Color) if c is Color else Color(str(c)).srgb_to_linear()
	q.a = 1.0 - glow
	return q

func _put(p: Vector3, n: Vector3, c: Color, u := Vector2.ZERO) -> int:
	at.append(p)
	no.append(n)
	co.append(c)
	uv.append(u)
	return at.size() - 1

# ---------------------------------------------------------------- shapes

func tube(l: Array, r: Array, a: Color, b: Color, sides := 7) -> void:
	var s := at.size()
	for i in l.size():
		var d: Vector3 = (l[mini(i + 1, l.size() - 1)] - l[maxi(i - 1, 0)]).normalized()
		var x := d.cross(Vector3.FORWARD if absf(d.z) < 0.9 else Vector3.RIGHT).normalized()
		var y := d.cross(x)
		for k in sides:
			var t := k * TAU / sides
			var n := x * cos(t) + y * sin(t)
			_put(l[i] + n * r[i] * (1.0 + 0.16 * sin(t * 3.0 + i)), n, a.lerp(b, float(i) / (l.size() - 1)) * (0.88 + 0.24 * absf(sin(k * 2.4))))
			co[-1].a = a.a
	for i in l.size() - 1:
		for k in sides:
			var p := s + i * sides + k
			var q := s + i * sides + (k + 1) % sides
			ix.append_array([p, q, p + sides, q, q + sides, p + sides])

static var _ball := {}
static func ball(fine: int) -> Array:
	if not _ball.has(fine):
		var t := (1.0 + sqrt(5.0)) / 2.0
		var v: Array[Vector3] = []
		for q: Vector3 in [Vector3(-1, t, 0), Vector3(1, t, 0), Vector3(-1, -t, 0), Vector3(1, -t, 0), Vector3(0, -1, t), Vector3(0, 1, t), Vector3(0, -1, -t), Vector3(0, 1, -t), Vector3(t, 0, -1), Vector3(t, 0, 1), Vector3(-t, 0, -1), Vector3(-t, 0, 1)]: v.append(q.normalized())
		var f := [0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1]
		for i in fine:
			var g := []
			var mid := {}
			for k in range(0, f.size(), 3):
				var m := []
				for e in 3:
					var a: int = f[k + e]
					var b: int = f[k + (e + 1) % 3]
					var key := mini(a, b) * 100000 + maxi(a, b)
					if not mid.has(key):
						v.append((v[a] + v[b]).normalized())
						mid[key] = v.size() - 1
					m.append(mid[key])
				g.append_array([f[k], m[0], m[2], f[k + 1], m[1], m[0], f[k + 2], m[2], m[1], m[0], m[1], m[2]])
			f = g
		_ball[fine] = [v, f]
	return _ball[fine]

## A heap of leaves: a dark body and single leaves on it. crown: [middle, half sizes] of the whole tree, for its normals.
func puff(c: Vector3, r: Vector3, lo: Color, hi: Color, leaves: int, size: float, crown: Array, wind := 0.7, glow := 0.0) -> void:
	var b := ball(1)
	var s := at.size()
	var own := R.randf()
	for v: Vector3 in b[0]:
		var p := c + v * r * 0.86
		var n: Vector3 = ((p - crown[0]) / crown[1]).normalized().lerp(v, 0.35).normalized()
		_put(p, n, col(lo.lerp(hi, 0.12 + 0.30 * clampf(n.y, 0.0, 1.0)), glow * 0.4), Vector2(wind * 0.35, own))
	for i: int in b[1]: ix.append(s + i)
	for i in leaves:
		var y := 1.0 - 2.0 * (i + 0.5) / leaves
		var a := i * 2.39996 + own * 9.0
		var v := Vector3(cos(a) * sqrt(1.0 - y * y), y, sin(a) * sqrt(1.0 - y * y)) + Vector3(R.randf() - 0.5, R.randf() - 0.5, R.randf() - 0.5) * 0.25
		v = v.normalized()
		var p := c + v * r * R.randf_range(0.88, 1.06)
		var n: Vector3 = ((p - crown[0]) / crown[1]).normalized().lerp(v, 0.35).normalized()
		var up := clampf(0.42 + 0.46 * n.y + 0.22 * v.y + (R.randf() - 0.5) * 0.34, 0.0, 1.0)
		var down := (Vector3(v.x, -0.55, v.z) + Vector3(R.randf() - 0.5, R.randf() - 0.5, R.randf() - 0.5) * 0.7).normalized()
		var side := v.cross(down).normalized()
		var d := side.cross(v).normalized() * -1.0 if R.randf() < 0.5 else down
		var z := size * R.randf_range(0.75, 1.25)
		var k := lo.lerp(hi, up)
		leaf(p, d * z, side * z * 0.36, n, v * z * 0.25, col(k, glow * up), wind, R.randf())

## One leaf: four corners round a fold. d its length, s half its width, out: how far its middle stands off
func leaf(p: Vector3, d: Vector3, s: Vector3, n: Vector3, out: Vector3, c: Color, wind: float, own: float) -> void:
	var a := _put(p - d * 0.35, n, c.darkened(0.18), Vector2(wind * 0.7, own))
	co[-1].a = c.a
	_put(p + s + out, n, c, Vector2(wind, own))
	_put(p - s + out, n, c, Vector2(wind, own))
	_put(p + d * 0.65 + out * 0.5, n, c.lightened(0.10), Vector2(wind, own))
	co[-1].a = c.a
	ix.append_array([a, a + 1, a + 2, a + 1, a + 3, a + 2])

## A stone, cut by planes. top: a colour laid on what faces up (moss, snow).
func stone(c: Vector3, r: Vector3, lo: Color, hi: Color, cuts := 9, top: Variant = null, fine := 2, glow := 0.0) -> void:
	var b := ball(fine)
	var P := []
	for i in cuts: P.append([Vector3(R.randfn(), R.randfn() * 0.8, R.randfn()).normalized(), R.randf_range(0.62, 0.92)])
	var v := []
	for d: Vector3 in b[0]:
		var k := 1.0
		for q: Array in P:
			var t: float = d.dot(q[0])
			if t > 0.01: k = minf(k, q[1] / t)
		v.append(c + d * k * r * (1.0 + 0.05 * sin(d.x * 9.0 + d.z * 7.0 + d.y * 5.0)))
	for i in range(0, b[1].size(), 3):
		var A: Vector3 = v[b[1][i]]
		var B: Vector3 = v[b[1][i + 1]]
		var C: Vector3 = v[b[1][i + 2]]
		var n := (C - A).cross(B - A).normalized()
		var s := at.size()
		for p: Vector3 in [A, B, C]:
			var o := ((p - c) / (r * r)).normalized()
			if n.dot(o) < 0.0: n = -n
			var m := n.lerp(o, 0.35).normalized()
			var h := clampf((p.y - c.y) / r.y * 0.35 + 0.42 + n.y * 0.35 + 0.06 * sin(p.y * 3.1 / maxf(r.y, 0.3) + p.x), 0.0, 1.0)
			var k := lo.lerp(hi, h)
			if top != null: k = k.lerp(top as Color, smoothstep(0.55, 0.85, n.y + 0.12 * sin(p.x * 2.3 + p.z * 3.1)))
			_put(p, m, col(k, glow))
		ix.append_array([s, s + 1, s + 2])

func prism(base: Vector3, d: Vector3, r: float, lo: Color, hi: Color, glow := 0.55, sides := 6) -> void:
	var u := d.normalized()
	var x := u.cross(Vector3.FORWARD if absf(u.z) < 0.9 else Vector3.RIGHT).normalized()
	var y := u.cross(x)
	var ring := []
	var turn := R.randf() * TAU
	for k in sides:
		var a := turn + k * TAU / sides
		ring.append((x * cos(a) + y * sin(a)) * (0.85 + 0.3 * R.randf()))
	var tip := base + d + x * r * 0.2
	var sh := base + d * R.randf_range(0.66, 0.8)
	for k in sides:
		var a: Vector3 = ring[k] * r
		var b: Vector3 = ring[(k + 1) % sides] * r
		var n := (a + b).normalized()
		var g := 0.75 + 0.5 * R.randf()
		var s := _put(base + a * 0.8, n, col(lo * g, glow * 0.35))
		_put(base + b * 0.8, n, col(lo * g, glow * 0.35))
		_put(sh + a, n, col(lo.lerp(hi, 0.7) * g, glow))
		_put(sh + b, n, col(lo.lerp(hi, 0.7) * g, glow))
		var m := (n + u * 0.6).normalized()
		_put(sh + a, m, col(lo.lerp(hi, 0.85) * g, glow))
		_put(sh + b, m, col(lo.lerp(hi, 0.85) * g, glow))
		_put(tip, m, col(hi * g, glow))
		ix.append_array([s, s + 1, s + 2, s + 1, s + 3, s + 2, s + 4, s + 5, s + 6])

## Long blades out of one foot: reeds, fern fronds, palm leaves.
func blades(foot: Vector3, many: int, high: float, wide: float, spread: float, bend: float, lo: Color, hi: Color, glow := 0.0, steps := 3, wind := 1.0) -> void:
	for i in many:
		var a := i * TAU / many + R.randf() * 1.2
		var d := Vector3(cos(a), 0, sin(a))
		var side := Vector3(-d.z, 0, d.x)
		var h := high * R.randf_range(0.7, 1.1)
		var own := R.randf()
		var root := foot + d * spread * R.randf() * 0.4
		var s := at.size()
		for k in steps + 1:
			var t := float(k) / steps
			var p := root + d * (spread * t + bend * h * t * t) + Vector3.UP * h * (t - bend * 0.55 * t * t * t)
			var w := wide * (1.0 - t * t) * 0.5 + 0.004
			var n := (Vector3.UP * 0.8 + d * 0.5).normalized()
			var c := col(lo.lerp(hi, t * 0.9 + 0.1 * own), glow * t)
			_put(p - side * w, n, c, Vector2(wind * t, own))
			_put(p + side * w, n, c, Vector2(wind * t, own))
			if k < steps: ix.append_array([s + k * 2, s + k * 2 + 1, s + k * 2 + 2, s + k * 2 + 1, s + k * 2 + 3, s + k * 2 + 2])

## A frond with leaflets on both sides: fern, palm.
func frond(root: Vector3, d: Vector3, long: float, rise: float, droop: float, wide: float, lo: Color, hi: Color, glow := 0.0, many := 9, wind := 1.0) -> void:
	var side := d.cross(Vector3.UP).normalized()
	var own := R.randf()
	for i in many:
		var t := (i + 0.7) / many
		var p := root + d * long * t + Vector3.UP * (rise * t - droop * t * t) * long
		var q := (d + Vector3.UP * (rise - 2.0 * droop * t)).normalized()
		var w := wide * sin(PI * clampf(t * 0.85 + 0.12, 0.0, 1.0))
		for s in [-1.0, 1.0]:
			var e: Vector3 = (side * s + q * 0.55 - Vector3.UP * 0.25).normalized() * w
			leaf(p + e * 0.35, e, q * wide * 0.16, (Vector3.UP + e.normalized() * 0.3).normalized(), Vector3.UP * wide * 0.03, col(lo.lerp(hi, t * 0.8 + R.randf() * 0.2), glow * (0.3 + 0.7 * t)), wind * t, own)

func bloom(p: Vector3, r: float, petals: int, c: Color, heart: Color, glow := 0.0, own := 0.0) -> void:
	for i in petals:
		var a := i * TAU / petals + own * 3.0
		var d := Vector3(cos(a), 0.45, sin(a)).normalized()
		leaf(p + d * r * 0.4, d * r, Vector3(-d.z, 0, d.x).normalized() * r * 0.42, Vector3.UP.lerp(d, 0.3).normalized(), Vector3.UP * r * 0.08, col(c.lerp(Color.WHITE, 0.15 * (i % 2)), glow), 1.0, own)
	leaf(p + Vector3.UP * r * 0.12, Vector3(r * 0.42, 0, 0), Vector3(0, 0, r * 0.28), Vector3.UP, Vector3.UP * r * 0.12, col(heart, glow), 1.0, own)

func cap(p: Vector3, r: float, h: float, lo: Color, hi: Color, glow: float, wind := 0.0) -> void:
	var s := at.size()
	var sides := 12
	for k in 5:
		var t := k / 4.0
		for i in sides:
			var a := i * TAU / sides
			var q := r * sin(t * PI * 0.5) * (1.0 + 0.04 * sin(a * 3.0))
			var n := Vector3(cos(a) * t, 1.05 - t, sin(a) * t).normalized()
			_put(p + Vector3(cos(a) * q, h * cos(t * PI * 0.5) - (0.12 * h if k == 4 else 0.0), sin(a) * q), n, col(hi.lerp(lo, t * t), glow * (1.0 - 0.4 * t)), Vector2(wind, 0.5))
	for k in 4: for i in sides:
		var a := s + k * sides + i
		var b := s + k * sides + (i + 1) % sides
		ix.append_array([a, b, a + sides, b, b + sides, a + sides])
	var m := _put(p + Vector3.UP * h * 0.25, Vector3.DOWN, col(hi, minf(1.0, glow * 1.3)), Vector2(wind, 0.5))      # its underside shines
	var e := at.size()
	for i in sides:
		var a := i * TAU / sides
		_put(p + Vector3(cos(a) * r * 0.98, -0.1 * h, sin(a) * r * 0.98), Vector3.DOWN, col(lo, glow * 0.7), Vector2(wind, 0.5))
	for i in sides: ix.append_array([m, e + (i + 1) % sides, e + i])

func block(c: Vector3, half: Vector3, yaw: float, lo: Color, hi: Color, lean := 0.0) -> void:
	var B := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, lean)
	for f: Vector3 in [Vector3.UP, Vector3.RIGHT, Vector3.LEFT, Vector3.BACK, Vector3.FORWARD]:
		var u := Vector3(f.y, f.z, f.x)
		var v := f.cross(u)
		var s := at.size()
		for q: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			var p := (f + u * q.x + v * q.y) * half
			_put(c + B * p, B * f, col(lo.lerp(hi, clampf(0.35 + 0.35 * p.y / half.y + 0.25 * f.y + R.randf() * 0.12, 0.0, 1.0))))
		ix.append_array([s, s + 1, s + 2, s, s + 2, s + 3])

# ---------------------------------------------------------------- what stands where

func _make(id: String) -> ArrayMesh:
	var w := id.split("/")
	var zone := w[1] if w.size() > 2 else "sunblossom"
	var name := w[-1]
	R.seed = hash(id)
	var kind := name.rstrip("0123456789")
	if kind.length() > 2 and kind[-2] == "_": kind = kind.substr(0, kind.length() - 2)
	var t: Array = TREE.get(zone, TREE.sunblossom)
	var s: Array = STONE.get(zone, STONE.sunblossom)
	if w[0] == "land": _land(kind)
	else: _kind(kind, zone, col(t[0]), col(t[1]), col(t[2]), col(s[0]), col(s[1]))
	if at.is_empty(): stone(Vector3(0, 0.2, 0), Vector3(0.6, 0.5, 0.6), col(s[0]), col(s[1]))
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = at
	a[Mesh.ARRAY_NORMAL] = no
	a[Mesh.ARRAY_COLOR] = co
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, 0)
	return m

func _trunk(h: float, r: float, bark: Color, lean := 0.6) -> Vector3:
	var a := R.randf() * TAU
	var d := Vector3(cos(a), 0, sin(a)) * lean
	tube([Vector3(0, -0.6, 0), Vector3(0, 0.3, 0), d * 0.25 + Vector3.UP * h * 0.45, d + Vector3.UP * h], [r * 1.9, r * 1.25, r * 0.9, r * 0.55], bark.darkened(0.25), bark.lightened(0.12), 8)
	return d + Vector3.UP * h

func _crown(top: Vector3, r: float, flat: float, many: int, lo: Color, hi: Color, leaves: int, size: float, bark: Color, glow := 0.0) -> void:
	var c := top + Vector3.UP * r * flat * 0.4
	var crown := [c - Vector3.UP * r * flat * 0.5, Vector3(r, r * flat, r) * 1.2]
	puff(c + Vector3.UP * r * flat * 0.30, Vector3(r * 0.72, r * flat * 0.72, r * 0.72), lo, hi, leaves, size, crown, 0.6, glow)
	for i in many:
		var a := i * TAU / many + R.randf() * 0.7
		var q := r * R.randf_range(0.42, 0.56)
		var p := c + Vector3(cos(a) * r * 0.62, r * flat * R.randf_range(-0.42, 0.10), sin(a) * r * 0.62)
		tube([top - Vector3.UP * r * 0.35, p - Vector3.UP * q * 0.4], [r * 0.055, r * 0.03], bark, bark, 5)
		puff(p, Vector3(q, q * minf(1.0, flat * 1.15), q), lo, hi, int(leaves * 0.72), size, crown, 0.6, glow)

func _pine(h: float, r: float, lo: Color, hi: Color, bark: Color, snow: bool, lean := 0.0) -> void:
	tube([Vector3(0, -0.6, 0), Vector3(lean * 0.4, h * 0.5, 0), Vector3(lean, h * 0.97, 0)], [minf(r * 0.16, h * 0.045), minf(r * 0.10, h * 0.03), 0.02], bark.darkened(0.2), bark, 7)
	var n := maxi(6, int(h * 0.85))
	var white := col("#f0f6ff")
	for i in n:
		var t := float(i) / (n - 1)
		var y := lerpf(h * 0.14, h * 0.96, t)
		var q := r * pow(1.0 - t, 0.85) * R.randf_range(0.88, 1.08) + 0.12
		var m := maxi(5, int(12 * (1.0 - t) + 4))
		var x := lean * y / h
		for k in m:
			var a := k * TAU / m + i * 0.9 + R.randf() * 0.25
			var d := Vector3(cos(a), 0, sin(a))
			var side := Vector3(-d.z, 0, d.x)
			var foot := Vector3(x, y + q * 0.30, 0)
			var tip := Vector3(x, y - q * 0.30, 0) + d * q
			var wide := q * 2.9 / m + 0.10
			var own := R.randf()
			var N := (d * 0.8 + Vector3.UP * 0.62).normalized()
			var c := lo.lerp(hi, clampf(0.25 + 0.5 * t + (own - 0.5) * 0.4, 0.0, 1.0))
			var mid := foot.lerp(tip, 0.55) + Vector3.UP * q * 0.05
			var s := _put(foot, N, col(c.darkened(0.45)), Vector2(0.1, own))
			_put(mid - side * wide * 0.62 - Vector3.UP * q * 0.12, (N - side * 0.5).normalized(), col(c.darkened(0.12)), Vector2(0.35, own))
			_put(mid, N, col(white if snow and own < 0.75 else c.lightened(0.05)), Vector2(0.35, own))
			_put(mid + side * wide * 0.62 - Vector3.UP * q * 0.12, (N + side * 0.5).normalized(), col(c.darkened(0.12)), Vector2(0.35, own))
			_put(tip, N, col((white if snow and own < 0.4 else c.lightened(0.18))), Vector2(0.6, own))
			ix.append_array([s, s + 1, s + 2, s, s + 2, s + 3, s + 1, s + 4, s + 2, s + 2, s + 4, s + 3])

func _bare(h: float, r: float, a: Color, b: Color, many := 7, glow := 0.0) -> void:
	var top := _trunk(h * 0.55, r, a, h * 0.08)
	for i in many:
		var q := i * 2.4 + R.randf()
		var d := Vector3(cos(q), R.randf_range(0.5, 1.3), sin(q)).normalized()
		var p := top * R.randf_range(0.6, 1.0)
		var e := p + d * h * 0.28
		var f := e + (d + Vector3(R.randf() - 0.5, 0.5, R.randf() - 0.5)).normalized() * h * 0.2
		tube([p, e, f], [r * 0.42, r * 0.24, 0.02], a, col(b, glow), 5)

func _bush(r: float, lo: Color, hi: Color, leaves: int, size: float, glow := 0.0) -> void:
	var crown := [Vector3(0, 0, 0), Vector3(r, r * 0.9, r)]
	puff(Vector3(0, r * 0.52, 0), Vector3(r * 0.75, r * 0.62, r * 0.75), lo, hi, leaves, size, crown, 0.5, glow)
	for i in 3:
		var a := i * 2.1 + R.randf()
		puff(Vector3(cos(a) * r * 0.55, r * 0.34, sin(a) * r * 0.55), Vector3(r, r * 0.9, r) * 0.45, lo, hi, leaves / 2, size, crown, 0.5, glow)

func _flowers(c: Color, heart: Color, high: float, many: int, r: float, lo: Color, hi: Color, glow := 0.0, petals := 6) -> void:
	blades(Vector3.ZERO, many * 2, high * 0.55, 0.05, 0.28, 0.5, lo, hi, glow * 0.2)
	for i in many:
		var a := i * 2.4 + R.randf()
		var d := Vector3(cos(a), 0, sin(a)) * sqrt(float(i) / many) * 0.42
		var h := high * R.randf_range(0.7, 1.05)
		var own := R.randf()
		var s := at.size()
		for q: Array in [[d * 0.7, 0.0], [d + Vector3.UP * h, 1.0]]:
			_put(q[0] - Vector3(0.012, 0, 0), Vector3.UP, lo.lerp(hi, 0.4), Vector2(q[1], own))
			_put(q[0] + Vector3(0.012, 0, 0), Vector3.UP, lo.lerp(hi, 0.4), Vector2(q[1], own))
		ix.append_array([s, s + 1, s + 2, s + 1, s + 3, s + 2])
		bloom(d + Vector3.UP * h, r * R.randf_range(0.8, 1.2), petals, c, heart, glow, own)

func _column(h: float, r: float, lo: Color, hi: Color, whole: bool) -> void:
	block(Vector3(0, 0.0, 0), Vector3(r * 1.5, 0.35, r * 1.5), 0.0, lo, hi)
	tube([Vector3(0, 0.3, 0), Vector3(0, h * 0.5, 0), Vector3(0.05, h, 0.03)], [r, r * 0.94, r * 0.86], lo, hi, 12)
	if whole: block(Vector3(0, h + 0.2, 0), Vector3(r * 1.35, 0.25, r * 1.35), 0.0, lo, hi)
	else: stone(Vector3(0.05, h, 0), Vector3(r * 0.86, 0.35, r * 0.86), lo, hi, 6, null, 1)

func _kind(k: String, zone: String, lo: Color, hi: Color, bark: Color, s0: Color, s1: Color) -> void:
	var pink := [col("#d85c9c"), col("#ffd0e4")]
	var u := R.randf()
	var moss: Variant = {"sunblossom": col("#7cae48"), "moonwhisper": col("#2c7c78"), "crownlands": col("#8cb458"), "mistveil": col("#6c7c30"), "dragonspine": col("#88a060"), "stormcoast": col("#6c9458"), "frostfang": col("#f0f6ff"), "evernight": col("#6840b0")}.get(zone)
	match k:
		"oak", "plane", "appletree":
			var h := {"oak": 5.0, "plane": 6.5, "appletree": 2.2}[k] as float + u * 1.4
			_crown(_trunk(h, 0.34 if k == "oak" else 0.26, bark), 3.9 if k != "appletree" else 2.0, 0.78, 6, lo, hi, 130, 0.62, bark)
		"blossom": _crown(_trunk(3.4 + u, 0.24, col("#6c4858"), 0.9), 2.9, 0.66, 6, pink[0], pink[1], 120, 0.46, bark)
		"birch":
			_trunk(9.0, 0.15, col("#ece8e4"), 0.5)
			for i in 7: puff(Vector3(cos(i * 2.4) * 0.9, 3.4 + i * 0.95, sin(i * 2.4) * 0.9), Vector3(1.5, 0.95, 1.5) * (1.1 - i * 0.07), lo.lightened(0.1), hi.lightened(0.12), 64, 0.38, [Vector3(0, 5.5, 0), Vector3(2.2, 4.5, 2.2)])
		"poplar", "cypress":
			_trunk(2.0, 0.2, bark, 0.1)
			var c := [lo, hi] if k == "poplar" else [lo.darkened(0.25), hi.darkened(0.3)]
			for i in 7: puff(Vector3(0, 2.4 + i * 1.55, 0), Vector3(1.0, 1.25, 1.0) * lerpf(1.25, 0.55, i / 6.0), c[0], c[1], 70, 0.42, [Vector3(0, 6.0, 0), Vector3(1.4, 8.0, 1.4)])
		"pine", "snowpine": _pine(12.0 + u * 4.0, 2.9 + u * 0.6, lo, hi, bark, k == "snowpine")
		"fir": _pine(11.0 + u * 5.0, 2.7 + u * 0.5, lo, hi, bark, true)
		"dwarfpine": _pine(3.0, 1.3, lo, hi, bark, false)
		"windpine": _pine(8.0 + u * 2.0, 2.5, lo, hi, bark, false, 1.6)
		"elder":
			var h := 14.0 + u * 5.0
			var top := _trunk(h, 1.45, bark, 1.2)
			for i in 6:
				var a := i * TAU / 6.0 + u
				tube([Vector3(cos(a), 0.05, sin(a)) * Vector3(3.6, 1, 3.6) - Vector3.UP * 0.3, Vector3(cos(a) * 1.7, 0.9, sin(a) * 1.7), Vector3(cos(a) * 0.8, 3.0, sin(a) * 0.8)], [0.2, 0.5, 0.6], bark.darkened(0.3), bark, 6)
			_crown(top, 8.0, 0.62, 7, lo.darkened(0.15), hi.darkened(0.1), 210, 1.0, bark)
		"moontree":
			var top := _trunk(6.5 + u * 1.5, 0.3, bark, 1.4)
			for i in 5: puff(top + Vector3(cos(i * 2.2) * 1.7, -2.4 + i * 1.15, sin(i * 2.2) * 1.7), Vector3(2.1, 0.85, 2.1) * (1.1 - i * 0.1), lo, hi, 96, 0.5, [top, Vector3(3.4, 3.6, 3.4)], 0.6, 0.14)
		"moonwood":
			_crown(_trunk(6.0 + u * 2.0, 0.32, bark, 1.4), 3.2, 0.8, 5, lo, hi, 120, 0.55, bark, 0.42)
		"twisted": _crown(_trunk(4.4, 0.36, bark, 2.2), 2.8, 0.55, 4, lo, hi, 90, 0.52, bark, 0.08)
		"acacia": _crown(_trunk(5.0 + u, 0.24, bark, 1.2), 3.8, 0.34, 6, lo, hi, 90, 0.44, bark)
		"palm":
			var h := 7.0 + u * 3.0
			var d := Vector3(1.6 * u + 0.5, 0, 0.6)
			tube([Vector3(0, -0.5, 0), d * 0.1 + Vector3.UP * h * 0.35, d * 0.45 + Vector3.UP * h * 0.7, d + Vector3.UP * h], [0.34, 0.24, 0.2, 0.17], bark, bark.lightened(0.25), 8)
			for i in 11:
				var a := i * TAU / 11.0 + R.randf() * 0.3
				frond(d + Vector3.UP * h, Vector3(cos(a), 0, sin(a)), 3.5, 0.55 - 0.3 * (i % 2), 0.95, 0.85, lo, hi, 0.0, 11, 0.6)
		"willow", "mangrove":
			var h := 5.5 + u * 2.0 if k == "willow" else 3.6
			var top := _trunk(h, 0.42, bark, 1.3)
			_crown(top, 3.4, 0.5, 5, lo, hi, 90, 0.5, bark)
			if k == "willow":
				for i in 64:
					var a := i * 2.4
					var q := 1.4 + 2.4 * sqrt(i / 64.0)
					var p := top + Vector3(cos(a) * q, 1.1 - q * 0.22, sin(a) * q)
					var long := R.randf_range(2.6, 5.0)
					var own := R.randf()
					for j in 7:
						var y := (j + R.randf() * 0.5) / 7.0
						leaf(p - Vector3.UP * long * y, Vector3(R.randf() - 0.5, -1.4, R.randf() - 0.5).normalized() * 0.62, Vector3(-sin(a), 0, cos(a)) * 0.15, Vector3(cos(a), 0.45, sin(a)).normalized(), Vector3.ZERO, col(hi.lerp(lo, y * 0.8 + R.randf() * 0.2)), 0.4 + 0.6 * y, own)
			else:
				for i in 7:
					var a := i * TAU / 7.0
					tube([Vector3(cos(a) * 2.0, -1.2, sin(a) * 2.0), Vector3(cos(a) * 1.2, 1.0, sin(a) * 1.2), Vector3(0, 2.2, 0)], [0.1, 0.13, 0.16], bark, bark, 5)
		"deadtree", "deadfir", "icetree":
			if k == "icetree": _bare(7.0, 0.3, col("#6ca8e8"), col("#e4f8ff"), 9, 0.35)
			else: _bare(8.0 if zone == "evernight" else 7.0, 0.32, bark.darkened(0.2), bark.lightened(0.15), 8)
		"glowcap":
			var h := 1.8 + u * 3.6
			var c: Array = [["#2c60d8", "#7cf4ff"], ["#a030c8", "#ff9cf0"], ["#188c98", "#8cffdc"]][R.randi() % 3]
			tube([Vector3(0, -0.4, 0), Vector3(0.1, h * 0.5, 0.05), Vector3(0.05, h, 0)], [h * 0.11, h * 0.07, h * 0.06], col("#8c84b0"), col("#d8d0f0", 0.2), 8)
			cap(Vector3(0.05, h * 0.95, 0), h * 0.46, h * 0.30, col(c[0]), col(c[1]), 0.6)
		"bush", "topiary": _bush(1.1 if zone != "frostfang" else 0.8, lo, hi, 110, 0.34, 0.12 if zone == "moonwhisper" else 0.0)
		"glowbush": _bush(1.0, col("#3830b8"), col("#88b8ff"), 110, 0.32, 0.55)
		"berrybush", "flowerbush", "rosebush":
			_bush(1.05, lo, hi, 100, 0.32)
			var c := col({"berrybush": "#d03050", "flowerbush": "#ff9cd0", "rosebush": "#ff6c8c"}[k])
			for i in 26:
				var v := Vector3(R.randfn(), absf(R.randfn()) + 0.2, R.randfn()).normalized()
				bloom(Vector3(0, 0.42, 0) + v * Vector3(0.95, 0.78, 0.95), 0.05 if k == "berrybush" else 0.13, 5, c, col("#fff0b0"), 0.0, R.randf())
		"drybush", "thorn":
			var h := 0.8 if k == "drybush" else 1.6 + u
			for i in 12:
				var a := i * 2.4
				var d := Vector3(cos(a), 0.9, sin(a)).normalized() * h
				tube([Vector3.ZERO, d * 0.55, d + Vector3(d.z, 0.0, -d.x) * 0.3], [0.05 * h, 0.03 * h, 0.006], bark, col("#d0a060") if k == "drybush" else col("#a050d0"), 4)
		"fern", "glowfern", "glowmoss":
			var g := 0.55 if k == "glowfern" else 0.0
			var c := [col("#1c70b0"), col("#5cf4e0")] if k == "glowfern" else [lo, hi]
			for i in 9: frond(Vector3.ZERO, Vector3(cos(i * 0.7), 0, sin(i * 0.7)), 0.75, 1.0, 0.85, 0.26, c[0], c[1], g, 7)
		"heather", "alpine", "thrift", "clover": _flowers(col(BLOOM[k][0]), col(BLOOM[k][1]), 0.32, 14, 0.07, lo, hi, 0.0, 5)
		"daisy", "poppy", "bluebell", "buttercup", "tulip", "flowerbed": _flowers(col(BLOOM[k][0]), col(BLOOM[k][1]), 0.46, 11, 0.10, lo, hi)
		"sunflower": _flowers(col(BLOOM[k][0]), col(BLOOM[k][1]), 1.7, 4, 0.26, lo, hi, 0.0, 11)
		"moonflower", "nightrose", "starflower", "frostflower", "desertrose", "aloe", "pitcher": _flowers(col(BLOOM[k][0]), col(BLOOM[k][1]), 0.6, 7, 0.14, lo, hi, 0.0 if k in ["desertrose", "aloe"] else 0.6, 6)
		"reeds", "papyrus", "cattail", "tallgrass", "seagrass", "kelp":
			blades(Vector3.ZERO, 20, {"tallgrass": 0.8, "seagrass": 0.7, "kelp": 0.4}.get(k, 1.7), 0.05, 0.42, 0.32, lo, hi.lerp(col("#e8d890"), 0.25), 0.0, 4)
			if k == "cattail": for i in 5: tube([Vector3(cos(i * 2.4) * 0.3, 1.35, sin(i * 2.4) * 0.3), Vector3(cos(i * 2.4) * 0.32, 1.7, sin(i * 2.4) * 0.32)], [0.045, 0.04], col("#6c4428"), col("#8c5c38"), 6)
		"violetgrass": blades(Vector3.ZERO, 22, 0.75, 0.05, 0.4, 0.4, col("#4c28a0"), col("#d08cff"), 0.4, 4)
		"lily":
			for i in 5:
				var p := Vector3(cos(i * 2.4), 0, sin(i * 2.4)) * sqrt(i / 5.0) * 0.75 + Vector3.UP * 0.03
				var s := _put(p, Vector3.UP, col(lo.lerp(hi, 0.6)))
				for j in 11: _put(p + Vector3(cos(j * 0.55 + i), 0.02, sin(j * 0.55 + i)) * Vector3(0.32, 1, 0.32), Vector3.UP, col(lo.lerp(hi, 0.35)))
				for j in 10: ix.append_array([s, s + 2 + j, s + 1 + j])
			bloom(Vector3(0.1, 0.06, 0), 0.2, 8, col("#ffb0d8" if zone != "moonwhisper" else "#a0fff0"), col("#ffe070"), 0.5 if zone == "moonwhisper" else 0.0)
		"mushrooms", "gleamcaps":
			for i in 5:
				var p := Vector3(cos(i * 2.4), 0, sin(i * 2.4)) * sqrt(i / 5.0) * 0.32
				var h := R.randf_range(0.14, 0.36)
				tube([p - Vector3.UP * 0.1, p + Vector3.UP * h], [0.035, 0.025], col("#d8ccc0"), col("#f4ece0"), 5)
				if k == "mushrooms": cap(p + Vector3.UP * h * 0.95, 0.12 + h * 0.2, 0.1, col("#b83c30"), col("#ff7c58"), 0.0)
				else: cap(p + Vector3.UP * h * 0.95, 0.12 + h * 0.2, 0.1, col("#2c70e0"), col("#80fff0"), 0.75)
		"cactus":
			var h := 1.2 + u * 2.4
			tube([Vector3(0, -0.3, 0), Vector3(0, h * 0.5, 0), Vector3(0, h, 0), Vector3(0, h + 0.18, 0)], [0.26, 0.30, 0.24, 0.04], col("#3c7c48"), col("#7cc068"), 9)
			for i in 2:
				var a := i * PI + u
				var d := Vector3(cos(a), 0, sin(a))
				tube([Vector3(0, h * 0.4, 0), d * 0.6 + Vector3.UP * h * 0.42, d * 0.68 + Vector3.UP * h * 0.8], [0.13, 0.15, 0.05], col("#3c7c48"), col("#7cc068"), 7)
			bloom(Vector3(0, h + 0.18, 0), 0.16, 7, col("#ff6cb0"), col("#ffe070"))
		"rock", "barnacle_rock": stone(Vector3(0, 0.15, 0), Vector3(0.75 + u * 0.5, 0.55 + u * 0.35, 0.7), s0, s1, 9, moss)
		"boulder", "mound": stone(Vector3(0, 0.7, 0), Vector3(1.8, 1.6, 1.6), s0, s1, 11, moss)
		"cliff":
			for i in 4: stone(Vector3((i - 1.5) * 2.1, 2.4 + R.randf() * 1.6, R.randf() - 0.5), Vector3(1.9, 4.4 + R.randf() * 1.5, 1.9), s0, s1, 10, moss)
		"spire", "seastack", "icespire", "mesa":
			var h := {"spire": 20.0, "seastack": 18.0, "icespire": 15.0, "mesa": 16.0}[k] as float
			if k == "icespire": for i in 6: prism(Vector3(cos(i * 1.1) * 1.6, -0.6, sin(i * 1.1) * 1.6), Vector3(cos(i * 1.1) * 0.22, 1, sin(i * 1.1) * 0.22) * h * R.randf_range(0.4, 1.0), 1.3, col("#4c8ce0"), col("#dcf4ff"), 0.35)
			else: for i in 4: stone(Vector3(cos(i * 1.9) * (2.0 if k != "mesa" else 4.5), h * (0.42 - i * 0.07), sin(i * 1.9) * (2.0 if k != "mesa" else 4.5)), Vector3(3.0 if k != "mesa" else 6.5, h * (0.62 - i * 0.12), 3.0 if k != "mesa" else 6.0), s0, s1, 12, moss)
		"floating_rock":
			var q := 2.0 + u * 3.0
			stone(Vector3(0, -q * 0.35, 0), Vector3(q, q * 0.95, q * 0.85), s0, s1, 12, moss)
			for i in 3: prism(Vector3(cos(i * 2.1) * q * 0.4, -q * 0.7, sin(i * 2.1) * q * 0.4), Vector3(cos(i * 2.1) * 0.3, -1.0, sin(i * 2.1) * 0.3) * q * 0.7, q * 0.10, col("#6030d0"), col("#c8a0ff"), 0.7)
		"standing_stone", "fairy_stone", "obelisk", "grave", "statue", "ruin_statue", "frozen_man", "cocoon":
			var h := {"standing_stone": 3.6, "fairy_stone": 2.0, "obelisk": 9.0, "grave": 1.1, "statue": 5.0, "ruin_statue": 6.0, "frozen_man": 2.2, "cocoon": 1.8}[k] as float
			var c := [col("#7cb8f0"), col("#e4f8ff")] if k == "frozen_man" else [col("#b0a8c0"), col("#f0ecf8")] if k == "cocoon" else [s0, s1]
			stone(Vector3(0, h * 0.42, 0), Vector3(h * 0.24, h * 0.62, h * 0.15), c[0], c[1], 8, null if k in ["cocoon", "obelisk"] else moss)
			if k in ["standing_stone", "fairy_stone"]:
				for i in 3: block(Vector3(0, h * (0.35 + i * 0.2), h * 0.115), Vector3(h * 0.045, h * 0.045, h * 0.03), 0.0, col("#60e8ff", 0.9), col("#c0ffff", 0.95), 0.4 + i)
		"crystal", "crystal_small", "crystal_giant", "shard", "iceshard":
			var h := {"crystal": 2.6, "crystal_small": 0.7, "crystal_giant": 10.0, "shard": 4.0, "iceshard": 2.4}[k] as float * (0.7 + 0.6 * u)
			var c: Array = {"evernight": [["#4c20b8", "#c890ff"]], "frostfang": [["#4c8ce0", "#dcf4ff"]], "moonwhisper": [["#1c70c8", "#8cf8ff"], ["#8030c8", "#ffa8ff"]]}.get(zone, [["#c03cc0", "#ffc0f4"], ["#3468e0", "#b0e8ff"], ["#7c40e0", "#e0b8ff"]])
			var q: Array = c[R.randi() % c.size()]
			for i in 7:
				var a := i * 2.4 + u
				var d := Vector3(cos(a) * 0.45, 1.0, sin(a) * 0.45) if i else Vector3(0.08, 1, 0.05)
				prism(Vector3(cos(a), 0, sin(a)) * h * 0.10 * mini(i, 1) - Vector3.UP * h * 0.08, d.normalized() * h * (1.0 if i == 0 else R.randf_range(0.32, 0.72)), h * (0.13 if i == 0 else 0.085), col(q[0]), col(q[1]), 0.5)
			stone(Vector3.ZERO, Vector3(h * 0.34, h * 0.09, h * 0.32), s0, s1, 7, null, 1)
		"ruin_column": _column(2.0 + u * 4.0, 0.5, s0, s1, u > 0.5)
		"ruin_wall":
			for i in 4: block(Vector3(-1.9 + i * 1.25, 0.9 + R.randf() * 0.8, 0), Vector3(0.64, 1.0 + R.randf() * 1.0, 0.4), (R.randf() - 0.5) * 0.12, s0, s1)
		"ruin_arch", "fairy_arch", "rockarch":
			var h := {"ruin_arch": 5.0, "fairy_arch": 4.0, "rockarch": 8.0}[k] as float
			for i in 11:
				var a := PI * i / 10.0
				stone(Vector3(cos(a) * h * 0.55, sin(a) * h * 0.85, 0), Vector3(1, 1, 1) * h * 0.13, s0, s1, 7, moss, 1)
		"tomb", "sarcophagus":
			block(Vector3(0, 0.4, 0), Vector3(1.1, 0.55, 0.6) if k == "sarcophagus" else Vector3(1.6, 1.2, 1.4), 0.0, s0, s1)
			block(Vector3(0, 1.05 if k == "sarcophagus" else 1.8, 0), Vector3(1.2, 0.12, 0.7) if k == "sarcophagus" else Vector3(1.8, 0.2, 1.6), 0.0, s0, s1)
		"log", "driftwood":
			tube([Vector3(-1.9, 0.25, 0), Vector3(0, 0.32, 0.1), Vector3(1.9, 0.22, 0)], [0.34, 0.30, 0.24], bark if k == "log" else col("#a89c90"), bark.lightened(0.15) if k == "log" else col("#dcd4c8"), 9)
		"stump": tube([Vector3(0, -0.4, 0), Vector3(0, 0.15, 0), Vector3(0, 0.55, 0), Vector3(0, 0.56, 0)], [0.62, 0.42, 0.36, 0.0], bark.darkened(0.1), col("#e0b888"), 10)
		"root": for i in 2: tube([Vector3(-2.8, -0.5, i * 0.5), Vector3(-1.7, 1.7, i * 0.3), Vector3(0, 2.4 + i * 0.2, 0), Vector3(1.8, 1.6, -i * 0.3), Vector3(2.9, -0.5, -i * 0.4)], [0.5, 0.36, 0.3, 0.34, 0.5], bark.darkened(0.2), bark.lightened(0.05), 7)
		"ribs", "bones", "dragonbone", "whalebone", "skull", "nest":
			var q := {"ribs": 5.0, "bones": 1.4, "dragonbone": 6.0, "whalebone": 5.0, "skull": 3.0, "nest": 1.8}[k] as float
			var c := [col("#a89878"), col("#f4ecd8")] if k != "nest" else [bark, bark.lightened(0.3)]
			if k == "skull": stone(Vector3(0, q * 0.35, 0), Vector3(q * 0.6, q * 0.5, q * 0.8), c[0], c[1], 6)
			elif k == "nest": for i in 26: tube([Vector3(cos(i * 0.9), 0.2 + (i % 5) * 0.12, sin(i * 0.9)) * q * 0.9, Vector3(cos(i * 0.9 + 0.9), 0.25 + (i % 4) * 0.13, sin(i * 0.9 + 0.9)) * q], [0.06, 0.03], c[0], c[1], 4)
			else: for i in 5: for e in [-1.0, 1.0]: tube([Vector3(0, 0.0, (i - 2) * q * 0.26), Vector3(e * q * 0.42, q * 0.32, (i - 2) * q * 0.27), Vector3(e * q * 0.22, q * (0.78 - absf(i - 2) * 0.1), (i - 2) * q * 0.28)], [q * 0.05, q * 0.045, q * 0.012], c[0], c[1], 6)
		"snowdrift": stone(Vector3(0, -0.1, 0), Vector3(2.4, 0.7, 1.7), col("#a8c0ec"), col("#f6faff"), 3)
		"comb": for i in 5: stone(Vector3(cos(i * 1.3) * 0.8, 0.8 + i * 0.4, sin(i * 1.3) * 0.8), Vector3(0.9, 0.9, 0.9), col("#c87818"), col("#ffd45c"), 9, null, 1, 0.12)
		"coral", "shell":
			var c: Array = [["#e04870", "#ffb0a8"], ["#d08030", "#ffe0a0"], ["#5048c0", "#c0a8ff"]][R.randi() % 3]
			if k == "shell": stone(Vector3(0, 0.15, 0), Vector3(0.5, 0.35, 0.4), col("#e8a890"), col("#fff0e4"), 5)
			else: for i in 8: tube([Vector3.ZERO, Vector3(cos(i * 0.8) * 0.3, 0.6, sin(i * 0.8) * 0.3), Vector3(cos(i * 0.8) * 0.6, 1.0 + R.randf() * 0.6, sin(i * 0.8) * 0.6)], [0.13, 0.10, 0.05], col(c[0]), col(c[1]), 6)
		"web":
			for i in 14:
				var a := i * TAU / 14.0
				tube([Vector3(0, 2.2, 0), Vector3(cos(a) * 2.4, 2.2 + sin(a) * 2.2, 0)], [0.012, 0.02], col("#e0e0f8", 0.3), col("#e0e0f8", 0.3), 3)
				for j in 4: tube([Vector3(cos(a), sin(a), 0) * (0.5 + j * 0.5) + Vector3(0, 2.2, 0), Vector3(cos(a + 0.45), sin(a + 0.45), 0) * (0.5 + j * 0.5) + Vector3(0, 2.2, 0)], [0.010, 0.010], col("#e0e0f8", 0.3), col("#e0e0f8", 0.3), 3)

# ---------------------------------------------------------------- what hangs in the sky

## An isle of Evernight, some 100 m wide, nought in the middle of its upper face; the Zite, 150 m high, nought at its lower tip.
func _land(kind: String) -> void:
	if kind == "zite":
		prism(Vector3(0, 70, 0), Vector3(2, 80, 0), 24.0, col("#8c5cff"), col("#5cf4ff"), 0.7, 7)
		prism(Vector3(0, 71, 0), Vector3(-3, -71, 2), 24.0, col("#8c5cff"), col("#c05cff"), 0.7, 7)
		for i in 9:
			var a := i * 2.4
			prism(Vector3(cos(a) * 17.0, 58.0 + (i % 3) * 9.0, sin(a) * 17.0), Vector3(cos(a) * 14.0, 34.0 + (i % 4) * 7.0, sin(a) * 14.0), 7.0, col("#a06cff"), col("#7cf0ff"), 0.7)
		return
	var r := 74.0 if kind == "isle_castle" else R.randf_range(38.0, 56.0)
	var lo := col("#3a2c68")
	var hi := col("#8c78b8")
	stone(Vector3(0, -r * 0.30, 0), Vector3(r, r * 0.42, r * R.randf_range(0.75, 1.0)), lo, hi, 12, col("#4c5cb0"), 2)
	for i in 9:
		var a := i * 2.4 + R.randf()
		var d := r * sqrt((i + 0.4) / 9.0) * 0.72
		var h := r * lerpf(0.95, 0.35, d / r)
		stone(Vector3(cos(a) * d, -r * 0.42, sin(a) * d), Vector3(r * 0.24, h, r * 0.22), lo * 0.85, hi * 0.9, 8, null, 2)
	for i in at.size():
		if at[i].y > 0.0: at[i].y *= 0.10
	for i in 5:
		var a := i * 1.3 + 0.4
		prism(Vector3(cos(a) * r * 0.4, -r * 0.62, sin(a) * r * 0.4), Vector3(cos(a) * 6.0, -r * R.randf_range(0.3, 0.6), sin(a) * 6.0), r * 0.055, col("#a05cff"), col("#ff8cf4"), 0.75)
	var castle := kind == "isle_castle"
	for i in 13 if castle else 9:
		var a := i * 2.4
		var d := r * (0.62 + 0.22 * R.randf())
		var p := Vector3(cos(a) * d, 0.5, sin(a) * d)
		tube([p - Vector3(0, 3, 0), p + Vector3(0.5, 5, 0)], [1.0, 0.6], col("#483868"), col("#5c4880"))
		puff(p + Vector3(0.5, 8, 0), Vector3(6.0, 4.6, 6.0) * R.randf_range(0.7, 1.25), col("#2c30a0"), col("#8c9cff"), 40, 1.5, [p + Vector3(0.5, 6, 0), Vector3(6, 5, 6)], 0.0)
	var many := 13 if castle else R.randi_range(0, 3)
	for i in many:
		var a := i * 2.4
		var d := r * 0.42 * sqrt(float(i) / maxf(1.0, many))
		var h := (lerpf(66.0, 22.0, sqrt(float(i) / many)) if castle else 20.0) * R.randf_range(0.85, 1.15)
		var w := lerpf(6.2, 3.0, float(i) / many) if castle else 3.2
		var p := Vector3(cos(a) * d, -1.0, sin(a) * d)
		tube([p, p + Vector3(0, h * 0.75, 0), p + Vector3(0, h * 0.78, 0), p + Vector3(0, h * 0.86, 0)], [w * 1.12, w, w * 1.3, w * 1.25], col("#5c5490"), col("#b0a4d8"), 9)
		tube([p + Vector3(0, h * 0.86, 0), p + Vector3(0, h * 1.02, 0), p + Vector3(0, h * 1.42, 0)], [w * 1.5, w * 0.8, 0.05], col("#2478a8"), col("#6cf4ec"), 9)
		for k in 6:
			var b := k * 1.05 + a
			var q := p + Vector3(cos(b) * w * 1.03, h * (0.25 + 0.09 * k), sin(b) * w * 1.03)
			prism(q, Vector3(0, 2.4, 0), 0.6, col("#ffb45c"), col("#ffe49c"), 0.9, 4)
	if castle:
		for i in 12:
			var a := i * TAU / 12.0
			block(Vector3(cos(a) * r * 0.5, 3.0, sin(a) * r * 0.5), Vector3(r * 0.135, 6.0, 1.6), -a + PI * 0.5, col("#5c5490"), col("#a498cc"))
