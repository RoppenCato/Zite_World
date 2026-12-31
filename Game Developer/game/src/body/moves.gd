class_name Moves
extends RefCounted
## Which movement he makes for what he does: data/moves.json says it, by what is in his hands, and here it is played on Hero. The movements of his own file (Percy, AD) are taken as soon as they are there;
## until then the poses of Strokes, Deeds and Stance stand in. So a new movement is a name in the table and nothing else.
##   Moves.play("w_cyclone", {"to": unit, "on": func(): ...}) -> seconds until it lands (`on` is called then, and always: also when he is struck meanwhile)
##   Moves.gather(id, N, secs, channel)   he stands and gathers a spell, until Moves.gathered() or the next `play`
##   Moves.carry(h, dt)                   each frame before he moves: how he bears what he holds, his stand before a foe, the whirl, the gathering

static var spell := {}              ## the gathering under way: {"id", "secs", "channel", "up", "t", "school"}
static var _row := {}
static var _met := {}

static func start() -> void:
	spell = {}
	_row = {}
	_met = {}

## What is in his hands, as the table says it: 1h, 2h, staff, wand, bare.
static func kind() -> String:
	var h := Hero.it
	return h.grip if h.grip else "bare"

## The row of data/moves.json for a deed with what he holds now. Of several the next each time.
static func of(id: String) -> Dictionary:
	var T := Data.table("moves")
	var D: Dictionary = T.deeds.get(id, {})
	var n: Variant = D.get("twin", D.get("1h", D.get("any", ""))) if Hero.it.twin else D.get(Hero.it.arms, D.get(kind(), D.get("any", "")))      # a greatsword goes otherwise than a great axe
	if n is Array:
		var i := int(_row.get(id, -1)) + 1
		_row[id] = i
		n = n[i % n.size()]
	if not T.moves.has(n): n = "fist" if kind() == "bare" else "throw1" if id.begins_with("m_") else "cut1"
	return (T.moves[n] as Dictionary).merged({"n": n})

static func _track(n: String) -> Body.Track:
	return Deeds.TRACK.get(n, Greats.TRACK.get(n, Strokes.TRACK.get(n, Stance.TRACK.get(n))))

static var _turned := {}
## The same stroke by the left hand, all of him the other way about; what the right one holds he keeps by him.
static func _by_left(n: String) -> Body.Track:
	if not _turned.has(n): _turned[n] = Body.mirrored(_track(n))
	return _turned[n]

## o: "to" (Unit or place he turns to), "on", "done", "quick" (so many times as fast), and whatever `hero.act` takes.
static func play(id: String, o := {}) -> float:
	var h := Hero.it
	var K := of(id)
	var quick := float(o.get("quick", 1.0))
	var clip := str(K.get("clip", ""))
	var own: bool = clip != "" and h.fig.has_clip(clip) and not o.get("off") and not (h.twin and K.get("sweep", false))      # his own have the left hand on the one haft: the other weapon would go through him
	var dur := float(K.dur) / quick
	var at := float(K.hit)
	var warp := 0.0
	if own:      # up to the blow in the time the game has for it, then on at his own pace
		var long := h.fig.span(clip)
		var met: float = Data.table("moves").hits[clip]
		var lands := float(K.get("lands", dur * at * quick)) / quick
		dur = lands + (long - met) / float(K.get("pace", 1.3))
		at = lands / dur
		warp = met / long
	h.finish()
	gathered()
	var a := {"dur": dur, "hit": at, "k": 34.0, "deed": id, "move": K.n, "blow": true, "aim": o.get("to"), "sweep": K.get("sweep", false), "heavy": K.get("heavy", false), "root": K.get("root", false), "ready": K.get("ready", 0.0), "full": true, "bend": K.get("bend", 1.0), "falls": K.get("falls", false)}
	if own: a.merge({"own": true, "warp": warp, "air": K.has("air"), "ready": 0.004 if K.has("air") else 0.0}, true)
	else: a.track = _by_left(str(K.track)) if o.get("off") else _track(str(K.track))
	if K.n == "kick": a.kick = true
	a.merge(o, true)
	a.erase("to")
	var one := h.act(clip if own else "idle", a)
	one.sweep_from = maxf(0.0, dur * at - 0.13)
	one.sweep_to = dur * at + 0.12
	return dur * at

