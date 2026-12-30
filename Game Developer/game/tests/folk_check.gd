extends SceneTree
## The people and the quests tried without the game: everybody and everything a quest names is there, every level has quests open, and a warrior and a magician can do all of them in order, by events alone. Owner: Dale.
##   godot --headless --path game --script res://tests/folk_check.gd        (sh tools/folk.sh)
## A line with !! is a fault; the last line says how many; it ends with 1 if there is one.

var faults := 0
var tried := 0
func want(ok: bool, what: String) -> bool:
	tried += 1
	if not ok:
		faults += 1
		print("!! ", what)
	return ok

func _init() -> void: _all.call_deferred()

func _all() -> void:
	_people()
	_passers()
	_quests()
	_ways()
	for c: String in ["warrior", "magician"]:
		_book(c)
		_through(c)
	_bounties()
	_stalls()
	_save()
	print("FOLK: %d tried, %d faults" % [tried, faults])
	quit(1 if faults else 0)

func _start(c: String, l := 1) -> void:
	Folk._of = {}
	for r: Dictionary in Data.table("npcs").people: Folk._of[r.id] = r
	Quests.start()
	Trade.start()
	Sheet.make("Testling", c, {})
	if l > 1: Sheet.set_level(l)

func _npc(id: String) -> bool: return Folk._of.has(id)
func _each_of(v: Variant) -> Array: return v.values() if v is Dictionary else v if v is Array else [v]

# ---------------------------------------------------------------- who and what there is

func _people() -> void:
	var N := Data.table("npcs")
	var seen := {}
	for r: Dictionary in N.people:
		want(not seen.has(r.id), "%s is there once" % r.id)
		seen[r.id] = true
		want(not Zones.one(r.hub).is_empty(), "%s lives in a hub: %s" % [r.id, r.hub])
		want((N.stand_ins as Dictionary).has(str(r.model).trim_prefix("folk/")), "%s has clothes: %s" % [r.id, r.model])
		if "sell" in r.does: want(Data.table("shops").has(r.get("shop", "")), "%s has a stall: %s" % [r.id, r.get("shop", "")])
		if "train" in r.does: want(r.get("cls", "") in ["warrior", "magician"] and int(r.get("upto", 0)) > 0, "%s teaches somebody" % r.id)
		want(not (r.get("say", []) as Array).is_empty(), "%s has something to say" % r.id)
	for h: Dictionary in Zones.hubs():
		var here: Array = N.people.filter(func(r: Dictionary) -> bool: return r.hub == h.id)
		for d: String in ["inn", "sell"]: want(here.any(func(r: Dictionary) -> bool: return d in r.does), "%s has somebody for %s" % [h.id, d])
		var top := int(Zones.one(h.zone).get("levels", [1, 60])[1])
		for c: String in ["warrior", "magician"]:
			var most: int = here.reduce(func(m: int, r: Dictionary) -> int: return maxi(m, int(r.upto)) if "train" in r.does and r.cls == c else m, 0)
			want(most >= mini(top, 60) or most >= 8 and h.id == "hearthglade", "%s teaches a %s to the zone's end (%d of %d)" % [h.id, c, most, top])
		want(N.waystones.has(h.id), "%s has a waystone" % h.id)

