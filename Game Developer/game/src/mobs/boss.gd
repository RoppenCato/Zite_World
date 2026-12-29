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
##   surge(yaw, gap, wide, speed)               a wave over the whole arena with one gap
##   helper(id, at, level, more)  thing(node)  say(words)  middle()  on_floor(angle, metres)  leave(at, r, secs, id, more)

const NOTICES := 0.85        ## he sees one who comes so far into his lair (a part of its radius)
const LETS_GO := 20.0        ## so far beyond his lair he does not follow
const ENTERS := 2.4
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
var helpers: Array[Mob] = []
var things: Array[Node3D] = []
var walls: Array = []
var last := ""
var between := 2.2           ## seconds of plain blows between two moves
var began := false
var base_dmg := 1.0
var only: Array = []         ## the ids of the moves of this act; empty: all
var _rage: Fx.Handle

## In place of _init: which script it is depends on the id.
func come(id_: String, at_: Vector3, level_: int, lair_: Dictionary) -> void:
	super._init(id_, at_, level_ if level_ > 0 else int(Mobs.kind(id_).get("level", 1)), "boss")
	K.firm = true
	scale_back()
	lair = lair_
	acts = K.get("acts", acts)
	base_dmg = dmg
	yaw = lair.yaw
	face = yaw
	home_yaw = yaw
	roam = 0.0
	between = float(K.get("between", 2.2))
	for s: Dictionary in specials: cd[s.id] = float(s.get("first", 4.0))
	setup()

func scale_back() -> void:      # a boss is as large as he was made
	r = K.r
	tall = K.tall
	K.scale = 1.0

# ---------------------------------------------------------------- for the scripts

func setup() -> void: pass                        ## he stands; before his figure is made
func arena() -> void: pass                        ## what stands in his lair: stones, crystals
func on_act(_n: int) -> void: pass                ## 1: the second act begins
func on_end(_won: bool) -> void: pass
func while_fighting(_dt: float) -> void: pass

func middle() -> Vector3: return lair.at
func on_floor(a: float, m: float, from: Vector3 = lair.at) -> Vector3: return MobMove.ground(from + Vector3(sin(a), 0, cos(a)) * m)
func say(words: String) -> void: if words != "" and d < 80.0: Mobs.says(self, words)
func alive(l: Array[Mob]) -> Array[Mob]: return l.filter(func(q: Mob) -> bool: return not q.dead)

## One of his own: it falls with him, gives nothing, and has no camp. more: any fields of its row in data/minds.json, and "hp": a share of his own health.
func helper(id_: String, at_: Vector3, level_ := 0, more := {}) -> Mob:
	var m := Mob.new(id_, at_, level_ if level_ > 0 else level, "")
	for k: String in more: if k != "hp": m.K[k] = more[k]
	if more.has("scale"):
		m.r *= more.scale
		m.tall *= more.scale
	if more.has("specials"): m.specials = more.specials
	if more.has("name"): m.name = more.name
	if more.has("hp"):
		m.hp_max = maxf(1.0, hp_max * float(more.hp))
		m.hp = m.hp_max
	if more.has("dmg"): m.dmg = dmg * float(more.dmg)
	m.owner_ = self
	m.home = m.at
	m.K.lies = 1.5
	if m.K.post: m.passive = true
	Mobs.add(m)
	helpers.append(m)
	Fx.play("mob_spawn", {"at": m.at, "r": m.r, "school": K.school})
	return m

## A thing of the arena (its figure), and what of it is solid.
func thing(n: Node3D, solid: Variant = null) -> Node3D:
	Mobs.it.add_child(n)
	things.append(n)
	if solid: walls.append([n, solid])
	return n
func breaks_thing(n: Node3D) -> void:
	for w: Array in walls.duplicate():
		if w[0] == n:
			World.gone(w[1])
			walls.erase(w)
	things.erase(n)
	n.queue_free()

