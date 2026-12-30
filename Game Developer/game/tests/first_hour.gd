extends Bot
## The first hour as a player has it, from the title on: a hero is made, he wakes, talks, takes, fells, loots, wears, learns, puts his talents, walks to Millbrook and falls upon King Gloop. By the real keys and the mouse, on the roads, never carried.
## Every 17 seconds of play a picture of what is on his screen, and a line in shots.txt: when, where, what he was about. It says where nothing happened for more than a minute, how long the ways were and where he stuck.
##     W=1920 H=1080 T=1500 MOST=1470 sh tools/play.sh first_hour C:/folder cls=magician        until=600 seconds of play      every=17      to=7 the level at which he goes home; from 8 on he also has to be over the border, in Moonwhisper Woods      from=4: not from the beginning, he starts in Millbrook at that level      Owner: Ross

const NAMES := {"warrior": "Robin", "magician": "Elowen"}
const TAKE := ["I will do it", "I'll do it"]
const GIVE := ["Thank you"]
const TREES := {"warrior": "berserker", "magician": "pyromancer"}

var cls := "warrior"
var every := 17.0
var ends := 4500.0
var level_end := 7
var doing := "the title"
var _last := -99.0
var _shot := 0
var _busy := false
var _log: FileAccess
var _event := 0.0            ## when something last happened to him: a blow, a talk, a thing in the hand
var _told := {}
var _seen_danger := {}
var _met := {}
var _own_places := false
var _P := PackedVector2Array()      ## the ways as points joined to each other
var _J: Array = []
var _asked := {}             ## who has been spoken with at which level
var gloop := false
var falls := 0
var _before := 0.0
var _still := []             ## the stretches in which nothing happened to him: [seconds, from when, what he was about]
var _lost := {}              ## area: how often it has felled him, and at which level
var _tries := {}             ## boss: ["L6 340 health 2 potions: 12% left" ...]
var _well := 1.0             ## how much health he had a moment ago: a win may lift him a level, and then he is whole
var _fell := -1.0            ## when he fell, until he is in a fight again
var _fell_at := Vector2.ZERO
var _crossed := false        ## he has stood in Moonwhisper Woods
var _book := ""              ## what his book holds: "plain", "only bosses", "empty"; with "(more on the map)" when somebody has a plain task for him
var _book_since := 0.0
var _books := {}             ## and for how many seconds in all
var _laid := {}              ## every piece that sprang out of somebody: id -> its rarity
var _took: Array = []        ## [level, rarity, name] of those he has taken from the ground

func play() -> void:
	cls = str(Main.args.get("cls", "warrior"))
	every = float(Main.args.get("every", "17"))
	ends = float(Main.args.get("until", "4500"))
	level_end = int(Main.args.get("to", "7"))
	_log = FileAccess.open(out.path_join("shots.txt"), FileAccess.WRITE)
	_own_places = not FileAccess.get_file_as_string("res://src/main.gd").contains("Places.start(")
	if _own_places:
		say("(main.gd does not set up what is built, the test does)")
		Places.start(main)
	Trial.watches = true
	_net()
	Bus.it.hit.connect(func(a: Unit, b: Unit, _n: float, _h: Dictionary) -> void:
		if a != Combat.hero and b != Combat.hero: return
		_event = played
		if _fell >= 0.0 and not hero().down:
			note("back in a fight %.0f s after the fall, %.0f m from where he fell" % [played - _fell, _fell_at.distance_to(Vector2(hero().at.x, hero().at.z))])
			_fell = -1.0)
	Bus.it.got.connect(func(i: Dictionary, _n: int) -> void:
		_event = played
		if i and Ui.panel == "" and Drops.belongs(i): _took.append([Sheet.level, str(i.rarity), str(i.name)]))
	Bus.it.quest.connect(func(id: String, s: String) -> void:
		_event = played
		if s != "step": note("quest %s: %s" % [id, s]))
	Bus.it.level_up.connect(func(l: int) -> void: note("LEVEL %d; he has on: %s; %s" % [l, _has_on(), _carries()]))
	Bus.it.felled.connect(func(u: Unit, _by: Unit) -> void:
		if u == Combat.hero:
			falls += 1
			for m: Unit in Mobs.list: if m is Boss and m.in_fight and not m.dead: _counts(m, "%.0f%% left" % (m.share() * 100.0))
			_fell = played
			_fell_at = Vector2(hero().at.x, hero().at.z)
			var a: Dictionary = Zones.area_at(hero().at.x, hero().at.z)
			var k := str(a.get("id", ""))
			_lost[k] = [int(_lost.get(k, [0, 0])[0]) + 1 if int(_lost.get(k, [0, 0])[1]) == Sheet.level else 1, Sheet.level]
			note("HE FELL in %s, felled by %s; %s about him" % [k, _by.name if _by else "-", Mobs.list.filter(func(m: Unit) -> bool: return m.in_fight and not m.dead).map(func(m: Unit) -> String: return "%s %d (%.0f%%)" % [m.name, m.level, m.share() * 100.0])])
		elif u is Boss: _counts(u, "WON with %.0f%%" % (_well * 100.0))
		if u.id == "king_gloop":
			gloop = true
			note("KING GLOOP fell"))
	Bus.it.refused.connect(_refused)
	await _title()
	await _wakes()
	if Main.args.has("from"): _later(int(Main.args.from))
	while played < ends and not (Sheet.level >= level_end and (_crossed and Quests.done.has("sb_dusk") if level_end >= 8 else gloop)):
		if hero().down or Combat.hero.dead:
			await _rises()
			continue
		if not await _next(): break
	await shot("the end")
	_still.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	note("the longest with nothing: %s" % str(_still.slice(0, 5)))
	_reads("the end")
	note("his book, in seconds: %s" % str(_books))
	for b: String in _tries: note("%s, %d times: %s" % [b, _tries[b].size(), " | ".join(_tries[b])])
	note("he has on at the end: %s; %s" % [_has_on(), _carries()])
	note("from the ground: %d pieces sprang out (%s), he took %d: %s; %d lie there still" % [_laid.size(), _by_rarity(_laid.values()), _took.size(), str(_took), Drops.list.size()])
	note("the end: level %d, %d coins, %d falls, King Gloop %s" % [Sheet.level, Sheet.coins, falls, "felled" if gloop else "still sits there"])

# ---------------------------------------------------------------- what he sees

func step(n := 1) -> void:
	for i in n:
		await super.step(1)
		if _own_places and is_instance_valid(Places.it): Places.tick(F, main.view.cam.global_position)
		_well = Combat.hero.share()
		if _busy: continue
		for q in Drops.list: if not _laid.has(q.id): _laid[q.id] = str(q.item.rarity)
		if played - _last >= every: await shot()
		if played - _event > 60.0 and not _told.has(int(_event)):
			_told[int(_event)] = true
			note("QUIET: nothing has happened for a minute")
		if _event > _before:
			if _event - _before > 45.0: _still.append([roundi(_event - _before), roundi(_before), doing])
			_before = _event
		for q: Dictionary in Trial.reds.duplicate():
			var k := "%s %s" % [q.shape, doing.get_slice("(", 0).get_slice(":", 1)]
			if not _seen_danger.has(k):
				_seen_danger[k] = true
				await shot("a shape on the ground")

