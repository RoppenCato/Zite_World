class_name Plants
extends Node3D
## Everything that grows or lies in the land by the thousand: trees, bushes, rocks, ruins, as Ross's plants.bin says (docs/contracts.md, 5). Near the eye each is its real shape (Models.mesh, or StandIn while there is none), in blocks of 64 m
## that come and go as he walks; further off a picture of it on a card that turns to the eye (shaders/far.gdshader), taken at the start of every kind from eight sides; so a wood is seen to the horizon.
## Places may have some left out: world/places/cut.json, {"count": how many plants the land had, "rows": [numbers of their lines in plants.bin]}, for what would stand inside a house; of another count it is not heeded.
## What is solid stands in Solid. thick(x, z): how much wood there is at a place, 0 to 1.

const B := 64.0            ## metres a block
const FB := 256.0          ## metres a block of far pictures
const PX := 128            ## points a side of one far picture
const GLASS := ["crystal", "shard", "ice"]      ## names that are drawn as crystal
const GROWN := ["icetree"]                      ## and these are not, though they begin so: they have wind, and leaves with two sides
const LEANS := {"nature/stormcoast/windpine": 25.0, "nature/stormcoast/seagrass": 25.0}      ## what the sea wind has bent, made leaning to +x: turned only so many degrees either way, so that a whole coast leans one way

class Kind:
	var id := ""
	var mesh: Mesh
	var mat: Material
	var far := 100.0
	var near := 100.0           ## so far its real shape is drawn
	var pic := -1               ## which far picture, -1 none
	var solid := 0.0
	var turn := PI              ## it may stand turned so far either way
	var tall := 1.0
	var wide := 1.0
	var mid := 0.0
	var egg := Vector3.ZERO     ## the rough shape of its leaves (of all of it, if it has none): how high its middle, half its height, half its width; none for cliffs, spires and mesas, and for crystals, which thin out by a rule of their own (Aside)
	var stem := Vector2.ZERO    ## and of its trunk below them: half its height, half its width
	var first := {}
	var buf := PackedFloat32Array()

const Aside := preload("res://src/world/aside.gd")

static var it: Plants
static var stood := false         ## what is solid is in Solid already (the picture was only made finer or coarser)
static var kinds: Array[Kind] = []
static var _wood := PackedFloat32Array()
static var _cut := PackedByteArray()      ## 1 for each plant that is left out
const W := 192
var _by := {}                   ## block -> [[kind, first, count]]
var _have := {}
var _free: Array[MultiMeshInstance3D] = []
var _at := Vector3.INF
var _todo := []
var _far: ShaderMaterial
var _far_nodes: Array[MultiMeshInstance3D] = []
var mats: Array[ShaderMaterial] = []
var aside := Aside.new()       ## what stands as a wall before the eye
static var ahead := true        ## off for a comparison (tests/towns.gd)

