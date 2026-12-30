class_name Mounts
extends RefCounted
## Riding. Owner: Dale; called through Folk.mount(id) (on, or off again), Folk.riding(). Which there are: ALL (name, level, price, speed: data/goods.json); bought at the stables in Aurenhal (trade.gd), the last one is King Zithrael's gift.
## He is on in GETS seconds, never in battle, off at once: by the key, by an ability, in deep water. While he rides this moves him: the same keys and the same ground as on foot, at RUN times the mount's share, with a little weight in it.
## **Numbers to turn:** RUN (his own run, which the share multiplies), PULL (how soon it is at full speed), TURN, JUMP.
## Until game/models/mounts/<id>.glb is there the starter's deer carries him.

const ALL := {
	"mount_moonstag": {"seat": 1.62, "hue": "8fa8ff", "tall": 1.55},
	"mount_emberlion": {"seat": 1.74, "hue": "ff9a4a", "tall": 1.7},
	"mount_starwyrm": {"seat": 1.92, "hue": "c08aff", "tall": 1.9}}
const GETS := 1.2
const RUN := 5.4
const PULL := 7.0
const TURN := 9.0
const JUMP := 7.6
const G := 17.6
const BACK := 0.16               ## and so far behind its middle he sits
const SITS := 0.50               ## how high his hips are over his feet's level in the movement he sits with

static var owned := {}
static var on := ""
static var _root: Node3D
static var _node: Node3D
static var _fig: Fig
static var _anim: AnimationPlayer
static var _seat: Node3D
static var _p := Vector3.ZERO        ## the mount's feet
static var _v := Vector2.ZERO        ## its speed over the ground
static var _up := 0.0
static var _air := false
static var _yaw := 0.0
static var _drawn := 0.0
static var _gait := ""
static var _hears := false
static var _step := 0.0

static func start(root: Node3D) -> void:
	_root = root
	owned = {}
	on = ""
	_node = null
	if _hears: return
	_hears = true
	var b := Bus.it
	b.used.connect(func(_id: String) -> void: off())
	b.cast_began.connect(func(u: Unit, _id: String, _s: float) -> void: if u == Combat.hero: off())
	b.felled.connect(func(u: Unit, _by: Unit) -> void: if u != null and u.id == "zithrael": _his("mount_starwyrm", "The Starwyrm is free, and has decided to stay with you"))
	b.got.connect(func(i: Dictionary, _n: int) -> void: if i.get("kind", "") == "mount": _out_of_bag.call_deferred(i.id))

static func row(id: String) -> Dictionary: return Data.table("goods").get(id, {})
static func pace(id: String) -> float: return 1.0 + float(row(id).get("speed", 0.6))

## His from now on, and on the bar where there is room.
static func _his(id: String, say := "") -> void:
	if owned.has(id): return
	owned[id] = true
	var i := Sheet.bar.find("", 12)
	if i >= 0 and not "mount:" + id in Sheet.bar: Sheet.set_bar(i, "mount:" + id)
	Ui.say(say if say else "%s is yours" % row(id).name)

## A mount does not live in a bag.
static func _out_of_bag(id: String) -> void:
	Sheet.take(id)
	_his(id)

static func buy(w: Dictionary) -> String:
	var id: String = w.mount
	if owned.has(id): return Trade._no("He is yours already")
	if Sheet.level < int(row(id).level): return Trade._no("Needs level %d" % int(row(id).level))
	if Sheet.coins < int(w.cost): return Trade._no("Not enough coins")
	Sheet.gain_coins(-int(w.cost))
	_his(id)
	w.why = "He is yours already"
	Snd.play("ui_buy")
	return ""

## The best he has.
static func best() -> String:
	var b := ""
	for id: String in ALL: if owned.has(id): b = id
	return b

static func mount(id := "") -> void:
	if on != "": return off()
	if id == "" or id == "any": id = best()
	if id == "" or not owned.has(id):
		Bus.it.refused.emit("You have nothing to ride. They sell mounts at the stables in Aurenhal")
		return
	if Combat.hero and Combat.hero.in_fight:
		Bus.it.refused.emit("Not while you are fighting")
		return
	Casting.begin("mount", row(id).name, GETS, _get_on.bind(id))

static func _get_on(id: String) -> void:
	var h := Hero.it
	on = id
	_p = h.at
	_yaw = h.yaw
	_v = Vector2.ZERO
	_up = 0.0
	_air = false
	_drawn = _p.y
	_gait = ""
	_make(id)
	Fx.play("mount_up", {"at": _p, "unit": Combat.hero, "tint": Color(ALL[id].hue)})
	Snd.play("mount_up")
	_sit()
	Bus.it.mounted.emit(id)

static func off() -> void:
	if on == "": return
	on = ""
	Snd.play("mount_down")
	if is_instance_valid(_node): _node.queue_free()
	_node = null
	_fig = null
	_anim = null
	_seat = null
	var h := Hero.it
	h.fixed = null
	h.place(_p, _yaw)
	Bus.it.mounted.emit("")

static func _make(id: String) -> void:
	_node = Node3D.new()
	_root.add_child(_node)
	_node.top_level = true
	var m := "mounts/" + id
	if Models.has(m):
		var s: Node3D = load("res://models/%s.glb" % m).instantiate()
		_seat = s.find_child("seat", true, false)
		if s.has_meta("own"):
			s.free()
			_seat = null
			_fig = Fig.beast(m)
			_node.add_child(_fig)
		else:
			Look.lay(s, "figure")
			_node.add_child(s)
			_anim = s.find_child("AnimationPlayer", true, false)
	else:
		_fig = Fig.beast("deer")
		_fig.scale = Vector3.ONE * float(ALL[id].tall)
		_fig.size = float(ALL[id].tall)
		for p: String in _fig.parts: _fig.tint(p, Color(ALL[id].hue).lerp(Color.WHITE, 0.25))
		_node.add_child(_fig)
	var motes := Glow.motes(Color(ALL[id].hue), 0.7, 1.7, 14)
	_node.add_child(motes)
	Glow.much(motes, 0.7)

