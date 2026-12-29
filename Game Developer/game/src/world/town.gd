class_name Town
## What people have built, set out by rule: towns (a zone of kind "town"), set pieces ("pieces"), camps and gates. Each house stands on ground made level for it (Land.pads), looks at the middle of the town, and keeps out of the roads' way.
## plan() is asked before the land is made, for the level ground is part of the land; dress() when it stands.
## A town's numbers in its zone ("town": {...}): names (houses with a name: {"smith": "city_smithy_1"}; "@smith" is a place beside the smith's, "@square" one at the square's edge, "@gate" one inside the way in), houses (how many
## in all), of (which the others are), rings (how far out they stand), middle (what stands in it), stalls, lamps, wall ("palisade" or "").

const HOUSES := {"city_poor_1": 4, "city_weaver_1": 3, "city_broad_1": 2, "city_shed_1": 2}
const NAMES := {"smith": "city_smithy_1", "tailor": "city_weaver_1", "herbs": "city_poor_1", "warehouse": "city_broad_1", "forge": "@smith", "board": "@square", "gate": "@gate"}
## Small groups that are set down as one: what, x, z, turned (degrees). A kind of world may name its own ("groups" in worlds.json).
const GROUPS := {"camp": [["campfire_base", 0, 0, 0], ["bench", 0, 1.9, 0], ["bench", -1.9, -0.3, 80], ["barrel", 2.6, -1.4, 0], ["city_crates_1", 3.2, -0.2, 40]],
	"store": [["city_crates_1", 0, 0, 0], ["barrel", 1.3, 0.2, 0], ["barrel", 1.0, 0.95, 50]]}

static var lots: Array[Dictionary] = []      ## what: shape, x, z, a, extra
static var gates: Array[Dictionary] = []     ## name, say, at, a, to, spot
static var spots: Array[Dictionary] = []     ## name, kind ("house", "stall", "board", "way in" ...), x, z: where somebody stands before it; a: the way he looks, out from it
static var _R := RandomNumberGenerator.new()

static func plan() -> void:
	lots = []
	gates = []
	spots = []
	Land.pads = []
	_R.seed = int(World.row.get("seed", 1)) * 31 + 5
	for g: Dictionary in World.row.get("gates", []):
		var at := Vector2(g.at[0], g.at[1])
		var d := _road_way(at)      # the arch stands across the road that ends in it
		gates.append({"name": g.name, "say": g.get("say", str(g.name).capitalize()), "x": at.x, "z": at.y, "a": atan2(d.x, d.y), "to": g.get("to", ""), "spot": g.get("spot", "start"), "colour": g.get("colour", "#8fd0ff")})
		_pad(at.x, at.y, gates[-1].a, 3.6, 2.4, 3.0)
	for z in Land.zones: if z.kind == "town": _town(z)
	for p: Dictionary in World.row.get("pieces", []): _piece(p)

static func _pad(x: float, z: float, a: float, hx: float, hz: float, soft: float, y := INF) -> void:
	if y == INF: y = _level(x, z)
	Land.pads.append({"x": x, "z": z, "a": a, "hx": hx, "hz": hz, "y": y, "soft": soft, "c": cos(a), "s": sin(a), "far": (hx + hz + soft) * 1.5})

static func _level(x: float, z: float) -> float:
	var y := Land.raw(x, z)
	for q in Land._town: y = lerpf(y, q.y + (y - q.y) * 0.07, 1.0 - Land.ss(q.r * 0.75, q.r * 1.4, Vector2(x - q.x, z - q.z).length()))
	return y

## Metres from the nearest road's edge, over the roads' own lines (Land.road has its map only later).
static func _road(x: float, z: float) -> float:
	var m := 1e9
	var p := Vector2(x, z)
	for r in Land.roads:
		var P: PackedVector2Array = r.pts
		for i in P.size() - 1:
			if absf(P[i].x - x) > 40.0 or absf(P[i].y - z) > 40.0: continue
			m = minf(m, Geometry2D.get_closest_point_to_segment(p, P[i], P[i + 1]).distance_to(p) - r.wide / 2.0)
	return m

static func _road_way(at: Vector2) -> Vector2:
	for r in Land.roads:
		var P: PackedVector2Array = r.pts
		if P[0].distance_to(at) < 2.0: return (at - P[mini(3, P.size() - 1)]).normalized()
		if P[-1].distance_to(at) < 2.0: return (at - P[maxi(0, P.size() - 4)]).normalized()
	return at.normalized() if at.length() > 1.0 else Vector2(0, 1)