func start() -> void:
	it = self
	kinds = []
	if not stood:
		_wood = PackedFloat32Array()
		_wood.resize(W * W)
	for f: String in ["plant_many", "crystal_many"]: mats.append(Shade.file("res://shaders/%s.gdshader" % f))
	var js := Land.folder + "/plants.json"
	if not FileAccess.file_exists(js): return
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(js))
	var P := FileAccess.get_file_as_bytes(Land.folder + "/plants.bin").to_float32_array()
	_left_out(P.size() / 6)
	var L := World.level()
	var fine: float = [0.42, 0.7, 1.15][L]
	var n := 0
	for id: String in d.models:
		var q: Dictionary = d.models[id]
		var k := Kind.new()
		k.id = id
		k.mesh = Models.mesh(id) if Models.has(id) else null
		if k.mesh == null: k.mesh = StandIn.mesh(id)      # not made yet, or it will not load: one such must not take all others with it
		var name := id.get_slice("/", 2)
		k.mat = mats[1] if GLASS.any(func(g: String) -> bool: return name.begins_with(g)) and not GROWN.any(func(g: String) -> bool: return name.begins_with(g)) else mats[0]
		for l: String in LEANS: if id.begins_with(l): k.turn = deg_to_rad(LEANS[l])
		k.far = float(q.far)
		k.solid = float(q.get("solid", 0.0))
		var box := k.mesh.get_aabb()
		k.tall = box.end.y
		k.wide = maxf(maxf(absf(box.position.x), box.end.x), maxf(absf(box.position.z), box.end.z))
		k.mid = box.position.y + box.size.y * 0.5
		k.near = k.far * [0.55, 0.8, 1.0][L]
		if k.far >= 240.0 and k.far < 1500.0:
			k.pic = n
			n += 1
			k.near = maxf(26.0, clampf(maxf(k.tall, k.wide) * 11.0, 45.0, 200.0) * fine)      # past the eye's furthest place (20 m): a picture on a card does not thin out before the hero
			k.far = maxf(k.far, 1600.0 if k.tall > 4.0 else 700.0) * [0.6, 0.85, 1.0][L]
		k.first = q.blocks
		kinds.append(k)
	var job := WorkerThreadPool.add_group_task(func(i: int) -> void: _fill(kinds[i], P), kinds.size(), -1, true)
	WorkerThreadPool.wait_for_group_task_completion(job)
	_eggs()
	if not stood: for k in kinds: if k.solid > 0.0: _stands(k)
	stood = true
	_index()
	_far_blocks(n)
	if n > 0 and DisplayServer.get_name() != "headless": _pictures(n)

static func _left_out(count: int) -> void:
	_cut = PackedByteArray()
	const F := "res://world/places/cut.json"
	if not FileAccess.file_exists(F): return
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(F))
	if not d is Dictionary or int(d.get("count", -1)) != count:
		push_warning("Plants: %s is for another land; run tools/places/overlap.py again" % F)
		return
	_cut.resize(count)
	for i: float in d.rows: if int(i) < count: _cut[int(i)] = 1

## The numbers of all of a kind as the card wants them. Several at once, each on its own kind only.
func _fill(k: Kind, P: PackedFloat32Array) -> void:
	for b: String in k.first:
		var at: int = int(k.first[b][0])
		var many := int(k.first[b][1])
		var o := PackedFloat32Array()
		o.resize(many * 16)
		for i in many:
			var j := (at + i) * 6
			var x := P[j]
			var y := P[j + 1]
			var z := P[j + 2]
			var a := P[j + 3] if k.turn >= PI else (fposmod(P[j + 3] / TAU, 1.0) * 2.0 - 1.0) * k.turn
			var s := P[j + 4] if _cut.is_empty() or _cut[at + i] == 0 else 0.0
			var c := cos(a) * s
			var e := sin(a) * s
			var u := i * 16
			o[u] = c
			o[u + 2] = e
			o[u + 3] = x
			o[u + 5] = s
			o[u + 7] = y
			o[u + 8] = -e
			o[u + 10] = c
			o[u + 11] = z
			o[u + 12] = P[j + 5]
			o[u + 13] = k.pic
			o[u + 14] = fposmod(a / TAU, 1.0)
			o[u + 15] = s
		k.first[b] = o

## The rough shape of each kind stands in world/eggs.json, for to ask the card for the shapes takes 165 ms at the start. A kind that is not there, or whose size has changed since, is asked for (never in the threads: the card's answer waits for
## the main one, and that waited for them). After new trees: LIGHT=1 FLAGS=--headless sh tools/play.sh woods C:/folder eggs=1
const EGGS := "res://world/eggs.json"
static func _eggs(anew := false) -> Dictionary:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(EGGS)) if not anew and FileAccess.file_exists(EGGS) else {}
	var out := {}
	var asked := 0
	for k in kinds:
		if k.mat == it.mats[1] or maxf(k.wide, k.tall) <= 0.7: continue
		var q: Variant = d.get(k.id) if d is Dictionary else null
		if q is Array and q.size() == 7 and absf(float(q[5]) - k.tall) < 0.02 and absf(float(q[6]) - k.wide) < 0.02:
			k.egg = Vector3(float(q[0]), float(q[1]), float(q[2]))
			k.stem = Vector2(float(q[3]), float(q[4]))
		else:
			_egg(k)
			asked += 1
		out[k.id] = [snappedf(k.egg.x, 0.01), snappedf(k.egg.y, 0.01), snappedf(k.egg.z, 0.01), snappedf(k.stem.x, 0.01), snappedf(k.stem.y, 0.01), snappedf(k.tall, 0.001), snappedf(k.wide, 0.001)]
	if asked and World.args.has("quiet"): print("Plants: %d kinds are not in %s, or have changed: woods eggs=1 writes them" % [asked, EGGS])
	return out

