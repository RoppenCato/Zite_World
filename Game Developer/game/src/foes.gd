class_name Foes
extends Node3D
## All that lives and fights: how it is set out and taken away, and how it thinks. What each kind is stands in data/foes.json; how one is struck, moves and falls in src/foe.gd.
## One rule for all who hunt him: near him they wait their turn and only so many strike at once; every blow is told by a drawing back that can be seen and heard, falls where it was
## aimed, and leaves whoever struck it open. The boar stands its ground, warns and comes straight; the deer hears him long before he sees her.
##
##   var b := Foes.add("wolf", place, {"name": "Old Grey", "hp": 200, "blow": 30, "run": 7.0, "size": 1.3, "tint": "8a8a92", "level": 7, "xp": 60})      a row over its row in data/foes.json;
##        whatever else you write in it stays in b.K. Also: home (a place), roam, leash (metres), pack (an array they share: wake one, wake all), still (it only stands there), yaw
##   Foes.list                                     every one there is, the dead too as long as they lie
##   Foes.it.fell.connect(func(foe, by): ...)      one has fallen. by: {him: by his hand, how: "light" "heavy" "arrow" "skill" ..., weapon}
##   Foes.remove(b), Foes.clear()                  taken away at once with nothing left behind: one, or all of them with every arrow (a change of world)
##   Foes.peace = true                             nobody hunts him (in a town, while he talks)
##   b.at yaw hp hp_max kind K alive dead d (metres to him) calm() hurt(n, from) stun(s) slow(share, s) shove(way, m) scare(s) flee(from) stagger(s)

signal fell(foe: Foe, by: Dictionary)

static var it: Foes
static var list: Array[Foe] = []
static var peace := false
static var clock := 0.0

## How many may be striking at once, and how long between the beginnings of two blows (so that both can be answered).
static var turns := {"n": 2, "gap": 0.55, "last": -9.0}

## What makes them more than a queue.
const WAYS := {
	"poise": 1.7,          ## seconds after a blow in which a man stands the next light one and answers it
	"learn": 0.13,         ## how much likelier the shield goes up for each quick blow in a row
	"arc": 1.0,            ## a raised shield covers this much to either side of him: from beyond it he is struck
	"turn": 2.4,           ## behind it he turns no quicker than this, so that one can get round him
	"up": [1.3, 2.5], "down": [0.9, 1.9],      ## so long he holds it up when his man is near, and so long he then lets it hang
	"press": 3, "press_gap": 0.5,      ## after this many quick blows in a row the others no longer wait so long for their turn, and one more of them comes
	"riposte": 0.55,       ## how often a man whose shield has just held strikes back at once
	"shock": 3.6, "shock_t": 0.45,     ## a parry makes the other men this near flinch
	"fear": 6.0, "fear_t": 0.8,        ## a finishing blow makes them stand and stare
	"no_guard": 2.4}       ## after a bash or a broken guard the shield stays down this long

## How far off he is heard, by how he goes.
const HEAR := {"still": 4.0, "sneak": 5.0, "walk": 9.0, "run": 16.0, "sprint": 20.0}

## What a row of data/foes.json does not say.
const PLAIN := {"name": "", "body": "wolf", "mind": "hunter", "hp": 60.0, "blow": 10.0, "see": 14.0, "run": 4.6, "trot": 2.6, "r": 0.34, "len": 0.2, "tall": 1.8, "pace": [1.43, 3.77, 2.55], "ring": 3.6,
	"wait": [0.5, 1.6], "voice": "man", "arms": {}, "blows": [], "block": 0.0, "spring": 0.0, "firm": false, "boss": false, "shoots": false, "fears": false, "wades": 0.8, "roam": 10.0, "leash": 60.0,
	"size": 1.0, "tint": "", "level": 1, "xp": 0, "man": false, "lies": 16.0}
const BLOW := {"n": "attack", "w": "windup", "at": 0.5, "stroke": "", "wind": 0.5, "dur": 0.4, "hit": 0.4, "from": 2.0, "least": 0.0, "reach": 1.3, "arc": 0.95, "go": 2.0, "rest": 0.7, "d": 1.0,
	"then": -1, "link": false, "heavy": false, "ring": 0.0, "gal": 0.0}

