class_name RpgPowers
extends RefCounted
## The skills at work: what each kind of skills.json does to real foes, with its movement, its light and its sound (data/rpg/looks.json). A skill more is a row in both files and no code, as long as its kind and its way are here.
## Everything of his that hurts goes through strike(): one place for the damage, the number, the blow that is felt, and the health he drinks back.

const KEEP := 0.35                 ## a key pressed this long too early is kept until he can
const STONE := {"staff_fine": 0.935}      ## the middle of the stone above the grip, in the staff's own space; the plain one's is 0.905
const SURE := 40.0                 ## how far a shot flies

var K: RpgKit
var looks := {}
var mana := 40.0
var waits := {}                    ## skill -> [seconds left, of how many]
var flask := {}                    ## the same for the flasks
var drinks := []                   ## {what, left, rate}: what a flask still gives
var burns := []                    ## {foe, left, dps, next, hue}
var due := []                      ## {t, on}: what happens in a moment
var pets: Array[RpgPet] = []
var sure := false                  ## the next blow is a sure critical (Answering Blade)
var crit := false                  ## whether the blow reckoned last was one
var want := {}                     ## the skill pressed a moment too early: {id, t}
var _side := 1.0
var _odd := {}

func _init(k: RpgKit) -> void:
	K = k
	looks = Data.table("rpg/looks")

## Whether there is such a skill. A name nobody knows any more (an old save, a changed table) is told once and passed over.
func known(id: String) -> bool:
	if K.sheet.D.by.skills.has(id): return true
	if id and not _odd.has(id):
		_odd[id] = true
		push_warning("no skill '%s' in data/rpg/skills.json: passed over" % id)
	return false

func look(id: String) -> Dictionary:
	if not known(id): return {"hue": "ffffff", "icon": "scroll"}
	var s: Dictionary = K.sheet.D.by.skills[id]
	return {"hue": looks.classes[s["class"]].hue}.merged(looks.kinds[s.kind], true).merged(looks.skills.get(id, {}), true)
func hue(id: String) -> Color: return Color(str(look(id).hue))

# ---- time ----

func tick(dt: float) -> void:
	var S := K.sheet.stats()
	mana = minf(S.mana, mana + dt * (S.mana * 0.010 + 0.6) * (1.0 + S.sum.mana_back))
	if S.sum.regen > 0.0 and not Hero.it.down: Hero.it.heal(S.hp * S.sum.regen * dt)
	for W: Dictionary in [waits, flask]:
		for k: String in W.keys():
			W[k][0] -= dt
			if W[k][0] <= 0.0: W.erase(k)
	for q: Dictionary in drinks:
		q.left -= dt
		if Hero.it.down: q.left = 0.0
		elif q.what == "health": Hero.it.heal(q.rate * dt)
		else: mana = minf(S.mana, mana + q.rate * dt)
	drinks = drinks.filter(func(q: Dictionary) -> bool: return q.left > 0.0)
	for q: Dictionary in burns:
		q.left -= dt
		q.next -= dt
		if q.next <= 0.0 and _stands(q.foe):
			q.next += 0.5
			strike(q.foe, q.dps * 0.5, {"soft": true, "hue": q.hue})
	burns = burns.filter(func(q: Dictionary) -> bool: return q.left > 0.0 and _stands(q.foe))
	var now := due.filter(func(q: Dictionary) -> bool: return q.t <= dt)
	due = due.filter(func(q: Dictionary) -> bool: return q.t > dt)
	for q: Dictionary in due: q.t -= dt
	for q: Dictionary in now: q.on.call()
	if want:
		want.t -= dt
		var id: String = want.id
		if want.t <= 0.0 or cast(id): want = {}
	for p in pets: p.tick(dt)
	pets = pets.filter(func(p: RpgPet) -> bool: return not p.gone)

func soon(t: float, on: Callable) -> void:
	if t <= 0.0: on.call()
	else: due.append({"t": t, "on": on})

static func _stands(f: Variant) -> bool: return is_instance_valid(f) and f.alive

func reset() -> void:
	for p in pets: p.leave()
	pets.clear()
	for l: Array in [drinks, burns, due]: l.clear()
	want = {}
	mana = K.sheet.stats().mana

# ---- the damage of everything he does ----

