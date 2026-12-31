class_name Combat
extends RefCounted
## The fight: whom he has as target, every blow, every burn, who falls. His own keys, casts, swing and waits are in combat/does.gd, what each ability does in combat/warrior.gd and magician.gd,
## trinkets and burning blades in combat/extras.gd, what flies or lives a while in combat/called.gd, how a blow is felt in combat/feel.gd. Owner: Neil.
## What it costs and how hard it hits is asked of Rules and Sheet (Norm); how it looks is asked of Fx (Stan). The whole of it told for the others: docs/state/combat.md.
## What others may call is written here first, and stays.

static var hero: Unit                                        ## the hero as a Unit (its `node` is Hero.it); at, yaw, dead, r are right in every frame
static var target: Unit                                      ## whom he has chosen, or null
static var others: Array[Unit] = []                          ## who fights and is not in Mobs.list: practice dummies, called ghosts
static var dice := RandomNumberGenerator.new()                ## every roll of the fight; a test sets its seed
static var clock := 0.0                                      ## seconds of the fight's own time (it stands while a board pauses the game)

const AWAY := 5.5                 ## seconds without a blow, and the fight is over
const G := 17.6

static var _fight := 9.0          ## since the last blow given or taken
static var _fighting := false
static var _tabbed: Array[Unit] = []
static var _tab_t := 0.0
static var _later: Array[Dictionary] = []

static func start(_main: Node3D) -> void:
	hero = Self.new()
	target = null
	others = []
	clock = 0.0
	_fight = 9.0
	_fighting = false
	_tabbed = []
	_later = []
	_left = []
	Feel.start(_main)
	Heard.start()
	Brews.start(_main)
	Dive.start(_main)
	Does.start()
	Called.start(_main)
	Extras.start()
	for q: Array in [[Bus.it.made, _made], [Bus.it.lost, _lost], [Bus.it.stats_changed, _stats], [Bus.it.level_up, _level]]:
		if not (q[0] as Signal).is_connected(q[1]): (q[0] as Signal).connect(q[1])
	_made()

## Once a frame, before the hero moves.
static func tick(dt: float) -> void:
	clock += dt
	(hero as Self).stand()
	if _left and _left[0] >= 1e9:      # a new hero, or one who had fallen: whole
		_left = []
		_made()
	elif _left:
		hero.hp = clampf(_left[0], 1.0, hero.hp_max)
		hero.power = clampf(_left[1], 0.0, hero.power_max)
		_left = []
	_due()
	Brews.tick(dt)
	Dive.tick(dt)
	for u in everybody(): _auras(u, dt)
	if target and (target.dead or target.far(hero) > 60.0): _lose(target)
	Does.tick(dt)
	Called.tick(dt)
	Extras.tick(dt)
	for u in others.duplicate(): if u.has_method("tick"): u.call("tick", dt)
	_mend(dt)

## Another land, another save: the fight that was is over, and nothing of it flies on.
static func let_go() -> void:
	var left := _later
	_later = []
	for q in left: if q.key == "light": q.do.call()      # a light that waits for its end gets it now
	Called.clear()
	aim_at(null)
	Does.let_go()
	Heard.quiet()
	for a in hero.auras.duplicate(): lift(hero, a.id)
	for u: Unit in others.duplicate():
		bare(u)
		if u.has_method("gone"): u.call("gone")
	Extras.let_go()
	others = []
	hero.in_fight = false
	if _fighting: Bus.it.fight_ended.emit()
	_fighting = false
	_fight = 9.0

# ---------------------------------------------------------------- the hero's side

## The same by his own hand, a key or a click, and heard (Melvin, SD). null: he lets go of him.
static func choose(u: Unit) -> void:
	if u != target: Snd.play("target_off" if u == null else "target_on" if u.foe else "target_folk")
	aim_at(u)

static func aim_at(u: Unit) -> void:
	if u == target: return
	target = u
	hero.target = u
	if u == null: Does.attacking = false
	Bus.it.target_changed.emit(u)

## Tab: the next enemy before him, the nearest first; when all have been chosen, from the first again.
static func next_target() -> void:
	if clock - _tab_t > 5.0: _tabbed.clear()
	_tab_t = clock
	var l := before(45.0, 1.05)
	if l.is_empty(): return
	var free := l.filter(func(u: Unit) -> bool: return not u in _tabbed and u != target)
	if free.is_empty():
		_tabbed.clear()
		free = l.filter(func(u: Unit) -> bool: return u != target)
		if free.is_empty(): free = l
	_tabbed.append(free[0])
	choose(free[0])

