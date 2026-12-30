extends "res://tests/first_hour.gd"
## The zones beyond the first, as a player has them who has grown up to them: he comes down the road into the hub, asks who has work, goes where the tasks send him, fights, learns, falls, buys, rides. By the real keys and the mouse, a picture every 17 seconds (tests/first_hour.gd, whose hands these are).
##     W=1920 H=1080 T=900 MOST=880 N=300 sh tools/play.sh beyond C:/folder trip=woods        until=660 seconds of play   lvl=9  cls=magician  hub=lanternroot: others than the trip's own      look=vexweave: that boss at the end, from the edge of his lair ("" none)
## Trips: woods city sands marsh peaks coast night, and dragon (a magician of 30 with nothing but the three quests of Emrys, to the dragon at her side; it ends when the last is handed in). At the end: what sprang out, what he had made, what he could have had made. He is dressed in uncommon things of his level, has learnt all and put his talents; what lies before the zone is behind him.      Owner: Ross

const TRIPS := {
	"woods": {"cls": "magician", "lvl": 9, "hub": "lanternroot", "from": "millbrook", "look": "vexweave", "undone": []},
	"city": {"cls": "warrior", "lvl": 20, "hub": "aurenhal", "from": "anvilrest", "look": "", "undone": ["ds_candles", "ds_feathers", "ds_toll", "ds_crown"]},
	"sands": {"cls": "magician", "lvl": 26, "hub": "saffra", "from": "aurenhal", "look": "sekhar", "undone": []},
	"marsh": {"cls": "warrior", "lvl": 33, "hub": "stiltmere", "from": "saffra", "look": "mother_murkroot", "undone": []},
	"peaks": {"cls": "magician", "lvl": 44, "hub": "emberhall", "from": "anvilrest", "look": "hrimgar", "undone": []},
	"coast": {"cls": "warrior", "lvl": 50, "hub": "gullsrest", "from": "lastlight", "look": "dreadmoor", "undone": []},
	"night": {"cls": "warrior", "lvl": 56, "hub": "lastlight", "from": "aurenhal", "look": "morvane", "undone": []},
	"dragon": {"cls": "magician", "lvl": 30, "hub": "saffra", "from": "aurenhal", "look": "", "undone": [], "only": ["gs_sparks", "gs_made", "gs_dawn"]}}
const CELL := 1.5

var trip := {}
var hub := {}
var zone_ := ""
var _wish := []              ## [when, what]: a picture to be taken soon, of a place he comes to
var _blows := []             ## what struck him last: [when, who, what, how much]
var _nets := {}

func play() -> void:
	var name_ := str(Main.args.get("trip", "woods"))
	trip = TRIPS[name_].duplicate()
	for k: String in ["cls", "hub", "from", "look"]: if Main.args.has(k): trip[k] = str(Main.args[k])
	cls = trip.cls
	every = float(Main.args.get("every", "17"))
	ends = float(Main.args.get("until", "660"))
	_log = FileAccess.open(out.path_join("shots.txt"), FileAccess.WRITE)
	if DisplayServer.get_name() == "headless": get_window().size = Vector2i(1920, 1080)      # else the mouse finds nothing; there are no pictures then, only the words
	hub = Zones.one(trip.hub)
	zone_ = hub.zone
	Trial.watches = true
	_net()
	_hears()
	_grown(int(Main.args.get("lvl", str(trip.lvl))))
	await _arrives()
	if name_ == "city": await _city()
	var last: bool = trip.look != ""
	while played < ends:
		if hero().down or Combat.hero.dead:
			await _rises()
			continue
		if last and played > ends - 170.0:
			last = false
			await _looks_at(trip.look)
			continue
		if not await _next(): break
		if trip.has("only") and trip.only.all(func(q: String) -> bool: return q in _done): break
	await shot("the end")
	_still.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	note("the longest with nothing: %s" % str(_still.slice(0, 5)))
	note("he has on at the end: %s; %s" % [_has_on(), _carries()])
	note("from the ground: %d pieces sprang out (%s), he took %d: %s; %d lie there still" % [_laid.size(), _by_rarity(_laid.values()), _took.size(), str(_took), Drops.list.size()])
	note("materials: %s" % str(_materials()))
	for id: String in _could: note("he had what %s wants (%s, made at %d) after %d s in %s; %s" % [_could[id].name, _could[id].who, _could[id].level, _could[id].t, _could[id].where, _could[id].end if _could[id].end else "nobody has made it"])
	note("the end: level %d, %d coins, %d falls; done: %s; in his book: %s" % [Sheet.level, Sheet.coins, falls, str(_done), str(Quests.log.map(func(q: Dictionary) -> String: return "%s %s" % [q.id, str(q.counts)]))])