## What a blow so strong takes from this foe: his attack, by chance a critical, a little less from one above him.
func reckon(f: Foe, power: float) -> float:
	var S := K.sheet.stats()
	var r := K.sheet.r
	power *= K.named.hits(f)
	crit = sure or r.one() < S.crit
	sure = false
	var book: float = 1.05 if K.sheet.d.book.get(K.herds.kind_of(f), 0) >= K.sheet.D.beasts.book.steps[1] else 1.0
	return maxf(1.0, S.attack * power * (1.8 if crit else 1.0) * r.between(0.92, 1.08) * (1.0 - 0.04 * RpgRules.above(K.sheet.d.level, K.herds.level_of(f))) * book)

## A skill strikes one. o: big, stun, slow, push (metres), soft (no pause, no push: a burn), hue, from, sound. Returns what it dealt.
func strike(f: Foe, power: float, o := {}) -> float:
	if not _stands(f): return 0.0
	var n := reckon(f, power)
	var c := crit
	var at := f.at + Vector3(0, f.K.tall * 0.6, 0)
	if o.get("soft", false):      # a burn neither throws nor stops it
		if n < f.hp:
			f.hp -= n
			K.herds.wake(f)
		else: f.hurt(n, Hero.it.at, 1.0, {"him": true, "how": "skill", "reckoned": true})
	else:
		var L := {"big": c or o.get("big", false), "from": o.get("from", Hero.it.at), "sly": o.get("sly", true)}
		if o.get("stun", 0.0) > 0.0 and not f.K.boss: L["stun"] = o.stun
		if o.get("slow", 0.0) > 0.0: L["slow"] = [o.slow, 4.0]
		if o.get("push", 0.0) > 0.0: L["push"] = o.push * (0.25 if f.K.boss else 1.0)
		if Fight.land(f, n, L) == "held": return 0.0
		RpgShine.motes(at, o.get("hue", Color.WHITE), 7, 3.2)
		if o.get("sound"): Snd.at(o.sound, at, 0.8)
		K.named.landed(f)
	took(f, n, c)
	return n

## Whatever he dealt, by blade or skill: the number, and what comes back to him.
func took(f: Foe, n: float, c: bool) -> void:
	var S := K.sheet.stats()
	if S.sum.leech > 0.0: Hero.it.heal(minf(n * S.sum.leech, S.hp * 0.02))
	_side = -_side      # one to the left, the next to the right, so that two quick blows are both read
	Ui.number(f.at + Vector3(0, f.K.tall * 0.8 if f.K.boss else f.K.tall + 0.25, 0) + (View.cam.global_basis.x * 0.38 * _side if View.cam else Vector3.ZERO), str(roundi(n)), "crit" if c else "hit")

# ---- a key is pressed ----

## Why he cannot now: "" he can, "waits", "mana", "none" (not learnt)
func bars(id: String) -> String:
	if K.sheet.rank(id) < 1 or not known(id): return "none"
	if waits.has(id): return "waits"
	if mana < K.sheet.D.by.skills[id].mana: return "mana"
	return ""

func press(i: int) -> void:
	var id: String = K.sheet.d.belt[i] if i < K.sheet.d.belt.size() else ""
	match bars(id):
		"none": return
		"mana":
			Ui.say("Not enough mana", "mana")
			Snd.play("close", 0.4)
		"waits": if waits[id][0] < KEEP: want = {"id": id, "t": KEEP}
		"": if not cast(id): want = {"id": id, "t": KEEP}

## Begins it. False: he cannot just now (in the air, in the middle of a blow); it is tried again for a moment.
func cast(id: String) -> bool:
	if bars(id): return false
	var h := Hero.it
	if h.down: return false
	var s: Dictionary = K.sheet.D.by.skills[id]
	var L := look(id)
	var up := RpgRules.rank_up(K.sheet.D, K.sheet.rank(id))
	var ok := false
	match s.kind:
		"strike": ok = _strike(s, L, up)
		"sweep": ok = _sweep(s, L, up)
		"dash": ok = _dash(s, L, up)
		"shot", "volley": ok = _throw(s, L, up)
		"burst": ok = _burst(s, L, up)
		"dot": ok = _dot(s, L, up)
		"buff": ok = _buff(s, L, up)
		"heal": ok = _heal(s, L, up)
		"call": ok = _call(s, L, up)
	if not ok: return false
	if not K.named.spares(): mana -= s.mana
	if s.get("wait", 0.0) > 0.0: waits[id] = [float(s.wait), float(s.wait)]
	K.used(id)
	return true

