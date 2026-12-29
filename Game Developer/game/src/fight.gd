class_name Fight
extends Node3D
## His blows, his guard, his dash and his bow. What a blow weighs is in FEEL: a held breath, a shiver of the one who is struck, a shove, a mark, a sound, a small push of the eye.
## Never a shake of the picture (Robin). Main asks `flow(real)` how much of the time goes by, calls `tick` before the hero moves and `after` when all have moved.
## **Numbers to turn:** FEEL, STROKE, COST, BASH here; what each weapon does in data/weapons.json; what the foes do in data/foes.json. **A weapon more:** a row there and a shape.
##
## ---- for other systems (a role-playing kit, a potion, a trap) ----
##   Fight.his = func(n, foe, o) -> float       reckons what a blow of his takes, in place of n. o: {how: "light" "last" "heavy" "leap" "arrow" "bash" "skill", weapon, open, unaware, finish}. May write in o
##   Fight.theirs = func(n, foe, A) -> float    and what one of theirs takes, before his guard (foe null: a fall, a trap). Else n * 50 / (50 + his armour)
##   hero.struck, hero.hurt_by, hero.died; Foes.it.fell(foe, by)      signals; how foes are made and taken away stands at the top of src/foes.gd
##   Fight.skill("heavy", {on: func(): ..., dur, to: foe, step: 2.0, sound: "spell_go"}) -> bool      plays a stroke of STROKE (with a spear or a staff the thrust that answers to it); `on` is called as it lands, in place of the blow. False: not now
##   Fight.leap(place, 6.0, {on: func(): ...}) -> bool       he springs there (6.0: how hard up, m/s; a jump is 7.0) and comes down with a slam; `on` as his feet meet the ground
##   Fight.land(foe, n, {stun: s, slow: [share, s], push: m, big: true, from: place, how: "skill"}) -> "hit" "dead" "held"      a skill's blow on one, n reckoned by you (Fight.his is not asked),
##                                                          felt as a plain blow is; a shield does not stop it unless you say {"sly": true}
##   Fight.around(place, r) -> foes within it;  Fight.ahead(reach, arc) -> foes before him
##   Fight.feel("heavy", place)      only the pause, the push of the eye and the star;  hold(seconds), slow("last"), nudge("heavy"), mark(place, big) one by one
##   foe.shove(way, metres),  foe.stun(s),  foe.slow(share, s),  foe.stagger(s),  foe.open = s (blows bite harder)      what is done to one of them

static var it: Fight
static var his := Callable()
static var theirs := Callable()
static var arrows := -1            ## how many he has; -1: they never run out

## How it feels. Seconds and metres.
const FEEL := {
	# the held breath: for this long the world hardly moves
	"stop": {"light": 0.055, "last": 0.095, "heavy": 0.120, "kill": 0.065, "held": 0.060, "parry": 0.110, "hurt": 0.070, "hurt_hard": 0.115, "block": 0.045, "bash": 0.085, "arrow": 0.045, "again": 0.6},
	"lead": 0.018, "lead_hurt": 0.040,      ## it begins this long after the blow, so that what is held is a body already giving
	# and after it the world comes back slowly: [seconds, how fast it goes at first]
	"slow": {"parry": [0.32, 0.30], "slip": [0.45, 0.32], "finish": [0.22, 0.25], "last": [0.30, 0.22], "break": [0.25, 0.40]},
	# how far the eye goes nearer, once, and glides back
	"eye": {"light": 0.05, "last": 0.20, "heavy": 0.32, "kill": 0.34, "parry": 0.30, "hurt": 0.12, "hurt_hard": 0.32, "bash": 0.18},
	"throw": 3.0,          ## how fast a common blow throws the struck one (it comes to rest in half a metre)
	"throw_least": 1.15, "aside": 0.7,      ## a light cut: at least so much of that, and so much of it the way the blade went
	"shiver": 0.028,       ## how far the struck one shivers while the breath is held
	"blink": 0.26,         ## how pale it blinks
	"keep": 0.32,          ## a press made this long too early is kept, and answered as soon as he can
	"free": 0.10,          ## after a blow has landed he may do the next thing this soon
	"step": {"light": 1.05, "last": 1.35, "heavy": 1.7, "bash": 0.85},   ## how far a blow carries him to what he strikes at
	"chain": 0.62,         ## how long after a blow the next is still part of the same chain
	"wind": [0.18, 0.35],  ## held this long a blow is heavy, and this long full
	"gather": 0.055, "loose": 0.05,         ## the button still down so far into a cut, the blade waits drawn back; let go, it lands this soon after (never sooner than a quick press would)
	"parry": 0.24, "parry_boss": 0.19,      ## how long after the guard goes up it throws a blow back
	"slip": 0.20,          ## a dash begun this short a time before the blow is a perfect one
	"back": 0.35, "back_t": 5.0}            ## of what a blow took, this share of what he deals one who stands open comes back to him, for so long

## Each stroke: its poses (track, src/body/strokes.gd and stance.gd), how long it takes, and when in it the blow lands (hit, a part of the time). Without a track the arms are led by Stance (spear, fists).
static var STROKE := {}

## Made as the game begins and not as the script is read: the strokes are another script's, and which of two that know each other is read first is anybody's guess.
static func _table() -> void:
	if STROKE: return
	var S := Strokes.TRACK
	STROKE = {
		"cut1": {"track": S.cut1, "dur": 0.42, "hit": 0.32}, "cut2": {"track": S.cut2, "dur": 0.42, "hit": 0.33}, "last": {"track": S.cut3, "dur": 0.56, "hit": 0.34}, "heavy": {"track": S.heavy, "dur": 0.52, "hit": 0.22},
		"club": {"track": S.club, "dur": 0.50, "hit": 0.34}, "stab": {"dur": 0.44, "hit": 0.36}, "stab2": {"dur": 0.54, "hit": 0.40}, "stabh": {"dur": 0.50, "hit": 0.26},
		"fist": {"dur": 0.38, "hit": 0.34}, "fist2": {"dur": 0.38, "hit": 0.34, "left": true},
		"bash": {"track": Stance.TRACK.bash, "dur": 0.36, "hit": 0.30}, "kick": {"track": Stance.TRACK.kick, "dur": 0.50, "hit": 0.30}, "kick_low": {"track": Stance.TRACK.kick_low, "dur": 0.48, "hit": 0.30},
		# out of a leap: up to the pose at `ready`, held there while he falls, and the blow lands as his feet do
		"leapSlam": {"track": S.leapSlam, "dur": 0.70, "hit": 0.50, "ready": 0.35}, "leapStab": {"track": S.leapStab, "dur": 0.70, "hit": 0.50, "ready": 0.35}, "leapSpear": {"track": S.leapSpear, "dur": 0.70, "hit": 0.50, "ready": 0.35}}

