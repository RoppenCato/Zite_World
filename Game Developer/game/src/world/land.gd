class_name Land
## The land as numbers: what Ross's bake in game/world/land/ says (docs/contracts.md, 5), read once, and asked by everybody through World. The drawing: terrain.gd, water.gd, grass.gd, plants.gd.
## The drawn ground is flat between three points of a net 2 m wide; height() makes the same sum, so nobody floats or sinks. Row 0 is the north edge, column 0 the west.
## Another land for a try:  land=C:/folder  on the command line. No files at all: gentle hills, so that the game always runs.

static var x0 := -1536.0
static var x1 := 1536.0
static var n := 1537                      ## points a side
static var step := 2.0                    ## metres between two
static var h: PackedFloat32Array
static var w: PackedFloat32Array          ## the water's face, -1000 where it is dry
static var g1: PackedByteArray            ## grass, path, rock, sand
static var g2: PackedByteArray            ## snow, mud, paving, special
static var tint: PackedByteArray
static var share: Array[PackedByteArray] = []      ## how much of each zone a place is, Z a side
const Z := 193
static var ids: PackedStringArray = []
static var tex := {}
static var wet := {}                      ## squares of 64 m with water in them: column * 4096 + row
static var beyond_h: PackedFloat32Array   ## past the edge, two numbers a point, 97 a side
static var made := false                  ## a real bake lies there
static var folder := "res://world/land"
const BEYOND := 6144.0                    ## half the width of what is drawn past the edge

# ---------------------------------------------------------------- read

static func read() -> void:
	if tex.size() and h.size(): return
	folder = str(World.args.get("land", "res://world/land"))
	x1 = float(Data.table("zones").get("size", 3072)) / 2.0
	x0 = -x1
	ids = Zones.zones().map(func(q: Dictionary) -> String: return q.id)
	made = FileAccess.file_exists(folder + "/height.bin")
	if made: _files()
	else: _hills()
	step = (x1 - x0) / (n - 1)
	_give()

static func image(name: String, form: Image.Format) -> Image:
	var f := folder + "/" + name
	if FileAccess.file_exists(f):
		var im := Image.new()
		if im.load_png_from_buffer(FileAccess.get_file_as_bytes(f)) == OK:
			im.convert(form)
			return im
	if ResourceLoader.exists(f):      # an exported game holds it only as Godot took it in
		var im: Image = (load(f) as Texture2D).get_image()
		if im.is_compressed(): im.decompress()
		im.convert(form)
		return im
	push_warning("the land has no %s" % name)
	return null

static func _files() -> void:
	h = FileAccess.get_file_as_bytes(folder + "/height.bin").to_float32_array()
	n = roundi(sqrt(h.size()))
	w = FileAccess.get_file_as_bytes(folder + "/water.bin").to_float32_array()
	if w.size() != h.size():
		w = PackedFloat32Array()
		w.resize(h.size())
		w.fill(-1000.0)
	var a := image("ground.png", Image.FORMAT_RGBA8)
	var b := image("ground2.png", Image.FORMAT_RGBA8)
	var t := image("tint.png", Image.FORMAT_RGBA8)
	var g := image("grass.png", Image.FORMAT_RGBA8)
	var z := image("zone.png", Image.FORMAT_L8)
	var f := image("flow.png", Image.FORMAT_RGB8)
	tex.ground = a if a else _plain(Color(1, 0, 0, 0))
	tex.ground2 = b if b else _plain(Color(0, 0, 0, 0))
	tex.tint = t if t else _plain(Color(0.42, 0.6, 0.24, 1.0))
	tex.grass = g if g else _plain(Color(0, 0.5, 0.3, 0.3))
	tex.flow = f if f else _plain(Color(0.5, 0.5, 0))
	_shares(z)

static func _plain(c: Color) -> Image:
	var im := Image.create_empty(64, 64, false, Image.FORMAT_RGBA8)
	im.fill(c)
	return im

static func _hills() -> void:
	n = 385
	var s := (x1 - x0) / (n - 1)
	var f := FastNoiseLite.new()
	f.frequency = 0.0021
	f.seed = 3
	h.resize(n * n)
	w.resize(n * n)
	w.fill(-1000.0)
	for j in n: for i in n: h[j * n + i] = 9.0 + 16.0 * f.get_noise_2d(x0 + i * s, x0 + j * s)
	tex.ground = _plain(Color(1, 0, 0, 0))
	tex.ground2 = _plain(Color(0, 0, 0, 0))
	tex.tint = _plain(Color(0.42, 0.6, 0.24, 1.0))
	tex.grass = _plain(Color(0, 0.5, 0.3, 0.3))
	tex.flow = _plain(Color(0.5, 0.5, 0))
	_shares(null)

