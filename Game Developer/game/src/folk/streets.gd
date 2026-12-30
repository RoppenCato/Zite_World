class_name Streets
## The ways of a town, for those who have somewhere to go. Owner: Dale.
## Nothing is written by hand: when he comes near, the town is looked at beside the game (a thread of its own): what is solid (Solid), what is water, what grows, how high each step is.
## From there it is known where one can walk; what the town has to go to (stalls, wells, benches, fires, boards, doors, whoever stands there: KINDS, by the names of what world/places/<hub>.json laid out);
## for each passer-by (data/passers.json) his round of two to four of these, and the way from each to the next. Whoever lays out a town anew has nothing to do here.

const CELL := 0.8
const GIRTH := 0.42              ## so far from a wall he keeps
const UP := 0.6                  ## so high a step is taken
const HALF := 52.0               ## metres from the middle that are looked at

## what is in a name: [kind, how far from it one stands, the places round it (0: before it), how high it must be to turn to it]
const KINDS := {
	"stall_": ["stall", 0.55, 0], "bazaar": ["stall", 0.5, 0], "market_hall": ["stall", 0.7, 0],
	"well": ["well", 0.6, 6], "fountain": ["well", 0.6, 8], "bench": ["bench", 0.0, 0], "cushions": ["cushions", 0.0, 0],
	"brazier": ["warm", 0.55, 6], "campfire": ["warm", 0.7, 6], "fireplace": ["warm", 0.7, 8], "forge": ["warm", 0.7, 0],
	"quest_board": ["board", 0.75, 0], "signpost": ["board", 1.0, 5],
	"statue": ["gaze", 1.2, 6], "totem": ["gaze", 1.3, 6], "shard": ["gaze", 1.0, 6], "great_bell": ["gaze", 1.4, 0], "zite_anchor": ["gaze", 1.6, 8], "shrine": ["gaze", 1.2, 0], "orrery": ["gaze", 1.2, 6], "lizard": ["gaze", 1.2, 6],
	"flowerbed": ["tend", 0.45, 6], "flowerbox": ["tend", 0.45, 6], "flower_urn": ["tend", 0.5, 6], "pots": ["tend", 0.45, 6], "rosebush": ["tend", 0.45, 6],
	"net_rack": ["work", 0.5, 0], "fur_rack": ["work", 0.5, 0], "herb_rack": ["work", 0.5, 0], "fish_rack": ["work", 0.5, 0], "laundry": ["work", 0.5, 0],
	"house": ["door", 0.6, 0], "inn": ["door", 0.6, 0], "cottage": ["door", 0.6, 0], "tent": ["door", 0.6, 0], "witch_hut": ["door", 0.6, 0], "hall": ["door", 0.6, 0], "temple": ["door", 0.6, 0], "tower": ["door", 0.6, 0], "barn": ["door", 0.6, 0]}
const SOFT := ["flowerbed", "rosebush", "bush", "papyrus", "cattail", "reeds", "hedge", "topiary", "campfire", "pots", "glowfern", "moonflower", "nightrose", "cushions", "sunflower", "basket", "pot_", "driftwood", "shell", "root_", "rug", "lily"]      ## has no wall and is not trodden on all the same

class Town:
	var id := ""
	var hub := ""
	var mid := Vector3.ZERO
	var x0 := 0.0
	var z0 := 0.0
	var n := 0
	var cells := {}                    ## Solid's squares as they were when it was begun
	var things: Array = []             ## as Chuck laid them: {"m", "x", "z", "yaw", "s"}
	var folk: Array = []               ## who stands there: [id, at, yaw]
	var full: Array[Vector3] = []      ## where somebody stands or sits: nobody walks through him
	var seeds: Array[Vector3] = []
	var walkers: Array = []            ## [{"id", "goes", "home"}]
	var y := PackedFloat32Array()      ## how high one stands in each cell; -INF: not there
	var dear := PackedFloat32Array()   ## what a step costs: off the paved ways more
	var places: Array[Dictionary] = []      ## [{"kind", "at" where he stands or sits, "foot" where he comes to, "yaw", "who", "taken"}]
	var rounds := {}                   ## a passer's id: {"at": [places by turns], "door": a place or -1}
	var ways := {}                     ## Vector2i(a, b): PackedVector3Array
	var job := -1
	var ready := false
	var lives := false                 ## he is near: they are about
	var ms := 0

