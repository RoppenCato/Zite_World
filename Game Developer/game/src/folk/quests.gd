class_name Quests
extends RefCounted
## Quests: what is asked, how far he is, what it gives. Owner: Dale. The words and numbers: data/quests.json; the endless ones: bounties.gd; what lies on the ground for them: finds.gd.
##
## A row of data/quests.json, "quests": id: {"name", "zone", "level" (it can be taken from two below, a boss's from there, or "from"), "giver", "ender" (a person's id, or one for each class: {"warrior": .., "magician": ..}), "after": [ids that must be done],
##   "say" (the offer), "wait" (asked about it meanwhile), "done" (the thanks), "tasks": [...], "xp" (a share of the level's own), "coins" (in kills of its level), "pick": [he chooses one], "gift": [he gets all], "with": [he gets when he takes it],
##   "fragment": the how-manieth piece of the Zite it brings}
## Things given: {"slot": "chest", "tier": 2, "rarity": "rare"}, {"slot": "weapon", "hand": 1 or 2, ...}: of his class; or {"id": "trk_...", "rarity"}; {"id": "food_1", "n": 3}, with "or": "food_2" what the other class gets, if the first is nothing to him.
## A task: {"kind", "of", "n", "words"} and
##   kill    of: a mob's id or several; at: only in that area          boss   the same, one
##   gather  of: a row of "things"; from: [mobs], chance: it drops from them; or at: an area, where it lies on the ground
##   reach   of: an area, hub or a row of "places"; r: how near        talk   of: a person; says: what he answers
##   do      of: wear learn talent mount bounty craft scroll, light dawn (DawnScene), meet (Waits: a mount that waits for him); what: which one (or one for each class); by: the person with whom it is done, for the map
##   have    of: a thing in his bag, from: [mobs] who carry it (or "by": who sells it); "take": true: he hands it over at the end, and it must be there then. Without: it goes into the deed ("do") of the same quest
## Counted from the moment it is taken. What is told: Bus.quest(id, "taken" "step" "ready" "done" "dropped").

const EARLY := 2                       ## so many levels before its own it can be taken
const SOON := 5                        ## and so many before that it is seen in grey

static var log: Array[Dictionary] = []                       ## taken ones: {"id", "counts": [], "ready": bool, "tracked": bool, "dry": [] (falls without a find)}
static var done := {}                                        ## id: how often
static var _marks: Array = []
static var _stale := true              ## the marks are to be reckoned anew
static var _look := 0.0
static var _hears := false
static var _picks := {}

static func start() -> void:
	log.clear()
	done = {}
	_picks = {}
	_stale = true
	Bounties.start()
	Save.keep("quests", _give, _take, 1)
	if _hears: return
	_hears = true
	var b := Bus.it
	b.felled.connect(_felled)
	b.worn.connect(func(_s: String, i: Dictionary) -> void: if i: did("wear", str(i.get("id", ""))))
	b.learned.connect(func(id: String, _r: int) -> void: did("learn", id))
	b.talents_changed.connect(func() -> void: _settle())
	b.mounted.connect(func(id: String) -> void: if id: did("mount", id))
	b.crafted.connect(func(i: Dictionary) -> void: did("craft", str(i.get("id", ""))))
	b.scrolled.connect(func(_i: Dictionary, _took: bool) -> void: did("scroll"))
	b.got.connect(func(_i: Dictionary, _n: int) -> void: _bag())
	b.lost.connect(func(_i: Dictionary, _n: int) -> void: _bag())
	b.level_up.connect(func(_l: int) -> void: _stale = true)
	b.made.connect(func() -> void: _stale = true)

static func _give() -> Dictionary: return {"log": log.duplicate(true), "done": done.duplicate(), "bounties": Bounties.give()}
static func _take(d: Dictionary) -> void:
	log.assign((d.get("log", []) as Array).filter(func(q: Dictionary) -> bool: return not row(q.id).is_empty()).map(func(q: Dictionary) -> Dictionary: return q.duplicate(true)))
	for q in log:      # a quest that has changed since it was saved
		var n: int = row(q.id).tasks.size()
		q.counts.resize(n)
		q.dry.resize(n)
		for i in n:
			if q.counts[i] == null: q.counts[i] = 0
			if q.dry[i] == null: q.dry[i] = 0
	done = (d.get("done", {}) as Dictionary).duplicate()
	Bounties.take(d.get("bounties", {}))
	_picks = {}
	_stale = true

