class_name FxMesh
extends RefCounted
## The shapes the effects are drawn on, each made once when it is first asked for: FxMesh.of("swarm48"). A number at the end is how many. What the corners carry is told in the shader that draws it (shaders/fx/).

static var _all := {}

static func of(name: String) -> RID:
	if not _all.has(name): _all[name] = _make(name)
	return (_all[name] as Mesh).get_rid()

static func fresh() -> void: _all.clear()

static func _make(name: String) -> Mesh:
	var n := name.lstrip("abcdefghijklmnopqrstuvwxyz_").to_int()
	match name.rstrip("0123456789"):
		"quad": return _cards(1)
		"swarm": return _cards(n)
		"flame": return _flame(n)
		"strip": return _strip(n)
		"bolt": return _bolt()
		"box":
			var b := BoxMesh.new()
			b.size = Vector3.ONE * 2.0
			return b
		"ball": return _turned(func(v: float) -> Vector2: return Vector2(sin(v * PI), -cos(v * PI)), 28, 16)
		"dome": return _turned(func(v: float) -> Vector2: return Vector2(cos(v * PI / 2.0), sin(v * PI / 2.0)), 32, 10)
		"tube": return _turned(func(v: float) -> Vector2: return Vector2(1.0, v), 40, 10)
		"horn": return _turned(func(v: float) -> Vector2: return Vector2(0.16 + 0.84 * pow(v, 1.4), v), 40, 18)      # a whirl that stands: narrow at its foot
		"cone": return _cone()
		"wave": return _wave()
		"gem": return _gem()
		"crystals": return _crystals(n)
		"spear": return _spear()
		"rock": return _rock()
		"rubble": return _rubble(n)
		"blade": return _blade()
		"bird": return _bird()
		"blades": return _blades(n)
	push_warning("FxMesh: there is no '%s'" % name)
	return _cards(1)

# ---------------------------------------------------------------- putting one together

class Build:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var uv := PackedVector2Array()
	var c := PackedFloat32Array()
	var ix := PackedInt32Array()
	func at(p: Vector3, u := Vector2.ZERO, own := Vector4.ZERO, nor := Vector3.UP) -> int:
		v.append(p); n.append(nor); uv.append(u); c.append_array([own.x, own.y, own.z, own.w])
		return v.size() - 1
	func quad(a: int, b: int, d: int, e: int) -> void: ix.append_array([a, b, d, a, d, e])
	## A face with its own corners, so that it is flat.
	func face(q: Array[Vector3], own := Vector4.ZERO, u := Vector2.ZERO) -> void:
		var nor := (q[2] - q[0]).cross(q[1] - q[0]).normalized()
		var f := at(q[0], u, own, nor)
		for i in range(1, q.size()): at(q[i], u, own, nor)
		for i in range(1, q.size() - 1): ix.append_array([f, f + i, f + i + 1])
	## The same, and each corner knows how far across the face it lies (-1..1) and how wide the face is there: so its edges can shine (ice.gdshaderinc).
	func edged(q: Array[Vector3], own: Vector4, across: Array[Vector2]) -> void:
		face(q, own)
		for i in q.size(): uv[uv.size() - q.size() + i] = Vector2(across[i].x, across[i].y + 2.0)
	func done() -> ArrayMesh:
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v
		a[Mesh.ARRAY_NORMAL] = n
		a[Mesh.ARRAY_TEX_UV] = uv
		a[Mesh.ARRAY_CUSTOM0] = c
		a[Mesh.ARRAY_INDEX] = ix
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		return m

static func _dice(s: int) -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new()
	r.seed = s
	return r

static func _cards(n: int) -> ArrayMesh:
	var b := Build.new()
	var r := _dice(n)
	for i in n:
		var own := Vector4(r.randf(), (i + r.randf()) / n, r.randf(), r.randf())
		var f := b.at(Vector3(-0.5, -0.5, 0), Vector2(0, 1), own)
		b.at(Vector3(0.5, -0.5, 0), Vector2(1, 1), own)
		b.at(Vector3(0.5, 0.5, 0), Vector2(1, 0), own)
		b.at(Vector3(-0.5, 0.5, 0), Vector2(0, 0), own)
		b.quad(f, f + 1, f + 2, f + 3)
	return b.done()