var _done := []

func _hears() -> void:
	Bus.it.hit.connect(func(a: Unit, b: Unit, n: float, h: Dictionary) -> void:
		if a == Combat.hero or b == Combat.hero: _event = played
		if b == Combat.hero:
			_blows.append([played, a.name if a else "-", str(h.get("id", "")), roundi(n)])
			if _blows.size() > 9: _blows.pop_front())
	Bus.it.got.connect(func(i: Dictionary, _n: int) -> void:
		_event = played
		if i and Ui.panel == "" and Drops.belongs(i): _took.append([Sheet.level, str(i.rarity), str(i.name)])
		_counted = false)
	Bus.it.quest.connect(func(id: String, s: String) -> void:
		_event = played
		if s == "done": _done.append(id)
		if s != "step": note("quest %s: %s" % [id, s]))
	Bus.it.level_up.connect(func(l: int) -> void: note("LEVEL %d; %s" % [l, _carries()]))
	Bus.it.felled.connect(func(u: Unit, _by: Unit) -> void:
		if u != Combat.hero: return
		falls += 1
		var a: Dictionary = Zones.area_at(hero().at.x, hero().at.z)
		var k := str(a.get("id", ""))
		_lost[k] = [int(_lost.get(k, [0, 0])[0]) + 1, Sheet.level]
		note("HE FELL in %s (%.0f, %.0f), felled by %s; about him %s; the last blows of %.0f: %s" % [k, hero().at.x, hero().at.z, _by.name if _by else "-", Mobs.list.filter(func(m: Unit) -> bool: return m.in_fight and not m.dead).map(func(m: Unit) -> String: return "%s %d (%.0f%%)" % [m.name, m.level, m.share() * 100.0]), Combat.hero.hp_max, ", ".join(_blows.map(func(q: Array) -> String: return "-%.1f s %s %s %d" % [played - q[0], q[1], q[2], q[3]]))]))
	Bus.it.refused.connect(_refused)
	for s: String in ["zone", "area", "hub"]: Bus.it.connect(s, func(id: String) -> void: if id: _wish.append([played + 1.6, "he comes to %s" % id]))
	Bus.it.boss_began.connect(func(u: Unit) -> void: _wish.append([played + 2.5, "%s begins" % u.name]))

func step(n := 1) -> void:
	for i in n:
		await super.step(1)
		if not _counted: _counts_up()
		if _busy or _wish.is_empty() or played < _wish[0][0]: continue
		await shot(_wish.pop_front()[1])

## He has grown up to it: dressed, taught, his points put, and all that lies before this zone done.
func _grown(l: int) -> void:
	Save.began = true
	Sheet.make(NAMES[cls], cls, {"sex": "m" if cls == "warrior" else "f", "hair": 2, "hair_colour": 3, "skin": 1, "face": 1})
	Sheet.set_level(l)
	Sheet.outfit(l, "uncommon", true)
	Sheet.learn_all()
	var t := str(Main.args.get("tree", TREES[cls]))
	for round_ in 60:
		if Sheet.points_free() <= 0: break
		var put := false
		for tree: Dictionary in Talents.trees(cls):
			if tree.get("id", "") != t and Data.table("talents").find_key(tree) != t: continue
			for q: Dictionary in tree.talents: if Sheet.points_free() > 0 and Sheet.put_talent(q.id) == "": put = true
		if not put: t = Talents.trees(cls).map(func(q: Dictionary) -> String: return str(Data.table("talents").find_key(q))).filter(func(q: String) -> bool: return q != t)[0]
	var least := int(Zones.one(zone_).levels[0]) if zone_ != "crownlands" else 18
	for q: String in Quests.table():
		var r := Quests.row(q)
		if (int(r.level) < least or zone_ == "crownlands" and int(r.level) < l and not q.begins_with("cr_")) and not q in trip.undone: Quests.done[q] = 1
		if zone_ != "crownlands" and q.begins_with("cr_") and int(r.level) < l: Quests.done[q] = 1
		if trip.has("only") and not q in trip.only: Quests.done[q] = 1
	Quests._stale = true
	for z: Dictionary in Zones.hubs():
		if int(Zones.one(z.zone).levels[0]) < least or z.id == trip.from:
			Stones.known[z.id] = true
			Stones.been[z.id] = true
	if l >= 21: Mounts.owned["mount_moonstag"] = true
	if l >= 41: Mounts.owned["mount_emberlion"] = true
	Sheet.gain_coins(roundi(Rules.coins(l) * (150.0 if zone_ == "crownlands" else 40.0)))
	for k: String in ["health", "mana"]:
		if k == "mana" and cls == "warrior": continue
		var p := Loot.potion(l).replace("health", k)
		Sheet.give(Items.make(p), 5)
		Sheet.set_bar(9 if k == "health" else 10, "potion:" + p)
	World.at_hour(float(Main.args.get("clock", "9")))
	note("(%s of level %d, %.0f health; on: %s; bars: %s; %d coins)" % [cls, l, Combat.hero.hp_max, _has_on(), str(Sheet.bar.filter(func(q: Variant) -> bool: return str(q) != "")), Sheet.coins])