const SHORT := 0.30        ## so much further off than where his weapon meets it still finds him
const LATE := 0.06         ## so long after its time, a part of the blow, he may still be coming on
const LUNGE := 7.0         ## the fastest he comes on in a blow, m a second
const KEEPS := 0.20        ## and the longest his stroke waits for his feet

static var _rows := {}
static var _steps := 0

# ---------------------------------------------------------------- coming and going

static func start(m: Main) -> void:
	list = []
	_rows = {}
	peace = false
	clock = 0.0
	turns = {"n": 2, "gap": 0.55, "last": -9.0}
	it = Foes.new()
	it.name = "Foes"
	m.add_child(it)

## A row of data/foes.json, whole.
static func row(kind: String) -> Dictionary:
	if _rows.has(kind): return _rows[kind]
	var K: Dictionary = Data.table("foes").get(kind, {})
	if K.is_empty(): push_warning("no foe '%s' in data/foes.json" % kind)
	var R: Dictionary = (row(K.like) if K.has("like") else PLAIN).merged(K, true)
	R.blows = R.blows.map(func(q: Dictionary) -> Dictionary: return BLOW.merged(q, true))
	R.man = R.body == "man"
	_rows[kind] = R
	return R

static func has(kind: String) -> bool: return Data.table("foes").has(kind) and not kind.begins_with("_")

static func add(kind: String, at: Vector3, o := {}) -> Foe:
	var b := Foe.new(kind, at, o)
	list.append(b)
	it.add_child(b)
	b.dress()
	return b

static func remove(b: Foe) -> void:
	list.erase(b)
	if Fight.near == b: Fight.near = null
	if is_instance_valid(b): b.queue_free()

static func clear() -> void:
	for b in list: if is_instance_valid(b): b.queue_free()
	list = []
	Fight.near = null
	turns.last = -9.0
	Edge.it.drop()
	Arrows.it.clear()

static func tick(dt: float, h: Hero) -> void:
	_steps += 1
	for i in range(list.size() - 1, -1, -1):
		if i >= list.size(): continue      # whoever heard of a fall may have taken some away
		var b := list[i]
		if b.alive and b.calm():
			# what is far off and at peace stands still; what is a little nearer thinks every fourth frame
			var far := absf(b.at.x - h.at.x) + absf(b.at.z - h.at.z)
			if far > 260.0:
				b.d = 999.0
				b.visible = false
				continue
			if far > 60.0:
				b.late += dt
				if (_steps + i) % (4 if far < 130.0 else 8): continue
				b.tick(minf(b.late, 0.1))
				b.late = 0.0
				continue
		b.tick(dt)
	Edge.it.foes(dt)

# ---------------------------------------------------------------- what they think

static func at_peace() -> bool: return peace or Hero.it.down

## How far off he is heard now.
static func heard() -> float:
	var h := Hero.it
	if h.one.has("blow"): return HEAR.run
	if h.speed < 0.3: return HEAR.still
	if Main.it.hands.sneak: return HEAR.sneak
	return HEAR.walk if h.speed < 2.6 else HEAR.run if h.speed < Hero.SPRINTS else HEAR.sprint

## What it does now: [how fast, which way it means to face, how quickly it turns there].
static func think(b: Foe, dt: float) -> Array:
	var h := Hero.it
	if b.still: return [0.0, b.home_yaw, 4.0]
	if b.st == "scared":
		if b.t < 0.0:
			if b.K.mind == "shy" or at_peace(): b.calm_down()
			else: b.set_about("close")
		return [b.K.run * 0.85, atan2(b.at.x - h.at.x, b.at.z - h.at.z), 7.0]
	var m := []
	match b.K.mind:
		"shy": m = _shy(b, dt, h)
		"charger": m = _charger(b, dt, h)
		_: m = _hunter(b, dt, h)
	return m if m else _graze(b)