static func _egg(k: Kind) -> void:
	var leaf := PackedVector3Array()
	var foot := []
	var all := 0
	for s in k.mesh.get_surface_count():
		var A := k.mesh.surface_get_arrays(s)
		var V: PackedVector3Array = A[Mesh.ARRAY_VERTEX]
		var U: Variant = A[Mesh.ARRAY_TEX_UV]
		if not U is PackedVector2Array or U.size() != V.size(): continue
		for i in range(0, V.size(), maxi(1, V.size() / 900)):
			all += 1
			if U[i].x > 0.02: leaf.append(V[i])
			elif V[i].y > k.tall * 0.04 and V[i].y < k.tall * 0.35: foot.append(Vector2(V[i].x, V[i].z).length())
	var y: Array = Array(leaf).map(func(v: Vector3) -> float: return v.y)
	var r: Array = Array(leaf).map(func(v: Vector3) -> float: return Vector2(v.x, v.z).length())
	y.sort()
	r.sort()
	foot.sort()
	k.stem = Vector2.ZERO
	var hi: float = y[int(y.size() * 0.96)] if y.size() else 0.0
	if leaf.size() < 40 or leaf.size() < all * 0.2 or hi < k.tall * 0.6:      # a stone, with moss at its foot at the most: its box
		k.egg = Vector3(k.tall * 0.48, maxf(0.2, k.tall * 0.5), maxf(0.2, k.wide * 0.8)) if k.solid < 2.0 else Vector3.ZERO
		return
	var lo: float = y[int(y.size() * 0.04)]
	k.egg = Vector3((lo + hi) * 0.5, maxf(0.2, (hi - lo) * 0.56), maxf(0.2, r[int(r.size() * 0.88)]))
	if k.tall > 3.0 and foot.size() > 8: k.stem = Vector2(maxf(lo, k.tall * 0.3) * 0.6, maxf(0.1, foot[int(foot.size() * 0.6)]))

## What is solid of a kind, and how it makes a wood.
func _stands(k: Kind) -> void:
	var stone := k.tall < 3.6
	var tree := k.tall > 4.0 and k.solid < 2.0
	for b: String in k.first:
		var o: PackedFloat32Array = k.first[b]
		for u in range(0, o.size(), 16):
			var x := o[u + 3]
			var y := o[u + 7]
			var z := o[u + 11]
			var s := o[u + 15]
			if s <= 0.0: continue
			Solid.round_(x, z, k.solid * s, y - 0.5, y + k.tall * s * (0.8 if stone else 1.0), stone, k.solid >= 2.0 and k.mat != mats[1])      # trees, boulders and crystals thin out before the eye; only cliffs, spires and mesas stop it
			if tree: _wood[clampi(int((z - Land.x0) / 16.0), 0, W - 1) * W + clampi(int((x - Land.x0) / 16.0), 0, W - 1)] += 0.34

static func thick(x: float, z: float) -> float:
	if _wood.is_empty(): return 0.0
	var i := clampi(int((x - Land.x0) / 16.0), 1, W - 2)
	var j := clampi(int((z - Land.x0) / 16.0), 1, W - 2)
	return minf(1.0, (_wood[j * W + i] * 2.0 + _wood[j * W + i - 1] + _wood[j * W + i + 1] + _wood[(j - 1) * W + i] + _wood[(j + 1) * W + i]) / 6.0 * 1.6)