## The row of blows with each kind of weapon, the heavy one, and the one out of a leap. Which of them can be wound up (held) has a heavy one.
const STROKES := {"sword": ["cut1", "cut2", "last"], "axe": ["club", "club"], "club": ["club", "club"], "spear": ["stab", "stab", "stab2"], "fist": ["fist", "fist2"]}
const HEAVY := {"sword": "heavy", "axe": "heavy", "club": "heavy", "spear": "stabh"}
const LEAPS := {"sword": "leapStab", "spear": "leapSpear", "axe": "leapSlam", "club": "leapSlam"}
const SHAFT := {"heavy": "stabh", "club": "stabh", "last": "stab2", "leapSlam": "leapSpear"}      ## a skill's stroke with a spear or a staff in his hands: swung down like a sword, its head would go into the ground
const PLAIN := {"name": "", "shape": "", "hand": "sword", "d": 10.0, "reach": 1.4, "k": 1.0, "cost": 5.0, "arc": 1.05, "bal": 1.0, "open": 1.5, "sound": "", "sheath": "", "both": false, "meets": 1.4}      ## what a weapon's row does not say

const THROUGH := {"shield": 0.2, "bare": 0.5}      ## what goes through a guard
const COST := {"heavy": 12.0, "dash": 14.0, "bash": 14.0, "block": 10.0, "block_bare": 18.0}
const BASH := {"reach": 1.65, "cd": 0.75, "d": 0.35, "kick": 0.85, "kick_d": 4.0, "throw": 5.5, "stagger": 0.55}
const LEAP := {"cost": 3.0, "m": 2.5, "most": 2.6, "least": 0.17}      ## a blow out of a leap: so many times the breath, so much harder, so far it carries him to whom he means

# ---- how the fight stands
static var tally := {}             ## what it came to, for tests: hits dealt taken parry block slip bash shots killed
static var pause := 0.0            ## the breath held, seconds left
static var draw := 0.0             ## how far the bow is drawn, 0 to 1
static var wind := 0.0             ## how long the heavy blow has been wound up
static var guards := false         ## his guard is asked for
static var raised := 9.0           ## and has been up so long
static var give := {}              ## a blow being taken on the guard: {K, t, dur}
static var chain := 0
static var chain_t := 0.0
static var hammer := 0             ## quick blows in a row: whoever has a shield learns them
static var back := 0.0             ## health that his own blows may still win back
static var near: Foe = null        ## the nearest that means him harm: the eye steps aside for it
static var aware := 0.0            ## something near means him harm
static var real := 0.0             ## the seconds of this frame, whatever the blows do to time

static var _lead := 0.0
static var _down := false          ## the strike key is held
static var _hammer_t := 0.0
static var _back_t := 0.0
static var _slow := [0.0, 1.0, 1.0]  ## seconds left, of how many, how fast at first
static var _want := 0.0            ## a blow, a dash, a bash pressed a moment too early
static var _want_dash := 0.0
static var _want_bash := 0.0
static var _bash_cd := 0.0
static var _spoke := false
static var _cut := {}              ## the stroke whose blade is on its way: {o, kind, arm, m, how, big, full, foe, met}
static var _eye := 0.0
static var _red := 0.0
static var _slipped := 0.0
static var _held := 0.0            ## how long the cut under way has waited with the button down
static var _ready := false         ## the wind-up has just become full: the blade catches the light
static var _was_tip := Vector3.ZERO
static var _along := Vector3.RIGHT
static var _rows := {}
static var _glass: ColorRect

# ---------------------------------------------------------------- what he fights with

## A row of data/weapons.json, whole.
static func row(n: String) -> Dictionary:
	if _rows.has(n): return _rows[n]
	var K: Dictionary = Data.table("weapons").get(n, {})
	if K.is_empty() and n: push_warning("no weapon '%s' in data/weapons.json" % n)
	var under: Dictionary = row(K.like) if K.has("like") else PLAIN
	_rows[n] = under.merged(K, true)
	return _rows[n]

## The one in his hand; his fists when there is none.
static func arm() -> Dictionary: return row(Hero.it.weapon if Hero.it.weapon and not Hero.it.put_away else "fists")

static func hand() -> String: return arm().hand

static func shielded() -> bool: return Hero.it.bears()

# ---------------------------------------------------------------- time and the eye

## How much of the time that goes by goes by in the world: a blow that lands holds its breath, a parry and a last blow slow it.
static func flow(secs: float) -> float:
	real = secs
	var left := secs
	var dt := 0.0
	if _lead > 0.0:
		var q := minf(_lead, left)
		_lead -= q
		left -= q
		dt = q
	if pause > 0.0 and left > 0.0:
		var q := minf(pause, left)
		pause -= q
		left -= q
		dt += q * 0.03
	if left > 0.0:
		var k := 1.0
		if _slow[0] > 0.0:
			_slow[0] -= left
			k = lerpf(_slow[2], 1.0, smoothstep(0.35, 1.0, 1.0 - maxf(0.0, _slow[0]) / _slow[1]))
		dt += left * k
	return dt

static func hold(s := 0.05, lead: float = FEEL.lead) -> void:
	if pause <= 0.0: _lead = lead
	pause = maxf(pause, s)

static func slow(what: String) -> void:
	var q: Array = FEEL.slow[what]
	if _slow[0] > q[0]: return
	_slow = [q[0], q[0], q[1]]

## The eye goes a little nearer, once.
static func nudge(what: String) -> void: _eye = maxf(_eye, FEEL.eye[what])

static func mark(at: Vector3, big := false) -> void: Edge.strike(at, 1.0 if big else 0.0)

static func feel(how: String, at: Vector3) -> void:
	mark(at, how != "light")
	hold(FEEL.stop.get(how, 0.055))
	nudge(how if FEEL.eye.has(how) else "light")

# ---------------------------------------------------------------- his hands

static func _keys(h: Hero, I: Hands) -> void:
	if I.away and h.weapon and h.one.is_empty(): h.wield(h.weapon, h.shield, not h.put_away)
	I.away = false
	if (I.guard and not guards or I.strike and not _down) and h.put_away: h.wield(h.weapon, h.shield, false)
	if I.guard != guards:
		if I.guard:
			_drop()
			raised = 0.0
		else: draw = 0.0
		guards = I.guard
	if I.strike != _down:
		_down = I.strike
		if _down:
			_drop()
			if guards and hand() == "bow": _loose()
			elif guards: bash()
			else: swing()

## Something begun that must never keep him from a blow, a guard or a dash (an act marked `soft`: eating, drawing a weapon): it is cut short, and what it was for is done.
static func _drop() -> void:
	var o := Hero.it.one
	if not o.has("soft"): return
	Hero.it.one = {}
	if not o.has("did") and o.has("on"): o.on.call()

static func let_go() -> void:
	guards = false
	_down = false
	_want = 0.0
	_want_dash = 0.0
	_want_bash = 0.0
	draw = 0.0
	wind = 0.0
	give = {}
	_cut = {}
	Main.it.hands.aim = false
	Hero.it.facing = false

