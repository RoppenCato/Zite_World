class_name Camps
extends RefCounted
## Who stands where: the areas of data/zones.json filled by data/spawns.json (how many, which groups) with places from world/land/spots.json where Ross has found level ones; levels rise toward the far side of an area.
## Whoever falls is back after 60 to 100 s, never within 25 m of him and never before his eyes; now and then one is an elite; the rare one of an area comes by chance. Bosses stand in their lairs, back after ten minutes.
## Nobody is there (no figure, no thought) beyond Mobs.FAR. Owner: Curt.
## Between the areas, beside the roads, a single beast here and a pair there ("wayside" in spawns.json), so that a way is not empty; they keep off it far enough not to notice who walks on it.
##   Camps.lair("skarn") -> {"at", "r", "yaw"}      Camps.places(area) -> its places      Camps.here(area, at)  the area's people set out round another place (tests)

const SHOWS := 150.0         ## so near he must be for them to stand there
const NOT_NEAR := 25.0
const BACK := [60.0, 100.0]
const BOSS_BACK := 600.0
const ELITE := 0.045
const RARE_EACH := [240.0, 540.0]      ## the dice are thrown for the rare one every so many seconds that he is about,
const RARE := 0.4                      ## and it comes so often
const RARE_STAYS := 900.0
const MET := 28.0            ## whoever stands so near the road is met,
const ALONE := 62.0          ## and nobody goes further than some such stretch through an area without meeting anyone (Ross's find B11)

static var all := {}         ## area id: {"row", "places": [], "made"}
static var lairs := {}       ## boss id: {"row", "at", "r", "yaw", "back", "boss"}
static var on := true        ## false: nobody comes by himself (tests)
static var _t := 0.0
static var _was := Vector3.INF
static var _fresh := 0.0
static var _spots: Array = []
static var _found := {}         ## area -> those of them that lie in it
static var _roads: Array = []
static var _boxes: Array[Rect2] = []      ## round each road, 260 m wider
static var _read := false

static func start() -> void:
	all.clear()
	lairs.clear()
	_next = []
	_was = Vector3.INF
	_fresh = 1.0
	_read = false
	_voices = {}
	_asked = []
	_under_way = []
	on = not Main.args.has("nomobs")
	for a: Dictionary in Zones.areas():
		if a.has("boss"): lairs[a.boss] = {"row": a, "at": Vector3(a.x, 0, a.z), "r": minf(30.0, float(a.r) * 0.75), "yaw": 0.0, "back": 0.0, "boss": null, "laid": false}
		elif not a.get("mobs", []).is_empty(): all[a.id] = {"row": a, "places": [], "made": false, "rare": {}, "rare_t": randf_range(20.0, 200.0), "at": Vector3(a.x, 0, a.z)}

static func clear() -> void:
	_next = []
	for k: String in all:
		for p: Dictionary in all[k].places:
			p.mob = null
			p.erase("due")
	for k: String in lairs: lairs[k].boss = null
	_fresh = 1.0

# ---------------------------------------------------------------- the ground they stand on

static func _land() -> void:
	_read = true
	_spots = []
	_roads = []
	_boxes = []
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
			if line.size() < 2: continue
			_roads.append(line)
			var box := Rect2(line[0], Vector2.ZERO)
			for p in line: box = box.expand(p)
			_boxes.append(box.grow(260.0))
	_waysides()
	# which of the land's spots lie in which area, once for all
	_found = {}
	var good_ones: Array = _spots.filter(func(q: Dictionary) -> bool: return str(q.get("kind", "")) in ["camp", "mob", "level"])
	for id: String in all:
		if all[id].has("line"): continue
		var a: Dictionary = all[id].row
		var L: Array = []
		for q: Dictionary in good_ones: if Vector2(float(q.x) - a.x, float(q.z) - a.z).length() < float(a.r): L.append(q)
		_found[id] = L