func _index() -> void:
	for n in kinds.size():
		var k := kinds[n]
		for b: String in k.first:
			var key := Vector2i(int(b.get_slice("_", 0)), int(b.get_slice("_", 1)))
			if k.pic < 0 and k.far >= 1500.0: _put_block(n, key, b)      # what is seen from everywhere stands for good
			else:
				if not _by.has(key): _by[key] = []
				_by[key].append([n, b])

func _put_block(n: int, key: Vector2i, b: String) -> MultiMeshInstance3D:
	var k := kinds[n]
	var o: MultiMeshInstance3D
	if _free.size(): o = _free.pop_back()
	else:
		o = MultiMeshInstance3D.new()
		o.multimesh = MultiMesh.new()
		o.multimesh.transform_format = MultiMesh.TRANSFORM_3D
		o.multimesh.use_custom_data = true
		add_child(o)
	var buf: PackedFloat32Array = k.first[b]
	var mm := o.multimesh
	mm.instance_count = 0
	mm.mesh = k.mesh
	mm.instance_count = buf.size() / 16
	mm.buffer = buf
	o.material_override = k.mat
	o.set_instance_shader_parameter("span", Vector2(k.near, k.near * 0.16 + 4.0 if k.pic >= 0 else 0.0))
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if k.tall > 0.75 or k.wide > 1.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var lo := INF
	var hi := -INF
	for i in range(7, buf.size(), 16):
		lo = minf(lo, buf[i])
		hi = maxf(hi, buf[i])
	o.custom_aabb = AABB(Vector3(Land.x0 + key.x * B - k.wide * 1.4, lo - 6.0, Land.x0 + key.y * B - k.wide * 1.4), Vector3(B + k.wide * 2.8, hi - lo + 8.0 + k.tall * 1.6, B + k.wide * 2.8))
	o.visible = true
	return o

func tick(eye: Vector3, jump := false, dt := 0.0) -> void:
	for m in mats: _feet(m)
	aside.tick(eye, dt, jump)
	if jump or eye.distance_squared_to(_at) > 36.0:
		var on := (eye - _at).limit_length(9.0) * 1.5 if not jump and _at.is_finite() and ahead else Vector3.ZERO      # where he will be: on a mount he does 17 m in a second
		_at = eye
		_want(eye + on)
	var t0 := Time.get_ticks_usec()
	while _todo.size() and (jump or Time.get_ticks_usec() - t0 < 700):
		var q: Array = _todo.pop_back()
		if not _have.has(q[1]): _have[q[1]] = _put_block(q[1].x, q[2], q[3])

static func _feet(m: ShaderMaterial) -> void:
	var l := []
	for i in 8: l.append(Vector4(World.walkers[i].x, World.walkers[i].y, World.walkers[i].z, 0.55) if i < World.walkers.size() else Vector4.ZERO)
	m.set_shader_parameter("feet", l)

func _want(eye: Vector3) -> void:
	var want := {}
	_todo.clear()
	var c := Vector2i(int((eye.x - Land.x0) / B), int((eye.z - Land.x0) / B))
	var r := 4
	for j in range(c.y - r, c.y + r + 1):
		for i in range(c.x - r, c.x + r + 1):
			var key := Vector2i(i, j)
			if not _by.has(key): continue
			var x := Land.x0 + i * B
			var z := Land.x0 + j * B
			var d := Vector2(maxf(maxf(x - eye.x, eye.x - x - B), 0.0), maxf(maxf(z - eye.z, eye.z - z - B), 0.0)).length()
			for q: Array in _by[key]:
				if d > kinds[q[0]].near * 1.16 + 14.0: continue
				var id := Vector3i(q[0], i, j)
				want[id] = true
				if not _have.has(id): _todo.append([d, id, key, q[1]])
	_todo.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	for id: Vector3i in _have.keys():
		if want.has(id): continue
		var o: MultiMeshInstance3D = _have[id]
		o.visible = false
		_free.append(o)
		_have.erase(id)