static func _can() -> bool:
	var h := Hero.it
	return not (h.down or h.fixed != null or h.swim)

## A blow that has done its work no longer holds him.
static func _free(o: Dictionary) -> bool:
	return o.is_empty() or o.has("blow") and o.t > o.dur * o.hit + FEEL.free

# ---------------------------------------------------------------- what he strikes at

## The one in reach nearest to the way he looks.
static func target(reach: float) -> Foe:
	var h := Hero.it
	var look: float = Main.it.view.yaw
	var best: Foe = null
	var m := 1e9
	for q in Foes.list:
		if not q.alive or q.d > reach + 3.0: continue
		var dx := q.at.x - h.at.x
		var dz := q.at.z - h.at.z
		var d: float = Vector2(dx, dz).length() - q.K.r
		if d > reach + 0.9 or absf(q.at.y - h.at.y) > 1.8: continue
		var a := absf(angle_difference(look, atan2(dx, dz)))
		if a > 1.25 and d > 0.7: continue
		if d + a < m:
			m = d + a
			best = q
	return best

static func around(at: Vector3, r: float) -> Array[Foe]:
	var l: Array[Foe] = []
	for q in Foes.list: if q.alive and Vector2(q.at.x - at.x, q.at.z - at.z).length() - q.K.r < r and absf(q.at.y - at.y) < 2.5: l.append(q)
	return l

static func ahead(reach: float, arc := 1.05) -> Array[Foe]:
	var l: Array[Foe] = []
	for q in Foes.list: if q.alive and _finds(q, reach, arc): l.append(q)
	return l

## Whether a blow so long and so wide reaches him, and no wall is between.
static func _finds(q: Foe, reach: float, arc: float) -> bool:
	var h := Hero.it
	var d: float = Vector2(q.at.x - h.at.x, q.at.z - h.at.z).length() - q.K.r
	if d > reach or absf(angle_difference(h.yaw, _way_to(q.at))) > (1.7 if d < 0.4 else arc) or absf(q.at.y - h.at.y) > 1.8: return false
	return d < 0.5 or World.clear(h.at + Vector3(0, 1.1, 0), q.at + Vector3(0, 1.1, 0)) > 0.98 or World.clear(h.at + Vector3(0, 1.6, 0), q.at + Vector3(0, 1.6, 0)) > 0.98

static func _way_to(at: Vector3) -> float: return atan2(at.x - Hero.it.at.x, at.z - Hero.it.at.z)

static func _face(foe: Foe) -> void: Hero.it.face_to = _way_to(foe.at) if foe else null

## A step to where the blow finds it, over the time the blow takes: what carries him there is the blow itself. close: the part of his reach he stops at before the one he strikes.
static func _step_in(foe: Foe, reach: float, t: float, most: float, close := 0.62) -> void:
	var h := Hero.it
	var u := Vector3(foe.at.x - h.at.x, 0.0, foe.at.z - h.at.z)
	var gap := clampf(u.length() - foe.K.r - reach * close, 0.0, most)
	u = u.normalized()
	h.step = {"x": u.x * gap / t, "z": u.z * gap / t, "t": t} if gap > 0.04 else null

# ---------------------------------------------------------------- the blow

static func swing() -> void:
	var h := Hero.it
	var A := arm()
	var k: String = A.hand
	if not _can() or k == "bow": return
	if h.dash or not _free(h.one):
		_want = FEEL.keep
		return
	if h.jumped and not h.ground and _from_above(k): return
	_want = 0.0
	if not h.tire(A.cost): return
	var foe := target(A.reach + 0.75)
	_face(foe)
	var L: Array = A.get("strokes", STROKES[k])
	chain = (chain + 1) % L.size() if chain_t > 0.0 else 0
	var last := chain == 2
	var n: String = L[chain]
	var s: Dictionary = _quick(STROKE[n], A)
	if foe: _step_in(foe, A.reach, s.dur * s.hit, FEEL.step.last if last else FEEL.step.light)
	_spoke = false
	if not last:
		hammer += 1
		_hammer_t = 0.0
	var o := {"face": true, "blow": true, "slow": 0.5, "k": 42.0, "kind": k, "end": last, "foe": foe, "arm": A,
		"on": func() -> void: chain_t = FEEL.chain,
		"done": func() -> void:
			_face(null)
			if _down and HEAVY.has(k): wind = 0.001
			elif _down: swing()}
	if HEAVY.has(k): o.waits = true
	_blow(n, o.merged(s), 1.5 if last else 1.0, "last" if last else "light", last)

static func _quick(s: Dictionary, A: Dictionary) -> Dictionary:
	var q: float = A.get("quick", 1.0) * Hero.it.stat("haste")
	return s if q == 1.0 else s.merged({"dur": s.dur / q}, true)

static func _blow(n: String, o: Dictionary, m: float, how: String, big: bool, full := false) -> void:
	var h := Hero.it
	h.act(n if o.has("track") else "idle", o)
	_cut = {"o": h.one, "kind": o.kind, "arm": o.arm, "m": m, "how": how, "big": big, "full": full, "foe": o.foe, "met": []}

static func _heavy() -> void:
	var h := Hero.it
	var full: bool = wind >= FEEL.wind[1]
	wind = 0.0
	if not h.tire(COST.heavy): return
	var A := arm()
	var foe := target(A.reach + 1.4)
	var n: String = HEAVY[A.hand]
	var s := _quick(STROKE[n], A)
	_face(foe)
	if foe: _step_in(foe, A.reach, s.dur * s.hit, FEEL.step.heavy)
	_spoke = true
	hammer = 0
	Snd.play("heavy")
	_blow(n, {"face": true, "blow": true, "slow": 0.3, "k": 44.0, "kind": A.hand, "end": true, "foe": foe, "arm": A,
		"done": func() -> void:
			_face(null)
			chain = 2
			chain_t = 0.3}.merged(s), 2.4 if full else 1.6, "heavy", true, full)

# ---------------------------------------------------------------- the blow out of a leap

## How long until his feet are down.
static func _till_ground() -> float:
	var h := Hero.it
	if h.ground: return 0.0
	var g: float = Hero.MOVE.g
	var t := 0.25
	for i in 2:
		var x := h.at.x + h.v.x * t
		var z := h.at.z + h.v.z * t
		var under := maxf(World.floor_at(x, z, h.at.y), World.water(x, z) - 1.18)
		t = (h.v.y + sqrt(maxf(0.0, h.v.y * h.v.y + 2.0 * g * maxf(0.0, h.at.y - under)))) / g
	return t