## The nearest enemy, wherever it stands.
static func nearest(r := 30.0) -> Unit:
	var best: Unit = null
	for u in near(hero.at, r): if best == null or u.far(hero) < best.far(hero): best = u
	return best

## Enemies within r that lie the way the player looks (arc to each side), the nearest first.
static func before(r: float, arc := 1.05) -> Array[Unit]:
	var way: float = Main.it.view.yaw if Main.it.view else hero.yaw
	var l := near(hero.at, r)
	l.assign(l.filter(func(u: Unit) -> bool: return absf(angle_difference(way, atan2(u.at.x - hero.at.x, u.at.z - hero.at.z))) < arc))
	l.sort_custom(func(a: Unit, b: Unit) -> bool: return a.far(hero) < b.far(hero))
	return l

static func attack(on := true) -> void: Does.attack(on)      ## his auto-attack: at whom he has chosen, else at the nearest within 12 m; or no more
static func use(id: String, where: Variant = null) -> bool: return Does.use(id, where)      ## an ability, "item:<trinket id>", "potion:<id>", "mount:<id>", "home". Refuses with Bus.refused
## How a thing on the bar stands: {"left", "of" (seconds of its wait), "can": bool, "why": "", "near": bool (in reach), "charges": 0, "glow": bool (it is his moment), "on": bool (his attack: it goes on)}
static func ready(id: String) -> Dictionary: return Does.ready(id)
static func cast_free(id: String, secs: float, done: Callable, o := {}) -> bool: return Does.cast_free(id, secs, done, o)      ## a cast that is no ability: the charm, a mount, a chest. o: name, icon, school, "blows": false (a blow does not break it)
static func swing() -> Dictionary: return Does.swing_now()   ## his swing timer: {"t", "of", "on"}. For tests: nothing on the glass shows it (Robin, 2026-12-31)
static func charges() -> int: return Does.charges            ## Static Charges (magician)
static func aiming() -> String: return Does.aims.get("id", "")      ## the ability whose place he is choosing with the mouse, or ""
## He stands again, whole, at a place (Dale's waystone). Tells Bus.rose.
static func rise(where: Vector3) -> void:
	for a in hero.auras.duplicate(): if a.get("bad"): lift(hero, a.id)
	hero.dead = false
	hero.hp = hero.hp_max
	hero.power = hero.power_max if hero.power_kind == "mana" else 0.0
	_fight = 9.0
	Hero.it.rise(where)
	Bus.it.rose.emit()

# ---------------------------------------------------------------- everybody's

static func everybody() -> Array[Unit]:
	var l: Array[Unit] = [hero]
	l.append_array(Mobs.list)
	l.append_array(others)
	return l

## Those within r of a place, edge to edge: enemies of the hero, or his own (foes = false: he and his ghosts).
static func near(at: Vector3, r: float, foes := true) -> Array[Unit]:
	var l: Array[Unit] = []
	for u in everybody():
		if u.dead or u.foe != foes or u.is_("gone"): continue
		if Vector2(u.at.x - at.x, u.at.z - at.z).length() - u.r <= r and absf(u.at.y - at.y) < 7.0 + u.tall: l.append(u)
	return l

