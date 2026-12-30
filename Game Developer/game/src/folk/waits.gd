class_name Waits
extends RefCounted
## "There should be mounts at 20, 40 and 60" (Robin, 2026-12-30): each comes to him, and none is bought. At its level a letter comes, and with it its quest; where that leads the animal stands and waits. He holds out his hand (E),
## and it is his, and he sits on it at once. Owner: Dale. How he rides: mounts.gd.
## Such a quest has in data/quests.json: "brings": the mount, "waits": the place where it stands ("yaw": whither it looks), "letter": what the letter's board says; and its last task is {"kind": "do", "of": "meet", "what": the mount}.
## A letter comes once; if he has let the quest go, its giver has it for him.

const CALM := 2.5                ## seconds without a fight or a scene before a letter comes
const SEE := 130.0               ## so near it is made
const HAND := 2.0                ## seconds he holds out his hand
const REACH := 4.2

static var sent := {}            ## the letters that have come: quest -> true (saved with the stones)
static var _root: Node3D
static var _calm := 0.0
static var _look := 0.0
static var _at := {}             ## who stands there now: {"id", "quest", "node", "anim", "glow", "shaft", "at", "yaw", "still"}

static func start(root: Node3D) -> void:
	_root = root
	sent = {}
	_calm = 0.0
	_look = 0.0
	_at = {}

## The quests that bring a mount, the lowest first.
static var _rows: Array = []
static func rows() -> Array:
	if _rows.is_empty():
		_rows = Quests.table().keys().filter(func(id: String) -> bool: return Quests.row(id).has("brings"))
		_rows.sort_custom(func(a: String, b: String) -> bool: return int(Quests.row(a).level) < int(Quests.row(b).level))
	return _rows

static func tick(dt: float, at: Vector3) -> void:
	_post(dt)
	_look -= dt
	if _look <= 0.0:
		_look = 0.4
		_round(at)
	if _at: _stands(dt, at)

# ---- the letter ----

static func _post(dt: float) -> void:
	var h := Combat.hero
	if h == null or h.dead or h.in_fight or Hero.it.down or DawnScene.phase != "" or Stones.under_way() or Ui.pauses(): _calm = 0.0
	else: _calm += dt
	if _calm < CALM: return
	_calm = 0.0
	for id: String in rows():
		var r := Quests.row(id)
		if sent.has(id) or Mounts.owned.has(r.brings) or Quests.state(id) != "open": continue
		sent[id] = true
		Quests.take(id)
		if Ui.it: Ui.it.hud.fan.event("A letter for you", [str(r.letter), "%s (%s)" % [r.name, Ui.key_of("quests")]], r.brings, Color(Mounts.ALL[r.brings].hue))
		Snd.play(str(r.brings) + "_call", 0.6)      # one hears it, far off
		return

# ---- the animal ----

static func _round(at: Vector3) -> void:
	var now := ""
	var where := {}
	for id: String in rows():
		if Quests.state(id) != "taken" or Mounts.owned.has(Quests.row(id).brings): continue
		var p := Quests.place(str(Quests.row(id).waits))
		if absf(float(p.x) - at.x) > SEE or absf(float(p.z) - at.z) > SEE: continue
		now = id
		where = p
	if _at and _at.quest != now: _goes()
	if now == "" or _at: return
	var m := "mounts/" + str(Quests.row(now).brings)
	Models.ahead(m)
	if Models.ready(m): _comes(now, where)

