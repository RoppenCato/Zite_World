class_name RpgHerds
extends Node3D
## Makes living beasts (src/foes.gd) of what stands in the fields (field.gd): raised when he comes near, laid by when he is far, brought back out of his sight. How each looks: data/rpg/bodies.json; which field lies where: lands.json.

const RAISE := 95.0                ## a camp stands from so near
const SLEEP := 125.0               ## and is laid by beyond this, if it is at peace
const LOOK := 70.0                 ## nearer than this, before his eyes and nothing between, he would see it come
const APART := 34.0                ## metres between two camps (zones.json, rules)

var K: RpgKit
var B: Dictionary
var fields := {}                   ## zone -> {field, at: Vector2, r, turn, land: the land's own zone or ""}
var _t := 0.0

func _init(k: RpgKit) -> void:
	K = k
	B = Data.table("rpg/bodies")

# ---- where the fields lie ----

func lay() -> void:
	for z: String in fields: for p: Dictionary in fields[z].field.places: p.erase("foe")
	fields.clear()
	_t = 0.0
	var D := K.sheet.D
	var L: Dictionary = K.lands.get(World.kind, {})
	var grounds := []
	for z in World.zones: if z.kind != "town": grounds.append(z)
	grounds.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.level[0] < b.level[0] if a.get("level") and b.get("level") else false)
	var rows: Array = D.zones.zones.filter(func(q: Dictionary) -> bool: return q.kind != "town")
	if L.has("*") or grounds.is_empty():      # one field over the whole land
		var c := World.room(World.spot("start"), 6.0, 60.0) if grounds.is_empty() else Vector3(grounds[0].x, 0, grounds[0].z)
		if c == Vector3.INF: c = World.spot("start")
		if World.gates.size():                    # it begins a few steps from the gate he comes in by: a land that is empty for a minute feels like a mistake
			var g: Vector3 = World.gates[0].at
			var off := Vector3(c.x - g.x, 0, c.z - g.z)
			if off.length() > 105.0 + 22.0: c = g + off.normalized() * (105.0 + 22.0)
		_field(L.get("*", rows[0].id), Vector2(c.x, c.z), 105.0, null)
	else:
		for i in grounds.size():
			var z: Dictionary = grounds[i]
			var id: String = L.get(z.name, rows[mini(i, rows.size() - 1)].id)
			z["level"] = D.by.zones[id].levels
			z["say"] = D.by.zones[id].name          # one name for a place, on the map and in every quest
			_field(id, Vector2(z.x, z.z), z.r, z)
	for z in World.zones: if z.kind == "town": z["say"] = D.by.zones[L.get(z.name, "brackenford")].name
	tick(true)

func _field(id: String, c: Vector2, r: float, z: Variant) -> void:
	var home := K.town.where()
	var out := Vector2(home.x, home.z) - c
	var turn := out.angle() - PI * 0.5 if out.length() > 5.0 else 0.0      # its way in looks to the town
	var free := func(p: Vector2, wide: float) -> bool:
		if p.length() > r - 7.0: return false
		var q := c + p.rotated(turn)
		if out.length() < r and q.distance_to(Vector2(home.x, home.z)) < 32.0: return false
		return World.water(q.x, q.y) == -INF and Land.road(q.x, q.y) > 5.0 and absf(World.height(q.x + 3, q.y) - World.height(q.x - 3, q.y)) < 2.0 and absf(World.height(q.x, q.y + 3) - World.height(q.x, q.y - 3)) < 2.0 and wide > 0.0
	var F := RpgField.new(id, K.sheet, int(World.row.get("seed", 1)), free, Vector2(r, r) * 2.0)
	fields[id] = {"field": F, "at": c, "r": r, "turn": turn, "land": z.name if z else ""}
	for w: Dictionary in F.places: w["w"] = _place(c + (w.at as Vector2).rotated(turn))
	var q: Dictionary = K.sheet.D.by.zones[id]
	Ui.zones.assign(Ui.zones.filter(func(o: Dictionary) -> bool: return o.name != q.name))
	Ui.zone(q.name, Vector3(c.x, World.height(c.x, c.y), c.y), r, "Beasts of level %d to %d" % [q.levels[0], q.levels[1]])

