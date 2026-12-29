class_name RpgQuests
## The counted quests (zones.json) and the three small ones of each day. A beast counts from the first one felled, asked for or not: whoever reads the board later has some of it done already (mine).
## On the sheet: quests[id] = {n, taken, done}; small = {day, n: [..], done: [..]}.

const SMALL := 3
const SMALL_GIVES := {"share": 0.07, "gold_kills": 14.0}      ## of the xp of his level, and gold (mine)

static func of_zone(D: Dictionary, zone: String) -> Array: return D.zones.quests.filter(func(q: Dictionary) -> bool: return q.zone == zone)
## Those a town's board shows: the zones its levels cover.
static func of_town(D: Dictionary, town: String) -> Array:
	var T: Dictionary = D.by.zones[town]
	return D.zones.quests.filter(func(q: Dictionary) -> bool:
		var z: Dictionary = D.by.zones[q.zone]
		return z.levels[0] <= T.levels[1] and z.levels[1] >= T.levels[0] and _town_of(D, q.zone) == town)
## The town nearest by road; of two as near, the one it is told of first.
static func _town_of(D: Dictionary, zone: String) -> String:
	var seen := {zone: true}
	var go := [zone]
	while go.size():
		var z: Dictionary = D.by.zones[go.pop_front()]
		if z.kind == "town": return z.id
		for n: String in z.road:
			if not seen.has(n):
				seen[n] = true
				go.append(n)
	return ""

static func at(sheet: RpgSheet, id: String) -> Dictionary: return sheet.d.quests.get(id, {"n": 0, "taken": false, "done": false})
## "new", "taken", "ready", "done"
static func state(sheet: RpgSheet, id: String) -> String:
	var q := at(sheet, id)
	if q.get("done", false): return "done"
	if q.n >= sheet.D.by.quests[id].count: return "ready"
	return "taken" if q.get("taken", false) else "new"
static func accept(sheet: RpgSheet, id: String) -> void: sheet.d.quests[id] = at(sheet, id).merged({"taken": true}, true)

## One of a kind is felled. Returns the quests it touched that he has taken: [{id, n, count, ready}] (ready: it became so by this one).
static func felled(sheet: RpgSheet, kind: String, day := 1) -> Array:
	var o := []
	sheet.d.book[kind] = int(sheet.d.book.get(kind, 0)) + 1
	for q: Dictionary in sheet.D.zones.quests:
		if q.of != kind: continue
		var s := at(sheet, q.id).duplicate()
		if s.get("done", false) or s.n >= q.count: continue
		s.n = int(s.n) + 1
		sheet.d.quests[q.id] = s
		if s.get("taken", false): o.append({"id": q.id, "n": s.n, "count": int(q.count), "ready": s.n >= q.count})
	var l := small(sheet, day)
	for i in l.size():
		if l[i].of != kind or sheet.d.small.n[i] >= l[i].count: continue
		sheet.d.small.n[i] += 1
		o.append({"id": l[i].id, "n": sheet.d.small.n[i], "count": l[i].count, "ready": sheet.d.small.n[i] >= l[i].count})
	return o

## What it gives, told before it is taken: {xp, gold, words}
static func gives(sheet: RpgSheet, q: Dictionary) -> Dictionary:
	var l := mini(int(q.level), int(sheet.D.levels.cap))
	return {"xp": roundf(sheet.D.levels.levels[l - 1].xp * q.share), "gold": roundf(q.gold_kills * RpgRules.gold(l)), "words": q.get("gives", "")}