static func _comes(id: String, p: Dictionary) -> void:
	var who: String = Quests.row(id).brings
	var n := Node3D.new()
	_root.add_child(n)
	n.position = Vector3(float(p.x), World.floor_at(float(p.x), float(p.z), World.height(float(p.x), float(p.z)) + 0.6), float(p.z))
	n.rotation.y = float(p.get("yaw", 0.0))
	var s := Models.make("mounts/" + who, "figure")
	n.add_child(s)
	var a := s.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if a:
		a.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		for c: String in ["idle", "walk", "step"]: if a.has_animation(c): a.get_animation(c).loop_mode = Animation.LOOP_LINEAR
		if a.has_animation("idle"): a.play("idle")
	var glow := Glow.motes(Color(Mounts.ALL[who].hue), 1.0, 2.6, 26)
	n.add_child(glow)
	var shaft := Glow.shaft(Color(Mounts.ALL[who].hue), 16.0, 1.5)      # seen from the road
	n.add_child(shaft)
	_at = {"id": who, "quest": id, "node": n, "anim": a, "glow": glow, "shaft": shaft, "at": n.position, "yaw": n.rotation.y, "still": 3.0}

static func _goes() -> void:
	if is_instance_valid(_at.get("node")): _at.node.queue_free()
	_at = {}

## It looks at him who comes, and calls now and then.
static func _stands(dt: float, at: Vector3) -> void:
	var way := Vector2(at.x - _at.at.x, at.z - _at.at.z)
	var d := way.length()
	var to: float = atan2(way.x, way.y) if d < 22.0 and d > 0.5 else float(_at.yaw)
	var n: Node3D = _at.node
	var off := wrapf(to - n.rotation.y, -PI, PI)
	var turns := absf(off) > 0.06
	n.rotation.y += clampf(off, -1.3 * dt, 1.3 * dt)
	var a: AnimationPlayer = _at.anim
	if a:
		var c := "step" if turns and a.has_animation("step") else "idle"
		if a.current_animation != c and a.has_animation(c): a.play(c, 0.25)
		a.advance(dt)
	Glow.much(_at.glow, 0.75 + 0.25 * sin(Main.it.clock * 1.8))
	Glow.much(_at.shaft, (0.42 + 0.08 * sin(Main.it.clock * 1.1)) * (0.35 + 0.65 * smoothstep(6.0, 30.0, d)))
	_at.still = float(_at.still) - dt
	if _at.still <= 0.0:
		_at.still = randf_range(7.0, 13.0)
		if d < 60.0: Snd.play(str(_at.id) + "_idle", clampf(1.2 - d / 60.0, 0.2, 1.0))

## For Folk._nearest.
static func near(at: Vector3) -> Array:
	if _at.is_empty() or Mounts.on != "" and Hero.it.v.length() > 1.0 or at.distance_to(_at.at) > REACH + 2.0: return []
	var name_: String = Mounts.row(_at.id).name
	return [{"id": "wait " + str(_at.id), "kind": "mount", "name": name_, "at": _at.at, "do": "Hold out your hand to the %s" % name_}]

## What he still owes it, as his quest says it; "" when it will come.
static func _wants() -> String:
	var q := Quests.entry(_at.quest)
	var T: Array = Quests.row(_at.quest).tasks
	for i in T.size(): if T[i].kind != "do" and int(q.counts[i]) < int(T[i].n): return str(Quests.row(_at.quest).get("shy", "It looks past you"))
	return ""

static func touch() -> void:
	if _at.is_empty(): return
	var no := "Not while you are fighting" if Combat.hero.in_fight else _wants()
	if no:
		Bus.it.refused.emit(no)
		return
	Mounts.off()
	if Combat.cast_free("mount", HAND, _is_his, {"name": "Holding out your hand", "icon": _at.id}): Does._go.at = _at.at      # he turns to it

static func _is_his() -> void:
	if _at.is_empty(): return
	var id: String = _at.id
	var quest: String = _at.quest
	Fx.play("mount_up", {"at": _at.at, "tint": Color(Mounts.ALL[id].hue)})
	_goes()
	Quests.did("meet", id)
	for t: Dictionary in Quests.row(quest).tasks: if t.kind == "have" and not t.get("take", false): Sheet.take(t.of, int(t.n))      # it has eaten it
	Mounts.gets(id)
	Mounts._get_on(id)
