class_name Foe
extends Node3D
## One beast or one man who fights: where it is, what it is about, how it is struck and how it falls. What its kind is stands in data/foes.json (here K, whole and its own: it may be changed
## while it lives); what it thinks in src/foes.gd, which also makes it (`Foes.add`) and tells what one may do with it. How it is seen to move: src/body/man.gd and paws.gd.

const THROWN := 0.30       ## so long head and shoulders are carried off by a blow of his before they come back
const HOP := 0.55          ## seconds a leap back takes
const SNOUT := 0.92        ## so far before a boar's middle its snout is,
const DAZED := 1.5         ## and so long it stands and does not know where it is when it has run that into a tree or a stone
const FAR := 170.0         ## seen no further off than this

var kind := ""
var K: Dictionary          ## what it is: its row
var at := Vector3.ZERO     ## its feet
var yaw := 0.0
var hp := 1.0
var hp_max := 1.0
var d := 99.0              ## how far from him
var alive: bool:
	get: return hp > 0.0
var dead: bool:
	get: return hp <= 0.0
var name_: String:
	get: return K.name
var level: int:
	get: return int(K.level)

# ---- how it goes
var v := 0.0               ## how fast, the way it faces,
var sv := 0.0              ## and aside
var push := Vector3.ZERO   ## what a blow has thrown it
var side := 0.0
var way0 := 1.0
var want := 0.0
var go := 0.0
var home := Vector3.ZERO
var home_yaw := 0.0
var wade := 0.0            ## how deep the water is where it stands
var hop := 0.0             ## it springs back

# ---- what it is about
var st := "graze"          ## graze, rouse, close, wind, strike, rest; the boar's turn, warn, charge, gore, back; flee, scared; dead
var t := 1.0               ## how long that goes on yet
var wt := 1.0              ## how long its drawing back takes
var a := {}                ## the blow it is about
var kept := 0.0            ## so long its stroke has waited for its feet
var did := false
var lost := false          ## the blow that was to follow does not come
var cd := 0.0
var rest_more := 0.0
var saw := {}              ## the last blow of his it has answered with its shield
var grudge := 0.0          ## it has been struck, and comes however far off he is
var up := 0.0              ## its shield is up this long,
var no_up := 0.0           ## may not go up for this long,
var hangs := 0.6           ## and hangs so long before it goes up again of itself
var pz := 0.0              ## it stands the next light blow
var open := 0.0            ## it stands open: blows bite harder
var bal := 0.0             ## how far out of balance, 0 to 100
var warned := false
var hooked := false
var scrapes := 0
var dust := 0.0
var wary := 0.0            ## it has heard something, and listens
var eats := true
var wit := 0.0
var pack: Array = []
var still := false
var rng := RandomNumberGenerator.new()
var late := 0.0
var slowed := [1.0, 0.0]   ## goes and strikes at this share of its speed, for so many seconds

# ---- how it is seen
var fig: Fig
var shown := Vector3.ZERO
var size := 1.0
var one := {}              ## a movement over all others: {n: "hit" "death" "attack", t, d}
var gave := 0.0            ## a blow has just been taken on the shield
var glint := 0.0
var sq := 0.0              ## struck, it gives a little and springs back
var caught := 0.0          ## its blade has met his shield and is stopped there
var dazed := 0.0
var gone := 0.0            ## how long it has lain

var _caught_t := 0.0
var _bal_t := 0.0
var _flash := 0.0
var _way := Vector3.ZERO   ## the way it was last struck
var _thrown := Vector3.ZERO
var _thrown_t := 0.0
var _rock := Vector2.ZERO  ## how a blow has set it rocking: forward, aside
var _rock_v := Vector2.ZERO
var _drawn := 0.0
var _pit := 0.0
var _flat := 0.0
var _long := 0.0           ## how long what he holds is
var _rim: MeshInstance3D
var _by := {}              ## the last blow
var _dt := 0.0

