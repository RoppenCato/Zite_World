class_name Person
extends RefCounted
## One of the people: where he stands, what he does all day, his figure while somebody is near enough to see it. Owner: Dale. Who they are: data/npcs.json; whoever asks for them goes through Folk.
## He is a line in a table until the hero comes within MAKE metres; then he gets a figure (game/models/folk/<id>.glb, or the starter's people dressed as npcs.json says under "stand_ins"), and loses it again beyond LOSE.
## Near the eye he moves as the hero does (Man.folk); from FULL on by his movements alone; from HALF on only every third frame, from FAR on he is not seen.
## `way`: errand (a passer-by: passer.gd); stand; work (his `clip`, with pauses); sit; walk (about his place, `roam` metres); child (the same, running); guard (stands, now and then walks his beat).

const MAKE := 85.0
const LOSE := 120.0
const FAR := 78.0
const HALF := 40.0
const FULL := 20.0
const SEES := 5.5                ## so near he turns to the hero
const SAYS := 6.0                ## and so near he may say something in passing
const WALK := 1.25
const RUN := 2.7

var row := {}
var id := ""
var home := Vector3.ZERO
var home_yaw := 0.0
var at := Vector3.ZERO
var yaw := 0.0
var tall := 1.8
var d := INF                     ## from the hero
var node: Node3D
var line := ""                   ## what he says in passing, while it is to be read
var mark := ""
var dim := false

var _fig: Fig
var _anim: AnimationPlayer
var _now := ""
var _v := 0.0
var _to := Vector3.ZERO
var _wait := 0.0
var _stuck := 0.0
var _busy := 0.0                 ## seconds he goes on with his work, or under nought: his pause
static var _hush := 0.0          ## until then nobody else begins: in a crowd one speaks at a time
var _line_t := 0.0
var _next_line := 0.0
var _said := 0
var _frame := 0
var _due := 0.0
static var eye := Vector3.ZERO                ## where the game's eye is and where it looks, told by Folk once a frame:
static var ahead := Vector3.FORWARD
static var spares := true                     ## whoever is far beside the picture or behind it is moved seldom, and his limbs not at all. (Tests that look with an eye of their own put it off.)
var _blind := false
var _told := {}
var _speaks := false
var _his := false                ## his figure is Percy's own, not the starter's in other clothes
var _talks := false
var _word := "talk"              ## which of the two ways he talks this time
var _cheers := 0.0
var _glad := "cheer"
var _pace := 1.0
var _heard := 0.0
var _hears := "listen"
var _legs := 1.0                 ## how long they are, against the hero's

func _init(r: Dictionary) -> void:
	row = r
	id = r.id
	tall = 1.78 * _size()
	_said = absi(hash(id)) % maxi(1, (r.get("say", []) as Array).size())
	_frame = absi(hash(id)) % 3
	_wait = (absi(hash(id)) % 50) / 10.0
	_busy = 4.0 + _wait
	set_home(Vector3(r.x, 0, r.z), float(r.get("yaw", 0.0)))

func _size() -> float: return float(row.get("tall", _stand_in().get("tall", 1.0)))
func _stand_in() -> Dictionary: return Data.table("npcs").get("stand_ins", {}).get(str(row.model).trim_prefix("folk/"), {"wear": ["head_m1", "head_m1_hair", "tunicA", "trousers", "boots", "arms"]})

func set_home(where: Vector3, way: float) -> void:
	home = where
	home_yaw = way
	at = where
	yaw = way
	_to = where

func says() -> String:
	var l: Array = row.get("say", [])
	if l.is_empty(): return ""
	_said += 1
	return l[_said % l.size()]

# ---- his figure ----

func _make(into: Node3D) -> void:
	at = _ground(at)
	home.y = _ground(home).y
	var m: String = row.model
	if Models.has(m):
		var s := Models.make(m, "figure")
		if s.has_meta("own"):
			s.free()
			_fig = _own_figure(m)
		else:      # brought in by Godot's own way: its own player moves it
			node = s
			_anim = node.find_child("AnimationPlayer", true, false)
			if _anim: _anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
			if _anim: _legs = Lent.lend(_anim, node.find_child("Skeleton3D", true, false)) * float(row.get("tall", 1.0))
			_pace = 0.93 + (absi(hash(id)) % 15) / 100.0      # no two breathe in step
			node.scale = Vector3.ONE * float(row.get("tall", 1.0))
			var cloth := node.find_child("dye", true, false) as MeshInstance3D      # his own colour: two of one model are no twins
			var dye := str(row.get("tint", Data.table("npcs").get("dyes", {}).get(m.trim_prefix("folk/"), "")))
			if cloth and dye: cloth.set_instance_shader_parameter("tint", Color(dye))
			tall = 1.0
			for q: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false): tall = maxf(tall, q.get_aabb().end.y * node.scale.y)      # his name over his hat, not in it
	if node == null and _fig == null:
		var q := _stand_in()
		var tint := {}
		for k: String in q.get("tint", {}): tint[k] = Color(str(q.tint[k]))
		if row.has("tint"):
			for k: String in ["tunicA", "tunicB", "dress", "gambeson", "cloak"]:
				if k in q.wear:
					tint[k] = Color(str(row.tint))
					break
		_fig = Fig.person({"file": "people", "wear": q.wear, "tint": tint, "arms": _arms(q.get("arms", {})), "tall": _size()})
	if _fig: node = _fig
	into.add_child(node)
	if row.model == "folk/ghost" and _fig: for p: String in _fig.parts: (_fig.parts[p] as MeshInstance3D).transparency = 0.45

