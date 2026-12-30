class_name Finds
extends RefCounted
## What lies in the world to be taken: things a quest asks for, chests with a little treasure, herbs that heal. Owner: Dale. E takes what is near (Folk.near, Folk.speak).
## Where: a quest's things round the area its task names, by a rule that always gives the same places; chests and herbs at the places Ross found (world/land/spots.json, kinds "chest" and "herb"), until then strewn by rule under the same ids.
## A quest's thing grows again after AGAIN seconds, an herb after HERB; a chest is full again on the third day after.

const SEE := 70.0
const AGAIN := 40.0
const HERB := 240.0
const CHESTS := 6                ## a zone, by rule
const HERBS := 14
const HEAL := 0.25               ## an herb gives so much of his health, over some seconds

static var _root: Node3D
static var _spots: Array = []            ## [{"id", "kind", "x", "z", "zone"}]
static var _nodes := {}                  ## id -> {"node", "glow", "at", "q"?, "i"?}
static var _taken := {}                  ## id -> until when (Save.played seconds), chests: the day
static var _asked := 0.0
static var _things: Array = []           ## what the quests he has ask for, now: [{"id", "at", "quest", "i", "of"}]
static var _fly: Array = []
static var _heal := 0.0
static var _hears := false
static var _stale := true

static func start(root: Node3D) -> void:
	_root = root
	_nodes = {}
	_stands = {}
	_taken = {}
	_things = []
	_fly = []
	_heal = 0.0
	_stale = true
	_asked = 0.0
	if _hears: return
	_hears = true
	Bus.it.quest.connect(func(_id: String, _s: String) -> void: _stale = true)

static func give() -> Dictionary: return {"taken": _taken.duplicate()}
static func take(d: Dictionary) -> void:
	_taken = (d.get("taken", {}) as Dictionary).duplicate()
	_stale = true
	for id: String in _nodes.keys(): _lose(id)

# ---- where ----

static func spots() -> Array:
	if _spots.is_empty():
		var f := "res://world/land/spots.json"
		var t: Variant = JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else null
		var l: Array = t if t is Array else t.get("spots", []) if t is Dictionary else []
		for s: Variant in l: if s is Dictionary and s.get("kind", "") in ["chest", "herb", "waystone"]: _spots.append(s)
		for k: Array in [["chest", CHESTS], ["herb", HERBS]]:
			if not _spots.any(func(s: Dictionary) -> bool: return s.kind == k[0]): _strew(k[0], k[1])
		_spots.append_array(Data.table("npcs").get("wayside", []))
	return _spots

static func _strew(kind: String, many: int) -> void:
	var dice := RandomNumberGenerator.new()
	for z: Dictionary in Zones.zones():
		if z.id == "crownlands": continue
		dice.seed = hash(kind + z.id)
		var n := 0
		for i in many * 6:
			var x := float(z.x) + dice.randf_range(-0.44, 0.44) * float(z.w)
			var y := float(z.z) + dice.randf_range(-0.44, 0.44) * float(z.h)
			if Zones.hub_at(x, y) or Zones.at(x, y) != z.id: continue
			n += 1
			_spots.append({"id": "%s_%s_%d" % [kind, z.id, n], "kind": kind, "x": x, "z": y, "zone": z.id})
			if n >= many: break

static func _zone(s: Dictionary) -> Dictionary: return Zones.one(str(s.get("zone", Zones.at(float(s.x), float(s.z)))))

## The places of a quest's things in an area: round its middle in a wheel, each a little off, never in water nor on a wall of rock.
static func places(id: String, area: Dictionary, many: int) -> Array:
	var o := []
	var dice := RandomNumberGenerator.new()
	dice.seed = hash(id)
	for i in many * 3:
		var a := i * 2.39996 + dice.randf() * 0.7
		var d := float(area.r) * 0.86 * sqrt((i + 0.6) / (many * 1.5))
		var x := float(area.x) + sin(a) * d
		var z := float(area.z) + cos(a) * d
		if d > float(area.r): break
		if not _good(x, z): continue
		o.append(Vector3(x, 0, z))
		if o.size() >= many: break
	return o

static func _good(x: float, z: float) -> bool:
	if World.water(x, z) > World.height(x, z) + 0.15 or World.normal(x, z).y < 0.80: return false
	var p := World.push(Vector3(x, World.height(x, z), z), 0.5)
	return Vector2(p.x - x, p.z - z).length() < 0.05 and not _in_bush(x, z)

