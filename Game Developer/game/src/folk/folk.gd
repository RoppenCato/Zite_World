class_name Folk
extends RefCounted
## The people of the hubs: givers of quests, trainers, sellers, innkeepers, the stable, waystones, mounts, falling and rising. Owner: Dale. Who they are: data/npcs.json.
## What others may call is written here first, and stays. How the boards are handed what they show: docs/folk-ids.md, 3.
##
## The parts behind it, in this folder: person.gd (one of them, what he does all day), speech.gd (what is said, and what may be chosen), quests.gd, bounties.gd, trade.gd (stalls), stones.gd (waystones, the charm, falling and
## rising), passer.gd (who has somewhere to go), streets.gd (the ways of a town, found by themselves), lent.gd (their movements), carried.gd (what they carry), mounts.gd, waits.gd (the mounts that come to him), finds.gd (things to gather, chests, herbs), glow.gd (their light).

const AHEAD := 200.0             ## metres: whoever lives nearer is read beside the game
const REACH := 4.6               ## so near E speaks to him, and a click a step farther

static var list: Array[Dictionary] = []                      ## those near: {"id", "name", "words", "at", "yaw", "tall", "node", "mark" ("!" "?" ""), "dim", "line", "kind", "d", "hub"}
static var with := ""                                        ## whom he speaks with
static var people := {}                                      ## id -> Person, all of them
static var _of := {}                                         ## id -> row
static var _root: Node3D
static var _near := {}
static var _pointed := ""        ## whom the pointer is on
static var _marked := 0.0
static var _about: Array[Person] = []                         ## those within AHEAD of him: nobody else is looked at every frame
static var _from := Vector3.INF
static var _to_come: Array[String] = []                       ## models of those near whose movements are still to be laid ready (Lent)
static var _figures: Array[String] = []                       ## all figures there are and nobody has asked for yet: _reads_all
static var _figure := ""                                      ## the one being read
static var _rush := 0.0                                       ## he was set down somewhere: for so many seconds they may cost more
static var _where := {"zone": "", "area": "", "hub": ""}
static var _look := 0.0
static var _plated := {}
static var _plate_them := false                              ## names over heads through Ui.plate, as long as there are no plates (src/ui/plates.gd) that read Folk.list themselves

static func start(main: Node3D) -> void:
	list.clear()
	Person._hush = 0.0
	people = {}
	_of = {}
	_near = {}
	_pointed = ""
	_about.clear()
	_from = Vector3.INF
	_to_come = []
	_rush = 0.0
	_figure = ""
	_figures = []
	if DisplayServer.get_name() != "headless": for d: String in ["bosses", "mobs", "folk"]:
		for f in ResourceLoader.list_directory("res://models/" + d): if f.ends_with(".glb"): _figures.append(d + "/" + f.get_basename())
	_marked = 0.0
	_plated = {}
	_plate_them = not ResourceLoader.exists("res://src/ui/plates.gd")
	with = ""
	_where = {"zone": "", "area": "", "hub": ""}
	_root = Node3D.new()
	_root.name = "Folk"
	main.add_child(_root)
	for r: Dictionary in Data.table("npcs").people:
		_of[r.id] = r
		people[r.id] = Person.new(r)
	_spots()
	for p: Person in people.values():      # on his deck from the first, not only once his figure is there
		p.home = p._ground(p.home)
		p.at = p.home
	Streets.start()
	for r: Dictionary in Data.table("passers").people:
		_of[r.id] = Streets.row(r)
		people[r.id] = Passer.new(_of[r.id])
	Lent.start()
	Quests.start()
	Trade.start()
	Stones.start(_root)
	Mounts.start(_root)
	Waits.start(_root)
	Finds.start(_root)
	DawnScene.start(_root)

## Every figure is read once from the first moment on, one after another beside the game, while the title stands: about 2 s, 60 MB on the card. Not for their own sake: when some 30 MB of figures have come the engine holds
## everybody up once for 65 to 80 ms (why was not found; docs/state/world.md), and that shall not fall into a ride.
static func _reads_all() -> void:
	if _figure != "" and not Models.ready(_figure): return
	_figure = "" if _figures.is_empty() else _figures.pop_back()
	if _figure != "": Models.ahead(_figure)

