class_name Does
extends RefCounted
## His side of the fight: what he may use now, the waits, the casts, the next press kept, his auto-attack, the place chosen with the mouse, what a click means. The others call it through Combat.
## An ability goes: `use` (may he? else a short word) -> at once, or a cast (`hero.cast`), or a channel -> its deed in warrior.gd / magician.gd, a function of the ability's own name.
## **Numbers to turn:** KEPT, PUSHED, LETS, NEXT here; costs, casts, waits and harm in data/abilities.json, asked of Rules.numbers.

const KEPT := 0.4                  ## a press so much too early is kept and done as soon as he can
const PUSHED := [0.35, 2]          ## struck while he casts, he loses so many seconds, at most so many times a cast
const TURNED := 2.0                ## he strikes on the run only what lies less than this to either side of his way

const LONG := 120.0                ## what waits two minutes or longer goes on waiting through a save and into another land; the time out of the game does not count
const STOPS := ["w_steelstorm"]    ## pressed again they end (Robin, 2026-12-31: Bladestorm is the one that is "less controlled")
const LETS := 0.35                 ## after a spell her wand lets so many seconds go by: the next spell comes first
const NEXT := [8.0, 28.0]          ## his foe has fallen: so near him, or her, stands the next that is taken by itself

static var attacking := false      ## his auto-attack is on (Robin, 2026-12-31): whom he has chosen he strikes as often as his weapon lets him, as long as it is in reach; out of reach he waits, and says nothing
static var _spoke := -9.0          ## when her last cast ended
static var _rode := false
static var charges := 0
static var most: int:                ## so many Static Charges at most
	get: return Rules.charges_most()
static var since_cast := 9.0       ## seconds since he last spent mana
static var aims := {}              ## the place he is choosing: {"id", "N", "at", "r", "mark"}
static var waits := {}             ## id -> [[over at (Combat.clock), for each use of it still to come], of]
static var shared := [0.0, 1.3]
static var swing_t := 9.0
static var swing_of := 2.0
static var off_t := 9.0            ## the same of the great weapon in his other hand (Warcrime): it goes by its own speed
static var off_of := 2.0
static var crit := false           ## the last blow rolled was one
static var rolled := 0.0           ## and so hard it was, before armour
static var row := 0                ## blows in a row, for the chain of strokes
static var deeds := {}

static var _num := {}
static var _num_at := -1
static var _next := {}             ## the press kept: {"id", "where", "till"}
static var _go := {}               ## the cast under way: {"id", "N", "to", "at", "fx", "beat", "pushed"}
static var _charge_t := 0.0
static var _calm := 0.0             ## so long he has been out of the fight: his charges leak away after LEAK seconds
const LEAK := 6.0
static var _row_t := 0.0
static var _said := 0.0

static func start() -> void:
	attacking = false
	_spoke = -9.0
	_rode = false
	charges = 0
	since_cast = 9.0
	aims = {}
	waits = {}
	shared = [0.0, 1.3]
	swing_t = 9.0
	off_t = 9.0
	row = 0
	_num = {}
	_next = {}
	_go = {}
	deeds = {"w": Warrior.new(), "m": Magician.new()}
	Save.keep("waits", func() -> Dictionary: return {"skills": _long(waits), "things": Extras.waits()}, _waits_back)

## Of the waits those that are long, in seconds that are left.
static func _long(W: Dictionary) -> Dictionary:
	var o := {}
	for id: String in W:
		var l := (W[id][0] as Array).filter(func(t: float) -> bool: return t > Combat.clock)
		if float(W[id][1]) >= LONG and l: o[id] = [l.map(func(t: float) -> float: return t - Combat.clock), W[id][1]]
	return o
static func _waits_back(d: Dictionary) -> void:
	waits = {}
	for id: String in d.get("skills", {}): waits[id] = [(d.skills[id][0] as Array).map(func(t: float) -> float: return Combat.clock + t), float(d.skills[id][1])]
	Extras.take_waits(d.get("things", {}))

## He has dived: there he does not fight (Roland, GD). A chest is opened all the same ("free").
static func _dived() -> void:
	attacking = false
	_next = {}
	drop_aim()
	if _go and not _go.has("free"): broken("moved")
	for a in Combat.hero.auras.duplicate(): if a.get("spins"): Combat.lift(Combat.hero, a.id)

