class_name Land
## The ground: a height map and what lies on it, made from a row of data/worlds.json and a seed when the world is built, never laid by hand.
## Order of the work: the broad shape (raw), the lakes, the roads found over that shape (they go round water and steep hills and join each other), then every point of the map once: shape, water, towns, roads, level ground
## for houses, and which kind of ground lies there. All of it is worked out in rows by the engine's threads and kept in user://world, so that the second time it is only read.
## All maps have one grid of points, `step` metres apart. h: height and metres to the nearest water (under nought: in it), in pairs.

const VERSION := 11                 ## count it up when the sums below change: old maps are then thrown away
const CO := 48                     ## points a side of the coarse map of the zones' own ways
const FAR_STEP := 16.0
const FAR_N := 193

static var row := {}
static var step := 1.0
static var W := 0
static var x0 := 0.0
static var x1 := 0.0               ## the land is square, its middle in the origin: x0..x1 both ways
static var h := PackedFloat32Array()
static var paint := PackedByteArray()      ## earth, gravel, sand, wood's floor
static var laid := PackedByteArray()       ## snow, heath, cobbles, flagstones
static var zones: Array[Dictionary] = []   ## name, say, kind, x, z, r, level, look
static var roads: Array[Dictionary] = []   ## pts, wide, kind
static var lakes: Array[Dictionary] = []   ## x, z, r, y, deep, turn
static var pads: Array[Dictionary] = []    ## level ground: x, z, a, hx, hz, y, soft
static var sea := false                    ## the land ends in a sea, whose face lies at 0
static var mats: Array[ShaderMaterial] = []
static var far_tex: ImageTexture
static var made_ms := 0

static var _n: FastNoiseLite               ## hills
static var _r: FastNoiseLite               ## small unevenness
static var _w: FastNoiseLite               ## woods
static var _d: FastNoiseLite               ## what bends an edge
static var _co := {}                       ## the coarse maps by name
static var _rd := PackedFloat32Array()     ## metres to the nearest road's edge, its height there, its kind
static var _rh := PackedFloat32Array()
static var _rk := PackedByteArray()
static var _rows: Array = []
static var _far_h := PackedFloat32Array()
static var _keep: Array[ImageTexture] = []

# numbers of the row, taken out once: a dictionary asked 400 000 times is slow
static var _base := 4.0
static var _high := 10.0
static var _rough := 0.3
static var _dune := 0.0
static var _dune_wide := 60.0
static var _edge := ""
static var _rim := 30.0
static var _rim_wide := 60.0
static var _margin := 60.0
static var _back := 40.0                   ## how high the land behind the edge goes
static var _much := 0.4
static var _rim_trees := 0.5
static var _sand := 0.0
static var _snow := 0.0
static var _snow_from := 1e9
static var _heath := 0.0
static var _bare := 0.0
static var _town: Array[Dictionary] = []
static var _gates: Array = []              ## where a road goes out through the edge: place, way out

static func ss(a: float, b: float, x: float) -> float:
	var t := clampf((x - a) / (b - a), 0.0, 1.0)
	return t * t * (3.0 - 2.0 * t)

# ---------------------------------------------------------------- asked by the game

## The ground's height. Fast: some 0.3 microseconds a call beside the call itself.
static func height(x: float, z: float) -> float:
	var u := clampf((x - x0) / step, 0.0, W - 1.001)
	var v := clampf((z - x0) / step, 0.0, W - 1.001)
	var i := int(u)
	var j := int(v)
	var k := (j * W + i) * 2
	u -= i
	v -= j
	return (h[k] * (1.0 - u) + h[k + 2] * u) * (1.0 - v) + (h[k + W * 2] * (1.0 - u) + h[k + W * 2 + 2] * u) * v

## Metres to the nearest water, under nought in it; 99 where there is none.
static func coast(x: float, z: float) -> float:
	var u := clampf((x - x0) / step, 0.0, W - 1.001)
	var v := clampf((z - x0) / step, 0.0, W - 1.001)
	var i := int(u)
	var j := int(v)
	var k := (j * W + i) * 2 + 1
	u -= i
	v -= j
	return (h[k] * (1.0 - u) + h[k + 2] * u) * (1.0 - v) + (h[k + W * 2] * (1.0 - u) + h[k + W * 2 + 2] * u) * v