## He comes down the road: 150 m before the hub, on the way from where he was last.
func _arrives() -> void:
	var a := Zones.one(trip.from)
	var W: PackedVector2Array = super._way(Vector2(a.x, a.z), Vector2(hub.x, hub.z))
	var at := Vector2(hub.x + 150.0, hub.z)
	var next := Vector2(hub.x, hub.z)
	for i in range(W.size() - 2, -1, -1):
		if W[i].distance_to(Vector2(hub.x, hub.z)) > float(hub.r) + 130.0:
			at = W[i]
			next = W[i + 1]
			break
	tp(at.x, at.y, next.x, next.y)
	doing = "on the road to %s" % hub.name
	Ui.shut()
	await secs(1.5)
	_event = played
	await shot("he comes down the road")
	var goal := Vector2(float(hub.x), float(hub.z))
	if zone_ == "crownlands": goal = _city_gate(at)
	await _travels(goal.x, goal.y, 14.0 if zone_ != "crownlands" else 5.0)
	await secs(1.0)
	await shot("in the midst of %s" % hub.name)
	await _opens("map")
	await _opens("quests")

func _city_gate(from: Vector2) -> Vector2:
	var best := Vector2(0, 186)
	for g: String in ["gate_west", "gate_east", "gate_south", "gate_north"]:
		var p := Places.spot("aurenhal", g)
		if Vector2(p.x, p.z).distance_to(from) < best.distance_to(from): best = Vector2(p.x, p.z)
	return best * 0.86

func _opens(which: String) -> void:
	act(which)
	await secs(1.2)
	if not which in Ui.shown: note("the key for '%s' opens '%s'" % [which, Ui.panel])
	await shot("his %s" % which)
	await _shut()

# ---------------------------------------------------------------- what he does next

func _next() -> bool:
	await _wears()
	await _puts_talents()
	var H := Vector2(hero().at.x, hero().at.z)
	var home := Zones.hub_at(H.x, H.y)
	var who := ""
	var least := 230.0 if home.get("id", "") == "aurenhal" else 130.0
	for q: String in Folk.people:
		var p: Person = Folk.people[q]
		var l: Array = Quests.of(q)
		if not l.any(func(z: Array) -> bool: return z[1] in ["ready", "open"]) or _asked.get(q, "") == str(l): continue
		var d := H.distance_to(Vector2(p.at.x, p.at.z))
		if d < least:
			least = d
			who = q
	if who:
		await _talks(who)
		_asked[who] = str(Quests.of(who))
		return true
	if home and int(_asked.get("trainer", 0)) < Sheet.level:
		_asked["trainer"] = Sheet.level
		var t := _teacher(home.id)
		if t and Sheet.can_learn(int(Folk.who(t).upto)).any(func(q: Dictionary) -> bool: return q.get("ok", false)):
			await _learns(t)
			return true
	if home and not Stones.known.has(home.id) and not _told.has("stone " + home.id):
		_told["stone " + home.id] = true
		var s := Stones.spot(home.id)
		doing = "to the waystone of %s" % home.name
		if await _travels(s.x, s.z, 2.5):
			act("use")
			await secs(2.0)
			if not Stones.known.has(home.id): note("E does not wake the stone of %s" % home.name)
			await shot("the stone is touched")
		return true
	if home and (await _has_made(home.id) or await _shops()): return true
	var best := {}
	var cost := INF
	for most: float in [900.0, 4000.0]: for q: Dictionary in Quests.log:      # what is far off only when nothing is near: then by the stones
		if best and most > 900.0: break
		var w := _where_to(q)
		if w.is_empty() or w.kind == "boss" or not trip.has("only") and _shuns(str(w.get("area", {}).get("id", ""))): continue
		if _told.has("cannot " + q.id): continue
		var far: float = H.distance_to(w.at)
		if far > most: continue
		var c := far + (float(Quests.row(q.id).level) - Sheet.level) * 60.0 + (400.0 if _spent.get(q.id, 0.0) > 200.0 else 0.0)
		if c < cost:
			cost = c
			best = w
	if best:
		var t := played
		await _does_quest(best)
		_spent[best.id] = float(_spent.get(best.id, 0.0)) + played - t
		return true
	var a := _area()
	if a.is_empty():
		note("nothing at all is left for him here")
		return false
	doing = "no quest fits, he hunts in %s" % a.name
	if not _told.has("hunt" + a.id):
		_told["hunt" + a.id] = true
		note("NO QUEST: at level %d nothing is left to do but to hunt (%s); his book: %s" % [Sheet.level, a.id, str(Quests.log.map(func(q: Dictionary) -> String: return q.id))])
	await _hunts(a.mobs.map(func(m: Dictionary) -> String: return m.id), a)
	return true