## The movement of it; `on` is called as the blow lands.
func _act(L: Dictionary, to: Foe, on: Callable, step_ := 1.6) -> bool:
	var o := {"on": on, "sound": L.sound, "skilled": true}
	if to: o.merge({"to": to, "step": step_})
	var n := _stroke(L.stroke)
	if not Fight.skill(n, o): return false
	if not (Hero.it.one.get("to") is float or Hero.it.one.get("to") is int): Hero.it.one["to"] = Fight.STROKE[n].get("to", 1.0)      # (the row's own "to" is how far the movement goes)
	return true

## The stroke suits what he holds: a spear does not cut.
func _stroke(n: String) -> String:
	match Fight.hand():
		"spear": return {"last": "stab2", "cut2": "stab2", "cut1": "stab", "heavy": "stabh", "club": "stab2"}.get(n, n)
		"axe", "club": return {"last": "club", "cut2": "club", "cut1": "club", "stab": "club", "stab2": "club", "stabh": "heavy"}.get(n, n)
		"sword": return {"stab": "cut1", "stab2": "last", "stabh": "heavy"}.get(n, n)
	return {"last": "fist2", "cut2": "fist2", "cut1": "fist", "heavy": "fist2", "club": "fist2", "stab": "fist", "stab2": "fist2", "stabh": "fist2"}.get(n, n) if Fight.hand() == "bow" else n

func _front(h: Hero, far: float) -> Vector3: return h.at + Vector3(sin(h.yaw), 0, cos(h.yaw)) * far
func _ground(at: Vector3) -> Vector3: return Vector3(at.x, World.height(at.x, at.z), at.z)

## Whom a skill that flies or falls is meant for: nearest to the way he looks.
func aim(reach: float) -> Foe:
	var h := Hero.it
	var best: Foe = null
	var m := 1e9
	var look_: float = Main.it.view.yaw
	for f in Foes.list:
		if not f.alive or f.d > reach + f.K.r: continue
		var a := absf(angle_difference(look_, atan2(f.at.x - h.at.x, f.at.z - h.at.z)))
		if a > 0.75 and f.d > 3.0 or a > 1.9: continue
		var w: float = f.d * 0.12 + a * 4.0 + (3.0 if f.calm() else 0.0)
		if w < m and World.clear(h.at + Vector3(0, 1.4, 0), f.at + Vector3(0, f.K.tall * 0.6, 0)) > 0.95:
			m = w
			best = f
	return best

func _nearest(l: Array, at: Vector3, n: int) -> Array:
	l.sort_custom(func(a: Foe, b: Foe) -> bool: return a.at.distance_squared_to(at) < b.at.distance_squared_to(at))
	return l.slice(0, n)

# ---- each kind ----

func _strike(s: Dictionary, L: Dictionary, up: float) -> bool:
	var reach: float = Fight.arm().reach
	var f := Fight.target(reach + 1.4)
	var c := hue(s.id)
	return _act(L, f, func() -> void:
		var l := Fight.ahead(reach + 0.5, 1.2)
		if f and _stands(f) and f in l: l.sort_custom(func(a: Foe, b: Foe) -> bool: return a == f and b != f)
		var parts := 2 if L.get("twice") else 1
		var bash: bool = L.stroke == "bash"
		# a cut of light with each blow and on whom it strikes; where nobody stands, on the way of his blade
		if l.is_empty():
			for i in parts: soon(0.13 * i, func() -> void: _cut_light(null, reach, i, c, bash))
			return
		for q: Foe in l.slice(0, int(s.targets)):
			for i in parts:
				soon(0.13 * i, func() -> void:
					_cut_light(q, reach, i, c, bash)
					strike(q, s.power * up / parts, {"hue": c, "big": true, "stun": s.get("stun", 0.0), "push": L.get("push", 0.0), "sound": L.hit})))

func _cut_light(q: Foe, reach: float, i: int, c: Color, bash: bool) -> void:
	var h := Hero.it
	var last := {"at": h.at + Vector3(sin(h.yaw) * reach * 0.8, 1.15, cos(h.yaw) * reach * 0.8)}
	var big := clampf(q.K.tall, 0.8, 2.2) if is_instance_valid(q) else 1.0
	var there := func() -> Vector3:      # on its breast, before its hide and not in it, for as long as there is one
		if is_instance_valid(q):
			last.at = q.at + Vector3(0, q.K.tall * 0.5, 0)
			if View.cam: last.at += (View.cam.global_position - last.at).normalized() * (q.K.r + 0.25)
		return last.at
	if bash: RpgShine.thud(there, 0.6 + 0.4 * big, c)
	else: RpgShine.slash(there, -0.62 if i == 0 else 0.62, 1.1 + 0.8 * big, c)