static var towns := {}
const OPENS := 320.0             ## metres from its middle: then it is looked at
const BEGINS := 210.0            ## then they begin their day

static func start() -> void:
	for t: Town in towns.values(): if t.job >= 0: WorkerThreadPool.wait_for_task_completion(t.job)
	towns = {}

## A town is looked at, once. A name of passers.json: a hub, or a part of one ("aurenhal_market").
static func open(id: String) -> Town:
	if towns.has(id): return towns[id]
	var row: Dictionary = Data.table("passers").towns[id]
	var t := Town.new()
	towns[id] = t
	t.id = id
	t.hub = row.get("hub", id)
	var h := Zones.one(t.hub)
	t.mid = Vector3(float(row.get("x", h.x)), 0, float(row.get("z", h.z)))
	var half := float(row.get("half", HALF))
	t.x0 = t.mid.x - half
	t.z0 = t.mid.z - half
	t.n = ceili(half * 2.0 / CELL)
	for i in range(floori(t.x0 / Solid.CELL) - 1, floori((t.x0 + half * 2.0) / Solid.CELL) + 2):
		for j in range(floori(t.z0 / Solid.CELL) - 1, floori((t.z0 + half * 2.0) / Solid.CELL) + 2):
			var k := i * 65536 + j
			if Solid.cells.has(k): t.cells[k] = Solid.cells[k].duplicate()
	Models.ahead("props/basket_a")
	for p: Person in Folk.people.values():
		if p.row.hub == t.hub and not p is Passer and str(p.row.get("way", "")) in ["stand", "work", "guard", "sit", ""]: t.full.append(p.home)
		if p.row.hub == t.hub and not p is Passer and str(p.row.get("way", "")) in ["stand", "work", "guard", ""] and absf(p.home.x - t.mid.x) < half - 3.0 and absf(p.home.z - t.mid.z) < half - 3.0: t.folk.append([p.id, p._ground(p.home), p.home_yaw])
		if p is Passer and p.row.town == id: t.walkers.append({"id": p.id, "goes": p.row.goes, "mate": p.row.get("mate", "")})
	var s := Stones.spot(t.hub)
	if absf(s.x - t.mid.x) < half - 6.0 and absf(s.z - t.mid.z) < half - 6.0:
		t.folk.append(["", s, 0.0])
		for i in 8: t.seeds.append(s + Vector3(sin(i * TAU / 8.0), 0, cos(i * TAU / 8.0)) * 3.6)
	for f: Array in t.folk: if f[0]: t.seeds.append(f[1] + Vector3(sin(f[2]), 0, cos(f[2])) * 1.2)
	t.job = WorkerThreadPool.add_task(_look.bind(t), false, "the ways of " + id)
	return t

## A passer's row as the rest of the game knows people.
static func row(r: Dictionary) -> Dictionary:
	var q: Dictionary = Data.table("passers").towns[r.town]
	var h := Zones.one(r.hub)
	return {"x": float(q.get("x", h.x)), "z": float(q.get("z", h.z)), "words": "", "does": [], "spot": "", "way": "errand"}.merged(r)

static func expect(hub: String) -> void:
	for id: String in Data.table("passers").towns: if Data.table("passers").towns[id].get("hub", id) == hub: open(id)