static func _free(at: Vector2, more: float) -> bool:
	for q in lots: if Vector2(q.x, q.z).distance_to(at) < float(q.get("reach", 1.4)) + more: return false
	return true

static func _town(z: Dictionary) -> void:
	var T: Dictionary = z.row.get("town", {})
	var c := Vector2(z.x, z.z)
	var of: Dictionary = T.get("of", HOUSES)
	var names: Dictionary = T.get("names", NAMES)
	var due := []      # those with a name first, nearest to the square
	for n: String in names: if not str(names[n]).begins_with("@"): due.append([n, names[n]])
	var want := maxi(int(T.get("houses", 14)), due.size())
	var sum := 0.0
	for w: float in of.values(): sum += w
	while due.size() < want:
		var pick := _R.randf() * sum
		for q: String in of:
			pick -= of[q]
			if pick <= 0.0:
				due.append(["", q])
				break
	var made: Array[Dictionary] = []
	for ring: float in T.get("rings", [z.r * 0.40, z.r * 0.66]):
		var a := _R.randf() * TAU
		var end := a + TAU
		while a < end and due.size():
			var n: String = due[0][1]
			var s: Array = Things.info(n).solid[0]
			var hx := maxf(absf(s[0]), absf(s[2]))
			var hz := maxf(absf(s[1]), absf(s[3]))
			var r := ring + hz + _R.randf_range(-1.5, 2.5)
			var step := (hx * 2.0 + _R.randf_range(1.8, 4.5)) / r
			var at := c + Vector2(cos(a + step / 2.0), sin(a + step / 2.0)) * r
			var reach := Vector2(hx, hz).length() * 0.86
			var ok := _road(at.x, at.y) > maxf(hx, hz) + 0.9
			for q in made: if ok and Vector2(q.x, q.z).distance_to(at) < q.reach + reach: ok = false
			if not ok:
				a += 0.05
				continue
			var d := c - at
			var turn := atan2(d.x, d.y) + _R.randf_range(-0.14, 0.14)      # its door looks to the middle
			made.append({"what": n, "name": due[0][0], "x": at.x, "z": at.y, "a": turn, "reach": reach, "hx": hx, "hz": hz})
			due.pop_front()
			_pad(at.x, at.y, turn, hx + 0.7, hz + 0.9, 2.6)
			a += step
	if due.any(func(q: Array) -> bool: return q[0] != ""): push_warning("no room in the town for %s: more rings" % [due])
	for h in made:
		lots.append(h)
		var doors: Array = Things.info(h.what).get("doors", [])
		var dx: float = doors[0][1] if doors.size() and doors[0][3] > 0.0 else 0.0
		_spot(h, h.name if h.name else "house %d" % spots.size(), "house", Vector2(dx, h.hz + 1.1))
		if h.what == "city_shed_1" or _R.randf() > 0.75: continue      # what stands by a wall
		var side := (1.0 if _R.randf() < 0.5 else -1.0) if absf(dx) < 0.8 else -signf(dx)
		_beside(h, ["barrel", "city_crates_1", "bench"][_R.randi() % 3], Vector2(side * (h.hx - 0.75), h.hz + 0.5), 0.0)
	# the middle
	var mid: Array = T.get("middle", ["city_well_1"])
	for i in mid.size(): lots.append({"what": mid[i], "x": c.x + i * 7.0, "z": c.y - 2.5, "a": 0.0, "reach": 2.4})
	var sq := float(z.row.get("square", 13.0))
	for n: String in names:
		match names[n]:
			"@square":
				for i in 40:
					var a := 0.9 + i * 0.157
					var at := c + Vector2(cos(a), sin(a)) * (sq - 1.6)
					if _road(at.x, at.y) < 1.2 or not _free(at, 1.6): continue
					var h := {"what": "board_1", "x": at.x, "z": at.y, "a": atan2(c.x - at.x, c.y - at.y), "reach": 1.4}
					lots.append(h)
					_spot(h, n, "board", Vector2(0, 1.3))
					break
			"@gate", "@square ": pass
			_:
				if str(names[n]).begins_with("@"):
					for h in made: if h.name == str(names[n]).substr(1): _spot(h, n, "beside", Vector2(1.6, h.hz + 1.6))
	var stalls := int(T.get("stalls", 4))
	var a0 := _R.randf() * TAU
	var laid := 0
	for i in stalls * 4:
		if laid >= stalls: break
		var a := a0 + TAU * i / (stalls * 2.0) + (0.4 if i >= stalls * 2 else 0.0)
		var at := c + Vector2(cos(a), sin(a)) * (sq - 2.2)
		if _road(at.x, at.y) < 1.9 or not _free(at, 2.0): continue
		var h := {"what": ["city_stall_4", "city_stall_6"][laid % 2], "x": at.x, "z": at.y, "a": atan2(c.x - at.x, c.y - at.y), "reach": 1.7}
		lots.append(h)
		_spot(h, "stall %d" % (laid + 1), "stall", Vector2(0, -0.75))      # behind his own table
		laid += 1
	var lamps := int(T.get("lamps", 7))
	for i in lamps:
		var a := a0 + 0.3 + TAU * i / lamps
		for r: float in [sq + 0.6, sq + 2.0, sq - 1.0]:
			var at := c + Vector2(cos(a), sin(a)) * r
			if _road(at.x, at.y) < 0.4 or not _free(at, 0.5): continue
			lots.append({"what": "city_lampPost_1", "x": at.x, "z": at.y, "a": atan2(c.x - at.x, c.y - at.y), "reach": 0.4})
			break
	for r in Land.roads:      # and along the ways in
		var P: PackedVector2Array = r.pts
		var gone := 0.0
		for i in range(1, P.size() - 1):
			var far := P[i].distance_to(c)
			if far > z.r * 0.90 or far < sq + 4.0: continue
			gone += P[i].distance_to(P[i - 1])
			if gone < 15.0: continue
			var d := (P[i + 1] - P[i - 1]).normalized()
			var at: Vector2 = P[i] + Vector2(-d.y, d.x) * (r.wide / 2.0 + 0.55)
			if not _free(at, 0.4): continue
			gone = 0.0
			lots.append({"what": "city_lampPost_1", "x": at.x, "z": at.y, "a": atan2(d.y, -d.x), "reach": 0.4})
	_ways_in(z, float(T.get("wall_at", z.r * 0.98)), T.get("wall", "") == "palisade", names)