## Who lays out a hub may name the places in it: world/places/<hub>.json, "spots".
static func _spots() -> void:
	for h: Dictionary in Zones.hubs():
		var f := "res://world/places/%s.json" % h.id
		if not FileAccess.file_exists(f): continue
		var t: Variant = JSON.parse_string(FileAccess.get_file_as_string(f))
		if not t is Dictionary or not t.get("spots") is Dictionary: continue
		var used := {}
		var stalls: Array = (t.get("things", []) as Array).filter(func(q: Dictionary) -> bool: return "/stall_" in str(q.m))
		for p: Person in people.values():
			if p.row.hub != h.id or not t.spots.has(p.row.spot): continue
			var s: Dictionary = t.spots[p.row.spot]
			if p.row.get("stall", false) and stalls:      # one of a market: behind the next stall that is free, not in a row with the others
				var to := func(q: Dictionary) -> float: return Vector2(float(q.x) - float(s.x), float(q.z) - float(s.z)).length()
				stalls.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return to.call(a) < to.call(b))
				var q: Dictionary = stalls.pop_front()
				var w := float(q.get("yaw", 0.0))
				p.row = p.row.merged({"x": float(q.x) - sin(w) * 1.5, "z": float(q.z) - cos(w) * 1.5}, true)
				_of[p.id] = p.row
				p.set_home(Vector3(p.row.x, 0, p.row.z), w)
				continue
			var n: int = used.get(p.row.spot, 0)
			used[p.row.spot] = n + 1
			var yaw := float(s.get("yaw", p.home_yaw))
			var aside := (1.3 * ceilf(n / 2.0)) * (1.0 if n % 2 else -1.0)      # two with one place stand side by side
			p.row = p.row.merged({"x": float(s.x) + cos(yaw) * aside, "z": float(s.z) - sin(yaw) * aside}, true)
			if s.has("y"): p.row.y = float(s.y)
			_of[p.id] = p.row
			p.set_home(Vector3(p.row.x, 0, p.row.z), yaw)
		if t.spots.has("waystone"):
			var w: Dictionary = t.spots.waystone
			Stones.placed[h.id] = w
			Stones.beside[h.id] = (t.get("things", []) as Array).filter(func(q: Dictionary) -> bool: return absf(float(q.x) - float(w.x)) < 22.0 and absf(float(q.z) - float(w.z)) < 22.0 and Stones._in_the_way(str(q.m)))

static func who(id: String) -> Dictionary: return _of.get(id, {})
## Where somebody is, or null.
static func place(id: String) -> Variant: return people[id].home if people.has(id) else null
## The first in a hub with this deed (inn, bounty, sell, stable, train), or "".
static func with_deed(deed: String, hub: String) -> String:
	for r: Dictionary in _of.values(): if r.hub == hub and deed in r.does: return r.id
	return ""

# ---- once a frame ----

static func tick(dt: float) -> void:
	if _root == null or not is_instance_valid(_root): return
	var h := Hero.it
	_marked -= dt
	_rush -= dt
	if _marked <= 0.0 or _from.distance_squared_to(h.at) > 225.0:
		if _from.distance_squared_to(h.at) > 3600.0: _rush = 1.0
		_marked = 0.4
		_from = h.at
		Streets.tick(h.at)
		_about.clear()
		for p: Person in people.values():
			var off := maxf(absf(p.at.x - h.at.x), absf(p.at.z - h.at.z))
			if off > AHEAD and p.node == null: continue
			_about.append(p)
			if p.node == null:      # read beside the game, long before he sees them
				Models.ahead(p.row.model)
				if not Lent._ready.has(p.row.model) and not p.row.model in _to_come: _to_come.append(p.row.model)
		_marks(h.at)
	Person.eye = View.cam.global_position
	Person.ahead = -View.cam.global_basis.z
	list.clear()
	if _figure != "" or _figures.size(): _reads_all()
	Lent.left = 6000 if _rush > 0.0 else 700
	for i in range(_to_come.size() - 1, -1, -1): if Lent.ready(_to_come[i]): _to_come.remove_at(i)
	var may := true       # one new figure a frame at the most
	var talks := Ui.panel != "" and with != ""
	for p in _about:
		if p.node == null and (absf(p.at.x - h.at.x) > Person.MAKE or absf(p.at.z - h.at.z) > Person.MAKE): continue
		if p.tick(dt, h.at, _root, talks and with == p.id, may): may = false
		if p.node and p.d < Person.FAR: list.append(p.told())
	Quests.tick(dt, h.at)
	Stones.tick(dt)
	Mounts.tick(dt)
	Waits.tick(dt, h.at)
	Finds.tick(dt, h.at)
	DawnScene.tick(dt, h.at)
	_places(dt, h.at)
	if with != "" and (Ui.panel == "" or people.has(with) and people[with].d > REACH + 3.0): _part()
	_points(dt)
	_near = _nearest(h)
	_prompt()
	if _plate_them: _plates()

