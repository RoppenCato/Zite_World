class_name UiPages
extends RefCounted
## The painted pages of the great map: the world, a page for each land, and Aurenhal as a town. Which piece of the land each shows, and the line round every land: world/land/maps/maps.json (Ross).
## And what he has walked: a grid over the whole land, kept in the save; what is not in it lies under cloud. Owner: Vera.
##   box(id) over(id) at(x, z) picture(id) outline(land) sign(land) veil(id) places(land) share(land) sees(x, z) walk(x, z)

const DIR := "res://world/land/maps/"
const CELLS := 96                ## the grid is so many squares wide, 32 m each
const SIGHT := 115.0             ## so far round him he finds what has a name
const WIDER := 2                 ## and the cloud lifts so many squares farther: the ways on from there can be guessed

static var _d := {}
static var _tex := {}            ## the pictures that are open: file: Texture2D
static var _asked := {}          ## those that are being read meanwhile
static var _lines := {}
static var _cells := {}          ## land: which squares lie in it
static var _seen := PackedByteArray()
static var _open := PackedByteArray()      ## the same and WIDER round it: here no cloud lies
static var _veils := {}          ## id: [texture, of which _news]
static var _shapes := {}
static var _news := 0            ## goes up whenever the cloud lifts somewhere
static var _guess := false       ## a game from before this was kept: what he has seen is guessed once

static func _all() -> Dictionary:
	if _d.is_empty():
		var t: Variant = JSON.parse_string(FileAccess.get_file_as_string(DIR + "maps.json"))
		_d = t
	return _d

static func has(id: String) -> bool: return _all().maps.has(id)
## The piece of the land a page shows, in metres: x east, y south.
static func box(id: String) -> Rect2:
	var b: Array = _all().maps[id].box
	return Rect2(b[0], b[1], b[2] - b[0], b[3] - b[1])
static func name_of(id: String) -> String: return "Zite World" if id == "world" else str(Zones.one(id).get("name", "")).get_slice(" (", 0)
## The page one step farther off.
static func over(id: String) -> String: return "" if id == "world" else "crownlands" if id == "aurenhal" else "world"
## The page of the place where somebody stands: the land's, and in the city the city's.
static func at(x: float, z: float) -> String:
	var h := str(Zones.hub_at(x, z).get("id", ""))
	if h and has(h): return h
	var l := Zones.at(x, z)
	return l if has(l) else "world"

static func outline(land: String) -> PackedVector2Array:
	if not _lines.has(land):
		var o := PackedVector2Array()
		for p: Array in _all().zones[land].outline: o.append(Vector2(p[0], p[1]))
		_lines[land] = o
	return _lines[land]
static func sign_(land: String) -> Vector2: return Vector2(_all().zones[land].sign[0], _all().zones[land].sign[1])
## The land whose shape holds this place; "" in the sea.
static func land_at(p: Vector2) -> String:
	for z: Dictionary in Zones.zones(): if Geometry2D.is_point_in_polygon(p, outline(z.id)): return z.id
	return ""

# ---- the pictures ----

static func _file(id: String) -> String: return DIR + str(_all().maps[id].file)
static func painted(id: String) -> bool: return ResourceLoader.exists(_file(id))
## Percy's frame, corners and ribbon for a page: q is frame, top, foot or ribbon. The city wears what its land wears.
static func _dress(id: String, q: String) -> String: return "res://ui/map/%s_%s.png" % [q, "crownlands" if id == "aurenhal" else id]
static func _files(id: String) -> Array: return [_file(id)] + ["frame", "top", "foot", "ribbon"].map(func(q: String) -> String: return _dress(id, q)) if id else []
## Read meanwhile, so that it is there when he asks for it.
static func ahead(id: String) -> void:
	for f: String in _files(id):
		if _tex.has(f) or _asked.has(f) or not ResourceLoader.exists(f): continue
		_asked[f] = true
		ResourceLoader.load_threaded_request(f)
static func _read(f: String) -> Texture2D:
	if not _tex.has(f):
		_tex[f] = (ResourceLoader.load_threaded_get(f) if _asked.has(f) else load(f)) if ResourceLoader.exists(f) else null
		_asked.erase(f)
	return _tex[f]
static func dress(id: String, q: String) -> Texture2D: return _read(_dress(id, q))
## [picture, which part of it in its own pixels]; until a page is painted, its piece of the great picture.
static func picture(id: String) -> Array:
	var t := _read(_file(id))
	if t: return [t, Rect2(Vector2.ZERO, t.get_size())]
	t = UiMap.picture()
	var b := box(id)
	var k := t.get_width() / UiMap.wide()
	return [t, Rect2((b.position + Vector2.ONE * UiMap.wide() * 0.5) * k, b.size * k)]
## All of them but these are let go: each is 15 to 20 MB of the card's memory.
static func only(ids: Array) -> void:
	var keep := []
	for id: String in ids: keep += _files(id)
	for f: String in _tex.keys(): if not f in keep: _tex.erase(f)
	for f: String in _asked.keys():
		if f in keep or ResourceLoader.load_threaded_get_status(f) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: continue
		ResourceLoader.load_threaded_get(f)      # else it is kept for whoever asked
		_asked.erase(f)
## He is in this page's land now: it is there when he opens the map, and the one before is let go.
static func here(id: String) -> void:
	if not "map" in Ui.shown: only([id])
	ahead(id)

# ---- what he has walked ----

static func anew() -> void:
	_seen = PackedByteArray()
	_seen.resize(CELLS * CELLS)
	_open = _seen.duplicate()
	_news += 1
	_guess = false