## Struck in the air, the blow is drawn up over him, waits while he falls and comes down with him: the axe and the club slam, the sword and the spear are driven in point first.
## Too near the ground for that, it comes as a common one as soon as he stands. False: with this in his hand there is no such blow.
static func _from_above(k: String) -> bool:
	if not LEAPS.has(k): return false
	var left := _till_ground()
	if left < LEAP.least:
		_want = FEEL.keep
		return true
	_want = 0.0
	var A := arm()
	if not Hero.it.tire(A.cost * LEAP.cost): return true
	var n: String = LEAPS[k]
	var slam := n == "leapSlam"
	if slam: A = A.merged({"reach": A.reach + 0.30, "arc": 1.5}, true)
	var foe := target(A.reach + LEAP.most)
	_face(foe)
	if foe: _step_in(foe, A.reach, left, LEAP.most, 0.50)
	_spoke = false
	hammer = 0
	Snd.play("heavy", 0.7, 1.1)
	_blow(n, _leaping(n, k, A, foe, slam), LEAP.m, "leap", true, true)
	return true

static func _leaping(n: String, k: String, A: Dictionary, foe: Foe, slam: bool) -> Dictionary:
	return {"face": true, "blow": true, "slow": 0.3, "k": 44.0, "kind": k, "end": true, "foe": foe, "arm": A, "leap": n, "slam": slam,
		"done": func() -> void:
			_face(null)
			chain = 0
			chain_t = 0.0}.merged(STROKE[n])

## The blow keeps time with the fall: up to its height at once, still there, and down in the last tenth of a second.
static func _falling(h: Hero, o: Dictionary, dt: float) -> void:
	if o.has("comes") or Main.it.hands.jump: return
	var left := _till_ground()
	var need: float = o.dur * o.hit - o.t
	if h.swim or h.down:
		h.one = {}
		_cut = {}
	elif left > need and o.t + dt > o.dur * o.ready: o.t = maxf(o.t, o.dur * o.ready) - dt      # the hero adds it again
	elif left < need: o.t += dt * (need / maxf(0.02, left) - 1.0)
	if left <= o.dur * (o.hit - o.ready): o.comes = true

## An axe or a club that comes down with all his weight shakes what it lands on.
static func _slams(h: Hero) -> void:
	var at := h.at + Vector3(sin(h.yaw), 0.0, cos(h.yaw)) * 1.15
	at.y = maxf(World.height(at.x, at.z), h.at.y) + 0.06
	Snd.at("leap_slam", at, 1.4, 0.95)
	Bits.cloud(at, 1.4)
	if Bits.under(at) == "":
		Bits.burst("clod", at, 9, 0.8, 1.2)
		Bits.burst("stone", at, 6, 0.6)
	for q in Foes.list:      # who stands by it and was not struck is put off his feet a moment
		if q.alive and not q in _cut.met and not q.K.boss and q.at.distance_to(at) < 1.9: q.stagger(0.45)

# ---------------------------------------------------------------- what a skill asks for

static func skill(n: String, o := {}) -> bool:
	var h := Hero.it
	if hand() == "spear": n = SHAFT.get(n, n)
	if not _can() or h.dash or not _free(h.one) or not STROKE.has(n): return false
	var to: Foe = o.get("to")
	var s: Dictionary = STROKE[n]
	var dur: float = o.get("dur", s.dur)
	_face(to)
	if to and o.has("step"): _step_in(to, arm().reach, dur * s.hit, o.step)
	if o.has("sound"): Snd.play(o.sound)
	_cut = {}
	h.act(n if s.has("track") else "idle", {"face": true, "blow": true, "slow": 0.3, "k": 44.0, "kind": hand(), "end": true, "foe": to, "arm": arm(), "done": func() -> void: _face(null)}.merged(s).merged(o, true))
	_spoke = o.has("sound")
	return true

static func leap(to: Vector3, up := 6.0, o := {}) -> bool:
	var h := Hero.it
	if not _can() or h.dash or not h.ground or not _free(h.one): return false
	var g: float = Hero.MOVE.g
	var rise := World.floor_at(to.x, to.z, to.y + 0.5) - h.at.y
	up = maxf(up, sqrt(maxf(0.0, 2.0 * g * (rise + 0.3))))
	var t := (up + sqrt(maxf(0.0, up * up - 2.0 * g * rise))) / g
	h.face_to = _way_to(to)
	h.spring = up
	Main.it.hands.jump = true
	h.step = {"x": (to.x - h.at.x) / t, "z": (to.z - h.at.z) / t, "t": t}
	_cut = {}
	_spoke = true
	var n := "leapSpear" if hand() == "spear" else "leapSlam"
	h.act(n, _leaping(n, hand(), arm(), null, false).merged(o, true))
	return true

## A skill's blow on one foe: see the head of this file.
static func land(q: Foe, n: float, o := {}) -> String:
	if q == null or not q.alive: return ""
	var from: Vector3 = o.get("from", Hero.it.at)
	var big: bool = o.get("big", false)
	var u := Vector3(q.at.x - from.x, 0.0, q.at.z - from.z)
	u = u.normalized() if u.length() > 0.01 else Vector3(sin(Hero.it.yaw), 0, cos(Hero.it.yaw))
	var at: Vector3 = q.at - u * q.K.r * 0.75 + Vector3(0, q.K.tall * 0.65, 0)
	var r := q.hurt(n, from, 1.9 if big else 0.85, {"him": true, "how": "skill", "reckoned": true}.merged(o, true))
	if r == "held":
		Edge.strike(at - u * 0.25)
		hold(FEEL.stop.held)
		return r
	if r != "dead":
		if o.get("stun", 0.0) > 0.0: q.stun(o.stun)
		if o.has("slow"): q.slow(o.slow[0], o.slow[1])
	if o.get("push", 0.0) > 0.0: q.shove(u, o.push)
	Snd.play("hit_great" if big else "hit", 1.0, randf_range(0.95, 1.06))
	feel("kill" if r == "dead" else "heavy" if big else "light", at)
	if r == "dead": _felled(q, false)
	return r

# ---------------------------------------------------------------- the blade finds what it finds

## The blade as it is now, from the hand to its point.
static func _blade() -> Array:
	var h := Hero.it
	var g: Node3D = h.fig.grip.get("R")
	if g == null: return [h.at + Vector3(0, 1.2, 0), h.at + Vector3(sin(h.yaw), 1.2, cos(h.yaw))]
	var far := maxf(0.12, _length(g))
	return [g.global_transform * Vector3(0, far * 0.2, 0), g.global_transform * Vector3(0, far, 0)]

static func _length(g: Node3D) -> float:
	var far := 0.0
	for m in g.get_children(): if m is MeshInstance3D and m.mesh: far = maxf(far, m.mesh.get_aabb().end.y)
	return far