static func let_go() -> void:
	broken("let go")
	drop_aim()
	attacking = false
	_next = {}
	for id: String in waits.keys(): if float(waits[id][1]) < LONG: waits.erase(id)

static func tick(dt: float) -> void:
	var h := Combat.hero
	since_cast += dt
	_row_t += dt
	if _row_t > 4.0: row = 0
	_calm = 0.0 if h.in_fight else _calm + dt
	if charges > 0:
		_charge_t += dt
		if _charge_t > 25.0 or _calm > LEAK or h.dead: spark(-1)
	if h.dead:
		drop_aim()
		return
	_hands()
	var rides := Folk.riding() != ""
	if rides and not _rode: attacking = false      # he has mounted
	_rode = rides
	if Hero.it.under: _dived()
	_to_target()
	_cast(dt)
	_swing(dt)
	if _next:
		if Combat.clock > _next.till: _next = {}
		elif soon(_next.id) <= 0.0:
			var q := _next
			_next = {}
			use(q.id, q.where)
	_aim()

# ---------------------------------------------------------------- what he knows

## The rank he has of it, 0: he does not know it.
static func known(id: String) -> int: return 1 if id in ["w_attack", "m_wand"] else int(Sheet.known.get(id, 0))

## The numbers of an ability now (Rules.numbers), with what Extras does to them. Kept until something about him changes.
static func num(id: String) -> Dictionary:
	if _num_at != Sheet.stamp: _num = {}
	if _num.has(id): return _num[id]
	var N := Rules.numbers(id).duplicate()
	N.merge({"id": id, "rank": 1, "kind": "instant", "aim": "self", "school": "physical", "min": 0.0, "max": 0.0, "crit": 5.0, "crit_mult": 2.0, "cost": 0.0, "gain": 0.0, "cast": 0.0, "cd": 0.0, "range": 0.0, "min_range": 0.0, "shared": true, "level": Sheet.level, "uses": 1, "great": false, "ifs": [], "lays": [], "own": []})
	Extras.tune(id, N)
	_num_at = Sheet.stamp
	_num[id] = N
	return N

static func rage() -> Dictionary: return Data.table("classes").warrior.rage
static func reach() -> float: return float(num("w_attack").range)

# ---------------------------------------------------------------- may he?

static func wait_left(id: String) -> float:
	if not waits.has(id): return 0.0
	var l: Array = (waits[id][0] as Array).filter(func(t: float) -> bool: return t > Combat.clock)
	waits[id][0] = l
	var uses := maxi(1, int(num(id).uses)) if Rules.ability(id) else 1
	return 0.0 if l.size() < uses else maxf(0.0, float(l[l.size() - uses]) - Combat.clock)
static func shared_left() -> float: return maxf(0.0, float(shared[0]) - Combat.clock)

## Seconds until nothing but time is in the way of it.
static func soon(id: String) -> float:
	var N := num(id)
	var s := wait_left(id)
	if N.shared: s = maxf(s, shared_left())
	var c := Combat.hero.cast
	if c and not (c.get("channel") and s <= 0.0): s = maxf(s, float(c.of) - float(c.t))
	return s

## He must wait for it. What he may use more than once comes back one after the other.
static func wait(id: String, secs: float) -> void:
	if secs <= 0.0: return
	var left := wait_left(id)
	var l: Array = waits[id][0] if waits.has(id) else []
	l.append((maxf(Combat.clock, float(l.back())) if l else Combat.clock) + secs)
	waits[id] = [l, secs]
	if left < 0.0: push_warning(id)
static func hurry(id: String, secs := INF) -> void:
	if waits.has(id): waits[id][0] = (waits[id][0] as Array).map(func(t: float) -> float: return t - secs)

static func cost(N: Dictionary) -> float:
	if Extras.costless(N.id): return 0.0
	return float(N.cost)