static func normal(x: float, z: float) -> Vector3:
	var e := maxf(0.6, step * 0.75)
	return Vector3(height(x - e, z) - height(x + e, z), 2.0 * e, height(x, z - e) - height(x, z + e)).normalized()

## The lake that covers a place, or null.
static func lake_at(x: float, z: float) -> Variant:
	for l in lakes:
		if absf(x - l.x) < l.r * 1.5 and absf(z - l.z) < l.r * 1.5 and _shore(l, x, z) < 0.0: return l
	return null

## How much of each kind of ground lies at a place: earth, gravel, sand, wood, snow, heath, cobbles, flags (0 to 255). For footsteps and dust.
static func ground(x: float, z: float) -> PackedByteArray:
	var k := (clampi(roundi((z - x0) / step), 0, W - 1) * W + clampi(roundi((x - x0) / step), 0, W - 1)) * 4
	return paint.slice(k, k + 4) + laid.slice(k, k + 4)

## Metres from the nearest road's edge (under nought on it), 99 where none is near. Only while the world is being built.
static func road(x: float, z: float) -> float:
	return _rd[clampi(roundi((z - x0) / step), 0, W - 1) * W + clampi(roundi((x - x0) / step), 0, W - 1)] if _rd.size() else 99.0

## How much it is wood there, 0 to 1: groves with open ground between, more on the hills at the edge.
static func wood(x: float, z: float) -> float:
	var n := ss(-0.55, 0.55, _w.get_noise_2d(x, z))
	var m := _much * _coarse("trees", x, z)
	if _edge == "hills": m = lerpf(m, maxf(m, _rim_trees), ss(-30.0, 30.0, _over(x, z)))
	return ss(1.0 - m - 0.09, 1.0 - m + 0.09, n) if m > 0.01 else 0.0

# ---------------------------------------------------------------- the sums

static func _noise(seed_: int, wide: float, oct := 3) -> FastNoiseLite:
	var n := FastNoiseLite.new()
	n.seed = seed_
	n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	n.fractal_type = FastNoiseLite.FRACTAL_FBM if oct > 1 else FastNoiseLite.FRACTAL_NONE
	n.fractal_octaves = oct
	n.frequency = 1.0 / wide
	return n

## How far a place is past the line where the edge begins (metres; under nought: within). The line is a square with round corners, bent by noise.
static func _over(x: float, z: float) -> float:
	var ax := absf(x)
	var az := absf(z)
	return sqrt(sqrt(ax * ax * ax * ax + az * az * az * az)) - (x1 - _margin) + _d.get_noise_2d(x, z) * _margin * 0.55

## The broad shape, before water, towns and roads. It goes on past the edge of the map: the far land is made of it too.
static func raw(x: float, z: float) -> float:
	var y := _base + _high * _n.get_noise_2d(x, z) + _rough * _r.get_noise_2d(x, z)
	if _dune > 0.0:      # dunes: a long slope up on the wind's side, a short steep one down
		var u := (x * 0.92 + z * 0.40) / _dune_wide + _d.get_noise_2d(x * 0.6, z * 0.6) * 1.6
		var f := u - floorf(u)
		y += _dune * (ss(0.0, 0.74, f) if f < 0.74 else 1.0 - ss(0.74, 1.0, f)) * ss(-0.45, 0.35, _w.get_noise_2d(x + 900.0, z))
	if _edge == "": return y
	var o := _over(x, z)
	if _edge == "sea":
		if o > 30.0: return _isles(x, z, o)
		var q := -o
		if q > 0.0: return lerpf(q * 0.075, maxf(y, 0.6), ss(3.0, 46.0, q))
		return maxf(q * 0.085, -11.0)
	if o > -8.0:         # hills shut the land in: too steep to climb, and behind them more, higher
		var n := _d.get_noise_2d(x * 2.7 + 77.0, z * 2.7)
		var cut := 0.0      # a cleft in the hills where a road goes out
		for g: Array in _gates:
			var dx: float = x - g[0].x
			var dz: float = z - g[0].y
			var out: float = dx * g[1].x + dz * g[1].y
			if out > -30.0 and out < 90.0: cut = maxf(cut, (1.0 - ss(5.0, 24.0, absf(dx * g[1].y - dz * g[1].x) + n * 6.0)) * (1.0 - ss(14.0, 90.0, out)))
		y += _rim * ss(-8.0, _rim_wide, o + n * _rim_wide * 0.5) * (0.80 + 0.35 * n) * (1.0 - 0.94 * cut)
		if o > _rim_wide * 0.6: y += _back * ss(0.0, 420.0, o - _rim_wide * 0.6) * maxf(0.0, 0.55 + 1.1 * _n.get_noise_2d(x * 0.45 + 300.0, z * 0.45))
	return y

