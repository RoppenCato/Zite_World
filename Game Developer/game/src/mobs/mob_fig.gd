class_name MobFig
extends Node3D
## How a mob is drawn and moved: one hand for Percy's models (models/mobs/<id>.glb: Skeleton3D and AnimationPlayer), the starter's beasts and people, and plain shapes for what is not made yet (stand_ins.gd). Owner: Curt.
##   goes(Vector2(speed, way), lift)     its feet: idle, walk, run at the pace it goes
##   one("hit", 0.4)                     a movement once, in so many seconds; hold: it stays in its last pose until free_one()
##   tell("attack2", 1.4, 0.5)           it draws back slowly and strikes at 1.4 s; 0.5: where in the movement the blow falls
##   keep("cast")                        goes on until keep("")
##   look(flash, fade, tint)  die(from)  nudge()  hides(true)  spot("hand_r")  has("attack2")
## A name it does not have goes to the nearest it has: LIKE.

const LIKE := {"attack2": ["attack"], "windup": ["warn", "attack"], "warn": ["call", "roar", "howl", "alert", "attack"], "cast": ["cast_loop", "idle"], "cast_go": ["cast_throw", "attack"], "skin": ["cast", "idle"],
	"run": ["trot", "walk"], "walk": ["float_go", "fly", "run", "idle"], "hit": [], "death": [], "idle": ["float_idle", "fly", "walk"], "fly": ["float_go", "run", "walk"]}

var K := {}
var dazed := false
var now := ""
var speed := 0.0
var aside := 0.0
var lift := 0.0
var phase := 0.0
var _one := {}               ## {clip, t, of, at (0: even), lands, hold}
var _kept := ""
var _kept_rate := 1.0
var _dead := false
var _nudge := 0.0
var _hidden := 0.0
var _hides := false

static func make(K_: Dictionary, rank: String) -> MobFig:
	var where: String = str(K_.get("folder", "bosses/" if K_.get("boss", false) else "mobs/")) + str(K_.model)
	var f: MobFig
	if Models.has(where): f = Glb.new(where)
	else: f = StandIns.make(K_)
	f.K = K_
	f.name = str(K_.id)
	f.set_meta("rank", rank)
	return f

# ---------------------------------------------------------------- for the kinds of figures

func _has(_clip: String) -> bool: return false
func _span(_clip: String) -> float: return 1.0
## The clip `n` at the part u of its length (0 to 1), gone over to in `fade` seconds; dt went by.
func _pose(_n: String, _u: float, _fade: float, _dt: float) -> void: pass
func look(_flash: float, _fade: float, _tint: Color) -> void: pass
func spot(_what: String) -> Variant: return null

# ---------------------------------------------------------------- what is asked of it

func has(n: String) -> bool: return _has(n)
func find(n: String) -> String:
	if _has(n): return n
	for q: String in LIKE.get(n, ["attack2", "attack"]):
		if _has(q): return q
	return ""

func goes(v: Vector2, up: float) -> void:
	speed = v.x
	aside = v.y
	lift = up

func one(n: String, secs: float, hold := false) -> void:
	var c := find(n)
	if c == "" or _dead: return
	_one = {"clip": c, "t": 0.0, "of": maxf(0.05, secs), "at": 0.0, "hold": hold, "new": true}

func tell(n: String, secs: float, lands := 0.45) -> void:
	var c := find(n)
	if c == "" or _dead: return
	_one = {"clip": c, "t": 0.0, "of": secs + maxf(0.3, _span(c) * (1.0 - lands)), "at": secs, "lands": lands, "hold": false, "new": true}

func free_one() -> void:
	_one = {}
	_kept = ""
func keep(n: String, rate := 1.0) -> void:
	_kept = find(n) if n != "" else ""
	_kept_rate = rate
	if n != "" and not _one.is_empty() and _one.hold: _one = {}
func nudge() -> void: _nudge = 1.0
func hides(on: bool) -> void: _hides = on

func die(_from: Vector3) -> void:
	_kept = ""
	_one = {}
	one("death", minf(1.6, _span("death")) if _has("death") else 0.7, true)
	_dead = true

# ---------------------------------------------------------------- one frame

func step(dt: float) -> void:
	_nudge = maxf(0.0, _nudge - dt * 5.0)
	_hidden = move_toward(_hidden, 1.0 if _hides else 0.0, dt * 3.0)
	if not _one.is_empty():
		var o := _one
		o.t += dt
		var u: float = o.t / o.of
		if o.at > 0.0:      # slowly back, and then quickly
			var a: float = o.lands
			if o.t < o.at: u = a * (0.72 * smoothstep(0.0, 1.0, o.t / maxf(0.01, o.at - 0.16)) + 0.28 * clampf((o.t - o.at + 0.16) / 0.16, 0.0, 1.0))
			else: u = a + (1.0 - a) * (o.t - o.at) / maxf(0.05, o.of - o.at)
		_pose(o.clip, clampf(u, 0.0, 0.999), 0.1 if o.at == 0.0 else 0.18, dt)
		if u >= 1.0 and not o.hold: _one = {}
		return
	if _kept != "":
		phase = fposmod(phase + dt * _kept_rate / _span(_kept), 1.0)
		_pose(_kept, phase, 0.16, dt)
		return
	if dazed or speed < 0.25:
		var c := find("dazed") if dazed and _has("dazed") else find("idle")
		phase = fposmod(phase + dt / maxf(0.2, _span(c)), 1.0)
		_pose(c, phase, 0.22, dt)
		return
	var paces: Array = K.get("paces", [1.4, 4.8])
	var s: float = speed / maxf(0.2, K.scale)
	var runs := s > (float(paces[0]) + float(paces[1])) * 0.45 and _has("run")
	var n := "run" if runs else find("walk")
	var rate := clampf(s / maxf(0.1, float(paces[1 if runs else 0])), 0.45, 2.2)
	if absf(aside) > 2.0: rate = -rate      # it steps back
	phase = fposmod(phase + dt * rate / maxf(0.1, _span(n)), 1.0)
	_pose(n, phase, 0.18, dt)

