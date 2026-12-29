class_name RpgTown
extends Node3D
## The folk: who stands where (data/rpg/folk.json), what they say when he presses E, and which board that opens. A land without a town and without gates has them round the place he begins, so that nobody is ever without a smith.
## Also the gates between the lands, and who is seen on the maps: only what is of use to him just now.

const NEAR := 2.7                  ## from so near he can speak with somebody
const SEEN := 55.0

var K: RpgKit
var folk := []                     ## {row, fig, at, yaw, now, said}
var walkers := []                  ## {fig, at, yaw, to, wait, v, stuck}
var board := Vector3.INF           ## where one stands to read the notice board
var _sign: Node3D
var _with: Variant = null
var _gate := {}
var _dark := 0
var _own := false                  ## this land has folk

func _init(k: RpgKit) -> void: K = k

## The middle of the town, or where he begins.
func where() -> Vector3:
	for z in World.zones: if z.kind == "town": return Vector3(z.x, World.height(z.x, z.z), z.z)
	return World.spot("start")
func home() -> Vector3: return World.spot("start")

func _person(row: Dictionary) -> Fig:
	var o := {"file": "people", "wear": row.wear, "tint": {}, "arms": row.get("arms", {}), "tall": 0.94 if "armsF" in row.wear else 1.0}
	for k: String in row.get("tint", {}): o.tint[k] = Color(str(row.tint[k]))
	var fig := Fig.person(o)
	add_child(fig)
	return fig

# ---- set out ----

func lay() -> void:
	for q: Dictionary in folk + walkers: q.fig.queue_free()
	folk.clear()
	walkers.clear()
	if is_instance_valid(_sign): _sign.queue_free()
	_sign = null
	board = Vector3.INF
	for id: String in Ui.plates.keys(): if id.begins_with("folk "): Ui.plate(id, {})
	for id: String in Ui.marks.keys(): if id.begins_with("folk "): Ui.mark(id)
	var T: Dictionary = Data.table("rpg/folk")
	var spots := {}
	for s: Dictionary in World.spots(): spots[s.name] = s
	var town: bool = World.zones.any(func(z: Dictionary) -> bool: return z.kind == "town")
	_own = town or World.gates.is_empty()
	if not _own: return
	var c := where()
	var rows: Array = T.folk
	for i in rows.size():
		var row: Dictionary = rows[i]
		var at := Vector3.ZERO
		var yaw := 0.0
		if spots.has(row.at):
			at = spots[row.at].at
			yaw = spots[row.at].turn
		else:      # round the middle
			var a := TAU * (i + 0.5) / (rows.size() + 1.0)
			at = c + Vector3(sin(a), 0, cos(a)) * (6.5 if town else 8.0)
			at.y = World.height(at.x, at.z)
			yaw = a + PI
		at = _ground(at, 0.45)
		folk.append({"row": row, "fig": _person(row), "at": at, "yaw": yaw, "now": yaw, "said": randi() % 3})
		Ui.plate("folk " + str(row.id), {"at": at, "name": row.name, "words": row.words, "far": 15.0})
	if spots.has("board"): board = spots.board.at
	else:
		board = _ground(c + Vector3(0, 0, -9.0), 0.6)
		_sign = Things.one("board_1")
		if _sign:
			add_child(_sign)
			_sign.position = board - Vector3(0, 0, 1.2)
	Ui.plate("folk board", {"at": board, "name": "Notice board", "far": 15.0})
	if town:
		var houses: Array = World.spots("house").map(func(s: Dictionary) -> Vector3: return s.at)
		for i: int in T.walkers.size():
			var at := _ground(houses[(i * 3 + 1) % houses.size()], 0.45)
			walkers.append({"fig": _person(T.walkers[i]), "at": at, "yaw": randf() * TAU, "to": at, "wait": randf() * 4.0, "houses": houses, "v": 0.0, "stuck": 0.0})
	marks()

func _ground(at: Vector3, r: float) -> Vector3:
	var p := World.push(at, r)
	p.y = World.floor_at(p.x, p.z, at.y + 0.6)
	return p

## What is worth a mark: the smith and the shops; the board when it has something for him.
func marks() -> void:
	if not _own: return
	for q: Dictionary in folk: if q.row.has("mark"): Ui.mark("folk " + str(q.row.id), q.at, q.row.mark, q.row.words)
	var state := ""
	for q: Dictionary in RpgQuests.of_town(K.sheet.D, town()):
		var s := RpgQuests.state(K.sheet, q.id)
		if s == "ready": state = "done"
		elif s == "new" and state == "" and q.level <= K.sheet.d.level + 2: state = "quest"
	if board == Vector3.INF: return
	if state: Ui.mark("folk board", board, state, "Notice board")
	else: Ui.mark("folk board")
	Ui.plates["folk board"]["mark"] = {"done": "?", "quest": "!"}.get(state, "")

