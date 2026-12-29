class_name Things
extends Node
## Everything that stands on the land: trees, bushes, stones, houses. Where the wild ones stand is thrown by dice from the rows "sow" of the kind of world (data/worlds.json); houses and set pieces are put (`put`).
## Each thing is one row of sixteen numbers (raw). Only what is near the eye has instances of its own, a few made each frame as he goes: a near shape, a further one, one that throws the shadow; one melts into the other.
## Trees and what is large are seen from far off as many in one (MultiMesh), a square of 192 m at a time. In the low picture there are only the many in one.

const SQ := 32.0                  ## the squares things come and go in
const BIG := 6                    ## so many of them each way are one square of what is far off
const REACH := [104.0, 138.0, 175.0, 138.0]      ## how near a square must be before its things are made: small, middling, trees, large
const BUDGET := 700               ## microseconds a frame for making and taking away

class Kind:
	var name := ""
	var info := {}
	var mat := "thing"
	var lods := 1
	var cls := 1
	var full := 30.0              ## the near shape is seen this far, the further one to `end`
	var end := 130.0
	var melt := 6.0
	var melt_end := 12.0
	var far := ""                 ## a tree's own shape for far off
	var big := false              ## large: seen from far off as one of many
	var cast := true
	var leafy := false            ## it bends for who walks through it
	var foot := 0.0
	var foot_z := 0.0

class Many:
	var mm: MultiMesh
	var rid: RID
	var buf: PackedFloat32Array

class Square:
	var x := 0.0
	var z := 0.0
	var items := [PackedInt32Array(), PackedInt32Array(), PackedInt32Array(), PackedInt32Array()]
	var live := [0, 0, 0, 0]

static var it: Things
static var list := {}                        ## world/shapes.json
static var kinds := {}
static var raw := PackedFloat32Array()
static var kind_of := PackedInt32Array()
static var _kinds: Array[Kind] = []
static var _meshes := {}
static var _mats := {}
static var shade := PackedByteArray()        ## the land's map of leaf shade: shade, bare of grass, fallen leaves, nothing; on the land's own grid of points
static var sown_ms := 0

var _scene: RID
var _sq := {}
var _live := {}
var _todo := []
var _seen := Vector3(1e9, 0, 0)
var _rids := {}
var _many: Array[Many] = []
var _changed := {}
var _mm_i := PackedInt32Array()
var _mm_j := PackedInt32Array()
var made_ms := 0.0

# ---------------------------------------------------------------- shapes

static func info(n: String) -> Dictionary:
	if list.is_empty(): list = JSON.parse_string(FileAccess.get_file_as_string("res://world/shapes.json"))
	if list.has(n) and not _is_glb(n): return list[n]
	if _is_glb(n): return Taken.info(n, list.get(n, {}))
	return Grown.info(n) if Grown.knows(n) else {}

static func _is_glb(n: String) -> bool: return ResourceLoader.exists("res://world/shapes/%s.glb" % n)

## lod: 0 near, 1 further off, "far" a tree from far away.
static func mesh(n: String, lod: Variant = 0) -> ArrayMesh:
	var k := "%s.%s" % [n, lod]
	if not _meshes.has(k):
		var f := "res://world/shapes/%s.res" % k
		if ResourceLoader.exists(f): _meshes[k] = load(f)
		elif _is_glb(n): _meshes[k] = Taken.mesh(n, str(lod))
		elif Grown.knows(n): _meshes[k] = Grown.mesh(n, 1 if str(lod) == "far" else int(lod))
		else: _meshes[k] = mesh(n, 0) if str(lod) != "0" else null
	return _meshes[k]