## at: the hero's feet. Asked now and then, not every frame.
static func tick(at: Vector3) -> void:
	for id: String in Data.table("passers").towns:
		if towns.has(id): continue
		var q: Dictionary = Data.table("passers").towns[id]
		var h := Zones.one(q.get("hub", id))
		if Vector2(float(q.get("x", h.x)) - at.x, float(q.get("z", h.z)) - at.z).length() < OPENS: open(id)
	for t: Town in towns.values():
		if t.job >= 0 and WorkerThreadPool.is_task_completed(t.job):
			WorkerThreadPool.wait_for_task_completion(t.job)
			t.job = -1
			t.ready = true
		if not t.ready: continue
		var off := Vector2(t.mid.x - at.x, t.mid.z - at.z).length()
		if not t.lives and off < BEGINS:
			t.lives = true
			for w: Dictionary in t.walkers: (Folk.people[w.id] as Passer).begin(t)
		elif t.lives and off > BEGINS + 50.0:
			t.lives = false
			for w: Dictionary in t.walkers: (Folk.people[w.id] as Passer).end()

# ---- beside the game: from here on nothing of it is touched, only read ----

static func _look(t: Town) -> void:
	var t0 := Time.get_ticks_msec()
	var f := "res://world/places/%s.json" % t.hub
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else null
	var half := t.n * CELL * 0.5
	if d is Dictionary: for q: Dictionary in d.things: if absf(float(q.x) - t.mid.x) < half + 8.0 and absf(float(q.z) - t.mid.z) < half + 8.0: t.things.append(q)
	_raise(t)
	_flood(t)
	_places(t)
	_ways(t)
	t.cells = {}
	t.things = []
	t.dear = PackedFloat32Array()
	t.ms = Time.get_ticks_msec() - t0

## Nobody walks over crates, boats and benches, though his legs could: in this town of its own each such thing is as high as a man's belt.
static func _raise(t: Town) -> void:
	var higher := {}
	for l: Array in t.cells.values():
		for i in l.size():
			var o: Solid.One = l[i]
			if o.y1 - o.y0 > 1.0 or not (o.name.begins_with("props/") or "boat" in o.name or "bench" in o.name or "table" in o.name): continue
			if not higher.has(o):
				var c := Solid.One.new()
				for k: String in ["x", "z", "r", "hx", "hz", "c", "s", "y0", "box", "name"]: c.set(k, o.get(k))
				c.y1 = o.y0 + 1.3
				higher[o] = c
			l[i] = higher[o]

static func _at(t: Town, x: float, z: float) -> Array: return t.cells.get(floori(x / Solid.CELL) * 65536 + floori(z / Solid.CELL), [])

## Something stands within his girth of there. y: where his feet are.
static func _shut(t: Town, x: float, z: float, y: float, r := GIRTH) -> bool:
	for o: Solid.One in _at(t, x, z):
		if y < o.y0 - 1.9 or y > o.y1 - Solid.STEP: continue
		var dx := x - o.x
		var dz := z - o.z
		if o.box:
			var u := maxf(0.0, absf(dx * o.c - dz * o.s) - o.hx)
			var v := maxf(0.0, absf(dx * o.s + dz * o.c) - o.hz)
			if u * u + v * v < r * r: return true
		elif dx * dx + dz * dz < (o.r + r) * (o.r + r): return true
	return false

static func _floor(t: Town, x: float, z: float, y: float) -> float:
	var m := Land.height(x, z)
	for o: Solid.One in _at(t, x, z):
		var top := Solid._top(o, x, z)
		if top > m and y + UP > top: m = top
	return m

## Up or down to there as feet go, a hand's breadth at a time: how high he is then; -INF if a step is too high (a stair is climbed, a boat is not).
static func _step(t: Town, a: Vector3, x: float, z: float) -> float:
	var y := a.y
	for i in range(1, 5):
		var px := lerpf(a.x, x, i / 4.0)
		var pz := lerpf(a.z, z, i / 4.0)
		var m := Land.height(px, pz)
		for o: Solid.One in _at(t, px, pz):
			var top := Solid._top(o, px, pz)
			if top > m and y + Solid.STEP > top: m = top
		if _shut(t, px, pz, m, 0.2): return -INF
		y = m
	return y

