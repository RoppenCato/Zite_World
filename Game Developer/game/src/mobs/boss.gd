class_name Boss
extends Mob
## What all nineteen have in common: a lair, an entrance with a name and a word, moves taken in turn and told beforehand, an act at half health, helpers and things in the arena that go with him, anger after a long while,
## home and whole again when one flees. Each has a script of its own in bosses/<id>.gd with his do_<move>(v) and what changes in his acts; the numbers of the moves are in data/minds.json, how often and how hard Norm's
## in data/bosses.json. Owner: Curt.
## For the scripts, besides what MobMove offers:
##   lanes(v, at, yaw, n, wide, free, told)     n lanes side by side, all but those in `free` struck
##   rings(v, [[r0, r], ...], told, gap)        one after the other
##   rain(v, n, r, told, gap, spread)           circles where he stands and round about
##   spokes(v, n, secs, turns)                  beams like a wheel's spokes that turn
##   surge(v, yaw, gap, gap_wide, speed, told)  a wave over the whole arena with one gap
##   swoops(v, s, middle, yaw, wide, told, high)     he flies over the arena along a line and strikes it
##   helper(id, at, level, more)  prop(model, shapes, at)  link(helper, name)  say(words)  middle()  on_floor(angle, metres)  leave(at, r, secs, id, more)  now(row)  sealed(true)  hides(true)

const NOTICES := 0.85        ## he sees one who comes so far into his lair (a part of its radius)
const LETS_GO := 20.0        ## so far beyond his lair one may go: there lies the line on the ground (LairEdge),
const STAYS := 8.0           ## and so far his own feet carry him, so that nobody who steps back from his blows has him at his heels up to the line
const UNDER := 10.0          ## seconds he waits for one who has dived; then it is as if that one had run away (Roland, GD: diving out of a told blow is allowed, Gillwater is no trick)
const GRACE := 4.0           ## seconds beyond it; then he turns, walks home and mends on the way, and nothing reaches him until he is whole
const MENDS := 5.0           ## seconds that takes
const ENTERS := 2.4          ## an entrance, where the model has none of its own
const ANGRY := 300.0         ## seconds; then he strikes harder and harder

var lair := {}
var act := 0
var acts: Array = [{"at": 1.0, "quick": 1.0, "dmg": 1.0}]
var quick := 1.0
var hard := 1.0
var fight_t := 0.0
var angry_t := ANGRY
var angry := 0
var away_t := 0.0
var under_t := 0.0           ## so long his guest has been under water
var turns_back := false      ## he is on his way home, mending
var _got := 0.0              ## so near to it he has come, and when
var _got_t := 0.0
var _heals := 0.0             ## health a second
var _edge: LairEdge
var _said_t := -99.0
var helpers: Array[Mob] = []
var things: Array[Node3D] = []
var walls: Array = []
var links: Array = []        ## [a helper, the light between it and him]
var last := ""
var between := 2.2           ## seconds of plain blows between two moves
var began := false
var base_dmg := 1.0
var _rage: Fx.Handle

## In place of _init: which script it is depends on the id.
func come(id_: String, at_: Vector3, level_: int, lair_: Dictionary) -> void:
	_init(id_, at_, level_ if level_ > 0 else int(Mobs.kind(id_).get("level", 1)), "boss")
	K.firm = true
	r = K.r      # a boss is as large as he was made
	tall = K.tall
	K.scale = 1.0
	lair = lair_
	acts = K.get("acts", acts)
	base_dmg = dmg
	angry_t = float(Rules.mob(id, level, "boss").patience)
	yaw = lair.yaw
	face = yaw
	home_yaw = yaw
	roam = 0.0
	st = "calm"
	between = float(K.get("between", 2.2))
	for s: Dictionary in specials: s.merge({"from": [0.0, 60.0], "needs_sight": false, "firm": true})
	_anew()
	setup()

