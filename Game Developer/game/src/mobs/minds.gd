class_name Minds
extends RefCounted
## How they think, by their way (design 3): melee, ranged, caster, charger, ambusher. One rule for all: they notice him by distance and level, warn, call their pack, come, strike with a swing one can read, use their
## special when it is ready and it fits, and go home healing when led too far. Owner: Curt. Called once a frame for each that is awake (Mob.tick); what it writes: m.go (metres a second), m.face, m.st.
## **Numbers to turn:** LEASH, WARNS, GAP, KEEPS.

const LEASH := 45.0          ## so far from its home it gives up (a boss: its own)
const LEASH_FAR := 34.0      ## or he is so far from it
const WARNS := 0.75          ## seconds from seeing him to coming
const GAP := 0.9             ## between the beginnings of two specials, whoever has them
const TOLD_AT_ONCE := 2
const AIM_AT_ONCE := 2       ## so many of one kind aim at him at the same time, and only one of them with a red shape; the others wait their turn (Roland, GD after Ross's find B8)
const AIMS := ["shot", "cast", "line", "volley"]
const KEEPS := [7.0, 15.0]   ## one who shoots: nearer than this it steps back now and then; farther it comes on
const THROWS_AFTER := 2.2    ## it cannot get to him for so long: it throws a stone
const HOME_AFTER := 9.0      ## and after so long without any way it goes home

static func think(m: Mob, dt: float) -> void:
	if m.K.post: return      # a crystal, an egg: it only stands
	match m.st:
		"calm": _calm(m, dt)
		"wait": _waits(m, dt)
		"warn": _warns(m)
		"fight": _fights(m, dt)
		"flee": _flees(m, dt)
		"home": _goes_home(m, dt)

# ---------------------------------------------------------------- at peace

static func _calm(m: Mob, dt: float) -> void:
	m.turn = 2.6
	if m.owner_:      # a boss's helper has no peace
		begin(m)
		return
	if _sees(m, dt):
		_notice(m)
		return
	if m.spot_.has("rival") and _quarrels(m, dt): return
	var from := m.flat(m.home)
	if m._said <= 0.0:
		m._said = m.rng.randf_range(2.5, 7.5)
		if m.d < 22.0 and m.rng.randf() < 0.3: m.sound("idle", 0.55, m.rng.randf_range(0.95, 1.06))
		if m.rng.randf() < 0.55 or from > m.roam:
			var a := m.rng.randf() * TAU
			var q := m.home + Vector3(sin(a), 0, cos(a)) * m.roam * sqrt(m.rng.randf())
			m._goal = q
			m._goes_to = World.water(q.x, q.z) <= World.height(q.x, q.z) or m.K.swims or m.hover > 0.0
		elif m.rng.randf() < 0.3 and m.d < 35.0: m.sound("idle", 0.4)
	m._said -= dt
	if m._goes_to:
		if m.flat(m._goal) < 0.6 or m.stuck > 1.2:
			m._goes_to = false
			m.stuck = 0.0
		else: m.goto(m._goal, m.K.walk, dt)

## Two who quarrel (Camps._two) go round each other; by turns one threatens or snaps, and the other gives way a step. Nobody is hurt, and it is over as soon as one of them has seen him. False: there is nobody to quarrel with. (Ross)
const SNAPS := [1.6, 3.4]
static func _quarrels(m: Mob, dt: float) -> bool:
	var p := m.spot_
	var q: Dictionary = p.rival
	var o := q.two[1 - int(p.nr)].mob as Mob
	if o == null or o.dead or o.st != "calm": return false
	if Mobs.clock >= q.next:
		q.turn = 1 - int(q.turn)
		q.at = Mobs.clock
		q.next = Mobs.clock + m.rng.randf_range(SNAPS[0], SNAPS[1])
		var w := m if q.turn == p.nr else o
		var n := "warn" if w.rng.randf() < 0.3 else "attack"
		w.fig.one(n, maxf(0.6, w.fig.long(n)))
		if w.d < 40.0: w.sound("idle" if n == "warn" else "attack", 0.5, w.rng.randf_range(0.95, 1.08))
	var since: float = Mobs.clock - q.at
	var off := 1.2 + m.r + (-0.4 if q.turn == p.nr and since < 0.6 else 0.8 if q.turn != p.nr and since > 0.3 and since < 1.3 else 0.0)
	var a := Mobs.clock * 0.2 + PI * int(p.nr)
	var to: Vector3 = p.mid + Vector3(sin(a), 0, cos(a)) * off
	if m.flat(to) > 0.2: m.goto(to, m.K.walk * (1.8 if since < 1.3 else 1.0), dt, false)
	m.face = m.yaw_to(o.at)
	m.turn = 6.0
	return true