static func _x(t: Town, k: int) -> float: return t.x0 + (k % t.n + 0.5) * CELL
static func _z(t: Town, k: int) -> float: return t.z0 + (k / t.n + 0.5) * CELL
static func _cell(t: Town, x: float, z: float) -> int:
	var i := floori((x - t.x0) / CELL)
	var j := floori((z - t.z0) / CELL)
	return j * t.n + i if i >= 0 and j >= 0 and i < t.n and j < t.n else -1

## From where people stand, step by step, over all that can be walked on.
static func _flood(t: Town) -> void:
	t.y.resize(t.n * t.n)
	t.y.fill(-INF)
	t.dear.resize(t.n * t.n)
	var bad := PackedByteArray()
	bad.resize(t.n * t.n)
	for q: Dictionary in t.things:
		var m := str(q.m)
		if not SOFT.any(func(w: String) -> bool: return w in m): continue
		var b: Array = Places.kit.get(m, {}).get("box", [[-0.5, 0, -0.5], [0.5, 0, 0.5]])
		_spoil(t, bad, float(q.x), float(q.z), maxf(0.35, minf(float(b[1][0]) - float(b[0][0]), float(b[1][2]) - float(b[0][2])) * 0.42 * float(q.get("s", 1.0))))
	for p in t.full: _spoil(t, bad, p.x, p.z, 0.35)
	for k in Plants.kinds:
		if k.tall < 0.45 or k.tall > 3.6: continue
		for i in range(floori((t.x0 - Land.x0) / 64.0), floori((t.x0 + t.n * CELL - Land.x0) / 64.0) + 1):
			for j in range(floori((t.z0 - Land.x0) / 64.0), floori((t.z0 + t.n * CELL - Land.x0) / 64.0) + 1):
				var o: PackedFloat32Array = k.first.get("%d_%d" % [i, j], PackedFloat32Array())
				for u in range(0, o.size() - 15, 16): if o[u + 15] > 0.0: _spoil(t, bad, o[u + 3], o[u + 11], k.wide * o[u + 15] * 0.7)
	var todo: Array[int] = []
	for s in t.seeds:
		var k := _cell(t, s.x, s.z)
		if k < 0 or t.y[k] > -INF or bad[k]: continue
		var y := _floor(t, _x(t, k), _z(t, k), s.y)
		if absf(y - s.y) > UP or _shut(t, _x(t, k), _z(t, k), y): continue
		t.y[k] = y
		todo.append(k)
	var next := 0
	while next < todo.size():
		var k := todo[next]
		next += 1
		var i := k % t.n
		for q: int in [-1, 1, -t.n, t.n]:
			var o := k + q
			if o < 0 or o >= t.y.size() or q == -1 and i == 0 or q == 1 and i == t.n - 1 or t.y[o] > -INF or bad[o]: continue
			var x := _x(t, o)
			var z := _z(t, o)
			var y := _floor(t, x, z, t.y[k])
			if absf(y - t.y[k]) > 0.25: y = _step(t, Vector3(_x(t, k), t.y[k], _z(t, k)), x, z)
			if absf(y - t.y[k]) > UP or Land.water(x, z) > y + 0.1 or _shut(t, x, z, y): continue
			t.y[o] = y
			t.dear[o] = 1.0 if y > Land.height(x, z) + 0.06 or Land.ground(x, z) in ["cobble", "gravel"] else 1.9
			todo.append(o)

static func _spoil(t: Town, bad: PackedByteArray, x: float, z: float, r: float) -> void:
	for i in range(floori((x - r - t.x0) / CELL), floori((x + r - t.x0) / CELL) + 1):
		for j in range(floori((z - r - t.z0) / CELL), floori((z + r - t.z0) / CELL) + 1):
			if i >= 0 and j >= 0 and i < t.n and j < t.n: bad[j * t.n + i] = 1