## A blow of `amount` before armour, from anybody to anybody; gives what went through. how: as in Bus.hit; besides: "sure": it cannot miss, "bleed": armour does nothing, "spell": no shield stops it, "still": nothing is felt of it (a burn).
## What a crit is worth is already in amount when how.crit is set.
static func harm(src: Unit, dst: Unit, amount: float, how := {}) -> float:
	if dst == null or dst.dead or dst.hp <= 0.0: return 0.0
	if not how.get("dot") and _dived(src, dst): return 0.0
	how = {"raw": amount, "id": "swing", "school": "physical", "crit": false, "dot": false, "blocked": 0.0, "absorbed": 0.0, "miss": false}.merged(how, true)
	var his := src == hero or src != null and not src.foe
	_began(src, dst)
	if not how.dot and _evaded(src, dst):
		how.miss = true
		Bus.it.hit.emit(src, dst, 0.0, how)
		return 0.0
	if dst.is_("sealed"):      # in the crystal nothing reaches him
		Bus.it.hit.emit(src, dst, 0.0, how.merged({"absorbed": amount}, true))
		return 0.0
	if not how.dot and not how.get("sure") and src and dice.randf() < missing(src, dst):
		how.miss = true
		Bus.it.hit.emit(src, dst, 0.0, how)
		return 0.0
	var n := amount
	if src: n *= (1.0 + src.sum("more")) * (1.0 - minf(0.8, src.sum("weak")))
	if his: n = Extras.weigh(src, dst, n, how)
	if dst == hero and not how.dot: how.near = near(hero.at, 5.0).size()
	var A := Rules.against(n, how, src, dst, dice)
	n = A.amount
	how.blocked = A.blocked
	n *= (1.0 - minf(1.0, dst.sum("less"))) * (1.0 - float(dst.resist.get(how.school, 0.0)))
	if dst != hero: n *= 1.0 - minf(1.0, dst.sum("guard"))
	if dst == hero: n = Extras.taken(src, n, how)
	if dst.shield > 0.0 and n > 0.0:
		var took := minf(dst.shield, n)
		n -= took
		how.absorbed += took
		_wear_shield(dst, took)
	n = maxf(0.0, roundf(n)) if n >= 1.0 or n <= 0.0 else 1.0
	if dst == hero and n >= dst.hp and Extras.saved(src, n): n = maxf(0.0, dst.hp - 1.0)
	var died := n >= dst.hp and not dst.is_("undying")
	n = minf(n, dst.hp if died else dst.hp - 1.0) if n >= dst.hp else n
	dst.hp -= n
	Bus.it.hit.emit(src, dst, n, how)
	if dst == hero: Does.struck(src, n, how)
	if src == hero: Extras.gave(dst, n, how, died)
	if not how.dot and not how.get("still"): Feel.hit(src, dst, n, how, died)
	if died: fell(dst, src, how)
	return n

static func heal(src: Unit, dst: Unit, amount: float, how := {}) -> void:
	if dst == null or dst.dead or amount <= 0.0: return
	amount *= 1.0 - minf(1.0, dst.sum("unhealed"))
	var n := minf(roundf(amount), dst.hp_max - dst.hp)
	dst.hp += n
	if n > 0.0: Bus.it.healed.emit(src, dst, n, {"id": "", "school": "holy", "dot": false}.merged(how, true))

## Under water nobody strikes him (Roland, GD): a blow at who has dived goes for nothing and nothing is told of it. What burns or bleeds already goes on.
static func _dived(src: Unit, dst: Unit) -> bool: return dst == hero and src != null and src.foe and Hero.it != null and Hero.it.under

## In the first moment of a dodge a foe's blow goes by, and it is told as a miss; no spell of his holds him, and nothing throws him.
static func _evaded(src: Unit, dst: Unit) -> bool: return dst == hero and src != null and src.foe and Hero.it != null and Hero.it.evades()