static func gather(id: String, N: Dictionary, secs: float, channel: bool) -> void:
	var G: Dictionary = Data.table("moves").gather
	Hero.it.finish()
	spell = {"id": id, "secs": secs, "channel": channel, "up": id in G.up, "t": 0.0, "school": N.get("school", "holy")}
	var clip: String = G.clips.channel if channel else G.clips.get(kind(), G.clips.any)
	if Hero.it.fig.has_clip(clip) and not spell.up: spell.clip = clip

static func gathered() -> void: spell = {}

# ---------------------------------------------------------------- how he bears it

const LOW := {"p": Vector3(-0.33, 0.96, 0.20), "y": Vector3(-0.10, 0.28, 0.95), "x": Vector3(0, -0.95, 0.28), "k": 14.0, "e": Vector3(-0.6, -0.5, -0.6), "bob": 0.5, "sway": 1.0}
## As he runs his hand is before him and by his hip, said from his chest (cp), and has a share of the arm's swing (with): it goes with his body and never hangs back (Robin, 2026-12-30, of Skargard's hero: "looks nice now").
const HIGH := {"p": Vector3(-0.27, -0.21, 0.27), "y": Vector3(-0.08, 0.50, 0.86), "x": Vector3(0, -0.86, 0.50), "k": 18.0, "m": 0.80, "e": Vector3(-0.45, -0.75, -0.45), "with": 0.6, "cp": true}
## Both hands on a great weapon as he runs: across him, the head of it up beside his left shoulder.
const TWO_R := {"p": Vector3(-0.20, 0.98, 0.26), "y": Vector3(0.60, 0.72, 0.35), "x": Vector3(0.3, -0.6, 0.7), "k": 14.0, "e": Vector3(-0.8, -0.5, -0.3), "bob": 0.5}
const TWO_L := {"p": Vector3(0.0, 1.20, 0.35), "y": Vector3(0.60, 0.72, 0.35), "x": Vector3(0.3, -0.6, 0.7), "haft": 0.30, "k": 14.0, "e": Vector3(0.7, -0.7, 0), "bob": 0.5}
const STAFF := {"p": Vector3(-0.36, 1.12, 0.22), "y": Vector3(-0.02, 0.99, 0.12), "x": Vector3(0, -0.12, 0.99), "k": 14.0, "e": Vector3(-0.7, -0.6, -0.4), "bob": 0.3, "sway": 0.6}
const STAFFRUN := {"p": Vector3(-0.30, -0.30, 0.23), "y": Vector3(-0.05, 0.62, 0.78), "x": Vector3(0, -0.78, 0.62), "k": 18.0, "e": Vector3(-0.5, -0.7, -0.5), "with": 0.4, "cp": true}
const ORB := {"p": Vector3(0.28, 1.06, 0.32), "y": Vector3(0, 1, 0), "x": Vector3(0, 0, 1), "k": 12.0, "e": Vector3(0.6, -0.8, -0.3), "bob": 0.4, "sway": 1.0}

## A great weapon in each hand, as he stands, and as he runs: both before him and out to the sides, their points up.
const TWIN := {"p": Vector3(-0.33, -0.27, 0.22), "y": Vector3(-0.30, 0.62, 0.72), "x": Vector3(0, -0.76, 0.65), "k": 14.0, "e": Vector3(-0.6, -0.5, -0.6), "cp": true}
const TWINRUN := {"p": Vector3(-0.33, -0.25, 0.20), "y": Vector3(-0.42, 0.72, 0.55), "x": Vector3(0, -0.61, 0.79), "k": 16.0, "m": 0.9, "e": Vector3(-0.6, -0.6, -0.5), "with": 0.35, "cp": true}
## The same by his other hand.
static func across(r: Dictionary) -> Dictionary:
	var o := r.duplicate()
	for k: String in ["p", "y", "x", "e"]: if o.has(k): o[k] = Vector3(-o[k].x, o[k].y, o[k].z)
	return o
static var TWIN_L := across(TWIN)
static var TWINRUN_L := across(TWINRUN)