## A piece of road of some 170 m outside hubs, areas and lairs is an area of its own, with whoever lives nearest of those named for its zone.
const PIECE := 170.0
static func _waysides() -> void:
	var of: Dictionary = Data.table("spawns").get("wayside", {})
	for i in _roads.size():
		var line: PackedVector2Array = _roads[i]
		var piece := PackedVector2Array()
		var long := 0.0
		var was := line[0]
		for k in line.size():
			var p := line[k]
			if k > 0 and k < line.size() - 1 and p.distance_to(was) < 16.0: continue      # not every point: they lie close
			was = p
			if not piece.is_empty(): long += p.distance_to(piece[-1])
			var empty_ := _empty(p)
			if empty_: piece.append(p)
			if long > PIECE or not empty_ or k == line.size() - 1:
				if long > 40.0 and piece.size() > 1: _wayside("way_%d_%d" % [i, k], piece, of)
				piece = PackedVector2Array([p]) if empty_ else PackedVector2Array()
				long = 0.0
	var S := Data.table("spawns")
	for id: String in S: if S[id] is Dictionary and S[id].has("quarrel"): _two(id, S[id])

## Two by the wayside who quarrel ("quarrel" in spawns.json: [[kind, level], [kind, level]], x, z): each a place of its own, so neither calls the other to help; what they do is in Minds._quarrels. (Ross, for the road to Millbrook)
static func _two(id: String, q: Dictionary) -> void:
	var L: Array = []
	var both := {"two": L, "turn": 0, "at": -9.0, "next": 0.0}
	for i in 2: L.append({"area": id, "id": q.quarrel[i][0], "level": int(q.quarrel[i][1]), "rank": "", "x": float(q.x) + 1.8 * (i * 2 - 1), "z": float(q.z), "roam": 2.0, "back": 0.0, "mob": null, "new": true, "pack": [], "yaw": PI / 2.0 * (1 - i * 2),
		"nr": i, "mid": Vector3(q.x, 0, q.z), "rival": both})
	all[id] = {"row": {"id": id, "x": float(q.x), "z": float(q.z), "r": 5.0, "mobs": q.quarrel.map(func(k: Array) -> Dictionary: return {"id": k[0], "levels": [k[1], k[1]]})}, "line": PackedVector2Array(), "places": L, "made": true, "rare": {}, "rare_t": 1e9, "at": Vector3(q.x, 0, q.z)}

static func _empty(p: Vector2) -> bool:
	for q: Dictionary in Zones.hubs(): if Vector2(q.x, q.z).distance_to(p) < float(q.r) + 40.0: return false
	for a: Dictionary in Zones.areas(): if Vector2(a.x, a.z).distance_to(p) < float(a.r) + 12.0: return false
	return true

static func _wayside(id: String, line: PackedVector2Array, of: Dictionary) -> void:
	var c := line[line.size() / 2]
	var zone := Zones.at(c.x, c.y)
	var who := {}
	var least := 1e9
	for a: Dictionary in Zones.areas():
		if a.zone != zone or a.has("boss"): continue
		var d := Vector2(a.x, a.z).distance_to(c)
		if d >= least: continue
		for q: Dictionary in a.mobs:
			if not q.id in of.get(zone, []): continue
			who = q
			least = d
			break
	if who.is_empty(): return
	var r := 0.0
	for p in line: r = maxf(r, p.distance_to(c))
	all[id] = {"row": {"id": id, "x": c.x, "z": c.y, "r": r + 20.0, "mobs": [who]}, "line": line, "places": [], "made": false, "rare": {}, "rare_t": 1e9, "at": Vector3(c.x, 0, c.y)}

