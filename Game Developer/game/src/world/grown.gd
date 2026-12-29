class_name Grown
## Shapes made in code when they are first asked for, instead of read from world/shapes: the plants of the desert, a dead tree, a town's palisade, the arch of a gate. This is how a new tree is made without any other
## program: a trunk is a tube along a few points (`tube`), a leaf a flat strip (`blade`), and each corner says its colour and how much it sways. Every shape comes in two finenesses, 0 near and 1 further off.
## A name ends in _1, _2 ...: another number, other dice, another plant.

const MAKE := ["cactus", "ball", "palm", "dead", "dry", "agave", "palisade", "arch", "slab", "board"]
const COLOUR := Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT

static func knows(name: String) -> bool: return name.get_slice("_", 0) in MAKE

## What Things must know of it, as a line of world/shapes.json says it of the others.
static func info(name: String) -> Dictionary:
	match name.get_slice("_", 0):
		"cactus": return {"mat": "grown", "lods": 2, "full": 30, "end": 420, "big": 1, "r": 0.24, "top": 3.0, "shade": 0.8}
		"ball": return {"mat": "grown", "lods": 2, "full": 20, "end": 90}
		"palm": return {"mat": "palm", "lods": 2, "full": 30, "end": 420, "big": 1, "r": 0.20, "top": 6.0, "shade": 2.4}
		"dead": return {"mat": "thing", "lods": 2, "full": 30, "end": 420, "big": 1, "r": 0.24, "top": 5.0}
		"dry": return {"mat": "palm", "lods": 2, "full": 20, "end": 90}
		"agave": return {"mat": "palm", "lods": 2, "full": 20, "end": 90}
		"palisade": return {"mat": "thing", "lods": 2, "full": 26, "end": 420, "big": 1, "solid": [[-1.55, -0.2, 1.55, 0.2]], "top": 3.0}
		"arch": return {"mat": "rock", "lods": 1, "full": 40, "end": 500, "big": 1, "solid": [[-2.6, -0.55, -1.6, 0.55], [1.6, -0.55, 2.6, 0.55]], "top": 4.4}
		"board": return {"mat": "thing", "lods": 1, "full": 40, "end": 160, "solid": [[-0.85, -0.12, 0.85, 0.12]], "top": 1.9}
	return {"mat": "rock", "lods": 1, "full": 40, "end": 420, "big": 1}

static func mesh(name: String, lod: int) -> ArrayMesh:
	var m := Grown.Make.new()
	m.R.seed = hash(name.get_slice("_", 0)) + int(name.get_slice("_", 1)) * 101
	m.lod = lod
	match name.get_slice("_", 0):
		"cactus": m.cactus()
		"ball": m.ball()
		"palm": m.palm()
		"dead": m.dead()
		"dry": m.dry()
		"agave": m.agave()
		"palisade": m.palisade()
		"arch": m.arch()
		"slab": m.slab()
		"board": m.board()
	return m.done()