# ---- the table ----

static func table() -> Dictionary: return Data.table("quests").get("quests", {})
static func thing(id: String) -> Dictionary: return Data.table("quests").get("things", {}).get(id, {})
static func row(id: String) -> Dictionary: return Bounties.row(id) if id.begins_with("b.") else table().get(id, {})
## What may differ by class: a name, or {"warrior": .., "magician": ..}
static func mine(v: Variant) -> String: return str(v.get(Sheet.cls, "")) if v is Dictionary else str(v)
static func giver(id: String) -> String: return mine(row(id).get("giver", ""))
static func ender(id: String) -> String: return mine(row(id).get("ender", ""))
static func _list(v: Variant) -> Array: return v if v is Array else [v]

## Where a task's "of" or "at" is: {"name", "x", "z", "r"} or {}
static func place(id: String) -> Dictionary:
	var p: Dictionary = Data.table("quests").get("places", {}).get(id, {})
	return p if p else Zones.one(id)

## A rare one, a grey one, one a boss calls: they count as what they are.
static func kin(mob: String) -> String:
	if not mob.begins_with("rare_"): return mob
	for a: Dictionary in Zones.areas(): if a.has("rare") and a.rare.id == mob: return a.rare.of
	return mob

# ---- how a quest stands ----

static func entry(id: String) -> Dictionary:
	for q in log: if q.id == id: return q
	return {}

static func state(id: String) -> String:                     ## "", "open" (can be taken), "taken", "ready", "done"
	var q := entry(id)
	if q: return "ready" if q.ready else "taken"
	if done.has(id): return "done"
	return "open" if _may(id) and Sheet.level >= first(id) else ""

## Nothing but his level is still in the way, and not much of that.
static func soon(id: String) -> bool:
	return state(id) == "" and _may(id) and Sheet.level >= first(id) - SOON

## The level from which it can be taken: two before its own, a boss's from its own.
static func first(id: String) -> int: return int(row(id).get("from", int(row(id).level) - (0 if hard(id) and not id.begins_with("b.") else EARLY)))

## A boss's: a thing beside the road, well paid. No way onward hangs on one, and there are always two others open (tests/folk_check.gd). Its page says so.
const HARD := "A hard one. Come back stronger, or with potions."
static func hard(id: String) -> bool: return (row(id).get("tasks", []) as Array).any(func(t: Dictionary) -> bool: return t.kind == "boss")

static func _may(id: String) -> bool:
	var r := row(id)
	return not r.is_empty() and not Mounts.owned.has(r.get("brings", "")) and (r.get("after", []) as Array).all(func(a: String) -> bool: return done.has(a)) and not (r.has("cls") and r.cls != Sheet.cls)

## What somebody has to say of quests: [[id, "ready" "open" "taken" "soon"]], the ready ones first.
static func of(who: String) -> Array:
	var o := []
	for q in log: if q.ready and ender(q.id) == who: o.append([q.id, "ready"])
	for id: String in _given(who): if state(id) == "open": o.append([id, "open"])
	for q in log: if not q.ready and (ender(q.id) == who or giver(q.id) == who): o.append([q.id, "taken"])
	for id: String in _given(who): if soon(id): o.append([id, "soon"])
	return o

## All that somebody ever gives, for a class: looked up once.
static var _gives := {}
static var _gives_for := ""
static func _given(who: String) -> Array:
	if _gives_for != Sheet.cls or _gives.is_empty():
		_gives_for = Sheet.cls
		_gives = {}
		for id: String in table(): _gives.get_or_add(giver(id), []).append(id)
	return _gives.get(who, [])

# ---- taken, told, dropped ----

