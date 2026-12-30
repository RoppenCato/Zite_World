class_name MobFig
extends Node3D
## How a mob is drawn and moved: one hand for Percy's models (models/mobs/<id>.glb: Skeleton3D and AnimationPlayer), the starter's beasts and people, and plain shapes for what is not made yet (stand_ins.gd). Owner: Curt.
##   goes(Vector2(speed, way), lift)     its feet: idle, walk, run at the pace it goes
##   one("hit", 0.4)                     a movement once, in so many seconds; hold: it stays in its last pose until free_one()
##   tell("attack2", 1.4)                it draws back slowly and strikes at 1.4 s
##   meets("leap", 0.45)                 the same at an even pace: a leap, a throw
##   breathes("fire_breath", 1.5, 2.6)   it draws back until 1.5 s, and what is held goes on for 2.6 s
##   through("three_swings", [0.8, 1.5], [0.61, 1.28])    these moments of the movement at those seconds: several blows in one
##   keep("cast")                        goes on until keep("")
##   holds("cast")                       up to where the hands are full and held there until let_go()
## When in a movement it happens stands in data/minds.json, `when`: seconds from its start by Percy's notes; [from, to] for what is held. Unsaid: at `lands` of its length.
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
var waits := ""              ## while it stands about it holds the first pose of this: Sekhar is a ruin in the sand, Ankhamet a closed coffin
var edge := false            ## a blow lights it round the edge only: it is so big that a white one would fill the picture
var flees := false           ## it runs for its life, and has a way of its own for that
var hop := -1.0              ## a slime: how far it is in its leap
var _one := {}               ## {clip, t, of, at (0: even), lands, hold}
var _kept := ""
var _kept_rate := 1.0
var _dead := false
var _nudge := 0.0
var _hidden := 0.0
var _hides := false
var form := ""               ## he has changed: his movements end in this, where there are such (Mawgrim's _4)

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
## Where its limbs are just now, each from here to there: what a pointer meets of it.
func limbs_now() -> Array: return [[global_position + Vector3(0, 0.3, 0), global_position + Vector3(0, maxf(0.4, float(K.get("tall", 1.0)) * (0.35 if _dead else 0.9)), 0)]]

# ---------------------------------------------------------------- what is asked of it

func has(n: String) -> bool: return _has(n)
func find(n: String) -> String:
	if form != "" and _has(n + form): return n + form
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

## [from, to] of what happens in it, in seconds; both the same for a blow. A movement whose length is no longer the one its moment was noted for (`of`) was made anew, and there every blow falls at .45 (Percy, AD).
func moment(c: String) -> Array:
	var plain := c.trim_suffix(form) if form != "" else c
	var w: Variant = (K.get("when", {}) as Dictionary).get(plain)
	if w != null and absf(float((K.get("of", {}) as Dictionary).get(plain, _span(c))) - _span(c)) > 0.04: w = null
	if w is Array: return [float(w[0]), float(w[1])]
	var a: float = float(w) if w != null else _span(c) * float(K.get("lands", 0.45))
	return [a, a]
## Whether the moment of this movement is known (from a time when it was as long as it is now).
func noted(c: String) -> bool:
	var plain := c.trim_suffix(form) if form != "" else c
	return (K.get("when", {}) as Dictionary).has(plain) and absf(float((K.get("of", {}) as Dictionary).get(plain, _span(c))) - _span(c)) <= 0.04
func long(n: String) -> float: return _span(find(n))
## The second at which the blow falls when it is played at its own pace.
func blow_at(n: String) -> float: return clampf(moment(find(n))[0], 0.05, long(n))

func tell(n: String, secs: float) -> void:
	var c := find(n)
	if c == "" or _dead: return
	var lands := clampf(float(moment(c)[0]) / _span(c), 0.05, 0.95)
	_one = {"clip": c, "t": 0.0, "of": secs + maxf(0.3, _span(c) * (1.0 - lands)), "at": secs, "lands": lands, "hold": false, "new": true}

func meets(n: String, secs: float) -> void:
	var c := find(n)
	if c != "": one(c, secs * _span(c) / maxf(0.05, moment(c)[0]))

func through(n: String, at_: Array, moments: Array) -> void:
	var c := find(n)
	if c == "" or _dead: return
	var x: Array = [0.0] + moments + [_span(c)]
	var y: Array = [0.0] + at_ + [float(at_[-1]) + maxf(0.3, _span(c) - float(moments[-1]))]
	_one = {"clip": c, "t": 0.0, "of": y[-1], "at": 0.0, "hold": false, "new": true, "x": x, "y": y}