static func kind(n: String) -> Kind:
	if kinds.has(n): return kinds[n]
	var s := info(n)
	if s.is_empty():
		push_warning("no shape called '%s' (world/shapes.json, src/world/grown.gd)" % n)
		return null
	var k := Kind.new()
	k.name = n
	k.info = s
	k.mat = s.get("mat", "thing")
	k.lods = int(s.get("lods", 1))
	k.full = s.get("full", 30.0)
	k.end = s.get("end", 130.0)
	k.melt_end = s.get("melt_end", 12.0)
	k.far = s.get("far", "")
	k.big = s.has("big")
	if k.far:      # a land of dense woods needs its trees whole less far off ("woods": {"reach": 0.6}): that is what the card pays for
		var q := float(Land.row.woods.get("reach", 1.0))
		k.full *= lerpf(1.0, q, 0.6)
		k.end *= q
	k.cast = s.get("cast", true)
	k.leafy = s.has("leafy")
	k.foot = 9.0 if k.leafy else float(s.get("foot", 0.0))
	k.foot_z = s.get("foot_z", 0.0)
	if k.mat == "rock" and k.foot == 0.0 and s.has("box"): k.foot = maxf(0.3, float(s.box[4]) * 0.75)
	k.cls = 2 if k.far else 3 if k.big else 0 if k.leafy or k.end < 100.0 else 1
	kinds[n] = k
	_kinds.append(k)
	return k

static func mat(n: String) -> ShaderMaterial:
	if _mats.has(n): return _mats[n]
	var leaf := ["LEAF", "SWAY .055", "FADE", "THIN", "GRAIN .20", "INK .5"]
	var L: Dictionary = {"thing": [["FADE", "GRAIN .25", "INK 1."], ""], "grown": [["FADE", "GRAIN .14", "INK .6"], ""], "rock": [["ROCK", "FADE", "GRAIN .12", "INK 1."], ""], "tree": [leaf + ["TWIG"], "cull_disabled"], "fir": [leaf + ["NEEDLE"], "cull_disabled, alpha_to_coverage"],
		"laden": [leaf + ["NEEDLE", "LADEN"], "cull_disabled, alpha_to_coverage"], "palm": [leaf, "cull_disabled"], "plant": [["LEAF", "SWAY .075", "SPRING", "FADE", "GRAIN .12", "INK .3"], "cull_disabled"], "bush": [["LEAF", "SWAY .055", "SPRING", "FADE", "GRAIN .20", "INK .5"], "cull_disabled"],
		"treeshadow": [["SHADOWS", "SWAY .055", "TWIG"], "cull_disabled"], "bushshadow": [["SHADOWS", "SWAY .055", "SPRING"], "cull_disabled"], "shadow": [["SHADOWS", "SWAY .055"], "cull_disabled"],
		"far": [["MULTI", "INK 0."], "cull_disabled"], "farrock": [["MULTI", "ROCK", "GRAIN .12", "INK 0."], ""], "farthing": [["MULTI", "GRAIN .25", "INK 1."], ""],
		"lowtree": [["MULTI", "LEAF", "SWAY .055", "FADE", "THIN", "GRAIN .20", "INK 0."], "cull_disabled"], "lowladen": [["MULTI", "LEAF", "NEEDLE", "LADEN", "SWAY .055", "FADE", "THIN", "GRAIN .20", "INK 0."], "cull_disabled, alpha_to_coverage"], "lowplant": [["MULTI", "LEAF", "SWAY .075", "FADE", "GRAIN .12", "INK 0."], "cull_disabled"], "lowthing": [["MULTI", "FADE", "GRAIN .25", "INK 0."], ""], "lowrock": [["MULTI", "ROCK", "FADE", "GRAIN .12", "INK 0."], ""]}
	_mats[n] = Shade.make("thing", L[n][1], L[n][0])
	return _mats[n]

# ---------------------------------------------------------------- setting down

static func clear_all() -> void:
	raw = PackedFloat32Array()
	kind_of = PackedInt32Array()
	kinds = {}
	_kinds = []
	_mats = {}
	shade = PackedByteArray()
	shade.resize(Land.W * Land.W * 4)

