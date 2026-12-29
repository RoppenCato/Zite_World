class_name Data
## The tables and the shapes: `Data.table("foes")` is game/data/foes.json, read once; `Data.mesh("ironSword")` is game/shapes/ironSword.res.

static var _tables := {}
static func table(name: String) -> Dictionary:
	if not _tables.has(name):
		var t: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/%s.json" % name))
		if not t is Dictionary: push_error("data/%s.json cannot be read" % name)
		_tables[name] = t if t is Dictionary else {}
	return _tables[name]

static var _shapes := {}
static func mesh(name: String) -> ArrayMesh:
	if not _shapes.has(name):
		var f := "res://shapes/%s.res" % name
		_shapes[name] = load(f) if ResourceLoader.exists(f) else _like(name)
	return _shapes[name]

## A weapon whose shape is not made yet looks like the one its row is `like`.
static func _like(name: String) -> ArrayMesh:
	var W := table("weapons")
	for k: String in W:
		if not W[k] is Dictionary or W[k].get("shape") != name or not W[k].has("like"): continue
		var other: String = W.get(W[k].like, {}).get("shape", "")
		if other == name: continue
		push_warning("no game/shapes/%s.res: it is drawn as '%s'" % [name, other])
		return mesh(other)
	return null

static var _held: ShaderMaterial
## What a thing in a hand is drawn with: the colours in its corners, in the same light as he who holds it.
static func held() -> ShaderMaterial:
	if _held == null:
		_held = Shade.file("res://shaders/held.gdshader")
	return _held

## How a small mesh with its colours in CUSTOM0 is made.
const COLOUR := Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