static func _flame(n: int) -> ArrayMesh:
	var b := Build.new()
	var r := _dice(40 + n)
	for i in n:
		var a := i * 2.4
		var d := 0.0 if i == 0 else 0.34 * sqrt(float(i) / n)
		var own := Vector4(cos(a) * d, sin(a) * d, r.randf(), 1.0 if i == 0 else 0.92 - 0.5 * float(i) / n + r.randf() * 0.12)
		var f := b.at(Vector3.ZERO, Vector2(0, 1), own)
		b.at(Vector3.ZERO, Vector2(1, 1), own)
		b.at(Vector3.ZERO, Vector2(1, 0), own)
		b.at(Vector3.ZERO, Vector2(0, 0), own)
		b.quad(f, f + 1, f + 2, f + 3)
	return b.done()

static func _strip(n: int) -> ArrayMesh:
	var b := Build.new()
	for i in n + 1:
		for j in 2: b.at(Vector3(float(i) / n, 0, j), Vector2(float(i) / n, j))
		if i: b.quad(i * 2 - 2, i * 2 - 1, i * 2 + 1, i * 2)
	return b.done()

## So many swords of a round, each a strip of 26 steps that its shader (storm) lays along the circle.
static func _blades(n: int) -> ArrayMesh:
	var b := Build.new()
	var r := _dice(70 + n)
	for q in n:
		var own := Vector4(float(q) / n, r.randf(), r.randf(), 0)
		for i in 27:
			for j in 2: b.at(Vector3.ZERO, Vector2(i / 26.0, j), own)
			var f := b.v.size() - 2
			if i: b.quad(f - 2, f - 1, f + 1, f)
	return b.done()

## A stem of 72 steps and nine forks of 14.
static func _bolt() -> ArrayMesh:
	var b := Build.new()
	for q in 10:
		var n := 72 if q == 0 else 14
		for i in n + 1:
			var f := b.at(Vector3.ZERO, Vector2(float(i) / n, 0), Vector4(float(i) / n, -1, q, 0))
			b.at(Vector3.ZERO, Vector2(float(i) / n, 1), Vector4(float(i) / n, 1, q, 0))
			if i: b.quad(f - 2, f - 1, f + 1, f)
	return b.done()

## An outline turned about the y axis. UV.x round, UV.y along the outline.
static func _turned(line: Callable, round_: int, high: int) -> ArrayMesh:
	var b := Build.new()
	for j in high + 1:
		var v := float(j) / high
		var p: Vector2 = line.call(v)
		var q: Vector2 = line.call(minf(v + 0.01, 1.0)) - line.call(minf(v + 0.01, 1.0) - 0.01)
		for i in round_ + 1:
			var a := TAU * i / round_
			b.at(Vector3(sin(a) * p.x, p.y, cos(a) * p.x), Vector2(float(i) / round_, v), Vector4.ZERO, Vector3(sin(a) * q.y, -q.x, cos(a) * q.y).normalized())
			if i and j:
				var k := j * (round_ + 1) + i
				b.quad(k - round_ - 2, k - round_ - 1, k, k - 1)
	return b.done()

## A breath: its mouth at 0, 1 long ahead (+z), 1 wide at its end when it is not scaled. UV.y ahead.
static func _cone() -> ArrayMesh:
	var b := Build.new()
	for j in 15:
		var v := j / 14.0
		var w := 0.04 + 0.96 * pow(v, 0.85)
		for i in 33:
			var a := TAU * i / 32
			b.at(Vector3(sin(a) * w, cos(a) * w, v), Vector2(i / 32.0, v), Vector4.ZERO, Vector3(sin(a), cos(a), -0.8).normalized())
			if i and j:
				var k := j * 33 + i
				b.quad(k - 34, k - 33, k, k - 1)
	return b.done()

## A wave 2 wide (x) and 1 high that curls over ahead (+z).
static func _wave() -> ArrayMesh:
	var b := Build.new()
	for j in 13:
		var v := j / 12.0
		var a := -0.35 + v * 2.5
		for i in 25:
			var x := i / 12.0 - 1.0
			b.at(Vector3(x, sin(minf(a, 1.9)) * 0.62 + 0.34 - (0.12 * maxf(0.0, a - 1.9)), -cos(a) * 0.55 - 0.1 * x * x), Vector2(i / 24.0, v), Vector4.ZERO, Vector3(0, sin(a), -cos(a)).normalized())
			if i and j:
				var k := j * 25 + i
				b.quad(k - 26, k - 25, k, k - 1)
	return b.done()