## Who has somewhere to go: six in a town, one round each, no two alike.
func _passers() -> void:
	var P := Data.table("passers")
	var kinds := {"person": true, "stone": true}
	for k: String in Streets.KINDS: kinds[Streets.KINDS[k][0]] = true
	var rows := {}
	for r: Dictionary in P.people:
		want(not rows.has(r.id), "%s is there once" % r.id)
		want(P.towns.has(r.town) and P.towns[r.town].get("hub", r.town) == r.hub, "%s goes about in a town: %s" % [r.id, r.town])
		want(Models.has(r.model), "%s has a figure: %s" % [r.id, r.model])
		want((r.say as Array).size() == 3, "%s has three lines" % r.id)
		if r.has("mate"): want(rows.has(r.mate) and rows[r.mate].town == r.town and not rows[r.mate].has("mate"), "%s walks beside one who leads: %s" % [r.id, r.mate])
		else:
			want((r.goes as Array).size() in [2, 3, 4], "%s has two to four places" % r.id)
			for g: String in r.goes: want(kinds.has(g), "%s goes to what there is: %s" % [r.id, g])
		for o: Dictionary in rows.values() + Data.table("npcs").people: if o.hub == r.hub and o.model == r.model: want(o.get("tint", "") != r.tint, "%s is no twin of %s" % [r.id, o.id])
		rows[r.id] = r
	for t: String in P.towns:
		var here: Array = rows.values().filter(func(r: Dictionary) -> bool: return r.town == t)
		want(here.size() >= 6, "six go about in %s" % t)
		want(here.any(func(r: Dictionary) -> bool: return r.has("mate")), "two of them together in %s" % t)
		want(absi(here.filter(func(r: Dictionary) -> bool: return r.get("stays", false)).size() * 2 - here.size()) <= 2, "about half of %s stays by night" % t)

func _quests() -> void:
	var T := Quests.table()
	for r: Dictionary in Data.table("npcs").people: Folk._of[r.id] = r
	var frag := []
	for id: String in T:
		var r: Dictionary = T[id]
		for t: String in [r.say, r.wait, r.done] + (r.tasks as Array).map(func(t: Dictionary) -> String: return t.words): want(not "<" in Quests.keyed(t) and not "()" in Quests.keyed(t), "%s: its keys can be said: %s" % [id, t])
		for who: String in _each_of(r.giver) + _each_of(r.ender): want(_npc(who), "%s: %s lives" % [id, who])
		for a: String in r.after: want(T.has(a) and int(T[a].level) <= int(r.level), "%s comes after %s, which is there and not harder" % [id, a])
		var z := Zones.one(r.zone)
		want(r.zone == "crownlands" or z and int(r.level) >= int(z.levels[0]) - 1 and int(r.level) <= int(z.levels[1]) + 1, "%s is of its zone's levels" % id)
		if r.has("fragment"): frag.append(int(r.fragment))
		for t: Dictionary in r.tasks:
			var where := "%s, \"%s\"" % [id, t.words]
			if t.has("at"): want(not Quests.place(t.at).is_empty(), "%s: there is a place %s" % [where, t.at])
			match t.kind:
				"kill", "boss", "gather":
					var mobs: Array = _each_of(t.of) if t.kind != "gather" else t.get("from", [])
					for m: String in mobs:
						want(Data.table("mobs").has(m) or Data.table("bosses").has(m), "%s: there is a %s" % [where, m])
						var h := Quests.homes([m])
						want(not h.is_empty(), "%s: %s lives somewhere" % [where, m])
						if t.has("at") and t.kind != "gather": want(h.any(func(a: Dictionary) -> bool: return a.id == t.at), "%s: %s lives in %s" % [where, m, t.at])
					if t.kind == "gather":
						want(not Quests.thing(t.of).is_empty(), "%s: there is a %s" % [where, t.of])
						want(t.has("at") or not mobs.is_empty() and t.has("chance"), "%s: it is to be had" % where)
				"talk": for who: String in _each_of(t.of): want(_npc(who), "%s: %s lives" % [where, who])
				"reach": want(not Quests.place(t.of).is_empty(), "%s: there is a place %s" % [where, t.of])
				"do": want(t.of in ["wear", "learn", "talent", "mount", "bounty"], "%s: a deed" % where)
				_: want(false, "%s: a kind of task (%s)" % [where, t.kind])
		for k: String in ["pick", "gift", "with"]:
			for s: Dictionary in r.get(k, []):
				for c: String in ["warrior", "magician"]:
					Sheet.cls = c
					var i := Quests.make(s, id)
					want(i.kind != "material" and int(i.level) <= int(r.level) + 1, "%s gives a %s a true thing he can use: %s (%d)" % [id, c, i.name, i.level])
	frag.sort()
	want(frag == [1, 2, 3, 4, 5, 6, 7, 8], "eight pieces, each once: %s" % str(frag))