static func carry(h: Hero, dt: float) -> void:
	h.pitch = 0.0
	h.bowed = 0.0
	h.twist = 0.0
	h.stance = null
	h.hold = {}
	h.reach = {"R": null, "L": null}
	h.body.swings = -1.0 if h.one.has("kick") else 0.0
	if h.fixed != null or h.down or h.swim and not h.wields(): return
	var o := h.one
	var g := kind()
	var free: bool = not h.is_("root") and not h.is_("hurt")
	var dashing := not h.dash.is_empty()
	var fast: bool = h.speed > Hero.RUNS or dashing
	if h.in_hand.has("R") and free:
		match g:
			"2h":
				h.reach.R = TWO_R
				h.reach.L = TWO_L
			"staff": h.reach.R = STAFFRUN if fast else STAFF
			_: h.reach.R = (TWINRUN if fast else TWIN) if h.twin else HIGH if fast else LOW
	if h.bears() and not (h.is_("root") and not o.has("track")):
		h.reach.L = Stance.SIDEHURT if h.is_("hurt") else Stance.SIDERIDE if h.mount else Stance.SIDEW if dashing and h.dash.hop else Stance.by_hip(h) if dashing else Stance.SIDERUN if fast or not h.ground else Stance.SIDEW if h.speed > 0.4 else Stance.SIDE
	elif h.in_hand.has("L") and free: h.reach.L = ORB if not h.twin else TWINRUN_L if fast else TWIN_L
	if o.get("own"):
		h.reach = {"R": null, "L": null}
		return _at(h, o)
	if h.whirls > 0.0 or h.spun() > 0.0 and h.fig.has_clip("spin_loop"):
		if h.twin:
			h.stance = Deeds.POSE.whirl_twin
			return
		if h.fig.has_clip("spin_loop"):
			h.reach = {"R": null, "L": null}
			h.hold = {"name": "spin_loop", "at": h.spun() / TAU, "legs": true, "k": 26.0}
			return
		h.stance = Deeds.POSE.whirl2 if g == "2h" else Strokes.without(Deeds.POSE.whirl, "L") if h.bears() else Deeds.POSE.whirl
		return
	if not h.rush.is_empty():
		if h.fig.has_clip("charge_run"):
			h.reach = {"R": null, "L": null}
			h.hold = {"name": "charge_run", "rate": clampf(h.speed / 7.6, 0.8, 2.2), "legs": true, "k": 26.0}
			return
		h.stance = Strokes.without(Deeds.POSE.rush, "L") if h.bears() or h.in_hand.has("L") else Deeds.POSE.rush
		return
	if h.slid > 1.5 and h.ground and o.is_empty() and h.fig.has_clip("leap_land"):      # down a steep place: low, his arms out
		h.reach = {"R": null, "L": null}
		h.hold = {"name": "leap_land", "at": 0.30, "legs": true, "k": 12.0}
		return
	if Combat.hero and Combat.hero.is_("still"):
		h.stance = Deeds.POSE.tomb
		return
	if spell: return _gathers(h, g, dt)
	if o.is_empty() and h.ground and not dashing and h.mount == null and Combat.hero and Combat.hero.has("w_second_wind"):
		var b: float = TAU * (Combat.hero.aura("w_second_wind").of - Combat.hero.aura("w_second_wind").left) / Warrior.BREATHES
		if h.fig.has_clip("breathe_walk") and h.speed > 0.4:
			h.reach = {"R": null, "L": null}
			h.hold = {"name": "breathe_walk", "rate": h.speed / 2.16, "legs": true, "k": 9.0}
			return
		h.bowed = 0.34 - 0.16 * sin(b - 1.2)      # until Percy, AD's movement is there: bowed, his chest goes up and down
		h.pitch = -0.5 * h.bowed      # and what he holds with it
	if h.twin and o.is_empty() and h.ground and not dashing and h.mount == null and h.speed > 2.0 and h.fig.has_clip("run_two_great"):
		h.reach = {"R": null, "L": null}
		h.hold = {"name": "run_two_great", "rate": h.speed / float(Hero.MOVE.run), "legs": true, "k": 14.0}
	elif h.twin and o.is_empty() and h.alert and h.speed <= 0.4 and h.ground and not dashing and h.land < 0.1:
		if h.fig.has_clip("ready_two_great"):
			h.reach = {"R": null, "L": null}
			h.hold = {"name": "ready_two_great", "full": true, "k": 9.0}
		else: h.stance = Strokes.without(Strokes.POSE.readyBare, "RL")
	elif not o.is_empty() and o.get("aim") != null: _at(h, o)
	elif o.is_empty() and h.alert and h.speed <= 0.4 and h.ground and not dashing and h.land < 0.1 and h.fig.has_clip("ready_1h") and g != "bare":
		h.reach = {"R": null, "L": null}
		h.hold = {"name": "ready_" + g, "full": true, "k": 9.0}
	elif o.is_empty() and h.alert and h.speed <= 0.4 and h.ground and not dashing:
		h.stance = Deeds.POSE.two if g == "2h" else Strokes.POSE.ready if h.bears() else Strokes.without(Strokes.POSE.readyBare, "RL") if g != "1h" else Strokes.POSE.readyBare
	if h.is_("hurt") and o.has("track"):
		h.twist = (0.50 if o.get("side", 1.0) > 0.0 else -0.10) * maxf(0.0, 1.0 - o.t / o.dur)
		if not h.bears() and not h.in_hand.has("L"): h.reach.L = Stance.OUT