## A weapon of the starter's in his hand, those whose shape there is.
func _arms(a: Dictionary) -> Dictionary:
	var o := {}
	for k: String in a: if Data.mesh(a[k]) != null: o[k] = a[k]
	return o

## Percy, AD's: his meshes, and the starter's movements for all that he left out.
func _own_figure(m: String) -> Fig:
	var s := Fig.src(m)
	for file: String in ["hero/hero_m", "people"]:      # Percy's hero first: he talks, sweeps, stirs, cheers
		if not Models.has(file): continue
		var from := Fig.src(file)
		if s.own == from.own: for k: String in from.clips: if not s.clips.has(k): s.clips[k] = from.clips[k]
	for n: String in ROUND: if s.clips.has(n): s.clips[n].loop = true      # talk2 stir sweep: models/import.gd does not know them for such as go round
	_his = true
	var f := Fig.person({"file": m, "wear": s.meshes.keys(), "tall": float(row.get("tall", 1.0))})
	if row.has("tint"): f.tint("dye", Color(str(row.tint)))
	return f

func lose() -> void:
	if is_instance_valid(node): node.queue_free()
	node = null
	_fig = null
	_anim = null
	_now = ""

## The floor under a place: a deck or a stair too. y: how high he comes from; else his own (row.y, over the sea) or the land's.
func _ground(p: Vector3, y := -INF) -> Vector3:
	if y == -INF: y = float(row.y) if row.has("y") else World.height(p.x, p.z)
	return Vector3(p.x, World.floor_at(p.x, p.z, y + 0.6), p.z)

# ---- once a frame ----

## h: the hero's feet. speaks: he is the one the hero talks with.
func tick(dt: float, h: Vector3, into: Node3D, speaks: bool, may_make: bool) -> bool:
	var made := false
	d = Vector2(at.x - h.x, at.z - h.z).length()
	if node == null:
		if d > MAKE or not may_make or not Lent.ready(row.model): return false
		_make(into)
		made = true
	elif d > LOSE:
		lose()
		return false
	if _line_t > 0.0:
		_line_t -= dt
		if _line_t <= 0.0: line = ""
	_next_line -= dt
	_speaks = speaks
	if speaks: line = ""
	node.visible = d < FAR
	if d >= FAR: return made
	_due += dt
	_frame += 1
	var off := at - eye
	_blind = spares and off.dot(ahead) < off.length() * 0.45 and d > 3.0
	if _frame % (4 if _blind else 3 if d > HALF else 2 if d > 28.0 else 1): return made
	var t := _due
	_due = 0.0
	_live(t, h)
	return made

func _live(dt: float, h: Vector3) -> void:
	var o := {"far": d > FULL}
	var way := str(row.get("way", "stand"))
	var to_him := atan2(h.x - at.x, h.z - at.z)
	var meant: bool = Folk._near.get("id", "") == id      # E would speak to him: he looks up from whatever he does
	var sees := meant or d < SEES and (d < 3.2 or absf(angle_difference(home_yaw if _v < 0.1 else yaw, to_him)) < 1.9)
	var want := yaw
	var go := 0.0
	var clip := ""
	if _speaks:
		want = to_him
		o.talk = "says"
	match way:
		"walk", "child", "guard":
			if not _speaks: go = _stroll(dt, way, sees)
			if go > 0.0: want = atan2(_to.x - at.x, _to.z - at.z)
			elif sees: want = to_him
			elif way == "guard" and at.distance_to(home) < 0.8: want = home_yaw
		"work", "sit":
			_busy -= dt
			if _busy < -3.5: _busy = 9.0 + randf() * 14.0
			want = home_yaw
			if way == "sit" or _busy > 0.0 and not _speaks and not (sees and d < 3.2) and not meant: clip = str(row.get("clip", "tend"))
			elif sees or _speaks: want = to_him
		_: want = home_yaw if not sees else to_him if meant else home_yaw + clampf(angle_difference(home_yaw, to_him), -1.5, 1.5)
	if _speaks and way != "sit": want = to_him
	if (_speaks or line != "") and not _talks: _word = "talk2" if randf() < 0.5 else "talk"
	_talks = _speaks or line != ""
	_cheers -= dt
	_heard -= dt
	if go <= 0.0 and way != "sit":
		if _cheers > 0.0: clip = _glad
		elif _heard > 0.0 and clip == "" and not _talks and _anim: clip = _hears
		elif _talks and clip == "" and (_his or _anim): clip = _word      # the starter's people speak with their hands by themselves
	_v = lerpf(_v, go, 1.0 - exp(-6.0 * dt))
	yaw = wrapf(yaw + angle_difference(yaw, want) * (1.0 - exp(-(4.5 if go > 0.0 or _speaks else 3.0) * dt)), -PI, PI)
	if _v > 0.05: _go(dt)
	if sees or _speaks: o.who = h + Vector3(0, 1.55, 0)
	if d < SAYS and sees and not _speaks and _next_line <= 0.0 and line == "" and Ui.panel == "" and Main.it.clock > _hush: _speak_up()
	_show(dt, o, clip, way == "sit")