static func take(id: String) -> void:
	if state(id) != "open": return
	var r := row(id)
	var n: int = r.tasks.size()
	var q := {"id": id, "counts": [], "ready": false, "tracked": true, "dry": []}
	q.counts.resize(n)
	q.counts.fill(0)
	q.dry.resize(n)
	q.dry.fill(0)
	log.append(q)
	_stale = true
	for s: Dictionary in r.get("with", []): _hand(s, id)
	Bus.it.quest.emit(id, "taken")
	_settle()

static func finish(id: String, pick := -1) -> void:
	if state(id) != "ready": return
	var r := row(id)
	for t: Dictionary in r.tasks: if t.get("take", false) and Sheet.count(t.of) < int(t.n):
		_bag()
		return
	var c := picks(id)
	if c and (pick < 0 or pick >= c.size()): pick = 0
	if c and not _room(c[pick]):
		Bus.it.refused.emit("Your bags are full")
		return
	log.erase(entry(id))
	for t: Dictionary in r.tasks: if t.get("take", false): Sheet.take(t.of, int(t.n))
	if id.begins_with("b."): Bounties.over(id)
	else: done[id] = int(done.get(id, 0)) + 1
	_stale = true
	if c: Sheet.give(c[pick])
	if r.has("brings"): Mounts.gets(r.brings)      # his already, if he went himself
	for s: Dictionary in r.get("gift", []): _hand(s, id)
	if coins(id): Sheet.gain_coins(coins(id))
	Bus.it.quest.emit(id, "done")
	if Folk.people.has(ender(id)): Folk.people[ender(id)].glad()
	Sheet.gain_xp(xp(id), "quest")
	if id.begins_with("b."): did("bounty", id)

static func drop(id: String) -> void:
	if entry(id).is_empty(): return
	log.erase(entry(id))
	_stale = true
	Bus.it.quest.emit(id, "dropped")

static func track(id: String, on := true) -> void:
	var q := entry(id)
	if q.is_empty(): return
	q.tracked = on
	Bus.it.quest.emit(id, "step")

# ---- what it gives ----

static func xp(id: String) -> int:
	var r := row(id)
	return roundi(Rules.xp_to(clampi(int(r.level), 1, Rules.MAX_LEVEL - 1)) * float(r.xp))
static func coins(id: String) -> int: return roundi(float(row(id).get("coins", 0.0)) * Rules.coins(int(row(id).level)))

## The things he may choose between, made: the same ones however often he looks.
static func picks(id: String) -> Array:
	var key := id + Sheet.cls
	if not _picks.has(key): _picks[key] = (row(id).get("pick", []) as Array).map(func(s: Dictionary) -> Dictionary: return make(s, id))
	return _picks[key]

static func make(s: Dictionary, of_: String) -> Dictionary:
	var dice := RandomNumberGenerator.new()
	dice.seed = hash(of_ + Sheet.name + str(s))
	var id := str(s.get("id", ""))
	if s.has("or") and str(Data.table("goods")[id].get("cls", Sheet.cls)) != Sheet.cls: id = s["or"]      # a drink is nothing to a warrior: he gets the cake
	if s.has("slot"):
		var kind := str(s.slot)
		if kind == "weapon":
			var one: bool = int(s.get("hand", 1)) == 1
			var k := hash(of_) % 3
			kind = ["sword", "axe", "mace"][k] if one else ["greataxe", "greatmace", "greatsword"][k]
			if Sheet.cls == "magician": kind = "wand" if one else "staff"
			id = "%s_%02d" % [kind, int(s.tier)]
		else: id = "%s_%s_%02d" % [Sheet.cls, kind, int(s.tier)]
	return Items.make(id, str(s.get("rarity", "common")), dice)

static func _hand(s: Dictionary, id: String) -> void: Sheet.give(make(s, id), int(s.get("n", 1)))
static func _room(_i: Dictionary) -> bool: return Sheet.bag.is_empty() or Sheet.bag.any(func(p: Variant) -> bool: return p == null or p.is_empty())