class Make:
	var R := RandomNumberGenerator.new()
	var lod := 0
	var p := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedByteArray()
	var ix := PackedInt32Array()

	func f(a: float, b: float) -> float: return R.randf_range(a, b)

	func corner(at: Vector3, normal: Vector3, col: Color, sway := 0.0) -> int:
		p.append(at)
		n.append(normal.normalized())
		c.append_array([clampi(int(col.r * 255.0), 0, 255), clampi(int(col.g * 255.0), 0, 255), clampi(int(col.b * 255.0), 0, 255), clampi(int(sway * 255.0), 0, 255)])
		return p.size() - 1

	## A tube along points. rad: its girth at each; sides: how many; ribs: how deep furrows go in between them; col(t, side) its colour; sway at its end.
	func tube(P: Array, rad: Array, sides: int, col: Callable, ribs := 0.0, sway := 0.0, cap := true) -> void:
		var was := -1
		var u := Vector3.RIGHT
		for i in P.size():
			var d: Vector3 = ((P[mini(i + 1, P.size() - 1)] as Vector3) - (P[maxi(i - 1, 0)] as Vector3)).normalized()
			u = (u - d * u.dot(d))
			u = u.normalized() if u.length() > 0.1 else d.cross(Vector3.FORWARD).normalized()
			var v := d.cross(u)
			var t := i / (P.size() - 1.0)
			var here := p.size()
			for s in sides:
				var a := s * TAU / sides
				var o := u * cos(a) + v * sin(a)
				var k := 1.0 - (ribs if s % 2 else 0.0)
				corner(P[i] + o * rad[i] * k, o, col.call(t, s), sway * t * t)
			if was >= 0:
				for s in sides:
					var e := (s + 1) % sides
					ix.append_array([was + s, was + e, here + s, was + e, here + e, here + s])
			was = here
		if cap:
			var d: Vector3 = ((P[-1] as Vector3) - (P[-2] as Vector3)).normalized()
			var m := corner(P[-1] + d * rad[-1] * 0.5, d, col.call(1.0, 0), sway)
			for s in sides: ix.append_array([was + s, was + (s + 1) % sides, m])

	## A leaf: a strip from a to b, w broad, that hangs by `sag`; it stands up in its middle (up) as a leaf does.
	func blade(a: Vector3, b: Vector3, w: float, sag: float, c0: Color, c1: Color, sway: float, parts := 3) -> void:
		var d := b - a
		var side := d.cross(Vector3.UP).normalized() * w * 0.5
		if side.length() < 0.001: side = Vector3(w * 0.5, 0, 0)
		var was := -1
		for i in parts + 1:
			var t := float(i) / parts
			var at := a + d * t + Vector3.UP * (-sag * t * t)
			var k := sin(PI * (0.12 + 0.88 * t)) if i < parts else 0.0
			var up := (side.cross(d)).normalized()
			if up.y < 0.0: up = -up
			var q := c0.lerp(c1, t)
			var L := corner(at - side * k, up * 0.8 - side.normalized() * 0.5, q, sway * t)
			corner(at + side * k, up * 0.8 + side.normalized() * 0.5, q.darkened(0.06), sway * t)
			if was >= 0: ix.append_array([was, was + 1, L, was + 1, L + 1, L])
			was = L

	func cactus() -> void:
		var g := Color("5f8a4c").lerp(Color("7a9a58"), f(0, 1))
		var sides := 18 if lod == 0 else 8
		var col := func(t: float, s: int) -> Color: return g.darkened(0.30 if s % 2 else 0.0).lightened(0.10 * t)
		var h := f(2.6, 4.2)
		var lean := Vector3(f(-0.12, 0.12), 0, f(-0.12, 0.12))
		var P := []
		var W := []
		var m := 9 if lod == 0 else 5
		for i in m:
			var t := i / (m - 1.0)
			P.append(Vector3(0, -0.3 + t * (h + 0.3), 0) + lean * t * t)
			W.append(0.24 * (0.86 + 0.20 * sin(t * PI)) * (1.0 if t < 0.93 else 0.62))
		tube(P, W, sides, col, 0.16)
		for k in R.randi_range(1, 3):      # arms: out, and then up
			var a := f(0, TAU)
			var y := h * f(0.35, 0.62)
			var o := Vector3(cos(a), 0, sin(a))
			var up := f(0.7, 1.5)
			var base := Vector3(0, y, 0) + lean * 0.3
			var Q := [base + o * 0.12, base + o * 0.42 + Vector3(0, 0.03, 0), base + o * 0.58 + Vector3(0, 0.17, 0), base + o * 0.62 + Vector3(0, 0.42, 0), base + o * 0.62 + Vector3(0, 0.42 + up * 0.6, 0), base + o * 0.60 + Vector3(0, 0.42 + up, 0)]
			tube(Q, [0.12, 0.145, 0.15, 0.155, 0.15, 0.10], sides * 2 / 3 / 2 * 2, col, 0.16)

	func ball() -> void:
		var g := Color("6d8f55")
		for k in R.randi_range(1, 3):
			var r := f(0.16, 0.30)
			var o := Vector3(f(-0.3, 0.3), 0, f(-0.3, 0.3)) * minf(k, 1)
			var P := []
			var W := []
			var m := 7 if lod == 0 else 4
			for i in m:
				var t := i / (m - 1.0)
				P.append(o + Vector3(0, -0.05 + t * r * 1.7, 0))
				W.append(r * sqrt(maxf(0.03, 1.0 - pow(t * 1.7 - 0.72, 2.0))))
			tube(P, W, 20 if lod == 0 else 10, func(t: float, s: int) -> Color: return g.darkened(0.28 if s % 2 else 0.0).lerp(Color("d8879a"), smoothstep(0.93, 1.0, t)), 0.18)

	func palm() -> void:
		var h := f(4.6, 7.0)
		var a := f(0, TAU)
		var b := Vector3(cos(a), 0, sin(a)) * f(0.5, 1.5)
		var P := []
		var W := []
		var m := 16 if lod == 0 else 6
		for i in m:
			var t := i / (m - 1.0)
			P.append(Vector3(0, -0.35 + t * (h + 0.35), 0) + b * t * t)
			W.append(lerpf(0.21, 0.125, t) * (1.0 + (0.10 if i % 2 and lod == 0 else 0.0)) + 0.10 * exp(-t * 14.0))
		var bark := Color("9a7f60")
		tube(P, W, 9 if lod == 0 else 5, func(t: float, s: int) -> Color: return bark.darkened(0.18 * float(int(t * m) % 2) + 0.05 * float(s % 3)), 0.0, 0.10)
		var top: Vector3 = P[-1]
		var many := 17 if lod == 0 else 12
		for k in many:      # a frond is a rib with leaflets down both its sides, folded like a roof; far off one broad strip
			var w := k * 2.39996 + f(-0.15, 0.15)
			var rise := lerpf(1.05, -0.35, k / (many - 1.0))
			var L := f(2.1, 2.9)
			var o := Vector3(cos(w), 0, sin(w))
			var old := smoothstep(0.75, 1.0, k / (many - 1.0))
			var c0 := Color("4f7a35").lerp(Color("a08a50"), old * 0.75)
			var c1 := Color("86a84e").lerp(Color("b9a064"), old * 0.75)
			var at := func(t: float) -> Vector3: return top + o * L * t * (1.0 - 0.18 * t * t) + Vector3.UP * (rise * L * 0.55 * t - 1.35 * t * t)
			if lod: 
				var was := -1
				for i in 5:
					var t := i / 4.0
					var q: Vector3 = at.call(t)
					var s := o.cross(Vector3.UP) * 0.42 * sin(PI * (0.10 + 0.86 * t))
					var i0 := corner(q - s - Vector3.UP * 0.10, Vector3.UP - s, c0.lerp(c1, t), 0.15 + 0.7 * t)
					corner(q, Vector3.UP, c0.lerp(c1, t).lightened(0.05), 0.15 + 0.7 * t)
					corner(q + s - Vector3.UP * 0.10, Vector3.UP + s, c0.lerp(c1, t), 0.15 + 0.7 * t)
					if was >= 0: ix.append_array([was, was + 1, i0, was + 1, i0 + 1, i0, was + 1, was + 2, i0 + 1, was + 2, i0 + 2, i0 + 1])
					was = i0
				continue
			var rib := []
			for i in 6: rib.append(at.call(i / 5.0))
			tube(rib, [0.030, 0.026, 0.021, 0.016, 0.011, 0.006], 4, func(_t: float, _s: int) -> Color: return c1, 0.0, 0.7, false)
			for i in 22:
				var t := 0.10 + 0.88 * i / 21.0
				var q: Vector3 = at.call(t)
				var fwd := ((at.call(minf(1.0, t + 0.04)) as Vector3) - q).normalized()
				var len_ := 0.62 * sin(PI * (0.16 + 0.80 * t)) + 0.08
				for s in [-1.0, 1.0]:
					var out: Vector3 = o.cross(Vector3.UP) * s * 0.86 + fwd * 0.62 + Vector3.DOWN * 0.26
					var j := p.size()
					blade(q, q + out.normalized() * len_, 0.058, len_ * 0.22, c0, c1.lerp(c0, f(0, 0.5)), 0.0, 2)
					for e in range(j, p.size()): c[e * 4 + 3] = clampi(int(255.0 * (0.15 + 0.7 * t)), 0, 255)
		for k in 5 if lod == 0 else 0: tube([top + Vector3(cos(k * 1.3), -0.2, sin(k * 1.3)) * 0.18, top + Vector3(cos(k * 1.3) * 0.22, -0.32, sin(k * 1.3) * 0.22)], [0.07, 0.075], 6, func(_t: float, _s: int) -> Color: return Color("6d4f2c"))

	func branch(a: Vector3, d: Vector3, l: float, r: float, deep: int, col: Callable, sway: float) -> void:
		var P := [a]
		var W := [r]
		var m := 4 if lod == 0 else 2
		var at := a
		var way := d
		for i in m:
			way = (way + Vector3(f(-0.28, 0.28), f(-0.05, 0.22), f(-0.28, 0.28))).normalized()
			at += way * l / m
			P.append(at)
			W.append(r * lerpf(1.0, 0.45, (i + 1.0) / m))
		tube(P, W, (7 if deep > 1 else 5 if deep else 3) if lod == 0 else 4 if deep > 1 else 3, col, 0.0, sway, deep == 0)
		if deep == 0 or lod and deep == 1: return
		for k in 3 if deep > 1 else 2:
			var t := lerpf(0.45, 1.0, (k + f(0.2, 0.9)) / 3.0)
			var i := clampi(int(t * m), 0, m - 1)
			var b: Vector3 = (P[i] as Vector3).lerp(P[i + 1], t * m - i)
			var w := f(0, TAU)
			branch(b, (way * 0.6 + Vector3(cos(w), f(0.1, 0.7), sin(w))).normalized(), l * f(0.45, 0.65), r * lerpf(0.62, 0.42, t), deep - 1, col, sway)

	func dead() -> void:
		var g := Color("8a8074")
		var col := func(t: float, s: int) -> Color: return g.darkened(0.12 * float(s % 2) + 0.10 * (1.0 - t))
		branch(Vector3(0, -0.4, 0), Vector3(f(-0.1, 0.1), 1, f(-0.1, 0.1)), f(3.2, 4.4), 0.24, 3 if lod == 0 else 2, col, 0.0)

	func dry() -> void:
		var g := Color("a08c62").lerp(Color("8f8a58"), f(0, 1))
		for k in 46 if lod == 0 else 16:
			var a := f(0, TAU)
			var e := f(0.25, 1.25)
			var o := Vector3(cos(a) * cos(e), sin(e), sin(a) * cos(e)) * f(0.35, 0.85)
			blade(Vector3(cos(a), -0.02, sin(a)) * 0.06, o, 0.022 if lod == 0 else 0.05, 0.10, g.darkened(0.3), g.lightened(f(0, 0.25)), 0.8)

	func agave() -> void:
		var g := Color("7c9a76").lerp(Color("90a585"), f(0, 1))
		for k in 24 if lod == 0 else 12:
			var a := k * 2.39996
			var e := lerpf(1.25, 0.22, k / (23.0 if lod == 0 else 11.0))
			var l := f(0.50, 0.70)
			blade(Vector3(cos(a), 0, sin(a)) * 0.05, Vector3(cos(a) * cos(e), sin(e), sin(a) * cos(e)) * l, 0.13, 0.10, g.darkened(0.18), g.lightened(0.10), 0.12, 4 if lod == 0 else 2)

	## Three metres of pointed logs side by side, two rails behind.
	func palisade() -> void:
		var many := 11 if lod == 0 else 6
		for i in many:
			var x := lerpf(-1.42, 1.42, i / (many - 1.0))
			var r := 0.145 * f(0.92, 1.08) * (1.0 if lod == 0 else 1.75)
			var h := f(2.75, 3.10)
			var g := Color("8a7053").lerp(Color("a08a68"), f(0, 1))
			var lean := f(-0.03, 0.03)
			tube([Vector3(x, -1.2, f(-0.03, 0.03)), Vector3(x + lean * 0.5, h * 0.5, 0), Vector3(x + lean, h - 0.34, 0), Vector3(x + lean, h, 0)], [r, r * 0.97, r * 0.94, 0.02], 8 if lod == 0 else 5, func(t: float, s: int) -> Color: return g.darkened(0.10 * float(s % 2) + 0.16 * (1.0 - t)).lerp(Color("d0b88a"), 0.55 * smoothstep(0.80, 1.0, t)))
		for y in [0.95, 2.15]: tube([Vector3(-1.5, y, -0.19), Vector3(1.5, y, -0.19)], [0.07, 0.07], 6 if lod == 0 else 4, func(_t: float, _s: int) -> Color: return Color("6f5940"))

	## A block of stone with its corners broken; `at` its middle, `half` its half sides.
	func block(at: Vector3, half: Vector3, turn: Basis, rough := 0.07) -> void:
		const N := 5
		for side in 6:
			var ax := side / 2
			var s := 1.0 if side % 2 else -1.0
			var here := p.size()
			for j in N:
				for i in N:
					var u := i / (N - 1.0) * 2.0 - 1.0
					var v := j / (N - 1.0) * 2.0 - 1.0
					var q := Vector3.ZERO
					q[ax] = s
					q[(ax + 1) % 3] = u
					q[(ax + 2) % 3] = v
					var k := Vector3(absf(q.x), absf(q.y), absf(q.z))
					var edges := smoothstep(0.55, 1.0, k.x) + smoothstep(0.55, 1.0, k.y) + smoothstep(0.55, 1.0, k.z)
					var o := q * half
					o -= q.normalized() * rough * maxf(0.0, edges - 1.0) * 1.6
					o += Vector3(sin(o.y * 5.1 + o.z * 3.7 + at.x), sin(o.x * 4.3 + o.z * 5.9 + at.y), sin(o.y * 4.7 + o.x * 3.1 + at.z)) * rough * 0.45
					var nn := (Vector3(q.x if ax == 0 else q.x * 0.35 * k.x * k.x, q.y if ax == 1 else q.y * 0.35 * k.y * k.y, q.z if ax == 2 else q.z * 0.35 * k.z * k.z)).normalized()
					corner(at + turn * o, turn * nn, Color(0.60, 0.59, 0.57).darkened(0.10 * sin(o.y * 6.0) * 0.5 + 0.05), 0.0)
			for j in N - 1:
				for i in N - 1:
					var a := here + j * N + i
					ix.append_array([a, a + N, a + 1, a + 1, a + N, a + N + 1] if s < 0.0 else [a, a + 1, a + N, a + 1, a + N + 1, a + N])

	## A gate between two maps: two standing pillars of three stones each, and one laid across.
	func arch() -> void:
		for s in [-1.0, 1.0]:
			var y := -0.7
			for k in 3:
				var h := [1.05, 0.85, 0.62][k] as float
				block(Vector3(s * (2.1 - 0.05 * k), y + h, f(-0.05, 0.05)), Vector3(0.56 - 0.05 * k, h, 0.52 - 0.04 * k), Basis(Vector3.UP, f(-0.10, 0.10)))
				y += h * 2.0 - 0.03
		block(Vector3(0, 4.72, 0), Vector3(2.85, 0.40, 0.55), Basis(Vector3.BACK, f(-0.015, 0.015)), 0.09)

	func slab() -> void: block(Vector3(0, 0.4, 0), Vector3(0.7, 0.8, 0.35), Basis(Vector3.RIGHT, 0.12))

	## Six flat sides between two corners; `at` its middle, `half` its half sides.
	func plank(at: Vector3, half: Vector3, turn: Basis, col: Color) -> void:
		for side in 6:
			var ax := side / 2
			var s := 1.0 if side % 2 else -1.0
			var here := p.size()
			for uv in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
				var q := Vector3.ZERO
				q[ax] = s
				q[(ax + 1) % 3] = uv[0]
				q[(ax + 2) % 3] = uv[1]
				var no := Vector3.ZERO
				no[ax] = s
				corner(at + turn * (q * half), turn * no, col.darkened(0.06 * float(side % 3)))
			ix.append_array([here, here + 2, here + 1, here, here + 3, here + 2] if s > 0.0 else [here, here + 1, here + 2, here, here + 2, here + 3])

	## A board where notes hang: two posts, planks, a little roof, the notes themselves.
	func board() -> void:
		var wood := Color("8a7053")
		for s in [-1.0, 1.0]: tube([Vector3(s * 0.82, -0.5, 0), Vector3(s * 0.82, 2.1, 0)], [0.065, 0.055], 7, func(t: float, k: int) -> Color: return Color("6f5940").darkened(0.08 * float(k % 2) + 0.12 * (1.0 - t)))
		for i in 5: plank(Vector3(f(-0.015, 0.015), 0.92 + i * 0.215, 0), Vector3(0.80, 0.100, 0.022), Basis(Vector3.BACK, f(-0.012, 0.012)), wood.darkened(f(0.0, 0.16)))
		for s in [-1.0, 1.0]: plank(Vector3(0, 2.17, s * 0.15), Vector3(1.02, 0.022, 0.22), Basis(Vector3.RIGHT, s * 0.62), Color("6b5a48"))
		for q in [[-0.48, 1.52, 0.17, 0.21], [-0.06, 1.38, 0.14, 0.18], [0.36, 1.58, 0.20, 0.15], [0.42, 1.14, 0.13, 0.17], [-0.42, 1.06, 0.18, 0.13]]: plank(Vector3(q[0], q[1], 0.036), Vector3(q[2], q[3], 0.004), Basis(Vector3.BACK, f(-0.09, 0.09)), Color("e6dabb").darkened(f(0.0, 0.10)))

	func done() -> ArrayMesh:
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = p
		a[Mesh.ARRAY_NORMAL] = n
		a[Mesh.ARRAY_CUSTOM0] = c
		a[Mesh.ARRAY_INDEX] = ix
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, COLOUR)
		return m