func breathes(n: String, secs: float, lasts: float) -> bool:
	var c := find(n)
	var w := moment(c)
	if c == "" or w[1] <= w[0]: return false
	through(c, [secs, secs + lasts], w)
	return true

func holds(n: String) -> void:
	var c := find(n)
	if c == "" or _dead: return
	if not noted(c):
		keep(n)
		return
	var w := moment(c)
	if w[1] <= w[0]: w = [float(w[0]) * 0.72, float(w[0]) * 0.94]
	_kept = ""
	_one = {"clip": c, "t": 0.0, "of": _span(c), "at": 0.0, "hold": false, "new": true, "sway": w}
## Out of the ground again: from `from` on, and the blow at so many seconds.
func comes_up(n: String, secs: float, from: float, blow: float) -> void:
	var c := find(n)
	_one = {"clip": c, "t": 0.0, "of": secs + maxf(0.3, _span(c) - blow), "at": 0.0, "hold": false, "new": true, "x": [from, blow, _span(c)], "y": [0.0, secs, secs + maxf(0.3, _span(c) - blow)]}
## It hangs on and goes on with what is held, at once.
func hangs(n: String) -> bool:
	if not _has(n) or not noted(n): return false
	var w := moment(n)
	_kept = ""
	_one = {"clip": n, "t": w[0], "of": _span(n), "at": 0.0, "hold": false, "new": true, "sway": w}
	return true
func let_go() -> void:
	if _one.has("sway"):
		_one.erase("sway")
		return
	if _kept == "": return
	keep("")
	one("cast_go", 0.5)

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
	one("death", _span(find("death")) if find("death") != "" else 0.7, true)
	_dead = true

# ---------------------------------------------------------------- one frame

func step(dt: float) -> void:
	_nudge = maxf(0.0, _nudge - dt * 5.0)
	_hidden = move_toward(_hidden, 1.0 if _hides else 0.0, dt * 3.0)
	if not _one.is_empty():
		var o := _one
		o.t += dt
		var u: float = o.t / o.of
		if o.has("sway") and o.t > o.sway[0]:      # to and fro where the hands are full
			var a: float = o.sway[0]
			var l := maxf(0.02, float(o.sway[1]) - a)
			o.w = float(o.get("w", 0.0)) + dt * 0.6
			o.t = a + pingpong(o.w, l)
			u = o.t / o.of
		if o.has("x"):
			var i := 1
			while i < o.y.size() - 1 and o.t > o.y[i]: i += 1
			var k := clampf((o.t - o.y[i - 1]) / maxf(0.01, o.y[i] - o.y[i - 1]), 0.0, 1.0)
			if i == 1: k = 0.72 * smoothstep(0.0, 1.0, minf(1.0, k / 0.86)) + 0.28 * clampf((k - 0.86) / 0.14, 0.0, 1.0)
			u = lerpf(o.x[i - 1], o.x[i], k) / float(o.x[-1])
			if o.t >= o.of: u = 1.0
		elif o.at > 0.0:      # slowly back, and then quickly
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
	if waits != "" and speed < 0.25 and _has(waits):
		_pose(waits, 0.0, 0.3, dt)
		return
	if dazed or speed < 0.25:
		var c := find("dazed") if dazed and _has("dazed") else find("idle")
		phase = fposmod(phase + dt / maxf(0.2, _span(c)), 1.0)
		_pose(c, phase, 0.22, dt)
		return
	var s: float = speed / maxf(0.2, K.scale)
	if hop >= 0.0:      # it goes by leaps: its feet are on the ground when it stands, and nowhere else
		phase = hop
		_pose(find("run" if s > 2.2 else "walk"), phase, 0.12, dt)
		return
	var n := _gait(s)
	var rate := clampf(s / pace(n), 0.45, 2.4)
	if absf(aside) > 2.0: rate = -rate      # it steps back
	phase = fposmod(phase + dt * rate / maxf(0.1, _span(n)), 1.0)
	_pose(n, phase, 0.18, dt)

## The speed at which the feet of this movement hold still (data/mob_figures.json, measured by tools/mob_figures.py).
func pace(n: String) -> float:
	var F: Dictionary = K.get("feet", {})
	var c := n.trim_suffix(form) if form != "" else n
	if F.has(c): return maxf(0.1, float(F[c]))
	return maxf(0.1, float((K.get("paces", [1.4, 4.8]) as Array)[0 if c == "walk" else 1]))