static func give() -> String:
	var o := PackedByteArray()
	o.resize(CELLS * CELLS / 8)
	for i in _seen.size(): if _seen[i]: o[i >> 3] |= 1 << (i & 7)
	return Marshalls.raw_to_base64(o)
static func take(s: String, old: bool) -> void:
	anew()
	_guess = old
	var o := Marshalls.base64_to_raw(s) if s else PackedByteArray()
	if o.size() * 8 == _seen.size(): for i in _seen.size(): if o[i >> 3] >> (i & 7) & 1: _lift(i % CELLS, i / CELLS)
static func _lift(i: int, j: int) -> void:
	_seen[j * CELLS + i] = 1
	for y in range(maxi(0, j - WIDER), mini(CELLS, j + WIDER + 1)):
		for x in range(maxi(0, i - WIDER), mini(CELLS, i + WIDER + 1)): if absi(x - i) + absi(y - j) < WIDER * 2: _open[y * CELLS + x] = 1

static func _cell(v: float) -> int: return clampi(floori((v / UiMap.wide() + 0.5) * CELLS), 0, CELLS - 1)
static func sees(x: float, z: float) -> bool: return _seen.size() > 0 and _seen[_cell(z) * CELLS + _cell(x)] > 0
## The cloud lifts round a place.
static func walk(x: float, z: float, r := SIGHT) -> void:
	if _seen.is_empty(): anew()
	if _guess: _remember()
	var town := Zones.hub_at(x, z)      # in a town he sees all of it
	if town and r == SIGHT:
		x = town.x
		z = town.z
		r = maxf(r, float(town.r) + 60.0)
	var a := UiMap.wide() / CELLS
	for j in range(_cell(z - r), _cell(z + r) + 1):
		for i in range(_cell(x - r), _cell(x + r) + 1):
			if _seen[j * CELLS + i]: continue
			var p := (Vector2(i, j) + Vector2(0.5, 0.5)) * a - Vector2.ONE * UiMap.wide() * 0.5
			if p.distance_to(Vector2(x, z)) > r: continue
			_lift(i, j)
			_news += 1
## He has been in the towns whose stones he knows, and where he has felled what lives there.
static func _remember() -> void:
	_guess = false
	for h: Dictionary in Zones.hubs(): if Stones.known.has(h.id) or Stones.been.has(h.id): walk(h.x, h.z, float(h.r) + 90.0)
	for a: Dictionary in Zones.areas():
		if not UiMap.been(a.zone): continue
		if UiBeastLore.known(str(a.get("boss", ""))) or (a.get("mobs", []) as Array).any(func(m: Dictionary) -> bool: return UiBeastLore.known(m.id)): walk(a.x, a.z, float(a.r) + 40.0)

## What lies under cloud on a page, as a small picture: white where he has not been.
static func veil(id: String) -> Texture2D:
	var land := "crownlands" if id == "aurenhal" else id
	if _seen.is_empty(): anew()
	var v: Array = _veils.get(land, [null, -1])
	if v[1] == _news: return v[0]
	var px := PackedByteArray()
	px.resize(CELLS * CELLS)
	if land == "world":
		for i in px.size(): px[i] = 0 if _open[i] else 255
	else: for i: int in _in(land): px[i] = 0 if _open[i] else 255
	var im := Image.create_from_data(CELLS, CELLS, false, Image.FORMAT_L8, px)
	if v[0] == null: v[0] = ImageTexture.create_from_image(im)
	else: (v[0] as ImageTexture).update(im)
	v[1] = _news
	_veils[land] = v
	return v[0]

## A land's own shape as such a picture.
static func shape(land: String) -> Texture2D:
	if not _shapes.has(land):
		var px := PackedByteArray()
		px.resize(CELLS * CELLS)
		for i: int in _in(land): px[i] = 255
		_shapes[land] = ImageTexture.create_from_image(Image.create_from_data(CELLS, CELLS, false, Image.FORMAT_L8, px))
	return _shapes[land]

static func _in(land: String) -> PackedInt32Array:
	if not _cells.has(land):
		var o := PackedInt32Array()
		var b := box(land)
		var a := UiMap.wide() / CELLS
		for j in range(_cell(b.position.y), _cell(b.end.y) + 1):
			for i in range(_cell(b.position.x), _cell(b.end.x) + 1):
				if Geometry2D.is_point_in_polygon((Vector2(i, j) + Vector2(0.5, 0.5)) * a - Vector2.ONE * UiMap.wide() * 0.5, outline(land)): o.append(j * CELLS + i)
		_cells[land] = o
	return _cells[land]

## The places of a land that have a name: [{"id", "name", "kind": hub/area/lair, "at": Vector2, "r", "found", "of": its row}]
static func places(land: String) -> Array:
	var o := []
	for h: Dictionary in Zones.hubs(): if h.zone == land: o.append({"id": h.id, "name": h.name, "kind": "hub", "at": Vector2(h.x, h.z), "r": float(h.r), "found": sees(h.x, h.z) or Stones.been.has(h.id) or Stones.known.has(h.id), "of": h})
	for a: Dictionary in Zones.areas(): if a.zone == land: o.append({"id": a.id, "name": a.name, "kind": "lair" if a.has("boss") else "area", "at": Vector2(a.x, a.z), "r": float(a.r), "found": sees(a.x, a.z), "of": a})
	return o
## [found, of how many]
static func share(land: String) -> Array:
	var p := places(land)
	return [p.filter(func(q: Dictionary) -> bool: return q.found).size(), p.size()]