## A thing at a place. o: s size, a turned (yaw), y (else on the ground), tint, scale (each way its own), solid (false: he goes through it). Gives its number.
static func put(n: String, x: float, z: float, o := {}) -> int:
	var k := kind(n)
	if k == null: return -1
	var s: float = o.get("s", 1.0)
	var y: float = o.y if o.has("y") else Land.height(x, z)
	if k.mat == "rock" and not o.has("y"):      # a stone is sunk until its lower edge is in the ground too, or it hangs over a slope
		var e := float(k.info.get("r", 0.5)) * s * 0.8
		y = lerpf(y, minf(minf(Land.height(x - e, z), Land.height(x + e, z)), minf(Land.height(x, z - e), Land.height(x, z + e))), 0.8) - 0.06 * s
	var a: float = o.get("a", 0.0)
	var b := Basis(Vector3.UP, a).scaled_local(o.get("scale", Vector3.ONE) * s)
	var c: Color = o.get("tint", Color.WHITE)
	raw.append_array([b.x.x, b.x.y, b.x.z, b.y.x, b.y.y, b.y.z, b.z.x, b.z.y, b.z.z, x, y, z, c.r, c.g, c.b, 0.0])
	kind_of.append(_kinds.find(k))
	var q := k.info
	var high := float(q.get("top", 1.0)) * s
	if o.get("solid", true):
		if q.has("r") and high > 0.34: Solid.round_(x, z, float(q.r) * s, y if q.has("dome") else y - 1.0, y + high + (8.0 if k.far else 0.0), q.has("dome"), q.has("dome") and high > 1.2, n)
		for w: Array in q.get("solid", []):
			var m := b * Vector3((w[0] + w[2]) / 2.0, 0, (w[1] + w[3]) / 2.0)
			Solid.box(x + m.x, z + m.z, a, (w[2] - w[0]) / 2.0 * s, (w[3] - w[1]) / 2.0 * s, y - 2.0, y + high, high > 1.2, n)
	if q.has("shade"): dapple(x, z, float(q.shade) * s, 0.62 if k.far else 0.34, 0, q.get("leaves", 0.0))
	return kind_of.size() - 1

## Shade under a crown (ch 0), or ground bare of grass (ch 1), soft at its edge.
static func dapple(x: float, z: float, r: float, much: float, ch: int, leaves := 0.0) -> void:
	var W := Land.W
	var st := Land.step
	var R := r * 1.25
	for j in range(maxi(0, ceili((z - R - Land.x0) / st)), mini(W - 1, floori((z + R - Land.x0) / st)) + 1):
		var dz := Land.x0 + j * st - z
		for i in range(maxi(0, ceili((x - R - Land.x0) / st)), mini(W - 1, floori((x + R - Land.x0) / st)) + 1):
			var dx := Land.x0 + i * st - x
			var d := sqrt(dx * dx + dz * dz) / R
			if d >= 1.0: continue
			var v := (1.0 - d * d) * minf(1.0, much * 1.6)
			var k := (j * W + i) * 4
			shade[k + ch] = mini(255, shade[k + ch] + int((255 - shade[k + ch]) * v))
			if leaves > 0.0: shade[k + 2] = maxi(shade[k + 2], int(255.0 * leaves * minf(1.0, (1.0 - d) * 2.2)))

## No grass grows under a house or on a laid place: a box turned any way.
static func bare(x: float, z: float, a: float, hx: float, hz: float) -> void:
	var W := Land.W
	var c := cos(a)
	var s := sin(a)
	var R := hx + hz
	for j in range(maxi(0, ceili((z - R - Land.x0) / Land.step)), mini(W - 1, floori((z + R - Land.x0) / Land.step)) + 1):
		for i in range(maxi(0, ceili((x - R - Land.x0) / Land.step)), mini(W - 1, floori((x + R - Land.x0) / Land.step)) + 1):
			var dx := Land.x0 + i * Land.step - x
			var dz := Land.x0 + j * Land.step - z
			if absf(dx * c - dz * s) < hx and absf(dx * s + dz * c) < hz: shade[(j * W + i) * 4 + 1] = 255

# ---------------------------------------------------------------- sowing