func lanes(v: MobMove, at_: Vector3, yaw_: float, n: int, wide: float, free: Array, told_: float, much := -1.0, long := 0.0, fx_more := "") -> void:
	var l: float = long if long > 0.0 else float(lair.r) * 2.0 + 8.0
	var side := Vector3(cos(yaw_), 0, -sin(yaw_))
	var s := v.t
	for i in n:
		if i in free: continue
		var p := at_ + side * (i - (n - 1) * 0.5) * wide - Vector3(sin(yaw_), 0, cos(yaw_)) * l * 0.5
		p.y = World.height(at_.x, at_.z)
		v.mark("line", {"at": p, "yaw": yaw_, "long": l, "wide": wide * 0.94, "t": told_})
		v.after(s + told_, func() -> void:
			v.fx(fx_more, {"at": p, "yaw": yaw_, "long": l, "wide": wide, "from": p, "to": p + Vector3(sin(yaw_), 0, cos(yaw_)) * l})
			v.hit_line(p, yaw_, l, wide * 0.94, much))

func rings(v: MobMove, list: Array, told_: float, gap: float, much := -1.0, at_: Variant = null) -> float:
	var s := v.t
	for i in list.size():
		var r0: float = list[i][0]
		var r1: float = list[i][1]
		v.after(s + i * gap, func() -> void:
			var c: Vector3 = at_ if at_ is Vector3 else at
			if r0 <= 0.1: v.mark("circle", {"at": c, "r": r1, "t": told_})
			else: v.mark("ring", {"at": c, "r0": r0, "r": r1, "t": told_})
			v.after(s + i * gap + told_, func() -> void:
				v.fx("", {"at": c, "r0": r0, "r": r1})
				Snd.at("%s_%s" % [id, v.o.id], c, 1.2)
				v.hit_ring(c, r0, r1, much)))
	return s + (list.size() - 1) * gap + told_

func rain(v: MobMove, n: int, r_: float, told_: float, gap: float, spread: float, much := -1.0, more := {}) -> float:
	var s := v.t
	for i in n:
		v.after(s + i * gap, func() -> void:
			var p := him().at
			if i % 3 != 0 and spread > 0.0: p += Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)) * spread
			p = MobMove.ground(p)
			v.mark("circle", {"at": p, "r": r_, "t": told_})
			if more.get("flies", true): v.fx("_fly", {"from": spot("hand_r") if more.get("throws", false) else p + Vector3(3, 16, 2), "to": p, "t": told_, "arc": 4.0})
			v.after(s + i * gap + told_, func() -> void:
				v.fx("", {"at": p, "r": r_})
				Snd.at("%s_%s" % [id, v.o.id], p)
				v.hit_circle(p, r_, much)
				if more.has("lie"): leave(p, r_, more.lie.for, v.o.id, more.lie)))
	return s + (n - 1) * gap + told_

## Something that stays on the ground. more: any field of Lies.One.
func leave(p: Vector3, r_: float, secs: float, id_: String, more := {}) -> Lies.One:
	return Lies.put({"at": p, "r": r_, "for": secs, "src": self, "id": id_, "school": K.school, "much": 0.4, "every": 0.7}.merged(more, true))

## n beams from him outward that turn like a wheel. turns: radians a second.
func spokes(v: MobMove, n: int, secs: float, turns: float, wide := 1.6, long := 0.0, much := -1.0, told_ := 1.4) -> void:
	var l: float = long if long > 0.0 else float(lair.r) + 4.0
	var a0 := yaw_to(him().at) + PI / n      # he stands between two of them as they come
	var s := v.t
	var rays: Array = []
	for i in n: v.mark("line", {"at": at, "yaw": a0 + TAU * i / n, "long": l, "wide": wide, "t": told_})
	var bites := [0.0]
	v.after(s + told_, func() -> void:
		for i in n: rays.append(v.light("_beam", {"from": chest(), "to": on_floor(a0 + TAU * i / n, l, at) + Vector3(0, 1, 0), "t": secs, "unit": null}))
		v.each = func(dt: float) -> void:
			var a := a0 + turns * (v.t - s - told_)
			bites[0] -= dt
			face = yaw
			for i in n:
				var b := a + TAU * i / n
				MobMove.reach(rays[i], chest(), on_floor(b, l, at) + Vector3(0, 1, 0))
				if bites[0] <= 0.0 and MobMove.in_line(him(), at, b, l, wide):
					bites[0] = 0.8
					v.hit(much))
	v.after(s + told_ + secs, func() -> void:
		v.each = Callable()
		for q: Fx.Handle in rays: q.stop())