## In a beginner's land one at a time turns on him (`one` in spawns.json; Roland, GD after Ross's find 37): who lives there leaves him alone while another is at him, and BREATH seconds after.
const BREATH := 8.0
static func _taken(m: Mob) -> bool: return Mobs.clock - Mobs.at_him < BREATH or _another(m)
static func _another(m: Mob) -> bool:
	for u in Mobs.list: if u != m and u is Mob and u.in_fight and not u.dead and (u as Mob).d < 30.0: return true
	return false

## Whether it notices him: near, before it rather than behind it, not through a hill, and less the lower it is.
static func _sees(m: Mob, dt: float) -> bool:
	if m.one and _taken(m): return false
	m._eyes -= dt
	if m._eyes > 0.0 or not Mobs.fair() or m.quiet or not Mobs.may_ask(-m._eyes): return false
	m._eyes = 0.22 + m.rng.randf() * 0.1
	if m.d > 40.0: return false
	var h := m.him()
	var see: float = m.K.see * Mobs.dares(m) * float(m.K.get("shy", 1.0))      # shy: it leaves him alone until he is so much nearer
	if absf(angle_difference(m.yaw, m.yaw_to(h.at))) > 1.7: see *= 0.6
	if m.d > see or absf(h.at.y - m.at.y) > 9.0: return false
	Mobs.asks += 1
	return m.d < 3.0 or World.clear(m.at + Vector3(0, 1.0, 0), h.at + Vector3(0, 1.2, 0)) > 0.97

static func _notice(m: Mob) -> void:
	m.set_st("warn")
	m.target = m.him()
	m.sound("call", 0.9)
	m.fig.one("warn", WARNS + 0.2)

static func _warns(m: Mob) -> void:
	m.turn = 8.0
	m.face = m.yaw_to(m.him().at)
	if not Mobs.fair():
		m.set_st("calm")
		return
	if m.t > WARNS:
		begin(m)
		call_pack(m)

## It comes for him.
static func begin(m: Mob) -> void:
	m.set_st("fight")
	m.in_fight = true
	m.target = m.him()
	m.lost = 0.0
	m.swing_t = minf(m.swing_t, 0.3)
	m.pause = maxf(m.pause, 0.5)

## Those of its pack who stand near hear it.
static func call_pack(m: Mob) -> void:
	for p: Variant in m.pals:
		var q := p as Mob
		if q == null or q == m or q.dead or q.st != "calm" and q.st != "wait" or q.flat(m.at) > 22.0: continue
		Mobs.later(q.rng.randf_range(0.15, 0.6), func() -> void: if not q.dead and (q.st == "calm" or q.st == "wait"): begin(q))

## Struck, or woken by somebody: it is awake at once, and so are its friends.
static func roused(m: Mob, _by: Unit) -> void:
	if m.dead or m.quiet or m.passive: return
	if m.st in ["calm", "wait", "warn"]:
		begin(m)
		m.sound("call", 0.8)
		call_pack(m)
	elif m.st == "home" and m.t > 1.2 and m.flat(m.home) < LEASH * 0.7 and Mobs.fair(): begin(m)

# ---- an ambusher stands still, half hidden, until he is quite near

static func _waits(m: Mob, dt: float) -> void:
	m.fig.hides(true)
	m._eyes -= dt
	if m._eyes > 0.0 or not Mobs.fair(): return
	m._eyes = 0.12
	if m.d < 7.0 * Mobs.dares(m) + 1.0:
		m.fig.hides(false)
		m.sound("call", 1.0)
		begin(m)
		call_pack(m)
		m.pause = 0.0
		for s: Dictionary in m.specials: m.cd[s.id] = minf(m.cd[s.id], 0.2)