# ---------------------------------------------------------------- Percy's models

class Glb extends MobFig:
	var ap: AnimationPlayer
	var meshes: Array[MeshInstance3D] = []
	var sk: Skeleton3D
	var spots := {}
	var _was := [-1.0, -1.0, Color.WHITE]
	const ROUND := ["idle", "walk", "run", "trot", "cast", "fly", "float_idle", "float_go", "dazed", "hang", "swim"]      ## these go round (their last pose passes into the first); so does whatever keep() is asked for
	const BONES := {"hand_r": ["hand_r", "HandR", "RightHand", "hand.R", "claw_r", "arm_r"], "hand_l": ["hand_l", "HandL", "LeftHand", "hand.L", "claw_l", "arm_l"], "mouth": ["mouth", "jaw", "Jaw", "head", "Head"], "weapon": ["tip", "weapon", "hand_r", "RightHand", "HandR"], "chest": ["chest", "Spine2", "spine2", "body"]}
	func _init(id: String) -> void:
		var n := Models.make(id, "figure")
		add_child(n)
		for q: Node in n.find_children("*", "", true, false):
			if q is AnimationPlayer and ap == null: ap = q
			elif q is Skeleton3D and sk == null: sk = q
			elif q is MeshInstance3D: meshes.append(q)
		if ap:
			ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
			for a in ap.get_animation_list():
				if a in ROUND or a.ends_with("_loop"): ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	func keep(n: String, rate := 1.0) -> void:
		super.keep(n, rate)
		if _kept != "": ap.get_animation(_kept).loop_mode = Animation.LOOP_LINEAR
	func _has(c: String) -> bool: return ap != null and ap.has_animation(c)
	func _span(c: String) -> float: return maxf(0.05, ap.get_animation(c).length) if _has(c) else 1.0
	func _pose(n: String, u: float, fade: float, dt: float) -> void:
		if not _has(n): return
		if n != now or _one.get("new", false):
			_one.erase("new")
			ap.play(n, fade)
			now = n
		var l := _span(n)
		var to := u * l if ap.get_animation(n).loop_mode == Animation.LOOP_LINEAR else clampf(u * l, 0.0, l - 0.01)
		ap.seek(maxf(0.0, to - dt), false)
		ap.advance(dt)
	func look(flash: float, fade: float, tint: Color) -> void:
		if absf(flash - _was[0]) < 0.01 and absf(fade - _was[1]) < 0.01 and tint == _was[2]: return
		_was = [flash, fade, tint]
		for m in meshes:
			m.set_instance_shader_parameter("flash", flash)
			m.set_instance_shader_parameter("fade", fade)
			m.set_instance_shader_parameter("tint", tint)
	func spot(what: String) -> Variant:
		if not spots.has(what):
			spots[what] = null
			var n := find_child(what, true, false)
			if n is Node3D: spots[what] = n
			elif what == "weapon":
				var w := find_child("tip*", true, false)
				if w is Node3D: spots[what] = w
			if spots[what] == null and sk:
				for b: String in BONES.get(what, [what]):
					var i := sk.find_bone(b)
					if i >= 0:
						spots[what] = i
						break
		var s: Variant = spots[what]
		if s is Node3D: return (s as Node3D).global_position
		if s is int: return sk.global_transform * sk.get_bone_global_pose(s).origin
		return null

# ---------------------------------------------------------------- the starter's people and beasts, until the models come

class Old extends MobFig:
	var f: Fig
	const NAMES := {"attack": ["attack", "attack1"], "attack2": ["attack2", "overhead"], "cast": ["bless", "listen"], "cast_go": ["overhead"], "shoot": ["bow_shoot"], "draw": ["bow_draw"], "windup": ["windup", "howl"], "warn": ["howl", "windup"], "hit": ["hit"]}
	func _name(n: String) -> String:
		for q: String in NAMES.get(n, [n]): if f.has_clip(q): return q
		return ""
	func _init(fig_: Fig) -> void:
		f = fig_
		add_child(f)
	func _has(c: String) -> bool: return _name(c) != ""
	func _span(c: String) -> float: return maxf(0.05, f.span(_name(c)))
	func _pose(n: String, u: float, fade: float, dt: float) -> void:
		now = n
		f.play_at(_name(n), u, fade)
		f.tick(dt)
	func look(flash: float, fade: float, tint: Color) -> void:
		f.flash(flash * 0.6)
		f.melt(fade)
	func spot(what: String) -> Variant:
		var b: String = {"hand_r": "RightHand", "hand_l": "LeftHand", "weapon": "RightHand", "mouth": "Head" if f.S.at.has("Head") else "head", "chest": "Spine2" if f.S.at.has("Spine2") else "chest"}.get(what, "")
		return f.bone(b).origin if f.S.at.has(b) else null
