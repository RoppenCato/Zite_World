class_name Camps
extends RefCounted
## Who stands where: the areas of data/zones.json filled by data/spawns.json (how many, which groups) with places from world/land/spots.json where Ross has found level ones; levels rise toward the far side of an area.
## Whoever falls is back after 60 to 100 s, never within 25 m of him and never before his eyes; now and then one is an elite; the rare one of an area comes by chance. Bosses stand in their lairs, back after ten minutes.
## Nobody is there (no figure, no thought) beyond Mobs.FAR. Owner: Curt.
##   Camps.lair("skarn") -> {"at", "r", "yaw"}      Camps.places(area) -> its places      Camps.here(area, at)  the area's people set out round another place (tests)

const SHOWS := 150.0         ## so near he must be for them to stand there
const NOT_NEAR := 25.0
const BACK := [60.0, 100.0]
const BOSS_BACK := 600.0
const ELITE := 0.045
const RARE_EACH := [240.0, 540.0]      ## the dice are thrown for the rare one every so many seconds that he is about,
const RARE := 0.4                      ## and it comes so often
const RARE_STAYS := 900.0

static var all := {}         ## area id: {"row", "places": [], "made"}
static var lairs := {}       ## boss id: {"row", "at", "r", "yaw", "back", "boss"}
static var on := true        ## false: nobody comes by himself (tests)
static var _t := 0.0
static var _was := Vector3.INF
static var _fresh := 0.0
static var _spots: Array = []
static var _roads: Array = []
static var _read := false

static func start() -> void:
	all.clear()
	lairs.clear()
	_was = Vector3.INF
	_fresh = 1.0
	_read = false
	on = not Main.args.has("nomobs")
	for a: Dictionary in Zones.areas():
		if a.has("boss"): lairs[a.boss] = {"row": a, "at": Vector3(a.x, 0, a.z), "r": minf(30.0, float(a.r) * 0.75), "yaw": 0.0, "back": 0.0, "boss": null, "laid": false}
		else: all[a.id] = {"row": a, "places": [], "made": false, "rare": {}, "rare_t": randf_range(20.0, 200.0), "at": Vector3(a.x, 0, a.z)}

static func clear() -> void:
	for k: String in all: for p: Dictionary in all[k].places: p.mob = null
	for k: String in lairs: lairs[k].boss = null
	_fresh = 1.0

# ---------------------------------------------------------------- the ground they stand on

static func _land() -> void:
	_read = true
	_spots = []
	_roads = []
	var f := "res://world/land/spots.json"
	if FileAccess.file_exists(f):
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(f))
		_spots = d if d is Array else d.get("spots", []) if d is Dictionary else []
	f = "res://world/land/roads.json"
	if FileAccess.file_exists(f):
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(f))
		for r: Variant in (d if d is Array else d.get("roads", []) if d is Dictionary else []):
			var l: Array = r.get("points", r.get("line", r.get("pts", []))) if r is Dictionary else r
			var line := PackedVector2Array()
			for p: Variant in l: if p is Array and p.size() >= 2: line.append(Vector2(p[0], p[-1]))
			if line.size() > 1: _roads.append(line)

static func road(x: float, z: float) -> float:
	var p := Vector2(x, z)
	var least := 1e9
	for l: PackedVector2Array in _roads:
		for i in l.size() - 1:
			if absf(l[i].x - x) > 260.0 or absf(l[i].y - z) > 260.0: continue
			least = minf(least, Geometry2D.get_closest_point_to_segment(p, l[i], l[i + 1]).distance_to(p))
	return least

## Whether somebody may live there: dry or not as he likes it, not steep, off the roads, away from hubs and lairs.
static func good(x: float, z: float, wet: bool) -> bool:
	var h := World.height(x, z)
	var w := World.water(x, z)
	if w > h + (1.6 if wet else 0.15): return false
	if World.normal(x, z).y < 0.80: return false
	if road(x, z) < 11.0: return false
	for q: Dictionary in Zones.hubs(): if Vector2(q.x - x, q.z - z).length() < float(q.r) + 26.0: return false
	for k: String in lairs: if Vector2(lairs[k].at.x - x, lairs[k].at.z - z).length() < float(lairs[k].r) + 9.0: return false
	var p := World.push(Vector3(x, h, z), 0.9)
	return Vector2(p.x - x, p.z - z).length() < 0.4