## Far out in the sea lie other islands.
static func _isles(x: float, z: float, o: float) -> float:
	var k := _n.get_noise_2d(x * 0.28 + 500.0, z * 0.28) - 0.08
	if k <= 0.0: return -11.0
	return -11.0 + (sqrt(k) * 24.0 + _back * 2.2 * k * (1.0 + 0.8 * _n.get_noise_2d(x * 0.9, z * 0.9 + 300.0))) * ss(180.0, 420.0, o)

## Metres from a lake's shore, under nought in it. Its outline is a round one with three slow waves in it.
static func _shore(l: Dictionary, x: float, z: float) -> float:
	var dx: float = x - l.x
	var dz: float = z - l.z
	var a := atan2(dz, dx) + float(l.turn)
	return sqrt(dx * dx + dz * dz) - l.r * (1.0 + 0.20 * sin(2.0 * a) + 0.11 * sin(3.0 * a + 1.3) + 0.06 * sin(5.0 * a + 0.4))

static func _coarse(n: String, x: float, z: float) -> float:
	var a: PackedFloat32Array = _co[n]
	if a.size() == 1: return a[0]
	var u := clampf((x - x0) / (x1 - x0), 0.0, 1.0) * (CO - 1.001)
	var v := clampf((z - x0) / (x1 - x0), 0.0, 1.0) * (CO - 1.001)
	var i := int(u)
	var j := int(v)
	u -= i
	v -= j
	var k := j * CO + i
	return (a[k] * (1.0 - u) + a[k + 1] * u) * (1.0 - v) + (a[k + CO] * (1.0 - u) + a[k + CO + 1] * u) * v

# ---------------------------------------------------------------- the making

static func plan(row_: Dictionary, step_: float) -> void:
	row = row_
	step = step_
	var L: Dictionary = row.land
	W = ceili(float(row.size) / (64.0 * step)) * 64 + 1
	x0 = -(W - 1) * step / 2.0
	x1 = -x0
	var s := int(row.get("seed", 1))
	_n = _noise(s * 13 + 1, L.get("wide", 160.0), 4)
	_r = _noise(s * 13 + 2, 17.0, 2)
	_w = _noise(s * 13 + 3, row.woods.get("wide", 70.0), 2)
	_d = _noise(s * 13 + 4, 95.0, 2)
	_base = L.get("base", 5.0)
	_high = L.get("high", 10.0)
	_rough = L.get("rough", 0.3)
	_dune = L.get("dunes", 0.0)
	_dune_wide = L.get("dunes_wide", 60.0)
	_edge = L.get("edge", "")
	_rim = L.get("rim", 28.0)
	_rim_wide = L.get("rim_wide", 60.0)
	_margin = L.get("margin", 60.0)
	_back = L.get("back", 60.0)
	_much = row.woods.get("much", 0.4)
	_rim_trees = row.woods.get("rim", 0.6)
	var g: Dictionary = row.ground
	_sand = g.get("sand", 0.0)
	_snow = g.get("snow", 0.0)
	_snow_from = g.get("snow_from", 1e9)
	_heath = g.get("heath", 0.0)
	_bare = g.get("bare", 0.0)
	sea = _edge == "sea"
	_gates = []
	for q: Dictionary in row.get("gates", []):
		var v := Vector2(q.at[0], q.at[1])
		_gates.append([v, v.normalized()])
	_zones()
	_lakes()
	_roads()