## At peace: it wanders about where it lives.
static func _graze(b: Foe) -> Array:
	var from := Vector2(b.at.x - b.home.x, b.at.z - b.home.z).length()
	if b.t < 0.0:
		var eater: bool = b.K.mind != "hunter"
		b.go = 0.0 if b.rng.randf() < 0.55 or eater and not b.eats else 1.0
		b.eats = b.go > 0.0 or b.eats and b.rng.randf() < 0.6 or not b.eats   # it lifts its head now and then, and goes on eating
		b.t = 2.5 + b.rng.randf() * 6.0 if b.eats else 1.2 + b.rng.randf() * 2.0
		b.want = b.rng.randf() * TAU
		if from > maxf(b.K.roam, 1.0):
			b.want = atan2(b.home.x - b.at.x, b.home.z - b.at.z)
			b.go = 1.0
		elif b.K.roam <= 0.0:      # one who keeps his place
			b.go = 0.0
			b.want = b.home_yaw
	return [b.go * (b.K.trot if from > b.K.roam + 14.0 else b.K.pace[0] * 0.9 if b.K.mind == "hunter" else 1.0), b.want, 2.2]

# ---- those who hunt him

static func _hunter(b: Foe, dt: float, h: Hero) -> Array:
	b.side = 0.0
	if b.st == "graze" and not at_peace() and absf(h.at.y - b.at.y) < 4.0:
		if b.d < minf(b.K.see, heard() * 1.1 + 2.0) or b.grudge > 0.0 and b.d < 60.0:
			b.set_about("rouse", 0.65)
			Snd.at("tell", b.at, 1.1, 0.7 if b.K.boss else 1.1)
			b.wake()
	return _fights(b, dt, h)

## How many are striking now.
static func busy() -> int:
	var n := 0
	for b in list: if b.alive and (b.st == "wind" or b.st == "strike"): n += 1
	return n

static func _begin(b: Foe, blow: Dictionary, wind: float) -> void:
	b.a = blow
	b.up = minf(b.up, 0.0)      # nobody strikes from behind his board: this is when he can be struck
	b.set_about("wind", wind)
	b.wt = wind
	b.kept = 0.0
	turns.last = clock