## Why he may not, "" when he may. to: whom it is meant for (null: his target, or nobody).
static func why_not(N: Dictionary, to: Unit) -> String:
	var h := Combat.hero
	if known(N.id) <= 0: return "You do not know that yet"
	if h.dead: return "You have fallen"
	if not h.can_act() and not Extras.breaks_out(N.id): return "You cannot do that now"
	if N.id.begins_with("m_") and not h.can_cast(): return "You are silenced"
	if h.is_("sealed"): return "You cannot do that now"
	if h.has("w_bladestorm"): return "Not while you spin"
	if N.kind == "passive": return "It works by itself"
	if Hero.it.under: return "Not under water"
	if N.id in LEAPS and (Hero.it.swim or deep(h.at)): return "Not in deep water"
	if h.power < cost(N): return "Not enough rage" if N.get("power") == "rage" else "Not enough mana"
	if N.get("needs", "") == "shield" and not Sheet.holds("shield"): return "You need a shield"
	if N.id == "w_headsman" and to and to.share() > float(N.under): return "Only on a badly wounded foe"
	if N.id == "m_discharge" and charges <= 0: return "No charge to let go"
	if N.aim != "foe": return ""
	if to == null: return "You have no target"
	if to.dead: return "Your target has fallen"
	if not to.foe: return "Not at a friend"
	if N.id in LEAPS and deep(to.at): return "Not into deep water"
	var d := to.far(h)
	if d > float(N.range): return "Too far away"
	if d < float(N.min_range): return "Too close"
	if not faces(to): return "It is behind you"
	if d > 3.0 and not Combat.sees(h, to): return "Something is in the way"
	return ""

## A charge and a leap want ground under them, where they begin and where they end (Roland, GD). A blink goes over the water by itself (Magician).
const LEAPS := ["w_charge", "w_skyfall"]

## Water that carries him.
static func deep(p: Vector3) -> bool: return World.water(p.x, p.z) - World.floor_at(p.x, p.z, p.y + 0.6) > 1.22 * Hero.it.grown

## Whether deep water lies between, as Hero._rushes meets it.
static func _wet_way(from: Vector3, to: Vector3) -> bool:
	var d := Vector3(to.x - from.x, 0, to.z - from.z)
	var y := from.y
	for i in range(1, int(d.length())):
		var p := from + d.normalized() * i
		y = maxf(World.height(p.x, p.z), World.floor_at(p.x, p.z, y + 0.7))
		if World.water(p.x, p.z) - y > 1.1: return true
	return false

## What lies before him; standing he turns to it by himself.
static func faces(u: Unit) -> bool:
	if not Hero.it.moves(): return true
	return absf(angle_difference(Hero.it.way(), atan2(u.at.x - Combat.hero.at.x, u.at.z - Combat.hero.at.z))) < TURNED

static func no(why: String) -> bool:
	if Combat.clock - _said > 0.25 or _said > Combat.clock:
		_said = Combat.clock
		Bus.it.refused.emit(why)
	return false

static func ready(id: String) -> Dictionary:
	var o := {"left": 0.0, "of": 0.0, "can": true, "why": "", "near": true, "charges": 0, "glow": false, "on": false}
	if id == "": return o
	if id.contains(":") or id == "home": return Extras.ready(id, o)
	o.on = attacking and id in ["w_attack", "m_wand"] or id in STOPS and Combat.hero.has(id)
	var N := num(id)
	o.left = wait_left(id)
	o.of = float(waits[id][1]) if waits.has(id) else 0.0
	if N.shared and shared_left() > o.left:
		o.left = shared_left()
		o.of = float(shared[1])
	var to := Combat.target
	o.why = why_not(N, to)
	o.near = not (N.aim == "foe" and to != null and not to.dead and to.foe and (to.far(Combat.hero) > float(N.range) or to.far(Combat.hero) < float(N.min_range)))
	o.can = o.why == "" or o.why in ["Too far away", "Too close", "It is behind you", "You have no target", "Something is in the way"]
	if id == "m_discharge": o.charges = charges
	elif int(N.uses) > 1: o.charges = int(N.uses) - (waits[id][0].size() if waits.has(id) else 0)
	o.glow = Extras.moment(id, N)
	return o

# ---------------------------------------------------------------- he uses one