## Where he has come: a zone, an area, a hub, told once each.
static func _places(dt: float, at: Vector3) -> void:
	_look -= dt
	if _look > 0.0: return
	_look = 0.3
	for q: Array in [["zone", Zones.at(at.x, at.z)], ["area", str(Zones.area_at(at.x, at.z).get("id", ""))], ["hub", str(Zones.hub_at(at.x, at.z).get("id", ""))]]:
		if _where[q[0]] == q[1]: continue
		_where[q[0]] = q[1]
		Bus.it.emit_signal(q[0], q[1])

static func _marks(at: Vector3) -> void:
	for p in _about:
		p.mark = ""
		p.dim = false
		var l := Quests.of(p.id) if _ends(p.id) else []
		if "bounty" in p.row.does: for q in Quests.log: if q.ready and q.id.begins_with("b.") and Quests.ender(q.id) == p.id: l.push_front([q.id, "ready"])
		if l.is_empty(): continue
		p.mark = {"ready": "?", "open": "!", "taken": "?", "soon": "!"}[l[0][1]]
		p.dim = l[0][1] in ["taken", "soon"]
		if l[0][1] == "taken" and l.any(func(q: Array) -> bool: return q[1] == "open"):
			p.mark = "!"
			p.dim = false

static var _enders := {}
static func _ends(id: String) -> bool:
	if _enders.is_empty():
		for q: Dictionary in Quests.table().values():
			for v: Variant in [q.ender, q.giver]:
				for n: String in (v.values() if v is Dictionary else [v]): _enders[n] = true
	return _enders.has(id)

static var _point := 0.0
static func _points(dt: float) -> void:
	_point -= dt
	if _point > 0.0: return
	_point = 0.1
	_pointed = ""
	var c := View.cam
	if c == null or Ui.panel != "" or Main.it.hands.steer or not list.any(func(q: Dictionary) -> bool: return q.d < REACH): return
	var m: Vector2 = Main.it.hands.mouse
	_pointed = str(under(c.project_ray_origin(m), c.project_ray_normal(m)).get("id", ""))

static func _nearest(h: Hero) -> Dictionary:
	if h.down or Mounts.on != "" and h.v.length() > 1.0: return {}
	var best := {}
	var least := INF
	var look := Vector2(sin(h.yaw), cos(h.yaw))
	for q: Dictionary in list + Stones.near(h.at) + Finds.near(h.at) + Waits.near(h.at):
		var way := Vector2(q.at.x - h.at.x, q.at.z - h.at.z)
		var reach: float = {"person": REACH, "waystone": 4.2, "mount": Waits.REACH}.get(q.kind, 2.6)
		if way.length() > reach or absf(q.at.y - h.at.y) > (3.5 if q.kind != "person" else 0.9 if h.swim else 2.2) or q.kind == "person" and people[q.id] is Passer: continue      # with a passer-by there is nothing to talk over, and nobody talks through the boards he swims under
		var w := way.length() - 1.2 * look.dot(way.normalized())      # what he faces goes before what is behind him
		if q.kind == "waystone": w -= 1.8      # from its edge: it is wide
		elif q.kind == "person":
			w -= 3.0 * clampf((look.dot(way.normalized()) - 0.7) / 0.28, 0.0, 1.0)      # whom he looks at he means, whatever lies about ("it should be easy to ... interact with them", Robin)
			if q.id == _pointed: w -= 3.0      # and whom the pointer is on above all
			if q.mark != "" and not q.dim: w -= 0.8
			elif people[q.id].row.does.is_empty(): w += 1.2      # who only passes by does not take the key from a stone or a chest
		if w >= least: continue
		least = w
		best = q
	if best and best.kind == "person": return best.merged({"do": "Talk to %s" % best.name})
	return best

static func _prompt() -> void:
	if Ui.panel != "" or Combat.hero.cast or Stones.under_way() or _near.is_empty():
		Ui.prompt("")
		return
	Ui.prompt(str(_near.do))      # and E: Combat (Does._use_key) speaks to Folk.near()

static func _plates() -> void:
	var now := {}
	for q in list:
		if q.d > 22.0: continue
		now[q.id] = true
		Ui.plate("folk " + q.id, {"at": q.at, "name": q.name, "words": q.line if q.line else q.words, "mark": q.mark, "far": 22.0, "tall": q.tall})
	for id: String in _plated: if not now.has(id): Ui.plate("folk " + id, {})
	_plated = now

## He leaves off talking.
static func _part() -> void:
	if Ui.panel != "" and Ui.panel in ["talk", "quest", "shop", "trainer"]: Ui.shut()
	with = ""
	Trade.now = {}

# ---- what others call ----

static func near() -> Dictionary: return _near               ## whom E would speak to, or {}: also a waystone, a thing to gather, a chest: {"id", "kind": "person waystone chest thing herb", "name", "do": "Talk to Odrin Oakhand", "at"}

