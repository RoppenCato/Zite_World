class_name Mounts
extends RefCounted
## Riding. Owner: Dale; called through Folk.mount(id) (on, or off again; "any": the best he has), Folk.riding(). Which there are: ALL (name, level, speed: data/goods.json); each comes to him at its level (waits.gd). Z calls
## the one he chose (pick, in the spellbook or at the stables), else the fastest. He is on in GETS seconds, never in battle; off at once: by the key, by an ability, by a blow, in deep water. How he goes meanwhile is Hero's (Hero.ride); here the animal is made and moved.
## Until game/models/mounts/<id>.glb is there (its node `seat` is where he sits) the starter's deer carries him.

const ALL := {
	"mount_moonstag": {"run": 8.64, "seat": 1.62, "hue": "8fa8ff", "tall": 1.55, "half": 0.55, "motes": 14},
	"mount_emberlion": {"run": 10.8, "seat": 1.82, "hue": "ff9a4a", "tall": 1.7, "half": 0.67, "motes": 24},
	"mount_starwyrm": {"run": 10.8, "seat": 1.91, "hue": "c08aff", "tall": 1.9, "half": 0.7, "motes": 40}}
const GETS := 1.2
const BACK := 0.16               ## so far behind the middle he sits on the stand-in

const LONG := 0.45               ## a leap is a long one after so many seconds in the air, just past the top of a jump: the wyrm beats its wings
const WING := 0.95               ## and again after so many

static var owned := {}
static var on := ""
static var pick := ""              ## the one he would rather ride; "": the fastest he has
static var _root: Node3D
static var _node: Node3D
static var _fig: Fig
static var _anim: AnimationPlayer
static var _seat: Node3D            ## where he sits; it moves with the back
static var _gait := ""
static var _hears := false
static var _step := 0.0
static var _round := 9.0           ## how far the round of its legs was: at a run one sound for a whole round, so that it stays with the feet (Melvin, SD)
static var _ran := 0.0
static var _still := 0.0           ## seconds until he says something, standing
static var _aloft := 0.0           ## seconds in the air
static var _wing := LONG           ## when the wings beat next

static func start(root: Node3D) -> void:
	_root = root
	owned = {}
	on = ""
	pick = ""
	_node = null
	if _hears: return
	_hears = true
	var b := Bus.it
	b.used.connect(func(id: String) -> void: if not id.begins_with("potion:"): off())      # a potion or an elixir is drunk in the saddle; for bread and water he gets down (Extras._eat)
	b.cast_began.connect(func(u: Unit, _id: String, _s: float) -> void: if u == Combat.hero: off())
	b.got.connect(func(i: Dictionary, _n: int) -> void: if i.get("kind", "") == "mount": _out_of_bag.call_deferred(i.id))

static func row(id: String) -> Dictionary: return Data.table("goods").get(id, {})
static func pace(id: String) -> float: return 1.0 + float(row(id).get("speed", 0.6))

## His from now on, and on the bar where there is room.
static func _his(id: String, say := "") -> void:
	if owned.has(id): return
	owned[id] = true
	var i := Sheet.bar.find("", 12)
	if i >= 0 and not "mount:" + id in Sheet.bar: Sheet.set_bar(i, "mount:" + id)
	if Ui.it: Ui.say(say if say else "%s is yours" % row(id).name)

## A new one of his own, with the great board: what it is, and how it is called. It comes from now on when he calls.
static func gets(id: String) -> void:
	if owned.has(id): return
	pick = ""
	_his(id)
	if Ui.it: Ui.it.hud.fan.event(row(id).name, ["He is yours, and runs %s" % how_fast(id), "%s calls him, and lets him go again" % Ui.key_of("mount")], id, Items.COLOURS.get(row(id).rarity, Color.WHITE))

static func how_fast(id: String) -> String: return "%d %% faster than you" % roundi(float(row(id).get("speed", 0.6)) * 100.0)