static func use(id: String, where: Variant = null) -> bool:
	if id == "": return false
	if id.contains(":") or id == "home": return Extras.use(id)
	if id in ["w_attack", "m_wand"]: return _toggle()
	var N := num(id)
	var h := Combat.hero
	if N.get("own") and h.is_("still") and h.has(id):      # out of the crystal again
		Combat.lift(h, id)
		return true
	if id in STOPS and h.has(id):
		if float(h.aura(id).of) - float(h.aura(id).left) > 0.4: Combat.lift(h, id)      # not by one who hammers on it
		return true
	var to: Unit = where if where is Unit else Combat.target
	if N.aim == "foe" and (to == null or to.dead or not to.foe):      # nobody chosen: the nearest before him, if it is in reach
		to = null
		for u in Combat.before(maxf(8.0, float(N.range)), 1.2):
			if why_not(N, u) == "":
				to = u
				break
		if to: Combat.aim_at(to)
	var left := soon(id)
	if left > 0.0:
		if left > KEPT: return no("Not ready yet")
		_next = {"id": id, "where": where, "till": Combat.clock + KEPT + 0.1}
		return true
	var why := why_not(N, to)
	if why: return no(why)
	var at: Vector3 = to.at if to and N.aim in ["foe", "place", "line"] else h.at
	if N.aim == "place":
		if where is Vector3: at = where
		elif where is Unit: at = where.at
		elif aims.get("id", "") == id:      # pressed again: at his target, or where the mouse is
			at = to.at if to and to.foe and not to.dead else aims.at
		else: return _choose(id, N)
		at = _within(at, float(N.range))
		if float(N.min_range) > 0.0 and h.at.distance_to(at) < float(N.min_range): return no("Too close")
	if where is Vector3: at = where
	if N.id in LEAPS and deep(at): return no("Not into deep water")
	if N.id == "w_charge" and _wet_way(h.at, to.at): return no("Deep water is in the way")
	var holds: bool = N.kind == "channel" and not N.get("moves", false)
	if (N.kind == "cast" and float(N.cast) > 0.0 or holds) and (Hero.it.moves() or not Hero.it.ground): return no("Stand still for that")
	drop_aim()
	if Folk.riding(): Folk.mount("")
	Hero.it.sit(false)
	if id.begins_with("w_") and N.aim != "self" and (float(N.max) > 0.0 or N.get("goes", {}).has("min")) and fights(to): attacking = true      # a warrior's blow begins it, a spell does not
	if N.shared:
		var s := Rules.wait_shared()
		shared = [Combat.clock + s, s]
	if h.cast: broken("let go")      # only a channel is still going on here
	if N.kind == "cast" and float(N.cast) > 0.0:
		_begin(id, N, to, at, float(N.cast), false)
		return true
	_pay(N)
	Bus.it.used.emit(id)
	if holds:
		_begin(id, N, to, at, float(N.goes.of), true)
		_deed(id, N, to, at)
		return true
	_deed(id, N, to, at)
	return true

static func _pay(N: Dictionary) -> void:
	var c := cost(N)
	Extras.paid(N.id, c)
	if c > 0.0 and Combat.hero.power_kind == "mana": since_cast = 0.0
	Combat.gain(-c)
	if float(N.get("gain", 0.0)) > 0.0 and Combat.hero.power_kind == "rage": Combat.gain(float(N.gain))
	wait(N.id, float(N.cd))

static func _deed(id: String, N: Dictionary, to: Unit, at: Vector3, part := "") -> void:
	var o: Object = deeds[id.left(1)]
	if part == "": Extras.first(id, N, to, at)
	if o.has_method(id + part): o.call(id + part, N, to, at)
	elif part == "": push_warning("nobody does %s" % id)

static func _within(at: Vector3, r: float) -> Vector3:
	var h := Combat.hero.at
	var d := Vector2(at.x - h.x, at.z - h.z)
	if d.length() > r:
		d = d.normalized() * r
		at = Vector3(h.x + d.x, at.y, h.z + d.y)
	at.y = maxf(World.floor_at(at.x, at.z, maxf(at.y, World.height(at.x, at.z)) + 0.5), World.water(at.x, at.z))      # on the water, not at the bottom of it
	return at

# ---------------------------------------------------------------- casts

static func _begin(id: String, N: Dictionary, to: Unit, at: Vector3, secs: float, channel: bool) -> void:
	var h := Combat.hero
	var R := Rules.ability(id)
	h.cast = {"id": id, "name": R.get("name", id.trim_prefix("m_").capitalize()), "icon": R.get("icon", id), "t": 0.0, "of": secs, "channel": channel, "can_break": not Extras.sure_cast(), "school": N.school}
	_go = {"id": id, "N": N, "to": to, "at": at, "beat": 0.0, "pushed": 0}
	_go.fx = Fx.play(id + "_cast", {"unit": h, "to": to if to else at, "t": secs, "level": N.level, "school": N.school})
	if not channel or Snd.has(id + "_cast"): Snd.play(id + "_cast")      # what is held on hums by itself
	Moves.gather(id, N, secs, channel)
	Bus.it.cast_began.emit(h, id, secs)