## A ball of flat faces: ice about somebody.
static func _gem() -> ArrayMesh:
	var b := Build.new()
	var r := _dice(5)
	var rows: Array[Array] = []
	for j in 6:
		var v := j / 5.0
		var row: Array[Vector3] = []
		for i in 8:
			var a := TAU * (i + 0.5 * (j % 2)) / 8
			var w := sin(v * PI) * (0.92 + r.randf() * 0.16) if j > 0 and j < 5 else 0.0
			row.append(Vector3(sin(a) * w, -cos(v * PI), cos(a) * w))
		rows.append(row)
	for j in 5:
		for i in 8:
			var p: Vector3 = rows[j][i]; var q: Vector3 = rows[j][(i + 1) % 8]; var s: Vector3 = rows[j + 1][i]; var t: Vector3 = rows[j + 1][(i + 1) % 8]
			var u := Vector2(i / 8.0, j / 5.0)
			if j % 2 == 0:
				b.face([p, s, q] as Array[Vector3], Vector4.ZERO, u)
				b.face([q, s, t] as Array[Vector3], Vector4.ZERO, u + Vector2(0.03, 0.02))
			else:
				b.face([p, s, t] as Array[Vector3], Vector4.ZERO, u)
				b.face([p, t, q] as Array[Vector3], Vector4.ZERO, u + Vector2(0.03, 0.02))
	return b.done()

const SQUARE: Array[Vector2] = [Vector2(-1, 1), Vector2(1, 1), Vector2(1, 1), Vector2(-1, 1)]
const POINT: Array[Vector2] = [Vector2(-1, 1), Vector2(1, 1), Vector2(0, 0)]
static func _crystal(b: Build, foot: Vector3, way: Vector3, long: float, thick: float, own: float) -> void:
	var x := way.cross(Vector3(0.31, 0.2, 0.9)).normalized()
	var y := way.cross(x)
	var o := Vector4(foot.x, foot.y, foot.z, own)
	var tip := foot + way * long + x * thick * 0.35
	for i in 6:
		var a := TAU * i / 6; var c := TAU * (i + 1) / 6
		var p := (x * cos(a) + y * sin(a)) * thick * (1.0 if i % 2 else 0.8); var q := (x * cos(c) + y * sin(c)) * thick * (0.8 if i % 2 else 1.0)
		var h := long * (0.70 if i % 2 else 0.60); var g := long * (0.60 if i % 2 else 0.70)
		b.edged([foot + p * 0.72, foot + q * 0.72, foot + q + way * g, foot + p + way * h] as Array[Vector3], o, SQUARE)
		b.edged([foot + p + way * h, foot + q + way * g, tip] as Array[Vector3], o, POINT)

## A ring of crystals that lean outward, within 1 m: how many.
static func _crystals(n: int) -> ArrayMesh:
	var b := Build.new()
	var r := _dice(n * 3 + 1)
	for i in n:
		var a := i * 2.39996
		var d := sqrt((i + 0.3) / n) * 0.86
		var foot := Vector3(sin(a) * d, -0.05, cos(a) * d)
		var way := (Vector3(sin(a), 0, cos(a)) * (0.15 + d * 0.55) + Vector3(r.randf() - 0.5, 0, r.randf() - 0.5) * 0.35 + Vector3.UP).normalized()
		_crystal(b, foot, way, (0.30 + r.randf() * 0.42) * (1.15 - d * 0.35), 0.055 + r.randf() * 0.05, clampf(d * 0.8 + r.randf() * 0.2, 0.0, 1.0))
	return b.done()

## One long splinter, 1 m, its point ahead (+z).
static func _spear() -> ArrayMesh:
	var b := Build.new()
	var o := Vector4(0, 0, 0, 0.5)
	for i in 5:
		var a := TAU * i / 5; var c := TAU * (i + 1) / 5
		var p := Vector3(cos(a), sin(a), 0) * 0.13; var q := Vector3(cos(c), sin(c), 0) * 0.13
		b.face([Vector3(0, 0, -0.42), q * 0.75 + Vector3(0, 0, 0.0), p * 0.75 + Vector3(0, 0, 0.0)] as Array[Vector3], o)
		b.edged([p * 0.75, q * 0.75, q + Vector3(0, 0, 0.12), p + Vector3(0, 0, 0.16)] as Array[Vector3], o, SQUARE)
		b.edged([p + Vector3(0, 0, 0.16), q + Vector3(0, 0, 0.12), Vector3(0, 0, 0.62)] as Array[Vector3], o, POINT)
	return b.done()