func _anew() -> void: for s: Dictionary in specials: cd[s.id] = float(s.get("first", 4.0))

# ---------------------------------------------------------------- each script's own

func setup() -> void: pass                         ## he stands; before his figure is made
func arena() -> void: pass                         ## what stands in his lair: stones, crystals
func waiting() -> void: pass                       ## nobody has come yet
func on_act(_n: int) -> void: pass                 ## 1: the second act begins
func on_end(_won: bool) -> void: pass
func while_fighting(_dt: float) -> void: pass      ## each frame, moves too
func may(_move: String) -> bool: return true

# ---------------------------------------------------------------- for the scripts

func middle() -> Vector3: return lair.at
func on_floor(a: float, m: float, from: Vector3 = lair.at) -> Vector3: return MobMove.ground(from + Vector3(sin(a), 0, cos(a)) * m)
func say(words: String) -> void: if words != "" and d < 80.0: Mobs.says(self, words)
func alive(l: Array) -> Array: return l.filter(func(q: Mob) -> bool: return is_instance_valid(q) and not q.dead)
func told_(secs: float) -> float: return secs / lerpf(1.0, quick, 0.6)      ## told a little shorter as he grows angry

## To the edge of his lair that way.
func room(from: Vector3, yaw_: float) -> float:
	var u := Vector2(from.x - lair.at.x, from.z - lair.at.z)
	var f := Vector2(sin(yaw_), cos(yaw_))
	var R: float = float(lair.r) + 2.0
	var b := u.dot(f)
	var c := u.length_squared() - R * R
	if c > 0.0: return 14.0
	return maxf(8.0, -b + sqrt(b * b - c))

func special(id_: String) -> Dictionary:
	for s: Dictionary in specials: if s.id == id_: return s
	return {}
## One of his moves that no clock calls: a change of act.
func now(row: Dictionary) -> void:
	stop_move(true)
	Minds.start(self, {"kind": "own", "from": [0.0, 99.0], "needs_sight": false, "firm": true, "every": 0.0}.merged(row, true))

## One of his own: it falls with him, gives nothing, and has no camp. more: any fields of its row in data/minds.json, and "hp": a share of his own health.
func helper(id_: String, at_: Vector3, level_ := 0, more := {}) -> Mob:
	var m := Mob.new(id_, at_, level_ if level_ > 0 else level, "")
	for k: String in more: if k != "hp" and k != "scale": m.K[k] = more[k]
	if more.has("scale"):
		m.r *= more.scale
		m.tall *= more.scale
		m.K.scale = float(more.scale)
	if more.has("specials"):
		m.specials = more.specials
		m.cd = {}
		for s: Dictionary in m.specials: m.cd[s.id] = float(s.get("first", 3.0)) * rng.randf_range(0.7, 1.3)
	if more.has("name"): m.name = more.name
	if more.has("hp"):
		m.hp_max = maxf(1.0, hp_max * float(more.hp))
		m.hp = m.hp_max
	if more.has("dmg"): m.dmg = base_dmg * float(more.dmg)
	m.owner_ = self
	m.home = m.at
	m.K.lies = 1.5
	m.st = "calm"
	if m.K.post:
		m.passive = true
		m.yaw = m.yaw_to(him().at)      # it never turns: so it stands with its face to him from the start
		m.face = m.yaw
		m.home_yaw = m.yaw
	Mobs.add(m)
	m.in_fight = began
	helpers.append(m)
	Fx.play("mob_spawn", {"at": m.at, "r": m.r, "school": K.school})
	return m

## A light from one of his to him, as long as it lives.
func link(m: Mob, id_: String) -> void: links.append([m, Fx.play("%s_%s_beam" % [id, id_], {"from": m.chest(), "to": chest(), "t": 999.0, "school": K.school})])