## The nearest cell one can stand in, or -1.
static func _by(t: Town, x: float, z: float, y: float, far := 1.1, high := 1.2) -> int:
	var best := -1
	var least := far
	var r := ceili(far / CELL)
	var c := _cell(t, x, z)
	if c < 0: return -1
	for i in range(-r, r + 1): for j in range(-r, r + 1):
		var a := c % t.n + i
		var b := c / t.n + j
		if a < 0 or b < 0 or a >= t.n or b >= t.n: continue
		var k := b * t.n + a
		if t.y[k] == -INF or absf(t.y[k] - y) > high: continue
		var d := Vector2(_x(t, k) - x, _z(t, k) - z).length()
		if d < least:
			least = d
			best = k
	return best

static func _put(t: Town, kind: String, at: Vector3, yaw: float, more := {}) -> void:
	var before: Vector3 = more.get("front", Vector3.ZERO) * 0.85      # a bench is come to from before it, not over its back
	var k := _by(t, at.x + before.x, at.z + before.z, at.y, more.get("far", 1.0), more.get("high", 1.2))
	if k < 0: return
	var foot := Vector3(_x(t, k), t.y[k], _z(t, k))
	var stands := kind != "bench" and kind != "cushions"
	if stands:      # as near to the place itself as he fits
		if absf(_floor(t, at.x, at.z, t.y[k]) - t.y[k]) < UP and not _shut(t, at.x, at.z, t.y[k], 0.3): at.y = _floor(t, at.x, at.z, t.y[k])
		else: at = foot
	t.places.append({"kind": kind, "at": at, "foot": foot, "cell": k, "yaw": yaw, "taken": "", "used": 0}.merged(more))

static func _places(t: Town) -> void:
	var half := t.n * CELL * 0.5
	for q: Dictionary in t.things:
		var m := str(q.m).get_file()
		var what: Array = []
		for w: String in KINDS: if m.begins_with(w) or w.length() > 5 and w in m or w in ["house", "hall", "tent", "tower", "forge", "bench"] and w in m:
			what = KINDS[w]
			break
		if what.is_empty() or "wall" in m or "treehouse" in m or "lighthouse" in m and "light" == m: continue
		var x := float(q.x)
		var z := float(q.z)
		if absf(x - t.mid.x) > half - 3.0 or absf(z - t.mid.z) > half - 3.0: continue
		var s := float(q.get("s", 1.0))
		var yaw := float(q.get("yaw", 0.0))
		var y := float(q.Y) if q.has("Y") else Land.height(x, z) + float(q.get("y", 0.0))
		var kit: Dictionary = Places.kit.get(str(q.m), {})
		var b: Array = kit.get("box", [[-0.5, 0, -0.5], [0.5, 1, 0.5]])
		var out := Vector3(sin(yaw), 0, cos(yaw))
		var left := Vector3(cos(yaw), 0, -sin(yaw))
		var c := Vector3(x, y, z)
		match what[0]:
			"bench":
				for a: float in [-0.45, 0.45]: _put(t, "bench", c + left * a * s + out * 0.03, yaw, {"front": out, "far": 1.1})
			"cushions":      # the table is its middle: one sits on a cushion beside it and looks at the table
				for q_: Vector2 in [Vector2(-1.3, 0), Vector2(1.3, 0), Vector2(-0.65, 0.85), Vector2(0.65, 0.85)]:
					var o := left * q_.x + out * q_.y
					_put(t, "cushions", c + o * s, atan2(-o.x, -o.z), {"front": o.normalized(), "far": 2.0})
			"door":
				var wall := 0.0      # where its wall ends before its middle: the way in
				for o: Array in kit.get("solids", []): if o[0] == "b" and absf(float(o[1])) < 1.0 and float(o[7]) - float(o[6]) > 1.6: wall = maxf(wall, float(o[2]) + float(o[5]))
				var most := maxf(float(b[1][2]), wall) * s
				for go: float in [0.6, 1.4, 2.4, wall * s - most + 0.55]:      # before its steps, or else on its porch
					var was := t.places.size()
					_put(t, "door", c + out * (most + go), yaw + PI, {"in": out * -minf(2.6, most + go - wall * s + 0.5), "high": 3.6})
					if t.places.size() > was: break
			_:
				if int(what[2]) == 0:
					var wide := maxf(0.0, (float(b[1][0]) - float(b[0][0])) * 0.5 * s - 0.9)
					var steps: Array = [0.0] if wide < 0.4 else [-minf(wide, 0.75), minf(wide, 0.75)] if wide < 3.0 else [-wide * 0.7, 0.0, wide * 0.7]
					for a: float in steps: _put(t, what[0], c + left * a + out * ((1.0 if what[0] == "stall" and s <= 1.6 and "stall" in m else float(b[1][2])) * s + float(what[1])), yaw + PI)
				else:
					var r := 0.0
					for o: Array in kit.get("solids", []): r = maxf(r, Vector2(float(o[1]), float(o[2])).length() + (float(o[3]) if o[0] == "r" else maxf(float(o[4]), float(o[5]))))
					if r == 0.0: r = minf(float(b[1][0]) - float(b[0][0]), float(b[1][2]) - float(b[0][2])) * 0.45
					r = r * s + float(what[1])
					for i in int(what[2]):
						var a := TAU * i / int(what[2]) + 0.4
						_put(t, what[0], c + Vector3(sin(a), 0, cos(a)) * r, a + PI, {"far": 0.7})
	for f: Array in t.folk:
		if f[0] == "":
			for i in 8: _put(t, "stone", f[1] + Vector3(sin(i * TAU / 8.0), 0, cos(i * TAU / 8.0)) * 3.5, i * TAU / 8.0 + PI, {"far": 0.7})
			continue
		for a: float in [0.35, -0.35]: _put(t, "person", f[1] + Vector3(sin(f[2] + a), 0, cos(f[2] + a)) * 1.5, f[2] + a + PI, {"who": f[0], "far": 0.8})
	for p in t.places:      # at a stall he talks with whoever sells there
		if p.kind != "stall": continue
		for f: Array in t.folk: if f[0] and (f[1] as Vector3).distance_to(p.at) < 3.6: p.who = f[0]