static func _lump(b: Build, at: Vector3, s: float, r: RandomNumberGenerator, own: Vector4, fine := false) -> void:
	var t := (1.0 + sqrt(5.0)) / 2.0
	var p: Array[Vector3] = [Vector3(-1, t, 0), Vector3(1, t, 0), Vector3(-1, -t, 0), Vector3(1, -t, 0), Vector3(0, -1, t), Vector3(0, 1, t), Vector3(0, -1, -t), Vector3(0, 1, -t), Vector3(t, 0, -1), Vector3(t, 0, 1), Vector3(-t, 0, -1), Vector3(-t, 0, 1)]
	var f := [0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1]
	var made := {}
	var push := func(q: Vector3) -> Vector3:
		var k := (q * 100.0).round()
		if not made.has(k): made[k] = q.normalized() * (0.80 + r.randf() * 0.36)
		return made[k]
	for i in range(0, 60, 3):
		var a := p[f[i]].normalized(); var c := p[f[i + 1]].normalized(); var d := p[f[i + 2]].normalized()
		var tri: Array = [[a, c, d]]
		if fine: tri = [[a, (a + c).normalized(), (a + d).normalized()], [c, (c + d).normalized(), (a + c).normalized()], [d, (a + d).normalized(), (c + d).normalized()], [(a + c).normalized(), (c + d).normalized(), (a + d).normalized()]]
		for q: Array in tri: b.face([at + push.call(q[0]) * s, at + push.call(q[2]) * s, at + push.call(q[1]) * s] as Array[Vector3], own)

static func _rock() -> ArrayMesh:
	var b := Build.new()
	_lump(b, Vector3.ZERO, 1.0, _dice(9), Vector4.ZERO, true)
	return b.done()

## Pieces within 1 m of each other: how many. Each knows its own middle, so that they can fly apart.
static func _rubble(n: int) -> ArrayMesh:
	var b := Build.new()
	var r := _dice(n)
	for i in n:
		var a := r.randf() * TAU
		var m := Vector3(sin(a), 0, cos(a)) * sqrt(r.randf()) * 0.7 + Vector3(0, 0.1, 0)
		_lump(b, m, 0.05 + 0.12 * pow(r.randf(), 2.0), r, Vector4(m.x, m.y, m.z, r.randf()))
	return b.done()

## A great sword of light, 1 m from its point (0) up, flat to the front.
static func _blade() -> ArrayMesh:
	var b := Build.new()
	var o := Vector4(0, 0, 0, 0.5)
	for s: float in [1.0, -1.0]:
		var e := 0.018 * s
		for x: float in [1.0, -1.0]:
			var q: Array = [[Vector3(0, 0, 0), Vector3(0.088 * x, 0.15, 0), Vector3(0, 0.15, e)], [Vector3(0, 0.15, e), Vector3(0.088 * x, 0.15, 0), Vector3(0.066 * x, 0.76, 0), Vector3(0, 0.76, e)],
				[Vector3(0, 0.76, e * 1.6), Vector3(0.17 * x, 0.735, 0), Vector3(0.15 * x, 0.785, 0), Vector3(0, 0.80, e * 1.6)], [Vector3(0, 0.80, e), Vector3(0.020 * x, 0.80, 0), Vector3(0.018 * x, 0.94, 0), Vector3(0, 0.94, e)], [Vector3(0, 0.93, e * 1.8), Vector3(0.036 * x, 0.965, 0), Vector3(0, 1.0, 0)]]
			for f: Array in q:
				var t: Array[Vector3] = []
				t.assign(f)
				if x * s > 0.0: t.reverse()
				b.face(t, o)
	return b.done()

static func _bird() -> ArrayMesh:
	var b := Build.new()
	var r := _dice(3)
	var band := func(kind: float, side: float, i: float, steps: int) -> void:
		var own := Vector4(kind, side, i, r.randf())
		for j in steps + 1:
			var f := b.at(Vector3.ZERO, Vector2(float(j) / steps, 0), own)
			b.at(Vector3.ZERO, Vector2(float(j) / steps, 1), own)
			if j: b.quad(f - 2, f - 1, f + 1, f)
	for side: float in [1.0, -1.0]: for i in 15: band.call(0.0, side, (i + 0.5) / 15.0, 7)
	for i in 5: band.call(1.0, 1.0, i / 4.0, 16)
	for i in 4: band.call(2.0, 1.0, i / 4.0, 12)
	for i in 3: band.call(3.0, 1.0, i / 2.0, 6)
	return b.done()