## A model of the ruins (ruins/...), or plain shapes in its place; what of it is solid is added with wall().
func prop(model: String, parts: Array, p: Vector3, yaw_ := 0.0, size := 1.0) -> Node3D:
	var n: Node3D = Models.make(model) if Models.has(model) else StandIns.Shapes.new({"parts": parts})
	Mobs.it.add_child(n)
	things.append(n)
	n.position = MobMove.ground(p)
	n.rotation.y = yaw_
	n.scale = Vector3.ONE * size
	return n
func wall(n: Node3D, r_: float, high: float) -> void: walls.append([n, World.wall(n.position, r_, high)])
func breaks_thing(n: Node3D) -> void:
	for w: Array in walls.duplicate():
		if w[0] == n:
			World.gone(w[1])
			walls.erase(w)
	things.erase(n)
	if is_instance_valid(n): n.queue_free()

## He is not to be seen nor struck for a while (into the ground, into the air).
func hides(on: bool, how := "_out") -> void:
	if on != out: Fx.play("%s%s" % [id, how if on else "_in"], {"at": at, "r": r * 1.4, "school": K.school})
	out = on
## He is seen, and not reached.
func sealed(on: bool) -> void:
	auras = auras.filter(func(a: Dictionary) -> bool: return a.id != "aloft")
	if on: auras.append({"id": "aloft", "name": "", "icon": "", "of": 0.0, "left": 0.0, "stacks": 1, "bad": false, "school": "physical", "text": "", "sealed": true, "gone": true, "hidden": true})
func aloft(dt: float, h: float) -> void: air = move_toward(air, h, dt * 15.0)

func lanes(v: MobMove, at_: Vector3, yaw_: float, n: int, wide: float, free: Array, secs: float, much := -1.0, long := 0.0, fx_more := "") -> void:
	var l: float = long if long > 0.0 else float(lair.r) * 2.0 + 8.0
	var side := Vector3(cos(yaw_), 0, -sin(yaw_))
	var s := v.t
	for i in n:
		if i in free: continue
		var p := at_ + side * (i - (n - 1) * 0.5) * wide - Vector3(sin(yaw_), 0, cos(yaw_)) * l * 0.5
		p.y = at_.y
		v.mark("line", {"at": p, "yaw": yaw_, "long": l, "wide": wide * 0.94, "t": secs})
		v.after(s + secs, func() -> void:
			v.fx(fx_more, {"at": p, "yaw": yaw_, "long": l, "wide": wide, "from": p, "to": p + Vector3(sin(yaw_), 0, cos(yaw_)) * l})
			v.hit_line(p, yaw_, l, wide * 0.94, much))
	v.after(s + secs, func() -> void: Mobs.heard("%s_%s" % [id, v.o.id], him().at, 1.2, 1.0, v.school()))

func rings(v: MobMove, list: Array, secs: float, gap: float, much := -1.0, at_: Variant = null) -> float:
	var s := v.t
	for i in list.size():
		var r0: float = list[i][0]
		var r1: float = list[i][1]
		v.after(s + i * gap, func() -> void:
			var c: Vector3 = at_ if at_ is Vector3 else at
			if r0 <= 0.1: v.mark("circle", {"at": c, "r": r1, "t": secs})
			else: v.mark("ring", {"at": c, "r0": r0, "r": r1, "t": secs})
			v.after(s + i * gap + secs, func() -> void:
				v.fx("", {"at": c, "r0": r0, "r": r1})
				Mobs.heard("%s_%s" % [id, v.o.id], c, 1.2, 1.0, v.school())
				v.hit_ring(c, r0, r1, much)))
	return s + (list.size() - 1) * gap + secs