static var _jobs: Array = []
static var _got: Array = []
static var _keep_out: Array = []

## The rows of "sow": {"what": {"oak_1": 2, "birch_1": 5}, "every": metres between two at the thickest, "where": wood, edge, open, water, lake, shore, any, "share": of the places so many, "size": [least, most], "tint": so much their colour may differ}.
## keep_out: [x, z, r] where nothing is thrown (set pieces, gates, the start).
static func sow(rows: Array, seed_: int, keep_out: Array) -> void:
	var t0 := Time.get_ticks_msec()
	_jobs = []
	_keep_out = keep_out
	const BANDS := 12
	for i in rows.size():
		for b in BANDS: _jobs.append([rows[i], float(b) / BANDS, float(b + 1) / BANDS, hash([seed_, i, b])])
	_got = []
	_got.resize(_jobs.size())
	WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(_throw, _jobs.size(), -1, true))
	for i in _jobs.size():
		var names: Array = _jobs[i][0].what.keys()
		var g: PackedFloat32Array = _got[i]
		for j in range(0, g.size(), 6):
			var n: String = names[int(g[j + 4])]
			var k := kind(n)
			if k == null: continue
			var r: float = float(k.info.get("r", 0.0)) * g[j + 2]
			if r > 0.0 and not _room(g[j], g[j + 1], r + 0.5): continue
			var v := g[j + 5]
			put(n, g[j], g[j + 1], {"s": g[j + 2], "a": g[j + 3], "tint": Color(1.0 + v, 1.0 + v * 0.7, 1.0 + v * 0.4)})
	_got = []
	_jobs = []
	sown_ms = Time.get_ticks_msec() - t0

static func _room(x: float, z: float, r: float) -> bool:
	var L: Variant = Solid.cells.get(floori(x / Solid.CELL) * 65536 + floori(z / Solid.CELL))
	if L == null: return true
	for o: Solid.One in L:
		var dx := o.x - x
		var dz := o.z - z
		if dx * dx + dz * dz < (o.r + r) * (o.r + r): return false
	return true

static func _throw(at: int) -> void:
	var row: Dictionary = _jobs[at][0]
	var R := RandomNumberGenerator.new()
	R.seed = _jobs[at][3]
	var out := PackedFloat32Array()
	var every: float = row.every
	var where: String = row.get("where", "any")
	var share: float = row.get("share", 1.0)
	var size: Array = row.get("size", [0.85, 1.15])
	var tint: float = row.get("tint", 0.08)
	var clear_: float = row.get("road", 1.2)
	var steep: float = row.get("steep", 0.80)
	var clump: float = row.get("clump", 0.0)
	var W: Array = row.what.values()
	var sum := 0.0
	for w: float in W: sum += w
	var a := Land.x0 + 3.0
	var L := Land.x1 - Land.x0 - 6.0
	var z := a + L * float(_jobs[at][1])
	var z1 := a + L * float(_jobs[at][2])
	while z < z1:
		var x := a
		while x < a + L:
			var px := x + R.randf() * every
			var pz := z + R.randf() * every
			var d1 := R.randf()
			var d2 := R.randf()
			var d3 := R.randf()
			var d4 := R.randf()
			x += every
			if d1 > share: continue
			var c := Land.coast(px, pz)
			var want := 1.0
			match where:
				"water": want = 1.0 if c > -1.1 and c < 0.5 else 0.0
				"lake": want = 1.0 if c < -1.6 and c > -6.0 else 0.0
				"shore": want = 1.0 if c > 0.6 and c < 9.0 else 0.0
				_:
					if c < 2.2: continue
					if where != "any":
						var w := Land.wood(px, pz)
						want = w if where == "wood" else 4.0 * w * (1.0 - w) if where == "edge" else 1.0 - w
			if clump > 0.0: want *= smoothstep(0.0, 0.25, Land._r.get_noise_2d(px * 0.35 + 90.0, pz * 0.35) - 0.30 + 0.45 * (1.0 - clump))
			if d1 > share * want: continue
			if Land.road(px, pz) < clear_: continue
			if Land.normal(px, pz).y < steep: continue
			var hit := false
			for q in _keep_out:
				var dx: float = px - q[0]
				var dz: float = pz - q[1]
				if dx * dx + dz * dz < q[2] * q[2]:
					hit = true
					break
			if hit: continue
			var pick := d2 * sum
			var n := 0
			while n < W.size() - 1 and pick > W[n]:
				pick -= W[n]
				n += 1
			out.append_array([px, pz, lerpf(size[0], size[1], d3), d4 * TAU, n, (d3 * 7.3 - floorf(d3 * 7.3) - 0.5) * 2.0 * tint])
		z += every
	_got[at] = out