static func _zones() -> void:
	zones = []
	_town = []
	for q: Dictionary in row.get("zones", []):
		var z := {"name": q.name, "say": q.get("say", str(q.name).capitalize()), "kind": q.get("kind", "field"), "x": float(q.at[0]), "z": float(q.at[1]), "r": float(q.get("r", 60.0)), "level": q.get("level", [0, 0]), "look": q.get("look", {}), "row": q}
		zones.append(z)
	# what each zone does to the ground and the woods, soft at its edge, in one coarse map for each
	var base := {"trees": 1.0, "autumn": 0.0, "sand": _sand, "snow": _snow, "heath": _heath, "bare": _bare, "tr": 0.5, "tg": 0.5, "tb": 0.5}
	for k: String in base:
		var on := zones.any(func(z: Dictionary) -> bool: return z.look.has(k) or k in ["tr", "tg", "tb"] and z.look.has("tint") or k == "trees" and z.kind == "town")
		var a := PackedFloat32Array()
		a.resize(CO * CO if on else 1)
		a.fill(base[k])
		if on:
			for j in CO:
				for i in CO:
					var x := x0 + (x1 - x0) * i / (CO - 1.0)
					var z := x0 + (x1 - x0) * j / (CO - 1.0)
					var v: float = base[k]
					for q in zones:
						var to: float
						if q.look.has(k): to = q.look[k]
						elif k == "trees" and q.kind == "town": to = 0.0
						elif k[0] == "t" and k.length() == 2 and q.look.has("tint"): to = clampf(q.look.tint["rgb".find(k[1])] * 0.5, 0.0, 1.0)
						else: continue
						v = lerpf(v, to, 1.0 - ss(q.r * 0.80, q.r * 1.25, Vector2(x - q.x, z - q.z).length()))
					a[j * CO + i] = v
		_co[k] = a
	for z in zones:
		if z.kind != "town": continue
		z.y = raw(z.x, z.z)
		_town.append(z)

static func _lakes() -> void:
	lakes = []
	for q: Dictionary in row.get("lakes", []):
		var l := {"x": float(q.at[0]), "z": float(q.at[1]), "r": float(q.r), "deep": float(q.get("deep", 3.0)), "turn": float(q.get("turn", 0.0)), "y": 1e9}
		for i in 16:      # its face lies a little under the lowest ground round it
			var a := i / 16.0 * TAU
			l.y = minf(l.y, raw(l.x + cos(a) * l.r * 1.25, l.z + sin(a) * l.r * 1.25))
		l.y -= 0.35
		lakes.append(l)

## All of it. Gives back whether it was read from the store.
static func make(name: String) -> bool:
	var t0 := Time.get_ticks_msec()
	var key := "%s-%d-%s" % [name, VERSION, str(hash([row.land, row.ground, row.woods, row.get("zones", []), row.get("lakes", []), row.get("roads", []), row.get("gates", []), row.size, row.seed, step, pads]))]
	var f := "user://world/%s.land" % key
	var got: Variant = null
	if FileAccess.file_exists(f):
		var a := FileAccess.open_compressed(f, FileAccess.READ, FileAccess.COMPRESSION_ZSTD)
		if a: got = a.get_var()
	if got is Dictionary and got.get("W") == W:
		h = got.h
		paint = got.paint
		laid = got.laid
		_far_h = got.far
		_rd = got.rd
	else:
		got = null
		_rd = PackedFloat32Array()
		_rd.resize(W * W)
		_rd.fill(99.0)
		_rh = PackedFloat32Array()
		_rh.resize(W * W)
		_rk = PackedByteArray()
		_rk.resize(W * W)
		for r in roads: _stamp(r)
		_rows = []
		_rows.resize(W)
		WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(_line, W, -1, true))
		h = PackedFloat32Array()
		paint = PackedByteArray()
		laid = PackedByteArray()
		for r: Array in _rows:
			h.append_array(r[0])
			paint.append_array(r[1])
			laid.append_array(r[2])
		_rows = []
		_rows.resize(FAR_N)
		WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(_far_line, FAR_N, -1, true))
		_far_h = PackedFloat32Array()
		for r: PackedFloat32Array in _rows: _far_h.append_array(r)
		_rows = []
		DirAccess.make_dir_recursive_absolute("user://world")
		for o in DirAccess.get_files_at("user://world"):      # one store for each world: the ones it had before go
			if o.begins_with(name + "-"): DirAccess.remove_absolute("user://world/" + o)
		var a := FileAccess.open_compressed(f, FileAccess.WRITE, FileAccess.COMPRESSION_ZSTD)
		if a: a.store_var({"W": W, "h": h, "paint": paint, "laid": laid, "far": _far_h, "rd": _rd})
	made_ms = Time.get_ticks_msec() - t0
	return got != null