## He whom the blow was meant for is struck at the blow's own instant, the others as the blade comes to them.
static func _sweep() -> void:
	if _cut.is_empty(): return
	var h := Hero.it
	var o: Dictionary = _cut.o
	var T: float = o.dur * o.hit
	var b := _blade()
	if o.t > T - 0.10 and b[1].distance_to(_was_tip) > 0.004: _along = (b[1] - _was_tip).normalized()
	_was_tip = b[1]
	if not is_same(h.one, o) and o.t < T:   # he let it go: a dash, a guard, a blow that struck him
		_cut = {}
		return
	if o.t < T - 0.03 or o.has("leap") and not o.has("comes"): return
	var over: bool = o.t > T + 0.07 or not is_same(h.one, o)
	for q in Foes.list.duplicate():
		if q in _cut.met or not q.alive or q.d > 5.0 or not _finds(q, _cut.arm.reach + (0.35 if _cut.big else 0.1), _cut.arm.arc): continue
		var close := Geometry3D.get_closest_points_between_segments(b[0], b[1], q.at + Vector3(0, 0.2, 0), q.at + Vector3(0, q.K.tall, 0))
		if close[0].distance_to(close[1]) < q.K.r + 0.20 or over or q == _cut.foe and o.t >= T: _bite(q, close[0])
		if _cut.is_empty(): return
	if o.t >= T and o.get("slam", false):
		o.slam = false
		_slams(h)
	if over: _cut = {}

## The blade finds one. at: where on the blade.
static func _bite(q: Foe, at: Vector3) -> void:
	var h := Hero.it
	var A: Dictionary = _cut.arm
	var again: bool = not _cut.met.is_empty()
	var big: bool = _cut.big
	var blade: bool = _cut.kind != "spear" and _cut.kind != "fist"
	_cut.met.append(q)
	var u := Vector3(q.at.x - h.at.x, 0.0, q.at.z - h.at.z).normalized()
	if blade: at += _along * 0.20      # where the blade will be when the breath is held
	at = Vector3(q.at.x, clampf(at.y, q.at.y + q.K.tall * 0.35, q.at.y + q.K.tall * 0.86), q.at.z) - u * q.K.r * 0.75
	tally.hits += 1
	var opened := q.open > 0.0
	var dmg: float = (A.d + h.more("blow")) * h.stat("blow") * _cut.m * (A.open if opened else 1.0) * randf_range(0.9, 1.1)
	if A.has("back") and (q.calm() or absf(angle_difference(q.yaw, atan2(-u.x, -u.z))) > 1.9): dmg *= A.back      # from behind, or before he has noticed
	# one who stands open takes the finishing blow: it ends him, or takes a third of what is left
	var finish: bool = opened and big and q.K.man
	if finish: dmg = maxf(dmg, q.hp + 1.0 if q.hp <= maxf(40.0, q.hp_max * 0.4) and not q.K.boss else q.hp * (0.15 if q.K.boss else 0.33))
	var o := {"sly": true, "him": true, "how": _cut.how, "weapon": h.weapon, "open": opened, "finish": finish}
	for m: String in ["hook", "crush"]: if A.has(m): o[m] = A[m]
	if blade: o.along = _along
	var was := q.hp
	var r := q.hurt(dmg, h.at, A.k * (0.85 if not big else 1.9 if _cut.full or _cut.how == "last" else 1.7), o)
	if r == "held":      # the shield stops it dead: his weapon is thrown back, and the row of blows is broken
		Edge.strike(at - u * 0.25)
		Bits.burst("spark", at - u * 0.3, 5, 0.0, 0.8, -u * 1.5)
		hold(FEEL.stop.held)
		if h.one.has("blow") and h.one.get("track"): h.one.bite = true
		chain = 0
		chain_t = 0.0
		return
	if opened: _win_back(maxf(0.0, was - maxf(0.0, q.hp)))
	var fell := r == "dead"
	if not fell and q.bal_up((26.0 if big else 11.0) * A.bal): slow("break")
	var how := "kill" if fell else "heavy" if _cut.full else "last" if big or opened else "light"
	# what is seen, heard and felt of a blow that bites
	Edge.strike(at, 1.0 if big or opened else 0.0)
	if blade: Edge.gash(at, _along, 1.0 if big or opened else 0.0)
	Snd.play(A.sound if A.sound else "hit_great" if big or opened else "hit", 1.0, randf_range(0.95, 1.06))
	if big or opened: Snd.play("thud", 0.5, 0.75)
	hold(FEEL.stop[how] * (FEEL.stop.again if again else 1.0))
	nudge(how)
	if fell or finish: _felled(q, finish)

## A blow that killed, or finished one who stood open: the last of them falls in a slowed moment.
static func _felled(q: Foe, finish: bool) -> void:
	hammer = 0
	var more := false
	for b in Foes.list: if b != q and b.awake() and b.d < 14.0: more = true
	if finish: Foes.falter(Foes.WAYS.fear, Foes.WAYS.fear_t, q)
	if not q.alive and not more and q.K.blows: slow("last")
	elif finish: slow("finish")

static func _win_back(dealt: float) -> void:
	if back <= 0.0 or dealt <= 0.0: return
	var q := minf(back, dealt * FEEL.back)
	back -= q
	Hero.it.heal(q)

## With the guard up the blow becomes a push: the shield, or with no shield a kick. It breaks a guard; one with no guard up it only jars.
static func bash() -> void:
	var h := Hero.it
	if not _can(): return
	if h.dash or not _free(h.one) or _bash_cd > 0.0:
		_want_bash = FEEL.keep
		return
	_want_bash = 0.0
	if not h.tire(COST.bash): return
	var foe := target(BASH.reach + 0.5)
	var foot := not shielded()
	var n := "bash" if not foot else "kick" if foe == null or foe.K.tall > 1.25 else "kick_low"
	var s: Dictionary = STROKE[n]
	_face(foe)
	if foe: _step_in(foe, BASH.reach, s.dur * s.hit, FEEL.step.bash, 0.50 if foot else 0.48)
	_bash_cd = BASH.cd
	hammer = 0
	Snd.play("dash", 0.8, 0.95 if foot else 0.8)
	var o := h.act("bash", {"foe": foe, "face": true, "bash": true, "slow": 0.2 if foot else 0.35, "k": 50.0, "on": _bash_lands, "done": func() -> void: _face(null)}.merged(s))
	if foot: o.kick = true
	# both his feet leave the ground at once and come down with the push, the front one first; one after the other, the back leg would be left far behind
	for q: Body.Foot in [h.body.foot_l, h.body.foot_r]:
		if q.away: continue
		q.t = 0.0
		q.fx = q.x
		q.fz = q.z
		q.fy = q.yaw
		q.dur = s.dur * s.hit * (1.0 if q.side > 0.0 else 1.35)
		q.lift = 0.05