# ---------------------------------------------------------------- drawing

func start() -> void:
	it = self
	_scene = get_viewport().find_world_3d().scenario
	if Shade.low: _low()
	else:
		for g in kind_of.size():
			_square(raw[g * 16 + 9], raw[g * 16 + 11]).items[_kinds[kind_of[g]].cls].append(g)
		_far()
	_far_wood()

func _square(x: float, z: float) -> Square:
	var i := floori(x / SQ)
	var j := floori(z / SQ)
	var key := i * 4096 + j
	var q: Square = _sq.get(key)
	if q == null:
		q = Square.new()
		q.x = (i + 0.5) * SQ
		q.z = (j + 0.5) * SQ
		_sq[key] = q
	return q

static func xf(g: int) -> Transform3D:
	var a := g * 16
	return Transform3D(Vector3(raw[a], raw[a + 1], raw[a + 2]), Vector3(raw[a + 3], raw[a + 4], raw[a + 5]), Vector3(raw[a + 6], raw[a + 7], raw[a + 8]), Vector3(raw[a + 9], raw[a + 10], raw[a + 11]))

## Each frame. at_once: all that is due is made now (the first picture, or he was set down elsewhere).
func tick(eye: Vector3, at_once := false) -> void:
	var t0 := Time.get_ticks_usec()
	if Shade.low: return
	var gone := Vector2(eye.x - _seen.x, eye.z - _seen.z).length()
	if gone > 60.0: at_once = true
	if gone > 5.0:
		_seen = eye
		_look(eye.x, eye.z)
	while _todo.size() and (at_once or Time.get_ticks_usec() - t0 < BUDGET):
		if not _work(_todo[-1], t0, at_once): break
	for m: Many in _changed: RenderingServer.multimesh_set_buffer(m.mm.get_rid(), m.buf)
	_changed.clear()
	made_ms = (Time.get_ticks_usec() - t0) / 1000.0

## Which squares are to be made and which taken away, the nearest last in the row (it is worked from the end).
func _look(x: float, z: float) -> void:
	_todo.clear()
	var L := []
	var i := floori(x / SQ)
	var j := floori(z / SQ)
	var some := {}
	for a in range(i - 6, i + 7):
		for b in range(j - 6, j + 7):
			var q: Square = _sq.get(a * 4096 + b)
			if q: some[q] = true
	some.merge(_live)
	for q: Square in some:
		var dx := maxf(0.0, absf(q.x - x) - SQ / 2)
		var dz := maxf(0.0, absf(q.z - z) - SQ / 2)
		var d := sqrt(dx * dx + dz * dz)
		for c in 4:
			if q.live[c] < 2 and d < REACH[c] and q.items[c].size(): L.append([d, [q, c, true, 0]])
			elif q.live[c] and d > REACH[c] + 14.0: L.append([1000.0 + d, [q, c, false, 0]])
	L.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	for e: Array in L: _todo.append(e[1])