## Not from the beginning: he stands in Millbrook at that level, in the suit he would have by then, with the errands behind him that lead there.
func _later(l: int) -> void:
	Sheet.set_level(l)
	Sheet.outfit(l, "common", false)
	Sheet.gain_coins(60)
	for q: String in Quests.table(): if q.begins_with("sb_") and int(Quests.row(q).level) < l: Quests.done[q] = 1
	Quests._stale = true
	tp(76, 908, 80, 900)
	note("(he begins in Millbrook at level %d, in %s)" % [l, _has_on()])

## How full his bags are, what he has in coins, what a vendor would give for the clothes and arms in them, and what the trainer asks for all that is open to him at his level.
func _carries() -> String:
	var full := 0
	var sells := 0
	for q: Dictionary in Sheet.bag:
		if q.is_empty(): continue
		full += 1
		if str(q.item.get("slot", "")) != "": sells += int(q.item.get("worth", 0))
	return "his bags %d of %d full; %d coins (and %d for the gear in them); %s" % [full, Sheet.bag.size(), Sheet.coins, sells, _asks()]

func _asks() -> String:
	var L := Sheet.can_learn(12).filter(func(q: Dictionary) -> bool: return int(q.level) <= Sheet.level)
	return "the trainer asks %d for %d that are open to him" % [L.reduce(func(n: int, q: Dictionary) -> int: return n + int(q.cost), 0), L.size()]

func _by_rarity(l: Array) -> String: return ", ".join(Items.RARITY.filter(func(r: String) -> bool: return r in l).map(func(r: String) -> String: return "%d %s" % [l.count(r), r]))

func _has_on() -> String:
	return ", ".join(Sheet.gear.values().filter(func(i: Dictionary) -> bool: return not i.is_empty()).map(func(i: Dictionary) -> String: return "%s (%s)" % [i.name, i.get("rarity", "")]))

## Has this place felled him twice as strong as he is now? Then he leaves it, as anybody does, until he has grown.
func _shuns(a: String) -> bool: return int(_lost.get(a, [0, 0])[0]) >= 2 and int(_lost[a][1]) == Sheet.level

func _counts(b: Unit, how: String) -> void: _tries.get_or_add(b.name, []).append("%.0f s, L%d, %.0f health, %d potions still: %s" % [played, Sheet.level, Combat.hero.hp_max, _potions(), how])

func note(t: String) -> void:
	say(t)
	_log.store_line("[%5.0f s] %s" % [played, t])
	_log.flush()

func shot(what := "") -> void:
	if _busy: return
	_busy = true
	_last = played
	_shot += 1
	var blind := DisplayServer.get_name() == "headless"      # nothing is drawn then: the line alone
	for i in 3:
		await get_tree().process_frame
		Ui.step(0.0)
	if not blind: await RenderingServer.frame_post_draw
	var im: Image = null if blind else get_viewport().get_texture().get_image()
	if im: im.save_jpg(out.path_join("%03d.jpg" % _shot), 0.88)
	var t := Combat.target
	_log.store_line("%03d  %5.0f s  L%d  hp %3.0f%%  %6.0f,%6.0f  board '%s'  target %s  | %s%s" % [_shot, played, Sheet.level, Combat.hero.share() * 100.0, hero().at.x, hero().at.z, Ui.panel, t.name if t else "-", doing, "  ** " + what if what else ""])
	_log.flush()
	_busy = false

# ---------------------------------------------------------------- the title, the making, waking

func _title() -> void:
	Ui.open("title")
	await secs(1.0)
	await shot("the title as it comes")
	await secs(3.0)
	mouse(Vector2(800, 520))
	await secs(1.5)
	doing = "a new hero"
	await press_on("New hero")
	await secs(1.2)
	await shot("the making of a hero as it comes")
	var m: UiPanel = Ui.get_panel("make")
	if cls == "magician":
		var b: Array = m._left.find_children("*", "Button", true, false).filter(func(q: Button) -> bool: return not q.is_queued_for_deletion())
		click((b[1] as Button).get_global_rect().get_center())
		await secs(0.6)
		await press_on("Woman")
		await secs(0.6)
	await press_on("Step into the world")      # as one does: without a name
	await secs(0.5)
	await shot("without a name")
	await press_on("As chance will have it")
	await secs(0.6)
	m._field.grab_focus()
	await get_tree().process_frame
	for c: String in NAMES[cls]:
		var e := InputEventKey.new()
		e.keycode = OS.find_keycode_from_string(c.to_upper())
		e.physical_keycode = e.keycode
		e.unicode = c.unicode_at(0)
		e.pressed = true
		_send(e)
		e = e.duplicate()
		e.pressed = false
		_send(e)
		await secs(0.12)
	for i in 6: await get_tree().process_frame      # the field tells its text at a frame's end
	want(m.name_ == NAMES[cls], "the name is typed by the keys ('%s')" % m.name_)
	await secs(0.5)
	await shot("ready to go")
	await press_on("Step into the world")

func _wakes() -> void:
	doing = "he wakes and looks about him"
	_event = played
	await secs(0.4)
	await shot("the first sight of the world")
	want(Sheet.name == NAMES[cls] and Sheet.cls == cls, "he stands in the world: %s, %s" % [Sheet.name, Sheet.cls])
	await secs(2.5)
	await shot("the first words")
	await secs(5.0)
	for i in 4:      # he looks round
		var to: float = main.view.yaw + PI * 0.5
		for j in 20:
			main.view.yaw = lerp_angle(main.view.yaw, to, 0.18)
			await step()
		await secs(0.6)
		await shot("he looks round, %d" % (i + 1))
	var see := Folk.list.filter(func(q: Dictionary) -> bool: return q.mark != "").map(func(q: Dictionary) -> String: return "%s %s %.0f m" % [q.name, q.mark, q.d])
	note("people with a sign over them near where he wakes: %s" % str(see))

# ---------------------------------------------------------------- what he does next

## What his book holds now; a line in the diary when that changes.
func _reads(now := "") -> void:
	var plain := Quests.log.filter(func(q: Dictionary) -> bool: return not Quests.hard(q.id))
	var more := _signs()
	if now == "": now = "plain" if plain else ("only bosses" if Quests.log else "empty") + (" (more on the map)" if more else "")
	if now == _book: return
	if _book: _books[_book] = int(_books.get(_book, 0)) + roundi(played - _book_since)
	if _book and _book != "plain": note("BOOK: %s for %.0f s" % [_book, played - _book_since])
	if now != "plain" and now != "the end": note("BOOK at level %d: %s; in it %s; signs on the map: %s" % [Sheet.level, now, str(Quests.log.map(func(q: Dictionary) -> String: return q.id)), str(more.map(func(m: Dictionary) -> String: return m.id))])
	_book = now
	_book_since = played

## The bright signs on the great map of people who have a plain task for him, in the zones he has been in.
func _signs() -> Array:
	return Quests.marks().filter(func(m: Dictionary) -> bool: return m.kind == "!" and not m.dim and not Quests.hard(m.id) and Zones.at(m.at.x, m.at.z) in _zones())

func _zones() -> Array: return ["sunblossom", "moonwhisper"] if _crossed else ["sunblossom"]