## Every 45 to 75 m somebody, on this side of the road or on that, 15 to 24 m from it.
static func _beside(id: String, bit_by_bit: bool) -> void:
	var A: Dictionary = all[id]
	A.making = true
	var turn: int = int(A.get("turn", 0)) + 1
	A.turn = turn
	var line: PackedVector2Array = A.line
	var who: Dictionary = A.row.mobs[0]
	var K := Mobs.kind(who.id)
	var dice := RandomNumberGenerator.new()
	dice.seed = hash(id)
	var L: Array = []
	var next := dice.randf_range(10.0, 45.0)
	var went := 0.0
	for i in line.size() - 1:
		var u := (line[i + 1] - line[i])
		went += u.length()
		if went < next or u.length() < 0.1: continue
		next = went + dice.randf_range(45.0, 75.0)
		var side := (1.0 if dice.randf() < 0.5 else -1.0)
		for try_ in 4:
			var at := line[i + 1] + u.normalized().orthogonal() * side * dice.randf_range(15.0, 24.0)
			side = -side
			while bit_by_bit and _slice > SLICE:
				await Mobs.it.get_tree().process_frame
				if Mobs.it == null or A.turn != turn or A.made: return
			var t0 := Time.get_ticks_usec()
			var fine := good(at.x, at.y, K.swims or float(K.hover) > 0.0) and road(at.x, at.y) >= 14.0
			if bit_by_bit: _slice += Time.get_ticks_usec() - t0
			if not fine:
				if try_ == 3: next = went + 7.0      # nobody can stand here: a little further on, and not a whole stretch left empty
				continue
			var pack: Array = []
			for k in (2 if dice.randf() < 0.25 else 1):
				var p := at + Vector2.from_angle(dice.randf() * TAU) * 2.4 * k
				var q := {"area": id, "id": who.id, "level": int(who.levels[0]), "rank": "", "x": p.x, "z": p.y, "roam": 4.0, "back": 0.0, "mob": null, "new": true, "pack": pack, "yaw": dice.randf() * TAU}
				pack.append(q)
				L.append(q)
			break
	A.places = L
	A.made = true
	A.making = false

static func road(x: float, z: float) -> float:
	var p := Vector2(x, z)
	var least := 1e9
	for k in _roads.size():
		if not _boxes[k].has_point(p): continue
		var l: PackedVector2Array = _roads[k]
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