## more: "throws": out of his hand; "falls": false: nothing is seen falling; "lie": {"for", ...} what stays there.
func rain(v: MobMove, n: int, r_: float, secs: float, gap: float, spread: float, much := -1.0, more := {}) -> float:
	var s := v.t
	for i in n:
		v.after(s + i * gap, func() -> void:
			var p := him().at
			if i % 3 != 0 and spread > 0.0: p += Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)) * spread
			p = MobMove.ground(p)
			v.mark("circle", {"at": p, "r": r_, "t": secs})
			if more.get("falls", true): v.fx("_fly", {"from": spot(more.throws if more.throws is String else "hand_r") if more.has("throws") else p + Vector3(3, 16, 2), "to": p, "t": secs, "arc": 4.0 if more.get("throws", false) else 0.0})
			v.after(s + i * gap + secs, func() -> void:
				v.fx("", {"at": p, "r": r_})
				Mobs.heard("%s_%s_land" % [id, v.o.id], p, 1.0, 1.0, v.school())
				v.hit_circle(p, r_, much)
				if more.has("lie"): leave(p, r_, more.lie.for, v.o.id, more.lie)))
	return s + (n - 1) * gap + secs

## Something that stays on the ground. more: any field of Lies.One.
func leave(p: Vector3, r_: float, secs: float, id_: String, more := {}) -> Lies.One:
	return Lies.put({"at": p, "r": r_, "for": secs, "src": self, "id": id_, "school": K.school, "much": 0.4, "every": 0.7}.merged(more, true))

## n beams from him outward that turn like a wheel. turns: radians a second.
func spokes(v: MobMove, n: int, secs: float, turns: float, wide := 1.6, long := 0.0, much := -1.0, before := 1.6) -> void:
	var l: float = long if long > 0.0 else float(lair.r) + 4.0
	var a0 := yaw_to(him().at) + PI / n      # he stands between two of them as they come
	var s := v.t
	var rays: Array = []
	var end := func(a: float) -> Vector3: return on_floor(a, l, at) + Vector3(0, 1, 0)
	for i in n:
		v.mark("line", {"at": at, "yaw": a0 + TAU * i / n, "long": l, "wide": wide, "t": before})
		Trial.sweep("line", {"at": at, "yaw": a0 + TAU * i / n, "long": l, "wide": wide}, turns, before, secs)
	var bites := [0.0]
	v.after(s + before, func() -> void:
		Mobs.heard("%s_%s" % [id, v.o.id], at, 1.2, 1.0, v.school())
		for i in n: rays.append(v.light("_beam", {"from": chest(), "to": end.call(a0 + TAU * i / n), "t": secs, "unit": null}))
		v.each = func(dt: float) -> void:
			var a := a0 + turns * (v.t - s - before)
			bites[0] -= dt
			for i in n:
				var b := a + TAU * i / n
				MobMove.reach(rays[i], chest(), end.call(b))
				if bites[0] <= 0.0 and MobMove.in_line(him(), at, b, l, wide):
					bites[0] = 1.0
					v.hit(much))
	v.after(s + before + secs, func() -> void:
		v.each = Callable()
		for q: Fx.Handle in rays: q.stop())