## A wall of it from one side of the arena to the other, as broad as the arena, with one gap that can be seen before.
func surge(v: MobMove, yaw_: float, gap: float, gap_wide: float, speed: float, told_: float, much := -1.0, push := 6.0) -> float:
	var R: float = float(lair.r) + 3.0
	var f := Vector3(sin(yaw_), 0, cos(yaw_))
	var side := Vector3(cos(yaw_), 0, -sin(yaw_))
	var from := middle() - f * R
	var s := v.t
	for q: Array in [[-R, gap - gap_wide * 0.5], [gap + gap_wide * 0.5, R]]:
		var w: float = q[1] - q[0]
		if w > 0.5: v.mark("line", {"at": from + side * (q[0] + q[1]) * 0.5, "yaw": yaw_, "long": R * 2.0, "wide": w, "t": told_})
	v.after(s + told_, func() -> void:
		var i_was := [false]
		Snd.at("%s_%s" % [id, v.o.id], him().at, 1.3)
		for q: Array in [[-R, gap - gap_wide * 0.5], [gap + gap_wide * 0.5, R]]:
			var w: float = q[1] - q[0]
			if w <= 0.5: continue
			Lies.put({"at": from + side * (q[0] + q[1]) * 0.5, "r": w * 0.5, "for": R * 2.0 / speed, "way": Vector2(f.x, f.z) * speed, "every": 9.0, "src": self, "id": v.o.id, "school": v.school(), "much": much if much >= 0.0 else v.much(), "shove": push, "fx": "",
				"test": func(o: Lies.One) -> bool: return not i_was[0] and MobMove.in_line(him(), o.at - f * 1.1, yaw_, 2.2, w), "bites": func(o: Lies.One) -> void:
					i_was[0] = true
					v.hit(o.much)
					Mobs.throw_him(him().at - f, o.shove, 0.35)}).fx = Fx.play("%s_%s_wave" % [id, v.o.id], {"at": from + side * (q[0] + q[1]) * 0.5, "yaw": yaw_, "wide": w, "r": w * 0.5, "t": R * 2.0 / speed, "school": v.school(), "level": level}))
	return s + told_ + R * 2.0 / speed

## He is gone from the arena for a while (up into the air, into the ground).
func hides(on: bool, how := "_out") -> void:
	if on != out: Fx.play("%s%s" % [id, how if on else "_in"], {"at": at, "r": r * 1.4, "school": K.school})
	out = on

# ---------------------------------------------------------------- how he thinks

func thinks(dt: float) -> void:
	var h := him()
	match st:
		"calm":
			face = home_yaw
			turn = 2.0
			if quiet or not Mobs.fair() or h.dead: return
			if Vector2(h.at.x - lair.at.x, h.at.z - lair.at.z).length() < float(lair.r) * NOTICES and absf(h.at.y - at.y) < 9.0: _enters()
		"warn":
			face = yaw_to(h.at)
			if t > ENTERS:
				set_st("fight")
				pause = 0.6
				swing_t = 0.5
		"home":
			Minds._goes_home(self, dt)
			if st == "calm": face = home_yaw
		_:
			_fight(dt, h)

func _enters() -> void:
	if began: return
	began = true
	in_fight = true
	target = him()
	set_st("warn")
	fight_t = 0.0
	angry = 0
	fig.one("enter" if fig.has("enter") else "cast", ENTERS)
	Fx.play("boss_enter", {"at": at, "r": r * 2.0, "school": K.school})
	Snd.at("%s_call" % id, at, 1.6)
	Bus.it.boss_began.emit(self)
	say(str(K.get("line", "")))

func struck(src: Unit, amount: float, how: Dictionary) -> void:
	super.struck(src, amount, how)
	if not dead and not began and st in ["calm", "home"]: _enters()