func _init(kind_: String, at_: Vector3, o := {}) -> void:
	kind = kind_
	name = kind_
	rng.seed = int(at_.x * 13.0 + at_.z * 7.0) * 7919 + kind_.hash()
	K = Foes.row(kind_).duplicate(true).merged(o, true)
	if o.has("blows"): K.blows = o.blows.map(func(q: Dictionary) -> Dictionary: return Foes.BLOW.merged(q, true))
	for q: String in ["r", "len", "tall", "ring"]: K[q] *= float(K.size) if q != "ring" else maxf(1.0, K.size)
	size = K.size * (1.0 if K.man or K.boss else rng.randf_range(0.94, 1.06))
	hp_max = K.hp
	hp = hp_max
	home = o.get("home", at_)
	yaw = o.get("yaw", rng.randf() * TAU)
	home_yaw = yaw
	want = yaw
	pack = o.get("pack", [])
	if o.has("pack"): pack.append(self)
	still = o.get("still", false)
	t = 1.0 + rng.randf() * 3.0
	at = Vector3(at_.x, World.floor_at(at_.x, at_.z, at_.y + 0.5), at_.z)
	_drawn = at.y
	shown = at
	position = at
	rotation.y = yaw

## Its body, and a man's clothes. head, coat, over (more meshes of models/people.glb), wear (all of them, in place of these), coats (colours to draw from), tint: his coat, or a beast's hide.
func dress() -> void:
	if fig: fig.queue_free()
	if K.man:
		var i := absi(rng.randi())
		var head: String = K.get("head", ["head_m1", "head_m3", "head_m4", "head_m2"][i % 4])
		var coat: String = K.get("coat", "tunicB")
		var wear: Array = K.wear if K.has("wear") else [head, head + "_hair", coat, coat + "_trim", "arms", "trousers", "boots"] + K.get("over", [])
		var hues: Array = K.get("coats", ["7a5a40"])
		fig = Fig.person({"wear": wear, "arms": K.arms, "tall": K.size * (1.0 if K.boss else 0.98 + (i % 3) * 0.02),
			"tint": {coat: Color(K.tint if K.tint else hues[(i >> 2) % hues.size()]), "cloak": Color(K.get("cloak", "3c3a44")), "trousers": Color(["6b665c", "5c5040"][(i >> 3) % 2])}})
	else:
		fig = Fig.beast(K.body)
		if K.tint: for n: String in fig.parts: fig.tint(n, Color(K.tint))
	add_child(fig)

func calm() -> bool: return st == "graze"
func awake() -> bool: return alive and st != "graze"

func set_about(what: String, secs := 0.0) -> void:
	st = what
	t = secs

func calm_down() -> void:
	set_about("graze", 1.5)
	a = {}
	up = 0.0
	side = 0.0
	go = 0.0

## It comes for him from wherever it is, and does not give up.
func hunt() -> void:
	grudge = 1e6
	if K.mind == "hunter": set_about("rouse", 0.65)
	else: set_about("turn", 0.55)

## The rest of its pack hear it.
func wake() -> void:
	for b: Variant in pack:
		if is_instance_valid(b) and b != self and b.alive and b.st == "graze": b.set_about("rouse", 0.3 + b.rng.randf() * 0.6)

# ---------------------------------------------------------------- what may be done with it (a skill, a trap)

func stagger(s := 1.7) -> void:
	set_about("rest", s)
	v = 0.0
	a = {}
	one = {"n": "hit", "t": 0.0, "d": minf(1.3, s * 0.8) if K.man else 0.5, "far": s > 1.0}

## It stands and does not know where it is.
func stun(s: float) -> void:
	if not alive or s <= 0.0: return
	up = 0.0
	no_up = maxf(no_up, s)
	stagger(s * (0.5 if K.boss else 1.0))
	dazed = t

## It goes and strikes at so much of its speed, for so long: 0.5 is half.
func slow(share: float, s: float) -> void: slowed = [clampf(share, 0.05, 1.0), s]

## Thrown some metres.
func shove(way: Vector3, metres: float) -> void: push += Vector3(way.x, 0, way.z).normalized() * metres * 6.0 * (0.4 if K.boss else 1.0)