func _sweep(s: Dictionary, L: Dictionary, up: float) -> bool:
	var h := Hero.it
	var c := hue(s.id)
	var round_: int = L.get("turns_round", 1)
	return _act(L, null, func() -> void:
		for i in round_: soon(0.16 * i, func() -> void:
			if s.radius < 4.0: RpgShine.crescent(h.at, h.yaw + PI, s.radius + 0.5, c, TAU, 0.34, 0.95)
			RpgShine.ring(h.at, s.radius + 0.4, c, 0.45, 1.0))
		var l := _nearest(Fight.around(h.at, s.radius), h.at, int(s.targets))
		for f: Foe in l:
			strike(f, s.power * up, {"hue": c, "big": true, "stun": s.get("stun", 0.0), "slow": s.get("slow", 0.0), "push": L.get("push", 1.6), "sound": L.hit})
			if L.get("turns") and _stands(f): K.herds.wake(f)
		if s.has("gives"): K.buff(s, up))

func _dash(s: Dictionary, L: Dictionary, up: float) -> bool:
	var h := Hero.it
	var c := hue(s.id)
	var reach: float = s.get("reach", 8.0)
	var r: float = L.get("radius", s.get("radius", 2.4))
	match L.way:
		"leap":
			var f := aim(reach)
			var to := f.at if f else _front(h, minf(4.0, reach))
			var u := (to - h.at) * Vector3(1, 0, 1)
			if f: to -= u.normalized() * minf(u.length(), 1.0)
			return Fight.leap(_ground(to), 6.4, {"skilled": true, "on": func() -> void:
				var at := _front(h, 0.7)
				RpgShine.ring(at, r + 1.0, c, 0.6, 1.8)
				RpgShine.pool(at, r, c, 0.7)
				RpgShine.motes(at + Vector3(0, 0.2, 0), c, 24, 6.0)
				Snd.at(L.hit, at, 1.2)
				_all(at, r, s, L, up, c)})
		"back":
			var f := Fight.target(Fight.arm().reach + 1.0)
			return _act(L, f, func() -> void:
				for q: Foe in Fight.ahead(Fight.arm().reach + 0.6, 1.2).slice(0, int(s.targets)): strike(q, s.power * up, {"hue": c, "sound": L.hit})
				var u := -Vector3(sin(h.yaw), 0, cos(h.yaw)) * reach / 0.42
				h.step = {"x": u.x, "z": u.z, "t": 0.42})
	var u := Vector3(sin(Main.it.view.yaw), 0, cos(Main.it.view.yaw))      # straight through them
	var met := []
	var go := func() -> void:
		h.step = {"x": u.x * reach / 0.45, "z": u.z * reach / 0.45, "t": 0.45}
		RpgShine.pillar(h.at, c, 0.7, 1.6, 0.5, h)
		for i in 10: soon(0.045 * i, func() -> void:
			for q: Foe in Fight.around(h.at, 1.3):
				if q in met or met.size() >= int(s.targets): continue
				met.append(q)
				strike(q, s.power * up, {"hue": c, "big": true, "sound": L.hit}))
	return _act(L, null, go)

## Everybody in a circle. The first is felt, the others give.
func _all(at: Vector3, r: float, s: Dictionary, L: Dictionary, up: float, c: Color) -> void:
	var l := _nearest(Fight.around(at, r), at, int(s.targets))
	var n: int = L.get("hits", 1)
	for f: Foe in l: for i in n: soon(0.12 * i, func() -> void: strike(f, s.power * up / n, {"hue": c, "big": true, "stun": s.get("stun", 0.0), "slow": s.get("slow", 0.0), "push": 2.6, "from": at}))

## Where his light begins: the stone of the staff he holds, otherwise before his chest.
func _hand() -> Vector3:
	var h := Hero.it
	var W: Variant = K.sheet.d.gear.get("weapon")
	var m: Variant = h.held.get("R")
	if W != null and W.kind == "staff" and is_instance_valid(m) and m.is_inside_tree(): return m.global_transform * Vector3(0, STONE.get(RpgKit.shape_of(W), 0.905), 0)
	return h.at + Vector3(sin(h.yaw) * 0.6, 1.35, cos(h.yaw) * 0.6)