## Riding, one frame.
static func tick(dt: float) -> void:
	if on == "": return
	var h := Hero.it
	if h.down or h.fixed == null: return off()
	var I: Hands = Main.it.hands
	if I.dodge or I.strike:
		I.dodge = false
	var eye: float = Main.it.view.yaw
	var push := minf(1.0, I.run.length())
	var most := RUN * pace(on) * (0.35 if I.walk else 1.0)
	var want := Vector2.ZERO
	if push > 0.05: want = (Vector2(sin(eye), cos(eye)) * I.run.y + Vector2(-cos(eye), sin(eye)) * I.run.x).normalized() * most * push
	var g0 := World.height(_p.x, _p.z)
	var wet := World.water(_p.x, _p.z) - g0
	if wet > 1.15 and _p.y < g0 + 0.5: return off()      # it does not swim
	if wet > 0.4: want *= 0.65
	if not _air: _v += (want - _v) * (1.0 - exp(-PULL * dt))
	if _v.length() < 0.05 and push < 0.05: _v = Vector2.ZERO
	if _v.length() > 0.3: _yaw = wrapf(_yaw + angle_difference(_yaw, atan2(_v.x, _v.y)) * (1.0 - exp(-TURN * dt)), -PI, PI)
	# where it goes, in steps no longer than a hand
	var far := _v.length() * dt
	var n := maxi(1, ceili(far / 0.2))
	for i in n:
		var to := World.push(Vector3(_p.x + _v.x * dt / n, _p.y, _p.z + _v.y * dt / n), 0.55)
		var run := Vector2(to.x - _p.x, to.z - _p.z).length()
		var up := World.height(to.x, to.z) - World.height(_p.x, _p.z)
		if not _air and run > 1e-5 and up > run * 1.5 and up > 0.02:      # too steep
			_v *= 0.7
			break
		_p.x = to.x
		_p.z = to.z
	var fl := World.floor_at(_p.x, _p.z, _p.y + 0.4)
	if I.jump and not _air:
		_up = JUMP
		_air = true
		Snd.play("jump", 0.7)
	I.jump = false
	if _air:
		_up -= G * dt
		_p.y += _up * dt
		if _p.y <= fl:
			_p.y = fl
			_air = false
			Snd.foot("grass", 0.8)
	elif _p.y - fl > 0.7:
		_air = true
		_up = 0.0
	else: _p.y = fl
	_hoofs(dt)
	_sit()
	_show(dt)

static func _hoofs(dt: float) -> void:
	var v := _v.length()
	if _air or v < 1.0: return
	_step += v * dt
	if _step > (1.5 if v > 4.0 else 0.9):
		_step = 0.0
		Snd.foot("grass", clampf(v / 9.0, 0.3, 0.8))

## Him in the saddle: Hero.fixed.
static func _sit() -> void:
	var h := Hero.it
	var v := _v.length()
	var clip := "ride_run" if v > 2.0 else "ride_idle"
	var rides := h.fig != null and h.fig.has_clip(clip)
	var seat := float(ALL[on].seat)
	var bob := (0.0 if _air else 0.045 * sin(Main.it.clock * 13.0) * clampf(v / 8.0, 0.0, 1.0))
	h.fixed = {"x": _p.x - sin(_yaw) * BACK, "y": _p.y + seat - (0.0 if rides else SITS) + bob, "z": _p.z - cos(_yaw) * BACK, "yaw": _yaw, "clip": clip if rides else "sit", "rate": clampf(v / 8.0, 0.6, 1.5) if clip == "ride_run" else 1.0, "tilt": clampf(v * 0.012, 0.0, 0.12), "k": 9.0}
	if Combat.hero: Combat.hero.at = _p

## The mount is drawn where he is drawn: he was moved before this (Main.step), so both are of the same frame.
static func _show(dt: float) -> void:
	var h := Hero.it
	var v := _v.length()
	_drawn = lerpf(_drawn, _p.y, 1.0 - exp(-24.0 * dt)) if not _air else _p.y
	var at := Vector3(_p.x, _drawn, _p.z)
	h.at = Vector3(h.fixed.x, h.fixed.y + _drawn - _p.y, h.fixed.z)
	h.yaw = _yaw
	h.position = h.at
	if h.fig: 
		h.fig.position = h.at
		h.fig.rotation.y = _yaw
	_node.position = at
	_node.rotation.y = _yaw
	if _anim:
		var n := "jump" if _air and _anim.has_animation("jump") else "run" if v > 4.0 else "walk" if v > 0.3 else "idle"
		if _gait != n:
			_gait = n
			_anim.play(n, 0.18)
		_anim.speed_scale = clampf(v / 8.0, 0.7, 1.6) if n == "run" else clampf(v / 1.8, 0.6, 1.6) if n == "walk" else 1.0
		if _seat: 
			h.at.y = _seat.global_position.y
			h.fig.position.y = h.at.y
	elif _fig:
		var P := Paws.of(_fig)
		var n := "run" if v > 3.2 else "walk" if v > 0.25 else "idle"
		_fig.low.mix(n, 1.0 if n == "idle" else 0.0, dt, 9.0)
		if n != "idle": P.gait(n, v, dt)
		_fig.low.advance(dt)
		_fig.sample()
		P.ask()
		P.pos = at
		P.yaw = _yaw
		P.v = v
		P.free = _air
		P.after(dt)
		_fig.write()