# ---------------------------------------------------------------- all of it, in order

func _fell(id: String, at: Dictionary, l: int) -> void:
	var u := Unit.new()
	u.id = id
	u.name = id
	u.foe = true
	u.level = l
	u.at = Vector3(at.x, 0, at.z)
	Bus.it.felled.emit(u, null)

## Does one task as the game would tell of it; gives how many fell.
func _do(id: String, i: int) -> int:
	var t: Dictionary = Quests.row(id).tasks[i]
	var l := int(Quests.row(id).level)
	var n := 0
	var open := func() -> bool: return not Quests.entry(id).is_empty() and int(Quests.entry(id).counts[i]) < int(t.n)
	match t.kind:
		"kill", "boss":
			var m: String = _each_of(t.of)[0]
			var where: Dictionary = Quests.place(t.at) if t.has("at") else Quests.homes([m])[0]
			while open.call() and n < 200:
				_fell(m, where, l)
				n += 1
		"gather":
			if t.has("at") and t.get("from", []).is_empty(): while open.call(): Quests.found(Quests.entry(id), i, Vector3.ZERO)
			else:
				var m: String = t.from[0]
				while open.call() and n < 400:
					_fell(m, Quests.homes([m])[0], l)
					n += 1
		"reach":
			var p := Quests.place(t.of)
			Quests.tick(1.0, Vector3(p.x, 0, p.z))
		"talk": Quests.spoken(Quests.mine(t.of))
		"do":
			match t.of:
				"wear": for b in Sheet.bag.size(): if not Sheet.bag[b].is_empty() and Sheet.bag[b].item.slot and Sheet.why_not(Sheet.bag[b].item) == "" and open.call(): Sheet.wear(b)
				"learn": for q: Dictionary in Sheet.can_learn(60): if q.ok and open.call() and (not t.has("what") or Quests.mine(t.what) == q.id): Sheet.learn(q.id, int(q.rank))
				"talent": for tr: String in Talents.rows(): if open.call(): Sheet.put_talent(tr)
				"mount": Bus.it.mounted.emit(str(t.get("what", "mount_moonstag")))
				"bounty":
					var hub: String = Folk._of[Quests.giver(id)].hub
					var l2 := Bounties.list(hub)
					if want(not l2.is_empty(), "%s: there is a bounty to be had in %s" % [id, hub]): n += _whole(l2[0])
	return n

func _whole(id: String) -> int:
	var n := 0
	Quests.take(id)
	if not want(Quests.state(id) in ["taken", "ready"], "%s can be taken" % id): return 0
	for i: int in Quests.row(id).tasks.size(): n += _do(id, i)
	if want(Quests.state(id) == "ready", "%s can be done: %s" % [id, str(Quests.entry(id))]):
		Quests.finish(id, 0)
		want(Quests.state(id) != "ready" or id.begins_with("b."), "%s can be handed in" % id)
		for b in Sheet.bag.size(): if not Sheet.bag[b].is_empty() and Sheet.bag[b].item.slot: Sheet.bag[b] = {}      # nobody's bag is full here
	return n