## One row of points: height, water, ground.
static func _line(j: int) -> void:
	var z := x0 + j * step
	var hh := PackedFloat32Array()
	hh.resize(W * 2)
	var s := PackedByteArray()
	s.resize(W * 4)
	var t := PackedByteArray()
	t.resize(W * 4)
	for i in W:
		var x := x0 + i * step
		var y := raw(x, z)
		var c := 99.0
		var k := j * W + i
		var streets := 0.0      # how much it is trodden ground of a town, and its middle, laid with stones
		var square := 0.0
		for q in _town:
			var d := Vector2(x - q.x, z - q.z).length()
			if d > q.r * 1.4: continue
			y = lerpf(y, q.y + (y - q.y) * 0.07, 1.0 - ss(q.r * 0.75, q.r * 1.4, d))
			streets = maxf(streets, 1.0 - ss(q.r * 0.45, q.r * 0.95, d + _r.get_noise_2d(x * 0.8, z * 0.8) * 9.0))
			square = maxf(square, 1.0 - ss(q.get("square", 13.0) - 1.0, q.get("square", 13.0) + 1.0, d + _r.get_noise_2d(x, z) * 2.2))
		if sea:
			var q := -_over(x, z)
			c = q if q < 60.0 else 99.0
		for l in lakes:
			if absf(x - l.x) > l.r * 1.4 + 40.0 or absf(z - l.z) > l.r * 1.4 + 40.0: continue
			var q := _shore(l, x, z)
			if q < c: c = q
			if q < 0.0: y = minf(y, l.y - l.deep * ss(-1.0, 13.0, -q) - 0.10 * minf(1.0, -q))
			elif q < 30.0: y = maxf(lerpf(l.y + 0.085 * q, y, ss(1.5, 26.0, q)), l.y + minf(q * 0.085, 0.5))
		var e := _rd[k]
		var rk := _rk[k]
		if e < 5.0 and c > -1.0: y = lerpf(y, _rh[k] - 0.05 * (1.0 - ss(-0.8, 0.4, e)), 1.0 - ss(0.0, 5.0, e))
		for p in pads:
			var dx: float = x - p.x
			var dz: float = z - p.z
			if absf(dx) + absf(dz) > p.far: continue
			var px : float = absf(dx * p.c - dz * p.s) - p.hx
			var pz : float = absf(dx * p.s + dz * p.c) - p.hz
			var d := maxf(px, pz) if px < 0.0 or pz < 0.0 else sqrt(px * px + pz * pz)
			if d < p.soft: y = lerpf(y, p.y, 1.0 - ss(0.0, p.soft, d))
		hh[i * 2] = y
		hh[i * 2 + 1] = c
		# what lies there, 0 to 1 each
		var n1 := _r.get_noise_2d(x * 0.55 + 400.0, z * 0.55)
		var on := (1.0 - ss(-0.9, 0.75, e)) if e < 1.0 else 0.0
		var earth := on if rk == 0 else 0.0
		earth = maxf(earth, streets * (0.56 + 0.30 * n1))
		var wx := x + 26.0 * n1 + 9.0 * _d.get_noise_2d(x * 2.3 + 60.0, z * 2.3)      # a zone's edge is torn, never a line
		var wz := z + 26.0 * _r.get_noise_2d(x * 0.55, z * 0.55 + 700.0) + 9.0 * _d.get_noise_2d(x * 2.3, z * 2.3 + 60.0)
		var b := _coarse("bare", wx, wz)
		if b > 0.0 and c > 7.0: earth = maxf(earth, ss(1.02 - b, 1.32 - b, 0.5 + 0.9 * n1 + 0.4 * _d.get_noise_2d(x * 1.9, z * 1.9)))
		var wd := wood(x, z)
		var sa := _coarse("sand", wx, wz) * (1.0 - on)
		var sn := _coarse("snow", wx, wz)
		if y > _snow_from: sn = maxf(sn, ss(0.0, 22.0, y - _snow_from + n1 * 10.0))
		var he := _coarse("heath", wx, wz)
		s[i * 4] = int(255.0 * clampf(earth, 0.0, 1.0))
		s[i * 4 + 1] = int(255.0 * on) if rk == 1 else 0
		s[i * 4 + 2] = int(255.0 * clampf(sa, 0.0, 1.0))
		s[i * 4 + 3] = int(255.0 * wd * (1.0 - streets))
		t[i * 4] = int(255.0 * clampf(sn * (1.0 - 0.9 * on) * (1.0 - 0.75 * streets), 0.0, 1.0))
		t[i * 4 + 1] = int(255.0 * clampf(he * (0.75 + 0.8 * n1), 0.0, 1.0))
		t[i * 4 + 2] = int(255.0 * maxf(on if rk == 2 else 0.0, square))
		t[i * 4 + 3] = 0
	_rows[j] = [hh, s, t]