# ---------------------------------------------------------------- the fight

static func _fights(m: Mob, dt: float) -> void:
	var h := m.him()
	if m.one: Mobs.at_him = Mobs.clock
	m.fig.hides(false)
	if _gives_up(m, h):
		go_home(m)
		return
	m.turn = m.K.turns
	m.face = m.yaw_to(h.at)
	if m.K.flees > 0.0 and not m.fled and m.share() < m.K.flees and m.rank == "":
		m.fled = true
		m.set_st("flee")
		m.sound("call", 1.1, 1.2)
		return
	if m.spring: _draws_back(m, h, dt)
	if m.spring or _special(m, h): return
	match m.K.way:
		"ranged", "caster": _from_afar(m, h, dt)
		_: _close(m, h, dt)

static func _gives_up(m: Mob, h: Unit) -> bool:
	if h.dead or Mobs.peace: return true
	if m.owner_: return false
	if Mobs.in_hub(): return true
	if m.lost > HOME_AFTER: return true
	return m.flat(m.home) > LEASH and m.grudge < 7.0 or m.flat(m.home) > LEASH * 1.5 or m.d > LEASH_FAR + (12.0 if m.grudge > 0.0 else 0.0)

## Its special, if one is ready and fits where he stands.
static func _special(m: Mob, h: Unit) -> bool:
	if m.pause > 0.0 or not m.blow.is_empty() or Mobs.clock - Mobs.told < GAP or Mobs.busy() >= TOLD_AT_ONCE: return false
	if m.one and _another(m): return false      # and none charges while another is on him
	for s: Dictionary in m.specials:
		if m.cd[s.id] > 0.0 or not may_aim(m, s): continue
		if start(m, s, h): return true
		if s.kind in ["rush", "leap"] and m.d < float(s.get("from", [0.0])[0]) and not m.is_("root") and m.sees_him():
			m.spring = {"s": s, "t": 0.0}
			return true
	return false

## Whether it is its turn to aim at him.
static func may_aim(m: Mob, s: Dictionary) -> bool:
	if m is Boss: return true
	if s.get("alone", false):      # while one rolls the others wait: two such at one moment nobody can step out of
		for u in Mobs.list: if u != m and u is Mob and not u.dead and u.move and u.move.o.get("id", "") == s.id: return false
	if not s.kind in AIMS: return true
	var red := float(s.get("told", 0.0)) > 0.0
	var n := 0
	for u in Mobs.list:
		if u == m or not u is Mob or u.dead or u.id != m.id or u.move == null or not u.move.o.kind in AIMS: continue
		if red and float(u.move.o.get("told", 0.0)) > 0.0: return false
		n += 1
	return n < AIM_AT_ONCE

## Too near for its leap: it goes back a few steps with its eyes on him, and then comes. Whoever stays at its heels keeps it from it.
static func _draws_back(m: Mob, h: Unit, dt: float) -> void:
	var s: Dictionary = m.spring.s
	m.spring.t += dt
	var u := -_to(h.at - m.at)
	m.go = u * float(m.K.run) * 0.95
	if m.d >= float(s.get("from", [0.0])[0]) + 0.4:
		m.spring = {}
		start(m, s, h)
	elif m.spring.t > 1.3 or m.stuck > 0.3:
		m.spring = {}
		m.cd[s.id] = 3.5

## Begins a special if it can be done from here.
static func start(m: Mob, s: Dictionary, h: Unit = null) -> bool:
	if h == null: h = m.him()
	var mv := MobMoves.make(m, s)
	if mv == null or not mv.fits(h): return false
	m.move = mv
	m.cd[s.id] = float(s.every) * m.rng.randf_range(0.85, 1.2) * (0.75 if m.rank != "" else 1.0)
	m.set_st("move")
	m.blow = {}
	if float(s.get("told", 0.0)) > 0.0 or s.get("cast", 0.0): Mobs.told = Mobs.clock
	var t1 := Time.get_ticks_usec() if Mobs.weighs else 0
	mv.start()
	if Mobs.weighs: Mobs.weigh("(begin)", t1)
	return true