func _place(p: Vector2) -> Vector3:
	var at := World.push(Vector3(p.x, World.height(p.x, p.y), p.y), 0.8)
	at.y = World.height(at.x, at.z)
	return at

func zone_at(at: Vector3) -> String:
	var z := World.zone(at.x, at.z)
	if z.get("kind", "") == "town": return K.lands.get(World.kind, {}).get(z.name, "brackenford")
	for id: String in fields: if Vector2(at.x, at.z).distance_to(fields[id].at) < fields[id].r: return id
	return ""

## Where one comes into a field: at its rim, towards the town, on open ground.
func door(id: String) -> Vector3:
	if not fields.has(id): return K.town.home()
	var F: Dictionary = fields[id]
	var p: Vector2 = F.at + Vector2(0, F.r - 6.0).rotated(F.turn)
	var at := World.room(Vector3(p.x, World.height(p.x, p.y), p.y), 1.5, 12.0)
	return at if at != Vector3.INF else _place(p)

## The land a zone lies in, or "" if none has it.
func land_of(id: String) -> String:
	if World.kind in K.lands and K.lands[World.kind] is Dictionary and id in K.lands[World.kind].values(): return World.kind
	for l: String in K.lands: if K.lands[l] is Dictionary and id in K.lands[l].values(): return l
	return ""

# ---- coming and going ----

func step(dt: float) -> void:
	_t -= dt
	RpgFigures.step(dt)
	if _t <= 0.0:
		_t = 0.25
		tick()

func tick(first := false) -> void:
	var h := Hero.it
	var me := Vector2(h.at.x, h.at.z)
	for id: String in fields:
		var F: Dictionary = fields[id]
		if me.distance_to(F.at) > F.r + RAISE: continue
		var f: RpgField = F.field
		f.back((me - F.at).rotated(-F.turn), func(p: Vector2) -> bool: return _sees(_at(F, p)), first)
		for p: Dictionary in f.places:
			var b: Variant = p.get("foe")
			if b != null and not is_instance_valid(b):
				p.erase("foe")
				b = null
			var far: float = me.distance_to(Vector2(p.w.x, p.w.z))
			if p.up and b == null and far < RAISE: _raise(f, p)
			elif b != null and b.alive and b.calm() and b.d > SLEEP:
				Foes.remove(b)
				p.erase("foe")
			elif b != null and b.alive and b.calm() and b.hp < b.hp_max and b.grudge <= 0.0 and b.d > 12.0: b.hp = minf(b.hp_max, b.hp + b.hp_max * 0.05)      # at peace again and far from him it mends; one he has hurt fights on

func _at(F: Dictionary, p: Vector2) -> Vector3:
	var q: Vector2 = F.at + p.rotated(F.turn)
	return Vector3(q.x, World.height(q.x, q.y), q.y)

func _sees(at: Vector3) -> bool:
	if View.cam == null: return false
	var eye := View.cam.global_position
	var to := at + Vector3(0, 0.6, 0) - eye
	if to.length() > LOOK or to.normalized().dot(-View.cam.global_basis.z) < 0.55: return false
	return World.clear(eye, at + Vector3(0, 0.8, 0)) > 0.95