func _through(c: String) -> void:
	_start(c)
	var line := []
	var had := {}
	var order := []
	var idle := {}           # level: mobs he had to fell besides
	while Sheet.level < 60:
		var l := Sheet.level
		var open := Quests.table().keys().filter(func(id: String) -> bool: return Quests.state(id) == "open")
		had[l] = maxi(int(had.get(l, 0)), open.size())
		open.sort_custom(func(a: String, b: String) -> bool: return int(Quests.row(a).level) < int(Quests.row(b).level))
		if open.is_empty():
			idle[l] = int(idle.get(l, 0)) + 1
			Sheet.gain_xp(maxi(1, Rules.xp_for(l, l)))
			continue
		order.append(open[0])
		_whole(open[0])
	Sheet.set_level(60)
	for i in 200:
		var open := Quests.table().keys().filter(func(id: String) -> bool: return Quests.state(id) == "open")
		if open.is_empty(): break
		order.append(open[0])
		_whole(open[0])
	var left := Quests.table().keys().filter(func(id: String) -> bool: return not Quests.done.has(id))
	want(left.is_empty(), "%s: every quest can be done, left are %s" % [c, str(left)])
	want(Quests.fragments() == 8, "%s: he has all eight pieces" % c)
	for l in range(1, 60):      # quests that are open somewhere at each level, if he does each as it comes
		var there := Quests.table().values().any(func(r: Dictionary) -> bool: return int(r.level) - Quests.EARLY <= l and int(r.level) >= l - 2)
		want(there, "level %d has a quest of its own" % l)
	var many := 0
	for l: int in idle: many += int(idle[l])
	print("%s: %d quests in order; besides them he fells %d mobs up to 60: %s" % [c, order.size(), many, str(idle)])

# ---------------------------------------------------------------- no boss in the way, and never an empty book (Roland, GD, 2026-12-30)

func _land(who: String) -> String: return str(Zones.one(str(Folk._of[who].hub)).zone)
func _begins(zone: String) -> int: return int(Zones.one(zone).levels[0])

## The first boss that stands behind a quest, however deep; "" if there is none.
func _boss_behind(id: String, seen := {}) -> String:
	if seen.has(id): return ""
	seen[id] = true
	if Quests.hard(id): return id
	for a: String in Quests.row(id).after:
		var b := _boss_behind(a, seen)
		if b: return b
	return ""

## A way onward: a quest that sends him to somebody in a land of higher level. None hangs on a boss, and it is open before that land's own first level is reached.
func _ways() -> void:
	var led := {}
	for id: String in Quests.table():
		var r := Quests.row(id)
		if Quests.hard(id):
			want(Quests.first(id) >= int(r.level), "%s is a boss's, and nobody is sent to him before his level (%d, from %d)" % [id, int(r.level), Quests.first(id)])
			want(Quests.HARD in Quests.card(id).say, "%s says that it is a hard one" % id)
			for o: String in Quests.table():
				var q := Quests.row(o)
				if q.tasks.any(func(t: Dictionary) -> bool: return t.kind in ["kill", "gather"]) and not Quests.hard(o) and absi(int(q.level) - int(r.level)) <= 1: want(float(r.coins) >= 1.2 * float(q.coins), "%s pays better than %s (%s, %s)" % [id, o, str(r.coins), str(q.coins)])
		for i: int in _each_of(r.giver).size():
			var from := _land(_each_of(r.giver)[i])
			var to := _land(_each_of(r.ender)[mini(i, _each_of(r.ender).size() - 1)])
			if from == to or _begins(to) <= _begins(from): continue
			led[to] = true
			var b := _boss_behind(id)
			want(b == "", "the way from %s to %s, %s, hangs on no boss: it hangs on %s" % [from, to, id, b])
			want(Quests.first(id) <= _begins(to), "%s is given before he is ready for %s" % [id, to])
	for z: Dictionary in Zones.zones(): want(led.has(z.id) or int(z.levels[0]) == 1, "somebody sends him to %s" % z.id)