## It runs from him for so long, and comes again.
func scare(s: float) -> void:
	if not alive or K.boss: return
	a = {}
	set_about("scared", s)

func flee(from: Vector3) -> void:
	if st != "flee": Snd.at(K.voice, at, 0.35, 1.15)
	set_about("flee", 4.0 + rng.randf() * 2.0)
	want = atan2(at.x - from.x, at.z - from.z) + (rng.randf() - 0.5) * 0.5

func blink() -> void: _flash = 0.11

# ---------------------------------------------------------------- struck

## Struck. from: where the blow came from; hard: how it throws it (1 a common blow, 1.5 and over a heavy one). Tells how it went: "held" (by its shield), "hit" or "dead".
## o: him (by his hand), how ("light" "heavy" "arrow" "skill" ...), weapon, sly (a shield may take it, and it may find it unawares), along (the way the blade went), crush, hook, reckoned (Fight.his is not asked).
func hurt(n: float, from: Vector3, hard := 1.0, o := {}) -> String:
	if not alive: return ""
	var u := Vector3(at.x - from.x, 0.0, at.z - from.z)
	u = u.normalized() if u.length() > 0.01 else Vector3(sin(yaw), 0.0, cos(yaw))
	if o.has("sly") and K.block > 0.0 and Foes.behind(self, from):
		_on_shield(u, hard)
		# nothing of the blow comes through, but some weapons are made to be rid of a shield: weight tires the arm behind it, and a hook has its rim
		if o.has("crush") and bal_up(o.crush): Fight.slow("break")
		if o.has("hook") and rng.randf() < 0.5:
			up = 0.0
			no_up = o.hook
			open = maxf(open, 0.5)
			push -= u * 2.4
		return "held"
	var unaware := calm()
	if o.has("sly") and unaware: n *= 1.7
	if o.has("him"):
		if Fight.his.is_valid() and not o.has("reckoned"): n = Fight.his.call(n, self, o.merged({"unaware": unaware}, true))
		Hero.it.struck.emit(self, n)
	_by = {"him": o.has("him"), "how": o.get("how", ""), "weapon": o.get("weapon", "")}
	hp -= n
	if o.has("him"): Fight.tally.dealt += n
	grudge = maxf(grudge, 12.0)
	_flash = 0.11
	sq = 1.0
	_way = u
	# a blade takes head and shoulders with it the way it goes, and he has to step after them; a thrust and a push go straight back
	var w := u
	var by := Vector3.ZERO
	if o.has("along"):
		by = Vector3(o.along.x, 0.0, o.along.z)
		by -= u * by.dot(u)
		if by.length() > 0.2: by = by.normalized()
		w = (u * 0.55 + by).normalized()
	push += (u + by * Fight.FEEL.aside).normalized() * Fight.FEEL.throw * maxf(Fight.FEEL.throw_least, hard) * (0.5 if K.boss else 1.0)
	# the blow rocks it over the way it goes
	var q := atan2(w.x, w.z) - yaw
	_rock_v += Vector2(cos(q) * 1.0, -sin(q) * 1.4) * maxf(1.2, hard)
	fig.struck(w, hard)
	if o.has("him"):
		_thrown = w * (1.0 if hard < 1.5 else 1.35)
		_thrown_t = THROWN
	Bits.burst("blood", at + Vector3(0, K.tall * 0.65, 0), int(7 + 6 * minf(2.0, hard)), 0.0, 0.8 + 0.25 * hard, u * (1.2 + 1.3 * hard))
	if Bits.under(at) == "water": Bits.splash(at.x, at.z, 0.22 * hard)      # his legs plough it up
	if hp <= 0.0:
		_die(u, hard)
		return "dead"
	Snd.at(K.voice, at, 0.9)
	match K.mind:
		"shy":
			flee(from)
			_jerk(0.22)
		"charger": _answer_boar(hard)
		_: _answer(hard, unaware)
	return "hit"

## His blow met nothing: it draws him a step after it, head first.
func overreach(u: Vector3) -> void:
	if not alive: return
	lost = true
	push += u * 2.6
	_rock_v += Vector2(1.6, 0.0)
	if K.man:
		_thrown = u * 1.2
		_thrown_t = THROWN