static func _fights(b: Foe, dt: float, h: Hero) -> Array:
	var K := b.K
	var dx := h.at.x - b.at.x
	var dz := h.at.z - b.at.z
	var d := b.d
	var aw := atan2(dx, dz)
	var away := absf(angle_difference(b.yaw, aw))
	var level: bool = absf(h.at.y - b.at.y) < (16.0 if K.shoots else 2.6)      # an arrow goes up and down as well
	b.cd -= dt
	b.up -= dt
	b.no_up -= dt
	b.pz -= dt
	var A := b.a
	if b.st != "graze" and (at_peace() or b.at.distance_to(Vector3(b.home.x, b.at.y, b.home.z)) > K.leash and b.grudge <= 0.0): b.calm_down()
	if b.st == "graze": return []
	match b.st:
		"rouse":   # it has seen him
			if b.t < 0.0:
				b.set_about("close")
				b.cd = b.rng.randf() * 0.6
			return [0.0, aw, 8.0]
		"rest":
			var want := aw if b.t < 0.3 else b.yaw
			if b.t < 0.0:
				b.set_about("close")
				b.a = {}
				b.cd = lerpf(K.wait[0], K.wait[1], b.rng.randf())
				b.way0 = 1.0 if b.rng.randf() < 0.5 else -1.0
			return [0.0, want, 5.0]
		"wind":
			# the last moment of it no longer follows him: he who steps aside then is safe
			var tr := (12.0 if A.link else 9.0) if b.t > 0.16 else 0.0
			var shot: bool = A.stroke == "shot"
			if b.t < 0.0:
				b.set_about("strike", A.dur)
				b.did = false
				if K.man: Snd.at("swish", b.at, 1.3 if A.heavy else 1.0, 0.85 if A.heavy else 1.1)
				else: Snd.at(K.voice, b.at, 0.9, 1.05)
				if shot:
					Arrows.it.shoot(b, K.blow * A.d)
					b.did = true
			if K.man and not shot and d > K.r + 0.8:   # he creeps in as he draws back
				return [clampf((d - meets(b) - 0.40) * 4.0, 0.0, K.trot * (1.4 if A.link else 0.8)), aw, tr]
			return [K.trot * 0.5 if d > 4.0 and not shot else 0.0, aw, tr]
		"strike":
			_waits(b, dt)
			return _strike(b, h, d, away, level)
	# close: he goes to the ring's edge, round it while others strike, and in when it is his turn
	var scared: bool = K.fears and h.in_hand.get("L", h.in_hand.get("R", "")) == "torch"
	var ring: float = maxf(K.ring, 7.5) if scared else K.ring
	var hammer := Fight.hammer
	var hot: bool = hammer > WAYS.press
	if hot: b.cd -= dt
	var may: bool = not scared and b.cd < 0.0 and level and busy() < turns.n + int(hot) and clock - turns.last > turns.gap * (WAYS.press_gap if hot else 1.0)
	if may and away < 0.6:
		var L: Array = K.blows.filter(func(q: Dictionary) -> bool: return not q.link and d - K.r < q.from and d > q.least)
		if L.size():
			var pick: Dictionary = L[b.rng.randi() % L.size()]
			_begin(b, pick, pick.wind * b.rng.randf_range(0.92, 1.08))
			warn(b, pick)
			return [0.0, aw, 9.0]
	var go := 0.0
	if d > ring + 6.0: go = 0.0 if K.shoots and d < 24.0 else K.run
	elif may and not K.shoots: go = K.trot * 1.25 if d > 2.2 else K.trot * 0.6
	elif d > ring + 0.7: go = K.trot
	elif d < ring - 0.9: go = -K.trot * (1.0 if K.shoots else 0.6)
	else:
		# those who wait spread out round him, not in a row
		var me := atan2(-dx, -dz)
		var gap := 0.75
		var s := 0.0
		for q in list:
			if q == b or not q.alive or q.st == "graze" or q.d > 20.0: continue
			var e := angle_difference(me, atan2(q.at.x - h.at.x, q.at.z - h.at.z))
			if absf(e) < gap:
				gap = absf(e)
				s = -1.0 if e >= 0.0 else 1.0
		if s != 0.0: b.way0 = -s
		b.side = b.way0 * K.trot * 0.5
		if b.rng.randf() < dt * 0.35: b.way0 = -b.way0
	if scared and d < 6.4: go = -K.trot
	# a man with a shield holds it up a while when his man is near and then lets it hang; and he puts it up when he sees a blow begin, the sooner the more quickly the same blows come
	if K.block > 0.0 and b.no_up <= 0.0:
		var blow: Variant = h.one if h.one.has("blow") else null
		if blow != null and not is_same(blow, b.saw) and d < 3.4:
			b.saw = blow
			if b.rng.randf() < K.block + WAYS.learn * mini(4, hammer): b.up = maxf(b.up, 0.8)
		elif b.up < -b.hangs and d < 4.6:
			b.up = b.rng.randf_range(WAYS.up[0], WAYS.up[1])
			b.hangs = b.rng.randf_range(WAYS.down[0], WAYS.down[1])
	if b.up > 0.0:
		b.side *= 0.6
		return [go * 0.6, aw, WAYS.turn]
	return [go, aw, 8.0]

## What tells that a blow is coming: a sound, a voice, and on iron a glint.
static func warn(b: Foe, blow: Dictionary) -> void:
	var n: String = "tell_" + b.K.voice
	Snd.at(n if Snd.has(n) else "tell", b.at, 1.5 if b.K.boss else 1.2, 0.85 if b.K.boss else 1.0)
	b.glint = 0.2 if blow.heavy else 0.12

## So far apart, middle to middle, the end of what a man strikes with is at the other's chest; he comes on until it is, and a blow that falls short does not count.
static func meets(b: Foe) -> float:
	var board := Fight.guards and Fight.shielded()
	return (1.05 if b.a.get("stroke") == "bash" else Fight.row(b.K.arms.get("R", "fists")).meets) * b.K.size + (0.26 if board else 0.0)

## How long a man still needs till he stands where his blow meets.
static func comes(b: Foe) -> float: return clampf((b.d - meets(b) - 0.10) / LUNGE, 0.0, 0.32)