## His chest goes round to whom he strikes while his legs run on, and he bends to what is low.
static func _at(h: Hero, o: Dictionary) -> void:
	var to: Variant = o.aim
	var at := Vector3.INF
	var tall := 1.2
	if to is Unit:
		at = (to as Unit).at
		tall = (to as Unit).tall
	elif to is Vector3: at = to
	if at == Vector3.INF: return
	var u: float = clampf(o.t / o.dur, 0.0, 1.0)
	var w := smoothstep(0.0, 0.12, u) * (1.0 - smoothstep(0.7, 1.0, u))
	h.twist = clampf(angle_difference(h.yaw, atan2(at.x - h.at.x, at.z - h.at.z)), -1.25, 1.25) * w
	if o.get("sweep") and to is Unit:
		var low := maxf(0.0, h.at.y + 1.2 - at.y - tall * 0.6)
		if o.has("track"):      # the survival game's own way: more into a blow that comes from below, less into one that comes down by itself, whose point would go into the ground
			var till: float = o.hit if o.get("falls") else 0.62
			h.pitch = -minf(0.62, atan2(low * float(o.get("bend", 1.0)), 1.15)) * (minf(1.0, u / o.hit * 1.3) if u < o.hit else maxf(0.0, 1.0 - maxf(0.0, u - till) / (1.0 - till)))
		else: h.pitch = -minf(0.5, atan2(low, 1.2)) * w

## His hands go round before him while a spell gathers, quicker toward its end; for the greatest he holds it up to the sky.
static func _gathers(h: Hero, g: String, dt: float) -> void:
	spell.t += dt
	if spell.has("clip"):
		h.reach = {"R": null, "L": null}
		h.hold = {"name": spell.clip, "rate": 1.0, "full": true, "k": 12.0}
		return
	var u := clampf(spell.t / maxf(0.1, spell.secs), 0.0, 1.0)
	var w: float = h.body.t * lerpf(5.0, 9.0, 0.5 if spell.channel else u)
	var c := cos(w)
	var s := sin(w)
	var r := 0.05 + 0.05 * (0.5 if spell.channel else u)
	if spell.up:
		h.stance = Deeds.POSE.gather_up
		h.reach.R = {"p": Vector3(-0.26 + r * c * 0.6, 1.62 + 0.12 * u + r * s * 0.5, 0.26), "y": Vector3(0.05 + 0.2 * c, 0.97, 0.15 + 0.2 * s), "x": Vector3(0, -0.15, 1), "k": 16.0, "e": Vector3(-0.9, -0.3, 0)}
		h.reach.L = {"p": Vector3(0.32 - r * c * 0.6, 1.52 + 0.14 * u - r * s * 0.5, 0.30), "k": 16.0, "e": Vector3(0.9, -0.3, 0)}
		return
	h.stance = Deeds.POSE.gather
	if g == "staff":
		h.reach.R = {"p": Vector3(-0.14 + r * c * 0.7, 1.16 + r * s, 0.40), "y": Vector3(0.16 + 0.22 * c, 0.93, 0.32 + 0.18 * s), "x": Vector3(0, -0.3, 0.95), "k": 18.0, "e": Vector3(-0.8, -0.6, 0)}
		h.reach.L = {"p": Vector3(0.22 - r * c, 1.22 + 0.10 * u - r * s, 0.46 + 0.04 * u), "k": 18.0, "e": Vector3(0.7, -0.7, 0)}
	else:
		h.reach.R = {"p": Vector3(-0.17 + r * c, 1.24 + r * s, 0.44), "y": Vector3(0.20 + 0.25 * c, 0.72 + 0.20 * s, 0.62), "x": Vector3(0, -0.65, 0.75), "k": 18.0, "e": Vector3(-0.8, -0.6, 0)}
		h.reach.L = {"p": Vector3(0.20 - r * c, 1.18 - r * s, 0.42), "y": Vector3(0, 1, 0), "x": Vector3(0, 0, 1), "k": 18.0, "e": Vector3(0.7, -0.7, 0)} if h.in_hand.has("L") else {"p": Vector3(0.20 - r * c, 1.22 - r * s, 0.44), "k": 18.0, "e": Vector3(0.7, -0.7, 0)}