## Under a bush nobody finds a flower: whatever grows there (Plants, in blocks) and is higher than a boot, as wide as it is.
const BLOCK := 64.0
static func _in_bush(x: float, z: float) -> bool:
	var keys := {}
	for i: float in [-3.0, 3.0]: for j: float in [-3.0, 3.0]: keys["%d_%d" % [floori((x + i - Land.x0) / BLOCK), floori((z + j - Land.x0) / BLOCK)]] = true
	for k in Plants.kinds:
		if k.tall < 0.45 or k.tall > 3.6: continue
		for key: String in keys:
			if not k.first.has(key): continue
			var o: PackedFloat32Array = k.first[key]
			for u in range(0, o.size() - 15, 16):
				var r: float = k.wide * o[u + 15] * 0.8 + 0.25
				if absf(o[u + 3] - x) < r and absf(o[u + 11] - z) < r and o[u + 15] > 0.0: return true
	return false

## Where a chest or a herb of the land really stands: at its place, or a step or three aside if something grows there. Vector2.INF: nowhere.
static var _stands := {}
static func _aside(s: Dictionary) -> Vector2:
	if not _stands.has(s.id):
		_stands[s.id] = Vector2.INF
		for i in 17:
			var at := Vector2(float(s.x), float(s.z)) + (Vector2.from_angle(i * TAU / 8.0) * (1.7 if i < 9 else 3.4) if i else Vector2.ZERO)
			if _good(at.x, at.y):
				_stands[s.id] = at
				break
	return _stands[s.id]

static func _want() -> void:
	_stale = false
	_things = []
	for q in Quests.log:
		if q.ready: continue
		var T: Array = Quests.row(q.id).tasks
		for i in T.size():
			if T[i].kind != "gather" or not T[i].has("at") or int(q.counts[i]) >= int(T[i].n): continue
			var p := places(q.id + str(i), Quests.place(T[i].at), int(T[i].n) * 2 + 2)
			for j in p.size(): _things.append({"id": "q %s %d %d" % [q.id, i, j], "at": p[j], "quest": q.id, "i": i, "of": T[i].of})
	var now := {}
	for t: Dictionary in _things: now[t.id] = true
	for id: String in _nodes.keys(): if id.begins_with("q ") and not now.has(id): _lose(id)

# ---- once a frame ----

static func tick(dt: float, at: Vector3) -> void:
	if _stale: _want()
	_asked -= dt
	if _asked <= 0.0:
		_asked = 0.35
		_round(at)
	for id: String in _nodes:
		var q: Dictionary = _nodes[id]
		var d := Vector2(q.at.x - at.x, q.at.z - at.z).length()
		Glow.much(q.glow, (1.0 - smoothstep(35.0, SEE, d)) * (0.75 + 0.25 * sin(Main.it.clock * 2.4 + q.at.x)))
		if q.get("floats", false): q.node.get_child(0).position.y = 0.9 + 0.12 * sin(Main.it.clock * 1.7 + q.at.z)
	_flies(dt)
	if _heal > 0.0 and Combat.hero:
		var h := minf(_heal, Combat.hero.hp_max * HEAL / 4.0 * dt)
		_heal -= h
		Combat.hero.hp = minf(Combat.hero.hp_max, Combat.hero.hp + h)

## What stands near is made, what is far is let go.
static func _round(at: Vector3) -> void:
	for id: String in _nodes.keys(): if Vector2(_nodes[id].at.x - at.x, _nodes[id].at.z - at.z).length() > SEE + 15.0: _lose(id)
	for t: Dictionary in _things:
		if not _nodes.has(t.id) and Vector2(t.at.x - at.x, t.at.z - at.z).length() < SEE and not _gone(t.id) and Models.ready(_model(t.id, "", t.of)): _make(t.id, t.at, Quests.thing(t.of), t)
	for s: Dictionary in spots():
		if s.kind == "waystone" or _nodes.has(s.id) or absf(float(s.x) - at.x) > SEE or absf(float(s.z) - at.z) > SEE or _gone(s.id): continue
		if _aside(s) == Vector2.INF or not Models.ready(_model(s.id, s.kind, "")): continue
		_make(s.id, Vector3(_aside(s).x, 0, _aside(s).y), {"looks": s.kind, "glow": "#ffe08a" if s.kind == "chest" else "#8affb0"}, {"spot": s})

## A thing's own model (props/quest/<its id>), else another's that will do ("model" in its row, "size" times as large), else a turned shape ("looks").
static func _model(id: String, looks: String, of: String) -> String: return "props/quest/" + of if of and Models.has("props/quest/" + of) else str(Quests.thing(of).get("model", "none")) if of else "props/chest" if looks == "chest" else "props/herb_%d" % (1 + absi(hash(id)) % 3)

static func _gone(id: String) -> bool:
	if not _taken.has(id): return false
	if (World.day if id.begins_with("chest") else int(Save.played)) < int(_taken[id]): return true
	_taken.erase(id)
	return false

static func _lose(id: String) -> void:
	if is_instance_valid(_nodes[id].node): _nodes[id].node.queue_free()
	_nodes.erase(id)