## The places of an area, always the same ones. bit_by_bit: over several frames.
static func _make(id: String, bit_by_bit := false) -> void:
	if not _read: _land()
	var A: Dictionary = all[id]
	if A.has("line"):
		await _beside(id, bit_by_bit)
		return
	A.making = true
	var turn: int = int(A.get("turn", 0)) + 1      # who begins later has the word
	A.turn = turn
	var L: Array = []
	var a: Dictionary = A.row
	var c: Vector3 = A.at
	var S: Dictionary = Data.table("spawns").get(id, {})
	var dice := RandomNumberGenerator.new()
	dice.seed = hash(id)
	var groups: Array = S.get("groups", [])
	if groups.is_empty(): for q: Dictionary in a.mobs: groups.append({"of": Array([], TYPE_STRING, "", null) + [q.id], "w": 1.0})
	var plain: Array = groups.filter(func(g: Dictionary) -> bool: return not g.has("off") and not g.get("open", false))
	if plain.is_empty(): plain = groups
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
	var found: Array = _found.get(id, [])
	var made := 0
	var tries := 0
	var centres: Array[Vector2] = []
	var since := 0
	var many := ceili(n / 1.7)
	var apart := float(S.get("apart", 16.0 if int(a.mobs[0].levels[0]) < 8 else 13.0))      # from one group to the next: those who shoot need more, or nobody gets one alone
	while made < n and tries < many * 7:
		if bit_by_bit:
			var t0 := Time.get_ticks_usec()
			while _slice > SLICE:
				await Mobs.it.get_tree().process_frame
				if Mobs.it == null or A.turn != turn or A.made: return
				t0 = Time.get_ticks_usec()
			since = t0
		var g := _pick(groups, dice)
		var i := tries
		tries += 1
		var at := Vector2(c.x, c.z) + Vector2.from_angle(i * 2.39996 + dice.randf() * 0.5) * float(a.r) * 0.96 * sqrt(fmod(i + 0.6, many) / many)
		if i < found.size() and A.at == Vector3(a.x, 0, a.z): at = Vector2(found[i].x, found[i].z)
		var close := false
		for q in centres: if q.distance_to(at) < apart: close = true
		var wet: bool = Mobs.kind(g.of[0]).swims or float(Mobs.kind(g.of[0]).hover) > 0.0
		var fine := not close and good(at.x, at.y, wet)
		if fine and (g.has("off") and road(at.x, at.y) < float(g.off) or g.get("open", false) and not _open(at)): g = _pick(plain, dice)      # not here in that company
		if bit_by_bit: _slice += Time.get_ticks_usec() - since
		if not fine: continue
		centres.append(at)
		var far := clampf((at - Vector2(c.x, c.z)).dot(from) / float(a.r) * 0.5 + 0.5, 0.0, 1.0)
		var pack: Array = []
		if far < 0.5 and int(a.mobs[0].levels[0]) < 8 and g.of.size() > 1: g = {"of": [g.of[tries % g.of.size()]]}      # a beginner meets them one by one first; in company they stand on the far side
		var elite: bool = dice.randf() < float(S.get("elite", ELITE)) and int(a.mobs[0].levels[1]) >= 5 and far > 0.4 and g.of.size() == 1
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
			L.append(q)
			made += 1
	if A.at == Vector3(a.x, 0, a.z) and int(a.mobs[0].levels[0]) >= 8:      # a beginner's roads stay as they are
		for line: PackedVector2Array in _through(A):
			var gap := MET * 0.8      # as he comes in
			var tried := 0.0
			for i in range(1, line.size()):
				var p := line[i]
				if p.distance_to(Vector2(a.x, a.z)) > float(a.r):
					gap = MET * 0.8
					continue
				gap += p.distance_to(line[i - 1])
				if L.any(func(q: Dictionary) -> bool: return Vector2(q.x - p.x, q.z - p.y).length() < MET):
					gap = 0.0
					tried = 0.0
				if gap < ALONE or gap < tried + 6.0: continue
				while bit_by_bit and _slice > SLICE:
					await Mobs.it.get_tree().process_frame
					if Mobs.it == null or A.turn != turn or A.made: return
				var t0 := Time.get_ticks_usec()
				var g: Dictionary = _pick(groups, dice)
				var mob: String = g.of[dice.randi() % g.of.size()]
				var K := Mobs.kind(mob)
				var side := (p - line[i - 1]).normalized().orthogonal() * (1.0 if dice.randf() < 0.5 else -1.0)
				tried = gap
				for off: float in [14.0, -14.0, 19.0, -19.0, 24.0, -24.0]:
					var at := p + side * off
					if not good(at.x, at.y, K.swims or float(K.hover) > 0.0): continue
					var lv: Array = known.get(mob, a.mobs[0].levels)
					var far := clampf((at - Vector2(c.x, c.z)).dot(from) / float(a.r) * 0.5 + 0.5, 0.0, 1.0)
					var pack: Array = []
					var q := {"area": id, "id": mob, "level": clampi(roundi(lerpf(lv[0], lv[1], far)), lv[0], lv[1]), "rank": "", "x": at.x, "z": at.y, "roam": 4.0, "back": 0.0, "mob": null, "new": true, "pack": pack, "yaw": dice.randf() * TAU}
					pack.append(q)
					L.append(q)
					gap = 0.0
					tried = 0.0
					break
				if bit_by_bit: _slice += Time.get_ticks_usec() - t0
	for q: Dictionary in S.get("mouths", []): L = _mouth(A, L, q, apart)
	A.places = L
	A.made = true
	A.making = false

