class_name Man
extends RefCounted
## The other people's bodies: they move as the hero does, through src/body/body.gd: feet that stand and step, a chest that turns, a head that looks, hands led to a place.
## `fighter` picks a pose from what a man with a weapon is about (src/foe.gd), `folk` is for people at peace: they stand, walk, sit and talk. The tables they go by: src/body/ways.gd.
## For anything else of your own:
##
##   var m := Man.of(fig)
##   m.ask()                       # forgets what was asked last frame
##   m.p = Vector3(x, y, z); m.yaw = a; m.go = 1.4       # where he is, the way he faces, how fast he goes (m.side: aside)
##   m.clip = "listen"             # a movement instead of his own standing and going; m.pose, m.look, m.reach_r ... as below
##   m.tick(dt)                    # sets the figure where he is and lays it all on

const NEAR := 38.0               ## so far off he goes by his movements alone
const CLOAK := 25.0              ## so far off a cloak swings
const GAITS := ["walk", "jog", "run"]

var f: Fig
var body: Body
var hang: Hang
var pace: Dictionary             ## of walk, jog and run: how fast the ground goes under a standing foot (v), and where in it the left foot is furthest before him (ph)

# ---- what is asked of him this frame
var p := Vector3.ZERO
var yaw := 0.0
var go := 0.0                    ## metres a second before him,
var side := 0.0                  ## and to his left
var floor_at := Callable()       ## the ground's height at (x, z); none: the land and what is built on it
var clip := ""                   ## a movement instead of his own
var rate := 1.0
var at := -1.0                   ## and where in it he stands, 0 to 1
var k := -1.0                    ## how fast he goes over into it
var pose: Body.Pose              ## a pose laid over it
var pose_k := 0.0                ## its own easing, when it is another than the pose's
var look: Variant = null         ## what he looks at (a Vector3), or nothing
var reach_r := {}                ## hands led (src/body.gd)
var reach_l := {}
var aside := false               ## his left hand goes there though his stroke has a place for it
var rigid := false               ## he sits, lies or falls: the figure as the movement has it
var lunge := false               ## his feet go with the blow
var tilt := 0.0
var roll := 0.0
var bow := 0.0                   ## bent forward
var nod := 0.0
var twist := 0.0
var pitch := 0.0
var spread := 0.0                ## his arms from his sides
var puff := 1.0                  ## how hard he breathes
var dy := 0.0
var feet := Vector3.ZERO         ## his feet set further out and up than his movement has them (src/body.gd): a seat lower than a bench
var far := false                 ## his movements alone will do
var laden := 1.0                 ## how freely the shield on his arm goes with him (Body.laden)

# ---- what goes on in him
var gait := 0.0
var life := 0.0
var _off := 0.0
var _leg := 0.0
var _lean := 0.0
var _wing := 0.0
var _v0 := 0.0
var _going := false
var _begun := false
var _apart := true
var _shown := Body.Pose.new()

static func of(fig: Fig) -> Man:
	return fig.man if fig.man else Man.new(fig)

func _init(fig: Fig) -> void:
	f = fig
	f.man = self
	f.top_level = true
	body = Body.new(f)
	f.body = body
	hang = Hang.new(f)
	hang.between = true
	hang.sleeve = 0.045
	hang.weight = 0.6
	pace = _paces(f.S)
	life = randf() * 100.0