var _spent := {}

func _area() -> Dictionary:
	var best := {}
	var least := INF
	var z := Zones.at(hero().at.x, hero().at.z)
	for a: Dictionary in Zones.areas():
		if a.get("zone", "") != z or _shuns(a.id): continue
		for m: Dictionary in a.get("mobs", []):
			var d := absf((float(m.levels[0]) + float(m.levels[1])) * 0.5 - Sheet.level)
			if d < least:
				least = d
				best = a
	return best

func _teacher(h: String) -> String:
	for q: String in Folk.people:
		var r := Folk.who(q)
		if r.hub == h and "train" in r.does and r.get("cls", "") == cls: return q
	return ""

func _does_quest(w: Dictionary) -> void:
	var n := str(Quests.row(w.id).name)
	match w.kind:
		"learn":
			doing = "'%s': to the trainer" % n
			var t := _teacher(str(Zones.hub_at(hero().at.x, hero().at.z).get("id", "aurenhal")))
			await _learns(t)
			if Quests.state(w.id) == "taken":
				note("'%s' cannot be done: he has learnt all already" % n)
				_told["cannot " + w.id] = true
		"mount":
			doing = "'%s': something to ride" % n
			await _buys_mount()
			if Quests.state(w.id) == "taken": _told["cannot " + w.id] = true
		"bounty":
			doing = "'%s': the board" % n
			if not Quests.log.any(func(q: Dictionary) -> bool: return q.id.begins_with("b.")): await _takes_bounty()
			_told["cannot " + w.id] = true
		"light": await _lights(w)
		"dawn": await _waits(w)
		_: await super._does_quest(w)

## Of several things a quest wants, that which is nearest to him.
func _where_to(q: Dictionary) -> Dictionary:
	var T: Array = Quests.row(q.id).tasks
	if q.ready or T.size() < 2: return super._where_to(q)
	var best := {}
	for i in T.size():
		if int(q.counts[i]) >= int(T[i].n): continue
		var w := {}
		if T[i].kind == "do" and T[i].of in ["light", "dawn"]:
			var p := Quests.place(T[i].at)
			w = {"kind": T[i].of, "school": T[i].get("what", ""), "at": Vector2(p.x, p.z), "id": q.id}
		else:
			var c := q.duplicate(true)
			for k in T.size(): if k != i: c.counts[k] = 99999
			w = super._where_to(c)
		if w and (best.is_empty() or dist(w.at.x, w.at.y) < dist(best.at.x, best.at.y) - 1.0): best = w
	return best

# ---------------------------------------------------------------- the top of the Dawn Stair

func _climbs(w: Dictionary) -> bool:
	if dist(w.at.x, w.at.y) < 5.0: return true
	doing = "'%s': up the Dawn Stair" % Quests.row(w.id).name
	var t := played
	if not await _travels(w.at.x, w.at.y, 2.0): return false
	note("he stands on top of the stair at %.1f m, after %.0f s" % [hero().at.y, played - t])
	await shot("on top of the stair")
	return true

func _lights(w: Dictionary) -> void:
	if not await _climbs(w): return
	var s: String = w.school
	doing = "the crystal that wants %s" % s
	await _rests()
	var u: Unit = DawnScene._hits.get(s)
	if u == null:
		note("the crystal for %s cannot be struck" % s)
		await secs(3.0)
		return
	look_at_(u.at.x, u.at.z)
	await secs(1.0)
	await shot("before the crystal that wants %s" % s)
	for i in 6:
		if Combat.target == u: break
		act("next")
		await step(3)
	if Combat.target != u:
		note("the key for the next foe does not choose %s (he has %s); he clicks on it" % [u.name, Combat.target.name if Combat.target else "nobody"])
		var g: Variant = UiHud.on_glass(u.at + Vector3(0, 1.3, 0))
		if g != null: click(g)
		await step(3)
	if Combat.target != u:
		note("nor does a click")
		Combat.aim_at(u)
	var i := Sheet.bar.find({"fire": "m_fireball", "frost": "m_frostbolt", "thunder": "m_thunderbolt"}[s])
	if i < 0: return note("no spell of %s lies on his bars" % s)
	_presses(i)
	if not await until(func() -> bool: return DawnScene.shines(s), 8.0): note("%s does not light %s" % [_key, u.name])
	else: note("%s is lit" % u.name)
	_event = played
	await secs(1.5)
	await shot("%s: lit" % s)