## Each one's round, and the ways between.
static func _ways(t: Town) -> void:
	var map := AStar2D.new()
	for k in t.y.size(): if t.y[k] > -INF: map.add_point(k, Vector2(_x(t, k), _z(t, k)), t.dear[k])
	for k in t.y.size():
		if t.y[k] == -INF: continue
		var i := k % t.n
		for q: int in [1, t.n, t.n + 1, t.n - 1]:
			var o := k + q
			if o >= t.y.size() or i == t.n - 1 and q in [1, t.n + 1] or i == 0 and q == t.n - 1 or t.y[o] == -INF or absf(t.y[o] - t.y[k]) > UP: continue
			if q > 1 and q != t.n and (t.y[k + t.n] == -INF or t.y[k + (1 if q > t.n else -1)] == -INF): continue      # not over a corner
			if absf(t.y[o] - t.y[k]) > 0.25:
				var low := k if t.y[k] < t.y[o] else o
				var high := k + o - low
				if absf(_step(t, _point(t, low), _x(t, high), _z(t, high)) - t.y[high]) > 0.3: continue
			elif _shut(t, (_x(t, k) + _x(t, o)) * 0.5, (_z(t, k) + _z(t, o)) * 0.5, t.y[k], 0.34): continue      # a post between the two
			map.connect_points(k, o)
	_apart(t, map)
	for w: Dictionary in t.walkers:
		if w.mate: continue      # he goes where the other goes
		var dice := RandomNumberGenerator.new()
		dice.seed = hash(w.id)
		var got: Array[int] = []
		for kind: String in (w.goes as Array) + ["person", "gaze", "stone"]:
			if got.size() >= (w.goes as Array).size() and got.size() >= 2: break
			var best := -1
			var least := INF
			for i in t.places.size():
				var p := t.places[i]
				if p.kind != kind or got.has(i): continue
				var off := Vector2(p.at.x - t.mid.x, p.at.z - t.mid.z).length()
				var cost: float = off * 1.1 + maxf(0.0, off - 22.0) * 2.5 + p.used * 45.0 + dice.randf() * 24.0
				for g in got: if (t.places[g].at as Vector3).distance_to(p.at) < 9.0: cost += 40.0
				if cost >= least: continue
				if got.size() and _way(t, map, got[-1], i).is_empty(): continue
				least = cost
				best = i
			if best < 0: continue
			got.append(best)
			for p in t.places: if (p.at as Vector3).distance_to(t.places[best].at) < 2.5: p.used += 1
		if got.size() > 2 and _way(t, map, got[-1], got[0]).is_empty(): got.pop_back()
		var door := -1
		var near := INF
		if got.size(): for i in t.places.size():
			var p := t.places[i]
			if p.kind != "door": continue
			var far: float = (p.at as Vector3).distance_to(t.places[got[0]].at) + p.used * 25.0
			if far < near and not _way(t, map, got[0], i).is_empty():
				near = far
				door = i
		if door >= 0:
			t.places[door].used += 1
			for g in got: _way(t, map, g, door)
		t.rounds[w.id] = {"at": got, "door": door}