func _next() -> bool:
	await _wears()
	await _puts_talents()
	var H := Vector2(hero().at.x, hero().at.z)
	if not _crossed and Zones.at(H.x, H.y) == "moonwhisper":
		_crossed = true
		note("OVER THE BORDER at level %d" % Sheet.level)
	_reads()
	# in a camp: who has something for him, the nearest first
	var who := ""
	var least := 130.0
	for q: String in Folk.people:
		var p: Person = Folk.people[q]
		var l: Array = Quests.of(q)
		if l.is_empty() or not l[0][1] in ["ready", "open"] and not l.any(func(z: Array) -> bool: return z[1] in ["ready", "open"]): continue
		if _asked.get(q, "") == str(l): continue
		var d := H.distance_to(Vector2(p.at.x, p.at.z))
		if d < least:
			least = d
			who = q
	if who:
		await _talks(who)
		_asked[who] = str(Quests.of(who))
		return true
	if Zones.hub_at(H.x, H.y) and not _told.has("asks%d" % Sheet.level):
		_told["asks%d" % Sheet.level] = true
		note("in %s at level %d with %d coins: %s" % [Zones.hub_at(H.x, H.y).id, Sheet.level, Sheet.coins, _asks()])
	# a trainer with something new he can pay for
	if Zones.hub_at(H.x, H.y) and int(_asked.get("trainer", 0)) < Sheet.level and Sheet.can_learn(12).any(func(q: Dictionary) -> bool: return q.get("ok", false)):
		var tr := {"warrior": {"hearthglade": "brannoc", "millbrook": "kester", "lanternroot": "jorun"}, "magician": {"hearthglade": "ilsabet", "millbrook": "linnet", "lanternroot": "celandine"}}
		var h := str(Zones.hub_at(H.x, H.y).id)
		if tr[cls].has(h):
			_asked["trainer"] = Sheet.level
			await _learns(tr[cls][h])
			return true
	if not Quests.log.any(func(q: Dictionary) -> bool: return q.id == "sb_teacher" and not q.ready) and await _shops(): return true
	# his quests: one that is ready, else the one nearest by
	var best := {}
	var cost := INF
	for q: Dictionary in Quests.log:
		var w := _where_to(q)
		if w.is_empty(): continue
		var c: float = H.distance_to(w.at) + (float(Quests.row(q.id).level) - Sheet.level) * 160.0
		if w.kind == "boss" and Sheet.level < 6: c += 2000.0
		if _shuns(str(w.get("area", {}).get("id", ""))): continue
		if c < cost:
			cost = c
			best = w
	# nothing plain in it: the map shows who has something
	if best.is_empty() or best.kind == "boss" and not Quests.log.any(func(q: Dictionary) -> bool: return not Quests.hard(q.id)):
		var m := _signs().filter(func(q: Dictionary) -> bool: return int(_asked.get("sign " + q.id, 0)) < 2)
		if m:
			m.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return dist(a.at.x, a.at.z) < dist(b.at.x, b.at.z))
			_asked["sign " + m[0].id] = int(_asked.get("sign " + m[0].id, 0)) + 1
			note("nothing plain in his book: he goes to the sign of %s on the map, %.0f m" % [m[0].who, dist(m[0].at.x, m[0].at.z)])
			await _talks(m[0].who)
			return true
	if best and not (best.kind == "boss" and Sheet.level < 5):
		await _does_quest(best)
		return true
	# nothing in his book for him: he fells what is of his level
	var a := _area()
	doing = "no quest fits, he hunts in %s" % a.name
	if not _told.has("hunt%d" % Sheet.level):
		_told["hunt%d" % Sheet.level] = true
		note("NO QUEST: at level %d nothing is left to do but to hunt (%s); his book: %s" % [Sheet.level, a.id, str(Quests.log.map(func(q: Dictionary) -> String: return q.id))])
	await _hunts(a.mobs.map(func(m: Dictionary) -> String: return m.id), a)
	return true

func _area() -> Dictionary:
	var best := {}
	var least := INF
	for a: Dictionary in Zones.areas():
		if not a.get("zone", "") in _zones(): continue
		if _shuns(a.id): continue
		for m: Dictionary in a.get("mobs", []):
			var d := absf((float(m.levels[0]) + float(m.levels[1])) * 0.5 - Sheet.level)
			if d < least:
				least = d
				best = a
	return best

func _where_to(q: Dictionary) -> Dictionary:
	var r := Quests.row(q.id)
	if q.ready:
		var e := Quests.ender(q.id)
		var at: Variant = Folk.place(e)
		return {} if at == null else {"kind": "give", "who": e, "at": Vector2(at.x, at.z), "id": q.id}
	for i: int in r.tasks.size():
		var t: Dictionary = r.tasks[i]
		if int(q.counts[i]) >= int(t.n): continue
		match t.kind:
			"talk":
				var at: Variant = Folk.place(Quests.mine(t.of))
				return {} if at == null else {"kind": "give", "who": Quests.mine(t.of), "at": Vector2(at.x, at.z), "id": q.id}
			"do":
				if t.of in ["craft", "scroll"]:
					var by: Variant = Folk.place(str(t.by))
					return {} if by == null else {"kind": t.of, "who": t.by, "at": Vector2(by.x, by.z), "id": q.id, "n": int(t.n) - int(q.counts[i])}
				if t.of == "learn" and not Sheet.can_learn(12).any(func(s: Dictionary) -> bool: return s.get("ok", false)): return {}      # he cannot pay for it yet
				return {"kind": t.of, "at": Vector2(hero().at.x, hero().at.z), "id": q.id}
			"boss":
				var a := Quests.homes([t.of])
				return {} if a.is_empty() else {"kind": "boss", "boss": t.of, "at": Vector2(a[0].x, a[0].z), "id": q.id, "area": a[0]}
			"reach": return {"kind": "reach", "at": Vector2(Quests.place(t.of).x, Quests.place(t.of).z), "id": q.id}
			_:
				var mobs: Array = t.get("from", Quests._list(t.of))
				var l: Array = [Quests.place(t.at)] if t.has("at") else Quests.homes(mobs)
				l = l.filter(func(a: Dictionary) -> bool: return not a.is_empty())
				if l.is_empty(): continue
				l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return dist(a.x, a.z) + _too_much(a, mobs) < dist(b.x, b.z) + _too_much(b, mobs))
				return {"kind": "gather" if t.kind == "gather" and t.has("at") and not t.has("from") else "hunt", "mobs": mobs, "at": Vector2(l[0].x, l[0].z), "area": l[0], "id": q.id, "i": i}
	return {}

## A place whose beasts are above him is as good as far away.
func _too_much(a: Dictionary, mobs: Array) -> float:
	for m: Dictionary in a.get("mobs", []): if m.id in mobs: return maxf(0.0, (float(m.levels[0]) + float(m.levels[1])) * 0.5 - Sheet.level) * 200.0
	return 0.0