func _work(w: Array, t0: int, at_once: bool) -> bool:
	var q: Square = w[0]
	var L: PackedInt32Array = q.items[w[1]]
	q.live[w[1]] = 1
	_live[q] = true
	while w[3] < L.size():
		var g := L[w[3]]
		if w[2]:
			if not _rids.has(g): _make(g)
		else: _unmake(g)
		w[3] += 1
		if not at_once and w[3] % 8 == 0 and Time.get_ticks_usec() - t0 > BUDGET: return false
	q.live[w[1]] = 2 if w[2] else 0
	if q.live == [0, 0, 0, 0]: _live.erase(q)
	_todo.pop_back()
	return true

var _foot := Vector4.ZERO
var _heart := Vector3.ZERO

func _make(g: int) -> void:
	var k := _kinds[kind_of[g]]
	var S := RenderingServer
	var L: Array[RID] = []
	var at := xf(g)
	_foot = Vector4.ZERO
	if k.foot > 0.0:      # how its foot follows the slope it stands on
		_foot = Vector4(k.foot if k.leafy else k.foot * at.basis.y.length(), Land.height(at.origin.x, at.origin.z), k.foot_z, 1.0)
		if k.leafy: _foot.w = smoothstep(0.35, 0.7, Land.normal(at.origin.x, at.origin.z).y) * (0.5 if k.cast else 1.0)
	var tint := Color(raw[g * 16 + 12], raw[g * 16 + 13], raw[g * 16 + 14])
	var on := S.SHADOW_CASTING_SETTING_ON if k.cast else S.SHADOW_CASTING_SETTING_OFF
	var m := mat(k.mat)
	var near_mesh := mesh(k.name, 0)
	_heart = at * near_mesh.get_aabb().get_center()
	var near := Vector2(k.full, k.melt)
	var far := Vector2(k.end, k.melt_end)
	if k.lods < 2: _add(L, near_mesh, m, Vector2.ZERO, far, on, at, tint)
	else:
		_add(L, near_mesh, m, Vector2.ZERO, near, S.SHADOW_CASTING_SETTING_OFF, at, tint)
		_add(L, mesh(k.name, 1), m, near, far, on if not k.leafy else S.SHADOW_CASTING_SETTING_OFF, at, tint)
		if k.cast: _add(L, mesh(k.name, 1), mat("bushshadow" if k.leafy else "treeshadow" if k.mat == "tree" else "shadow"), Vector2.ZERO, near, S.SHADOW_CASTING_SETTING_SHADOWS_ONLY, at, tint)
	if k.far: _add(L, mesh(k.far, "far"), m, far, Vector2(1500.0, 0.0), S.SHADOW_CASTING_SETTING_OFF, at, tint)
	_rids[g] = L
	if k.leafy: Brush.add(g, L, at, near_mesh.get_aabb())
	_far_show(g, false)

func _unmake(g: int) -> void:
	if not _rids.has(g): return
	for r: RID in _rids[g]: RenderingServer.free_rid(r)
	_rids.erase(g)
	Brush.drop(g)
	_far_show(g, true)

## a, b: how far off this shape comes and goes, and over how many metres it melts there into the next one. What the one leaves out the other fills: the same pattern of points for both.
func _add(L: Array[RID], m: ArrayMesh, mt: Material, a: Vector2, b: Vector2, cast: int, at: Transform3D, tint: Color) -> void:
	if m == null: return
	var S := RenderingServer
	var i := S.instance_create2(m.get_rid(), _scene)
	S.instance_set_transform(i, at)
	S.instance_geometry_set_material_override(i, mt.get_rid())
	S.instance_geometry_set_cast_shadows_setting(i, cast)
	var only := cast == S.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	var off := (at * m.get_aabb().get_center()).distance_to(_heart)      # Godot measures to each shape's own middle, the melting to the one they share
	var to := b.x - b.y / 2 - off if only else b.x + b.y / 2 + (off if b.y > 0.0 else 0.0)
	S.instance_geometry_set_visibility_range(i, maxf(0.0, a.x - a.y / 2 - off) if a.x > 0.0 else 0.0, to, 0.0, 0.0, S.VISIBILITY_RANGE_FADE_DISABLED)
	if not only:
		if a.y + b.y > 0.0:
			S.instance_geometry_set_shader_parameter(i, "melt", Vector4(a.x, a.y, b.x, b.y))
			S.instance_geometry_set_shader_parameter(i, "heart", at.affine_inverse() * _heart)
		if tint != Color.WHITE: S.instance_geometry_set_shader_parameter(i, "tint", Vector4(tint.r, tint.g, tint.b, 1.0))
	if _foot.x > 0.0: S.instance_geometry_set_shader_parameter(i, "foot", _foot)
	S.instance_set_extra_visibility_margin(i, 1.0)
	L.append(i)