## A way in ("mouths" in spawns.json): within r of (x, z) stand at most so many groups, each a single one of `of` and `apart` from the next, of the levels given, the lowest first. The others who stood there go further in, one by one, off the road; for whom there is no room is not there. The rest of the area stays as it was.
static func _mouth(A: Dictionary, L: Array, q: Dictionary, apart: float) -> Array:
	var c := Vector2(q.x, q.z)
	var off := func(p: Dictionary) -> float: return Vector2(p.x, p.z).distance_to(c)
	var near: Array = L.filter(func(p: Dictionary) -> bool: return is_same(p.pack[0], p) and off.call(p) < float(q.r))
	near.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return off.call(a) < off.call(b))
	var kept: Array = []
	var gone: Array = []
	for p: Dictionary in near:
		var others: Array = p.pack.duplicate()
		if kept.size() < int(q.most) and not kept.any(func(k: Dictionary) -> bool: return Vector2(k.x - p.x, k.z - p.z).length() < float(q.apart)):
			var it: Dictionary = p
			for o: Dictionary in others: if o.id == q.of: it = o
			others.erase(it)
			if it.id != q.of: gone.append(it.id)
			it.merge({"id": q.of, "rank": "", "x": p.x, "z": p.z, "roam": float(Mobs.kind(q.of).roam), "pack": [it], "level": roundi(lerpf(q.levels[0], q.levels[1], kept.size() / maxf(1.0, int(q.most) - 1.0)))}, true)
			kept.append(it)
		for o: Dictionary in others:
			gone.append(o.id)
			L = L.filter(func(l: Dictionary) -> bool: return not is_same(l, o))
	var spots_: Array[Vector2] = []      # the far end first
	for i in 300: spots_.append(Vector2(A.row.x, A.row.z) + Vector2.from_angle(i * 2.39996) * float(A.row.r) * 0.96 * sqrt((i + 0.5) / 300.0))
	spots_.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.distance_to(c) > b.distance_to(c))
	for id: String in gone:
		var K := Mobs.kind(id)
		for at in spots_:
			if at.distance_to(c) < float(q.r) + 20.0: break
			if L.any(func(l: Dictionary) -> bool: return Vector2(l.x - at.x, l.z - at.y).length() < maxf(apart, 20.0) + 6.0): continue
			if road(at.x, at.y) < 20.0 or not good(at.x, at.y, K.swims or float(K.hover) > 0.0): continue
			var lv: Array = A.row.mobs.filter(func(m: Dictionary) -> bool: return m.id == id)[0].levels
			var pack: Array = []
			pack.append({"area": A.row.id, "id": id, "level": roundi(lerpf(lv[0], lv[1], minf(1.0, at.distance_to(c) / float(A.row.r) * 0.5))), "rank": "", "x": at.x, "z": at.y, "roam": float(K.roam), "back": 0.0, "mob": null, "new": true, "pack": pack, "yaw": at.x})
			L.append(pack[0])
			break
	return L

## The roads that lead through an area.
static func _through(A: Dictionary) -> Array:
	var box := Rect2(A.at.x - A.row.r, A.at.z - A.row.r, A.row.r * 2.0, A.row.r * 2.0)
	var out_ := []
	for k in _roads.size(): if _boxes[k].grow(-260.0).intersects(box): out_.append(_roads[k])
	return out_

## Whether whoever stands there is seen by one who comes, from 28 m and from nearly every side: no hill, no stone before them.
static func _open(at: Vector2) -> bool:
	var to := Vector3(at.x, World.height(at.x, at.y) + 0.6, at.y)
	var hid := 0
	for i in 8:
		var p := at + Vector2.from_angle(i * TAU / 8.0) * 28.0
		if World.clear(Vector3(p.x, World.height(p.x, p.y) + 1.6, p.y), to) < 0.95: hid += 1
		if hid > 1: return false
	return true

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
	for p: Dictionary in A.places:
		p.erase("due")
		if p.mob: Mobs.remove(p.mob)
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
	_slice = 0
	var t1 := Time.get_ticks_usec() if Mobs.weighs else 0
	if not (_asked.is_empty() and _under_way.is_empty()) and Snd.here(): _reads_voices()
	if not _next.is_empty(): _one_comes(h)
	if Mobs.weighs: t1 = Mobs.weigh("(one comes)", t1)
	if _t > 0.0 and _fresh < 0.9: return
	_t = 0.25
	if not _read: _land()
	var near := _next.size()      # who is on the way counts too
	for u in Mobs.list: if u is Mob and not u.dead and u.d < 120.0: near += 1
	for id: String in all:
		var A: Dictionary = all[id]
		var d := Vector2(A.at.x - h.x, A.at.z - h.z).length() - float(A.row.r)
		if d > Mobs.FAR + 20.0: continue
		if d < SHOWS + AHEAD and not A.has("ahead"):
			_ahead(A)
			if Mobs.weighs: t1 = Mobs.weigh("(ahead)", t1)
			if _fresh <= 0.0 or d >= SHOWS: _make(id, true)
		if d < SHOWS and not A.made and (_fresh > 0.0 or not A.get("making", false)): _make(id)
		if Mobs.weighs: t1 = Mobs.weigh("(make)", t1)
		if not A.made: continue
		if A.row.has("rare"): _rare(A, d, h)
		for p: Dictionary in A.places: near += _place(p, h, near)
		if Mobs.weighs: t1 = Mobs.weigh("(places)", t1)
	_lairs(h)
	if Mobs.weighs: Mobs.weigh("(lairs)", t1)