func _does_quest(w: Dictionary) -> void:
	var n := str(Quests.row(w.id).name)
	match w.kind:
		"give":
			doing = "'%s': to %s" % [n, w.who]
			await _talks(w.who)
		"hunt":
			doing = "'%s': hunting %s" % [n, str(w.mobs)]
			await _hunts(w.mobs, w.area)
		"gather":
			doing = "'%s': gathering" % n
			await _gathers(w)
		"reach":
			doing = "'%s': to the place" % n
			await _travels(w.at.x, w.at.y, 5.0)
			await secs(3.0)
			await shot("there")
		"boss":
			doing = "'%s': the way to the lair" % n
			await _boss(w)
		"wear":
			doing = "'%s': something to put on" % n
			_told.erase("wear")
			await _wears(true)
		"learn":
			doing = "'%s': to the trainer" % n
			await _learns({"warrior": "brannoc", "magician": "ilsabet"}[cls])
		"talent":
			doing = "'%s': a talent" % n
			await _puts_talents()
			await step(5)
		"craft":      # the maker's board: he looks for the gloves the quest speaks of and has them made; are there none, the first thing that can be made
			doing = "'%s': has it made" % n
			if await _says(w.who, ["Can you make me something?"]):
				await shot("has it made")
				if Ui.panel == "craft":
					var can := Craft.list(Folk.who(w.who).craft, cls).filter(func(m: Dictionary) -> bool: return m.why == "")
					var pair := can.filter(func(m: Dictionary) -> bool: return str(m.item.get("slot", "")) == "hands")
					if pair.is_empty(): note("no gloves can be made here; what can: %s" % str(can.map(func(m: Dictionary) -> String: return str(m.item.name))))
					var it_: Dictionary = {} if can.is_empty() else (pair if pair else can)[0]
					for b in _buttons(): if it_ and _words_of(b) == str(it_.item.name):
						await _press(b)
						break
					await secs(1.0)
					await shot("what he wants made, on himself")
					for b in _buttons(): if _words_of(b) == "Make" and not b.disabled:
						await _press(b)
						break
					await until(func() -> bool: return it_ and Sheet.count(str(it_.id)) > 0, 6.0)
					if it_: note("%s has made him %s for %d coins" % [Folk.people[w.who].row.name, it_.item.name, it_.coins] if Sheet.count(str(it_.id)) > 0 else "the board does not make %s" % it_.item.name)
				else:
					for b in _buttons(): if " coins)" in _words_of(b):
						await _press(b)
						break
			await _shut()
			await _wears(true)
		"scroll":
			doing = "'%s': has it read" % n
			await _says(w.who, ["Read one of my scrolls for me", "Another one"].slice(0, w.n))
			await shot("has it read")
			await _shut()
		_: note("he does not know what '%s' asks for" % n)

# ---------------------------------------------------------------- people

func _talks(who: String) -> void:
	var p: Person = Folk.people[who]
	doing = "to %s" % p.row.name
	if not await _travels(p.at.x, p.at.z, 2.2): return
	look_at_(p.at.x, p.at.z)
	await step(3)
	if not _met.has(who): await shot("before %s" % p.row.name)
	if Folk.near().get("id", "") != who:
		var t := played
		for i in 12:      # a child runs about: after her
			await go(p.at.x, p.at.z, 1.2, 1.2)
			if Folk.near().get("id", "") == who: break
		note("%.0f s after %s until he could speak with her" % [played - t, p.row.name])
		if Folk.near().get("id", "") != who: note("E speaks to %s and not to %s" % [str(Folk.near().get("name", "nobody")), p.row.name])
	act("use")
	await step(8)
	if Ui.panel == "":
		note("the key does not open a talk with %s; he clicks on him" % p.row.name)
		var g: Variant = UiHud.on_glass(p.at + Vector3(0, 1.0, 0))
		if g != null: click(g, MOUSE_BUTTON_RIGHT)
		await step(8)
	if Ui.panel == "": Folk.speak(who)
	await step(4)
	for i in 14:
		if Ui.panel == "" : break
		await secs(2.5)      # he reads
		if not _met.has(who + Ui.panel + str(i)) or i == 0: await shot("talk with %s" % p.row.name)
		_met[who + Ui.panel + str(i)] = true
		_event = played
		var l := _buttons()
		var hit := false
		for w: String in TAKE + GIVE:
			for b in l:
				if _words_of(b) != w: continue
				if b.disabled:
					var pick := l.filter(func(q: Button) -> bool: return q.has_meta("pick"))
					if pick.is_empty(): continue
					await _press(_best(pick))
					await shot("a pick")
				if b.disabled: continue
				await _press(b)
				hit = true
				break
			if hit: break
		if hit: continue
		for q: Array in Quests.of(who):      # a quest by its name
			if not q[1] in ["open", "ready"]: continue
			for b in l: if _words_of(b) == str(Quests.row(q[0]).name):
				await _press(b)
				hit = true
				break
			if hit: break
		if not hit: break
	_met[who] = true
	await _shut()

func _best(pick: Array) -> Button: return pick[0]

func _learns(who: String) -> void:
	var p: Person = Folk.people[who]
	doing = "to %s, the trainer" % p.row.name
	if not await _travels(p.at.x, p.at.z, 2.0): return
	look_at_(p.at.x, p.at.z)
	await step(3)
	act("use")
	await step(8)
	for i in 5:
		if Ui.panel == "trainer" or Ui.panel == "": break
		await secs(1.5)
		await shot("talk with the trainer")
		var hit := false
		for w: String in ["Teach me something", "Something else", "I am on my way", "I'm on my way"] + TAKE + GIVE:
			for b in _buttons(): if _words_of(b) == w and not b.disabled:
				await _press(b)
				hit = true
				break
			if hit: break
		if not hit: break
	if Ui.panel != "trainer":
		note("he does not come to the trainer's board with %s (board '%s', says %s)" % [who, Ui.panel, str(_choices())])
		await _shut()
		return
	await secs(2.0)
	await shot("the trainer's board")
	var had := Sheet.known.size()
	var purse := "%d coins, %s" % [Sheet.coins, _asks()]
	for b in _buttons(): if _words_of(b).begins_with("Learn all") and not b.disabled:
		await _press(b)
		break
	await secs(1.0)
	await shot("learnt")
	note("learnt %d new; before: %s; after: %d coins; the bar: %s" % [Sheet.known.size() - had, purse, Sheet.coins, str(Sheet.bar.slice(0, 12))])
	await _shut()

func _shut() -> void:
	for i in 6:
		if Ui.panel == "": return
		tap(KEY_ESCAPE)
		await step(6)
		if Ui.panel == "menu":
			tap(KEY_ESCAPE)
			await step(6)

func _buttons() -> Array[Button]:
	var o: Array[Button] = []
	_gather(get_tree().root, o)
	return o
func _gather(n: Node, o: Array[Button]) -> void:
	if n is CanvasItem and not n.is_visible_in_tree(): return
	if n is Button and not n.is_queued_for_deletion(): o.append(n)
	for c in n.get_children(): _gather(c, o)
func _words_of(b: Button) -> String: return b.text if b.text else str(b.get_meta("words", ""))
func _choices() -> Array: return _buttons().map(_words_of).filter(func(w: String) -> bool: return w != "")
func _press(b: Button) -> void:
	var s := b.get_parent()
	while s and not s is ScrollContainer: s = s.get_parent()
	if s: (s as ScrollContainer).ensure_control_visible(b)
	await get_tree().process_frame
	click(b.get_global_rect().get_center())
	await step(8)

## Speaks with somebody and chooses these words one after the other (a word is enough). True if all of them were there.
func _says(who: String, words: Array) -> bool:
	var p: Person = Folk.people[who]
	doing = "to %s" % p.row.name
	if not await _travels(p.at.x, p.at.z, 2.2): return false
	look_at_(p.at.x, p.at.z)
	await step(3)
	await shot("before %s" % p.row.name)
	act("use")
	await step(10)
	if Ui.panel == "":
		note("the key opens no talk with %s (near: %s)" % [p.row.name, str(Folk.near().get("name", "nobody"))])
		Folk.speak(who)
		await step(6)
	for w: String in words:
		await secs(1.2)
		var hit := false
		for turn_ in 4:
			for b in _buttons(): if w in _words_of(b) and not b.disabled:
				await _press(b)
				hit = true
				break
			if hit: break
			var past := false      # a task lies before it: not now
			for b in _buttons(): if _words_of(b) in ["Not now", "Something else"] and not b.disabled:
				await _press(b)
				past = true
				break
			if not past: break
			await secs(0.8)
		if not hit:
			note("no '%s' with %s; there is %s" % [w, p.row.name, str(_choices())])
			return false
	await secs(1.0)
	return true