## A cast that is no ability (Folk: the charm, a mount, opening a chest): the same bar, the same breaking; blows: a blow breaks it. done is called as it is through. False: he is casting something already.
static func cast_free(id: String, secs: float, done: Callable, o := {}) -> bool:
	var h := Combat.hero
	if h.cast or not h.can_act() or Hero.it.moves() or not Hero.it.ground: return false
	h.cast = {"id": id, "name": o.get("name", id.capitalize()), "icon": o.get("icon", id), "t": 0.0, "of": secs, "channel": false, "can_break": true, "school": o.get("school", "holy")}
	_go = {"id": id, "N": {"goes": {}}, "to": null, "at": h.at + Vector3(sin(h.yaw), 0, cos(h.yaw)), "beat": 0.0, "pushed": 9, "free": done, "blows": o.get("blows", true)}
	_go.fx = Fx.play(id + "_cast", {"unit": h, "t": secs})
	Snd.play(id + "_cast")
	Moves.gather(id, {"school": o.get("school", "holy")}, secs, false)
	Bus.it.cast_began.emit(h, id, secs)
	return true

static func _cast(dt: float) -> void:
	var h := Combat.hero
	var c := h.cast
	if c.is_empty() or _go.is_empty(): return
	if Hero.it.moves() or not Hero.it.ground and not Hero.it.swim: return broken("moved")
	if not (h.can_act() if _go.has("free") else h.can_cast()): return broken("broken")
	var to: Unit = _go.to
	if to and to.dead and not c.channel: return broken("let go")
	Hero.it.turn(to.at if to else _go.at)
	c.t = float(c.t) + dt
	if c.channel:
		var every := float(_go.N.goes.get("every", 1.0))
		_go.beat += dt
		while _go and _go.beat >= every - 0.001 and h.cast:
			_go.beat -= every
			_deed(_go.id, _go.N, to, _go.at, "_beat")
	if c.t < float(c.of) - 0.0001 or h.cast.is_empty(): return
	var q := _go
	_go = {}
	h.cast = {}
	_spoke = Combat.clock
	if q.fx: q.fx.stop()
	Snd.cut(q.id + "_cast", 0.12)
	Bus.it.cast_done.emit(h, q.id)
	if c.channel:
		Moves.gathered()
		_deed(q.id, q.N, to, q.at, "_end")
		return
	if q.has("free"):
		Moves.gathered()
		q.free.call()
		return
	if h.power < cost(q.N): return Moves.gathered()
	if to and (to.far(h) > float(q.N.range) * 1.25 or not Combat.sees(h, to) and to.far(h) > 3.0):
		Moves.gathered()
		no("Too far away" if to.far(h) > float(q.N.range) else "Something is in the way")
		return
	_pay(q.N)
	Bus.it.used.emit(q.id)
	_deed(q.id, q.N, to, q.at)

static func broken(why: String) -> void:
	var h := Combat.hero
	if h.cast.is_empty(): return
	var q := _go
	var channel: bool = h.cast.get("channel", false) and not q.is_empty()
	var id: String = h.cast.get("id", "")
	h.cast = {}
	_go = {}
	if q.get("fx"): q.fx.stop()
	Moves.gathered()
	Snd.cut(id + "_cast", 0.1)
	if channel: _deed(q.id, q.N, q.to, q.at, "_end")
	elif why == "moved": shared[0] = minf(shared[0], Combat.clock + 0.1)      # nothing was cast: nothing to wait for
	Bus.it.cast_broken.emit(h, id, why)

# ---------------------------------------------------------------- his auto-attack

static func attack(on := true) -> void:
	if on and Hero.it.under:
		no("Not under water")
		return
	if on and not fights(Combat.target):
		var u: Unit = Combat.nearest(12.0)
		if u: Combat.aim_at(u)
	attacking = on