## All a board shows of one quest.
static func card(id: String) -> Dictionary:
	var r := row(id)
	if r.is_empty(): return {}
	var q := entry(id)
	var s := state(id)
	var tasks := []
	for i: int in r.tasks.size():
		var t: Dictionary = r.tasks[i]
		var have: int = int(q.counts[i]) if q else int(t.n) if s == "done" else 0
		tasks.append({"words": keyed(t.words), "have": have, "n": int(t.n), "done": have >= int(t.n), "kind": t.kind, "icon": str(thing(str(t.of)).get("icon", "")) if t.kind == "gather" else str(Items.make(t.of).icon) if t.kind == "have" else ""})
	return {"id": id, "name": r.name, "level": int(r.level), "zone": r.zone, "say": keyed(r.done if s in ["ready", "done"] else r.wait if s == "taken" else r.say) + ("\n" + HARD if hard(id) and s not in ["ready", "done"] else ""), "hard": hard(id), "tasks": tasks, "xp": xp(id), "coins": coins(id), "pick": picks(id),
		"gift": (r.get("gift", []) as Array).map(func(g: Dictionary) -> Array: return [make(g, id), int(g.get("n", 1))]), "with": (r.get("with", []) as Array).map(func(g: Dictionary) -> Dictionary: return make(g, id)),
		"giver": giver(id), "ender": ender(id), "state": s, "bounty": id.begins_with("b.")}

# ---- counting ----

static func _step(q: Dictionary, i: int, n := 1) -> void:
	var t: Dictionary = row(q.id).tasks[i]
	if int(q.counts[i]) >= int(t.n): return
	q.counts[i] = mini(int(t.n), int(q.counts[i]) + n)
	_stale = true
	Bus.it.quest.emit(q.id, "step")
	_ready(q)
	if not q.ready: Snd.play("quest_step", 0.7)

## Ready: all is done but the word with him who waits for it.
static func _ready(q: Dictionary) -> void:
	if q.ready: return
	var T: Array = row(q.id).tasks
	for i in T.size():
		if int(q.counts[i]) < int(T[i].n) and not (T[i].kind == "talk" and mine(T[i].of) == ender(q.id)): return
	q.ready = true
	_stale = true
	Bus.it.quest.emit(q.id, "ready")

## Calls back for every task still open: f(q, i, task)
static func _each(f: Callable) -> void:
	for q: Dictionary in log.duplicate():
		if q.ready: continue
		var T: Array = row(q.id).tasks
		for i in T.size(): if int(q.counts[i]) < int(T[i].n): f.call(q, i, T[i])

static func _felled(u: Unit, by: Unit) -> void:
	if u == null or u == Combat.hero or not u.foe or by != null and by != Combat.hero and by.foe: return
	var who := kin(u.id)
	_each(_counts_fell.bind(who, u.at))

static func _counts_fell(q: Dictionary, i: int, t: Dictionary, who: String, at: Vector3) -> void:
	if t.kind == "kill" or t.kind == "boss":
		if who in _list(t.of) and (not t.has("at") or within(str(t.at), at, 40.0)): _step(q, i)
	elif t.kind == "gather" and who in t.get("from", []):
		if randf() < float(t.chance) + 0.2 * int(q.dry[i]):      # never long without
			q.dry[i] = 0
			found(q, i, at)
		else: q.dry[i] = int(q.dry[i]) + 1

## One of a quest's things is his.
static func found(q: Dictionary, i: int, at: Vector3) -> void:
	var t: Dictionary = row(q.id).tasks[i]
	var th := thing(t.of)
	if Ui.it: Ui.got(th.get("name", t.of), th.get("icon", ""), 1, "quest")
	Finds.flies(at, Color(str(th.get("glow", "#ffe9a0"))))
	_step(q, i)

static func within(id: String, at: Vector3, more := 0.0) -> bool:
	var p := place(id)
	return not p.is_empty() and Vector2(at.x - float(p.x), at.z - float(p.z)).length() < float(p.r) + more