## So that nothing hitches: the figures of an area or a lair are read from the disk beside the game while he is still far off, its places are looked for a little in each frame, and only one creature is made in a frame.
const AHEAD := 110.0        ## so much farther than SHOWS
const SLICE := 700          ## microseconds a frame for looking for places
static var _slice := 0
static func _model(id: String) -> String:
	var k := Mobs.kind(id)
	return str(k.get("folder", "bosses/" if k.get("boss", false) else "mobs/")) + str(k.model if k.model != "" else id)
static func _ahead(A: Dictionary) -> void:
	A.ahead = true
	for q: Dictionary in A.row.mobs:
		Models.ahead(_model(q.id))
		_hears_ahead(q.id)
	if A.row.has("rare"):
		Models.ahead(_model(A.row.rare.id))
		_hears_ahead(A.row.rare.id)
static func _ahead_boss(id: String) -> void:
	Models.ahead(_model(id))
	_hears_ahead(id)
	for q: String in Mobs.kind(id).get("ahead", []):
		Models.ahead(q if "/" in q else _model(q))
		_hears_ahead(q)

## Their voices too: the first call of a kind cost 5 to 11 ms, being read from the disk in the middle of the game. A few files a frame are asked for, and laid where Snd looks first.
static var _voices := {}            ## kind -> its sound files, from the index
static var _asked: Array[String] = []
static var _under_way: Array[String] = []
static func _hears_ahead(id: String) -> void:
	if not Snd.here(): return
	if _voices.is_empty():
		var kinds := Data.table("minds")
		for n: String in Snd.it.index.sounds:
			var e: Dictionary = Snd.it.index.sounds[n]
			if e.has("loop"): continue
			var k := n
			while "_" in k and not kinds.has(k): k = k.substr(0, k.rfind("_"))
			if not kinds.has(k): continue
			if not _voices.has(k): _voices[k] = []
			_voices[k].append_array(e.f)
	_asked.append_array(_voices.get(id, []))
	_voices[id] = []
static func _reads_voices() -> void:
	for i in mini(3, _asked.size()):
		var f: String = _asked.pop_back()
		if not Snd.it.streams.has(f) and ResourceLoader.exists(Snd.DIR + f) and ResourceLoader.load_threaded_request(Snd.DIR + f) == OK: _under_way.append(f)
	for i in range(_under_way.size() - 1, maxi(-1, _under_way.size() - 7), -1):
		var f := _under_way[i]
		if ResourceLoader.load_threaded_get_status(Snd.DIR + f) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: continue
		_under_way.remove_at(i)
		var s := ResourceLoader.load_threaded_get(Snd.DIR + f) as AudioStream
		if s and not Snd.it.streams.has(f): Snd.it.streams[f] = s

