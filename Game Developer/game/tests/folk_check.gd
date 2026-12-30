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
	_sunken()
	_points()
	_offers()
	_stalls()
	_towns()
	_haves()
	_save()
	print("FOLK: %d tried, %d faults" % [tried, faults])
	quit(1 if faults else 0)

func _start(c: String, l := 1) -> void:
	Folk._of = {}
	for r: Dictionary in Data.table("npcs").people: Folk._of[r.id] = r
	Mounts.owned = {}
	Quests.start()
	Trade.start()
	Sheet.make("Testling", c, {})
	if l > 1: Sheet.set_level(l)

func _npc(id: String) -> bool: return Folk._of.has(id)
func _sells(who: String, what: String) -> bool: return _npc(who) and what in Data.table("shops").get(Folk._of[who].get("shop", ""), {}).get("sells", [])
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
				"do":
					want(t.of in ["wear", "learn", "talent", "mount", "bounty", "craft", "scroll", "light", "dawn", "meet"], "%s: a deed" % where)
					if t.of == "light": want(t.what in DawnScene.SMALL and Rules.abilities("magician").any(func(a: String) -> bool: return Rules.ability(a).get("school", "") == t.what and Quests.first_level(a) <= int(r.level)), "%s: he has a spell of %s by then" % [where, str(t.what)])
					if t.of in ["craft", "scroll"]: want(_npc(str(t.get("by", ""))) and Folk._of[t.by].has("craft"), "%s: somebody does it with him" % where)
					if t.of == "craft":      # the piece has a name (Ross's find 39: a shield did for gloves), its maker makes it for this class, and out of what the quest asks for, no more and no less
						want(t.has("what") and t.what in Craft.ids(Folk._of[t.by].craft) and Items.make(t.what).cls == r.get("cls", ""), "%s: %s makes %s" % [where, t.by, str(t.get("what", "nothing by name"))])
						var asked := {}
						for q: Dictionary in r.tasks: if q.kind == "have": asked[q.of] = int(q.n)
						var goes := {}
						if t.has("what"): for q: Dictionary in Craft.needs(t.what): goes[q.id] = int(q.n)
						want(asked == goes, "%s: it is made of %s, he is asked for %s" % [where, str(goes), str(asked)])
					if t.of == "meet": want(Mounts.ALL.has(t.what) and r.get("brings", "") == t.what and r.get("waits", "") == t.at and int(r.level) == int(Mounts.row(t.what).level) and Quests.first(id) == int(r.level) and r.has("letter") and r.after.is_empty() and not Quests.hard(id), "%s: %s comes to everybody at its level, by a letter" % [where, t.what])
				"have":
					if t.has("by"): want(_sells(t.by, t.of), "%s: %s sells it" % [where, t.by])
					want(Items.make(t.of).kind == "material" and Items.make(t.of).name in str(t.words) or str(t.words).contains(str(Items.make(t.of).name).left(8)), "%s: it is a %s, and is called so" % [where, Items.make(t.of).name])
					for m: String in t.get("from", []):
						want((Loot.of(m).get("things", []) as Array).any(func(q: Dictionary) -> bool: return q.id == t.of), "%s: a %s carries it" % [where, m])
						if t.has("at"): want(m not in t.from or not Quests.homes([m]).is_empty(), "%s: %s lives somewhere" % [where, m])
					if t.has("at"): want((Quests.place(t.at).get("mobs", []) as Array).any(func(q: Dictionary) -> bool: return q.id in t.from), "%s: who carries it lives there" % where)
					var best := 0.0      # Vera's walk: six scales of wyverns two thousand metres away and far under her level
					for m: String in t.get("from", []):
						for q: Dictionary in Loot.of(m).get("things", []): if q.id == t.of: best = maxf(best, float(q.share))
						want(Quests.homes([m]).any(func(a: Dictionary) -> bool: return a.zone == r.zone and int(a.mobs.filter(func(q: Dictionary) -> bool: return q.id == m)[0].levels[1]) >= int(r.level) - 6), "%s: a %s lives in the quest's own land and is not far under him" % [where, m])
					if t.get("from", []): want(best > 0.0 and float(t.n) / best <= 10.5, "%s: it needs about %d fells" % [where, roundi(float(t.n) / maxf(best, 0.01))])
				_: want(false, "%s: a kind of task (%s)" % [where, t.kind])
		for k: String in ["pick", "gift", "with"]:
			for s: Dictionary in r.get(k, []):
				for c: String in ["warrior", "magician"]:
					Sheet.cls = c
					var i := Quests.make(s, id)
					want(i.kind != "material" and int(i.level) <= int(r.level) + 1, "%s gives a %s a true thing he can use: %s (%d)" % [id, c, i.name, i.level])
					want(str(i.get("cls", "")) in ["", c], "%s: what a %s gets there is for him: %s" % [id, c, i.name])
	want(Waits.rows().map(func(id: String) -> String: return T[id].brings) == Mounts.ALL.keys(), "each mount comes to him by a quest of its own: %s" % str(Waits.rows()))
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
		"have": if open.call(): Sheet.give(Items.make(t.of), int(t.n))
		"do":
			match t.of:
				"wear": for b in Sheet.bag.size(): if not Sheet.bag[b].is_empty() and Sheet.bag[b].item.slot and Sheet.why_not(Sheet.bag[b].item) == "" and open.call(): Sheet.wear(b)
				"learn": for q: Dictionary in Sheet.can_learn(60): if q.ok and open.call() and (not t.has("what") or Quests.mine(t.what) == q.id): Sheet.learn(q.id, int(q.rank))
				"talent": for tr: String in Talents.rows(): if open.call(): Sheet.put_talent(tr)
				"mount": Bus.it.mounted.emit(str(t.get("what", "mount_moonstag")))
				"light", "dawn", "meet": Quests.did(t.of, str(t.get("what", "")))
				"craft":
					Sheet.gain_coins(200)
					Bus.it.crafted.emit(Items.make("made_shield_01" if Sheet.cls == "warrior" else "made_magician_feet_01"))
					want(open.call(), "%s: some other piece does not do" % id)
					for q: Dictionary in Craft.list(Folk._of[t.by].craft, Sheet.cls):
						if not open.call() or Sheet.level < Craft.at_level(q.id): break
						if q.why != "" or t.get("what", q.id) != q.id: continue      # out of what the quest had him bring, and of nothing else
						want(Craft.make(q.id) == "", "%s: %s is made" % [id, q.id])
				"scroll":
					Sheet.give(Items.make("%s_feet_01" % Sheet.cls))
					for b in Sheet.bag.size(): if not Sheet.bag[b].is_empty() and Sheet.bag[b].item.slot == "feet": Sheet.wear(b)
					for b in Sheet.bag.size(): while open.call() and not Sheet.bag[b].is_empty() and Sheet.bag[b].item.kind == "scroll" and Sheet.scroll_fits(Sheet.bag[b].item, Sheet.gear.feet) == "": Sheet.scroll(b, {"gear": "feet"})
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
	var left := Quests.table().keys().filter(func(id: String) -> bool: return not Quests.done.has(id) and Quests.row(id).get("cls", c) == c)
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