## An aura: {"id", "of": seconds (0: until lifted), "stacks", "most", "bad", "school", "src": Unit, "name", "icon", "text"} and what it does, any of (the first two lines are what Rules.numbers gives in "lays" and "own"):
##   "tick": every so many seconds, with "dot": harm each ("bleed": armour does nothing), "heal_pct": percent of its health each   "slow": 0.4   "root"   "stun"   "silence"   "frozen" (with root or stun)   "shield": harm it takes in his place
##   "guard": 0.5 takes so much less, 1.0 nothing   "takes": {"fire" or "bleed" or "all": 0.1} more   "armour": 0.1 of it gone, each stack   "throws": the blow goes back   "free": nothing slows or holds   "still": he stands   "stats", "mods": the hero's sheet reads them
##   "fear" (runs from src)   "frog" (may use nothing, hops)   "hot": health each tick, "power": rage or mana each   "more": 0.3 strikes harder, "weak": 0.2 weaker   "less": 0.5 takes less   "sealed": nothing touches it   "undying"   "gone": not there   "hidden": the glass does not show it
##   "on_tick": func(u, a), "on_end": func(u, how): how "over" "lifted" "broken" "fell"        A boss is not stunned, rooted, frightened or turned into a frog; what slows it does so by half.
static func lay(dst: Unit, aura: Dictionary) -> void:
	if dst == null or dst.dead or aura.get("bad") and (_dived(aura.get("src"), dst) or _evaded(aura.get("src"), dst)): return _dark(aura)
	var a := aura.duplicate()
	var R := Rules.ability(a.id)
	a.merge({"name": R.get("name", str(a.id).capitalize()), "icon": R.get("icon", a.id), "of": 0.0, "stacks": 1, "most": 1, "bad": false, "school": R.get("school", "physical"), "text": ""})
	if a.get("bad") and dst.boss():
		for k: String in ["stun", "root", "fear", "frog", "frozen"]: a.erase(k)
		if a.has("slow"): a.slow *= 0.5
	if a.get("bad") and dst == hero and Extras.shrugs(a): return _dark(a)
	if a.has("takes") and not a.takes is Dictionary: a.takes = {"all": float(a.takes)}
	a.left = float(a.of)
	a.t = float(a.get("tick", 0.0))
	for b in dst.auras:
		if b.id != a.id or b.get("src") != a.get("src"): continue
		a.stacks = mini(int(a.most), int(b.stacks) + int(a.stacks))
		a.t = b.t if a.has("tick") else 0.0
		if b.has("shield"): dst.shield = maxf(0.0, dst.shield - float(b.shield))
		if a.get("fx"): _dark(b)
		elif b.get("fx"): a.fx = b.fx
		dst.auras.erase(b)
		break
	if a.has("shield"): dst.shield += float(a.shield)
	dst.auras.append(a)
	if a.get("bad") and a.get("src"): _began(a.src, dst)
	if a.get("frog") and dst == target and dst != hero: Does.attacking = false      # a blow would wake it
	if (a.get("stun") or a.get("silence") or a.get("frog") or a.get("fear")) and dst.cast: break_cast(dst, 0.0)
	Bus.it.aura_on.emit(dst, a)

static func _dark(a: Dictionary) -> void: if a.get("fx") is Fx.Handle: a.fx.stop()

static func lift(dst: Unit, id: String) -> void:
	for a in dst.auras.duplicate(): if a.id == id: _off(dst, a, "lifted")

## Whoever casts loses the cast, and may cast nothing for so many seconds. False: there was nothing to break.
static func break_cast(dst: Unit, silence := 0.0) -> bool:
	var had: bool = not dst.cast.is_empty() and dst.cast.get("can_break", true)
	if had:
		var id := str(dst.cast.get("id", ""))
		if dst == hero: Does.broken("broken")
		else:
			dst.cast = {}
			Bus.it.cast_broken.emit(dst, id, "broken")
	if silence > 0.0 and (had or dst.dead == false): lay(dst, {"id": "silenced", "name": "Silenced", "icon": "silenced", "of": silence, "bad": true, "silence": true})
	return had

## Somebody is carried over the ground to a place in so many seconds, stopped by walls, thrown up at `up` metres a second on the way. A boss is not.
static func shove(dst: Unit, to: Vector3, secs: float, up := 0.0) -> void:
	if dst.dead or dst.boss() and dst != hero: return
	if dst == hero:
		if not Extras.stands() and not Hero.it.under and not Hero.it.evades(): Hero.it.carry(to, secs, up)
	else: dst.shoved(to, secs, up)

## Away from a place by so many metres; up: off its feet.
static func throw(dst: Unit, from: Vector3, metres: float, up := 0.0) -> void:
	var u := Vector3(dst.at.x - from.x, 0, dst.at.z - from.z)
	u = u.normalized() if u.length() > 0.05 else Vector3(sin(hero.yaw), 0, cos(hero.yaw))
	shove(dst, dst.at + u * metres, 2.0 * up / G if up > 0.0 else 0.16 + metres * 0.05, up)

## Nothing solid between two of them.
static func sees(a: Unit, b: Unit) -> bool:
	var from := a.at + Vector3(0, a.tall * 0.85, 0)
	return World.clear(from, b.chest()) > 0.96 or World.clear(from, b.head()) > 0.96

## Does it at that time of the fight's own clock. key: Combat.never(key) takes it back.
static func later(secs: float, what: Callable, key := "") -> void: _later.append({"t": clock + secs, "do": what, "key": key})
static func never(key: String) -> void: _later = _later.filter(func(q: Dictionary) -> bool: return q.key != key)