# ---------------------------------------------------------------- the stalls

const STALLS := {"hearthglade": {"arms": "pim", "potions": "pim"}, "millbrook": {"arms": "bergit", "potions": "ellery"}, "lanternroot": {"arms": "gareth", "potions": "tamsin"}}
var _bought := {}            ## stall: the level at which he was there last
var _price := 0              ## what a healing potion costs, once he has seen it

func _potions() -> int: return Sheet.bag.reduce(func(n: int, p: Dictionary) -> int: return n + (int(p.n) if not p.is_empty() and str(p.item.id).begins_with("potion_health") else 0), 0)

func _stalls(hub_: String) -> Dictionary: return STALLS.get(hub_, {})

## With coins in his pocket he looks in at the stalls of the town: once a level for something to wear, and for potions whenever he has fewer than three. True: he was at one.
func _shops() -> bool:
	if Main.args.get("shop", "1") == "0" or Sheet.level < 2: return false
	var s := _stalls(str(Zones.hub_at(hero().at.x, hero().at.z).get("id", "")))
	if s.is_empty(): return false
	if Sheet.coins >= 15 and int(_bought.get(s.arms, 0)) < Sheet.level:
		_bought[s.arms] = Sheet.level
		await _buys(s.arms)
		return true
	if s.potions != s.arms and _potions() < 3 and Sheet.coins >= maxi(5, _price) and int(_bought.get("sip", -1)) != Sheet.coins:
		await _buys(s.potions)
		_bought["sip"] = Sheet.coins
		return true
	return false

func _buys(who: String) -> void:
	if not await _says(who, ["Show me what you have"]): return
	await secs(2.0)
	if not _met.has("stall " + who): await shot("the stall of %s" % who)
	_met["stall " + who] = true
	await _sells()
	var got := []
	for round_ in 9:
		var best := ""
		var most := 0.0
		for w: Dictionary in Trade.now.get("sells", []):
			if int(w.cost) > Sheet.coins or Sheet.why_not(w.item) != "": continue
			var id := str(w.item.id)
			var good := 0.0
			if id.begins_with("potion_health"):
				_price = int(w.cost)
				if _potions() < 5: good = 0.5 if _potions() < 3 else 0.01
			elif str(w.item.get("slot", "")) != "" and not w.item.name in got:
				if w.item.slot == "offhand" and int(Sheet.gear.get("weapon", {}).get("hands", 1)) == 2 or int(w.item.get("hands", 1)) == 2 and not Sheet.gear.get("offhand", {}).is_empty(): continue
				good = (_worth(w.item) - _best_of(w.item.slot)) / float(w.cost)
			if good > most:
				most = good
				best = str(w.item.name)
		if best == "": break
		var had := Sheet.coins
		for b in _buttons(): if str(b.get_meta("words", "")) == best:
			await _press(b)
			break
		await secs(0.6)
		if Sheet.coins == had:
			note("%s is not to be bought with a click" % best)
			break
		got.append(best)
	await secs(0.6)
	if got: note("bought of %s: %s; %d coins left" % [who, ", ".join(got), Sheet.coins])
	await _shut()

## At an open stall: a right click on each piece of gear that is no better than what he wears. Materials he keeps, for the smith and the tailor.
func _sells() -> void:
	var had := Sheet.coins
	var names := []
	for p in Sheet.BAG:
		var q: Dictionary = Sheet.bag[p]
		if q.is_empty() or str(q.item.get("slot", "")) == "" or int(q.item.get("worth", 0)) <= 0: continue
		var slot := "trinket1" if q.item.slot == "trinket" else str(q.item.slot)
		if Sheet.why_not(q.item) == "" and _worth(q.item) > _worth(Sheet.gear.get(slot, {})) and _worth(q.item) >= _best_of(q.item.slot): continue
		var board := Ui.get_panel("bag")
		if board == null or not board.is_visible_in_tree(): return note("no bag stands beside the stall: nothing can be sold")
		var c: UiCells = board.find_children("*", "UiCells", true, false)[0]
		var name_ := str(q.item.name)
		var before := Sheet.coins
		click(c.get_global_transform() * c.rect(p).get_center(), MOUSE_BUTTON_RIGHT)
		await secs(0.5)
		if Sheet.coins == before: note("a right click at the stall does not sell %s" % name_)
		else: names.append(name_)
	if names: note("sold %s for %d coins" % [", ".join(names), Sheet.coins - had])

# ---------------------------------------------------------------- what he carries

func _worth(i: Dictionary) -> float:
	if i.is_empty(): return 0.0
	var s := 0.0
	for k: String in i.get("stats", {}): s += float(i.stats[k]) * (2.0 if k == ("strength" if cls == "warrior" else "intellect") else 1.0 if k in ["crit", "haste", "stamina"] else 0.05)
	if i.has("dmg"): s += (float(i.dmg[0]) + float(i.dmg[1])) / 2.0 / maxf(0.5, float(i.get("speed", 2.0))) * 6.0
	return s + float(i.get("armour", 0)) * 0.05

## The best he has for a place, on him or in his bags: of two new swords he puts on one, and buys no third.
func _best_of(slot: String) -> float:
	var o := _worth(Sheet.gear.get("trinket1" if slot == "trinket" else slot, {}))
	for q: Dictionary in Sheet.bag: if not q.is_empty() and str(q.item.get("slot", "")) == slot and Sheet.why_not(q.item) == "": o = maxf(o, _worth(q.item))
	return o

func _wears(must := false) -> void:
	var l := []
	for p in Sheet.bag.size():
		var q: Dictionary = Sheet.bag[p]
		if not q.is_empty() and str(q.item.get("kind", "")) == "bag" and Sheet.bags.any(func(b: Dictionary) -> bool: return b.is_empty()) and p < Sheet.BAG: l.append(p)
		if q.is_empty() or str(q.item.get("slot", "")) == "" or Sheet.why_not(q.item) != "": continue
		var slot := str(q.item.slot)
		var now: Dictionary = Sheet.gear.get("trinket1" if slot == "trinket" else slot, {})
		if slot == "offhand" and int(Sheet.gear.get("weapon", {}).get("hands", 1)) == 2: continue
		if must or _worth(q.item) > _worth(now) * 1.02 + 0.01 and _worth(q.item) >= _best_of(slot): l.append(p)
	if l.is_empty(): return
	var was := doing
	doing = "his bag: something better to wear"
	act("bag")
	await secs(0.8)
	var first := not _told.has("wear")
	_told["wear"] = true
	if Ui.panel != "bag" and not "bag" in Ui.shown: note("the key for the bag opens '%s'" % Ui.panel)
	for p: int in l:
		if Sheet.bag[p].is_empty(): continue
		var c: UiCells = Ui.get_panel("bag").find_children("*", "UiCells", true, false)[0]
		var at: Vector2 = c.get_global_transform() * c.rect(p).get_center()
		mouse(at)
		await secs(0.8)
		if first: await shot("the bag, a card beside the pointer")
		var name_ := str(Sheet.bag[p].item.name)
		var slot_ := str(Sheet.bag[p].item.get("slot", ""))
		var places := Sheet.bag.size()
		click(at, MOUSE_BUTTON_RIGHT)
		await secs(0.4)
		if slot_ == "": note("he hangs up %s: %d places before, %d now" % [name_, places, Sheet.bag.size()])
		elif str(Sheet.gear.get("trinket1" if slot_ == "trinket" else slot_, {}).get("name", "")) != name_ and str(Sheet.gear.get("trinket2", {}).get("name", "")) != name_: note("a right click does not put on %s (%s)" % [name_, slot_])
		else: _event = played
		if first: await shot("worn")
		if must: break
	mouse(Vector2(800, 5))
	await _shut()
	doing = was