## The town whose board and shops these are.
func town() -> String:
	for z in World.zones: if z.kind == "town": return K.lands.get(World.kind, {}).get(z.name, "brackenford")
	return "brackenford"

# ---- once a frame ----

## True: the press was for somebody here.
func step(dt: float, use: bool) -> bool:
	var h := Hero.it
	_through(h)
	if not _own: return false
	Foes.peace = K.sheet.D.by.zones.get(K.zone, {}).get("kind", "") == "town" and Foes.busy() == 0
	var near := {}
	var least := NEAR
	for q: Dictionary in folk:
		var d: float = q.at.distance_to(h.at)
		q.fig.visible = d < SEEN
		if d > SEEN: continue
		var speaks: bool = Ui.panel == "talk" and _with != null and is_same(_with, q)
		var to: float = q.yaw + clampf(angle_difference(q.yaw, atan2(h.at.x - q.at.x, h.at.z - q.at.z)), -1.4, 1.4) if d < 4.0 else q.yaw
		q.now += angle_difference(q.now, to) * (1.0 - exp(-4.0 * dt))
		var o := {"far": d > 22.0}
		if d < 5.0: o["who"] = h.at + Vector3(0, 1.55, 0)
		if speaks: o["talk"] = "says"
		Man.folk(q.fig, q.at, q.now, dt, o)
		if d < least and h.ground:
			least = d
			near = q
	_walk(dt, h)
	var at_board := board != Vector3.INF and board.distance_to(h.at) < least
	if Ui.panel != "": Ui.prompt("")
	elif at_board: Ui.prompt("Read the board")
	elif near: Ui.prompt("Talk to %s" % near.row.name)
	else: Ui.prompt("Take" if K.drops.by(h.at) else "")
	if not use: return false
	if at_board: Ui.open("rpg_quests", {"board": town()})
	elif near: speak(near)
	else: return false
	return true

func speak(q: Dictionary) -> void:
	_with = q
	q.said += 1
	var row: Dictionary = q.row
	var choices := []
	for c: Array in row.does: choices.append([c[0], _does.bind(c)])
	choices.append(["Farewell"])
	Ui.talk({"who": row.name, "words": row.words, "text": row.lines[q.said % row.lines.size()], "choices": choices})

func _does(c: Array) -> void:
	match c[1]:
		"stall": Ui.open("rpg_stall", {"shop": c[2]})
		"herbs": Ui.open("rpg_stall", {"shop": "herbs"})
		"store": Ui.open("rpg_store")
		"forge": Ui.open("rpg_forge")
		"gate": Ui.open("rpg_gate")
		"quests": Ui.open("rpg_quests", {"board": town()})
		"junk": K.sell_junk()

## A few who go from door to door.
func _walk(dt: float, h: Hero) -> void:
	for q: Dictionary in walkers:
		var d: float = q.at.distance_to(h.at)
		q.fig.visible = d < SEEN
		if d > SEEN + 20.0: continue
		var way: Vector3 = (q.to - q.at) * Vector3(1, 0, 1)
		q.wait -= dt
		var want := 0.0
		if way.length() < 0.8:
			if q.wait < 0.0:
				q.to = _ground(q.houses[randi() % q.houses.size()], 0.45)
				q.wait = 6.0 + randf() * 14.0
		else: want = 1.25
		q.v = lerpf(q.v, want, 1.0 - exp(-5.0 * dt))
		if q.v > 0.05:
			q.yaw += angle_difference(q.yaw, atan2(way.x, way.z)) * (1.0 - exp(-(4.0 if q.stuck <= 0.0 else 0.6) * dt))
			var to: Vector3 = q.at + Vector3(sin(q.yaw), 0, cos(q.yaw)) * q.v * dt
			var free := World.push(to, 0.4)
			if free.distance_to(to) > 0.004:      # round what stands in the way, or somewhere else
				q.stuck += dt
				q.yaw += 1.6 * dt
				if q.stuck > 6.0: q.to = q.at
			else: q.stuck = maxf(0.0, q.stuck - dt * 0.5)
			q.at = _ground(free, 0.4)
		Man.folk(q.fig, q.at, q.yaw, dt, {"v": q.v if q.v > 0.12 else 0.0, "far": d > 22.0})

# ---- the gates between the lands ----

## Into the arch of a gate: the picture goes dark, the other land is built, and he stands before its gate.
func _through(h: Hero) -> void:
	if _gate:
		_dark += 1
		if _dark < 3: return
		var g := _gate
		_gate = {}
		var at := World.go(g.to, g.spot)
		h.place(at, World.turn(g.spot))
		K.arrived()
		Ui.it._open_curtain()
		return
	if h.down or World.gates.is_empty(): return
	var g := World.gate_at(h.at)
	if g.is_empty() or g.to == "": return
	K.drops.gather()
	_gate = {"to": g.to, "spot": g.spot}
	_dark = 0
	Ui.it.curtain.color.a = 1.0
	Snd.play("spell_back", 0.7)