## A wall of it from one side of the arena to the other, as broad as the arena, with one gap that can be seen before. Gives the second at which it has gone by.
func surge(v: MobMove, yaw_: float, gap: float, gap_wide: float, speed: float, secs: float, much := -1.0, push := 6.0) -> float:
	var R: float = float(lair.r) + 3.0
	var f := Vector3(sin(yaw_), 0, cos(yaw_))
	var side := Vector3(cos(yaw_), 0, -sin(yaw_))
	var from := middle() - f * R
	var s := v.t
	var parts := [[-R, gap - gap_wide * 0.5], [gap + gap_wide * 0.5, R]].filter(func(q: Array) -> bool: return q[1] - q[0] > 0.5)
	for q: Array in parts:
		v.mark("line", {"at": from + side * (q[0] + q[1]) * 0.5, "yaw": yaw_, "long": R * 2.0, "wide": q[1] - q[0], "t": secs})
		Trial.sweep("line", {"at": from + side * (q[0] + q[1]) * 0.5, "yaw": yaw_, "long": R * 2.0, "wide": q[1] - q[0]}, 0.0, secs, R * 2.0 / speed)
	v.after(s + secs, func() -> void:
		var had := [false]
		Mobs.heard("%s_%s" % [id, v.o.id], him().at, 1.3, 1.0, v.school())
		for q: Array in parts:
			var w: float = q[1] - q[0]
			var p: Vector3 = from + side * (q[0] + q[1]) * 0.5
			var o := Lies.put({"at": p, "r": w * 0.5, "for": R * 2.0 / speed, "way": Vector2(f.x, f.z) * speed, "every": 0.05, "src": self, "id": v.o.id, "school": v.school(), "much": much if much >= 0.0 else v.much(), "shove": push, "fx": "",
				"test": func(z: Lies.One) -> bool: return not had[0] and MobMove.in_line(him(), z.at - f * 1.1, yaw_, 2.2, w), "bites": func(z: Lies.One) -> void:
					had[0] = true
					hurt_him(z.much, z.id, z.school)
					Mobs.throw_him(him().at - f, z.shove, 0.35)})
			o.fx = Fx.play("%s_%s_wave" % [id, v.o.id], {"at": p, "yaw": yaw_, "wide": w, "r": w * 0.5, "t": R * 2.0 / speed, "school": v.school(), "level": level}))
	return s + secs + R * 2.0 / speed

## From somewhere outside he comes over the arena along a line and is gone again: a dive (low) or a flight (high). s: when it is first seen on the ground.
func swoops(v: MobMove, s: float, c: Vector3, yaw_: float, wide: float, before: float, high: float, secs := 0.7, much := -1.0, then := Callable()) -> void:
	var l: float = float(lair.r) * 2.0 + 8.0
	var f := Vector3(sin(yaw_), 0, cos(yaw_))
	var from := c - f * l * 0.5
	from.y = c.y
	v.after(s, func() -> void: v.mark("line", {"at": from, "yaw": yaw_, "long": l, "wide": wide, "t": before}))
	v.after(s + before - 0.25, func() -> void:
		var t0 := v.t
		var did := [false]
		Mobs.heard("%s_%s" % [id, v.o.id], c, 1.4, 1.0, v.school())
		v.fx("", {"unit": self, "at": c, "yaw": yaw_, "long": l, "wide": wide, "from": from, "to": from + f * l, "t": secs})
		v.each = func(_dt: float) -> void:
			var u := (v.t - t0) / (secs + 0.35)
			var p := from.lerp(from + f * l, clampf(u, 0.0, 1.0))
			at = Vector3(p.x, World.floor_at(p.x, p.z, c.y + 1.0), p.z)
			yaw = yaw_
			face = yaw_
			air = lerpf(high, 11.0, minf(1.0, absf(u - 0.5) * 2.0))
			if not did[0] and v.t >= t0 + 0.25:
				did[0] = true
				v.hit_line(from, yaw_, l, wide, much)
				if then.is_valid(): then.call())

# ---------------------------------------------------------------- how he thinks

func tick(dt: float) -> void:
	super.tick(dt)
	for q: Array in links.duplicate():
		if dead or not is_instance_valid(q[0]) or q[0].dead or not q[0] in Mobs.list:
			q[1].stop()
			links.erase(q)
		else: MobMove.reach(q[1], q[0].chest(), chest())
	if _edge: _edge.tick(dt, him().at)
	if dead or not began or not st in ["fight", "move"]: return
	fight_t += dt
	# he lets go when his guest has left or fallen
	var h := him()
	var off := Vector2(h.at.x - lair.at.x, h.at.z - lair.at.z).length() - float(lair.r)
	if off > LETS_GO and away_t <= 0.0 and not h.dead and fight_t - _said_t > 5.0:
		_said_t = fight_t
		Ui.say("%s will not leave the lair" % name.get_slice(",", 0))
	away_t = away_t + dt if off > LETS_GO or h.dead or Mobs.in_hub() else 0.0
	under_t = under_t + dt if he_dives() else maxf(0.0, under_t - dt)
	if h.dead and away_t > 1.5 or away_t > GRACE or off > 55.0 or under_t > UNDER: gives_up()
	else: while_fighting(dt)