# ---------------------------------------------------------------- far off

func _far_blocks(n: int) -> void:
	if n == 0: return
	_far = Shade.file("res://shaders/far.gdshader")
	var K := PackedVector4Array()
	K.resize(256)
	var all := {}
	for k in kinds:
		if k.pic < 0: continue
		K[k.pic] = Vector4(maxf(k.wide * 1.06, k.tall * 0.55), 0.0, k.near, k.far)
		K[k.pic].y = K[k.pic].x * 0.94
		for b: String in k.first:
			var key := Vector2i(int(b.get_slice("_", 0)) / 4, int(b.get_slice("_", 1)) / 4)
			if not all.has(key): all[key] = PackedFloat32Array()
			all[key].append_array(k.first[b])
	_far.set_shader_parameter("kinds", K)
	var q := QuadMesh.new()
	for key: Vector2i in all:
		var buf: PackedFloat32Array = all[key]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = q
		mm.instance_count = buf.size() / 16
		mm.buffer = buf
		var o := MultiMeshInstance3D.new()
		o.multimesh = mm
		o.material_override = _far
		o.custom_aabb = AABB(Vector3(Land.x0 + key.x * FB - 12.0, -30.0, Land.x0 + key.y * FB - 12.0), Vector3(FB + 24.0, 480.0, FB + 24.0))
		o.visible = false
		add_child(o)
		_far_nodes.append(o)

## Every kind stands once in a black room and is taken from eight sides, its colours first and then which way it faces.
func _pictures(n: int) -> void:
	var t0 := Time.get_ticks_msec()
	var cols := 32
	var rows := ceili(n * 8.0 / cols)
	var v := SubViewport.new()
	v.own_world_3d = true
	v.transparent_bg = true
	v.size = Vector2i(cols * PX, rows * PX)
	v.msaa_3d = Viewport.MSAA_4X
	v.positional_shadow_atlas_size = 0
	v.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.size = rows
	cam.position = Vector3(cols * 0.5, -rows * 0.5, 50.0)
	cam.far = 100.0
	v.add_child(cam)
	var m := Shade.file("res://shaders/far_bake.gdshader")
	var K: PackedVector4Array = _far.get_shader_parameter("kinds")
	for k in kinds:
		if k.pic < 0: continue
		var s := 0.5 / K[k.pic].x
		for i in 8:
			var o := MeshInstance3D.new()
			o.mesh = k.mesh
			o.material_override = m
			var c := k.pic * 8 + i
			o.transform = Transform3D(Basis(Vector3.UP, -i * TAU / 8.0).scaled(Vector3.ONE * s), Vector3(c % cols + 0.5, -(c / cols) - 0.5 - K[k.pic].y * s, 0.0))
			o.lod_bias = 100.0
			o.set_instance_shader_parameter("cut", -0.05 * K[k.pic].x)
			v.add_child(o)
	add_child(v)
	cam.current = true
	for look in 2:
		m.set_shader_parameter("look", float(look))
		v.render_target_update_mode = SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
		if not is_instance_valid(self) or not is_inside_tree(): return
		var t1 := Time.get_ticks_msec()
		var im := v.get_texture().get_image()
		var t2 := Time.get_ticks_msec()
		im.generate_mipmaps()
		if World.args.has("quiet"): print("  drawn %d, read %d, mips %d" % [t1 - t0, t2 - t0, Time.get_ticks_msec() - t0])
		if Main.args.has("pictures"): im.save_png(str(Main.args.pictures) + "/far_%d.png" % look)
		_far.set_shader_parameter(["colours", "faces"][look], ImageTexture.create_from_image(im))
	_far.set_shader_parameter("grid", Vector2(cols, rows))
	v.queue_free()
	for o in _far_nodes: o.visible = true
	if World.args.has("quiet"): print("far pictures of %d kinds after %d ms" % [n, Time.get_ticks_msec() - t0])