func _speak_up() -> void:
	line = says()
	_line_t = 2.2 + line.length() * 0.05
	_hush = Main.it.clock + _line_t + 2.5
	_next_line = 45.0 + randf() * 60.0

## Somebody stands before him for so long: he listens to him, or tells him something.
func hears(t: float, tells: bool) -> void:
	_heard = t
	_hears = "talk" if tells else "listen"

## A quest is done: he is glad of it, where his figure can be.
func glad() -> void:
	_glad = "cheer" if _can("cheer") else "greet"
	if _can(_glad): _cheers = 1.55

const ROUND := ["idle", "walk", "talk", "talk2", "work", "tend", "sit", "sit_ground", "stir", "sweep"]
const ELSE := {"stir": "tend", "sweep": "tend", "tend": "work", "work": "chop", "sit_drink": "sit", "sit_ground": "sit", "sit": "sit_ground", "talk2": "talk"}      ## what stands in for a movement his figure has not
func _can(n: String) -> bool: return _fig.has_clip(n) if _fig else _anim.has_animation(n) if _anim else false
func _nearest_clip(n: String) -> String:
	for i in 4:
		if _can(n): return n
		if not ELSE.has(n): break
		n = ELSE[n]
	return "idle"

## He goes about: gives how fast.
func _stroll(dt: float, way: String, sees: bool) -> float:
	_wait -= dt
	var left := Vector2(_to.x - at.x, _to.z - at.z).length()
	if left < 0.5:
		if _wait > 0.0: return 0.0
		var r := float(row.get("roam", 5.0))
		if way == "guard": _to = home if at.distance_to(home) > 1.0 else home + Vector3(cos(home_yaw), 0, -sin(home_yaw)) * (3.0 if randf() < 0.5 else -3.0)
		else:
			var a := randf() * TAU
			_to = home + Vector3(sin(a), 0, cos(a)) * r * sqrt(randf())
		_wait = {"child": 0.4 + randf() * 3.0, "guard": 14.0 + randf() * 20.0}.get(way, 4.0 + randf() * 9.0)
		_stuck = 0.0
		if Vector2(_to.x - at.x, _to.z - at.z).length() < 0.6: return 0.0
	if sees and way != "child" and (d < 2.4 or Folk._near.get("id", "") == id): return 0.0       # he stops for whoever comes
	return RUN if way == "child" else WALK

func _go(dt: float) -> void:
	var step := Vector3(sin(yaw), 0, cos(yaw)) * _v * dt
	var to := at + step
	var free := World.push(to, 0.35)
	free = _ground(free, at.y)
	if World.water(free.x, free.z) - free.y > 0.35 or at.y - free.y > 1.2: free = at      # nobody walks into the river, nor off a deck
	if Vector2(free.x - to.x, free.z - to.z).length() > 0.004:
		_stuck += dt
		if _stuck > 1.2:
			_to = at
			_stuck = 0.0
	at = free

func _show(dt: float, o: Dictionary, clip: String, sits: bool) -> void:
	if _fig:
		o.v = _v if _v > 0.1 else 0.0
		if clip:
			o.clip = _nearest_clip(clip)
			o.sits = sits
		elif row.has("calling"): o.calling = row.calling
		Man.folk(_fig, at, yaw, dt, o)
		return
	var k := node.scale.x
	node.transform = Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3(k, k, k)), at)
	if _anim == null or _blind and _now: return
	var n := _nearest_clip("walk" if _v > 0.1 and not clip.begins_with("walk") else clip if clip else "idle")
	if _now != n and _anim.has_animation(n):
		_anim.play(n, 0.25)
		if _now == "": _anim.seek(randf() * _anim.get_animation(n).length)
		_now = n
	_anim.advance(dt * (clampf(_v / (Lent.pace * _legs), 0.5, 2.2) if n.begins_with("walk") or n == "carry" else _pace))      # the feet hold still on the ground

## What the others are told of him (Folk.list). One and the same table from frame to frame: whoever wants to keep it, copies it.
func told() -> Dictionary:
	if _told.is_empty(): _told = {"id": id, "name": row.name, "words": row.words, "at": at, "yaw": yaw, "tall": tall, "node": node, "mark": mark, "dim": dim, "line": line, "kind": "person", "d": d, "hub": row.hub}
	_told.at = at
	_told.yaw = yaw
	_told.tall = tall
	_told.node = node
	_told.mark = mark
	_told.dim = dim
	_told.line = line
	_told.d = d
	return _told