func thinks(dt: float) -> void:
	var h := him()
	match st:
		"calm":
			face = home_yaw
			fig.waits = "" if began else "enter"
			waiting()
			turn = 2.0
			if quiet or not Mobs.fair() or h.dead: return
			if Vector2(h.at.x - lair.at.x, h.at.z - lair.at.z).length() < float(lair.r) * NOTICES and absf(h.at.y - at.y) < 9.0: _enters()
		"warn":
			face = yaw_to(h.at)
			if t > enters():
				set_st("fight")
				pause = 0.6
				swing_t = 0.5
		"home":
			if turns_back: _walks_home(dt)
			else: Minds._goes_home(self, dt)
			if st == "calm": face = home_yaw
		_: _fight(dt, h)

func enters() -> float: return clampf(fig.long("enter"), 1.6, 4.0) if fig.has("enter") else ENTERS
func _enters() -> void:
	if began or turns_back: return
	began = true
	if _edge: _edge.queue_free()
	_edge = LairEdge.lay(lair.at, float(lair.r) + LETS_GO)
	_said_t = -99.0
	in_fight = true
	target = him()
	set_st("warn")
	fight_t = 0.0
	away_t = 0.0
	under_t = 0.0
	angry = 0
	fig.waits = ""
	fig.one("enter" if fig.has("enter") else "cast", enters())
	Fx.play("boss_enter", {"at": at, "r": r * 2.0, "school": K.school})
	Snd.at("%s_call" % id, at, 1.6)
	Bus.it.boss_began.emit(self)
	say(str(K.get("line", "")))

func struck(src: Unit, amount: float, how: Dictionary) -> void:
	if turns_back: return
	super.struck(src, amount, how)
	if not dead and not began and not turns_back and st in ["calm", "home", "fight"]: _enters()

func _fight(dt: float, h: Unit) -> void:
	if act + 1 < acts.size() and share() <= float(acts[act + 1].at) + 0.001 and not he_dives():
		_next_act()
		return
	if fight_t > angry_t + angry * 20.0:
		angry += 1
		dmg *= 1.35
		Combat.lay(self, {"id": "enrage", "name": "Enraged", "icon": "enrage", "of": 0.0, "stacks": 1, "most": 20, "bad": false, "text": "It has lost all patience. End this quickly."})
		if _rage == null: _rage = Fx.play("enrage", {"unit": self, "r": r})
		Snd.at("%s_rage" % id, at, 1.6, 0.9)
	turn = K.turns
	face = yaw_to(h.at)
	pause -= dt * (quick - 1.0)
	if he_dives(): Minds.above(self, h, dt)      # he waits, and keeps what he has lost
	elif _next_move(h): return
	elif K.way == "caster": Minds._from_afar(self, h, dt)
	else: Minds._close(self, h, dt)
	lost = 0.0
	var o := Vector2(at.x - lair.at.x, at.z - lair.at.z)
	if o.length() > float(lair.r) + STAYS and go.dot(o) > 0.0: go -= o.normalized() * go.dot(o.normalized())

## The next move: the one that has waited longest among those that are ready; never the same twice while another could.
func _next_move(h: Unit) -> bool:
	if pause > 0.0 or not blow.is_empty(): return false
	var L := specials.filter(func(s: Dictionary) -> bool: return cd[s.id] <= 0.0 and int(s.get("act", 0)) <= act and act <= int(s.get("until", 9)))
	L.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return cd[a.id] + (50.0 if a.id == last else 0.0) < cd[b.id] + (50.0 if b.id == last else 0.0))
	for s: Dictionary in L:
		if not may(str(s.id)) or not Minds.start(self, s, h): continue
		last = s.id
		cd[s.id] = float(s.every) / quick
		return true
	return false

