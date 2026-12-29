class_name Solid
## What stands in the way: trunks and stones (round), houses and walls (boxes, turned any way). Each lies in every square of 4 m it reaches into, with a little over, so that a question looks at one square only.

const CELL := 4.0
const OVER := 1.0                 ## so far outside itself a thing is still known in the squares round it: no body asked for is wider than this
const STEP := 0.35                ## so high he steps up by himself

class One:
	var x := 0.0
	var z := 0.0
	var r := 0.0                  ## round: its girth; a box: how far its corners reach
	var hx := 0.0                 ## a box: half its sides
	var hz := 0.0
	var c := 1.0
	var s := 0.0
	var y0 := 0.0
	var y1 := 0.0
	var box := false
	var dome := false             ## a stone: lower at its edge than in its middle
	var eye := true               ## the eye is stopped by it too (a trunk does not: it thins out before the eye)
	var name := ""

static var cells := {}
static var bound := 1e9           ## the land ends here

static func start(b: float) -> void:
	cells = {}
	bound = b

static func round_(x: float, z: float, r: float, y0: float, y1: float, dome := false, eye := false, name := "") -> One:
	var o := One.new()
	o.x = x
	o.z = z
	o.r = r
	o.y0 = y0
	o.y1 = y1
	o.dome = dome
	o.eye = eye
	o.name = name
	return add(o)

## a: how it is turned (yaw); hx, hz: half its sides before that.
static func box(x: float, z: float, a: float, hx: float, hz: float, y0: float, y1: float, eye := true, name := "") -> One:
	var o := One.new()
	o.box = true
	o.x = x
	o.z = z
	o.hx = hx
	o.hz = hz
	o.c = cos(a)
	o.s = sin(a)
	o.r = sqrt(hx * hx + hz * hz)
	o.y0 = y0
	o.y1 = y1
	o.eye = eye
	o.name = name
	return add(o)

static func _keys(o: One) -> PackedInt32Array:
	var L := PackedInt32Array()
	var r := o.r + OVER
	for i in range(floori((o.x - r) / CELL), floori((o.x + r) / CELL) + 1):
		for j in range(floori((o.z - r) / CELL), floori((o.z + r) / CELL) + 1):
			if o.box and o.r > 3.0:      # a long wall does not lie in all the squares of its round
				var dx := (i + 0.5) * CELL - o.x
				var dz := (j + 0.5) * CELL - o.z
				var m := CELL * 0.71 + OVER
				if absf(dx * o.c - dz * o.s) > o.hx + m or absf(dx * o.s + dz * o.c) > o.hz + m: continue
			L.append(i * 65536 + j)
	return L

static func add(o: One) -> One:
	for k in _keys(o):
		if not cells.has(k): cells[k] = [] as Array[One]
		cells[k].append(o)
	return o

static func drop(o: One) -> void:
	for k in _keys(o):
		if cells.has(k): cells[k].erase(o)

## The top of it at a place, -INF beside it.
static func _top(o: One, x: float, z: float) -> float:
	var dx := x - o.x
	var dz := z - o.z
	if o.box: return o.y1 if absf(dx * o.c - dz * o.s) < o.hx and absf(dx * o.s + dz * o.c) < o.hz else -INF
	var q := (dx * dx + dz * dz) / (o.r * o.r)
	if q >= 1.0: return -INF
	return o.y0 + (o.y1 - o.y0) * sqrt(1.0 - q * 0.75) if o.dome else o.y1

## The highest place to stand on at (x, z) that lies no more than a step over y. ground: the land's own height there.
static func floor_at(x: float, z: float, y: float, ground: float) -> float:
	var L: Variant = cells.get(floori(x / CELL) * 65536 + floori(z / CELL))
	if L == null: return ground
	var m := ground
	for o: One in L:
		var t := _top(o, x, z)
		if t > m and y > t - STEP: m = t
	return m