## Sixteen chests under water: on the bottom, deep enough to dive for, with something for both classes in them.
func _sunken() -> void:
	var l: Array = Finds.spots().filter(func(q: Dictionary) -> bool: return q.kind == "sunken")
	want(l.size() == 16, "there are sixteen sunken chests (%d)" % l.size())
	for q: Dictionary in l:
		want(not Zones.one(q.zone).is_empty() and float(q.face) - float(q.y) >= 2.5 and absf(float(q.face) - float(q.y) - float(q.depth)) < 0.2, "%s lies %.1f m deep in %s" % [q.id, float(q.depth), q.zone])
	for c: String in ["warrior", "magician"]:
		_start(c, 30)
		for z: int in range(1, 61): for m: String in Finds._works_with(z): want(Items.make(m).kind == "material" and Craft.users(m).any(func(w: String) -> bool: return not Craft.list(w, c).is_empty()), "%s is of use to a %s of %d" % [m, c, z])

## In every town from Millbrook on: a smith, a tailor and a scribe who make things, a seller with elixirs, scrolls of the town's size. Everything there is to buy is sold somewhere, and not everywhere the same.
func _towns() -> void:
	var S := Data.table("shops")
	var sold := {}      # id: [hubs]
	var sizes := {}
	for h: Dictionary in Zones.hubs():
		var here: Array = Data.table("npcs").people.filter(func(r: Dictionary) -> bool: return r.hub == h.id)
		for r: Dictionary in here:
			if "craft" in r.does or r.has("craft"): want("craft" in r.does and r.get("craft", "") in ["smith", "tailor", "scribe"], "%s makes something" % r.id)
			if r.has("craft"): want(str(r.words).to_lower().begins_with(str(r.craft)), "%s says his trade first: %s" % [r.id, r.words])
			for id: String in S.get(r.get("shop", ""), {}).get("sells", []): if not h.id in sold.get_or_add(id, []): sold[id].append(h.id)
			for z: Variant in S.get(r.get("shop", ""), {}).get("scrolls", []): sizes[int(z)] = true
		if h.id == "hearthglade": continue
		for w: String in ["smith", "tailor", "scribe"]:
			var l: Array = here.filter(func(r: Dictionary) -> bool: return r.get("craft", "") == w)
			want(not l.is_empty(), "%s has a %s" % [h.id, w])
			for r: Dictionary in l:
				want("sell" in r.does and S.has(r.get("shop", "")), "%s has a stall" % r.id)
				if w != "smith": want((r.say as Array).size() >= 2, "%s has something to say" % r.id)
				if w == "scribe": want(S[r.shop].has("scrolls"), "%s sells scrolls" % r.id)
		var odd := sold.keys().filter(func(id: String) -> bool: return h.id in sold[id] and id.begins_with("elixir_") and not id.right(1).is_valid_int())
		want(odd.size() in [2, 3], "%s sells two or three of the odd elixirs: %s" % [h.id, str(odd)])
	for id: String in Data.table("goods"): if id.begins_with("elixir_"): want(sold.has(id), "%s is sold somewhere" % id)
	for z in range(1, 7): want(sizes.has(z), "scrolls of size %d are sold somewhere" % z)
	want((sold.get("elixir_gillwater", []) as Array).size() <= 2, "for Gillwater one has to go somewhere: %s" % str(sold.get("elixir_gillwater", [])))
	for c: String in ["warrior", "magician"]:
		_start(c, 60)
		for w: String in ["smith", "tailor", "scribe"]:
			if c == "warrior" and w == "scribe" or c == "magician" and w == "smith": continue
			want(not Craft.list(w, c).is_empty(), "a %s makes something for a %s" % [w, c])
		for z: int in [1, 11, 24, 35, 47, 60]:
			Sheet.set_level(z)
			var W := Trade.wares(S.scribe_city)
			want(W.size() == 18 and W.all(func(w: Dictionary) -> bool: return w.item.kind == "scroll" and (int(w.item.upto) >= z)), "the scribe of the city has scrolls for level %d" % z)