## The places of an area, always the same ones.
static func _make(id: String) -> void:
	if not _read: _land()
	var A: Dictionary = all[id]
	A.made = true
	var a: Dictionary = A.row
	var c: Vector3 = A.at
	var S: Dictionary = Data.table("spawns").get(id, {})
	var dice := RandomNumberGenerator.new()
	dice.seed = hash(id)
	var groups: Array = S.get("groups", [])
	if groups.is_empty(): for q: Dictionary in a.mobs: groups.append({"of": Array([], TYPE_STRING, "", null) + [q.id], "w": 1.0})
	var n := int(S.get("n", clampi(roundi(float(a.r) * 0.2), 18, 32)))
	var known := {}
	for q: Dictionary in a.mobs: known[q.id] = q.levels
	# the way he comes from: the nearest hub; the far side is the harder one
	var from := Vector2(0, 1)
	var least := 1e9
	for q: Dictionary in Zones.hubs():
		var u := Vector2(a.x - q.x, a.z - q.z)
		if u.length() < least:
			least = u.length()
			from = u.normalized()
	var found: Array = _spots.filter(func(q: Dictionary) -> bool: return str(q.get("kind", "")) in ["camp", "mob", "level"] and Vector2(float(q.x) - a.x, float(q.z) - a.z).length() < float(a.r))
	var made := 0
	var tries := 0
	var centres: Array[Vector2] = []
	var many := ceili(n / 1.7)
	while made < n and tries < many * 7:
		var g := _pick(groups, dice)
		var i := tries
		tries += 1
		var at := Vector2(c.x, c.z) + Vector2.from_angle(i * 2.39996 + dice.randf() * 0.5) * float(a.r) * 0.96 * sqrt(fmod(i + 0.6, many) / many)
		if i < found.size() and A.at == Vector3(a.x, 0, a.z): at = Vector2(found[i].x, found[i].z)
		var close := false
		for q in centres: if q.distance_to(at) < 13.0: close = true
		var wet: bool = Mobs.kind(g.of[0]).swims or float(Mobs.kind(g.of[0]).hover) > 0.0
		if close or not good(at.x, at.y, wet): continue
		centres.append(at)
		var far := clampf((at - Vector2(c.x, c.z)).dot(from) / float(a.r) * 0.5 + 0.5, 0.0, 1.0)
		var pack: Array = []
		var elite: bool = dice.randf() < float(S.get("elite", ELITE)) and int(a.mobs[0].levels[1]) >= 5 and g.of.size() == 1
		for k in g.of.size():
			var mob: String = g.of[k]
			var lv: Array = known.get(mob, a.mobs[0].levels)
			var level := clampi(roundi(lerpf(lv[0], lv[1], far) + dice.randf_range(-0.35, 0.35)), lv[0], lv[1])
			var p := at
			if k > 0:
				for try_ in 6:
					p = at + Vector2.from_angle(dice.randf() * TAU) * (1.8 + 0.7 * k)
					if good(p.x, p.y, wet): break
			var q := {"area": id, "id": mob, "level": level + (1 if elite else 0), "rank": "elite" if elite or g.get("elite", false) else "", "x": p.x, "z": p.y, "roam": float(g.get("roam", Mobs.kind(mob).roam)), "back": 0.0, "mob": null, "new": true, "pack": pack, "yaw": dice.randf() * TAU}
			pack.append(q)
			A.places.append(q)
			made += 1

static func _pick(groups: Array, dice: RandomNumberGenerator) -> Dictionary:
	var sum := 0.0
	for g: Dictionary in groups: sum += float(g.get("w", 1.0))
	var x := dice.randf() * sum
	for g: Dictionary in groups:
		x -= float(g.get("w", 1.0))
		if x <= 0.0: return g
	return groups[-1]

static func places(id: String) -> Array:
	if not all[id].made: _make(id)
	return all[id].places

static func here(id: String, at: Vector3) -> void:
	var A: Dictionary = all[id]
	for p: Dictionary in A.places: if p.mob: Mobs.remove(p.mob)
	A.places = []
	A.at = at
	_make(id)