static func _beside(h: Dictionary, n: String, q: Vector2, turn: float) -> void:
	lots.append({"what": n, "x": h.x + q.x * cos(h.a) + q.y * sin(h.a), "z": h.z - q.x * sin(h.a) + q.y * cos(h.a), "a": h.a + turn, "reach": 0.8})

static func _spot(h: Dictionary, name: String, kind: String, q: Vector2, a := INF) -> void:
	spots.append({"name": name, "kind": kind, "house": h.what, "x": h.x + q.x * cos(h.a) + q.y * sin(h.a), "z": h.z - q.x * sin(h.a) + q.y * cos(h.a), "a": h.a if a == INF else a})

## Where the roads come into the town: a lamp on each side, a place to stand for a guard; and between them, if it has a wall, pointed logs in a ring that is not quite one.
static func _ways_in(z: Dictionary, r: float, wall: bool, names: Dictionary) -> void:
	var c := Vector2(z.x, z.z)
	var k := 0
	for r2 in Land.roads:
		var R: PackedVector2Array = r2.pts
		for i in range(1, R.size()):
			if (R[i].distance_to(c) > r) == (R[i - 1].distance_to(c) > r): continue
			var d := (R[i] - R[i - 1]).normalized()
			if d.dot(R[i] - c) < 0.0: d = -d      # out of the town
			for s: float in [-1.0, 1.0]:
				var at: Vector2 = R[i] + Vector2(-d.y, d.x) * s * (r2.wide / 2.0 + 0.9)
				lots.append({"what": "city_lampPost_1", "x": at.x, "z": at.y, "a": atan2(d.y * s, -d.x * s), "reach": 0.4})
			var in_: Vector2 = R[i] - d * 2.0 + Vector2(-d.y, d.x) * (r2.wide / 2.0 + 0.3)
			var n := "way in %d" % (k + 1)
			if k == 0: for q: String in names: if names[q] == "@gate": n = q
			spots.append({"name": n, "kind": "way in", "house": "", "x": in_.x, "z": in_.y, "a": atan2(d.x, d.y)})
			k += 1
	if not wall: return
	var n := roundi(TAU * r / 2.95)
	var P := PackedVector2Array()
	for i in n:
		var a := TAU * i / n
		P.append(c + Vector2(cos(a), sin(a)) * (r + 1.6 * sin(a * 3.0 + 1.0) + 1.1 * sin(a * 5.0)))
	for i in n:
		var d := P[(i + 1) % n] - P[i]
		var m := P[i] + d / 2.0
		if _road(m.x, m.y) < 1.9: continue
		lots.append({"what": "palisade_%d" % (1 + i % 3), "x": m.x, "z": m.y, "a": atan2(-d.y, d.x), "s": d.length() / 2.9, "reach": 1.5})