static func speak(id: String) -> void:
	if people.has(id):
		if people[id].d > REACH + 2.0: return
		if not Hero.it.moves(): Hero.it.turn(people[id].at)
		if people[id] is Passer:      # he has somewhere to go: a word, and on
			if people[id].line == "": people[id]._speak_up()
			return
		Mounts.off()
		with = id
		Snd.play("ui_talk", 0.7)
		Speech.open(id)
	elif id.begins_with("stone "): Stones.touch(id.trim_prefix("stone "))
	elif id.begins_with("wait "): Waits.touch()
	else: Finds.touch(id)

## The one the pointer is on: from the eye along dir. An entry of the list, or {}. He is wider than he looks, the more so the farther off, and his name and his mark are his too; of several the one whose middle it is nearest to,
## and who only passes by gives way to who has something to say. pointed_off: how far from his middle, as the eye sees it (metres a metre off).
static var pointed_off := INF
static func under(from: Vector3, dir: Vector3) -> Dictionary:
	var best := {}
	var least := INF
	pointed_off = INF
	for q in list:
		if not q.get("at") is Vector3 or q.get("kind", "person") != "person": continue
		var c: Vector3 = q.at - from
		var far := c.dot(dir)
		if far < 0.0 or far > 60.0 or (c - dir * far).length() > 5.0: continue
		var top := float(q.tall) + (0.75 if q.mark != "" else 0.3)
		var p := Geometry3D.get_closest_points_between_segments(from, from + dir * 65.0, q.at + Vector3(0, 0.3, 0), q.at + Vector3(0, top, 0))
		var off := p[0].distance_to(p[1]) / minf(0.62 + 0.02 * far, 1.3)
		if off > 1.0: continue
		var w := off + 0.05 * far + (0.6 if people[q.id] is Passer else 0.0)
		if w >= least or World.clear(from, q.at + Vector3(0, q.tall * 0.55, 0)) < 0.9 and World.clear(from, q.at + Vector3(0, q.tall * 0.95, 0)) < 0.9: continue
		least = w
		best = q
		pointed_off = p[0].distance_to(p[1]) / maxf(far, 0.5) if p[0].distance_to(p[1]) < 0.4 else INF
	return best

## Whether a click there is for one of the people rather than for this one who stands by: never in a fight, and else only if it is on his very body, and nearer to his middle. off: how far it is from the other's, the same way.
static func rather(from: Vector3, dir: Vector3, u: Unit, off: float) -> bool:
	if Combat.hero.in_fight or u.in_fight or u == Combat.target: return false
	return not under(from, dir).is_empty() and pointed_off < off

static func waystones() -> Array: return Stones.all()        ## [{"id", "name", "at", "known": bool, "levels": [a, b]}]
static func travel(id: String) -> void: Stones.travel(id)
static func home() -> void: Stones.home()                    ## the Homeward Charm
static func charm() -> Dictionary: return Stones.charm()     ## {"left", "of" (seconds of its wait), "hub": where it brings him}
static func rises() -> Dictionary: return Stones.rises()     ## fallen: {"id", "name", "in": seconds until he rises by himself}, else {}
static func rise(town := false) -> void: Stones.rise(town)                    ## at once
static func mount(id := "") -> void: Mounts.mount(id)        ## on, or off
static func riding() -> String: return Mounts.on

# ---- for tests (src/shot.gd) ----

## He will be there in a moment (a waystone, the charm): its people are read beside the game meanwhile.
static func expect(hub: String) -> void:
	for p: Person in people.values(): if p.row.hub == hub:
		Models.ahead(p.row.model)
		if not Lent._ready.has(p.row.model) and not p.row.model in _to_come: _to_come.append(p.row.model)
	Streets.expect(hub)

## He stands in the middle of a hub, or before one of its people.
static func to(hub_or_person: String) -> void:
	var at := Vector3.ZERO
	var yaw := PI
	if people.has(hub_or_person):
		var p: Person = people[hub_or_person]
		at = p.home + Vector3(sin(p.home_yaw), 0, cos(p.home_yaw)) * 2.4
		at.y = World.floor_at(at.x, at.z, p.home.y + 1.5)      # what is before him may lie a step higher than where he stands
		yaw = p.home_yaw + PI
	else:
		var h := Zones.one(hub_or_person)
		if h.is_empty(): return
		at = Vector3(h.x, 0, h.z + 9.0)
		if Stones.placed.get(hub_or_person, {}).has("y"):      # a hub on decks: before its stone
			at = Stones.before(hub_or_person)
			yaw = atan2(float(h.x) - at.x, float(h.z) - at.z)
	Hero.it.place(at, yaw)
	Main.it.view.yaw = yaw
