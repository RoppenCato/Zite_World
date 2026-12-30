class_name MobMove
extends RefCounted
## One thing a mob or a boss does that takes a while, can be seen coming and can be got away from. The kinds of it are in moves.gd; a boss writes his own with the same words. Owner: Curt.
##   o: its row in data/minds.json: {"id", "kind", "every", "told", "hit" (in plain swings), "from": [least, most] metres, "school", "aura": {...}, "shove": m, "fx": name, "anim": movement, "rest": seconds in which it does nothing after it, "open": seconds dazed after it, and every blow tells}
##   after(1.2, func(): ...)         something at that second of it
##   each = func(dt): ...            each frame
##   mark("circle", {...})           a red shape that ends with it
##   cast(2.0, "Hex", func(): ...)   a cast bar; what comes when it is done. Broken by Combat.break_cast, a stun, a silence
##   hit(1.0) hit_circle(p, r) hit_cone(...) hit_line(...) hit_ring(...)      strikes him if he is there
##   done()                          it is over

var m: Mob
var o := {}
var t := 0.0
var over := false
var is_cast := false
var breaks := true               ## a stun ends it
var each := Callable()
var _plan: Array = []
var lays := true                 ## does this blow lay its aura on him? "aura_last" in the row: only the last of many does, so that he who is held by one can leave the next
var _ends: Array = []            ## [handle, only when it is broken]
var _bar := Callable()
var _channel := false
const FEET := ["rush", "leap", "blink", "fade", "latch"]      ## with these it goes to him

func _init(who: Mob, row: Dictionary) -> void:
	m = who
	o = row
	breaks = not (m.rank == "boss" or row.get("firm", false))

# ---------------------------------------------------------------- for whoever writes one

func begin() -> void: done()
func tick(_dt: float) -> void: pass
func leaves(_broken: bool) -> void: pass

## Whether it can be done from where they stand.
func fits(h: Unit) -> bool:
	var from: Array = o.get("from", [0.0, 14.0])
	if m.d < float(from[0]) or m.d > float(from[1]): return false
	if o.get("kind") in FEET and (m.is_("root") or m.kept()): return false
	if Mob.he_dives(): return false
	if o.has("under") and m.share() > float(o.under): return false
	if (o.has("cast") or o.get("cast_like", false)) and (m.is_("silence") or not m.can_act()): return false
	return not o.get("needs_sight", true) or m.sees_him() or m.level_with(h) and m.d < 3.0

func told() -> float: return float(o.get("told", 1.2))
func much() -> float: return float(o.get("hit", 2.0))
func school() -> String: return o.get("school", m.K.school)
## What its effects and sounds are called by: <mob>_<special>.
func tag() -> String: return "%s_%s" % [m.K.get("as", m.id), o.id]
func fx_name(more := "") -> String: return str(o.get("fx", tag())) + more
func him() -> Unit: return Combat.hero

func after(secs: float, what: Callable) -> void:
	_plan.append([secs, what])
	_plan.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])

func done() -> void: over = true

## A red shape on the ground; it goes when the move goes.
func mark(shape: String, q: Dictionary) -> Fx.Handle:
	var h := MobMove.red(shape, {"school": school(), "unit_level": m.level}.merged(q, true))
	_ends.append(h)
	return h

## An effect that goes with the move (its light while it casts); fx: one that lives by itself.
func light(more: String, q := {}) -> Fx.Handle:
	var h := Fx.play(fx_name(more), {"unit": m, "school": school(), "level": m.level, "scale": m.K.scale}.merged(q, true))
	_ends.append(h)
	return h
func fx(more: String, q := {}) -> Fx.Handle: return Fx.play(fx_name(more), {"school": school(), "level": m.level, "scale": m.K.scale}.merged(q, true))
func sound(what := "", loud := 1.0) -> void: Mobs.heard(tag() + ("_" + what if what else ""), m.at, loud, m.K.pitch, school())
## Every red shape of theirs goes through here, so that a test can know what he is told (Trial.reds) and get out of the way of it.
static func red(shape: String, q: Dictionary) -> Fx.Handle:
	var h := Fx.mark(shape, q)
	if Trial.watches: Trial.reds.append({"shape": shape, "q": q.duplicate(), "h": h, "until": Mobs.clock + float(q.get("t", 1.0)), "born": Mobs.clock, "misses": randf() > Trial.hand})
	return h
static func shift(h: Fx.Handle, to: Vector3) -> void:
	h.move(to)
	for r in Trial.reds: if r.h == h: r.q.at = to
static func turn(h: Fx.Handle, yaw: float) -> void:
	h.turn(yaw)
	for r in Trial.reds: if r.h == h: r.q.yaw = yaw
static func reach(h: Fx.Handle, from: Vector3, to: Vector3) -> void: if h: h.reach(from, to)

## It draws back for so long and strikes then: the movement told so that the blow falls when the shape is full.
func tell(secs: float, clip := "") -> void: m.fig.tell(clip if clip else str(o.get("anim", o.id)), secs)
## The movement that bears the name of this special, or the one given while there is none.
func own(clip: String) -> String: return str(o.id) if m.fig.has(str(o.id)) else clip

## So long before the blow a shape stops following him: he can still walk out of it, `metres` from its middle to its edge, a third of a second after he has seen that it stands (five metres a second). Never more than two thirds of the warning.
func locks(metres: float, of: float) -> float: return float(o.locks) if o.has("locks") else clampf(0.33 + (metres + 0.25) / 5.0, 0.35, of * 0.66)