static var _pace := {}
## Read out of the movements themselves, once for each file.
static func _paces(S: Fig.Src) -> Dictionary:
	if _pace.has(S.name): return _pace[S.name]
	var o := {}
	for n: String in GAITS:
		if not S.clips.has(n): continue
		var c: Fig.Clip = S.clips[n]
		var N := 48
		var L: Array[Vector2] = []
		var low := 1e9
		for i in N:
			var j := int(i / float(N) * (c.n - 1)) * S.own
			var t := Transform3D(_turn(c.q[j]), c.p[int(i / float(N) * (c.n - 1))])
			for b in [Body.L_THIGH, Body.L_SHIN, Body.L_FOOT]: t = t * Transform3D(_turn(c.q[j + b]), S.rest[b].origin)
			L.append(Vector2(t.origin.y, t.origin.z))
			low = minf(low, t.origin.y)
		var best := 0
		var v := 0.0
		var m := 0
		for i in N:
			if L[i].y > L[best].y: best = i
			var b := L[(i + 1) % N]
			if L[i].x < low + 0.03 and b.x < low + 0.03 and b.y < L[i].y:
				v += (L[i].y - b.y) * N / c.t
				m += 1
		o[n] = {"ph": best / float(N), "v": v / m if m else 1.4, "t": c.t}
	_pace[S.name] = o
	return o

static func _turn(v: Vector4) -> Basis:
	return Basis(Quaternion(v.x, v.y, v.z, v.w).normalized())

## The ground others than a village's own stand on.
static func ground(x: float, z: float) -> float:
	return World.height(x, z)

func ask() -> void:
	go = 0.0
	side = 0.0
	clip = ""
	rate = 1.0
	at = -1.0
	k = -1.0
	pose = null
	pose_k = 0.0
	look = null
	reach_r = {}
	reach_l = {}
	aside = false
	rigid = false
	lunge = false
	tilt = 0.0
	roll = 0.0
	bow = 0.0
	nod = 0.0
	twist = 0.0
	pitch = 0.0
	spread = 0.0
	puff = 1.0
	dy = 0.0
	feet = Vector3.ZERO
	far = false
	laden = 1.0

## A stroke at u of it, as the pose asked for.
func track(T: Body.Track, u: float, kb: float, kh: float, kin: float, head := -1.0) -> void:
	var P := _shown
	P.track = T
	P.u = u
	P.k = kb
	P.kh = kh
	P.kin = kin
	P.head = 1.0 if T.has_hd else head
	pose = P
	pose_k = 0.0