## Head and shoulders go on the way the blade took them, longer than the body's own spring would let them (Body.jolt), and come back.
func _carried(dt: float) -> void:
	if _thrown_t <= 0.0: return
	_thrown_t -= dt
	if not alive or fig.man == null: return
	var B: Body = fig.man.body
	var to := Basis(Vector3.UP, yaw).inverse() * _thrown
	var k := 260.0 * dt * smoothstep(0.0, 0.5, _thrown_t / THROWN)
	B.jolt_v += Vector3(to.z * 0.80, -to.x * 0.60, -to.x * 0.85) * k

## Stopped by its shield: it gives a step, and nothing more.
func _on_shield(u: Vector3, hard: float) -> void:
	Snd.at("shield_stop", at, 1.0, randf_range(0.94, 1.06))
	gave = 0.30
	push += u * (1.2 + 0.8 * minf(2.0, hard))
	grudge = maxf(grudge, 12.0)
	Bits.burst("chip", at - u * 0.55 + Vector3(0, 1.15, 0), 8, 0.1, 1.0, -u * 0.8)
	Foes.riposte(self)

## Stirred, and the rest with it. A blow heavy enough, or one that does not find it already drawing back, breaks what it was about to do.
func _answer(hard: float, unaware: bool) -> void:
	if unaware:
		set_about("close", 1.0)
		cd = 0.3
	wake()
	if st == "rest" and open > 0.0 and hard < 1.5:   # it reels from a parry: let it reel
		_jerk(0.24)
		return
	var mid := st == "wind" or st == "strike"
	# one struck a moment ago stands the next light blow and answers it: nobody is held helpless by quick cuts
	if not mid and hard < 1.5 and pz > 0.0:
		cd = 0.0
		Foes.turns.last = -9.0
		_jerk(0.18)
		return
	if not mid: pz = Foes.WAYS.poise
	if not mid and hard < 1.5 and rng.randf() < K.spring:   # it leaps back out of reach, and is soon in again
		push += Vector3(at.x - Hero.it.at.x, 0.0, at.z - Hero.it.at.z).normalized() * 6.5
		hop = HOP
		_jerk(0.24)
		set_about("close")
		cd = 0.35 + rng.randf() * 0.5
		return
	if hard >= 1.5 and not K.boss or not mid and not K.boss or hard >= 2.2:
		_jerk((0.40 if K.man else 0.28) if hard < 1.5 else 0.62 if K.man else 0.34, hard >= 1.5)
		if not mid or not K.firm:
			a = {}
			if st != "rest": set_about("rest", 0.75 if hard >= 1.5 else 0.34)

func _answer_boar(hard: float) -> void:
	if calm() or st == "rest": set_about("turn", 0.5)
	if st == "charge" or (st == "warn" or st == "gore") and hard < 1.5: return
	_jerk(0.28)
	if hard >= 1.5: set_about("rest", 0.9)

## Its body gives to the blow; far: it reels all the way through.
func _jerk(secs: float, far := false) -> void:
	one = {"n": "hit", "t": 0.0, "d": secs}
	if far: one.far = true

## What it struck with is stopped by his shield: it stays there an instant and springs back a little, and does not go on through. The blow takes as long as it would have.
func catch_blow() -> void:
	caught = maxf(0.12, t)
	_caught_t = 0.0

func _stay(dt: float) -> void:
	if caught <= 0.0: return
	if st != "strike" or a.is_empty():
		caught = 0.0
		return
	caught -= dt
	_caught_t += dt
	var back := 0.34 * smoothstep(0.02, 0.16, _caught_t)       # this part of its way it springs back
	t = a.dur * (1.0 - a.hit * (1.0 - back)) if caught > 0.0 else -0.001

## How far a blow or a parry puts it out of balance; quite out, it stands open. True the moment it breaks.
func bal_up(n: float) -> bool:
	if not alive: return false
	bal += n * (0.45 if K.boss else 1.0)
	_bal_t = 0.0
	if bal < 100.0 or open > 0.0: return false
	var held := up > 0.0
	bal = 0.0
	open = 2.0
	up = 0.0
	no_up = 2.0
	stagger(1.2 if K.boss else 1.6)
	Snd.at("shield_break" if held else "gbreak", at, 1.0, 1.0 if held else 0.9)
	return true