## One of the many in one: where it stands, or far under the ground. The whole row is sent anew once a frame; to change one place in it would make the card wait.
func _far_show(g: int, on: bool) -> void:
	if g >= _mm_i.size() or _mm_i[g] < 0: return
	var m := _many[_mm_i[g]]
	m.buf[_mm_j[g] * 16 + 7] = raw[g * 16 + 10] if on else -9000.0
	_changed[m] = true

func _group(L: PackedInt32Array, m: ArrayMesh, mt: Material, from: float, to: float, cast := false) -> Many:
	var buf := PackedFloat32Array()
	buf.resize(L.size() * 16)
	var low := Vector3.ONE * 1e9
	var top := Vector3.ONE * -1e9
	for j in L.size():
		var a := L[j] * 16
		var b := j * 16
		for r in 3:
			buf[b + r * 4] = raw[a + r]
			buf[b + r * 4 + 1] = raw[a + 3 + r]
			buf[b + r * 4 + 2] = raw[a + 6 + r]
			buf[b + r * 4 + 3] = raw[a + 9 + r]
			buf[b + 12 + r] = raw[a + 12 + r]
		buf[b + 15] = 1.0
		var p := Vector3(raw[a + 9], raw[a + 10], raw[a + 11])
		low = low.min(p)
		top = top.max(p)
	return _many_in_one(buf, m, mt, AABB(low - Vector3(6, 3, 6), top - low + Vector3(12, 20, 12)), from, to, cast)

func _many_in_one(buf: PackedFloat32Array, m: ArrayMesh, mt: Material, box: AABB, from: float, to: float, cast := false) -> Many:
	var o := Many.new()
	o.buf = buf
	o.mm = MultiMesh.new()
	o.mm.transform_format = MultiMesh.TRANSFORM_3D
	o.mm.use_custom_data = true
	o.mm.mesh = m
	o.mm.instance_count = buf.size() / 16
	o.mm.buffer = buf
	o.mm.custom_aabb = box
	var S := RenderingServer
	o.rid = S.instance_create2(o.mm.get_rid(), _scene)
	S.instance_geometry_set_material_override(o.rid, mt.get_rid())
	S.instance_geometry_set_cast_shadows_setting(o.rid, S.SHADOW_CASTING_SETTING_ON if cast else S.SHADOW_CASTING_SETTING_OFF)
	S.instance_geometry_set_visibility_range(o.rid, from, to, 0.0, 0.0, S.VISIBILITY_RANGE_FADE_DISABLED)
	_many.append(o)
	return o

## Trees and large things of every square, many in one; where the things themselves are made they lie out of sight.
func _far() -> void:
	_mm_i.resize(kind_of.size())
	_mm_i.fill(-1)
	_mm_j.resize(kind_of.size())
	var groups := {}
	for g in kind_of.size():
		var k := _kinds[kind_of[g]]
		if not k.big and k.far == "": continue
		var key := [kind_of[g], floori(raw[g * 16 + 9] / SQ / BIG), floori(raw[g * 16 + 11] / SQ / BIG)]
		if not groups.has(key): groups[key] = PackedInt32Array()
		groups[key].append(g)
	for key: Array in groups:
		var L: PackedInt32Array = groups[key]
		var k := _kinds[key[0]]
		for j in L.size():
			_mm_i[L[j]] = _many.size()
			_mm_j[L[j]] = j
		_group(L, mesh(k.far, "far") if k.far else mesh(k.name, mini(1, k.lods - 1)), mat("far" if k.far or k.mat == "palm" else "farrock" if k.mat == "rock" else "farthing"), 0.0, (1500.0 if k.far else k.end) + SQ * BIG * 0.7)