## A practice dummy, for the warriors' yard and for tests. mortal: it can fall.
static func dummy(at: Vector3, level := 1, o := {}) -> Unit:
	var d := PracticeDummy.new(at, level, o)
	others.append(d)
	return d

## The chance that a blow goes by: only somebody higher is missed.
static func missing(src: Unit, dst: Unit) -> float:
	if dst == hero or not dst.foe: return Extras.dodges()
	return clampf((dst.level - src.level - 2) * 0.05, 0.0, 0.4)

static func stats() -> Dictionary: return Sheet.stats()

## Somebody falls.
static func fell(u: Unit, by: Unit, how := {}) -> void:
	if u.dead: return
	if u == hero and Extras.rises_again(by): return
	if u.has_method("lives_on") and u.call("lives_on"): return
	u.hp = 0.0
	u.dead = true
	u.cast = {}
	for a in u.auras.duplicate(): _off(u, a, "fell")
	if target == u: _lose(u)
	if u == hero: Does.fell()
	Bus.it.felled.emit(u, by)
	if by == hero: Extras.felled(u, how)

# ---------------------------------------------------------------- inside

static func _due() -> void:
	if _later.is_empty(): return
	var now: Array[Dictionary] = []
	for q in _later: if q.t <= clock: now.append(q)
	if now.is_empty(): return
	_later = _later.filter(func(q: Dictionary) -> bool: return q.t > clock)
	now.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.t < b.t)
	for q in now: if (q.do as Callable).is_valid(): q.do.call()

static func _lose(u: Unit) -> void:
	if target != u: return
	target = null
	hero.target = null
	Bus.it.target_changed.emit(null)
	Does.lost(u)

static func _auras(u: Unit, dt: float) -> void:
	if u.auras.is_empty() or u.dead: return
	for a in u.auras.duplicate():
		if not a in u.auras: continue
		if a.has("tick"):
			var every := float(a.tick) / (1.0 + float(a.get("quick", 0.0)))
			a.t -= dt if a.of <= 0.0 else minf(dt, maxf(0.0, a.left))
			while a.t <= 0.0001 and not u.dead and a in u.auras:
				a.t += every
				_beat(u, a)
			if a.of > 0.0 and a.left <= dt and a.has("dot") and a.get("src") == hero and not u.dead and a in u.auras and a.t < every * 0.98: _bite(u, a, 1.0 - a.t / every)      # it ends between two bites: the last is a part of one
		if u.dead: return
		if a.of <= 0.0: continue
		a.left -= dt
		if a.left <= 0.0 and a in u.auras: _off(u, a, "over")

## What burns or bleeds bites; part: so much of a bite.
static func _bite(u: Unit, a: Dictionary, part := 1.0) -> void:
	var B: Dictionary = Rules.bite(a, dice, part) if a.get("src") == hero else {"amount": float(a.dot) * int(a.get("stacks", 1)) * part, "crit": false}
	harm(a.get("src"), u, B.amount, {"id": a.id, "school": a.school, "dot": true, "crit": B.crit, "bleed": a.get("bleed", false)})

static func _beat(u: Unit, a: Dictionary) -> void:
	var n := int(a.get("stacks", 1))
	if a.has("dot"): _bite(u, a)
	if a.has("heal_pct"): heal(a.get("src", u), u, u.hp_max * float(a.heal_pct) / 100.0, {"id": a.id, "dot": true, "school": a.school})
	if a.has("hot"): heal(a.get("src", u), u, float(a.hot) * n, {"id": a.id, "dot": true})
	if a.has("power"): gain(float(a.power) * n)
	if a.get("on_tick") is Callable: a.on_tick.call(u, a)

static func _off(u: Unit, a: Dictionary, how: String) -> void:
	if not a in u.auras: return
	u.auras.erase(a)
	if a.has("shield"): u.shield = maxf(0.0, u.shield - float(a.shield))
	_dark(a)
	Bus.it.aura_off.emit(u, a)
	if a.get("on_end") is Callable: a.on_end.call(u, how)

## Everything that lies on it goes, its lights too, and nobody is told: for one who is taken out of the world. Before its node is freed.
static func bare(u: Unit) -> void:
	for a in u.auras: _dark(a)
	u.auras.clear()