## A set piece of the row "pieces": {"what": a shape or a group, "at": [x, z], "turn": degrees, "size": 1, "pad": [half wide, half deep], "name": for World.spot}.
static func _piece(p: Dictionary) -> void:
	var a := deg_to_rad(p.get("turn", 0.0))
	var x: float = p.at[0]
	var z: float = p.at[1]
	var G: Dictionary = GROUPS.merged(World.row.get("groups", {}), true)
	var h := {"what": p.what, "x": x, "z": z, "a": a, "s": p.get("size", 1.0)}
	if p.has("pad"): _pad(x, z, a, p.pad[0], p.pad[1], p.get("soft", 3.0))
	elif G.has(p.what): _pad(x, z, a, 3.0, 3.0, 4.0)
	if p.has("name"): _spot(h, p.name, "piece", Vector2(0, float(p.get("before", 2.6))))
	if not G.has(p.what): lots.append(h)
	else: for q: Array in G[p.what]: _beside(h, q[0], Vector2(q[1], q[2]), deg_to_rad(q[3]))

## Where nothing wild may grow: [x, z, r].
static func keep_out() -> Array:
	var L := []
	for q in lots: L.append([q.x, q.z, float(q.get("reach", 1.2)) + 1.6])
	for g in gates: L.append([g.x, g.z, 6.0])
	return L

## Everything planned is set down, with its doors, windows, lamps and smoke.
static func dress(lamps: Lamps) -> void:
	for q in lots:
		var s: float = q.get("s", 1.0)
		if Things.put(q.what, q.x, q.z, {"a": q.a, "s": s}) < 0: continue
		var I := Things.info(q.what)
		var at := Transform3D(Basis(Vector3.UP, q.a).scaled_local(Vector3.ONE * s), Vector3(q.x, Land.height(q.x, q.z), q.z))
		if I.has("house"):
			var b: Array = I.solid[0]
			var m := at * Vector3((b[0] + b[2]) / 2.0, 0, (b[1] + b[3]) / 2.0)
			Things.bare(m.x, m.z, q.a, (b[2] - b[0]) / 2.0 + 0.25, (b[3] - b[1]) / 2.0 + 0.25)
		for d: Array in I.get("doors", []):
			var a := deg_to_rad(d[4])
			var o: Vector3 = at * (Vector3(d[1], d[2], d[3]) - Vector3(cos(a), 0, -sin(a)) * d[5] / 2.0)
			Things.put(d[0], o.x, o.z, {"a": q.a + a, "y": o.y, "scale": Vector3(d[5] / 1.1, d[6] / 2.05, 1.0), "solid": false})
		for w: Array in I.get("panes", []):
			var a := deg_to_rad(w[3])
			lamps.pane(at * (Vector3(w[0], w[1] + w[5] / 2.0, w[2]) + Vector3(sin(a), 0, cos(a)) * 0.03), q.a + a, w[4], w[5])
		if I.has("lamp"): Lamps.add(at * Vector3(I.lamp[0], I.lamp[1], I.lamp[2]), {"kind": "lamp"})
		if q.what == "campfire_base": Lamps.add(at * Vector3(0, 0.12, 0), {"kind": "fire", "size": 0.8})
		if I.has("smoke") and not Shade.low and posmod(int(q.x * 7.0) + int(q.z * 13.0), 3) == 0:      # one roof in three: more of it stands like pillars over the town
			var p := Fire.smoke(0.38)
			p.position = at * Vector3(I.smoke[0], I.smoke[1], I.smoke[2])
			lamps.add_child(p)
	for g in gates:
		Things.put("arch_1", g.x, g.z, {"a": g.a})
		var mi := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(3.5, 4.4)
		mi.mesh = q
		mi.material_override = Shade.file("res://shaders/gate.gdshader")
		mi.material_override.set_shader_parameter("uC", Shade.lin(g.colour))
		g.at = Vector3(g.x, Land.height(g.x, g.z), g.z)
		mi.position = g.at + Vector3.UP * 2.1
		mi.rotation.y = g.a
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		lamps.add_child(mi)