func tick(dt: float) -> void:
	life += dt
	if not _begun:   # he is there from the first picture on, not on his way from how he was made
		_begun = true
		tick(1.0)
		tick(1.0)
	var v := Vector2(go, side).length()
	# the way his legs go beside the way he faces: the hips take what they can of it, the legs the rest; and backwards they go backwards
	var a := atan2(side, go) if v > 0.12 else 0.0
	var back := absf(a) > 1.8
	if back: a = wrapf(a + PI, -PI, PI)
	var off := clampf(a, -0.785, 0.785)
	_off = Hero.toward(_off, off, 9.0, dt)
	_leg = Hero.toward(_leg, a - off, 9.0, dt)
	var push := clampf((go - _v0) / maxf(dt, 1e-4), -14.0, 14.0)
	_v0 = go
	_lean = Hero.toward(_lean, 0.0 if rigid else clampf(push * 0.010 + (0.08 if go > 4.0 else 0.0), -0.12, 0.2), 6.0, dt)
	f.position = p
	f.rotation = Vector3(tilt, yaw + _off, roll)
	# his movements
	var n := clip
	var r := rate
	if n == "":
		n = "idle" if v < 0.15 else "walk" if v < 2.5 or not pace.has("jog") else "jog" if v < 4.7 or not pace.has("run") else "run"
		r = 0.8 if n == "idle" else v / (float(pace[n].v) * f.size) * (-1.0 if back else 1.0)
	var L := f.low
	var stepping: bool = clip == "" and pace.has(n)
	if stepping:
		if not _going: gait = 0.5 if back else 0.28
		gait = fposmod(gait + r * dt / float(pace[n].t), 1.0)
	_going = stepping
	L.mix(n, r, dt, k if k > 0.0 else 9.0 if stepping else 6.0)
	for x in L.live:   # one clock for the steps, so that one gait passes into another on the same foot
		if pace.has(x.clip.name): x.set_part(fposmod(gait + float(pace[x.clip.name].ph), 1.0))
	if at >= 0.0 and L.act(n): L.act(n).set_part(at)
	L.advance(dt)
	f.pale(dt)
	if f.parts.has("cloak"): _off_at_night()
	if not f.seen():
		_apart = true
		return
	f.sample()
	if f.parts.has("cloak") and stepping: _quiet_arms(0.7)
	if far:
		_apart = true
		if _swings: _cloak(dt, false)
		f.over = false
		f.write()
		return
	var B := body
	if _apart:   # he has been without: his feet start where they are
		_apart = false
		B.planted = 0.0
		B.foot_l.away = true
		B.foot_r.away = true
	f.over = true
	var still := v < 0.15 and not rigid
	_wing = Hero.toward(_wing, spread, 14.0, dt)
	B.clear()
	B.take(pose)
	if pose_k > 0.0: B.k = pose_k
	B.real = dt
	B.yaw = yaw
	B.off = _off
	B.leg = 0.0 if rigid else _leg
	B.stand = (still or lunge) and not rigid
	B.rigid = rigid
	B.calm = still and pose == null and n == "idle"
	B.still = still
	B.quick = 1.0 if lunge else 0.0
	B.lean = _lean + bow
	B.nod = nod
	B.look = look
	B.twist = twist
	B.pitch = pitch
	B.out = 8.0
	B.puff = puff
	B.poise = 1.0 if still and pose and pose.sway else 0.0
	B.wing = _wing
	B.dy = dy
	B.feet = feet
	B.gait = gait
	if stepping:
		B.step = n
		B.step_u = fposmod(gait + float(pace[n].ph), 1.0)
		if f.parts.has("cloak"): B.arms = 0.3
	B.one_hand = not f.held.has("arm")
	B.empty_l = B.one_hand and not f.held.has("L") and reach_l.is_empty()
	B.laden = 0.0 if B.one_hand else laden
	B.reach_r = reach_r
	B.reach_l = reach_l
	B.busy_l = aside
	if not rigid: B.floor_at = floor_at if floor_at.is_valid() else ground
	B.tick(dt)
	f.write()
	var eye := f.global_position.distance_squared_to(Fig.eye)
	if eye < 200.0: hang.swing_hair(dt)
	if eye < 200.0: hang.swing_soft(dt)
	if f.parts.has("cloak"): _cloak(dt, eye < CLOAK * CLOAK)

## Under a cloak the arms swing less as he goes: k of the way to where they hang in the middle of a step.
func _quiet_arms(k_: float) -> void: quiet(f, k_)

static func quiet(fig: Fig, k_: float) -> void:
	for i: int in [Body.L_ARM, Body.L_FORE, Body.R_ARM, Body.R_FORE]:
		fig.q[i] = fig.q[i].slerp(_hung(fig.S)[i], k_)

static var _hangs := {}
static func _hung(S: Fig.Src) -> Dictionary:
	if _hangs.has(S.name): return _hangs[S.name]
	var c: Fig.Clip = S.clips.walk
	var o := {}
	for i: int in [Body.L_ARM, Body.L_FORE, Body.R_ARM, Body.R_FORE]:
		var m := Vector4()
		for j in c.n:
			var v := c.q[j * S.own + i]
			m += v if v.dot(c.q[i]) >= 0.0 else -v
		o[i] = _turn(m.normalized()).get_rotation_quaternion()
	_hangs[S.name] = o
	return o

var _swings := false
var _since := 0.0

## Nobody sleeps in his cloak.
func _off_at_night() -> void:
	for n: String in ["cloak", "cloak_trim"]:
		if f.parts.has(n): (f.parts[n] as MeshInstance3D).visible = clip != "lie"

## A villager's cloak of wool: near the eye it swings as the hero's does, further off it stands as it was made.
func _cloak(dt: float, near: bool) -> void:
	if near:
		_since += dt        # 0.2 ms each time: at more than 90 frames a second every other one is enough
		if _since < 0.011 and _swings: return
		hang.swing_cape(_since, false)
		_since = 0.0
	elif _swings: hang.still_capes()
	_swings = near


# ---------------------------------------------------------------- people at peace