func _waits(w: Dictionary) -> void:
	if not await _climbs(w): return
	doing = "he is quiet, and waits"
	var t := played
	if not await until(func() -> bool: return DawnScene.phase != "", 30.0): return note("nothing begins in half a minute")
	note("it begins after %.0f s of quiet" % (played - t))
	t = played
	var was := ""
	while DawnScene.phase and Ui.panel != "pet_name" and played - t < 90.0:
		if DawnScene.phase != was: note("the scene: %s after %.0f s" % [DawnScene.phase, played - t])
		was = DawnScene.phase
		_event = played
		await shot("the scene, %.0f s" % (played - t))
		if played - t > 2.0: look_at_(DawnScene._at.great.x, DawnScene._at.great.z)      # it sounds and shines behind him: he turns round. The eye does not do so by itself
		await secs(3.0)
	if Ui.panel == "pet_name":
		await secs(2.0)
		await shot("its name")
		for b in _buttons(): if _words_of(b) == "That is its name":
			await _press(b)
			break
		note("he is asked for its name after %.0f s: %s" % [played - t, Dawnling.says_name()])
	else: note("he is not asked for a name")
	await until(func() -> bool: return DawnScene.phase == "", 20.0)
	note("the dragon is %s" % ("at her side" if Dawnling.it else "NOT there"))
	await secs(2.0)
	await shot("at her side")

# ---------------------------------------------------------------- the stalls and the makers of every town

func _stalls(hub_: String) -> Dictionary:
	var o := {}
	for q: String in Folk.people:
		var r := Folk.who(q)
		if r.hub != hub_: continue
		if str(r.get("craft", "")) == "smith" and not o.has("arms"): o.arms = q
		if str(r.get("shop", "")).begins_with("goods"): o.potions = q
	return o if o.size() == 2 else {}

var _could := {}             ## what he has had the materials for: id -> {"name", "who", "level", "t", "where", "end"}
var _counted := true

## Is there now enough in his bags for something better than what he wears?
func _counts_up() -> void:
	_counted = true
	for who: String in ["smith", "tailor"]: for m: Dictionary in _made(who, false):
		if _could.has(m.id): continue
		_could[m.id] = {"name": m.item.name, "who": who, "level": Craft.at_level(m.id), "t": int(played), "where": str(Zones.area_at(hero().at.x, hero().at.z).get("name", Zones.at(hero().at.x, hero().at.z))), "end": ""}
		note("he now has what %s wants (%s)" % [m.item.name, who])

## What his bags are enough for at this maker's, of his own level: only what is better than he wears, or everything.
func _made(who: String, better := true) -> Array:
	return Craft.list(who, cls).filter(func(m: Dictionary) -> bool:
		var slot := str(m.item.get("slot", ""))
		if not better: return Craft.at_level(m.id) <= Sheet.level and Craft.at_level(m.id) > Sheet.level - 10 and m.needs.all(func(n: Dictionary) -> bool: return n.have >= n.n)
		return Craft.at_level(m.id) <= Sheet.level and m.needs.all(func(n: Dictionary) -> bool: return n.have >= n.n) and (slot == "" and Sheet.bags.any(func(b: Dictionary) -> bool: return b.is_empty()) or slot != "" and _worth(m.item) > _worth(Sheet.gear.get("trinket1" if slot == "trinket" else slot, {})) * 1.02))

func _has_made(hub_: String) -> bool:
	for q: String in Folk.people:
		var r := Folk.who(q)
		if r.hub != hub_ or not str(r.get("craft", "")) in ["smith", "tailor"]: continue
		for id: String in _could: if _could[id].who == r.craft and _could[id].end == "": _could[id].end = "in the town of %s after %d s" % [r.name, played]
		var l := _made(r.craft).filter(func(m: Dictionary) -> bool: return not _told.has("made " + m.id))
		if l.is_empty(): continue
		var m: Dictionary = l[-1]
		_told["made " + m.id] = true
		if m.why:
			note("%s could make %s, but: %s (%d coins, he has %d)" % [r.name, m.item.name, m.why, m.coins, Sheet.coins])
			if _could.has(m.id): _could[m.id].end = "%s: %s" % [r.name, m.why]
			continue
		doing = "%s makes him something" % r.name
		if not await _says(q, ["Can you make me something?"]): return true
		for b in _buttons(): if _words_of(b) == str(m.item.name):
			await _press(b)
			break
		await secs(1.0)
		await shot("what he wants made")
		var had := Sheet.count(str(m.id))
		for b in _buttons(): if _words_of(b) == "Make" and not b.disabled:
			await _press(b)
			break
		await until(func() -> bool: return Sheet.count(str(m.id)) > had, 6.0)
		var ok := Sheet.count(str(m.id)) > had
		note("%s has made him %s for %d coins" % [r.name, m.item.name, m.coins] if ok else "the board does not make %s" % m.item.name)
		if ok and _could.has(m.id): _could[m.id].end = "made by %s after %d s" % [r.name, played]
		await _shut()
		return true
	return false