## What he may choose between when he tells it: two of a boss's named piece, otherwise nothing.
static func choice(sheet: RpgSheet, id: String) -> Array:
	var q: Dictionary = sheet.D.by.quests[id]
	if q.kind != "boss": return []
	var was := sheet.r.a      # the same two however often he looks
	sheet.r.a = RpgRules.seed_of([sheet.d.seed, id])
	var o := []
	for n: Dictionary in sheet.D.items.named:
		if n.from != q.of: continue
		var a := RpgLoot.named(sheet, n.id)
		var b := RpgLoot.named(sheet, n.id)
		for i in 40:      # two of a kind would be no choice: they have to give different things
			if b.gives.keys().any(func(k: String) -> bool: return not a.gives.has(k)): break
			b = RpgLoot.named(sheet, n.id)
		o.append_array([a, b])
	sheet.r.a = was
	return o

## He tells it at the board. {xp, gold, levels, got: [loot]} or {} if it is not ready. pick: which of choice().
static func tell(sheet: RpgSheet, id: String, pick := 0) -> Dictionary:
	if state(sheet, id) != "ready": return {}
	var q: Dictionary = sheet.D.by.quests[id]
	var g := gives(sheet, q)
	var got := []
	match q.kind:
		"fell": got.append({"what": "piece", "piece": RpgRules.roll_piece(sheet.D, sheet.r, {"level": q.level, "cls": sheet.d.cls, "rarity": "fine"})} if q.gives != "a gem" else RpgLoot.gem(sheet, q.level))
		"bring": got.append({"what": "stone", "n": 3})
		"boss":
			var c := choice(sheet, id)
			if c.size(): got.append({"what": "piece", "piece": c[clampi(pick, 0, c.size() - 1)]})
	for l: Dictionary in got:
		if l.what == "piece": sheet.d.bag.append(l.piece)      # a reward is never sold on the spot for a full bag
		else: RpgLoot.take(sheet, l)
	sheet.d.gold += g.gold
	sheet.d.quests[id] = at(sheet, id).merged({"done": true}, true)
	sheet.d.track.erase(id)
	return {"xp": g.xp, "gold": g.gold, "levels": sheet.gain(g.xp), "got": got}

# ---- the small ones of the day ----

static func small(sheet: RpgSheet, day: int) -> Array:
	var D := sheet.D
	var d := sheet.d
	if int(d.small.get("day", -1)) != day or not d.small.get("of") is Array: d.small = {"day": day, "level": d.level, "n": [0, 0, 0], "done": [false, false, false], "of": []}
	if d.small.of.is_empty():
		var kinds: Array = D.beasts.beasts.filter(func(b: Dictionary) -> bool: return not b.get("boss", false) and b.level <= d.level + 1 and b.level >= d.level - 4)
		var r := RpgRules.Luck.new(RpgRules.seed_of([d.seed, "small", day]))
		while d.small.of.size() < SMALL and kinds.size(): d.small.of.append(kinds.pop_at(r.below(kinds.size())).id)
	var o := []
	for i in d.small.of.size(): o.append({"id": "small%d" % i, "of": d.small.of[i], "count": 8 + 2 * i + mini(12, int(d.small.level / 4.0)), "level": d.small.level, "kind": "fell", "small": i}.merged(SMALL_GIVES))
	return o
static func tell_small(sheet: RpgSheet, i: int, day: int) -> Dictionary:
	var l := small(sheet, day)
	if i >= l.size() or sheet.d.small.done[i] or sheet.d.small.n[i] < l[i].count: return {}
	sheet.d.small.done[i] = true
	var g := gives(sheet, l[i])
	sheet.d.gold += g.gold
	sheet.d.stones += 1
	return {"xp": g.xp, "gold": g.gold, "levels": sheet.gain(g.xp), "got": [{"what": "stone", "n": 1}]}

## "Bristle Piglets felled" for a tile: what it asks, in few words.
static func words(D: Dictionary, q: Dictionary) -> String:
	var n: String = D.by.beasts[q.of].name
	match q.kind:
		"boss": return "Fell %s" % (n.left(1).to_lower() + n.substr(1) if n.begins_with("The ") else n)
		"bring": return "Bring what %d %ss leave" % [q.count, n]
	return "Fell %d %ss" % [q.count, n]
