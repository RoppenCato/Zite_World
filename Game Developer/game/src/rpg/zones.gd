class_name RpgZones
## Where everything lies in a field, as a function of its row in zones.json and a seed: the same seed lays the same field. Metres round the zone's middle, x to the east, y (the world's z) to the south; the road from the town comes in from the south.
## Nothing here is seen: RpgField keeps count of who stands and who is back when, src/rpg/herds.gd makes beasts of them.

const EDGE := 16.0                 ## so far in from the rim
const DOOR := 30.0                 ## nothing within so far of where the road comes in
const HERD := 6.5                  ## how wide a herd stands
const TRY := 40

## {size, doors: {zone: Vector2}, start, camps: [{at, kind, spots: [Vector2], boss}], round: [Vector2] (the way of the rare one)}
## free: func(at: Vector2, r: float) -> bool, whether a camp may lie there (no water, no cliff, no house); without it everywhere.
## size: how large the ground is there, when it is not as large as the row says.
static func lay(D: Dictionary, zone: String, seed_ := 1, free := Callable(), size := Vector2.ZERO) -> Dictionary:
	var Z: Dictionary = D.by.zones[zone]
	var r := RpgRules.Luck.new(RpgRules.seed_of([zone, seed_]))
	if size == Vector2.ZERO: size = Vector2(Z.size[0], Z.size[1])
	var o := {"zone": zone, "size": size, "doors": doors(D, zone, size), "camps": [], "round": []}
	o["start"] = o.doors[Z.road[0]] + Vector2(0, -6)
	if Z.kind == "town": return o
	var kinds: Array = D.beasts.beasts.filter(func(b: Dictionary) -> bool: return b.zone == zone and not b.get("boss", false))
	kinds.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.level < b.level)
	var spots: Array[Vector2] = []
	var boss: Array = D.beasts.beasts.filter(func(b: Dictionary) -> bool: return b.zone == zone and b.get("boss", false))
	var lair := _best(r, size, spots, o.doors, free, func(p: Vector2) -> float: return -p.y * 3.0)      # the boss: as far up as may be
	if boss.size():
		o.camps.append({"at": lair, "kind": boss[0].id, "spots": [lair], "boss": true})
		spots.append(lair)
	for i in int(Z.camps):
		var p := _best(r, size, spots, o.doors, free)
		if spots.any(func(q: Vector2) -> bool: return q.distance_to(p) < D.zones.rules.camp_apart * (1.4 if q == lair else 1.0)): continue
		spots.append(p)
		# the further from the road in, the higher the level; every third camp mixes in the next kind
		var deep := clampf((size.y * 0.5 - p.y) / size.y, 0.0, 0.999)
		var k := clampi(int(deep * kinds.size() + r.between(-0.22, 0.22)), 0, kinds.size() - 1)
		var herd: Array[Vector2] = []
		var turn := r.one() * TAU
		var n := int(Z.herd[0]) + r.below(int(Z.herd[1] - Z.herd[0]) + 1)
		for j in n: herd.append(p + Vector2.from_angle(turn + TAU * j / n + r.between(-0.3, 0.3)) * HERD * r.between(0.35, 1.0) * 0.5)
		o.camps.append({"at": p, "kind": kinds[k].id, "spots": herd, "boss": false})
	# the rare one walks from camp to camp, the outer ones round
	var l: Array = o.camps.filter(func(c: Dictionary) -> bool: return not c.boss)
	l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.at.angle() < b.at.angle())
	for c: Dictionary in l: o.round.append(c.at + (Vector2(12, 0) if c.at.length() < 1.0 else c.at.normalized() * -12.0))
	return o

## Where the roads leave: the first of a zone in the south, the others round the rest of its rim.
static func doors(D: Dictionary, zone: String, size := Vector2.ZERO) -> Dictionary:
	var Z: Dictionary = D.by.zones[zone]
	var h := (size if size != Vector2.ZERO else Vector2(Z.size[0], Z.size[1])) * 0.5 - Vector2(4, 4)
	var at := [Vector2(0, h.y), Vector2(0, -h.y), Vector2(h.x, -h.y * 0.3), Vector2(-h.x, -h.y * 0.3)]
	var o := {}
	for i in Z.road.size(): o[Z.road[i]] = at[mini(i, 3)]
	return o

## Of many places the one furthest from all others (and best by `likes`, if given): camps spread out without a pattern.
static func _best(r: RpgRules.Luck, size: Vector2, taken: Array[Vector2], doors_: Dictionary, free: Callable, likes := Callable()) -> Vector2:
	var best := Vector2.ZERO
	var most := -INF
	var h := size * 0.5 - Vector2(EDGE, EDGE)
	for i in TRY:
		var p := Vector2(r.between(-h.x, h.x), r.between(-h.y, h.y))
		if doors_.values().any(func(q: Vector2) -> bool: return q.distance_to(p) < DOOR): continue
		if free.is_valid() and not free.call(p, HERD): continue
		var v: float = likes.call(p) if likes.is_valid() else 1e4
		for q in taken: v = minf(v, q.distance_to(p))
		if v > most:
			most = v
			best = p
	return best