## Which one comes when he calls.
static func choose(id: String) -> void:
	if not owned.has(id): return
	pick = id
	Snd.play(id + "_call", 0.6)
	Ui.say("%s comes when you call (%s)" % [row(id).name, Ui.key_of("mount")])

## The next one that will come to him: {"id", "name", "level", "words"}, or {}. For the trainer's board and the one of a new level.
static func next() -> Dictionary:
	for id: String in ALL:
		if owned.has(id) or int(row(id).level) <= Sheet.level: continue
		return {"id": id, "name": row(id).name, "level": int(row(id).level), "words": "A mount, and it will be yours. It runs %s" % how_fast(id)}
	return {}

const TELLS := [10, 5, 2, 1]        ## so many levels before, a new level's board speaks of it
static func news(l: int) -> Array:
	var o := []
	for id: String in ALL:
		if owned.has(id): continue
		var to := int(row(id).level) - l
		if to == 0: o.append("Somebody has written to you")
		elif to in TELLS: o.append("At level %d %s mount waits for you" % [l + to, "a" if id == "mount_moonstag" else "a faster" if id == "mount_emberlion" else "the fastest"])
	return o

## A mount does not live in a bag.
static func _out_of_bag(id: String) -> void:
	Sheet.take(id)
	_his(id)

## The one he chose, else the fastest he has.
static func best() -> String:
	if owned.has(pick): return pick
	var b := ""
	for id: String in ALL: if owned.has(id): b = id
	return b

static func mount(id := "") -> void:
	if on != "": return off()
	if id == "" or id == "any": id = best()
	if id == "" or not owned.has(id):
		Bus.it.refused.emit("You have nothing to ride yet. The first mount comes to you at level %d" % int(row("mount_moonstag").level) if Sheet.level < int(row("mount_moonstag").level) else "You have nothing to ride yet. One waits for you: look in your quests (%s)" % Ui.key_of("quests"))
		return
	if Combat.hero.in_fight:
		Bus.it.refused.emit("Not while you are fighting")
		return
	if Hero.it.moves() or not Hero.it.ground: Bus.it.refused.emit("Stand still for it")
	else:
		Models.ahead("mounts/" + id)
		Combat.cast_free("mount", GETS, _get_on.bind(id), {"name": row(id).name, "icon": id})

static func _get_on(id: String) -> void:
	var h := Hero.it
	if h.swim or h.down: return
	_make(id)
	h.ride(_node, pace(id))
	on = id
	_gait = ""
	Fx.play("mount_up", {"at": h.at, "unit": Combat.hero, "tint": Color(ALL[id].hue)})
	Snd.play("mount_up")
	Snd.play(id + "_call")
	if _anim and _anim.has_animation("cast"):      # it rears as it calls
		_gait = "cast"
		_anim.play("cast", 0.1)
	_step = 0.0
	_aloft = 0.0
	_lie = Vector3.ZERO
	_high = h.at.y
	_from = h.at
	_was = _node.rotation.y
	_wing = LONG
	_ran = 0.0
	_still = randf_range(6.0, 12.0)
	Bus.it.mounted.emit(id)

static func off() -> void:
	if on == "": return
	on = ""
	Hero.it.ride(null)      # it takes the animal away
	_node = null
	_fig = null
	_anim = null
	_seat = null
	Snd.play("mount_down")
	Bus.it.mounted.emit("")