## What he has in his bag, for tasks of the kind "have": it must still be there until it is used for the deed that follows, or handed over.
static func _bag() -> void:
	for q: Dictionary in log.duplicate():
		var T: Array = row(q.id).tasks
		var used := T.any(func(t: Dictionary) -> bool: return t.kind == "do") and range(T.size()).all(func(i: int) -> bool: return T[i].kind != "do" or int(q.counts[i]) >= int(T[i].n))
		if used: continue
		for i in T.size():
			if T[i].kind != "have": continue
			var n := mini(int(T[i].n), Sheet.count(T[i].of))
			if n > int(q.counts[i]): _step(q, i, n - int(q.counts[i]))
			elif n < int(q.counts[i]):
				q.counts[i] = n
				q.ready = false
				_stale = true
				Bus.it.quest.emit(q.id, "step")

## He has done something: wear learn talent mount bounty craft scroll light dawn meet.
static func did(what: String, id := "") -> void:
	_each(func(q: Dictionary, i: int, t: Dictionary) -> void:
		if t.kind != "do" or t.of != what or t.has("what") and mine(t.what) != id: return
		if what == "craft":      # what he had for it went into it
			var T: Array = row(q.id).tasks
			for k in T.size(): if T[k].kind == "have": q.counts[k] = int(T[k].n)
		_step(q, i))

## What may be so already when he is asked for it: a talent chosen, a skill learnt before.
static func _settle() -> void:
	_each(_has_it)
	_bag()
	for q: Dictionary in log.duplicate(): _ready(q)

static func _has_it(q: Dictionary, i: int, t: Dictionary) -> void:
	if t.kind != "do": return
	var so := false
	if t.of == "talent": so = Sheet.points.values().any(func(p: Variant) -> bool: return int(p) > 0)
	elif t.of == "learn": so = Sheet.known.has(mine(t.what)) if t.has("what") else Sheet.known.keys().any(func(a: String) -> bool: return first_level(a) > 1)
	elif t.of in ["light", "dawn"]: so = DawnScene.has_it()      # the quest given back after the dragon had come: it does not come twice
	if so: _step(q, i)

## The level at which an ability can be learnt first.
static func first_level(a: String) -> int:
	var ranks: Variant = Rules.ability(a).get("ranks", [])
	return int(ranks[0].get("level", 1)) if ranks is Array and ranks.size() and ranks[0] is Dictionary else 1

## He speaks with somebody: what that one answers for a quest's sake, or "".
static func spoken(who: String) -> String:
	var said := [""]
	_each(func(q: Dictionary, i: int, t: Dictionary) -> void:
		if t.kind != "talk" or mine(t.of) != who or who == ender(q.id): return
		if t.has("says"): said[0] = str(t.says)
		_step(q, i))
	return said[0]

static func tick(dt: float, at: Vector3) -> void:
	_look -= dt
	if _look > 0.0: return
	_look = 0.25
	_each(func(q: Dictionary, i: int, t: Dictionary) -> void:
		if t.kind != "reach": return
		var p := place(t.of)
		if p and Vector2(at.x - float(p.x), at.z - float(p.z)).length() < float(t.get("r", p.r)):
			Finds.shines(at)
			_step(q, i))

## Whether some quest of his still wants this mob (its plate may show it).
static func wants(mob: String) -> bool:
	var who := kin(mob)
	for q in log:
		if q.ready: continue
		var T: Array = row(q.id).tasks
		for i in T.size(): if int(q.counts[i]) < int(T[i].n) and (who in T[i].get("from", []) or T[i].kind in ["kill", "boss"] and who in _list(T[i].of)): return true
	return false

## How many of the eight pieces he carries.
static func fragments() -> int: return table().keys().reduce(func(n: int, id: String) -> int: return maxi(n, int(table()[id].get("fragment", 0))) if done.has(id) else n, 0)

# ---- for tests (src/shot.gd) ----