func _puts_talents() -> void:
	if Sheet.points_free() <= 0 or Sheet.level < 2: return
	var was := doing
	doing = "his talents"
	act("talents")
	await secs(1.2)
	if not "talents" in Ui.shown: return note("the key for the talents opens '%s'" % Ui.panel)
	if not _told.has("talents"): await shot("the talents as they come")
	for round_ in 12:
		if Sheet.points_free() <= 0: break
		var n := Sheet.points_free()
		for k: Control in Ui.get_panel("talents")._trees:
			for q: String in k.by:
				if Talents.why_not(q) != "": continue
				var p: Vector2 = k.get_global_transform() * k._rect(k.by[q]).get_center()
				mouse(p)
				await secs(0.6)
				if not _told.has("talents"): await shot("a talent under the pointer")
				click(p)
				await secs(0.3)
				_told["talents"] = true
				break
			if Sheet.points_free() < n: break
		if Sheet.points_free() == n: break
	_event = played
	await secs(0.5)
	mouse(Vector2(800, 5))
	await _shut()
	doing = was

# ---------------------------------------------------------------- the ways

func _net() -> void:
	var R: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Land.folder + "/roads.json"))
	for w: Dictionary in R.roads:
		var last := -1
		for q: Array in w.pts:
			var v := Vector2(q[0], q[2])
			if last >= 0 and v.distance_to(_P[last]) < 3.0: continue
			_P.append(v)
			_J.append([])
			var i := _P.size() - 1
			if last >= 0:
				_J[i].append(last)
				_J[last].append(i)
			last = i
	for i in _P.size(): for j in range(i + 1, _P.size()): if absf(_P[i].x - _P[j].x) < 9.0 and absf(_P[i].y - _P[j].y) < 9.0 and not j in _J[i]:
		_J[i].append(j)
		_J[j].append(i)

func _nearest_on(p: Vector2) -> int:
	var b := 0
	for i in _P.size(): if _P[i].distance_squared_to(p) < _P[b].distance_squared_to(p): b = i
	return b

func _way(a: Vector2, b: Vector2) -> PackedVector2Array:
	var o := PackedVector2Array()
	if a.distance_to(b) < 45.0: return PackedVector2Array([b])
	var s := _nearest_on(a)
	var e := _nearest_on(b)
	if _P[s].distance_to(a) + _P[e].distance_to(b) > a.distance_to(b): return PackedVector2Array([b])
	var D := {s: 0.0}
	var from := {}
	var open_ := [s]
	while open_.size():
		var k := 0
		for i in open_.size(): if D[open_[i]] < D[open_[k]]: k = i
		var u: int = open_.pop_at(k)
		if u == e: break
		for v: int in _J[u]:
			var d: float = D[u] + _P[u].distance_to(_P[v])
			if d < D.get(v, INF):
				if not D.has(v): open_.append(v)
				D[v] = d
				from[v] = u
	if not D.has(e) or D[e] > a.distance_to(b) * 1.7 and _open(a, b): return PackedVector2Array([b])      # as anybody does: straight over the field, when the road goes far about
	var u2 := e
	while u2 != s:
		o.append(_P[u2])
		u2 = from[u2]
	o.append(_P[s])
	o.reverse()
	o.append(b)
	return o

## Can he go straight there: no deep water between, no wall of rock.
func _open(a: Vector2, b: Vector2) -> bool:
	var n := int(a.distance_to(b) / 2.0)
	for i in n:
		var p := a.lerp(b, float(i) / n)
		if World.water(p.x, p.y) > World.height(p.x, p.y) + 1.0 or World.normal(p.x, p.y).y < 0.72: return false
	return true

## So near he comes to a point of his way before he looks to the next.
func _close(_p: Vector2) -> float: return 3.5

## There on foot, along the ways, turning the eye as a hand does. Who falls upon him is fought first. False: he did not come there.
func _travels(x: float, z: float, r := 3.0, stop := Callable()) -> bool:
	var t0 := played
	var far := dist(x, z)
	for try_ in 6:
		var W := _way(Vector2(hero().at.x, hero().at.z), Vector2(x, z))
		var i := 0
		var best := INF
		var since := 0.0
		var side_ := 1.0
		var walls := 0
		hold("forward")
		while i < W.size():
			var last := i == W.size() - 1
			var d := dist(W[i].x, W[i].y)
			if d < (r if last else _close(W[i])):
				i += 1
				best = INF
				since = 0.0
				continue
			if stop.is_valid() and stop.call(): break
			if hero().down: break
			if Combat.hero.in_fight and _foe_near(14.0): break
			if d < best - 0.4:
				best = d
				since = 0.0
			since += F
			var to := atan2(W[i].x - hero().at.x, W[i].y - hero().at.z)
			if since > 1.2: to += side_ * 1.1
			if since > 2.6:
				side_ = -side_
				since = 0.7
				if randf() < 0.4: act("jump")
				if not _told.has("stuck%d_%d" % [int(hero().at.x / 8.0), int(hero().at.z / 8.0)]):
					_told["stuck%d_%d" % [int(hero().at.x / 8.0), int(hero().at.z / 8.0)]] = true
					note("STUCK at %.1f, %.1f on the way to %.0f, %.0f" % [hero().at.x, hero().at.z, x, z])
				walls += 1
				if walls % 3 == 0:      # he stands in a corner: back out of it, then round it
					best = INF
					since = 0.0
					for q: Array in [[to + PI + randf_range(-0.6, 0.6), 3.5], [to + (1.5 if randf() < 0.5 else -1.5), 3.0]]:
						var u := played
						while played - u < q[1] and not hero().down and not Combat.hero.in_fight:
							main.view.yaw = lerp_angle(main.view.yaw, q[0], 0.2)
							await step()
					W = _way(Vector2(hero().at.x, hero().at.z), Vector2(x, z))
					i = 0
					continue
			main.view.yaw = lerp_angle(main.view.yaw, to, 0.16)
			await step()
			if played - t0 > 420.0: break
		let("forward")
		await step()
		if hero().down: return false
		if stop.is_valid() and stop.call(): return true
		if Combat.hero.in_fight and _foe_near(14.0):
			await _fights(null)
			await _loots()
			continue
		if dist(x, z) <= r + 1.5: break
		if played - t0 > 420.0:
			note("he did not come from %.0f m away to %.0f, %.0f in seven minutes" % [far, x, z])
			return false
	if far > 150.0: note("a way of %.0f m (as the bird flies) took %.0f s" % [far, played - t0])
	return dist(x, z) <= r + 3.0