static func _make(id: String, where: Vector3, th: Dictionary, more: Dictionary) -> void:
	var n := Node3D.new()
	_root.add_child(n)
	n.position = Vector3(where.x, World.floor_at(where.x, where.z, World.height(where.x, where.z) + 0.6), where.z)
	n.rotation.y = float(hash(id) % 628) / 100.0
	var looks: String = th.get("looks", "box")
	var hue := Color(str(th.get("glow", "#ffe9a0")))
	var model := _model(id, looks, more.get("of", ""))
	var it: Node3D = Models.make(model) if Models.has(model) else _stand_in(looks, hue)
	it.scale *= float(th.get("size", 1.0))
	n.add_child(it)
	var glow := Glow.motes(hue, 0.45, 1.3, 9)
	n.add_child(glow)
	_nodes[id] = {"node": n, "glow": glow, "at": n.position, "looks": looks, "floats": looks == "wisp", "hue": hue}
	_nodes[id].merge(more)

static func _stand_in(looks: String, hue: Color) -> Node3D:
	var h := hue.to_html(false)
	match looks:
		"flower":
			var f := Node3D.new()
			for i in 3:
				var s := Glow.turned([[0.02, 0.0, "3f7a3a"], [0.015, 0.34, "5a9a48"], [0.10, 0.44, h, 0.5], [0.13, 0.52, h, 0.8], [0.0, 0.46, "ffffff", 1.0]], 6)
				s.position = Vector3(sin(i * 2.1) * 0.13, 0, cos(i * 2.1) * 0.13)
				s.rotation = Vector3(0.2 * cos(i * 2.1), i, 0.2 * sin(i * 2.1))
				f.add_child(s)
			return f
		"mushroom": return Glow.turned([[0.07, 0.0, "f4e8dc"], [0.05, 0.26, "fff4ea"], [0.20, 0.24, h, 0.2], [0.17, 0.36, h, 0.45], [0.0, 0.44, "ffe0f2", 0.7]], 10)
		"crystal": return Glow.turned([[0.13, -0.05, "7a3a9a", 0.2], [0.16, 0.3, h, 0.6], [0.0, 0.72, "fff0ff", 0.9]], 6, true, "crystal")
		"stone": return Glow.turned([[0.0, 0.0, "8a8078"], [0.24, 0.02, "b0a698"], [0.26, 0.07, "d8cebc", 0.15], [0.17, 0.12, h, 0.25], [0.0, 0.13, h, 0.3]], 9)
		"nut":
			var c := Node3D.new()
			for i in 3:
				var s := Glow.turned([[0.0, 0.0, "6a4a34"], [0.09, 0.05, "8a6246"], [0.11, 0.12, "a87c58", 0.1], [0.08, 0.18, h, 0.3], [0.0, 0.21, h, 0.5]], 8)
				s.position = Vector3(sin(i * 2.1 + 0.4) * 0.12, -0.02, cos(i * 2.1 + 0.4) * 0.12)
				s.rotation = Vector3(0.5 * cos(i * 2.1), i, 0.5 * sin(i * 2.1))
				c.add_child(s)
			return c
		"candle": return Glow.turned([[0.13, 0.0, "a08858"], [0.14, 0.03, "c8a868"], [0.07, 0.05, "f4e8d0"], [0.065, 0.32, "fff6e4", 0.25], [0.012, 0.33, "4a3a30"], [0.045, 0.40, h, 1.0], [0.0, 0.52, "ffffff", 1.0]], 9)
		"herb": return Glow.turned([[0.03, 0.0, "3f8a4a"], [0.16, 0.10, "5ab05a"], [0.05, 0.22, "6fd07a", 0.2], [0.12, 0.30, "7fe090", 0.35], [0.0, 0.46, "d8ffe0", 0.8]], 7)
		"page": return Glow.turned([[0.16, 0.02, "f4ecd8", 0.3], [0.16, 0.05, "fffaf0", 0.45], [0.0, 0.05, "fffaf0", 0.45]], 4)
		"tablet": return Glow.turned([[0.20, 0.0, "a89068"], [0.20, 0.10, "c8b088"], [0.12, 0.12, h, 0.7], [0.0, 0.12, h, 0.7]], 4)
		"wisp": return Glow.turned([[0.0, -0.13, h, 1.0], [0.11, 0.0, h, 1.0], [0.07, 0.12, "f0fff0", 1.0], [0.0, 0.28, "ffffff", 1.0]], 8, false)
		"lantern": return Glow.turned([[0.12, 0.0, "4a3a30"], [0.12, 0.07, "6a5240"], [0.10, 0.08, h, 1.0], [0.10, 0.30, h, 1.0], [0.13, 0.31, "6a5240"], [0.0, 0.42, "4a3a30"]], 6)
		"keg": return Glow.turned([[0.17, 0.0, "6a4428"], [0.22, 0.22, "8a5a34"], [0.17, 0.46, "6a4428"], [0.0, 0.46, "a87850"]], 10)
		"chest":
			var c := Node3D.new()
			var b := Glow.turned([[0.52, 0.0, "6a4428"], [0.55, 0.36, "8a5a34"], [0.56, 0.38, "ffd060", 0.35], [0.56, 0.44, "ffd060", 0.35], [0.40, 0.66, "9a6a3e"], [0.0, 0.70, "9a6a3e"]], 4)
			b.rotation.y = PI / 4.0
			b.scale = Vector3(1.0, 1.0, 1.0)
			c.add_child(b)
			c.scale = Vector3(1.0, 1.0, 0.72)
			return c
	return Glow.turned([[0.28, 0.0, "7a5434"], [0.28, 0.30, "a87848"], [0.0, 0.32, "c89860"]], 4)