## How much of each zone a place is, softly over some 60 m: from zone.png, or from the zones' middles when there is none.
static func _shares(z: Image) -> void:
	var near := PackedByteArray()
	near.resize(Z * Z)
	if z:
		z.resize(Z, Z, Image.INTERPOLATE_NEAREST)
		near = z.get_data()
	else:
		for j in Z: for i in Z: near[j * Z + i] = ids.find(Zones.at(x0 + i * (x1 - x0) / (Z - 1), x0 + j * (x1 - x0) / (Z - 1)))
	share.clear()
	for k in 9:
		var one := PackedByteArray()
		one.resize(Z * Z)
		for i in Z * Z: if near[i] == k: one[i] = 255
		var im := Image.create_from_data(Z, Z, false, Image.FORMAT_L8, one)
		im.resize(48, 48, Image.INTERPOLATE_TRILINEAR)
		im.resize(Z, Z, Image.INTERPOLATE_CUBIC)
		share.append(im.get_data())

## The same for the shaders.
static func _give() -> void:
	g1 = tex.ground.get_data()
	g2 = tex.ground2.get_data()
	tint = tex.tint.get_data()
	var H := Image.create_from_data(n, n, false, Image.FORMAT_RF, h.to_byte_array())
	H.generate_mipmaps()
	var layers: Array[Image] = []
	for k in 3:
		var o := PackedByteArray()
		o.resize(Z * Z * 3)
		for q in 3:
			var s := share[k * 3 + q]
			for i in Z * Z: o[i * 3 + q] = s[i]
		layers.append(Image.create_from_data(Z, Z, false, Image.FORMAT_RGB8, o))
	var zs := Texture2DArray.new()
	zs.create_from_images(layers)
	for k: String in ["ground", "ground2", "tint", "grass"]: (tex[k] as Image).generate_mipmaps()
	tex = {"height": ImageTexture.create_from_image(H), "water": ImageTexture.create_from_image(Image.create_from_data(n, n, false, Image.FORMAT_RF, w.to_byte_array())), "ground": ImageTexture.create_from_image(tex.ground),
		"ground2": ImageTexture.create_from_image(tex.ground2), "tint": ImageTexture.create_from_image(tex.tint), "grass": ImageTexture.create_from_image(tex.grass), "flow": ImageTexture.create_from_image(tex.flow), "zones": zs, "beyond": _beyond(), "face": _face()}
	for k: String in ["height", "water", "ground", "ground2", "tint", "grass", "flow", "zones", "beyond", "face"]: Shade.put("w_" + k, tex[k])
	Shade.put("w_land", Vector4(x1, step, n, BEYOND))

## Past the edge: mountains go on where the land ends high, the sea where it ends low. Two numbers a point: how high, and how much the ridges add.
static func _beyond() -> ImageTexture:
	var m := 97
	var o := PackedFloat32Array()
	o.resize(m * m * 2)
	var s := 2.0 * BEYOND / (m - 1)
	for j in m:
		for i in m:
			var x := -BEYOND + i * s
			var z := -BEYOND + j * s
			var qx := clampf(x, x0, x1)
			var qz := clampf(z, x0, x1)
			var e := Vector2(x - qx, z - qz).length()
			var sum := 0.0      # what the edge is like round there: a mean over a wide stretch
			for k in 9:
				var a := (k - 4) * 110.0
				var u := clampf(qx + (a if absf(z) > absf(x) else 0.0), x0, x1)
				var v := clampf(qz + (a if absf(x) >= absf(z) else 0.0), x0, x1)
				sum += clampf(height(u, v), -10.0, 60.0) / 9.0
			var high := smoothstep(2.0, 26.0, sum)
			var far := smoothstep(200.0, 1500.0, e) * (1.0 - 0.75 * smoothstep(3200.0, 5200.0, e))
			o[(j * m + i) * 2] = lerpf(-26.0, 40.0 + 120.0 * far, high)
			o[(j * m + i) * 2 + 1] = lerpf(4.0, 90.0 + 520.0 * far, high)
	beyond_h = o
	return ImageTexture.create_from_image(Image.create_from_data(m, m, false, Image.FORMAT_RGF, o.to_byte_array()))