func _die(u: Vector3, hard: float) -> void:
	hp = 0.0
	set_about("dead")
	a = {}
	push += Vector3(sin(yaw), 0, cos(yaw)) * v * 0.8 + u * 1.2 * hard
	one = {"n": "death", "t": 0.0, "d": 1.05 if K.man else 0.75}
	Snd.at(K.voice, at, 1.2 if K.man else 1.1, 0.8 if K.man else 0.85)
	fig.die(Vector3(at.x - u.x, at.y, at.z - u.z), hard, push * 0.55)
	if fig.fall: push = Vector3.ZERO
	Fight.tally.killed += 1
	Foes.it.fell.emit(self, _by)

# ---------------------------------------------------------------- one frame

func tick(dt: float) -> void:
	_dt = dt
	var h := Hero.it
	d = Vector2(h.at.x - at.x, h.at.z - at.z).length()
	_flash -= Fight.real   # the blink goes over also while the blow holds the time still
	gave -= dt
	if not alive:
		gone += dt
		if gone > K.lies:      # it has lain long enough, and melts away
			fig.melt(clampf(gone - K.lies, 0.0, 1.0))
			if gone > K.lies + 1.0:
				Foes.remove(self)
				return
	else:
		if slowed[1] > 0.0: slowed[1] -= dt
		var own: float = dt * (slowed[0] if slowed[1] > 0.0 else 1.0)      # its own time: what a skill has slowed draws back and strikes slowly too
		t -= own
		open -= dt
		grudge -= dt
		_bal_t += dt
		if _bal_t > 1.5: bal = maxf(0.0, bal - 12.0 * dt)
		if glint > 0.0:
			glint -= dt
			if glint <= 0.0 and st == "wind": Edge.glint(tip(), a.heavy)
		_stay(dt)
		var m := Foes.think(self, own)   # [how fast, which way, how quickly it turns]
		var pace := 9.0
		if st == "strike": pace = 24.0
		elif m[0] > v: pace = 14.0 if st == "charge" else 26.0 if st == "gore" else 7.0 if K.mind == "hunter" else 5.0
		v = Hero.toward(v, m[0] * own / maxf(1e-6, dt), pace, dt)
		sv = Hero.toward(sv, side * own / maxf(1e-6, dt), 6.0, dt)
		if m[2] > 0.0: yaw += angle_difference(yaw, m[1]) * (1.0 - exp(-m[2] * dt))
	_go(dt)
	_show(dt)

func _go(dt: float) -> void:
	var f := Vector3(sin(yaw), 0, cos(yaw))
	var s := push
	if alive: s += f * v + Vector3(f.z, 0, -f.x) * sv
	push *= exp(-(6.0 if alive else 4.2) * dt)
	if push.length_squared() < 0.0004: push = Vector3.ZERO
	hop = maxf(0.0, hop - dt)
	if absf(s.x) + absf(s.z) > 0.02:
		var n := at + s * dt
		if alive and st == "charge":   # head down: the snout is what meets it
			var tip_: Vector3 = Vector3(n.x, at.y, n.z) + f * SNOUT * K.size
			var q := World.push(tip_, 0.14)
			if Vector2(q.x - tip_.x, q.z - tip_.z).length() > 0.05:
				_crash(n, tip_)
				return
		var free := World.push(Vector3(n.x, at.y, n.z), 0.45 if K.r < 0.5 else K.r)
		if Vector2(free.x - n.x, free.z - n.z).length() > 0.02:
			if v > 5.0 and st == "flee": want = yaw + (0.9 if rng.randf() < 0.5 else -0.9)
			elif side != 0.0 and rng.randf() < 0.1: way0 = -way0
		n = free
		# none of them goes where the water is too deep for it, nor up a wall of rock
		var low := World.height(n.x, n.z)
		var deep := World.water(n.x, n.z) - low
		if alive and (deep > K.wades and deep > wade + 0.001 or low - at.y > 1.3 * maxf(0.05, Vector2(n.x - at.x, n.z - at.z).length()) + 0.35):
			if side != 0.0: way0 = -way0
			n = at
		at.x = n.x
		at.z = n.z
	at.y = World.floor_at(at.x, at.z, at.y + 0.4)
	wade = maxf(0.0, World.water(at.x, at.z) - at.y)
	_apart()