static func _far_line(j: int) -> void:
	var o := PackedFloat32Array()
	o.resize(FAR_N * 2)
	var a := -(FAR_N - 1) * FAR_STEP / 2.0
	for i in FAR_N:
		o[i * 2] = raw(a + i * FAR_STEP, a + j * FAR_STEP)
		var c := 99.0 if not sea else clampf(-_over(a + i * FAR_STEP, a + j * FAR_STEP), -400.0, 99.0)
		if c < 0.0: c = clampf(o[i * 2] * 7.0, c, 99.0)      # another island's shore: it goes evenly with the height, or the sand stands in torn wedges between two of these far points
		o[i * 2 + 1] = c
	_rows[j] = o

# ---------------------------------------------------------------- roads

const RK := {"earth": 0, "gravel": 1, "cobbles": 2}

## Where a road's end lies: a zone's or a gate's name, or [x, z].
static func _place(q: Variant) -> Vector2:
	if q is Array: return Vector2(q[0], q[1])
	for z in zones:
		if z.name == q: return Vector2(z.x, z.z)
	for g: Dictionary in row.get("gates", []):
		if g.name == q: return Vector2(g.at[0], g.at[1])
	push_warning("worlds.json: no place called '%s'" % q)
	return Vector2.ZERO

## Each road is looked for over the land by the engine's own way-finder: steep ground and woods cost, water and the hills at the edge are shut, a road that lies there already costs little, so they join.
static func _roads() -> void:
	roads = []
	if row.get("roads", []).is_empty(): return
	const C := 8.0
	var n := int((x1 - x0) / C) + 1
	var y := PackedFloat32Array()
	y.resize(n * n)
	for j in n:
		for i in n: y[j * n + i] = raw(x0 + i * C, x0 + j * C)
	var G := AStarGrid2D.new()
	G.region = Rect2i(0, 0, n, n)
	G.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	G.update()
	for j in n:
		for i in n:
			var x := x0 + i * C
			var z := x0 + j * C
			var gx := y[j * n + mini(i + 1, n - 1)] - y[j * n + maxi(i - 1, 0)]
			var gz := y[mini(j + 1, n - 1) * n + i] - y[maxi(j - 1, 0) * n + i]
			var steep := sqrt(gx * gx + gz * gz) / (2.0 * C)
			var shut := _edge != "" and _over(x, z) > (-16.0 if sea else 2.0) and not _gates.any(func(g: Array) -> bool: return g[0].distance_to(Vector2(x, z)) < 22.0)
			for l in lakes:
				if _shore(l, x, z) < 9.0: shut = true
			G.set_point_solid(Vector2i(i, j), shut)
			G.set_point_weight_scale(Vector2i(i, j), 1.0 + steep * steep * 60.0 + 1.2 * wood(x, z) + 0.9 * (0.5 + _d.get_noise_2d(x * 1.7, z * 1.7)))
	for q: Dictionary in row.roads:
		var ends := [_place(q["from"])]
		for b in q.get("by", []): ends.append(_place(b))
		ends.append(_place(q.to))
		var P := PackedVector2Array([ends[0]])
		for e in ends.size() - 1:
			var a := Vector2i(((ends[e] - Vector2(x0, x0)) / C).round()).clampi(0, n - 1)
			var b := Vector2i(((ends[e + 1] - Vector2(x0, x0)) / C).round()).clampi(0, n - 1)
			G.set_point_solid(a, false)
			G.set_point_solid(b, false)
			var way := G.get_id_path(a, b, true)
			for k in range(1, way.size() - 1):
				P.append(Vector2(x0, x0) + Vector2(way[k]) * C)
				G.set_point_weight_scale(way[k], 0.35)
			P.append(ends[e + 1])
		for k in 4:      # out of the grid's corners a soft line
			var o := P.duplicate()
			for i in range(1, P.size() - 1): P[i] = (o[i - 1] + o[i] * 2.0 + o[i + 1]) / 4.0
		var cut := PackedVector2Array([P[0]])
		for i in range(1, P.size()):
			var a := P[maxi(i - 2, 0)]
			var d := P[mini(i + 1, P.size() - 1)]
			for u in ([0.5, 1.0] if P[i - 1].distance_to(P[i]) > 5.0 else [1.0]): cut.append(P[i - 1].cubic_interpolate(P[i], a, d, u))
		roads.append({"pts": cut, "wide": float(q.get("wide", 3.0)), "kind": q.get("kind", "earth")})