## Of walk, trot and run the one that has to be hurried or slowed least; it does not change over for a little.
func _gait(s: float) -> String:
	if flees and _has("flee"): return "flee"
	var best := ""
	var least := 9.0
	for q: String in ["walk", "trot", "run"]:
		var c := q + form if form != "" and _has(q + form) else q
		if not _has(c): continue
		var e := absf(log(maxf(0.1, s) / pace(c))) - (0.2 if c == now else 0.0)
		if q == "walk" and s < 0.9 and form == "": e -= 1.0
		if e < least:
			least = e
			best = c
	return best if best != "" else find("walk")
## At what rate a movement that goes round must be played to go so fast.
func rate_for(n: String, metres: float) -> float:
	var c := find(n)
	return clampf(metres / maxf(0.2, K.scale) / pace(c), 0.7, 2.8) if (K.get("feet", {}) as Dictionary).has(c) else 1.6

# ---------------------------------------------------------------- Percy's models

class Glb extends MobFig:
	var ap: AnimationPlayer
	var meshes: Array[MeshInstance3D] = []
	var sk: Skeleton3D
	var spots := {}
	var _was := [-1.0, -1.0, Color.WHITE]
	const ROUND := ["idle", "walk", "run", "trot", "cast", "fly", "float_idle", "float_go", "dazed", "hang", "swim"]      ## these go round (their last pose passes into the first); so does whatever keep() is asked for
	const BONES := {"hand_r": ["hand_r", "HandR", "RightHand", "hand.R", "claw_r", "arm_r", "handR", "hand1R", "clawR", "haR", "hR", "mitR", "foreR"], "hand_l": ["hand_l", "HandL", "LeftHand", "hand.L", "claw_l", "arm_l", "handL", "hand1L", "clawL", "haL", "hL", "mitL", "foreL"], "mouth": ["mouth", "jaw", "Jaw", "head", "Head", "mouth_a", "jawL"], "weapon": ["tip", "weapon", "wand", "hand_r", "RightHand", "HandR", "handR", "hand1R", "clawR", "haR", "hR", "mitR", "sting"], "chest": ["chest", "Spine2", "spine2", "body"]}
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
			if edge: m.set_instance_shader_parameter("rim", Color(1, 1, 1, 1.0 + flash * 5.0))
			else: m.set_instance_shader_parameter("flash", flash)
			m.set_instance_shader_parameter("fade", fade)
			m.set_instance_shader_parameter("tint", tint)
	func limbs_now() -> Array:
		if sk == null: return super.limbs_now()
		var o := []
		var by := sk.global_transform
		for i in sk.get_bone_count():
			var up := sk.get_bone_parent(i)
			if up < 0: continue
			var p := by * sk.get_bone_global_pose(i).origin
			o.append([p if sk.get_bone_parent(up) < 0 else by * sk.get_bone_global_pose(up).origin, p])      # not from the root: that lies on the ground under it
		return o if not o.is_empty() else super.limbs_now()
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
			var by := (spots[what] as Node3D).get_parent() if spots[what] is Node3D else null
			var rel := Transform3D.IDENTITY
			if by: rel = (spots[what] as Node3D).transform
			while by is Node3D and by != self and not by is BoneAttachment3D:
				rel = (by as Node3D).transform * rel
				by = by.get_parent()
			if by is BoneAttachment3D and sk: spots[what] = [sk.find_bone((by as BoneAttachment3D).bone_name), rel]      # a mark on a bone: asked of the bone itself, for what hangs on it follows only when the picture is drawn
		var s: Variant = spots[what]
		if s is Node3D: return (s as Node3D).global_position
		if s is Array: return (sk.global_transform * sk.get_bone_global_pose(s[0]) * (s[1] as Transform3D)).origin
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
		f.flash(flash * (0.15 if edge else 0.6))
		f.melt(fade)
	func spot(what: String) -> Variant:
		var b: String = {"hand_r": "RightHand", "hand_l": "LeftHand", "weapon": "RightHand", "mouth": "Head" if f.S.at.has("Head") else "head", "chest": "Spine2" if f.S.at.has("Spine2") else "chest"}.get(what, "")
		return f.bone(b).origin if f.S.at.has(b) else null