static func _make(id: String) -> void:
	_node = Node3D.new()
	_root.add_child(_node)
	var m := "mounts/" + id
	if Models.has(m):
		var s := Models.make(m, "figure")
		if s.has_meta("own"):
			s.free()
			_fig = Fig.beast(m)
			_node.add_child(_fig)
		else:
			_node.add_child(s)
			_anim = s.find_child("AnimationPlayer", true, false)
			if _anim: _anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL      # by the game's time: it stands when the game stands
			for n: String in ["idle", "walk", "run_slow", "run"]: if _anim and _anim.has_animation(n): _anim.get_animation(n).loop_mode = Animation.LOOP_LINEAR      # Godot's import does not know which go round
	else:
		_fig = Fig.beast("deer")
		_fig.scale = Vector3.ONE * float(ALL[id].tall)
		_fig.size = float(ALL[id].tall)
		for p: String in _fig.parts: _fig.tint(p, Color(ALL[id].hue).lerp(Color.WHITE, 0.25))
		_node.add_child(_fig)
	if _node.find_child("seat", true, false) == null:
		var seat := Node3D.new()
		seat.name = "seat"
		_node.add_child(seat)
		seat.position = Vector3(0, float(ALL[id].seat), -BACK)
	_seat = _node.find_child("seat", true, false)
	var motes := Glow.motes(Color(ALL[id].hue), 0.7, 1.7, int(ALL[id].motes))
	_node.add_child(motes)
	Glow.much(motes, 0.7)

## The animal, one frame: Hero has moved it with him before this (Main.step).
static func tick(dt: float) -> void:
	if on == "": return
	var h := Hero.it
	if h.mount == null or h.down or not is_instance_valid(_node): return off()
	var air := not h.ground
	var v := Vector2(h.v.x, h.v.z).length() if air else h.speed      # against a wall it stands, as he does
	var yaw := _node.rotation.y
	_spin = lerpf(_spin, absf(wrapf(yaw - _was, -PI, PI)) / maxf(dt, 0.001), minf(1.0, dt * 12.0))
	_was = yaw
	var way := -1.0 if h.v.x * sin(yaw) + h.v.z * cos(yaw) < -0.3 else 1.0      # backwards, with the right button held
	_lies(dt, yaw, air)
	if not air and _gait == "run" and _anim and Snd.has(on + "_run"):
		var p := _anim.current_animation_position
		if p < _round and Combat.clock - _ran > 0.4:
			_ran = Combat.clock
			Snd.play(on + "_run")
		_round = p
	elif not air and v > 1.0:
		_step += v * dt
		if _step > (1.5 if v > 4.0 else 0.9):
			_step = 0.0
			Snd.play(on + "_step", clampf(v / 9.0, 0.35, 1.0))
	if air or v > 0.3: _still = maxf(_still, 3.0)
	else:
		_still -= dt
		if _still <= 0.0:
			_still = randf_range(9.0, 18.0)
			Snd.play(on + "_idle")
	_aloft = _aloft + dt if air else 0.0
	if not air: _wing = LONG
	elif _aloft >= _wing:
		_wing += WING
		if on == "mount_starwyrm": Snd.play("mount_starwyrm_wing")
	if _anim:
		_anim.advance(dt)
		if _gait == "cast" and _anim.is_playing() and v < 0.3 and not air: return _leans()
		var n := "jump" if air and _anim.has_animation("jump") else "run" if v > 7.0 else "run_slow" if v > 3.4 else "walk" if v > 0.3 else "step" if _spin > 0.7 and _anim.has_animation("step") else "idle"      # it steps round where it stands
		if _gait != n:
			_gait = n
			_round = 9.0
			_anim.play(n, 0.18)
		_anim.speed_scale = clampf(v / cos(_lie.x) / float({"run": ALL[on].run, "run_slow": 5.4, "walk": 1.8}[n]), 0.6, 1.6) * way if n in ["run", "run_slow", "walk"] else clampf(_spin / 2.2, 0.8, 1.5) if n == "step" else 1.0      # Percy's paces: the feet do not slide
		_leans()
	elif _fig:
		var P := Paws.of(_fig)
		var n := "run" if v > 3.2 else "walk" if v > 0.25 else "idle"
		_fig.low.mix(n, 1.0 if n == "idle" else 0.0, dt, 9.0)
		if n != "idle": P.gait(n, v, dt)
		_fig.low.advance(dt)
		_fig.sample()
		P.ask()
		P.pos = _node.global_position
		P.yaw = _node.rotation.y
		P.v = v
		P.free = air
		P.after(dt)
		_fig.write()