var _seed := randf() * 100.0
var _ways: Array = []
var _way := randi() % 9
var _leg_on := randi() % 2       ## the leg his weight is on
var _shift := 6.0
var _glance_t := 0.0
var _glance := Vector2.ZERO

## One of a village, this frame: fig is his figure, where and way where he stands and what he faces. o, all of it may be left out:
##   v: how fast he goes (move `where` yourself); talk: "says" or "hears"; who: a place he looks at; calling: a row of Ways.HANDS; clip, rate: a movement of his file ("sit", "sleep", "drink",
##   "tend", "sit_ground", "bless", "greet" ...); sits: true when that movement has him sit or lie; far: his movements alone will do
static func folk(fig: Fig, where: Vector3, way: float, dt: float, o := {}) -> void:
	var m := of(fig)
	if m._ways.is_empty():
		m._ways = Ways.HANDS.get(o.get("calling", ""), Ways.HANDS[""])
		if fig.parts.has("armsF"): m._ways = m._ways.map(func(w: String) -> String: return w + "F" if Ways.STANDS.has(w + "F") else w)      # as a woman is made
	m.ask()
	m.p = where
	m.yaw = way
	var v: float = o.get("v", 0.0)
	m.go = v
	m.far = o.get("far", false)
	# now and then he looks at something else
	m._glance_t -= dt
	if m._glance_t < 0.0:
		m._glance_t = 2.5 + randf() * 5.0
		m._glance = Vector2((randf() - 0.5) * (0.3 if randf() < 0.4 else 1.7), (randf() - 0.6) * 1.2)
	var sits: bool = o.get("sits", false)
	var a := way + m._glance.x * (0.5 if v > 0.1 else 1.0)
	m.look = o.who if o.get("who") != null else m.p + Vector3(sin(a) * 7.0, (1.1 if sits else 1.5) * fig.size + m._glance.y, cos(a) * 7.0)
	if o.has("clip") and v < 0.12:
		m.clip = o.clip
		m.rate = o.get("rate", 1.0)
		m.rigid = sits
	elif v < 0.12: m._stands(dt, m.life + m._seed, o.get("talk", ""))
	else: m.bow = 0.02
	m.tick(dt)

## He stands about: the weight goes from one leg to the other, and he speaks with his hands, now the one and now both, and lets them fall between.
func _stands(dt: float, t: float, talk: String) -> void:
	_shift -= dt
	if _shift < 0.0:
		_shift = 5.0 + randf() * 9.0
		_leg_on = 1 - _leg_on
		if randf() < 0.45: _way += 1
	var n: String = ("easy" if _way % 2 else "thumb") if talk == "says" else _ways[_way % _ways.size()]
	pose = Ways.STANDS[n][_leg_on]
	if talk == "says":
		var b := fposmod(t * 0.62, 1.0)
		var i := int(t * 0.62)
		var z := (i * 7919 % 13) / 13.0
		var a := 0.0 if z < 0.30 else sin(PI * minf(1.0, b * 1.25))
		var w := sin(t * 8.5) * 0.02
		if a > 0.08:
			pose = Ways.STANDS.easy[_leg_on]
			reach_r = {"p": Vector3(-0.25 + 0.05 * z, 0.96 + 0.26 * a + w, 0.24 + 0.16 * a), "y": Ways.PALM_R.y, "x": Ways.PALM_R.x, "k": 9.0, "e": Vector3(-0.7, -0.8, -0.2)}
			if z > 0.62: reach_l = {"p": Vector3(0.25 - 0.04 * z, 0.96 + 0.24 * a - w, 0.24 + 0.15 * a), "y": Ways.PALM_L.y, "x": Ways.PALM_L.x, "k": 9.0, "e": Vector3(0.7, -0.8, -0.2)}
		nod = 0.07 * sin(t * 5.2) * a
	elif talk: nod = 0.13 * maxf(0.0, sin(t * 7.5)) if sin(t * 0.9) > 0.72 else 0.0