func _raise(f: RpgField, p: Dictionary) -> void:
	var b := f.beast(p)
	var row: Dictionary = b.row
	var rank: String = b.rank
	var body: Dictionary = B.bodies[row.body].merged(B.kinds.get(row.id, {}), true)
	var R: Dictionary = B.ranks.get(rank, {})
	var boss := rank in ["boss", "last"]
	var size: float = body.get("size", 1.0) * float(row.get("size", 1.0)) * float(K.sheet.D.beasts.ranks[rank].get("size", 1.0))
	var name_: String = row.name
	if rank == "champion": name_ = "%s %s" % [B.champions[absi(hash(p.w)) % B.champions.size()], row.name]
	elif rank == "rare": name_ = "%s %s" % [B.rares[absi(hash(row.id)) % B.rares.size()], row.name]
	var herd: Array = []
	for q: Dictionary in f.places: if q.camp == p.camp and not is_same(q, p) and is_instance_valid(q.get("foe")):
		herd = q.foe.pack
		break
	var first: bool = int(f.Z.levels[0]) < 5
	var o := {"name": name_, "hp": b.hp, "blow": b.hit, "level": b.level, "xp": b.xp, "size": size, "run": b.way.run, "trot": minf(b.way.run * 0.6, 2.8), "boss": boss, "firm": boss or row.way == "heavy" or rank != "common", "pack": herd,
		"see": 0.0 if first and not boss else 9.0 if row.way != "thrower" else 14.0, "roam": 3.5 if p.camp >= 0 else 14.0, "leash": 42.0, "place": p, "beast": b, "lies": 5.0, "rare": R.get("hue", "common"), "block": 0.0, "spring": 0.25 if row.way == "quick" else 0.0}
	var tint: String = R.get("tint", body.get("tint", ""))
	if tint: o["tint"] = tint
	var foe_ := str(body.foe)
	var man: bool = Foes.row(foe_).man
	if man:
		if row.way == "thrower": foe_ = "archer"
		o["tint"] = body.get("coat", tint)
		if R.has("tint"): o["tint"] = R.tint
	elif row.way == "charger": o["mind"] = "charger"
	else: o["mind"] = "hunter"
	if foe_ != "archer": o["blows"] = _blows(Foes.row(foe_), b.way, man, size)
	# between two blows go the blow itself, its rest and a step or two: what is left is waiting
	var waits: float = b.way.every - b.way.told - 0.44 - _rests(b.way) - (0.4 if man else 0.3)
	o["wait"] = [maxf(0.05, waits - 0.3), maxf(0.25, waits + 0.3)]
	var foe := Foes.add(foe_, p.w, o)
	p["foe"] = foe
	if man and body.has("tint"): for m: String in foe.fig.parts: if m.begins_with("head") or m in ["arms", "armsF"]: if not m.ends_with("_hair"): foe.fig.tint(m, Color(str(body.tint)))
	var light: float = R.get("light", body.get("light", 1.0))      # a dark hide takes no light colour by itself
	if not man and tint and light != 1.0: for m: String in foe.fig.parts: foe.fig.tint(m, Color(str(tint)) * light)
	if body.has("marks"): RpgFigures.mark(foe, row.body, body.marks)
	if body.has("own"): RpgFigures.on(foe, body.own, Color(str(tint)) if tint else Color.WHITE)

## Its blows, out of its way of fighting: how long before it is told, how far it comes. It begins from no further than it can come in the time, or every blow would fall short.
func _blows(row: Dictionary, W: Dictionary, man: bool, size: float) -> Array:
	var far: float = 1.05 + 0.25 * size
	var o := {"wind": W.told, "dur": 0.44, "hit": 0.42, "from": 2.4 if man else far + 0.8, "reach": 1.15 + 0.25 * size if man else far / size, "go": 5.0, "rest": _rests(W), "heavy": W.told >= 0.9}
	if man: o["stroke"] = "over" if W.told > 0.7 else "cut1"
	elif row.blows.size(): o["at"] = row.blows[0].at
	return [o]

static func _rests(W: Dictionary) -> float: return minf(0.9, W.every * 0.28)

# ---- asked ----

func level_of(f: Foe) -> int: return int(f.K.level) if is_instance_valid(f) else 1
func kind_of(f: Foe) -> String: return f.K.beast.row.id if is_instance_valid(f) and f.K.has("beast") else ""

func wake(f: Foe) -> void:
	f.grudge = 12.0
	if f.calm(): f.set_about("rouse", 0.3)
	f.wake()

func fell(f: Foe) -> void:
	var p: Dictionary = f.K.place
	p.erase("foe")
	for id: String in fields: if p in fields[id].field.places: return fields[id].field.fell(p)

## Everybody goes home: he has fallen, or gone.
func calm() -> void: for f in Foes.list: if f.alive and not f.calm(): f.calm_down()

## The nearest that stands: for the bot, and for a mark to run to.
func nearest(at: Vector3, kind := "") -> Foe:
	var best: Foe = null
	for f in Foes.list: if f.alive and f.K.has("place") and (kind == "" or kind_of(f) == kind) and (best == null or f.at.distance_to(at) < best.at.distance_to(at)): best = f
	return best