## quest <id>: taken, with all that must go before it done; quest <id> ready; quest <id> done; quest <id> <n>: the n-th task (from 0) goes one on.
static func test(id: String, how := "") -> void:
	for a: String in row(id).get("after", []): if not done.has(a): test(a, "done")
	if entry(id).is_empty() and not done.has(id):
		if Sheet.level < first(id): Sheet.set_level(first(id))
		take(id)
	var q := entry(id)
	if q.is_empty(): return
	if how.is_valid_int(): _step(q, int(how))
	elif how:
		for i: int in q.counts.size(): _step(q, i, 9999)
		if how == "done": finish(id, 0)

# ---- for the maps ----

static func marks() -> Array:                                ## [{"at", "r", "kind": "!"/"?"/"area", "id", "dim", "words"}]
	if not _stale: return _marks
	_stale = false
	_marks = []
	var seen := {}
	for id: String in table():
		var s := state(id)
		if s == "open" or soon(id):
			var g := giver(id)
			var at: Variant = Folk.place(g)
			if at == null or seen.get(g, "") == "open": continue
			if seen.has(g):
				if s != "open": continue
				_marks = _marks.filter(func(m: Dictionary) -> bool: return m.get("who", "") != g)
			seen[g] = s if s else "soon"
			_marks.append({"at": at, "r": 0.0, "kind": "!", "id": id, "dim": s != "open", "who": g, "words": row(id).name})
	for q in log:
		var r := row(q.id)
		if q.ready:
			var at: Variant = Folk.place(ender(q.id))
			if at != null: _marks.append({"at": at, "r": 0.0, "kind": "?", "id": q.id, "dim": false, "words": r.name})
			continue
		for i: int in r.tasks.size():
			if int(q.counts[i]) < int(r.tasks[i].n): _marks.append_array(_where(q.id, r.tasks[i]))
	return _marks

static func _where(id: String, t: Dictionary) -> Array:
	var o := []
	if t.kind == "talk":
		var at: Variant = Folk.place(mine(t.of))
		if at != null: o.append({"at": at, "r": 0.0, "kind": "?", "id": id, "dim": true, "words": keyed(t.words)})
		return o
	if t.kind == "do":
		var by: Variant = Folk.place(mine(t.get("by", "")))
		if t.has("at"): o.append({"at": Vector3(place(str(t.at)).x, 0, place(str(t.at)).z), "r": float(place(str(t.at)).r), "kind": "area", "id": id, "dim": false, "words": keyed(t.words)})
		elif by != null: o.append({"at": by, "r": 0.0, "kind": "?", "id": id, "dim": true, "words": keyed(t.words)})
		return o
	if t.kind == "have" and t.has("by"):
		var seller: Variant = Folk.place(mine(t.by))
		if seller != null: o.append({"at": seller, "r": 0.0, "kind": "?", "id": id, "dim": true, "words": keyed(t.words)})
		return o
	var l: Array = [place(str(t.at))] if t.has("at") else [place(str(t.of))] if t.kind == "reach" else homes(t.get("from", _list(t.of)), int(row(id).get("level", 99)))
	for p: Dictionary in l: if p: o.append({"at": Vector3(p.x, 0, p.z), "r": float(p.r), "kind": "area", "id": id, "dim": false, "words": keyed(t.words)})
	return o

## The areas where these live: those where they are no stronger than the quest, if there are any.
static func homes(mobs: Array, level := 99) -> Array:
	var all := Zones.areas().filter(func(a: Dictionary) -> bool: return a.get("boss", "") in mobs or (a.get("mobs", []) as Array).any(func(m: Dictionary) -> bool: return m.id in mobs))
	var fit := all.filter(func(a: Dictionary) -> bool: return a.get("boss", "") in mobs or (a.get("mobs", []) as Array).any(func(m: Dictionary) -> bool: return m.id in mobs and int(m.get("levels", [1])[0]) <= level))
	return fit if fit else all

## "Open your bag (<bag>)" with the key it lies on: "Open your bag (B)". Which acts there are: Ui.KEYS and Hands.KEYS.
static func keyed(t: String) -> String:
	while "(<" in t:
		var n := t.get_slice("(<", 1).get_slice(">)", 0)
		var k := Ui.key_of(n)
		t = t.replace(" (<%s>)" % n, " (%s)" % k if k else "")
	return t