static func _stamp(r: Dictionary) -> void:
	var P: PackedVector2Array = r.pts
	var hw: float = r.wide / 2.0
	var kind: int = RK[r.kind]
	var y := PackedFloat32Array()
	for p in P:
		var v := raw(p.x, p.y)
		for q in _town: v = lerpf(v, q.y + (v - q.y) * 0.07, 1.0 - ss(q.r * 0.75, q.r * 1.4, p.distance_to(Vector2(q.x, q.z))))
		y.append(v)
	for k in 5:      # a road is evener than the land under it
		var o := y.duplicate()
		for i in range(1, y.size() - 1): y[i] = (o[i - 1] + o[i] * 2.0 + o[i + 1]) / 4.0
	var R := hw + 5.5
	for i in P.size() - 1:
		var a := P[i]
		var b := P[i + 1]
		var ab := b - a
		var l2 := maxf(ab.length_squared(), 1e-4)
		var i0 := maxi(0, floori((minf(a.x, b.x) - R - x0) / step))
		var i1 := mini(W - 1, ceili((maxf(a.x, b.x) + R - x0) / step))
		for j in range(maxi(0, floori((minf(a.y, b.y) - R - x0) / step)), mini(W - 1, ceili((maxf(a.y, b.y) + R - x0) / step)) + 1):
			var dz := x0 + j * step - a.y
			for m in range(i0, i1 + 1):
				var dx := x0 + m * step - a.x
				var u := clampf((dx * ab.x + dz * ab.y) / l2, 0.0, 1.0)
				var ex := dx - ab.x * u
				var ez := dz - ab.y * u
				var d := sqrt(ex * ex + ez * ez) - hw
				var k := j * W + m
				if d < _rd[k]:
					_rd[k] = d
					_rh[k] = lerpf(y[i], y[i + 1], u)
					_rk[k] = kind

# ---------------------------------------------------------------- drawing it

## The maps go to the card, and the squares of ground are laid out under `into`.
static func lay(into: Node3D) -> void:
	_keep = []
	mats = []
	var ht := _pic(Image.create_from_data(W, W, false, Image.FORMAT_RGF, h.to_byte_array()))
	var st := _pic(Image.create_from_data(W, W, false, Image.FORMAT_RGBA8, paint))
	var tt := _pic(Image.create_from_data(W, W, false, Image.FORMAT_RGBA8, laid))
	var zt := _zone_pic(true)
	var nb := Vector4(x0, x0, x1 - x0, x1 - x0)
	var ns := Vector3(step, W, W)
	for q in [["uH", ht], ["uS", st], ["uT", tt], ["uZ", zt], ["NB", nb], ["NS", ns]]: Shade.put(q[0], q[1])
	var near := Shade.file("res://shaders/ground.gdshader")
	mats.append(near)
	var grids := {}
	var size := 64.0 * step
	var n := (W - 1) / 64
	var lods := [[1, 0.0, 120.0 * maxf(1.0, step * 0.7)], [4, 120.0 * maxf(1.0, step * 0.7), 340.0], [16, 340.0, 0.0]]
	for o in lods: grids[o[0]] = _grid(step, o[0])
	for j in n:
		for i in n:
			var lo := 1e9
			var hi := -1e9
			for b in range(j * 64, j * 64 + 65, 4):
				for a in range(i * 64, i * 64 + 65, 4):
					var y := h[(b * W + a) * 2]
					lo = minf(lo, y)
					hi = maxf(hi, y)
			for o in lods:
				var mi := _square(grids[o[0]], near, Vector3(x0 + i * size, 0, x0 + j * size), size, lo - 4.0, hi + 3.0)
				mi.visibility_range_begin = o[1]
				mi.visibility_range_end = o[2]
				if o[0] > 4 or Shade.low: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				into.add_child(mi)
	_far_land(into)