## A boar's head against a trunk, a stone or a wall.
func _crash(n: Vector3, there: Vector3) -> void:
	stagger(DAZED)
	one = {"n": "hit", "t": 0.0, "d": 0.75}
	open = DAZED
	dazed = DAZED
	var back := -Vector3(sin(yaw), 0, cos(yaw))
	push = back * 2.6
	_rock_v += Vector2(2.6, 3.2 * (1.0 if rng.randf() < 0.5 else -1.0))
	sq = 1.0
	Bits.burst("chip", Vector3(there.x, at.y + 0.5, there.z), 12, 0.5, 1.1, back)
	Bits.cloud(Vector3(n.x, at.y, n.z), 1.1)
	Snd.at("thud", at, 1.2, 0.75)
	Snd.at(K.voice, at, 0.6, 1.35)
	if d < 9.0: Fight.hold(0.05)

## He and a beast do not stand in one another.
func _apart() -> void:
	if d > 1.4 + K.r or not alive or st == "charge": return
	var h := Hero.it
	if h.down or h.dash or h.fixed: return
	var e := Vector2(h.at.x - at.x, h.at.z - at.z)
	var gap: float = K.r + 0.40 - e.length()
	if gap <= 0.0 or absf(h.at.y - at.y) > 1.4: return
	e = e.normalized() if e.length() > 0.001 else Vector2(1, 0)
	var mine := 0.25 if K.boss else 0.6
	at -= Vector3(e.x, 0, e.y) * gap * mine
	h.at += Vector3(e.x, 0, e.y) * gap * (1.0 - mine)

## Where it strikes with: the end of what a man holds, a beast's head.
func tip() -> Vector3:
	if not K.man: return fig.bone("head").origin
	var g: Node3D = fig.grip.get("R")
	return g.global_transform * Vector3(0, 0.62, 0) if g else fig.bone("LeftHand").origin

## The two ends of the blade he strikes with, or nothing when it cannot hurt: from a little before the blow counts until it has gone by. A thrust leaves only the way of its point.
func cutting() -> Array:
	if not alive or st != "strike" or caught > 0.0 or not K.man or a.is_empty() or a.stroke in ["shot", "bash"]: return []
	var u: float = 1.0 - t / a.dur
	if u < a.hit - 0.08 / a.dur or u > a.hit + Foes.LATE + 0.03: return []
	var g: Node3D = fig.grip.get("R")
	if g == null: return []
	if _long <= 0.0: for m in g.get_children(): if m is MeshInstance3D and m.mesh: _long = maxf(_long, m.mesh.get_aabb().end.y)
	var X := g.global_transform
	return [X * Vector3(0, _long * (0.97 if a.stroke == "stab" else 0.66), 0), X * Vector3(0, _long, 0)]

## How near the moment is at which a guard put up now would throw its blow back: 0 not yet, 1 now.
func ripe() -> float:
	if not alive or d > 7.0: return 0.0
	var left := 9.0
	if (st == "wind" or st == "strike") and a and a.stroke != "shot":
		# a beast strikes with its own body, and comes on until its jaws are there (Foes._strike)
		var way: float = Foes.comes(self) if K.man else 0.0 if a.ring > 0.0 or a.go <= 0.0 else clampf((d - K.len - 0.45) / a.go, 0.0, a.dur * (a.hit + 0.13))
		if st == "wind": left = t + maxf(a.dur * a.hit, way)
		elif not did and caught <= 0.0: left = maxf(t - a.dur * (1.0 - a.hit), way)
	elif st == "gore": left = maxf(0.0, t) + 0.10
	elif st == "charge" and absf(angle_difference(yaw, atan2(Hero.it.at.x - at.x, Hero.it.at.z - at.z))) < 0.4: left = maxf(0.0, d - 1.3) / maxf(2.0, v)
	if left < -0.02: return 0.0
	var w: float = Fight.FEEL.parry_boss if K.boss else Fight.FEEL.parry
	return 1.0 - smoothstep(w - 0.03, w + 0.20, left)

