extends "res://tests/life.gd"
## How often a place fells him, and why: Norm's own player (life.gd, nothing of it changed) hunts in one area, each tree by itself, at the level of the place.
##     sh tools/run.sh bot=camp_falls area=scarab_dunes as=24 trees=warlord,berserker,guardian fights=60 kinds=1        lay=1: only how its groups stand (list=1: each by itself)      rare=1: the rare one is there all the time, and what woke it is told
## For each tree: kills, falls, how many were at him at once, and in how many fights somebody of a second group joined. Owner: Curt.

var tally := {}          ## most at him at once -> [fights, falls]
var two := 0             ## fights with some of two groups at him at once
var _packs := 1
var _awake := false
var _st := ""
var _why := ""
var _since := 0.0
var woke := {}           ## what brought the rare one on him -> how often

func play() -> void:
	var id := str(Main.args.get("area", "scarab_dunes"))
	var level := int(Main.args.get("as", "24"))
	var row: Dictionary = Zones.areas().filter(func(a: Dictionary) -> bool: return a.id == id)[0]
	Save.began = true
	Sheet.make("Wanderer", "warrior", {})
	Sheet.set_level(level)
	await tp(row.x, row.z)
	await until(func() -> bool: return Camps.all[id].made, 20.0)
	_lies(id)
	if Main.args.has("list"):
		_lists(id)
		return
	if Main.args.has("lay"):
		await _rares()
		return
	Bus.it.felled.connect(_felled)
	Bus.it.hit.connect(_hurt)
	Bus.it.hit.connect(_counts)
	Bus.it.hit.connect(_struck)
	Bus.it.aura_on.connect(func(b: Unit, x: Dictionary) -> void:
		if b is Mob and b.rank == "rare" and not _awake and _why == "": _why = "%s leapt onto it" % x.get("id", "?"))
	Trial.watches = true
	for t: String in str(Main.args.get("trees", "warlord,berserker,guardian")).split(","):
		await _anew(t, level)
		only = row
		tally = {}
		two = 0
		var fell := falls
		await _tastes(level, int(Main.args.get("fights", "60")))
		var most := tally.keys()
		most.sort()
		say("| %s | %d | %d kills | %d falls | %.1f s, %.0f %% a fight | at once: %s | of two groups %d of %d |" % [t, level, kills, falls - fell, sums[1] / maxf(1.0, sums[0]), sums[2] / maxf(1.0, sums[0]) * 100.0, ", ".join(most.map(func(k: int) -> String: return "%d: %d (%d fell)" % [k, tally[k][0], tally[k][1]])), two, sums[0]])
		if Main.args.has("rare"): say("   the rare one was woken: %s" % woke)
		woke = {}
		if Main.args.has("kinds"): _kinds()

func _hunt() -> void:
	var was := int(sums[0])
	var fell := falls
	_packs = 1
	many = 0
	await super()
	if int(sums[0]) == was: return
	var q: Array = tally.get_or_add(many, [0, 0])
	q[0] += 1
	q[1] += falls - fell
	if _packs > 1: two += 1

func step(n := 1) -> void:
	await super(n)
	if Main.args.has("rare") and only: _rare()

## The rare one: always there, every two minutes somewhere else; and how it came to turn on him.
func _rare() -> void:
	var A: Dictionary = Camps.all[only.id]
	var R: Dictionary = Camps.rare_now(only.id)
	var m := R.get("mob") as Mob
	if m == null or not is_instance_valid(m) or m.dead:
		_awake = false
		_st = ""
		return
	if m.st != _st:
		if m.st == "warn": _why = "it saw him from %.1f m" % m.far(Combat.hero)
		_st = m.st
	if m.in_fight and not _awake:
		var why := _why if _why else "called by another"
		var k := why.get_slice(" from", 0)
		woke[k] = int(woke.get(k, 0)) + 1
		say("   the rare one turns on him: %s; it is %s, %.1f m off, %.1f m from its place; he goes for %s, %.1f m from it" % [why, m.st, m.far(Combat.hero), Vector2(m.at.x - R.x, m.at.z - R.z).length(), Combat.target.id if Combat.target else "nobody", Combat.target.far(m) if Combat.target else 0.0])
	_awake = m.in_fight
	if not _awake: _why = "" if m.st != "warn" else _why
	if played - _since > 120.0 and not m.in_fight and m.far(Combat.hero) > 40.0:
		_since = played
		A.places.erase(R)
		A.rare = {}
		Mobs.remove(m)