## Its key (key) or its place on the bar: on at whom he has chosen, else at the nearest; pressed again it is off, but not by one who hammers on it (HAMMERS seconds since the press before; Roland, GD).
const HAMMERS := 0.8
static var _pressed := -9.0
static func _toggle(key := false) -> bool:
	var since := Combat.clock - _pressed
	_pressed = Combat.clock
	if attacking:
		if since >= 0.0 and since < HAMMERS: return true
		attack(false)
		return true
	if not fights(Combat.target):
		var u := Combat.nearest(12.0 if Sheet.cls == "warrior" else 30.0)
		if u == null: return key and Drops.take_near() or no("Nobody is near")
		Combat.choose(u)
	attack()
	return attacking

static func fights(u: Unit) -> bool: return u != null and u.foe and not u.dead

## He is at it: his attack is on, and whom he has chosen is in reach. Then he faces it, wherever the eye looks (Hero._turn).
static func engaged() -> bool: return attacking and fights(Combat.target) and Combat.target.far(Combat.hero) <= float(num("w_attack" if Sheet.cls == "warrior" else "m_wand").range)

## A chosen foe has him face it as long as he stands (Robin); whoever holds mouse2 faces where he looks, but for the blow itself (Hero._turn).
static func _to_target() -> void:
	var t := Combat.target
	if t and t.foe and not t.dead and not t.is_("gone") and t.far(Combat.hero) < 30.0 and not Hero.it.moves() and not Hero.it.sits(): Hero.it.turn(t.at)

static func swing_now() -> Dictionary: return {"t": minf(swing_t, swing_of), "of": swing_of, "on": attacking or swing_t < swing_of}

static func _swing(dt: float) -> void:
	var h := Combat.hero
	var warrior := Sheet.cls == "warrior"
	var W := num("w_attack" if warrior else "m_wand")
	swing_of = maxf(0.4, float(W.get("every", 2.0)))
	swing_t += dt
	var O: Dictionary = W.get("off", {}) if Hero.it.twin else {}
	off_of = maxf(0.4, float(O.get("every", 2.0)))
	off_t += dt
	var to := Combat.target
	if attacking and not fights(to): attacking = false
	var off := swing_t < swing_of      # the first hand first, when both are ready
	if off and (O.is_empty() or off_t < off_of): return
	if not attacking or not engaged() or to.is_("gone"): return
	if not Hero.it.dash.is_empty(): return      # first he comes out of the dodge
	if not h.can_act() or h.cast or Hero.it.busy() or not Hero.it.free_hands() or h.is_("sealed") or h.is_("spins"): return
	if not warrior and (_next or Combat.clock < float(shared[0]) + 0.15 or Combat.clock < _spoke + LETS or not h.can_cast()): return
	if not faces(to) or not Combat.sees(h, to): return
	if Folk.riding(): Folk.mount("")
	Hero.it.sit(false)
	if off: off_t = clampf(off_t - off_of, 0.0, 0.7)      # what he had to wait for the other hand is not lost
	else: swing_t = 0.0
	row += 1
	_row_t = 0.0
	if warrior: Warrior.swing(W, to, off)
	else: deeds.m.spark(W, to)

## An ability's blow on one, rolled, crit and all; k: a share of it. what: more for `how` (Combat.harm); "sure_crit". Gives what went through.
static func hit(N: Dictionary, to: Unit, k := 1.0, what := {}) -> float:
	if to == null or to.dead or float(N.max) <= 0.0: return 0.0
	var S := Rules.strike(N, to, Combat.dice, what.get("part", ""), float(what.get("add", 0.0)), k, what.get("sure_crit", false) or Extras.sure_crit(N))
	crit = S.crit
	rolled = S.amount
	return Combat.harm(Combat.hero, to, S.amount, {"id": N.id, "school": N.school, "crit": S.crit, "great": N.great, "spell": N.id.begins_with("m_")}.merged(what, true))

## His own swing has landed.
static func swung(n: float, off := false) -> void: if n > 0.0: Combat.gain(Rules.rage_swing(crit, "offhand" if off else "weapon"))