## What it strikes with warms and glows as the moment to parry comes (Robin, 2026-12-28: "a slight glow at their weapon when its optimal to parry").
func _show_ripe() -> void:
	var k := ripe()
	if k <= 0.0:
		if _rim and is_instance_valid(_rim): _rim.material_overlay = null
		_rim = null
		return
	var there: Vector3 = at + Vector3(sin(yaw), 0, cos(yaw)) * (K.len + 0.25) + Vector3(0, K.tall * 0.78, 0)
	if K.man:
		var bash: bool = a.get("stroke") == "bash"
		var g: Node3D = fig.grip.get("arm" if bash else "R")
		for m in (g.get_children() if g else []):
			if m is MeshInstance3D and m.mesh:
				_rim = m
				m.material_overlay = Edge.rim()
				m.set_instance_shader_parameter("ripe", k * (0.3 if bash else 1.0))      # a whole board of it would be a lamp, not a glow
				there = m.global_transform * (m.mesh.get_aabb().get_center() if bash else Vector3(0, m.mesh.get_aabb().end.y * 0.86, 0))
				break
	Edge.ripe(self, there, k)

# ---------------------------------------------------------------- how it is seen

var _since := 0.0                  ## seconds since it was last posed,
var _on := 0.0                     ## and so many it is moved on by now
var _left := 0                     ## frames it stands in that pose still

## Is it posed anew this frame? A body costs 0.1 to 0.2 ms: one behind the eye, of which only the shadow is seen, every fourth; one far off every second, if the pictures come quickly enough.
func _posed(dt: float) -> bool:
	_since += dt
	_left -= 1
	if _left >= 0 and st != "strike" and _flash <= 0.0 and alive: return false
	var T := View.cam.global_transform
	_left = 3 if d > 5.0 and (at - T.origin).dot(-T.basis.z) < -1.5 else 1 if d > 24.0 and dt < 0.014 else 0
	_on = _since
	_since = 0.0
	return true

func _show(dt: float) -> void:
	if fig.fall: at = Vector3(fig.fall.place().x, World.floor_at(fig.fall.place().x, fig.fall.place().z, at.y + 0.5), fig.fall.place().z)
	_drawn = Hero.toward(_drawn, at.y, 16.0, dt) if absf(_drawn - at.y) < 2.0 else at.y
	visible = d < FAR
	if not visible: return
	var n := World.normal(at.x, at.z)
	var man: bool = K.man
	if alive: _pit = Hero.toward(_pit, 0.0 if man else asin(clampf(n.x * sin(yaw) + n.z * cos(yaw), -0.5, 0.5)), 6.0, dt)
	# struck, it rocks and comes to rest
	var h := minf(dt, 0.02)
	_rock_v += (-_rock * 210.0 - _rock_v * 13.0) * h
	_rock += _rock_v * h
	shown = Vector3(at.x, _drawn + (sin(PI * hop / HOP) * 0.28 if hop > 0.0 else 0.0), at.z)
	var turn := Basis.from_euler(Vector3(_pit + _rock.x * (0.6 if man else 1.0), yaw, _rock.y * (0.6 if man else 1.0)))
	if not alive and fig.fall == null:   # it comes to lie as the ground slopes
		_flat = minf(1.0, _flat + dt * 1.6)
		turn = Basis(Quaternion.IDENTITY.slerp(Quaternion(Vector3.UP, n), smoothstep(0.3, 1.0, _flat))) * Basis(Vector3.UP, yaw)
	if dazed > 0.0:
		dazed = dazed - dt if alive else 0.0
		var u := minf(1.0, dazed / 0.5)
		turn *= Basis.from_euler(Vector3(0.05 * sin(dazed * 9.0), 0.16 * sin(dazed * 5.5), 0.11 * sin(dazed * 7.0)) * u)
	# held in a blow's grip an instant it shivers along the way it was struck: the body, never the picture
	if Fight.pause > 0.0 and _flash > 0.0: shown += _way * Fight.FEEL.shiver * (1.0 if Engine.get_process_frames() % 4 < 2 else -1.0)
	sq = sq * exp(-13.0 * dt) if sq > 0.01 else 0.0
	transform = Transform3D(turn * Basis.from_scale(Vector3(1.0 + 0.07 * sq, 1.0 - 0.11 * sq, 1.0 + 0.07 * sq) * (1.0 if man else size)), shown)
	fig.flash(Fight.FEEL.blink * clampf(_flash / 0.05, 0.0, 1.0))
	if not alive and push.length() > 1.2 and rng.randf() < dt * 22.0: Bits.burst("dust", at + Vector3(0, 0.08, 0), 2)
	if one:
		one.t += dt
		if one.t >= one.d and one.n != "death": one = {}
	if fig.fall: fig.fall.tick(dt)
	elif not _posed(dt): pass
	elif man:
		_carried(_on)
		Man.fighter(self, _on, Hero.it)
		if st == "strike" and cutting(): Edge.cut_by(self)
	else: _show_beast(_on)
	_show_ripe()