# ---- taken ----

static func near(at: Vector3) -> Array:
	var o := []
	for id: String in _nodes:
		var q: Dictionary = _nodes[id]
		if Vector2(q.at.x - at.x, q.at.z - at.z).length() > 3.0: continue
		if q.has("quest"):
			var th := Quests.thing(q.of)
			o.append({"id": id, "kind": "thing", "name": th.name, "do": "Take: %s" % th.name, "at": q.at})
		elif q.looks == "chest": o.append({"id": id, "kind": "chest", "name": "Chest", "do": "Open the chest", "at": q.at})
		else: o.append({"id": id, "kind": "herb", "name": "Healing herb", "do": "Pick the healing herb", "at": q.at})
	return o

static func touch(id: String) -> void:
	if not _nodes.has(id): return
	Mounts.off()
	var q: Dictionary = _nodes[id]
	var h := Hero.it
	if h.fixed == null: h.act("pickup", {"dur": 0.7, "root": true})
	if q.looks != "chest": Snd.play("gather")
	if q.has("quest"):
		_taken[id] = int(Save.played + AGAIN)
		var e := Quests.entry(q.quest)
		_lose(id)
		if e: Quests.found(e, int(q.i), q.at)
		return
	if q.looks == "chest": _open(id, q)
	else:
		_taken[id] = int(Save.played + HERB)
		_lose(id)
		if Combat.hero: _heal = Combat.hero.hp_max * HEAL
		Fx.play("herb_heal", {"at": h.at, "unit": Combat.hero, "school": "nature"})
		Ui.say("The herb does you good")
	flies(q.at, q.hue)

## A chest: coins, and by turns a potion, a thing of the zone's tier, or both.
static func _open(id: String, q: Dictionary) -> void:
	_taken[id] = World.day + 3
	_lose(id)
	var z := _zone(q.spot)
	var lvl := roundi(lerpf(float(z.levels[0]), float(z.levels[1]), randf()))
	Fx.play("chest_open", {"at": q.at})
	Snd.play("chest_open")
	Sheet.gain_coins(roundi(Rules.coins(lvl) * randf_range(4.0, 8.0)))
	var tier := Items.tier_of(lvl)
	if randf() < 0.55:
		var kinds := ["head", "shoulders", "chest", "hands", "legs", "feet", "weapon"]
		Sheet.give(Quests.make({"slot": kinds[randi() % kinds.size()], "hand": 1 + randi() % 2, "tier": tier, "rarity": "rare" if randf() < 0.18 else "uncommon"}, id + str(World.day)))
	else: Sheet.give(Items.make("potion_health_%d" % clampi(1 + floori(lvl / 10.0), 1, 6)), 2)

## A spark that goes from there into the splinter in his hand.
static func flies(at: Vector3, hue: Color) -> void:
	if _root == null or not is_instance_valid(_root): return
	var m := Glow.motes(hue, 0.12, 0.25, 7)
	_root.add_child(m)
	m.position = at + Vector3(0, 0.6, 0)
	_fly.append({"n": m, "from": m.position, "t": 0.0})
static func shines(at: Vector3) -> void:
	for i in 5: flies(at + Vector3(sin(i * 1.26), 0.2, cos(i * 1.26)) * 2.2, Color("8ff6ec"))

static func _flies(dt: float) -> void:
	for q: Dictionary in _fly.duplicate():
		q.t += dt * 1.9
		var u: float = q.t
		if u >= 1.0 or not is_instance_valid(q.n):
			if is_instance_valid(q.n): q.n.queue_free()
			_fly.erase(q)
			continue
		var to := Hero.it.at + Vector3(0, 1.1, 0)
		q.n.position = q.from.lerp(to, u * u) + Vector3(0, sin(u * PI) * 0.9, 0)