## What cannot be walked to from the most of the town is no place to go to.
static func _apart(t: Town, map: AStar2D) -> void:
	var part := PackedInt32Array()
	part.resize(t.y.size())
	var most := 0
	var best := 0
	var n := 0
	for k in t.y.size():
		if t.y[k] == -INF or part[k] > 0: continue
		n += 1
		var todo := PackedInt32Array([k])
		part[k] = n
		var i := 0
		while i < todo.size():
			for o in map.get_point_connections(todo[i]): if part[o] == 0:
				part[o] = n
				todo.append(o)
			i += 1
		if todo.size() > most:
			most = todo.size()
			best = n
	t.places = t.places.filter(func(p: Dictionary) -> bool: return part[p.cell] == best)

static func _way(t: Town, map: AStar2D, a: int, b: int) -> PackedVector3Array:
	var key := Vector2i(a, b)
	if t.ways.has(key): return t.ways[key]
	var o := PackedVector3Array()
	var from: int = t.places[a].cell
	var to: int = t.places[b].cell
	if from != to:
		var ids := map.get_id_path(from, to)
		if ids.size() > 1:
			var i := 0
			o.append(_point(t, ids[0]))
			while i < ids.size() - 1:
				var j := mini(ids.size() - 1, i + 24)
				while j > i + 1 and not _straight(t, ids[i], ids[j], ids.slice(i, j + 1)): j -= 1
				o.append(_point(t, ids[j]))
				i = j
	t.ways[key] = o
	var back := o.duplicate()
	back.reverse()
	t.ways[Vector2i(b, a)] = back
	return o

static func _point(t: Town, k: int) -> Vector3: return Vector3(_x(t, k), t.y[k], _z(t, k))

## One may go straight over there: every cell on the line can be walked on, no step in it, and it leaves no paved way that the path kept to.
static func _straight(t: Town, a: int, b: int, by: PackedInt64Array) -> bool:
	var p := Vector2(_x(t, a), _z(t, a))
	var q := Vector2(_x(t, b), _z(t, b))
	var dear := 1.0
	for k in by: dear = maxf(dear, t.dear[k])
	var n := ceili(p.distance_to(q) / 0.3)
	var was := t.y[a]
	var side := (q - p).normalized().orthogonal() * 0.28
	for i in range(1, n + 1):
		var r := p.lerp(q, float(i) / n)
		var k := _cell(t, r.x, r.y)
		if t.y[k] == -INF or absf(t.y[k] - was) > UP or t.dear[k] > dear + 0.01 or _shut(t, r.x, r.y, t.y[k], 0.36): return false
		for e: Vector2 in [r + side, r - side]:
			var c := _cell(t, e.x, e.y)
			if c < 0 or t.y[c] == -INF: return false
		was = t.y[k]
	return true