func _fight(dt: float, h: Unit) -> void:
	fight_t += dt
	# he lets go when his guest has left or fallen
	var off := Vector2(h.at.x - lair.at.x, h.at.z - lair.at.z).length() - float(lair.r)
	away_t = away_t + dt if off > LETS_GO or h.dead or Mobs.in_hub() else 0.0
	if h.dead and away_t > 1.5 or away_t > 4.0 or off > 55.0:
		gives_up()
		return
	if act + 1 < acts.size() and share() <= float(acts[act + 1].at) + 0.001:
		_next_act()
		return
	if fight_t > angry_t + angry * 20.0:
		angry += 1
		dmg *= 1.35
		Combat.lay(self, {"id": "enrage", "name": "Enraged", "icon": "enrage", "of": 0.0, "stacks": 1, "most": 20, "bad": false, "text": "It has lost all patience. End this quickly."})
		if _rage == null: _rage = Fx.play("enrage", {"unit": self, "r": r})
		Snd.at("%s_call" % id, at, 1.6, 0.8)
	while_fighting(dt)
	if dead or st != "fight": return
	turn = K.turns
	face = yaw_to(h.at)
	pause -= dt * (quick - 1.0)
	if _next_move(h): return
	if K.way == "caster": Minds._from_afar(self, h, dt)
	else: Minds._close(self, h, dt)
	lost = 0.0

## The next move: the one that has waited longest among those that are ready; never the same twice while another could.
func _next_move(h: Unit) -> bool:
	if pause > 0.0 or not blow.is_empty(): return false
	var L := specials.filter(func(s: Dictionary) -> bool: return cd[s.id] <= 0.0 and (only.is_empty() or s.id in only) and int(s.get("act", 0)) <= act)
	L.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return cd[a.id] + (50.0 if a.id == last else 0.0) < cd[b.id] + (50.0 if b.id == last else 0.0))
	for s: Dictionary in L:
		if not may(str(s.id)) or not Minds.start(self, s, h): continue
		last = s.id
		cd[s.id] = float(s.every) / quick
		return true
	return false

func may(_move: String) -> bool: return true

func stop_move(broken: bool) -> void:
	var was := move != null
	super.stop_move(broken)
	if was: pause = maxf(pause, between / quick)

func _next_act() -> void:
	stop_move(true)
	blow = {}
	act += 1
	quick = float(acts[act].get("quick", 1.0))
	dmg = dmg / hard * float(acts[act].get("dmg", 1.0))
	hard = float(acts[act].get("dmg", 1.0))
	say(str(acts[act].get("say", "")))
	Fx.play("boss_act", {"unit": self, "at": at, "r": r * 2.0, "school": K.school})
	Snd.at("%s_call" % id, at, 1.8, 0.9)
	fig.one("roar" if fig.has("roar") else "cast", 1.4)
	held = 1.2
	pause = 0.8
	Bus.it.boss_act.emit(self, act + 1)
	on_act(act)

func gives_up() -> void:
	Minds.go_home(self)
	Bus.it.boss_ended.emit(self, false)
	_tidy(false)
	began = false
	act = 0
	quick = 1.0
	hard = 1.0
	dmg = base_dmg
	auras.clear()
	for s: Dictionary in specials: cd[s.id] = float(s.get("first", 4.0))
	arena()

func _tidy(won: bool) -> void:
	hides(false)
	if _rage:
		_rage.stop()
		_rage = null
	Lies.end_of(self)
	for q in helpers:
		if not is_instance_valid(q) or not q in Mobs.list: continue
		if won and not q.dead: Combat.fell(q, null)
		elif not won: Mobs.remove(q)
	helpers.clear()
	on_end(won)
	for n in things.duplicate(): if is_instance_valid(n): breaks_thing(n)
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
	for n in things.duplicate(): if is_instance_valid(n): breaks_thing(n)
	things.clear()
	for q in helpers: if is_instance_valid(q) and q in Mobs.list: Mobs.remove(q)
	helpers.clear()
	if _rage: _rage.stop()
	super.free_all()