## The same on everybody within r of a place; gives whom it struck.
static func burst(N: Dictionary, at: Vector3, r: float, k := 1.0, what := {}) -> Array[Unit]:
	var l := Combat.near(at, r)
	l.sort_custom(func(a: Unit, b: Unit) -> bool: return a.at.distance_squared_to(at) < b.at.distance_squared_to(at))
	l = l.slice(0, int(N.get("aoe", {}).get("most", 15)))
	for i in l.size(): hit(N, l[i], k, {"from": at, "among": i}.merged(what, true))
	return l

## Static Charges: more, or (-1) none.
static func spark(n: int) -> void:
	if n > 0: n = Extras.more_sparks(n)
	charges = 0 if n < 0 else mini(most, charges + n)
	_charge_t = 0.0
	if n > 0: Heard.play("static_full" if charges == most else "static_charge", null, 0.8, 1.0 + 0.05 * charges)
	if Sheet.talent("surge") > 0:
		Sheet.stale()
		Bus.it.stats_changed.emit()
	Extras.sparks(charges)

# ---------------------------------------------------------------- struck

static func struck(src: Unit, n: float, how: Dictionary) -> void:
	var h := Combat.hero
	if h.power_kind == "rage": Combat.gain(Rules.rage_taken(n + float(how.absorbed) * 0.5 + float(how.blocked) * 0.5))
	if h.cast and _go.get("blows", false) and n > 0.0: broken("broken")
	if h.cast and not h.cast.channel and not how.dot and _go and _go.pushed < PUSHED[1] and n > 0.0 and h.cast.can_break:
		_go.pushed += 1
		h.cast.t = maxf(0.0, float(h.cast.t) - float(PUSHED[0]))
	if Folk.riding() and n > 0.0: Folk.mount("")
	Extras.struck(src, n, how)
	if src and src.foe and (Combat.target == null or Combat.target.dead) and Sheet.cls == "warrior" and not Hero.it.moves(): Combat.aim_at(src)
	Hero.it.struck(src, n, how)

## His target fell or went: the next that is after him, close by, and his attack goes on with it; nobody: it ends.
static func lost(_u: Unit) -> void:
	if not attacking and swing_t > 3.0: return
	var best: Unit = null
	for u in Combat.near(Combat.hero.at, NEXT[0] if Sheet.cls == "warrior" else NEXT[1]):
		if u.in_fight and not u.is_("frog") and (best == null or u.far(Combat.hero) < best.far(Combat.hero)): best = u
	if best: Combat.aim_at(best)
	else: attacking = false

static func fell() -> void:
	broken("broken")
	drop_aim()
	attacking = false
	_next = {}
	Hero.it.falls()

# ---------------------------------------------------------------- the place chosen with the mouse

static func _choose(id: String, N: Dictionary) -> bool:
	drop_aim()
	var r := float(N.get("aoe", {}).get("r", 6.0))
	aims = {"id": id, "N": N, "at": Combat.hero.at, "r": r, "mark": Called.ring(r, N.school)}
	_aim()
	return true

static func drop_aim() -> void:
	if aims: (aims.mark as Called.Ring).let_go()
	aims = {}

static func _aim() -> void:
	if aims.is_empty(): return
	var g: Variant = ground(Main.it.hands.mouse)
	if g != null: aims.at = _within(g, float(aims.N.range))
	(aims.mark as Called.Ring).lie(aims.at)

## Where on the ground the mouse points.
static func ground(mouse: Vector2) -> Variant:
	var c := View.cam
	if c == null: return null
	var o := c.project_ray_origin(mouse)
	var d := c.project_ray_normal(mouse)
	var t := 1.0
	while t < 160.0:
		var p := o + d * t
		if p.y < maxf(World.floor_at(p.x, p.z, p.y + 1.0), World.water(p.x, p.z)): return p
		t += 0.2 + t * 0.02
	return null