## One who strikes from near: up to him, a little to the side of the others, and a swing when its time is come.
static func _close(m: Mob, h: Unit, dt: float) -> void:
	var reach: float = m.K.reach
	var run: float = m.K.run
	if not m.blow.is_empty():
		# it keeps with him while it draws back, but a runner gets away
		if m.d > reach * 0.7 and not m.blow.did: m.go = _to(h.at - m.at) * minf(run * 0.55, m.d * 4.0)
		return
	if m.d > reach * 0.85:
		m.goto(h.at, run if m.d > 2.5 else run * 0.7, dt, m.d > 6.0)
		_out_of_reach(m, h, dt, m.stuck > 0.1 or m.vel.length() < 0.7 and m.t > 1.0 or not m.level_with(h))
		return
	if not m.level_with(h):
		_out_of_reach(m, h, dt, true)
		return
	m.lost = maxf(0.0, m.lost - dt * 3.0)
	if m.swing_t <= 0.0 and absf(angle_difference(m.yaw, m.face)) < 0.7:
		m.begin_swing()
		return
	# round him a little, away from its neighbours
	var side := _side(m, h)
	if side != 0.0:
		var u := _to(h.at - m.at)
		m.go = Vector2(-u.y, u.x) * side * m.K.walk * 0.9

static func _to(v: Vector3) -> Vector2: return Vector2(v.x, v.z).normalized()

## Which way round him there is more room: -1, 0, 1.
static func _side(m: Mob, h: Unit) -> float:
	var me := atan2(m.at.x - h.at.x, m.at.z - h.at.z)
	var gap := 0.62
	var s := 0.0
	for u in Mobs.list:
		var q := u as Mob
		if q == null or q == m or q.dead or q.d > 4.0: continue
		var e := angle_difference(me, atan2(q.at.x - h.at.x, q.at.z - h.at.z))
		if absf(e) < gap:
			gap = absf(e)
			s = 1.0 if e >= 0.0 else -1.0
	return s

## It wants to him and does not come: after a while it throws a stone, and in the end it goes home.
static func _out_of_reach(m: Mob, h: Unit, dt: float, blocked: bool) -> void:
	if not blocked:
		m.lost = maxf(0.0, m.lost - dt)
		return
	m.lost += dt
	if m.lost > THROWS_AFTER and m.swing_t <= 0.0 and m.d < 26.0 and m.sees_him():
		m.lost = THROWS_AFTER * 0.5
		m.swing_t = m.swing_time * 1.1
		start(m, {"id": "stone", "kind": "shot", "from": [0.0, 26.0], "every": 0.0, "told": 0.0, "wind": 0.6, "hit": 0.8, "speed": 17.0, "arc": 1.4, "rest": 0.2, "fx": "mob_stone"}, h)