## Who has nothing for his class does not offer to make it; a scribe reads first what he gave himself, then what stays for certain.
## "North of here": the first such word in what the giver says to whoever asks the way points to one of the places he means (the stair stood in the north and Emrys said east).
func _points() -> void:
	var D := {"north": Vector2(0, -1), "south": Vector2(0, 1), "east": Vector2(1, 0), "west": Vector2(-1, 0)}
	var words := RegEx.create_from_string("(?i)(look )?\\b((?:north|south)-(?:east|west)|north|south|east|west)\\b")
	for id: String in Quests.table():
		var r: Dictionary = Quests.table()[id]
		var w := words.search(r.wait)
		if w == null or w.get_string(1): continue
		var way := Vector2.ZERO
		for p: String in w.get_string(2).to_lower().split("-"): way += D[p]
		var to: Array = []
		for t: Dictionary in r.tasks:
			if t.kind == "talk": for who: String in _each_of(t.of): to.append(Zones.one(Folk._of[who].hub))
			elif t.kind == "reach": to.append(Quests.place(t.of))
			elif t.has("at"): to.append(Quests.place(t.at))
			elif t.kind in ["kill", "boss"]: to.append_array(Quests.homes(_each_of(t.of), int(r.level)))
			elif t.get("from", []): to.append_array(Quests.homes(t.from, int(r.level)))
		if to.is_empty(): continue
		var off := 180.0
		for who: String in _each_of(r.giver):
			var h := Zones.one(Folk._of[who].hub)
			for p: Dictionary in to: off = minf(off, absf(rad_to_deg(way.angle_to(Vector2(p.x - h.x, p.z - h.z)))))
		want(off <= 60.0, "%s: '%s' points there (%d degrees beside it)" % [id, w.get_string(2), roundi(off)])