static func lair(id: String) -> Dictionary: return lairs.get(id, {})

# ---------------------------------------------------------------- one frame

static func tick(dt: float) -> void:
	if not on: return
	var h := Mobs.him().at
	if _was == Vector3.INF or _was.distance_to(h) > 40.0: _fresh = 1.0      # he was set down here: whoever lives here stands already
	_was = h
	_fresh -= dt
	_t -= dt
	if _t > 0.0 and _fresh < 0.9: return
	_t = 0.25
	_take_in()
	var near := 0
	for u in Mobs.list: if u is Mob and not u.dead and u.d < 120.0: near += 1
	for id: String in all:
		var A: Dictionary = all[id]
		var d := Vector2(A.at.x - h.x, A.at.z - h.z).length() - float(A.row.r)
		if d > Mobs.FAR + 20.0: continue
		if d < SHOWS + 90.0 and not A.has("warm"): _warm(A)
		if d < SHOWS and not A.made: _make(id)
		if not A.made: continue
		if A.row.has("rare"): _rare(A, d, h)
		var came := 0      # figures are made one or two at a time, but when he is set down among them
		for p: Dictionary in A.places:
			if came >= 2 and _fresh <= 0.0: break
			var one := _place(p, h, near)
			near += one
			came += one
	_lairs(h)

## The figures of an area are read from the disk beforehand, beside the game, and not in the frame in which the first one comes.
static var _held := {}
static func _warm(A: Dictionary) -> void:
	A.warm = true
	var ids: Array = A.row.mobs.map(func(q: Dictionary) -> String: return q.id)
	if A.row.has("rare"): ids.append(A.row.rare.id)
	for id: String in ids:
		var f := "res://models/mobs/%s.glb" % (Mobs.kind(id).model if Mobs.kind(id).model != "" else id)
		if _held.has(f) or not ResourceLoader.exists(f): continue
		_held[f] = null
		ResourceLoader.load_threaded_request(f)
static func _take_in() -> void:
	for f: String in _held:
		if _held[f] == null and ResourceLoader.load_threaded_get_status(f) == ResourceLoader.THREAD_LOAD_LOADED: _held[f] = ResourceLoader.load_threaded_get(f)

## A place: somebody comes to stand there, or goes. Gives 1 when somebody came.
static func _place(p: Dictionary, h: Vector3, near: int) -> int:
	var d := Vector2(p.x - h.x, p.z - h.z).length()
	var m := p.mob as Mob
	if m:
		if m.gone >= 1.0 or not m in Mobs.list: p.mob = null
		elif not m.dead and m.d > Mobs.FAR and m.st in ["calm", "wait"]:
			Mobs.remove(m)
			p.mob = null
			p.new = true
		return 0
	if d > SHOWS or Mobs.clock < p.back or near >= Mobs.AWAKE and d > 40.0 or near >= Mobs.AWAKE + 8: return 0
	if _fresh <= 0.0:
		if d < NOT_NEAR or d < 125.0 and seen(Vector3(p.x, World.height(p.x, p.z), p.z)) and (not p.new or d < 90.0): return 0
	elif d < 9.0: return 0
	_stand(p)
	return 1

static func _stand(p: Dictionary) -> void:
	var m := Mob.new(p.id, Vector3(p.x, 0, p.z), p.level, p.rank)
	m.roam = p.roam
	m.yaw = p.yaw
	m.face = p.yaw
	m.home_yaw = p.yaw
	m.spot_ = p
	p.mob = m
	p.new = false
	if p.pack.size() > 1:
		for q: Dictionary in p.pack:
			if q.mob and q.mob != m and not (q.mob as Mob).dead:
				m.pals = q.mob.pals
				break
		m.pals.append(m)
	if p.has("name"): m.name = p.name
	Mobs.add(m)

## Whether the eye looks there.
static func seen(at: Vector3) -> bool:
	var cam := Mobs.it.get_viewport().get_camera_3d()
	if cam == null: return false
	return cam.is_position_in_frustum(at + Vector3(0, 0.8, 0)) or cam.is_position_in_frustum(at + Vector3(0, 2.5, 0))