static func _bash_lands() -> void:
	var h := Hero.it
	var foot: bool = h.one.has("kick")
	var bare: float = BASH.kick if foot else 1.0
	var any := false
	for q in ahead(BASH.reach - 0.35, 0.95):
		var u := Vector3(q.at.x - h.at.x, 0.0, q.at.z - h.at.z).normalized()
		any = true
		tally.bash += 1
		var at: Vector3 = q.at - u * q.K.r + Vector3(0, minf(1.2, q.K.tall * 0.7), 0)
		if q.up > 0.0:   # his guard is beaten open
			q.up = 0.0
			q.no_up = Foes.WAYS.no_guard
			q.stagger(BASH.stagger * bare)
			q.open = maxf(q.open, 0.7)
			Snd.at("shield_break", at, 1.1)
			Bits.burst("chip", at, 14, 0.3, 1.2, u * 1.0)
			Edge.clash(at, 0.7)
		else:
			q.hurt(BASH.kick_d if foot else arm().d * BASH.d, h.at, 0.5, {"him": true, "how": "bash", "weapon": h.weapon})
			# caught as he draws back, he loses the blow
			if q.alive and q.st == "wind" and not q.K.boss and not q.a.heavy: q.stagger(0.45)
			Edge.strike(at)
		q.push += u * BASH.throw * bare * (0.25 if q.K.boss else 1.0 if q.K.man else 0.8)
		if q.alive and q.bal_up(24.0 * bare): slow("break")
		for w in Foes.list:   # one he is thrown into staggers with him
			if w != q and w.alive and w.K.man and not w.K.boss and w.at.distance_to(q.at + u * 0.8) < 0.9: w.stagger(0.45)
	if not any: return
	if not foot: Snd.play("block", 0.9, 0.7)
	Snd.play("thud", 1.0 if foot else 0.7, 1.05 if foot else 0.9)
	hold(FEEL.stop.bash)
	nudge("bash")

# ---------------------------------------------------------------- struck

## Struck by b with a blow A (a row of data/foes.json): thrown back in the instant the guard goes up, dulled behind it, gone by in the dash. "miss", "parry", "block" or "hit".
static func struck(n: float, b: Foe, A := {}) -> String: return hit(b, n, b.at, A)

## b may be null: a fall, a trap, a spell. A.sure: no guard and no dash helps.
static func hit(b: Foe, n: float, from: Vector3, A := {}) -> String:
	var h := Hero.it
	var sure: bool = A.get("sure", false)
	if h.dash and not sure:
		if b: slipped(b)
		return "miss"
	if h.down: return "miss"
	h.fixed = null      # struck where he sits, he is on his feet
	var u := Vector3(h.at.x - from.x, 0.0, h.at.z - from.z)
	u = u.normalized() if u.length() > 0.01 else Vector3(sin(h.yaw), 0, cos(h.yaw)) * -1.0
	var off := absf(angle_difference(h.yaw, atan2(-u.x, -u.z)))
	var up: bool = not sure and guards and hand() != "bow" and (h.one.is_empty() or h.one.has("bash")) and off < 1.35
	h._hurt = 0.0
	if up and b and raised < (FEEL.parry_boss if b.K.boss else FEEL.parry):
		_parried(b, u)
		return "parry"
	n = theirs.call(n, b, A) if theirs.is_valid() else n * 50.0 / (50.0 + h.more("armour"))
	if up: n = _blocked(n, u, A.get("heavy", false))
	else: _hit(n, b, u, A)
	tally.taken += n
	back = minf(back + n * 0.5, h.hp_max * 0.4)
	_back_t = FEEL.back_t
	h.hp -= n
	h.hurt_by.emit(b, n)
	if h.hp <= 0.0 and not h.down: _die()
	return "block" if up else "hit"

## What a blow of n is to him, in hundredths of his whole health: whether it staggers him hangs on that and not on the number, which may go into the thousands.
static func _weighs(n: float) -> float: return n * 100.0 / Hero.it.hp_max

static func _parried(b: Foe, u: Vector3) -> void:
	var h := Hero.it
	tally.parry += 1
	Snd.play("parry")
	hold(FEEL.stop.parry)
	slow("parry")
	nudge("parry")
	h.shove = u * 1.2
	give = {"K": Strokes.PARRY, "t": 0.0, "dur": 0.42}
	b.open = 1.9
	b.bal_up(45.0)
	b.open = maxf(b.open, 1.9)
	b.push -= u * 2.2
	chain = 0
	hammer = 0
	h.body.knock(u.x, u.z, 0.35)
	var at := h.at - u * 0.62 + Vector3(0, 1.15, 0)
	Edge.clash(at)
	Edge.strike(at, 1.0)
	Bits.burst("spark", at, 20, 0.0, 1.2, -u * 1.2)
	Foes.falter(Foes.WAYS.shock, Foes.WAYS.shock_t, b)

static func _blocked(d: float, u: Vector3, heavy: bool) -> float:
	var h := Hero.it
	var sh := shielded()
	d *= (THROUGH.shield if sh else THROUGH.bare) * (1.6 if heavy else 1.0)
	h.tire((COST.block if sh else COST.block_bare) * (1.8 if heavy else 1.0))
	Snd.play("block", 1.1 if heavy else 1.0, 0.85 if heavy else 1.0)
	hold(FEEL.stop.block)
	var hard := heavy or _weighs(d) > 9.0
	h.shove = u * (3.5 if hard else 1.5)
	give = {"K": Strokes.BLOCK, "t": 0.0, "dur": 0.40 if hard else 0.26}
	h.body.knock(u.x, u.z, 0.9 if hard else 0.5)
	Bits.burst("chip" if sh else "spark", h.at - u * 0.5 + Vector3(0, 1.15, 0), 7 if hard else 4)
	Edge.strike(h.at - u * 0.5 + Vector3(-u.z * 0.3, 1.5, u.x * 0.3), 0.7 if hard else 0.0)      # at the shield's upper rim, to the left of his head: lower down his own back hides it
	tally.block += 1
	return d