func _offers() -> void:
	for c: String in ["warrior", "magician"]:
		_start(c, 6)
		for r: Dictionary in Data.table("npcs").people:
			if "sell" in r.does: want(Speech._choices(r.id).any(func(q: Array) -> bool: return q[0] in ["Show me what you have", "I have something to sell"]), "%s buys from a %s" % [r.id, c])
			if not r.has("craft"): continue
			var says: bool = Speech._choices(r.id).any(func(q: Array) -> bool: return q[0] == "Can you make me something?")
			want(says == not Craft.list(r.craft, c).is_empty(), "%s offers a %s to make something: %s" % [r.id, c, str(says)])
		for l: int in [19, 20, 29, 30]:
			_start(c, l)
			var hums: bool = Speech._choices("emrys").any(func(q: Array) -> bool: return q[0] == "What is it that hums?")
			want(hums == (c == "magician" and l in [20, 29]), "Emrys, to a %s of %d, of what hums: %s" % [c, l, str(hums)])
		want("thirty" in Speech.HUM and Quests.first("gs_sparks") == 30, "and he says the right level")
		_start(c, 6)
		Sheet.outfit(6, "uncommon", false)
		for id: String in ["scroll_might_mad_1", "scroll_stone_bold_1", "scroll_might_sure_1"]: Sheet.give(Items.make(id))
		want(Sheet.bag[Speech._scroll_for("quentin")[0]].item.id == "scroll_might_sure_1", "without his quest: the one that stays")
		for q: String in Quests.table(): if q != "sb_scroll": Quests.done[q] = 1
		Quests.take("sb_scroll")
		for g: Dictionary in Quests.row("sb_scroll").with:
			var w := Speech._scroll_for("quentin")
			if not want(not w.is_empty() and Sheet.bag[w[0]].item.id == g.id, "Quentin reads what he gave, one after the other: %s" % g.id): break
			Sheet.bag[w[0]] = {}
		want(Sheet.bag[Speech._scroll_for("sylvie")[0]].item.id == "scroll_might_sure_1", "another scribe knows nothing of that")