func _breast(f: Foe) -> Callable:
	var last := {"at": f.at}
	return func() -> Vector3:
		if is_instance_valid(f): last.at = f.at + Vector3(0, f.K.tall * 0.55, 0)
		return last.at

func _throw(s: Dictionary, L: Dictionary, up: float) -> bool:
	var reach: float = s.get("reach", 22.0)
	var f := aim(reach)
	var c := hue(s.id)
	if f == null and L.get("way") == "chain" and s.kind == "volley": return _miss()      # it goes from one to the next: there must be one
	if f: Hero.it.face_to = atan2(f.at.x - Hero.it.at.x, f.at.z - Hero.it.at.z)
	var B := {"hue": c, "speed": L.get("speed", 28.0), "size": 0.55}
	for k: String in ["shape", "spin"]: if L.has(k): B[k] = L[k]
	var O := {"hue": c, "big": true, "sound": L.hit, "slow": s.get("slow", 0.0)}
	return _act(L, null, func() -> void: _let_fly(s, L, up, B, O, f, reach))

func _let_fly(s: Dictionary, L: Dictionary, up: float, B: Dictionary, O: Dictionary, f: Foe, reach: float) -> void:
	var from := _hand()
	var way: String = L.get("way", "one") if s.kind == "volley" else "one"
	var far := func(turn := 0.0) -> Vector3:
		var a: float = Hero.it.yaw + turn
		return from + Vector3(sin(a), 0, cos(a)) * reach
	match way:
		"one": RpgShine.bolt(B.merged({"from": from, "to": _breast(f) if f else far.call(), "on": func() -> void:
			if f: strike(f, s.power * up, O)}))
		"chain": _chain(s, L, up, B, O, from, f, [])
		"fan":
			var l := _nearest(Fight.around(f.at, 7.0) if f else [], f.at if f else from, int(s.targets))
			for i in int(s.targets):
				var q: Foe = l[i] if i < l.size() else f
				RpgShine.bolt(B.merged({"from": from, "to": _breast(q) if q else far.call((i - 1) * 0.16), "on": func() -> void: if q: strike(q, s.power * up, O)}))
		"line":
			var a: float = atan2(f.at.x - from.x, f.at.z - from.z) if f else Hero.it.yaw
			var u := Vector3(sin(a), 0, cos(a))
			RpgShine.bolt(B.merged({"from": from, "to": from + u * reach, "size": 0.8}, true))
			var l := []
			for q in Foes.list:
				var d := (q.at - from) * Vector3(1, 0, 1)
				var on := d.dot(u)
				if q.alive and on > -0.3 and on < reach + q.K.r and (d - u * on).length() < q.K.r + 0.55: l.append([on, q])
			l.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
			for q: Array in l.slice(0, int(s.targets)): soon(q[0] / float(B.speed), func() -> void: strike(q[1], s.power * up, O))

func _miss() -> bool:
	want = {}
	return false

## From one to the next to the next, and, if it is a thing of his, home to his hand.
func _chain(s: Dictionary, L: Dictionary, up: float, B: Dictionary, O: Dictionary, from: Vector3, f: Foe, met: Array) -> void:
	if f == null: return
	met.append(f)
	var hit := func() -> void:
		strike(f, s.power * up, O)
		var next: Array = Fight.around(f.at, 7.0).filter(func(q: Foe) -> bool: return not q in met) if is_instance_valid(f) else []
		var at: Vector3 = _breast(f).call()
		if met.size() < int(s.targets) and next.size(): _chain(s, L, up, B, O, at, _nearest(next, at, 1)[0], met)
		elif L.get("home"): RpgShine.bolt(B.merged({"from": at, "to": _hand, "on": func() -> void: Snd.play("shieldup", 0.6)}))
	if L.get("spark"):
		RpgShine.spark(from, _breast(f).call(), hue(s.id))
		soon(0.06, hit)
	else: RpgShine.bolt(B.merged({"from": from, "to": _breast(f), "on": hit}))