static func _hit(d: float, b: Foe, u: Vector3, A: Dictionary) -> void:
	var h := Hero.it
	var charge: bool = A.get("charge", false)
	var hard: bool = _weighs(d) > 14.0 or A.get("heavy", false) or A.get("ring", 0.0) > 0.0 or charge
	Snd.play("hurt")
	Snd.play("hit_great", 0.8 if hard else 0.6, 0.85 if hard else 1.0)
	hold(FEEL.stop.hurt_hard if hard else FEEL.stop.hurt, FEEL.lead_hurt)
	nudge("hurt_hard" if hard else "hurt")
	h.one = {}
	_cut = {}
	if (charge or A.get("ring", 0.0) > 0.0) and h.ground:   # it takes him off his feet
		var w := u
		if charge and b:   # to the side of its way that he stands on: thrown straight ahead he rode in the middle of the beast that came on after him
			var l := cos(b.yaw) * (h.at.x - b.at.x) - sin(b.yaw) * (h.at.z - b.at.z)
			w = (u * 0.5 + Vector3(cos(b.yaw), 0, -sin(b.yaw)) * (1.0 if l >= 0.0 else -1.0)).normalized()
		h.shove = w * 8.5
		h.v = Vector3(w.x * 6.2, 3.1, w.z * 6.2)
		h.ground = false
		h.still = false
		h.air = 0.0
	else: h.shove = u * (6.0 if hard else 2.6)
	h.body.knock(u.x, u.z, 2.0 if hard else 1.6)
	# where it bites him: a beast at its own height, a man at the breast
	var at := h.at + Vector3(0, 1.25 if b == null or b.K.man else clampf(b.K.tall * 0.85, 0.6, 1.3), 0) - u * 0.08
	Edge.strike(at, 1.0 if hard else 0.0)
	if not charge: Edge.gash(at, Vector3(u.z, -0.9, -u.x), 1.0 if hard else 0.0)
	h.fig.flash(0.24)
	Bits.burst("blood", h.at + Vector3(0, 1.2, 0) - u * 0.15, 8 if hard else 5, 0.0, 0.9, u * 1.8)
	if hard: h.act("hit", {"from": 0.05, "to": 0.75, "dur": 0.42, "hit": 2.0, "k": 34.0, "slow": 0.4, "hurt": true})
	else: h.act("idle", {"track": Strokes.TRACK.flinch, "side": 1.0 if sin(atan2(-u.x, -u.z) - h.yaw) > 0.3 else -1.0, "dur": 0.30, "hit": 2.0, "slow": 0.55, "hurt": true})
	draw = 0.0
	wind = 0.0
	# the edge of the picture reddens on the side the blow came from
	if _glass == null: return
	var yaw: float = Main.it.view.yaw
	_red = maxf(_red, clampf(0.4 + _weighs(d) / 40.0, 0.4, 1.0))
	(_glass.material as ShaderMaterial).set_shader_parameter("from", Vector2(u.x * cos(yaw) - u.z * sin(yaw), u.x * sin(yaw) + u.z * cos(yaw)).normalized())

static func _die() -> void:
	var h := Hero.it
	h.hp = 0.0
	h.down = true
	let_go()
	slow("last")
	h.act("death", {"dur": 1.4, "hit": 2.0, "root": true, "stay": true, "k": 16.0})
	Snd.play("die")
	h.died.emit()

## A dash that began in the last instant before the blow: the world slows, his breath comes back, and whoever struck stands open.
static func slipped(b: Foe) -> void:
	var h := Hero.it
	if h.dash.is_empty() or h.dash.t > FEEL.slip or _slipped > 0.0: return
	_slipped = 0.5
	tally.slip += 1
	slow("slip")
	nudge("parry")
	Snd.play("dash", 0.7, 1.5)
	b.open = maxf(b.open, 1.2)
	b.bal_up(30.0)
	h.breath = minf(h.breath_max, h.breath + COST.dash)
	# what tells it: dust stands where his feet were, and whoever struck goes on after his own blow and has no other ready
	var was: Vector3 = h.at - Vector3(h.dash.x, 0.0, h.dash.z) * Hero.MOVE.dash * h.dash.t
	Bits.cloud(was, 0.9)
	b.overreach(Vector3(was.x - b.at.x, 0.0, was.z - b.at.z).normalized())

## Asked by the hero as the key is pressed: whether the dash is his to take, and it is paid for. A dash breaks off whatever he was about.
static func may_dash(h: Hero) -> bool:
	_drop()
	if h.breath < Hero.BREATH.least: return false
	wind = 0.0
	_want = 0.0
	_want_bash = 0.0
	h.tire(COST.dash)
	h.step = null
	Snd.play("dash")
	return true

# ---------------------------------------------------------------- the bow

static func armed() -> bool: return arrows != 0

static func _loose() -> void:
	var h := Hero.it
	if draw < 0.08 or not armed(): return
	var A := arm()
	var k := draw
	var f := Vector3(sin(h.yaw), 0, cos(h.yaw))
	var p := h.at + f * 0.75 + Vector3(-f.z, 0, f.x) * 0.10 + Vector3(0, 1.45, 0)
	var v := Arrows.strayed(Arrows.toward(p, Arrows.mark(h), A.speed * (0.55 + 0.45 * k), A.drop, A.sure * (0.4 + 0.6 * k)), k)
	Arrows.it.send({"p": p, "v": v, "g": A.drop, "from": Vector3(h.at.x, p.y, h.at.z), "d": (A.d + h.more("blow")) * h.stat("blow") * (0.22 + 0.78 * k * k), "full": k > 0.96})
	if arrows > 0: arrows -= 1
	tally.shots += 1
	draw = 0.0
	Snd.play("shoot", 0.55 + 0.4 * k)
	h.act("bow_shoot", {"from": 0.18, "to": 0.52, "dur": 0.32, "hit": 2.0, "face": true, "k": 40.0, "slow": 0.6})

# ---------------------------------------------------------------- one frame

static func start(m: Main) -> void:
	_table()
	_rows = {}
	tally = {"hits": 0, "dealt": 0.0, "taken": 0.0, "parry": 0, "block": 0, "slip": 0, "bash": 0, "shots": 0, "killed": 0}
	pause = 0.0
	_lead = 0.0
	_slow = [0.0, 1.0, 1.0]
	chain = 0
	chain_t = 0.0
	hammer = 0
	back = 0.0
	aware = 0.0
	raised = 9.0
	arrows = -1
	near = null
	his = Callable()
	theirs = Callable()
	_red = 0.0
	_eye = 0.0
	it = Fight.new()
	it.name = "Fight"
	m.add_child(it)
	it.add_child(Arrows.new())
	let_go()
	var glass := CanvasLayer.new()
	glass.layer = 0
	it.add_child(glass)
	_glass = ColorRect.new()
	_glass.set_anchors_preset(Control.PRESET_FULL_RECT)
	_glass.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var red := ShaderMaterial.new()
	red.shader = load("res://shaders/hurt.gdshader")
	_glass.material = red
	_glass.visible = false
	glass.add_child(_glass)