func _foe_near(r: float) -> Unit:
	var best: Unit = null
	for u in Mobs.list: if not u.dead and u.foe and u.in_fight and u.far(Combat.hero) < r and (best == null or u.far(Combat.hero) < best.far(Combat.hero)): best = u
	return best

func _rises() -> void:
	doing = "he has fallen"
	await secs(1.0)
	await shot("fallen")
	await secs(3.0)
	await shot("and what the glass says")
	var l := _buttons().filter(func(b: Button) -> bool: return _words_of(b).begins_with("Rise"))
	if l:      # outside the lair, unless he has drunk all his potions and can pay for new ones
		var b: Button = l[-1] if _potions() == 0 and Sheet.coins >= 2 * maxi(5, _price) else l[0]
		note("he takes '%s' of %s; %d potions, %d coins" % [_words_of(b), str(l.map(_words_of)), _potions(), Sheet.coins])
		await _press(b)
	await secs(1.5)
	if hero().down: Folk.rise()
	await secs(1.0)
	await shot("risen")

# ---------------------------------------------------------------- hunting, gathering, taking

func _hunts(mobs: Array, area: Dictionary) -> void:
	if dist(area.x, area.z) > float(area.r) + 10.0:
		await _travels(area.x, area.z, float(area.r) * 0.75)
		return
	if Combat.hero.in_fight and _foe_near(30.0):      # who is at him comes before who still sleeps
		await _fights(_foe_near(30.0))
		await _loots()
		return
	await _rests()
	var to: Unit = null
	for u in Mobs.list:
		if u.dead or not u.foe or not u.id in mobs or u.rank == "boss" or u.level > Sheet.level + 3: continue
		if to == null or u.far(Combat.hero) < to.far(Combat.hero): to = u
	if to == null or to.far(Combat.hero) > 90.0:
		var a := randf() * TAU
		await _travels(area.x + sin(a) * area.r * 0.5, area.z + cos(a) * area.r * 0.5, 4.0, func() -> bool: return Mobs.list.any(func(u: Unit) -> bool: return not u.dead and u.id in mobs and u.far(Combat.hero) < 25.0))
		await secs(1.0)
		return
	var k := "met " + to.id
	if not _met.has(k): await _travels(to.at.x, to.at.z, 14.0, func() -> bool: return to.dead)
	if not _met.has(k):
		look_at_(to.at.x, to.at.z)
		await secs(0.4)
		await shot("the first %s" % to.name)
	_met[k] = true
	await _travels(to.at.x, to.at.z, 5.0 if cls == "warrior" else 20.0, func() -> bool: return to.dead or to.far(Combat.hero) < (5.0 if cls == "warrior" else 20.0))
	if to.dead or hero().down: return
	await _fights(to)
	await _loots()

func _gathers(w: Dictionary) -> void:
	if dist(w.at.x, w.at.y) > float(w.area.r) + 10.0:
		await _travels(w.at.x, w.at.y, float(w.area.r) * 0.7)
		return
	var l := Finds._things.filter(func(t: Dictionary) -> bool: return t.get("quest", "") == w.id and not Finds._gone(t.id))
	if l.is_empty(): return note("nothing to gather lies there for %s" % w.id)
	l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return dist(a.at.x, a.at.z) < dist(b.at.x, b.at.z))
	var t: Dictionary = l[0]
	await _travels(t.at.x, t.at.z, 1.6)
	if Combat.hero.in_fight: return
	await until(func() -> bool: return Folk.near().get("kind", "") == "thing", 1.5)
	if not _met.has("thing"): await shot("a thing to gather")
	_met["thing"] = true
	act("use")
	await secs(1.0)
	_event = played
	await _loots()

func _rests() -> void:
	var mana: bool = Combat.hero.power_kind == "mana"
	if Combat.hero.share() > 0.65 and (not mana or Combat.hero.power > Combat.hero.power_max * 0.4) or Combat.hero.in_fight: return
	var was := doing
	doing += " (he rests)"
	var t := played
	act("sit")
	await secs(1.0)
	if not _told.has("rest"): await shot("resting")
	_told["rest"] = true
	await until(func() -> bool: return Combat.hero.in_fight or Combat.hero.share() > 0.92 and (not mana or Combat.hero.power > Combat.hero.power_max * 0.9), 45.0)
	if played - t > 20.0: note("he sat %.0f s until he was well again" % (played - t))
	if hero().sits(): act("sit")
	doing = was

## What has sprung out of them: he walks onto each piece, the nearest first, as soon as it lies.
func _picks_up() -> void:
	var tried := {}
	for i in 10:
		if hero().down or _foe_near(14.0): return
		var q: Drops.Piece = null
		for p in Drops.list: if not tried.has(p.id) and dist(p.to.x, p.to.z) < 30.0 and (q == null or dist(p.to.x, p.to.z) < dist(q.to.x, q.to.z)): q = p
		if q == null: return
		tried[q.id] = true
		await until(func() -> bool: return q.lain >= 0.0, 6.0)
		if not _met.has("piece " + str(q.item.rarity)):
			_met["piece " + str(q.item.rarity)] = true
			look_at_(q.to.x, q.to.z)
			await secs(0.5)
			await shot("a piece on the ground: %s, %s" % [q.item.name, q.item.rarity])
		await go(q.to.x, q.to.z, 0.6, 10.0)
		await until(func() -> bool: return not q in Drops.list, 1.5)
		if q in Drops.list:
			act("use")
			await secs(0.5)
		if q in Drops.list: note("%s lies at %.0f, %.0f and does not come into his bag (he stands %.1f m off, %s)" % [q.item.name, q.to.x, q.to.z, dist(q.to.x, q.to.z), "his bags are full" if q.full else "there is room"])

func _loots() -> void:
	await secs(0.6)
	await _picks_up()
	for i in 4:
		if hero().down or _foe_near(14.0): return
		await secs(1.0)
		var c := Mobs.corpse(hero().at, 30.0)
		if c == null: return
		await go(c.at.x, c.at.z, 1.6 + c.r, 10.0)
		await step(3)
		if not _met.has("loot"): await shot("something lies on it")
		act("use")
		await secs(0.5)
		if not _met.has("loot"): await shot("taken")
		_met["loot"] = true
		if Mobs.corpse(hero().at, 3.0) == c: note("E does not take what lies on %s" % c.name)

# ---------------------------------------------------------------- fighting by the keys

## The place on the bars where a healing potion lies that he can drink now, else -1.
func _drinks() -> int:
	for i in Sheet.bar.size():
		if not str(Sheet.bar[i]).begins_with("potion:potion_health"): continue
		var o := Extras.ready(str(Sheet.bar[i]), {"can": true})
		if o.left <= 0.0 and o.can: return i
	return -1

var _key := ""
var _nos := {}

func _refused(why: String) -> void:
	if played - float(_nos.get(why, -99.0)) > 20.0: note("refused: %s (%s)" % [why, _key])
	_nos[why] = played

func _presses(i: int) -> void:
	_key = str(Sheet.bar[i])
	act("bar_%d" % (i + 1) if i < 12 else "bar2_%d" % (i - 11))

## In which order he tries what lies on his bars.
func _order() -> Array:
	var order := range(0, 9)
	if cls != "warrior": order = range(8, -1, -1)
	elif randf() < 0.5: order.reverse()
	return order