static func _wear_shield(u: Unit, n: float) -> void:
	u.shield = maxf(0.0, u.shield - n)
	for a in u.auras.duplicate():
		if not a.has("shield") or n <= 0.0: continue
		var k := minf(n, float(a.shield))
		a.shield -= k
		n -= k
		if a.shield <= 0.01:
			Heard.play("ward_break", u.chest())
			_off(u, a, "broken")

## Rage or mana for him. Gives how much it was.
static func gain(n: float) -> float:
	var was := hero.power
	hero.power = clampf(hero.power + n, 0.0, hero.power_max)
	return hero.power - was

static func _began(src: Unit, dst: Unit) -> void:
	if src != hero and dst != hero and (src == null or src.foe): return
	if dst.has_method("lives_on"): return      # a crystal is nobody to fight with
	_fight = 0.0
	if src: src.in_fight = true
	dst.in_fight = true
	hero.in_fight = true
	if _fighting: return
	_fighting = true
	Bus.it.fight_began.emit()

## Out of the fight he mends; mana comes back slowly in it too, faster the longer he has cast nothing; rage ebbs.
static func _mend(dt: float) -> void:
	_fight += dt
	if _fighting and _fight > AWAY and not Mobs.list.any(func(u: Unit) -> bool: return not u.dead and u.in_fight and u.target == hero and u.far(hero) < 40.0):
		_fighting = false
		hero.in_fight = false
		Bus.it.fight_ended.emit()
	if hero.dead or dt <= 0.0: return
	var S := stats()
	var G: Dictionary = S.regen
	hero.hp = minf(hero.hp_max, hero.hp + hero.hp_max * float(G.calm if not hero.in_fight and _fight > float(G.calm_after) else G.fight) * dt)
	if hero.power_kind == "mana": gain(hero.power_max * float(G.mana_calm if not hero.in_fight else G.mana_fight if Does.since_cast < 5.0 else (float(G.mana_fight) * 2.0)) * dt)
	elif hero.power_kind == "rage" and not hero.in_fight and _fight > float(Does.rage().ebb_after): gain(-float(Does.rage().ebb) * (1.0 - S.ebb / 100.0) * dt)

## Out of a save: so much health and power he has when all of him is there.
static func left_with(hp: float, power: float) -> void: _left = [hp, power]
static var _left := []

static func _stats() -> void: (hero as Self).refresh(false)
static func _level(_l: int) -> void:
	(hero as Self).refresh(true)
	later(0.45, func() -> void:      # he cheers, if nobody is at him and he stands
		var h := Hero.it
		if h.one.is_empty() and h.speed < 0.2 and h.ground and not h.swim and h.mount == null and h.fixed == null and not h.down and hero.cast.is_empty() and not Mobs.list.any(func(u: Unit) -> bool: return not u.dead and u.in_fight and u.target == hero): h.act("cheer", {"dur": h.fig.span("cheer"), "k": 14.0}))
static func _lost(_item: Dictionary, _n: int) -> void: Extras.used_up()
static func _made() -> void:
	Extras.used_up()
	(hero as Self).refresh(true)
	hero.power = hero.power_max if hero.power_kind == "mana" else 0.0

## The hero, as the fight knows him. Where his hands and the end of his weapon are is asked of his figure.
class Self extends Unit:
	func _init() -> void:
		id = "hero"
		foe = false
		r = 0.35
		tall = 1.8
	func refresh(whole: bool) -> void:
		name = Sheet.name
		level = Sheet.level
		var S := Sheet.stats()
		var was := hp_max
		hp_max = maxf(1.0, S.hp)
		armour = S.armour
		power_kind = "rage" if Sheet.cls == "warrior" else "mana"
		power_max = float(Does.rage().max) if power_kind == "rage" else maxf(1.0, S.mana)
		if whole and not dead:
			hp = hp_max
			if power_kind == "mana": power = power_max
		elif hp_max > was and not dead: hp += (hp_max - was) * share()
		hp = minf(hp, hp_max)
		power = minf(power, power_max)
	func stand() -> void:
		var h := Hero.it
		if h == null: return
		node = h
		at = h.at
		yaw = h.yaw
		tall = 1.8 * h.grown
	func spot(what: String) -> Vector3: return Hero.it.spot(what) if Hero.it else super(what)