static func tick(dt: float, secs: float) -> void:
	var h := Hero.it
	var I: Hands = Main.it.hands
	_keys(h, I)
	var k := hand()
	Foes.clock += dt
	chain_t -= dt
	raised += dt
	_bash_cd -= dt
	_slipped -= secs
	_hammer_t += dt
	if _hammer_t > 1.2: hammer = 0
	_back_t -= dt
	if _back_t < 0.0: back = maxf(0.0, back - 12.0 * dt)
	_gather(h, h.one, dt)
	var o := h.one
	# the blade is heard as it whips, not when he is pressed to it
	if o.has("blow") and not _spoke and o.t > o.dur * o.hit - 0.075:
		_spoke = true
		if o.get("leap") == "leapStab": Snd.play("leap_stab", 1.3)
		else: Snd.play("spear" if o.kind == "spear" else "swish", 1.6 if o.end else 1.4, 1.4 if o.kind == "fist" else 0.95 if o.end or o.kind != "sword" else 1.15)
	# the guard comes up as soon as the blow has landed, or takes the place of one only just begun
	if guards and k != "bow" and o.has("blow") and not (o.has("leap") and o.t < o.dur * o.hit) and (_free(o) or o.t < 0.05 or _held > 0.0):
		h.one = {}
		h.step = null
		_face(null)
		if o.t < o.dur * o.hit: _cut = {}
		raised = 0.0
	# what was pressed a moment too early
	if _want > 0.0:
		_want -= secs
		if h.dash.is_empty() and _free(h.one): swing()
	if _want_bash > 0.0:
		_want_bash -= secs
		if guards and h.dash.is_empty() and _free(h.one) and _bash_cd <= 0.0: bash()
	if I.dodge and h.dash: _want_dash = 0.18
	if _want_dash > 0.0:
		_want_dash -= secs
		I.dodge = h.dash.is_empty()
		if I.dodge: _want_dash = 0.0
	_watch(h, k, dt)
	_hold_ready(h, I, k, dt)
	Arrows.it.tick(dt, secs)

## A press draws the blade back at once, and only letting go sends it. Let go soon, it lands as soon as ever; held on, it becomes the heavy blow with no light one before it.
static func _gather(h: Hero, o: Dictionary, dt: float) -> void:
	if o.has("leap"): _falling(h, o, dt)
	if not o.has("waits"):
		_held = 0.0
		return
	var T: float = o.dur * o.hit
	if _down and (_held > 0.0 or o.t + dt >= FEEL.gather and o.t < FEEL.gather):
		if _held == 0.0: _held = o.t
		_held += dt
		o.t = FEEL.gather - dt     # the hero adds it again: the blade stands still
		if _held < FEEL.wind[0]: return
		h.one = {}
		_cut = {}
		hammer = maxi(0, hammer - 1)
		h.breath = minf(h.breath_max, h.breath + o.arm.cost)      # the light cut that never came is not paid for
		wind = _held
		_held = 0.0
	elif _held > 0.0:
		# let go: the way that is left goes the quicker the longer he waited
		var left := maxf(FEEL.loose, T - _held)
		o.quick = maxf(1.0, (T - FEEL.gather) / left)
		if o.foe and is_instance_valid(o.foe): _step_in(o.foe, o.arm.reach, left, FEEL.step.last if o.end else FEEL.step.light)
		_held = 0.0
	elif o.get("quick", 1.0) > 1.0 and o.t < T: o.t = minf(T - 0.001, o.t + dt * (o.quick - 1.0))

## Who means him harm, and how near: the eye steps aside for it, and he stands ready.
static func _watch(h: Hero, k: String, dt: float) -> void:
	var foe: Foe = null
	var m := 14.0
	for b in Foes.list:
		if b.alive and b.K.mind != "shy" and not b.calm() and b.d < m:
			m = b.d
			foe = b
	near = foe if foe and k != "bow" and not foe.K.shoots and m < 12.0 else null
	aware = 2.0 if foe and m < 8.0 else maxf(0.0, aware - dt)
	h.alert = aware > 0.0
	h.look = foe.at + Vector3(0, foe.K.tall * 0.75, 0) if foe and not Main.it.hands.aim else null

## The guard, the draw and the heavy blow wound up.
static func _hold_ready(h: Hero, I: Hands, k: String, dt: float) -> void:
	var free: bool = _can() and h.dash.is_empty()
	h.facing = false
	I.aim = false
	Stance.carried(h, I, k, aware > 0.0)
	if give:
		give.t += dt
		if give.t > give.dur or not guards: give = {}
	if guards and free and k == "bow":
		I.aim = true
		h.facing = true
		h.face_to = null
		if armed() and h.one.is_empty():
			if draw == 0.0: Snd.play("bowdraw", 0.8, 0.85)
			draw = minf(1.0, draw + dt * h.stat("haste") / float(arm().draw))
		Stance.drawn(h, draw, dt)
	elif guards and free:
		h.facing = true
		if h.one.is_empty():   # he turns to whose blow lands soonest, else the nearest before him
			_face(_threat())
			Stance.guard(h, k, give)
	elif not guards: draw = 0.0
	if wind > 0.0:
		if not free or guards or not h.one.is_empty() or not HEAVY.has(k): wind = 0.0
		elif not _down:
			if wind > FEEL.wind[0]: _heavy()
			else: wind = 0.0
		else:
			var was := wind
			wind += dt
			h.facing = true
			_face(target(2.5))
			Stance.wound(h, k, wind, FEEL.wind[1])
			if was < FEEL.wind[1] and wind >= FEEL.wind[1]: _ready = true
	elif h.one.is_empty() and not guards: h.face_to = null
	Stance.bow(h, I.aim, draw)
	var palm := "fist" if h.one.get("kind") == "fist" or guards and free and k == "fist" and not shielded() else "open"
	h.grasp("R", palm)
	h.grasp("L", palm)
	if h.one.is_empty(): h.turn_to = null

## Whom his guard turns to.
static func _threat() -> Foe:
	var best: Foe = null
	var m := 1e9
	for b in Foes.list:
		if not b.alive or b.calm() or b.d > 9.0: continue
		if b.st in ["wind", "strike", "charge", "gore", "warn"]:
			var soon: float = b.t + (b.a.dur * b.a.hit if b.a and b.st == "wind" else 0.0) + b.d * 0.05
			if soon < m:
				m = soon
				best = b
	return best if best else target(4.0)

## After all have moved: the blade finds what it finds, and what is seen of it is drawn.
static func after(dt: float, secs: float) -> void:
	var h := Hero.it
	h.fig.sk.force_update_transform()
	_sweep()
	if _ready:
		_ready = false
		Edge.gleam(_blade()[1])
		Snd.play("tell", 1.1, 1.5)
		Snd.play("parry", 0.16, 1.9)
	Arrows.it.strung(h)
	var o := h.one
	var on: Variant = null
	var g: Node3D = h.fig.grip.get("R")
	var far := _length(g) if g else 0.0
	if o.has("blow") and far > 0.0 and o.get("leap") != "leapStab" and not o.kind in ["fist", "spear"]:
		var T: float = o.dur * o.hit
		if o.t > T - 0.085 and o.t < T + 0.10 and _held == 0.0: on = o
	Edge.it.tick(dt, secs, on, g, far * 0.42, far * 1.02)
	# the eye's push: in within a few hundredths of a second, and home as the view itself goes home
	if _eye > 0.0:
		var q := minf(_eye, secs * 9.0)
		_eye -= q
		Main.it.view.got = maxf(0.8, Main.it.view.got - q)
	_red = maxf(0.0, _red - secs * 2.9)
	_glass.visible = _red > 0.01
	if _glass.visible: (_glass.material as ShaderMaterial).set_shader_parameter("k", _red)