func _stalls() -> void:
	for c: String in ["warrior", "magician"]:
		for l: int in [1, 9, 24, 41, 60]:
			_start(c, l)
			Sheet.gain_coins(1000000)
			for r: Dictionary in Data.table("npcs").people:
				if not "sell" in r.does: continue
				var W := Trade.wares(Data.table("shops")[r.shop])
				want(not W.is_empty() or Data.table("shops")[r.shop].has("for"), "%s has something for a %s of %d" % [r.id, c, l])
				want(W.all(func(w: Dictionary) -> bool: return w.item.cls in ["", c]), "%s shows a %s nothing that is never for him" % [r.id, c])
				var later := false      # what he can use now lies on top
				for w: Dictionary in W:
					if w.why != "": later = true
					elif later: want(false, "%s: %s lies under what a %s of %d cannot use yet" % [r.id, w.item.id, c, l])
				for w: Dictionary in W: want(int(w.cost) > int(w.item.worth) and w.item.kind != "material", "%s asks more than he pays: %s" % [r.id, w.item.id])
	Trade.now = {"npc": "", "sells": Trade.wares(Data.table("shops").camp), "back": Trade.back}
	var had := Sheet.coins
	want(Trade.buy(0) == "" and Sheet.coins < had, "he can buy")
	var place := -1
	for b in Sheet.bag.size(): if not Sheet.bag[b].is_empty() and Sheet.bag[b].item.id == Trade.now.sells[0].item.id: place = b
	had = Sheet.coins
	want(Trade.sell(place, 1) == "" and Sheet.coins > had, "he can sell")
	want(Trade.back.size() == 1 and Trade.buy_back(0) == "" and Sheet.coins == had and Trade.back.is_empty(), "he can have it back for the same")
	# all that he sells in a town waits there for him, and no longer than that
	for i in Sheet.bag.size(): Sheet.bag[i] = {}
	for i in 14: Sheet.give(Items.make("junk_%s_%d" % [["slime", "beast", "goblin", "spider", "fae", "undead", "yeti"][i % 7], 1 + i / 7]), 1 + i)
	var lay := range(Sheet.bag.size()).filter(func(i: int) -> bool: return not Sheet.bag[i].is_empty())
	had = Sheet.coins
	var first: String = Sheet.bag[lay[0]].item.id
	var got := Trade.sell_all(lay)
	want(got > 0 and got == Sheet.coins - had and Sheet.bag.all(func(p: Dictionary) -> bool: return p.is_empty()), "many things go at once, and bring what they are worth")
	for i in 5:
		Sheet.give(Items.make("sword_01"))
		Trade.sell(0)
	want(Trade.back.size() == lay.size() + 5 and Trade.back[-1].item.id == first, "nothing he sold is forgotten (%d)" % Trade.back.size())
	while Trade.back: if not want(Trade.buy_back(Trade.back.size() - 1) == "", "each can be had back"): break
	want(Sheet.coins == had, "for what it brought")
	Trade.sell_all([0, 1, 2])
	Bus.it.hub.emit("")
	want(Trade.back.is_empty() and is_same(Trade.back, Trade.now.back), "he has left the town: it is gone")

## What he has is counted from his bag, and no longer when it is sold; what goes into the gloves stays counted.
func _haves() -> void:
	_start("warrior", 5)
	for q: String in Quests.table(): if q != "sb_gloves": Quests.done[q] = 1
	Sheet.give(Items.make("junk_goblin_1"), 1)
	Quests.take("sb_gloves")
	var n := func() -> Array: return Array(Quests.entry("sb_gloves").get("counts", [])).map(func(v: Variant) -> int: return int(v))
	want(n.call() == [1, 0, 0], "what lies in the bag already counts: %s" % str(n.call()))
	Sheet.give(Items.make("junk_goblin_1"), 3)
	want(n.call() == [2, 0, 0], "no more than is asked for: %s" % str(n.call()))
	Sheet.take("junk_goblin_1", 3)
	want(n.call() == [1, 0, 0], "what is sold no longer counts: %s" % str(n.call()))
	Sheet.give(Items.make("junk_goblin_1"), 1)
	Sheet.give(Items.make("junk_beast_1"), 1)
	Sheet.gain_coins(100)
	want(Craft.make("made_warrior_hands_01") == "" and Quests.state("sb_gloves") == "ready", "once they are made it is done: %s" % str(Quests.entry("sb_gloves")))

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