## The low picture: nothing by itself, everything many in one by squares of 32 m; the plain shape near, a tree's far one from 46 m on.
func _low() -> void:
	var groups := {}
	for g in kind_of.size():
		var key := [kind_of[g], floori(raw[g * 16 + 9] / 32.0), floori(raw[g * 16 + 11] / 32.0)]
		if not groups.has(key): groups[key] = PackedInt32Array()
		groups[key].append(g)
	for key: Array in groups:
		var L: PackedInt32Array = groups[key]
		var k := _kinds[key[0]]
		var m := mat("lowladen" if k.mat == "laden" else "lowtree" if k.far or k.mat == "palm" else "lowplant" if k.leafy or k.mat in ["plant", "bush"] else "lowrock" if k.mat == "rock" else "lowthing")
		if k.far:
			_group(L, mesh(k.name, 1), m, 0.0, 46.0)
			_group(L, mesh(k.far, "far"), mat("far"), 46.0, 700.0)
		else: _group(L, mesh(k.name, mini(1, k.lods - 1)), m, 0.0, minf(k.end, 300.0) * (0.7 if k.leafy else 1.0) + 24.0)

## Woods on the hills round the land: only the shape for far off, thrown over the coarse far land.
func _far_wood() -> void:
	var W: Dictionary = Land.row.woods
	var names: Dictionary = W.get("far", {})
	if names.is_empty(): return
	var R := RandomNumberGenerator.new()
	R.seed = int(Land.row.get("seed", 1)) * 77
	var e: float = W.get("far_every", 11.0) * (1.6 if Shade.low else 1.0)
	var to := Land.x1 + float(W.get("far_wide", 260.0))
	var sum := 0.0
	for w: float in names.values(): sum += w
	var groups := {}
	var z := -to
	while z < to:
		var x := -to
		while x < to:
			var px := x + R.randf() * e
			var pz := z + R.randf() * e
			var pick := R.randf() * sum
			var s := R.randf_range(0.8, 1.25)
			var v := R.randf_range(-0.08, 0.08)
			var a := R.randf() * TAU
			var luck := R.randf()
			x += e
			if maxf(absf(px), absf(pz)) < Land.x1 - 2.0 or luck > Land.wood(px, pz): continue
			var y := Land.raw(px, pz)
			if Land.sea and y < 1.5: continue
			if absf(Land.raw(px + 4.0, pz) - y) + absf(Land.raw(px, pz + 4.0) - y) > 5.5: continue
			var n := ""
			for q: String in names:
				n = q
				pick -= names[q]
				if pick <= 0.0: break
			var key := [n, floori(px / 256.0), floori(pz / 256.0)]
			if not groups.has(key): groups[key] = PackedFloat32Array()
			var c := cos(a) * s
			var d := sin(a) * s
			groups[key].append_array([c, 0.0, d, px, 0.0, s, 0.0, y - 0.3, -d, 0.0, c, pz, 1.0 + v, 1.0 + v * 0.7, 1.0 + v * 0.4, 1.0])
		z += e
	for key: Array in groups:
		_many_in_one(groups[key], mesh(info(key[0]).get("far", key[0]), "far"), mat("far"), AABB(Vector3(key[1] * 256.0 - 8.0, -20.0, key[2] * 256.0 - 8.0), Vector3(272, 260, 272)), 0.0, 0.0)

## A shape by itself, for what moves or is held: it stands in the same light.
static func one(n: String, lod := 0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh(n, lod)
	mi.material_override = mat(kind(n).mat)
	return mi

func _exit_tree() -> void:
	for g: int in _rids:
		for r: RID in _rids[g]: RenderingServer.free_rid(r)
	for m in _many: RenderingServer.free_rid(m.rid)
	_rids = {}
	_many = []
	Brush.start()