## A stroke begun from far off goes slower, so that the blade comes when he does.
static func _waits(b: Foe, dt: float) -> void:
	if not b.K.man or b.did or b.caught > 0.0 or b.a.stroke == "shot" or b.kept >= KEEPS: return
	var left: float = b.t - b.a.dur * (1.0 - b.a.hit)
	var need := comes(b)
	if left <= 0.0 or need <= left: return
	var more: float = dt * (1.0 - left / need)
	b.t += more
	b.kept += more

static func _strike(b: Foe, h: Hero, d: float, away: float, level: bool) -> Array:
	var K := b.K
	var A := b.a
	if b.caught > 0.0: return [0.0, b.yaw, 0.0]
	var u: float = 1.0 - b.t / A.dur
	var reach: float = A.reach * K.size + K.r + 0.3
	var go: float = A.go * 0.1
	if u < A.hit + 0.1: go = A.go * (0.15 if d < reach * 0.55 and not (K.boss and A.least > 0.0) else 1.0)
	if K.man:   # just so far that what he holds is there when it counts
		var meet := meets(b)
		reach = meet + SHORT
		if u < A.hit + 0.13 and not b.did: go = clampf((d - meet) / maxf(0.045, (A.hit - u) * A.dur - 0.02), 0.0, maxf(A.go, LUNGE))
		if not b.did and u >= A.hit and u < A.hit + LATE and d > meet + 0.10 and d < reach + 0.35: return [go, b.yaw, 0.0]
	if not b.did and u >= A.hit:
		var hits: bool = d < reach and away < A.arc and level and not (K.man and u > A.hit + LATE + 0.03)   # by then the blade has gone by
		if hits and A.ring <= 0.0 and World.clear(b.at + Vector3(0, 1.2, 0), h.at + Vector3(0, 1.2, 0)) < 0.98: hits = false      # a wall takes it
		# a beast strikes with its own body: it comes on until its jaws or its paw are there
		if hits and not K.man and A.ring <= 0.0 and d > K.len + 0.45 and u < A.hit + 0.13: return [A.go, b.yaw, 0.0]
		if not hits and d < reach + 1.7 and away < 1.4: Fight.slipped(b)
		if hits or u > A.hit + 0.16:
			b.did = true
			if A.ring > 0.0:
				var at := b.at + Vector3(sin(b.yaw), 0.0, cos(b.yaw)) * 1.6 + Vector3(0, 0.1, 0)
				Snd.at("thud", at, 1.6, 0.6)
				Bits.cloud(at, 2.2)
				Bits.burst("clod", at, 16, 1.4, 1.4)
				Bits.burst("stone", at, 9, 1.0)
			if hits:
				var q := Fight.struck(K.blow * A.d, b, A)
				if q == "parry":
					b.stagger(1.25 if K.boss else 1.75)
					return [0.0, b.yaw, 0.0]
				if q == "block" and K.man: b.catch_blow()
				if q == "block" and not A.heavy and not K.firm:
					b.rest_more = 0.35
					b.push -= Vector3(sin(b.yaw), 0.0, cos(b.yaw)) * 1.6
	if b.t < 0.0:
		if A.then >= 0 and d < 4.2 and not h.down and not b.lost: _begin(b, K.blows[int(A.then)], K.blows[int(A.then)].wind)
		else:
			b.lost = false
			b.set_about("rest", A.rest + b.rest_more)
			b.rest_more = 0.0
	return [go, b.yaw, 0.0]

## Whether a blow from there finds a raised shield. It stops everything and takes no harm: it is beaten aside by a bash or a kick, gone round, or waited out.
static func behind(b: Foe, from: Vector3) -> bool:
	return b.up > 0.0 and b.st != "rest" and b.open <= 0.0 and absf(angle_difference(b.yaw, atan2(from.x - b.at.x, from.z - b.at.z))) < WAYS.arc

## A man whose shield has just held answers at once, now and then: hammering on a shield is a poor plan.
static func riposte(b: Foe) -> void:
	if b.st != "close" or b.K.blows.is_empty() or b.rng.randf() > WAYS.riposte or busy() >= turns.n: return
	for q: Dictionary in b.K.blows:
		if q.link or b.K.blows.size() == 1:
			_begin(b, q, maxf(0.30, q.wind))
			warn(b, q)
			return
	_begin(b, b.K.blows[0], b.K.blows[0].wind * 0.8)
	warn(b, b.K.blows[0])