## One who does each quest as it comes, the easiest first, and never goes to a boss: at every level he comes to, two stand open at once somewhere he has been sent. Between them he fells what is of his level.
const BOOK := 2
func _book(c: String) -> void:
	_start(c)
	var been := {"sunblossom": true}
	var most := {}
	var at := {}
	while true:
		var l := Sheet.level
		var open := Quests.table().keys().filter(func(id: String) -> bool: return Quests.state(id) == "open" and not Quests.hard(id) and been.has(_land(Quests.giver(id))))
		if open.size() > int(most.get(l, 0)):
			most[l] = open.size()
			at[l] = open
		if open.is_empty():
			if l >= 60: break
			Sheet.gain_xp(maxi(1, Rules.xp_for(l, l)))
			continue
		open.sort_custom(func(a: String, b: String) -> bool: return int(Quests.row(a).level) < int(Quests.row(b).level))
		var n := _whole(open[0])
		been[_land(Quests.ender(open[0]))] = true
		if n and Sheet.level < 60: Sheet.gain_xp(n * Rules.xp_for(int(Quests.row(open[0]).level), Sheet.level))
	var line := ""
	for l in range(1, 61):
		line += " %d:%d" % [l, int(most.get(l, 0))]
		want(int(most.get(l, 0)) >= BOOK, "%s of level %d: at least %d quests open that are no boss's, there are %d %s" % [c, l, BOOK, int(most.get(l, 0)), str(at.get(l, []))])
	print("%s, never at a boss, had open at once, level by level:%s" % [c, line])

func _bounties() -> void:
	_start("warrior", 20)
	for h: Dictionary in Zones.hubs():
		if int(Zones.one(h.zone).get("levels", [1, 60])[1]) < 20 and h.zone != "crownlands": continue
		for l: int in [20, 33, 47, 60]:
			Sheet.set_level(l)
			var L := Bounties.list(h.id)
			for id: String in L:
				var r := Bounties.row(id)
				want(not r.is_empty() and Folk._of.has(r.giver), "%s is a true bounty" % id)
				want(str(r.say).length() > 10 and not (str(r.say) + str(r.name) + str(r.tasks[0].words)).contains("%"), "%s has its words" % id)
			if L:
				var was := Quests.xp(L[0])
				_whole(L[0])
				want(Bounties.list(h.id).size() == L.size() and not L[0] in Bounties.list(h.id), "%s: another hangs there when one is done" % h.id)
				want(was > 0, "%s pays" % L[0])
	var today := Bounties.list("aurenhal")
	want(today.size() >= 3, "Aurenhal's board has bounties: %s" % str(today))

func _stalls() -> void:
	for c: String in ["warrior", "magician"]:
		for l: int in [1, 9, 24, 41, 60]:
			_start(c, l)
			Sheet.gain_coins(1000000)
			for r: Dictionary in Data.table("npcs").people:
				if not "sell" in r.does: continue
				var W := Trade.wares(Data.table("shops")[r.shop])
				want(not W.is_empty() or Data.table("shops")[r.shop].has("for"), "%s has something for a %s of %d" % [r.id, c, l])
				for w: Dictionary in W: want(int(w.cost) > int(w.item.worth) and w.item.kind != "material", "%s asks more than he pays: %s" % [r.id, w.item.id])
	Trade.now = {"npc": "", "sells": Trade.wares(Data.table("shops").camp), "back": Trade.back}
	var had := Sheet.coins
	want(Trade.buy(0) == "" and Sheet.coins < had, "he can buy")
	var place := -1
	for b in Sheet.bag.size(): if not Sheet.bag[b].is_empty() and Sheet.bag[b].item.id == Trade.now.sells[0].item.id: place = b
	had = Sheet.coins
	want(Trade.sell(place, 1) == "" and Sheet.coins > had, "he can sell")
	want(Trade.back.size() == 1 and Trade.buy_back(0) == "" and Sheet.coins == had and Trade.back.is_empty(), "he can have it back for the same")

func _save() -> void:
	_start("warrior")
	_whole("sb_awake")
	Quests.take("sb_drops")
	_fell("green_slime", Zones.one("dewdrop_glade"), 1)
	var s := JSON.stringify(Quests._give())
	Quests.start()
	want(Quests.log.is_empty() and Quests.done.is_empty(), "a new game knows no quests")
	Quests._take(JSON.parse_string(s))
	want(Quests.state("sb_awake") == "done" and Quests.state("sb_drops") == "taken" and int(Quests.entry("sb_drops").counts[0]) == 1, "a saved game knows them: %s" % s)