## Its hands while it casts: held where they are full until the bar is done. One that has a movement of its own for this (`anim`, with its moment in `when`) ends in that.
func casts(secs: float) -> void:
	var its := str(o.get("anim", o.id))
	if its == "cast" or not m.fig.has(its):
		m.fig.holds("cast")
		return
	var w := m.fig.blow_at(its)
	if secs > w + 0.35:
		m.fig.holds("cast")
		after(secs - w, func() -> void: m.fig.one(its, m.fig.long(its)))
	else: m.fig.meets(its, secs)

func cast(secs: float, what: String, then: Callable, can_break := true, channel := false) -> void:
	is_cast = can_break
	_bar = then
	_channel = channel
	m.cast = {"id": "%s_%s" % [m.id, o.id], "name": what, "icon": o.get("icon", ""), "t": 0.0, "of": secs, "channel": channel, "can_break": can_break, "school": school()}
	Bus.it.cast_began.emit(m, m.cast.id, secs)

func hit(k := -1.0, q := {}) -> float:
	var went := m.hurt_him(k if k >= 0.0 else much(), o.id, school(), q)
	if lays and o.has("aura") and (went > 0.0 or him().shield > 0.0): Mobs.lay(m, o.aura, "%s_%s" % [m.id, o.id])
	if o.get("shove", 0.0) > 0.0: Mobs.throw_him(m.at, o.shove, 0.32, o.get("up", 0.0))
	return went

func hit_circle(p: Vector3, r: float, k := -1.0) -> bool:
	if not in_circle(him(), p, r): return false
	hit(k)
	return true
func hit_ring(p: Vector3, r0: float, r: float, k := -1.0) -> bool:
	if not in_ring(him(), p, r0, r): return false
	hit(k)
	return true
func hit_cone(p: Vector3, yaw: float, wide: float, r: float, k := -1.0) -> bool:
	if not in_cone(him(), p, yaw, wide, r): return false
	hit(k)
	return true
func hit_line(p: Vector3, yaw: float, long: float, wide: float, k := -1.0) -> bool:
	if not in_line(him(), p, yaw, long, wide): return false
	hit(k)
	return true

# ---------------------------------------------------------------- where he is

const SLACK := 0.5           ## so much of his own thickness counts: he who has all but got out is out
static func _level(h: Unit, p: Vector3) -> bool: return not h.dead and absf(h.at.y - p.y) < 3.6
static func in_circle(h: Unit, p: Vector3, r: float) -> bool: return _level(h, p) and Vector2(h.at.x - p.x, h.at.z - p.z).length() <= r + h.r * SLACK
static func in_ring(h: Unit, p: Vector3, r0: float, r: float) -> bool: return in_circle(h, p, r) and Vector2(h.at.x - p.x, h.at.z - p.z).length() >= r0 - h.r * SLACK
static func in_cone(h: Unit, p: Vector3, yaw: float, wide: float, r: float) -> bool:
	if not in_circle(h, p, r): return false
	var u := Vector2(h.at.x - p.x, h.at.z - p.z)
	var l := u.length()
	return l < 0.7 or absf(angle_difference(yaw, atan2(u.x, u.y))) <= wide * 0.5 + asin(minf(0.9, h.r * SLACK / l))
static func in_line(h: Unit, p: Vector3, yaw: float, long: float, wide: float) -> bool:
	if h.dead or absf(h.at.y - p.y) > 5.0: return false
	var u := Vector2(h.at.x - p.x, h.at.z - p.z)
	var f := Vector2(sin(yaw), cos(yaw))
	var a := u.dot(f)
	return a > -h.r * SLACK and a < long + h.r * SLACK and absf(u.dot(Vector2(f.y, -f.x))) <= wide * 0.5 + h.r * SLACK

## A place so far from him that way, on the ground.
static func ground(p: Vector3) -> Vector3:
	p.y = World.floor_at(p.x, p.z, p.y + 2.0)
	return p
## Where he will be in so many seconds if he goes on as he goes (half believed).
static func where_he_goes(secs: float) -> Vector3:
	var h := Combat.hero
	return ground(h.at + Mobs.his_pace * secs * 0.5)

# ---------------------------------------------------------------- called by Mob

func start() -> void:
	m.go = Vector2.ZERO
	begin()

func step(dt: float) -> void:
	if over: return
	t += dt
	if not m.cast.is_empty() and _bar.is_valid():
		if is_cast and (m.is_("silence") or not m.can_act()):
			m.stop_move(true)
			return
		m.cast.t += dt
		if m.cast.t >= m.cast.of:
			var id: String = m.cast.id
			var then := _bar
			_bar = Callable()
			m.cast = {}
			Bus.it.cast_done.emit(m, id)
			then.call()
	while not over and not _plan.is_empty() and _plan[0][0] <= t:
		var p: Array = _plan.pop_front()
		(p[1] as Callable).call()
	if over: return
	tick(dt)
	if each.is_valid() and not over: each.call(dt)

func end(broken: bool) -> void:
	over = true
	if broken and is_cast and not m.cast.is_empty(): Bus.it.cast_broken.emit(m, m.cast.id, "broken")
	m.cast = {}
	_plan.clear()
	each = Callable()
	for h: Fx.Handle in _ends:
		h.stop()
		Trial.gone(h)
	_ends.clear()
	leaves(broken)
	if m.fig: m.fig.free_one() if broken else m.fig.keep("")