func _struck(a: Unit, b: Unit, n: float, h: Dictionary) -> void:
	if b is Mob and b.rank == "rare" and not _awake and not _why.begins_with("struck"): _why = "struck by %s's %s" % ["him" if a == Combat.hero else a.id if a else "nobody", h.get("id", "?")]

func _counts(_a: Unit, b: Unit, _n: float, _h: Dictionary) -> void:
	if b != Combat.hero: return
	var of := []
	for u in Mobs.list:
		var m := u as Mob
		if m == null or m.dead or not m.in_fight or m.far(Combat.hero) > 30.0 or not m.spot_.has("pack"): continue
		if not of.any(func(p: Array) -> bool: return is_same(p, m.spot_.pack)): of.append(m.spot_.pack)
	_packs = maxi(_packs, of.size())

## Every rare one: does it stand there, on ground of its own, and how far from the nearest of the others?
func _rares() -> void:
	for a: Dictionary in Zones.areas():
		if a.get("rare", {}).is_empty(): continue
		await tp(a.x, a.z)
		await until(func() -> bool: return Camps.all[a.id].made, 20.0)
		var near: Array[float] = []
		for i in 12:
			var R: Dictionary = Camps.rare_now(a.id)
			var least_ := INF
			for q: Dictionary in Camps.all[a.id].places: if q != R: least_ = minf(least_, Vector2(q.x - R.x, q.z - R.z).length())
			near.append(least_)
			if i == 11: break
			Camps.all[a.id].places.erase(R)
			Camps.all[a.id].rare = {}
		near.sort()
		var L: Dictionary = Camps.all[a.id].rare
		await tp(L.x, L.z + 45.0)
		var there := await until(func() -> bool: return L.mob is Mob and is_instance_valid(L.mob), 12.0)
		want(there, "%s stands in %s" % [a.rare.id, a.id])
		say("      %s, the nearest of the others, twelve times: least %.0f m, half under %.0f, most %.0f; without ground of its own %d times" % [a.rare.id, near[0], near[6], near[11], near.filter(func(n: float) -> bool: return n < Camps.OWN).size()])

## list=1: each group by itself: who, of what level, where, how far from the road, and how far the next group is.
func _lists(id: String) -> void:
	var L: Array = Camps.all[id].places
	for p: Dictionary in L:
		if not is_same(p.pack[0], p): continue
		var least_ := INF
		for q: Dictionary in L: if not is_same(q.pack, p.pack): least_ = minf(least_, Vector2(q.x - p.x, q.z - p.z).length())
		say("   (%.0f, %.0f) %s; road %.0f m, next group %.0f m, water %.1f" % [p.x, p.z, ", ".join(p.pack.map(func(q: Dictionary) -> String: return "%s %d%s" % [q.id, q.level, " " + q.rank if q.rank else ""])), Camps.road(p.x, p.z), least_, maxf(0.0, World.water(p.x, p.z) - World.height(p.x, p.z))])

## How its groups stand: how many of each size, the way to the nearest beast of another group, and which of them stand at a road.
func _lies(id: String) -> void:
	var L: Array = Camps.all[id].places
	var of := {}
	var near: Array[float] = []
	var by_road := {}
	for p: Dictionary in L:
		var n: int = p.pack.size()
		if is_same(p.pack[0], p):
			of[n] = int(of.get(n, 0)) + 1
			if Camps.road(p.x, p.z) < 40.0: by_road[n] = int(by_road.get(n, 0)) + 1
		var least_ := INF
		for q: Dictionary in L: if not is_same(q.pack, p.pack): least_ = minf(least_, Vector2(q.x - p.x, q.z - p.z).length())
		near.append(least_)
	near.sort()
	say("%s: %d beasts, groups by size %s, within 40 m of a road %s; to the nearest of another group: least %.0f m, a tenth under %.0f, half under %.0f" % [id, L.size(), of, by_road, near[0], near[near.size() / 10], near[near.size() / 2]])