static func _pic(im: Image) -> ImageTexture:
	var t := ImageTexture.create_from_image(im)
	_keep.append(t)      # the shaders' shared values do not hold it themselves
	return t

static func _zone_pic(near: bool) -> ImageTexture:
	var z := PackedByteArray()
	z.resize(CO * CO * 4)
	for i in CO * CO:
		for q in 4:
			var a: PackedFloat32Array = _co[["tr", "tg", "tb", "autumn"][q]]
			z[i * 4 + q] = roundi(255.0 * clampf((a[0] if a.size() == 1 else a[i]) if near else (0.5 if q < 3 else 0.0), 0.0, 1.0))
	return _pic(Image.create_from_data(CO, CO, false, Image.FORMAT_RGBA8, z))

## The land round this one, coarse: hills behind the edge, or islands in the sea.
static func _far_land(into: Node3D) -> void:
	var n := FAR_N
	var a := -(n - 1) * FAR_STEP / 2.0
	var s := PackedByteArray()
	s.resize(n * n * 4)
	var t := PackedByteArray()
	t.resize(n * n * 4)
	for j in n:
		for i in n:
			var k := j * n + i
			var x := a + i * FAR_STEP
			var z := a + j * FAR_STEP
			s[k * 4 + 2] = int(255 * _sand)
			s[k * 4 + 3] = int(255 * wood(x, z))
			var sn := _snow
			if _far_h[k * 2] > _snow_from: sn = maxf(sn, ss(0.0, 22.0, _far_h[k * 2] - _snow_from))
			t[k * 4] = int(255 * sn)
			t[k * 4 + 1] = int(255 * _heath * 0.8)
	far_tex = _pic(Image.create_from_data(n, n, false, Image.FORMAT_RGF, _far_h.to_byte_array()))
	var m := Shade.file("res://shaders/ground.gdshader", ["OWN_LAND", "FAR_LAND"])
	for q in [["uH", far_tex], ["uS", _pic(Image.create_from_data(n, n, false, Image.FORMAT_RGBA8, s))], ["uT", _pic(Image.create_from_data(n, n, false, Image.FORMAT_RGBA8, t))], ["uZ", _zone_pic(false)],
		["NB", Vector4(a, a, -2.0 * a, -2.0 * a)], ["NS", Vector3(FAR_STEP, n, n)], ["hole", Vector4(x0 + 0.5, x0 + 0.5, x1 - 0.5, x1 - 0.5)]]: m.set_shader_parameter(q[0], q[1])
	mats.append(m)
	var g := _grid(FAR_STEP, 1)
	for j in (n - 1) / 64:
		for i in (n - 1) / 64:
			var mi := _square(g, m, Vector3(a + i * 64 * FAR_STEP, 0, a + j * 64 * FAR_STEP), 64 * FAR_STEP, -40.0, 400.0)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			into.add_child(mi)

static func _square(mesh: ArrayMesh, mat: Material, at: Vector3, size: float, lo: float, hi: float) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.position = at
	mi.custom_aabb = AABB(Vector3(0, lo, 0), Vector3(size, hi - lo, size))
	return mi

## A flat square of 64 cells; the shader lifts it to the ground. m: only every so manieth point. UV.x: 1 on the skirt that hides the seams, UV.y how far apart the points are.
static func _grid(s: float, m: int) -> ArrayMesh:
	var n := 64 / m
	var w := n + 1
	var p := PackedVector3Array()
	var u := PackedVector2Array()
	var ix := PackedInt32Array()
	for j in w:
		for i in w:
			p.append(Vector3(i, 0, j) * s * m)
			u.append(Vector2(0, m))
			if i < n and j < n:
				var v := j * w + i
				ix.append_array([v, v + 1, v + w, v + 1, v + w + 1, v + w])
	var ring := []
	for i in n: ring.append(i)
	for j in n: ring.append(j * w + n)
	for i in range(n, 0, -1): ring.append(n * w + i)
	for j in range(n, 0, -1): ring.append(j * w)
	var b := p.size()
	for v: int in ring:
		p.append(p[v])
		u.append(Vector2(1, m))
	for i in ring.size():
		var i2 := (i + 1) % ring.size()
		ix.append_array([ring[i], b + i, ring[i2], ring[i2], b + i, b + i2])
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = p
	a[Mesh.ARRAY_TEX_UV] = u
	a[Mesh.ARRAY_INDEX] = ix
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return mesh