## Those near him who stood beside a parry, or saw a finishing blow, falter.
static func falter(near: float, secs: float, but: Foe) -> void:
	var h := Hero.it
	for b in list:
		if b == but or not b.alive or not b.K.man or b.K.boss or b.d > near or b.calm(): continue
		if absf(angle_difference(h.yaw, atan2(b.at.x - h.at.x, b.at.z - h.at.z))) > 1.6 and secs < 0.6: continue
		b.up = 0.0
		b.stagger(secs)

# ---- the shy

static func _shy(b: Foe, dt: float, h: Hero) -> Array:
	var dx := b.at.x - h.at.x
	var dz := b.at.z - h.at.z
	var ear := heard()
	var out := not at_peace()
	if out and b.d < ear and b.st != "flee": b.flee(h.at)
	if b.st != "flee":
		# a little further off she only pricks up her ears: she stands and listens his way, and goes on eating if he keeps still
		if out and b.d < ear * 1.35 + 3.0 and ear > HEAR.sneak:
			if b.wary <= 0.0: b.want = atan2(-dx, -dz)
			b.wary = maxf(b.wary, 1.8)
		if b.wary <= 0.0: return []
		b.wary -= dt
		if b.wary <= 0.0:
			b.go = 0.0
			b.eats = true
			b.t = 2.0
		return [0.0, b.want, 2.6]
	b.wit -= dt
	if b.wit < 0.0:
		b.wit = 0.2
		b.want = way(b, atan2(dx, dz))
	if b.t < 0.0:
		if b.d < 26.0: b.t = 1.5
		else:
			b.set_about("graze", 2.0)
			b.home = b.at
			b.want = b.yaw
	return [b.K.run, b.want, 5.0]

## Running, it takes the open way that leads away from him: off the water, round what stands about and not up what is too steep.
static func way(b: Foe, away: float) -> float:
	var best := away
	var m := -1e9
	for i in 16:
		var a := i * PI / 8.0
		var g := cos(a - away) + 0.7 * cos(a - b.yaw)
		var y := b.at.y
		for r: float in [3.0, 8.0, 14.0]:
			var x := b.at.x + sin(a) * r
			var z := b.at.z + cos(a) * r
			var high := World.height(x, z)
			if World.water(x, z) - high > 0.4: g -= 3.0
			if absf(high - y) / 5.0 > 1.0: g -= 1.5
			y = high
			var p := Vector3(x, high, z)
			if r < 4.0 and World.push(p, 0.8).distance_to(p) > 0.05: g -= 1.2
		if g > m:
			m = g
			best = a
	return best

# ---- the boar and its like: it stands its ground, scrapes it with its foot, and runs at him; what it runs into stops it

const WARNS_FIRST := 1.25      ## seconds it lowers its head and scrapes before it runs at him: the first time, so that it is understood,
const WARNS := 0.90            ## and after that