func _materials() -> Dictionary:
	var o := {}
	for q: Dictionary in Sheet.bag: if not q.is_empty() and Craft.users(str(q.item.id)): o[str(q.item.name)] = int(o.get(str(q.item.name), 0)) + int(q.n)
	return o

# ---------------------------------------------------------------- the city: stalls, the board, the stables, the stone

func _city() -> void:
	for i in 7:      # first the letters and whoever calls him
		if played > 240.0 or not await _next(): break
	if await _says("osric", ["Show me what you have"]):
		await shot("a stall: arms")
		var l := _buttons().filter(func(b: Button) -> bool: return b.has_meta("words") and not b.disabled)
		if l:
			mouse((l[0] as Button).get_global_rect().get_center())
			await secs(0.8)
			await shot("a thing on the stall under the pointer")
		await _shut()
	if not Mounts.owned: await _buys_mount()
	if not Quests.log.any(func(q: Dictionary) -> bool: return q.id.begins_with("b.")): await _takes_bounty()
	if await _says("mirabel", ["Show me what you have"]):
		await shot("a stall: potions")
		await _shut()
	note("(the city took him %.0f s)" % played)
	var s := Stones.spot("aurenhal")
	doing = "to the waystone"
	await _travels(s.x, s.z, 2.5)
	look_at_(s.x, s.z)
	await step(4)
	await shot("before the waystone")
	act("use")
	await secs(2.0)
	await shot("the stone is touched")
	act("use")
	await secs(1.5)
	await shot("where to")
	if Ui.panel != "map": note("the stone opens '%s'" % Ui.panel)
	await _shut()
	Folk.travel("anvilrest")
	await secs(8.0)
	zone_ = "dragonspine"
	hub = Zones.one("anvilrest")
	_event = played
	await shot("Anvilrest")

func _buys_mount() -> void:
	if not await _says("winifred", ["ride"]): return
	await shot("the stables")
	for b in _buttons(): if _words_of(b) == "Moonstag" and not b.disabled:
		await _press(b)
		break
	await secs(0.6)
	await shot("the stag is bought" if Mounts.owned else "not bought")
	await _shut()
	await _mounts_up()
	await shot("on its back")

func _takes_bounty() -> void:
	var t := Folk.with_deed("bounty", str(Zones.hub_at(hero().at.x, hero().at.z).get("id", "aurenhal")))
	if not await _says(t, ["on the board"]): return
	await shot("the board of bounties")
	for b in _buttons(): if "  (" in _words_of(b):
		await _press(b)
		break
	await secs(1.0)
	await shot("a bounty")
	for b in _buttons(): if _words_of(b) in TAKE and not b.disabled:
		await _press(b)
		break
	await _shut()

# ---------------------------------------------------------------- his way

func _mounts_up() -> bool:
	if Folk.riding() != "" or Mounts.owned.is_empty() or Combat.hero.in_fight or hero().swim or hero().down: return Folk.riding() != ""
	if hero().sits(): act("sit")
	await until(func() -> bool: return hero().speed < 0.1, 1.5)
	await step(3)
	act("mount")
	if not await until(func() -> bool: return Folk.riding() != "" or Combat.hero.in_fight or hero().down, 5.0): note("Z does not bring his mount at %.0f, %.0f" % [hero().at.x, hero().at.z])
	return Folk.riding() != ""