static func fell(m: Mob) -> void:
	var p := m.spot_
	p.back = Mobs.clock + randf_range(BACK[0], BACK[1])
	if p.get("rare", false):
		all[p.area].places.erase(p)
		all[p.area].rare = {}
		all[p.area].rare_t = randf_range(900.0, 1800.0)

## The rare one: the dice now and then while he is about; it stands in the place of nobody, in the middle of a camp.
static func _rare(A: Dictionary, d: float, h: Vector3) -> void:
	if d > SHOWS: return
	if not A.rare.is_empty():
		var p: Dictionary = A.rare
		if Mobs.clock > p.until and (p.mob == null or (p.mob as Mob).st == "calm" and (p.mob as Mob).d > 60.0):
			if p.mob: Mobs.remove(p.mob)
			A.places.erase(p)
			A.rare = {}
		return
	A.rare_t -= 0.25
	if A.rare_t > 0.0: return
	A.rare_t = randf_range(RARE_EACH[0], RARE_EACH[1])
	if randf() > RARE or A.places.is_empty(): return
	rare_now(A.row.id, h)

static func rare_now(area: String, h := Vector3.INF) -> Dictionary:
	var A: Dictionary = all[area]
	if not A.made: _make(area)
	var r: Dictionary = A.row.get("rare", {})
	if r.is_empty() or not A.rare.is_empty(): return A.rare
	var L: Array = A.places.filter(func(q: Dictionary) -> bool: return h == Vector3.INF or Vector2(q.x - h.x, q.z - h.z).length() > 40.0)
	if L.is_empty(): return {}
	var at: Dictionary = L[randi() % L.size()]
	A.rare = {"area": area, "id": r.id, "level": int(r.level), "rank": "rare", "x": at.x + 3.0, "z": at.z + 3.0, "roam": 16.0, "back": 0.0, "mob": null, "new": true, "pack": [], "yaw": 0.0, "name": r.name, "rare": true, "until": Mobs.clock + RARE_STAYS}
	A.places.append(A.rare)
	return A.rare

# ---------------------------------------------------------------- the lairs

static func _lairs(h: Vector3) -> void:
	for id: String in lairs:
		var L: Dictionary = lairs[id]
		var d := Vector2(L.at.x - h.x, L.at.z - h.z).length()
		var b := L.boss as Mob
		if b:
			if not b in Mobs.list: L.boss = null
			elif d > Mobs.FAR + 25.0 and not b.dead:
				Mobs.remove(b)
				L.boss = null
			continue
		if d > SHOWS or Mobs.clock < L.back or not Mobs.known(id): continue
		if _fresh <= 0.0 and d < 45.0: continue
		stand_boss(id, L.at)

static func stand_boss(id: String, at: Vector3, level := 0) -> Unit:
	var there := Mobs.boss(id)
	if there and not there.dead: Mobs.remove(there as Mob)
	var L: Dictionary = lairs.get(id, {"row": {}, "r": 26.0, "yaw": 0.0, "back": 0.0})
	if not L.get("laid", false) and L.row and Vector2(at.x - L.row.x, at.z - L.row.z).length() < 1.0: _lay(id, L)
	if L.get("laid", false) and Vector2(at.x - L.row.x, at.z - L.row.z).length() < 1.0: at = L.at
	var f := "res://src/mobs/bosses/%s.gd" % id
	var b: Boss = (load(f) as GDScript).new() if ResourceLoader.exists(f) else Boss.new()
	b.come(id, at, level if level > 0 else int(L.row.get("level", 0)), {"at": Vector3(at.x, World.height(at.x, at.z), at.z), "r": L.r, "yaw": L.yaw})
	L.boss = b
	Mobs.add(b)
	b.arena()
	return b

## Where exactly the arena lies: Ross has levelled one near the place the design names.
static func _lay(id: String, L: Dictionary) -> void:
	if not _read: _land()
	L.laid = true
	for q: Dictionary in _spots:
		if str(q.get("kind", "")) != "lair" or not str(q.get("id", "")) in [str(L.row.id), id]: continue
		L.at = Vector3(q.x, 0, q.z)
		L.yaw = float(q.get("yaw", 0.0))
		if q.has("r"): L.r = clampf(float(q.r), 18.0, 32.0)
		return

static func boss_fell(id: String) -> void: if lairs.has(id): lairs[id].back = Mobs.clock + BOSS_BACK