static var _next: Array = []        ## places at which somebody is to stand, as soon as it is its turn
static func _one_comes(h: Vector3) -> void:
	var i := 0
	while i < _next.size():
		var p: Dictionary = _next[i]
		if p.mob or not p.has("due") or not _may(p, h):
			p.erase("due")
			_next.remove_at(i)
			continue
		if not Models.ready(_model(p.id)):
			i += 1
			continue
		p.erase("due")
		_next.remove_at(i)
		_stand(p)
		return

## A place: somebody comes to stand there, or goes. Gives 1 when somebody came.
static func _place(p: Dictionary, h: Vector3, near: int) -> int:
	var d := Vector2(p.x - h.x, p.z - h.z).length()
	var m := p.mob as Mob
	if m:
		if m.gone >= 1.0 or not m in Mobs.list or m.dead and Mobs.clock >= p.back: p.mob = null      # a body with something on it lies longer than the next one takes to come
		elif not m.dead and m.d > Mobs.FAR and m.st in ["calm", "wait"]:
			Mobs.remove(m)
			p.mob = null
			p.new = true
		return 0
	if near >= Mobs.AWAKE and d > 40.0 or near >= Mobs.AWAKE + 8 or p.has("due") or not _may(p, h): return 0
	if _fresh > 0.0 and d < 60.0: _stand(p)      # he is set down among them
	else:
		p.due = true
		_next.append(p)
	return 1

static func _may(p: Dictionary, h: Vector3) -> bool:
	var d := Vector2(p.x - h.x, p.z - h.z).length()
	if d > SHOWS or Mobs.clock < p.back: return false
	if _fresh > 0.0: return d > 9.0
	return d > NOT_NEAR and not (d < 125.0 and (not p.new or d < 90.0) and seen(Vector3(p.x, World.height(p.x, p.z), p.z)))

static func _stand(p: Dictionary) -> void:
	var m := Mob.new(p.id, Vector3(p.x, 0, p.z), p.level, p.rank)
	m.roam = p.roam
	m.yaw = p.yaw
	m.face = p.yaw
	m.home_yaw = p.yaw
	m.spot_ = p
	m.one = Data.table("spawns").get(p.get("area", ""), {}).get("one", false)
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

## Ground of its own for a rare one near such a place: OWN metres from everybody else, so that a fight with one of the others, or a fire that leaps, does not draw it in. He finds it, not it him.
const OWN := 16.0
static func _apart(A: Dictionary, at: Dictionary, wet: bool) -> Vector2:
	var c := Vector2(at.x, at.z)
	var turn := randf() * TAU
	for far: float in [17.0, 21.0, 26.0, 32.0]:
		for i in 12:
			var p := c + Vector2.from_angle(turn + i * TAU / 12.0) * far
			if p.distance_to(Vector2(A.at.x, A.at.z)) > float(A.row.r) or not good(p.x, p.y, wet): continue
			if not A.places.any(func(q: Dictionary) -> bool: return Vector2(q.x - p.x, q.z - p.y).length() < OWN): return p
	return c + Vector2(3.0, 3.0)

## The rare one: the dice now and then while he is about; it stands in the place of nobody, among the camps of an area.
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
	var lone: Array = L.filter(func(q: Dictionary) -> bool: return q.pack.size() < 2)      # not in the midst of a pack: he would have them all
	if not lone.is_empty(): L = lone
	var at: Dictionary = L[randi() % L.size()]
	var p := _apart(A, at, float(Mobs.kind(r.id).hover) > 0.0 or bool(Mobs.kind(r.id).swims))
	A.rare = {"area": area, "id": r.id, "level": int(r.level), "rank": "rare", "x": p.x, "z": p.y, "roam": 6.0, "back": 0.0, "mob": null, "new": true, "pack": [], "yaw": 0.0, "name": r.name, "rare": true, "until": Mobs.clock + RARE_STAYS}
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
		if d > SHOWS + AHEAD or not Mobs.known(id): continue
		if not L.has("ahead"):
			L.ahead = true
			_ahead_boss(id)
		if d > SHOWS or Mobs.clock < L.back or _fresh <= 0.0 and (d < 45.0 or not Models.ready(_model(id))): continue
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