## So far off that a waystone he knows is the shorter way: to the nearest of them, and on from the other.
func _by_stone(x: float, z: float) -> void:
	var here := ""
	var there := ""
	for id: String in Stones.known:
		var q := Zones.one(id)
		if here == "" or dist(q.x, q.z) < dist(Zones.one(here).x, Zones.one(here).z): here = id
		if there == "" or Vector2(q.x - x, q.z - z).length() < Vector2(Zones.one(there).x - x, Zones.one(there).z - z).length(): there = id
	var hub_ := Zones.hub_at(hero().at.x, hero().at.z)
	if hub_: here = hub_.id      # its stone he touches in passing
	if here == there or here == "" or dist(Zones.one(here).x, Zones.one(here).z) + Vector2(Zones.one(there).x - x, Zones.one(there).z - z).length() + 250.0 > dist(x, z): return
	var was := doing
	doing = "%s, by the stone of %s" % [was, Zones.one(here).name]
	var t := played
	var s := Stones.spot(here)
	if not await _travels(s.x, s.z, 2.5) or hero().down: return
	look_at_(s.x, s.z)
	await secs(0.5)
	for i in 2:
		if Ui.panel == "map": break
		act("use")
		await secs(1.8)
	if Ui.panel != "map": note("the stone of %s opens '%s'" % [here, Ui.panel])
	await shot("where to")
	Folk.travel(there)
	await secs(8.0)
	note("by the stone from %s to %s, %.0f s with the way to it" % [here, there, played - t])
	if dist(Stones.spot(there).x, Stones.spot(there).z) > 40.0: note("the stone did not bring him to %s" % there)
	await shot("come out in %s" % Zones.one(there).name)
	doing = was

func _travels(x: float, z: float, r := 3.0, stop := Callable()) -> bool:
	if dist(x, z) > 900.0: await _by_stone(x, z)
	if dist(x, z) > 70.0 and Mounts.owned:
		if await _mounts_up() and not _told.has("rode"):
			_told["rode"] = true
			_wish.append([played + 3.0, "he rides"])
	return await super._travels(x, z, r, stop)

## Within a hub he walks round the houses, as one does who has eyes: a net of steps of a metre and a half, each of them looked at with his own body.
func _way(a: Vector2, b: Vector2) -> PackedVector2Array:
	var A := _town(a)
	var B := _town(b)
	if A.is_empty() and B.is_empty(): return super._way(a, b)
	if A and B and A.id == B.id:
		var o := _through(A, a, b)
		return o if o else super._way(a, b)
	var W := super._way(a, b)
	var o := PackedVector2Array()
	var i := 0
	if A:
		while i < W.size() - 1 and _town(W[i]).get("id", "") == A.id: i += 1
		var p := _through(A, a, W[i])
		if p: o.append_array(p)
		else: i = 0
	if B:
		var j := W.size() - 1
		while j > i and _town(W[j]).get("id", "") == B.id: j -= 1
		o.append_array(W.slice(i, j + 1))
		var p := _through(B, W[j], b)
		o.append_array(p if p else W.slice(j + 1))
	else: o.append_array(W.slice(i))
	return o

func _close(p: Vector2) -> float: return 3.5 if _town(p).is_empty() else 0.7 if _boards(p) else 1.3

## Boards over water: narrow, and beside them one falls in. (Not a terrace in the city: there he goes as wide as anywhere.)
func _boards(p: Vector2) -> bool: return World.water(p.x, p.y) > World.height(p.x, p.y) and World.floor_at(p.x, p.y, World.height(p.x, p.y) + 3.6) > World.height(p.x, p.y) + 1.0

func _town(p: Vector2) -> Dictionary:
	for h: Dictionary in Zones.hubs(): if p.distance_to(Vector2(h.x, h.z)) < float(h.r) + 12.0: return h
	for a: Dictionary in Zones.areas(): if a.id in ["castle_rime", "evernight_castle"] and p.distance_to(Vector2(a.x, a.z)) < float(a.r): return a      # built like a town
	return {}