static func _charger(b: Foe, dt: float, h: Hero) -> Array:
	var aw := atan2(h.at.x - b.at.x, h.at.z - b.at.z)
	var off := absf(angle_difference(b.yaw, aw))
	var out := not at_peace()
	if b.calm():
		var near: float = 40.0 if b.grudge > 0.0 else minf(b.K.see, heard() * 0.75)
		if not (out and b.d < near and absf(h.at.y - b.at.y) < 3.0): return []
		b.set_about("turn", 0.55)
		Snd.at(b.K.voice, b.at, 0.4, 0.8)
	elif not out or b.d > (24.0 if b.grudge <= 0.0 else 60.0 if b.grudge < 1e3 else INF) or b.at.distance_to(Vector3(b.home.x, b.at.y, b.home.z)) > b.K.leash and b.grudge <= 0.0:
		b.calm_down()
		return []
	var full := false      # two may run at him at once; the others wait
	if b.st == "turn" and b.t < 0.0:
		var n := 0
		for q in list: if q != b and q.alive and q.st in ["warn", "charge", "gore"]: n += 1
		full = n >= turns.n
	match b.st:
		"turn":
			if full: return [0.0, aw, 5.0]
			if b.t < 0.0 and b.d < 2.5 and off < 0.5:   # too near to run at him: it hooks with its tusks
				b.set_about("gore", 0.46)
				b.hooked = true
				b.wt = 0.46
				b.did = false
				warn(b, BLOW)
			elif b.t < 0.0 and b.d < 9.0 and off < 0.4:
				b.wt = WARNS if b.warned else WARNS_FIRST
				b.set_about("warn", b.wt)
				b.scrapes = 0
				warn(b, BLOW)
				Snd.at(b.K.voice, b.at, 0.35, 0.7)
			return [b.K.run * 0.6 if b.d > 20.0 else 2.6 if b.d > 7.0 else 0.0, aw, 9.0]
		"warn":
			_scrape(b)
			if b.t < 0.0:
				b.warned = true
				b.set_about("charge", 1.15)
				b.did = false
				b.dust = 0.0
			return [0.0, aw, 7.0 if b.t > 0.2 else 0.0]
		"gore": return _gore(b, aw, off)
		"charge": return _charge(b, dt, off)
		"rest":
			if b.t < 0.0:
				if b.hooked and b.d < 4.0:   # it has hooked at him: it trots off to have room, and comes again
					b.set_about("back", 1.5)
					b.hooked = false
					b.want = way(b, aw + PI)
				else: b.set_about("turn", 0.1)
			return [0.0, aw if b.t < 0.35 else b.yaw, 6.0]
		"back":
			if b.t < 0.0 or b.d > 7.0: b.set_about("turn", 0.2)
			return [5.2, b.want, 7.0]
	b.set_about("turn", 0.3)
	return [0.0, aw, 6.0]

## The sound and the turf of it, each time the forefoot is drawn back over the ground; the foot, the head and the dust are src/body/paws.gd's.
static func _scrape(b: Foe) -> void:
	var gone := b.wt - b.t
	if gone < (b.scrapes + 0.45) * Paws.SCRAPE or gone > b.wt * 0.94: return
	b.scrapes += 1
	var f := Vector3(sin(b.yaw), 0, cos(b.yaw))
	Bits.burst("clod", b.at + f * 0.5 + Vector3(0, 0.08, 0), 7, 0.15, 1.0, -f * 2.0 + Vector3(0, 0.6, 0))
	Snd.at("bush", b.at, 0.8, 0.7)
	if b.scrapes == 2: Snd.at(b.K.voice, b.at, 0.4, 0.85)

static func _gore(b: Foe, aw: float, off: float) -> Array:
	if b.t > 0.0: return [0.0, aw, 8.0 if b.t > 0.16 else 0.0]
	if b.one.is_empty() and not b.did: b.one = {"n": "attack", "t": 0.0, "d": 0.34}
	if not b.did and b.d < 1.35 * b.K.size and off < 1.0:
		b.did = true
		match Fight.struck(b.K.blow * 0.7, b, {"go": 7.5}):
			"parry": b.stagger(1.9)
			"block": b.stagger(0.6)
			"miss": b.did = false
	if b.st == "gore" and b.t < -0.22: b.set_about("rest", 0.85)
	return [7.5, b.yaw, 0.0]

static func _charge(b: Foe, dt: float, off: float) -> Array:
	b.dust -= dt
	if b.dust < 0.0:
		b.dust = 0.07
		Bits.burst("dust", b.at + Vector3(0, 0.1, 0), 2)
	if not b.did and b.d < 1.25 * b.K.size and off < 1.2:
		b.did = true
		match Fight.struck(b.K.blow, b, {"go": b.K.run, "charge": true}):
			"parry": b.stagger(1.9)
			"block": b.stagger(0.8)
			_:
				b.one = {"n": "attack", "t": 0.0, "d": 0.35}
				b.t = minf(b.t, 0.3)
	if b.t < 0.0 and b.st == "charge": b.set_about("rest", 1.15)
	return [b.K.run, b.yaw, 0.0]