func stop_move(broken: bool, opens := true) -> void:
	var was: bool = move != null and not str(move.o.id) in ["bolt", "stone"]
	super.stop_move(broken, opens)
	if was:
		pause = maxf(pause, between / quick)
		sealed(false)

func _next_act() -> void:
	stop_move(true)
	blow = {}
	act += 1
	quick = float(acts[act].get("quick", 1.0))
	dmg = dmg / hard * float(acts[act].get("dmg", 1.0))
	hard = float(acts[act].get("dmg", 1.0))
	say(str(acts[act].say) if acts[act].get("say") else "")
	Fx.play("boss_act", {"unit": self, "at": at, "r": r * 2.0, "school": K.school})
	Snd.at("%s_rage" % id, at, 1.8)
	fig.one("roar" if fig.has("roar") else "cast", 1.4)
	held = 1.2
	pause = 0.8
	Bus.it.boss_act.emit(self, act + 1)
	on_act(act)

func gives_up() -> void:
	fig.form = ""
	Minds.go_home(self)
	turns_back = not him().dead and d < 90.0 and not Mobs.in_hub()      # he is there to see it
	if turns_back:
		_heals = (hp_max - hp) / MENDS
		Ui.say("%s turns back, and mends" % name.get_slice(",", 0))
	else: Bus.it.boss_ended.emit(self, false)
	_tidy(false)
	began = false
	act = 0
	quick = 1.0
	hard = 1.0
	dmg = base_dmg
	auras.clear()
	if turns_back: sealed(true)
	_anew()
	arena()

func _walks_home(dt: float) -> void:
	turn = 6.0
	hp = minf(hp_max, hp + _heals * dt)
	var far_ := flat(home)
	if far_ > 1.6 and t < 12.0:
		var v := clampf(far_ / maxf(0.6, MENDS - t), float(K.walk), float(K.run) * 1.5)
		if t < 0.1 or far_ < _got - 0.5:
			_got = far_
			_got_t = t
		if t - _got_t < 1.0: goto(home, v, dt)
		else:      # a tree or a stone holds him up: straight through it
			go = Vector2.ZERO
			var q := at.move_toward(Vector3(home.x, at.y, home.z), v * dt)
			face = yaw_to(home)
			at = Vector3(q.x, World.floor_at(q.x, q.z, at.y + 1.5), q.z)
			_got = -1.0      # and he stays at it
	elif far_ > 1.6: at = home
	if t >= MENDS and far_ <= 1.6: _is_home()

func _is_home() -> void:
	turns_back = false
	hp = hp_max
	sealed(false)
	set_st("calm")
	Bus.it.boss_ended.emit(self, false)

func stands_far() -> void:
	super.stands_far()
	if turns_back and st != "home": _is_home()

func _tidy(won: bool) -> void:
	hides(false)
	if _edge: _edge.ends()
	if _rage:
		_rage.stop()
		_rage = null
	Lies.end_of(self)
	for q in helpers.duplicate():
		if not is_instance_valid(q) or not q in Mobs.list: continue
		if won and not q.dead: q.fall(null)
		elif not won: Mobs.remove(q)
	helpers.clear()
	on_end(won)
	for n in things.duplicate(): breaks_thing(n)
	things.clear()

func fall(by: Unit) -> void:
	if st == "dead": return
	super.fall(by)
	say(str(K.get("end", "")))
	Bus.it.boss_ended.emit(self, true)
	Camps.boss_fell(id)
	_tidy(true)
	K.lies = 20.0

func free_all() -> void:
	for q: Array in links: q[1].stop()
	links.clear()
	for n in things.duplicate(): breaks_thing(n)
	things.clear()
	for q in helpers.duplicate(): if is_instance_valid(q) and q in Mobs.list: Mobs.remove(q)
	helpers.clear()
	if _rage: _rage.stop()
	if _edge: _edge.queue_free()
	_edge = null
	super.free_all()