## A movement of the whole body put at a place in it.
func _at(L: Fig.Layer, n: String, u: float, dt: float, quick: float) -> void:
	L.mix(n, 0.0, dt, quick)
	var x := L.act(n)
	if x: x.set_part(clampf(u, 0.0, 0.999))

func _show_beast(dt: float) -> void:
	var L := fig.low
	var S := Vector2(v, sv).length()
	if one: _at(L, one.n, one.t / one.d, dt, 20.0)
	elif a and (st == "wind" or st == "strike"): _show_blow(L, dt)
	elif st == "warn" or st == "gore" and t > 0.0: _at(L, "windup", 1.0 - t / wt, dt, 12.0)
	else:
		var n := "idle"
		if v > -0.1 and S > (K.trot * 1.15 if fig.has_clip("trot") else 2.0): n = "gallop" if S > 4.4 and fig.has_clip("gallop") else "run"      # without a trot of its own (boar, deer) a slow run: a walk at that speed has legs that whirl. Nothing gallops backwards
		elif S > 2.0 and fig.has_clip("trot"): n = "trot"
		elif S > 0.12: n = "walk"
		if n == "idle":
			if wary > 0.0 and fig.has_clip("alert"): n = "alert"
			elif st == "graze" and eats and fig.has_clip("graze"): n = "graze"
			L.mix(n, 0.9, dt, 8.0)
		else: _gait(L, n, -S if v < -0.1 else S, dt)
	L.advance(dt)
	if not fig.seen():
		if fig.paws: fig.paws.loose()
		return
	fig.sample()
	Paws.beast(self, dt, Hero.it)
	fig.write()

## Its steps share one clock, so that it changes pace on the same foot, and keep up with the ground (src/body/paws.gd).
func _gait(L: Fig.Layer, n: String, speed: float, dt: float) -> void:
	L.mix(n, 0.0, dt, 9.0)
	Paws.of(fig).gait(n, speed, dt)

func _show_blow(L: Fig.Layer, dt: float) -> void:
	var wind := st == "wind"
	var u: float = minf(1.0, 1.0 - t / wt) if wind else minf(1.0, 1.0 - t / a.dur)
	if wind:
		_at(L, a.w if fig.has_clip(a.w) else "windup", u, dt, 12.0)
		return
	var run: float = a.hit * a.gal      # a long rush is run, not slid; the paw comes at the end of it
	if u < run: _gait(L, "run", v, dt)
	else: _at(L, a.n if fig.has_clip(a.n) else "attack", a.at * (u - run) / (a.hit - run) if u < a.hit else a.at + (1.0 - a.at) * (u - a.hit) / (1.0 - a.hit), dt, 26.0)