## Whom the mouse is on: the nearest to the eye whose body it touches; foes, dummies.
static func under(mouse: Vector2) -> Unit:
	var c := View.cam
	if c == null: return null
	var o := c.project_ray_origin(mouse)
	var d := c.project_ray_normal(mouse)
	var best: Unit = null
	var on := o
	var m := INF
	var off := 0.0
	for u in Combat.everybody():
		if u == Combat.hero or u.dead or u.is_("gone"): continue
		var half := Vector3(0, maxf(0.0, u.tall * 0.5 - u.r), 0)      # about its breast: some fly
		var q := Geometry3D.get_closest_points_between_segments(o, o + d * 90.0, u.chest() - half, u.chest() + half)
		var away := o.distance_to(q[0])
		if q[0].distance_to(q[1]) < maxf(0.35, u.r) + 0.012 * away and away < m:
			m = away
			var whole := Geometry3D.get_closest_points_between_segments(o, o + d * 90.0, u.at, u.at + Vector3(0, u.tall, 0))      # from its feet to its head
			off = whole[0].distance_to(whole[1]) / maxf(away, 0.5)
			best = u
			on = q[0]
	if best and World.clear(o, on) < 0.97 and World.clear(o, best.chest()) < 0.9 and World.clear(o, best.head()) < 0.9: return null      # whatever is seen of it can be clicked, be it only a flank beside a stone
	if best and Folk.rather(o, d, best, off): return null      # one of the people stands there, and he means that one (Dale)
	return best

# ---------------------------------------------------------------- his hands

static func _hands() -> void:
	var I: Hands = Main.it.hands
	if I.next: Combat.next_target()
	if I.nearest: _toggle(true)
	if I.click != null: _click(I.click, false)
	if I.click_right != null: _click(I.click_right, true)
	if I.use: _use_key()
	I.once()

## What was clicked on. A foe: the left button chooses it, the right one begins his attack on it too (Robin, 2026-12-31). People and what has fallen: both the same.
static func _click(at: Vector2, right: bool) -> void:
	if aims:
		if right: return drop_aim()
		var g: Variant = ground(at)
		if g != null: aims.at = _within(g, float(aims.N.range))
		use(aims.id, aims.at)
		return
	var u := under(at)
	var lies := Drops.under(at) if u == null or u.dead else null      # a piece that lies there for him
	if lies:
		var why := Drops.click(lies)
		if why and not Combat.hero.in_fight: no(why)
		return
	if not (fights(u) and Combat.hero.in_fight) and _corpse(at, right, u): return      # in a fight he means the living one
	if u:
		Combat.choose(u)
		if right and u.foe: attack()
		return
	var who := _person(at)
	if who and Combat.hero.at.distance_to(who.at) < 5.0:
		Snd.play("target_folk")
		Folk.speak(who.id)
		return
	if who and right: return no("Too far away")      # the left button on one so far off is on nothing (Roland, GD: it did nothing at all)
	if right:
		var g: Variant = ground(at)
		if g != null and Combat.hero.at.distance_to(g) < Drops.CLICK and _take(g, 1.2): return      # beside a body
		var q := Folk.near()      # a waystone, a chest, a herb: under the mouse and close by
		if g != null and q and q.get("at") is Vector3 and Vector2(g.x - q.at.x, g.z - q.at.z).length() < 2.6: Folk.speak(q.get("id", ""))
	elif Combat.target and not Combat.hero.in_fight: Combat.choose(null)      # on nothing: he lets go of whom he had, but never in a fight

## One of the hub's people under the mouse, or {} (Dale: Folk.under).
static func _person(mouse: Vector2) -> Dictionary: return Folk.under(View.cam.project_ray_origin(mouse), View.cam.project_ray_normal(mouse))

## What a fallen one still has is taken with a click on it, or with E beside it, from the moment it falls and from as far as a piece of gear is (Curt: Mobs.lies_under, Mobs.corpse, Mobs.take). u: the living one under the pointer; whoever is nearer to the eye is meant.
static func _corpse(mouse: Vector2, right: bool, u: Unit) -> bool:
	var o := View.cam.project_ray_origin(mouse)
	var m := Mobs.lies_under(o, View.cam.project_ray_normal(mouse))
	if m == null or u and u.at.distance_to(o) < m.at.distance_to(o): return false
	if m.far(Combat.hero) > Drops.CLICK:
		if right: no("Too far away")
		return right
	Mobs.take(m)
	return true

static func _take(at: Vector3, r: float) -> bool:
	var u := Mobs.corpse(at, r)
	return u != null and Mobs.take(u)

static func _use_key() -> void:
	if Folk.near().get("kind", "") == "person" and not Combat.hero.in_fight: return Folk.speak(Folk.near().id)      # what the glass offers is what E does (Dale)
	if Drops.take_near(): return
	if _take(Combat.hero.at, 4.5): return      # as far as a blow throws one
	var q := Folk.near()
	if q: Folk.speak(q.get("id", ""))