## The water's face as a net that goes on under the land beside it: (face, 1) where there is water, (0, 0) where there is none, and coarser and coarser means of it: whoever finds none looks one coarser.
static func _face() -> ImageTexture:
	var m := (n - 1) / 2
	var o := PackedFloat32Array()
	o.resize(m * m * 2)
	wet = {}
	var b := roundi(32.0 / step)
	for j in m:
		var r := j * 2 * n
		for i in m:
			var k := r + i * 2
			var y := maxf(maxf(w[k], w[k + 1]), maxf(w[k + n], w[k + n + 1]))
			if y < -900.0: continue
			o[(j * m + i) * 2] = y
			o[(j * m + i) * 2 + 1] = 1.0
			wet[(i / b) * 4096 + j / b] = true
	var im := Image.create_from_data(m, m, false, Image.FORMAT_RGF, o.to_byte_array())
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)

# ---------------------------------------------------------------- asked

static func height(x: float, z: float) -> float:
	var u := (x - x0) / step
	var v := (z - x0) / step
	var i := clampi(int(u), 0, n - 2)
	var j := clampi(int(v), 0, n - 2)
	var fx := clampf(u - i, 0.0, 1.0)
	var fz := clampf(v - j, 0.0, 1.0)
	var k := j * n + i
	var b := h[k + 1]
	var c := h[k + n]
	if fx + fz < 1.0:
		var a := h[k]
		return a + (b - a) * fx + (c - a) * fz
	var d := h[k + n + 1]
	return d + (c - d) * (1.0 - fx) + (b - d) * (1.0 - fz)

static func normal(x: float, z: float) -> Vector3:
	return Vector3(height(x - 1.0, z) - height(x + 1.0, z), 2.0, height(x, z - 1.0) - height(x, z + 1.0)).normalized()

## The water's face there, -INF where there is none near or it lies under the ground.
static func water(x: float, z: float) -> float:
	var i := clampi(roundi((x - x0) / step), 0, n - 1)
	var j := clampi(roundi((z - x0) / step), 0, n - 1)
	var y := w[j * n + i]
	return y if y > -900.0 and y > height(x, z) else -INF

static func _at(q: PackedByteArray, x: float, z: float) -> int:
	var side := roundi(sqrt(q.size() / 4.0))
	return (clampi(roundi((z - x0) / (x1 - x0) * (side - 1)), 0, side - 1) * side + clampi(roundi((x - x0) / (x1 - x0) * (side - 1)), 0, side - 1)) * 4

## What one treads on, as Snd.foot names it: grass sand wetsand gravel rock water snow mud cobble.
static func ground(x: float, z: float) -> String:
	var y := height(x, z)
	var lv := water(x, z)
	if lv > y + 0.06: return "water"
	var a := _at(g1, x, z)
	var b := _at(g2, x, z)
	var best := "grass"
	var most := g1[a]
	for q: Array in [[g1[a + 1], "gravel"], [g1[a + 2], "rock"], [g1[a + 3], "sand"], [g2[b], "snow"], [g2[b + 1], "mud"], [g2[b + 2], "cobble"], [g2[b + 3], "rock"]]:
		if q[0] > most:
			most = q[0]
			best = q[1]
	if best == "sand":
		var near := w[clampi(roundi((z - x0) / step), 0, n - 1) * n + clampi(roundi((x - x0) / step), 0, n - 1)]
		if near > -900.0 and y < near + 0.4: return "wetsand"
	if best == "grass" and normal(x, z).y < 0.72: return "rock"
	return best

## How much of each zone a place is: {"sunblossom": 0.8, "crownlands": 0.2}
static func zones_at(x: float, z: float) -> Dictionary:
	var u := clampf((x - x0) / (x1 - x0), 0.0, 1.0) * (Z - 1)
	var v := clampf((z - x0) / (x1 - x0), 0.0, 1.0) * (Z - 1)
	var i := mini(int(u), Z - 2)
	var j := mini(int(v), Z - 2)
	var fx := u - i
	var fz := v - j
	var k := j * Z + i
	var o := {}
	var sum := 0.0
	for q in mini(9, share.size()):
		var s := share[q]
		var a := lerpf(lerpf(s[k], s[k + 1], fx), lerpf(s[k + Z], s[k + Z + 1], fx), fz)
		if a > 3.0:
			o[ids[q]] = a
			sum += a
	for q: String in o: o[q] /= sum
	return o

static func zone_id(x: float, z: float) -> String:
	var d := zones_at(x, z)
	var best := ""
	for k: String in d: if best == "" or d[k] > d[best]: best = k
	return best if best else Zones.at(x, z)

# ---- what the starter's parts still ask; it goes with them
static func coast(x: float, z: float) -> float: return -1.0 if water(x, z) > -INF else 99.0
static func wood(x: float, z: float) -> float: return Plants.thick(x, z)