func _through(h: Dictionary, a: Vector2, b: Vector2) -> PackedVector2Array:
	var mid := Vector2(h.x, h.z)
	var reach := float(h.r) + 26.0
	var N := int(reach * 2.0 / CELL)
	var cell := func(p: Vector2) -> Vector2i: return Vector2i(((p - mid + Vector2(reach, reach)) / CELL).round())
	var spot := func(c: Vector3i) -> Vector2: return mid - Vector2(reach, reach) + Vector2(c.x, c.y) * CELL
	# a town may have two floors, boards over the water: each cell once for every storey, and he must come out on the one where they stand to whom he goes
	var storey := func(c: Vector2i, y: float) -> Vector3i: return Vector3i(c.x, c.y, roundi(y / 1.6))
	var up := INF
	for q: String in Folk.people:
		var at: Vector3 = Folk.people[q].at
		if Vector2(at.x, at.z).distance_to(b) < 1.5: up = at.y
	if up == INF and _boards(b): up = World.floor_at(b.x, b.y, World.height(b.x, b.y) + 3.6)
	var y0: float = hero().at.y if a.distance_to(Vector2(hero().at.x, hero().at.z)) < 4.0 else World.height(a.x, a.y)
	var s: Vector3i = storey.call(cell.call(a), y0)
	var e: Vector2i = cell.call(b)
	var Y := {s: y0}
	var D := {s: 0.0}
	var from := {}
	var shut := {}
	var heap := [[0.0, s]]
	var near := s
	var off := func(u: Vector3i) -> float: return Vector2(Vector2i(u.x, u.y) - e).length() + (0.0 if up == INF or absf(Y[u] - up) < 1.4 else 30.0)
	while heap.size():
		var u: Vector3i = _pop(heap)
		if shut.has(u): continue
		shut[u] = true
		if off.call(u) < off.call(near): near = u
		if off.call(u) < 1.5: break
		if shut.size() > 90000: break
		for q: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)]:
			var c := Vector2i(u.x, u.y) + q
			if c.x < 0 or c.y < 0 or c.x > N or c.y > N: continue
			var p: Vector2 = spot.call(Vector3i(c.x, c.y, 0))
			var y := World.floor_at(p.x, p.y, Y[u] + 0.7)
			var v: Vector3i = storey.call(c, y)
			if shut.has(v): continue
			if absf(y - Y[u]) > 0.8 * Vector2(q).length() or World.water(p.x, p.y) > y + 0.9: continue
			var at := Vector3(p.x, y, p.y)
			if World.push(at, 0.7).distance_to(at) > 0.2: continue
			var o_: Vector2 = spot.call(u)
			var wall := false
			for f: float in [0.33, 0.67]:      # nor through a wall that stands between
				var g := o_.lerp(p, f)
				var w := Vector3(g.x, World.floor_at(g.x, g.y, lerpf(Y[u], y, f) + 0.6), g.y)
				if absf(w.y - lerpf(Y[u], y, f)) > 0.45 or World.push(w, 0.5).distance_to(w) > 0.12: wall = true
			if wall: continue
			var d: float = D[u] + Vector2(q).length() * CELL
			if d < float(D.get(v, INF)) - 0.001:
				D[v] = d
				Y[v] = y
				from[v] = u
				_push(heap, [d + Vector2(c - e).length() * CELL, v])
	if float(off.call(near)) * CELL > 6.0: return PackedVector2Array()
	var o := PackedVector2Array([b])
	var k := near
	var n := 0
	while from.has(k):
		if n % 2 == 1 or _boards(spot.call(k)): o.append(spot.call(k))
		n += 1
		k = from[k]
	o.reverse()
	return o

static func _push(h: Array, q: Array) -> void:
	h.append(q)
	var i := h.size() - 1
	while i > 0 and h[(i - 1) / 2][0] > h[i][0]:
		var t: Array = h[i]
		h[i] = h[(i - 1) / 2]
		h[(i - 1) / 2] = t
		i = (i - 1) / 2

static func _pop(h: Array) -> Vector3i:
	var top: Array = h[0]
	var last: Array = h.pop_back()
	if h:
		h[0] = last
		var i := 0
		while true:
			var l := i * 2 + 1
			if l >= h.size(): break
			if l + 1 < h.size() and h[l + 1][0] < h[l][0]: l += 1
			if h[i][0] <= h[l][0]: break
			var t: Array = h[i]
			h[i] = h[l]
			h[l] = t
			i = l
	return top[1]

# ---------------------------------------------------------------- fighting with all he has

## What Norm's player would press now, wherever on the two bars it lies. (Before: the longest pause first.)
const Plays := preload("res://tests/plays.gd")
func _order() -> Array:
	if Combat.target == null: return []
	var l: Array = Plays.turn(str(Main.args.get("tree", TREES[cls])), Plays.skills(), Combat.target).map(func(id: String) -> int: return Sheet.bar.find(id)).filter(func(i: int) -> bool: return i >= 0)
	return l + ([] if cls == "warrior" else [Sheet.bar.find("m_wand")])

## A boss that is above him: from the edge of his lair, then a few steps in, as anybody does who only wants to see.
func _looks_at(id: String) -> void:
	var a := {}
	for q: Dictionary in Zones.areas(): if q.get("boss", "") == id: a = q
	doing = "a look at %s" % id
	note("he goes to look at %s" % id)
	await _travels(a.x, a.z, float(a.r) + 6.0)
	if hero().down: return
	look_at_(a.x, a.z)
	await secs(1.0)
	await shot("the way into the lair")
	await _travels(a.x, a.z, 16.0, func() -> bool: return Combat.hero.in_fight)
	look_at_(a.x, a.z)
	await secs(0.6)
	await shot("the first sight of it")
	var b: Unit = null
	for u in Mobs.list: if u.id == id and not u.dead: b = u
	if b == null: return note("%s is not in his lair" % id)
	var e := every
	every = 5.0
	var t := played
	while played - t < 90.0 and not b.dead and not hero().down: await _fights(b)
	every = e
	note("%s (level %d): %.0f%% left after %.0f s, he has %.0f%%" % [b.name, b.level, b.share() * 100.0, played - t, Combat.hero.share() * 100.0])