## Out of everything that stands there. r: his girth. What is lower than a step over his feet does not stop him.
static func push(at: Vector3, r: float) -> Vector3:
	at.x = clampf(at.x, -bound, bound)
	at.z = clampf(at.z, -bound, bound)
	var L: Variant = cells.get(floori(at.x / CELL) * 65536 + floori(at.z / CELL))
	if L == null: return at
	for o: One in L:
		if at.y < o.y0 - 1.9 or at.y > o.y1 - STEP: continue
		var dx := at.x - o.x
		var dz := at.z - o.z
		if o.box:
			var u := dx * o.c - dz * o.s
			var v := dx * o.s + dz * o.c
			var ou := absf(u) - o.hx
			var ov := absf(v) - o.hz
			if ou >= r or ov >= r: continue
			if ou <= 0.0 and ov <= 0.0:      # within it: out by the nearest side
				if ou > ov: u = signf(u) * (o.hx + r) if u != 0.0 else o.hx + r
				else: v = signf(v) * (o.hz + r) if v != 0.0 else o.hz + r
			else:
				var qu := clampf(u, -o.hx, o.hx)
				var qv := clampf(v, -o.hz, o.hz)
				var d := sqrt((u - qu) * (u - qu) + (v - qv) * (v - qv))
				if d >= r: continue
				u = qu + (u - qu) / d * r
				v = qv + (v - qv) / d * r
			at.x = o.x + u * o.c + v * o.s
			at.z = o.z - u * o.s + v * o.c
		else:
			var R := o.r + r
			var d2 := dx * dx + dz * dz
			if d2 >= R * R: continue
			if o.dome and at.y > o.y0 + (o.y1 - o.y0) * sqrt(maxf(0.0, 1.0 - 0.75 * minf(1.0, d2 / (o.r * o.r)))) - STEP: continue
			var d := sqrt(d2)
			if d < 0.001:
				at.x = o.x + R
				continue
			at.x = o.x + dx / d * R
			at.z = o.z + dz / d * R
	return at

## How far of the way from a to b is free of things, 0 to 1. eye: only what stops the eye.
static func way(a: Vector3, b: Vector3, eye: bool) -> float:
	var d := b - a
	var n := maxi(1, ceili(Vector2(d.x, d.z).length() / 2.0))
	var best := 1.0
	var was := -1
	for i in n + 1:
		var k := floori((a.x + d.x * i / n) / CELL) * 65536 + floori((a.z + d.z * i / n) / CELL)
		if k == was: continue
		was = k
		var L: Variant = cells.get(k)
		if L == null: continue
		for o: One in L:
			if eye and not o.eye: continue
			best = minf(best, _hit(o, a, d))
	return best

static func _hit(o: One, a: Vector3, d: Vector3) -> float:
	var t0 := 0.0
	var t1 := 1.0
	var ax := a.x - o.x
	var az := a.z - o.z
	if o.box:
		var u := ax * o.c - az * o.s
		var v := ax * o.s + az * o.c
		var du := d.x * o.c - d.z * o.s
		var dv := d.x * o.s + d.z * o.c
		if absf(du) < 1e-6:
			if absf(u) > o.hx: return 1.0
		else:
			var p := (-o.hx - u) / du
			var q := (o.hx - u) / du
			t0 = maxf(t0, minf(p, q))
			t1 = minf(t1, maxf(p, q))
		if absf(dv) < 1e-6:
			if absf(v) > o.hz: return 1.0
		else:
			var p := (-o.hz - v) / dv
			var q := (o.hz - v) / dv
			t0 = maxf(t0, minf(p, q))
			t1 = minf(t1, maxf(p, q))
	else:
		var A := d.x * d.x + d.z * d.z
		var B := ax * d.x + az * d.z
		var C := ax * ax + az * az - o.r * o.r
		if A < 1e-9:
			if C > 0.0: return 1.0
		else:
			var q := B * B - A * C
			if q <= 0.0: return 1.0
			q = sqrt(q)
			t0 = maxf(t0, (-B - q) / A)
			t1 = minf(t1, (-B + q) / A)
	if absf(d.y) < 1e-6:
		if a.y > o.y1 or a.y < o.y0: return 1.0
	else:
		var p := (o.y0 - a.y) / d.y
		var q := (o.y1 - a.y) / d.y
		t0 = maxf(t0, minf(p, q))
		t1 = minf(t1, maxf(p, q))
	return t0 if t0 <= t1 else 1.0