## The animal lies along the land: its fore and hind feet on the ground they stand over, half as much from side to side. In the air it comes level again.
static var _lie := Vector3.ZERO     ## how far it is pitched, rolled, lifted
static var _was := 0.0
static var _spin := 0.0             ## how fast it turns, radians a second
static var _high := 0.0             ## where it stands
static var _from := Vector3.ZERO    ## and where he was
static func _lies(dt: float, yaw: float, air: bool) -> void:
	var at := Hero.it.at
	var f := Vector3(sin(yaw), 0, cos(yaw))
	var l := Vector3(f.z, 0, -f.x)
	var went := f.dot(at - _from)
	_from = at
	var want := Vector2.ZERO
	var drawn := _node.position.y      # as Hero._rides has set it
	if air:
		_lie.z *= exp(-5.0 * dt)
		_high = drawn + _lie.z
	else:
		# the lesser of what it reads there and what it reads half way says: a slope says the same twice, a wall or a quay's edge does not
		var y := func(d: Vector3) -> float:
			var p := World.floor_at(at.x + d.x, at.z + d.z, at.y + 0.9) - at.y
			var q := (World.floor_at(at.x + d.x * 0.5, at.z + d.z * 0.5, at.y + 0.9) - at.y) * 2.0
			return 0.0 if p * q <= 0.0 or absf(p) > 0.8 or absf(q) > 0.9 else p if absf(p) < absf(q) else q
		var half := float(ALL[on].half)      # from its middle to its fore feet, and to its hind feet
		var a: float = y.call(f * half)
		var b: float = y.call(f * -half)
		want = Vector2(atan2(a - b, half * 2.0), clampf(atan2(y.call(l * 0.3) - y.call(l * -0.3), 0.6) * 0.5, -0.2, 0.2))
		if absf(went) < 1.0: _high += tan(_lie.x) * went      # it climbs as fast as the slope does, or it would lag in the ground behind it
		_high = lerpf(_high, at.y + (a + b) * 0.5, 1.0 - exp(-14.0 * dt))
		_high = clampf(_high, at.y - 0.4, at.y + 0.4)
		_lie.z = _high - drawn
	var k := 1.0 - exp(-(5.0 if air else 14.0) * dt)
	_lie.x = lerpf(_lie.x, want.x, k)
	_lie.y = lerpf(_lie.y, want.y, k)
	_node.rotation = Vector3(-_lie.x, yaw, _lie.y)
	_node.position.y = _high

## He goes with the whole seat, not only its height: when the animal rears he leans with its back. Hero has set him upright on it this frame.
static func _leans() -> void:
	if _seat == null: return
	var f := Hero.it.fig
	var turn := _node.global_basis.orthonormalized()
	var now := seat_now()
	var tilt := (now.basis.orthonormalized() * turn.inverse()).orthonormalized()
	var size := f.scale
	var left := Vector3(cos(_node.rotation.y), 0, -sin(_node.rotation.y))
	f.basis = (Basis(left, -_lie.x * 0.6) * tilt * f.basis.orthonormalized()).scaled_local(size)      # on a slope he leans with it a little more than half way
	f.position = now.origin - f.basis.orthonormalized().y * (f.at.y * f.size)

## Where the seat is this very moment: out of the bone, for the node on it follows only as the picture is drawn.
static func seat_now() -> Transform3D:
	var on_it := Transform3D.IDENTITY
	var n := _seat
	while n and n != _node:
		if n is BoneAttachment3D and n.get_parent() is Skeleton3D:
			var sk: Skeleton3D = n.get_parent()
			return sk.global_transform * sk.get_bone_global_pose((n as BoneAttachment3D).bone_idx) * on_it
		on_it = n.transform * on_it
		n = n.get_parent() as Node3D
	return _seat.global_transform