func _fights(first: Unit) -> void:
	var h := Combat.hero
	var reacts := 0.0
	var heeds := true
	var t := 0.0
	var to := first
	var warrior := cls == "warrior"
	var reach := 1.5 if warrior else 20.0
	var pressed := 0.0
	var began := played
	var was := doing
	var key_ := "fight %s" % (to.id if to else "")
	var boss_: Boss = to as Boss
	while t < 90.0 and not hero().down:
		if to == null or to.dead or not to in Mobs.list or not to.in_fight:
			var n := _foe_near(30.0)
			if n: to = n
			elif to == null or to.dead or not to in Mobs.list: break
		# who stands about a boss and helps him comes first, the nearest of them
		if boss_ == null or boss_.dead:
			boss_ = null
			for u in Mobs.list: if u is Boss and not u.dead and u.in_fight and u.far(h) < 40.0: boss_ = u as Boss
		if boss_:
			to = boss_
			for q: Unit in boss_.helpers: if is_instance_valid(q) and not q.dead and not q.out and q in Mobs.list and q.far(h) < 14.0 and (to == boss_ or q.far(h) < to.far(h)): to = q
		doing = "%s: fights %s (level %d, %.0f%%)" % [was, to.name, to.level, to.share() * 100.0]
		if Combat.target != to:
			if warrior and to.far(h) < 12.0: _strikes(true)
			else: act("next")
			await step(2)
			if Combat.target != to: Combat.aim_at(to)
		if boss_ and boss_.turns_back and to == boss_:      # nothing reaches him until he is whole: he stands and waits
			if not _told.has("back%d" % int(played / 20.0)): note("%s turns back" % boss_.name)
			_told["back%d" % int(played / 20.0)] = true
			_keys(Vector3.ZERO)
			await step()
			t += F
			continue
		main.view.yaw = lerp_angle(main.view.yaw, atan2(to.at.x - h.at.x, to.at.z - h.at.z), 0.3)
		var danger := Trial.danger(h.at) > 0.0
		if not danger:
			reacts = 0.0
			heeds = randf() < 0.85
		else: reacts += F
		var go_ := Vector3.ZERO
		if danger and heeds and reacts > 0.2: go_ = Trial.step(_inside(boss_, to.at + (h.at - to.at).normalized() * (reach + to.r)))
		elif to.far(h) > reach or not Combat.sees(h, to): go_ = (to.at - h.at).normalized()
		if hero().swim:      # a swimmer neither strikes nor casts (does.gd, _swing): out of the water with him, and there he turns round
			if not _told.has("wet %d" % int(began)): note("a fight in the water with %s at %.0f, %.0f: he swims ashore" % [to.name, h.at.x, h.at.z])
			_told["wet %d" % int(began)] = true
			go_ = _ashore(h.at)
		_keys(go_)
		# what lands in half a second he rolls away from, as anybody does who has found the key
		if danger and heeds and reacts > 0.2 and go_ != Vector3.ZERO and hero().dash_wait <= 0.0 and Trial.reds.any(func(r: Dictionary) -> bool: return not r.misses and r.until - Mobs.clock < 0.5): act("dodge")
		pressed -= F
		if pressed <= 0.0 and h.cast.is_empty() and (go_ == Vector3.ZERO or warrior):
			if to.far(h) < (12.0 if warrior else 26.0): _strikes(true)      # he holds it, as one holds mouse1 (Robin, 2026-12-30: nobody strikes by himself any more)
			if h.share() < 0.35 and _drinks() >= 0:
				_presses(_drinks())
				pressed = 0.4
			else:
				for i: int in _order():
					var id := str(Sheet.bar[i])
					if id == "" or ":" in id or Rules.ability(id).get("kind", "passive") == "passive" or h.has(id): continue
					var N := Does.num(id)
					if N.kind in ["cast", "channel"] and go_ != Vector3.ZERO or N.aim == "round" and to.far(h) > 4.0 or h.at.distance_to(to.at) < float(N.min_range) + 0.3: continue
					if Does.soon(id) > 0.0 or Does.why_not(N, to): continue
					_presses(i)
					await step()
					if not Does.aims.is_empty():
						var g: Variant = UiHud.on_glass(to.at)
						if g != null: click(g)
					pressed = 0.35
					break
		await step()
		t += F
		if t > 2.2 and not _met.has(key_):
			_met[key_] = true
			await shot("in the midst of it")
	_keys(Vector3.ZERO)
	_strikes(false)
	doing = was
	if t >= 89.0: note("a fight with %s has no end (%.0f%% left, %.0f m off)" % [to.name, to.share() * 100.0, to.far(h)])
	elif played - began > 25.0: note("a fight of %.0f s with %s, he has %.0f%% left" % [played - began, to.name if to else "?", h.share() * 100.0])

func _strikes(on: bool) -> void: if Input.is_action_pressed("attack") != on: hold("attack", on)

## The way to the nearest place where he can stand.
func _ashore(p: Vector3) -> Vector3:
	for r in range(2, 60, 2): for i in 16:
		var q := p + Vector3(sin(i * TAU / 16.0), 0, cos(i * TAU / 16.0)) * r
		if World.water(q.x, q.z) < World.height(q.x, q.z) + 0.5: return (q - p).normalized()
	return Vector3.ZERO

## In a lair he stays in the lair: once outside, the boss goes home and is whole again.
func _inside(b: Boss, p: Vector3) -> Vector3:
	if b == null: return p
	var m := Vector3(b.lair.at.x, p.y, b.lair.at.z)
	return m + (p - m).limit_length(float(b.lair.r) * 0.85)

func _keys(way: Vector3) -> void:
	var y := main.view.yaw
	var f := way.x * sin(y) + way.z * cos(y)
	var l := way.x * cos(y) - way.z * sin(y)
	for q: Array in [["forward", f > 0.38], ["back", f < -0.38], ["left", l > 0.38], ["right", l < -0.38]]:
		if Input.is_action_pressed(q[0]) != q[1]: hold(q[0], q[1])

func _boss(w: Dictionary) -> void:
	await _rests()
	await _travels(w.at.x, w.at.y, 30.0)
	if hero().down: return
	look_at_(w.at.x, w.at.y)
	await secs(1.0)
	await shot("the way into the lair")
	await _rests()
	await _travels(w.at.x, w.at.y, 14.0, func() -> bool: return Combat.hero.in_fight)
	var b: Unit = null
	for u in Mobs.list: if u.id == w.boss and not u.dead: b = u
	if b == null:
		await shot("nobody sits there")
		note("%s is not in his lair" % w.boss)
		await secs(20.0)
		return
	look_at_(b.at.x, b.at.z)
	await secs(0.5)
	await shot("the first sight of %s" % b.name)
	note("he goes at %s with level %d, %.0f health, %d potions; it is level %d with %.0f; he has on: %s" % [b.name, Sheet.level, Combat.hero.hp_max, _potions(), b.level, b.hp_max, _has_on()])
	var e := every
	every = 6.0
	var t := played
	while played - t < 300.0 and not b.dead and not hero().down:
		if not Combat.hero.in_fight: await _rests()
		await _fights(b)
	every = e
	note("%s: %s after %.0f s, he has %.0f%%" % [b.name, "felled" if b.dead else "%.0f%% left" % (b.share() * 100.0), played - t, Combat.hero.share() * 100.0])
	await secs(2.0)
	await shot("after it")
	if b.dead: await _loots()