## One who shoots or casts: within its range and in sight of him, it stands; too near it steps back now and then.
static func _from_afar(m: Mob, h: Unit, dt: float) -> void:
	var reach: float = m.K.range
	if (m.is_("silence") or not m.can_act()):      # it cannot cast: it comes and beats him with what it holds
		_close(m, h, dt)
		return
	var sees := m.sees_him()
	if m.d > reach or not sees:
		m.goto(h.at, m.K.run, dt)
		m.lost = m.lost + dt if m.stuck > 0.1 or not sees and m.vel.length() < 0.5 else maxf(0.0, m.lost - dt)
		return
	m.lost = maxf(0.0, m.lost - dt * 2.0)
	for q: Dictionary in m.specials:      # its wail, its ring of ice does not carry so far: it comes nearer for it
		if q.get("away", false): continue      # but not for its leap away from him
		var to: float = (q.get("from", [0.0, 14.0]) as Array)[1]
		if m.cd[q.id] <= 0.0 and m.pause <= 0.0 and to < m.d and to < 13.0:
			m.goto(h.at, m.K.run, dt)
			return
	if m._back_t > 0.0:
		m._back_t -= dt
		var a := m.yaw_to(h.at) + PI + m._way_side * 0.5
		var q := m.at + Vector3(sin(a), 0, cos(a)) * 3.0
		m.goto(q, m.K.run * 0.75, dt, false)
		return
	if m.d < KEEPS[0] * 0.6 and m._backs < 3 and m.flat(m.home) < LEASH * 0.6 and m.t > 1.5:
		m._backs += 1
		m._back_t = 1.1
		m._way_side = 1.0 if m.rng.randf() < 0.5 else -1.0
		m.t = 0.0
		return
	if m.d < 1.8 and m._backs >= 3 and m.K.way == "ranged":      # cornered it strikes
		_close(m, h, dt)
		return
	var b: Dictionary = {"id": "bolt", "kind": "shot"}
	if m.swing_t <= 0.0 and absf(angle_difference(m.yaw, m.face)) < 0.4 and may_aim(m, b):
		m.swing_t = m.swing_time * m.rng.randf_range(0.95, 1.1)
		b = {"id": "bolt", "kind": "shot", "every": 0.0, "wind": 0.55, "hit": 1.0, "speed": 26.0, "told": 0.0, "rest": 0.1} if m.K.way == "ranged" else {"id": "bolt", "kind": "cast", "every": 0.0, "cast": 1.7, "hit": 1.25, "speed": 17.0, "told": 0.0, "rest": 0.15, "name": "Bolt"}
		b = b.merged(m.K.bolt, true)
		b["school"] = m.K.school
		b["from"] = [0.0, reach + 2.0]      # as far as it stands off
		start(m, b, h)
	elif m.d > KEEPS[0] and m.swing_t > 0.0:      # it does not stand like a post; but while it waits for its turn it stays where it sees him
		var u := _to(h.at - m.at)
		m.go = Vector2(-u.y, u.x) * m._way_side * m.K.walk * 0.6
		if m.rng.randf() < dt * 0.3: m._way_side = -m._way_side

# ---------------------------------------------------------------- away

## A coward runs for his friends, brings them, and is brave again.
static func _flees(m: Mob, dt: float) -> void:
	var h := m.him()
	if m.dead: return
	var friend: Mob = null
	var least := 42.0
	for u in Mobs.list:
		var q := u as Mob
		if q and q != m and not q.dead and q.race == m.race and q.st in ["calm", "wait"] and q.flat(m.at) < least:
			least = q.flat(m.at)
			friend = q
	m.turn = 9.0
	if friend:
		m.goto(friend.at, m.K.run * 0.92, dt)
		if least < 4.0:
			begin(friend)
			call_pack(friend)
			m.set_st("fight")
			return
	else:
		var a := m.yaw_to(h.at) + PI
		m.goto(m.at + Vector3(sin(a), 0, cos(a)) * 6.0, m.K.run * 0.85, dt)
	if m.t > (7.0 if friend else 3.2): m.set_st("fight")

static func go_home(m: Mob) -> void:
	m.stop_move(true)
	m.blow = {}
	m.set_st("home")
	m.in_fight = false
	m.target = null
	m.stuck = 0.0
	m._backs = 0
	m.fled = false
	m.held = 0.0
	m.spring = {}

static func _goes_home(m: Mob, dt: float) -> void:
	m.turn = 9.0
	m.hp = minf(m.hp_max, m.hp + m.hp_max * 0.16 * dt)
	m.auras = m.auras.filter(func(a: Dictionary) -> bool: return not a.get("bad", true))
	if m.flat(m.home) < 1.6:
		m.hp = m.hp_max
		m.lost = 0.0
		m.grudge = 0.0
		m.set_st("wait" if m.K.way == "ambusher" else "calm")
		m._said = 1.0
		m._goes_to = false
		return
	m.goto(m.home, m.K.run * 1.35, dt)
	if m.t > 12.0 or m.stuck > 3.0 or m.t > 3.0 and m.d > 60.0:      # it does not find home, or is far from him: where nobody sees it, it is set there
		if m.d > 22.0 or m.t > 25.0:
			m.at = m.home
			m.stuck = 0.0