func _burst(s: Dictionary, L: Dictionary, up: float) -> bool:
	var h := Hero.it
	var far: float = s.get("reach", 0.0)
	var f := aim(far) if far > 0.0 else null
	var c := hue(s.id)
	var wait: float = L.delay
	return _act(L, null, func() -> void:
		var at: Vector3 = _ground(f.at if f and is_instance_valid(f) else (_front(h, minf(far, 9.0)) if far > 0.0 else h.at))
		if wait > 0.0: RpgShine.warn(at, s.radius, c, wait)
		if L.get("rain"):
			for i in 12:
				var p: Vector3 = at + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * s.radius * 0.75
				soon(wait * 0.55 + 0.03 * i, func() -> void: RpgShine.bolt({"from": p + Vector3(0.8, 9, 0.8), "to": _ground(p), "speed": 34.0, "hue": c, "shape": L.get("shape", ""), "size": 0.3}))
		elif L.get("falls") or L.has("shape"): RpgShine.bolt({"from": at + Vector3(0, 14, 0), "to": at + Vector3(0, 0.4, 0), "speed": 13.0 / wait, "hue": c, "size": 2.2 if L.get("falls") else 0.7, "shape": L.get("shape", "")})
		soon(wait, func() -> void:
			RpgShine.ring(at, s.radius + 0.8, c, 0.6, 1.8)
			RpgShine.pool(at, s.radius, c, 0.9)
			RpgShine.motes(at + Vector3(0, 0.3, 0), c, 26, 6.5)
			Snd.at(L.hit, at, 1.2)
			_all(at, s.radius, s, L, up, c)))

func _dot(s: Dictionary, L: Dictionary, up: float) -> bool:
	var f := aim(s.get("reach", 14.0 if Fight.hand() in ["bow", "fist"] else Fight.arm().reach + 1.5))
	if f == null: return _miss()
	var c := hue(s.id)
	return _act(L, f if f.d < 4.0 else null, func() -> void:
		if not _stands(f): return
		RpgShine.pool(f.at, 2.2, c, 1.0)
		for q: Foe in _nearest(Fight.around(f.at, 3.5), f.at, int(s.targets)):
			burns = burns.filter(func(b: Dictionary) -> bool: return b.foe != q or b.id != s.id)
			burns.append({"id": s.id, "foe": q, "left": float(s.secs), "dps": s.power * up, "next": 0.1, "hue": c})
			if s.has("slow"): q.slow(s.slow, s.secs)
			K.herds.wake(q))

func _buff(s: Dictionary, L: Dictionary, up: float) -> bool:
	var h := Hero.it
	var c := hue(s.id)
	K.buff(s, up)
	Snd.play(L.sound)
	RpgShine.pillar(h.at, c, 0.85, 3.0, 1.1, h)
	RpgShine.ring(h.at, 2.4, c, 0.6)
	return true

func _heal(s: Dictionary, L: Dictionary, up: float) -> bool:
	var h := Hero.it
	var n: float = K.sheet.stats().hp * s.share * up
	h.heal(n)
	Ui.number(h.at + Vector3(0, 2.1, 0), "+%d" % n, "heal")
	Snd.play(L.sound)
	RpgShine.pillar(h.at, Color(str(L.hue)), 0.85, 3.0, 1.2, h)
	RpgShine.motes(h.at + Vector3(0, 0.4, 0), Color(str(L.hue)), 16, 1.6, 1.8, 1.1)
	return true

func _call(s: Dictionary, L: Dictionary, up: float) -> bool:
	for p in pets: if p.id == s.id: p.leave()
	var power: float = s.power * up * (1.0 + K.sheet.stats().sum.call)
	var p := RpgPet.new(K, s.id, L, power, s.secs)
	pets.append(p)
	if s.has("gives"): K.buff(s, up)
	Snd.play(L.sound)
	RpgShine.ring(p.at, 1.6, hue(s.id), 0.6)
	RpgShine.pillar(p.at, hue(s.id), 0.7, 2.2, 0.9)
	return true

# ---- flasks ----

func drink(of: String) -> void:
	if flask.has(of) or Hero.it.down: return
	if K.sheet.d.flasks.get(of, 0) < 1:
		Ui.say("No %s flask left" % of, "bad")
		return
	if of == "health" and Hero.it.hp >= Hero.it.hp_max or of == "mana" and mana >= K.sheet.stats().mana: return
	var q := K.sheet.drink(of)
	var S := K.sheet.stats()
	drinks.append({"what": of, "left": q.over, "rate": (S.hp if of == "health" else S.mana) * q.share / q.over})
	flask[of] = [q.wait, q.wait]
	Snd.play("splash", 0.5, 1.5)
	RpgShine.motes(Hero.it.at + Vector3(0, 1.2, 0), Color("ff6a5a") if of == "health" else Color("6a9aff"), 12, 1.4, 1.6, 0.9)
