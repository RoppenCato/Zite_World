extends Bot
## The great map: it opens on the land he is in, steps to the world and into any land and back, close by and moved, the cloud over what he has not walked, tasks, travelling, the grounds of a creature,
## and he runs on while it stands there. Pictures with out=C:/folder; only=open,steps,seen,runs,quest,travel,mob,pages a few parts; whole: every page without cloud, only when asked for. Look at W=1600 H=900 and W=3440 H=1440. T=600 MOST=580.   Owner: Vera.

const LANDS := ["sunblossom", "moonwhisper", "dragonspine", "crownlands", "goldsands", "mistveil", "frostfang", "stormcoast", "evernight"]
var M: UiMapPage
var _roads: Array = []

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.lawless = true
	Ui.close()
	await tp(-60, 1262, -60, 1200)
	_tale(6)
	await secs(1.2)
	M = Ui.get_panel("map")._pic
	for n: String in str(Main.args.get("only", "open,steps,seen,runs,quest,travel,mob,pages")).split(",", false):
		Ui.close()
		key(KEY_W, false)
		_tale(6)
		await tp(-60, 1262, -60, 1200)
		await secs(0.2)
		await call("_" + n)
	Ui.close()

## As it stands with somebody of this level who has walked where he had to: the lands before his own whole, of his own the first half.
func _tale(l: int) -> void:
	Sheet.make("Robin", "warrior", {})
	Sheet.set_level(l)
	Quests.log = []
	Quests.done = {}
	Quests._stale = true
	Stones.known = {"hearthglade": true}
	Stones.been = {"hearthglade": true}
	UiMap.lands = {}
	UiPages.anew()
	for z: Dictionary in Zones.zones():
		if int(z.levels[0]) > l or z.id == "crownlands" and l < 20: continue
		UiMap.lands[z.id] = true
		for p: Dictionary in UiPages.places(z.id):
			var up := 99
			for m: Dictionary in p.of.get("mobs", []): up = mini(up, int(m.levels[0]))
			if p.kind == "lair": up = int(p.of.level) + 1
			if p.kind == "hub": up = int(z.levels[0]) if p.id != "millbrook" else 4
			if up > l: continue
			UiPages.walk(p.at.x, p.at.y, p.r + 60.0)
			if p.kind == "hub": Stones.known[p.id] = true

func _frames(n := 3) -> void: for i in n: await get_tree().process_frame

## On the glass, of a place in the land.
func _spot(x: float, z: float) -> Vector2: return M.get_global_rect().position + M.on(Vector2(x, z))
func _far() -> void:
	mouse(M.get_global_rect().get_center())
	click(M.get_global_rect().get_center(), MOUSE_BUTTON_RIGHT)
	await secs(0.5)

func _open() -> void:
	UiPages.only([])
	var t := Time.get_ticks_usec()
	UiPages.picture("sunblossom")
	var read := (Time.get_ticks_usec() - t) / 1000.0
	t = Time.get_ticks_usec()
	act("map")
	say("a page is read in %.0f ms (ahead of time in the game), the map opens in %.1f ms" % [read, (Time.get_ticks_usec() - t) / 1000.0])
	await _frames(1)
	want("map" in Ui.shown, "its key opens it")
	for p: String in ["sunblossom", "world", "aurenhal"]:
		M._turn(p)
		t = Time.get_ticks_usec()
		for i in 10: M._gather()
		var ms := (Time.get_ticks_usec() - t) / 10000.0
		want(ms < 6.0, "what is on %s is gathered in %.1f ms, twice a second" % [p, ms])
	M._turn("sunblossom")
	want(M.page == "sunblossom" and M._k >= 1.0, "on the land he is in, whole at once (%s)" % M.page)
	want(M.get_global_rect().get_area() > Ui.stage().size.y * Ui.stage().size.y * 0.8, "large (%s)" % M.size)
	await secs(0.4)
	await pic("open")
	act("map")
	await secs(0.2)
	want(Ui.panel == "", "and shuts it")
	await tp(0, 60, 0, 0)
	await secs(0.6)
	act("map")
	await secs(0.3)
	want(M.page == "aurenhal", "in the city it is the city (%s)" % M.page)
	await pic("open_city")
	await _far()
	want(M.page == "crownlands", "a step back: its land (%s)" % M.page)
	await _far()
	want(M.page == "world", "and the world (%s)" % M.page)

func _steps() -> void:
	act("map")
	await secs(0.4)
	click(M.get_global_rect().get_center(), MOUSE_BUTTON_RIGHT)
	await secs(0.13)
	await pic("step_out")
	await secs(0.4)
	want(M.page == "world", "the right button: the world (%s)" % M.page)
	await _far()
	want(M.page == "world" and "map" in Ui.shown, "farther than the world there is nothing")
	for l: String in LANDS:
		var s := UiPages.sign_(l)
		mouse(_spot(s.x, s.y))
		await secs(0.1)
		want(M._lit == l, "%s is lit under the pointer (%s)" % [l, M._lit])
		if l == "moonwhisper": await pic("world_lit")
		click(_spot(s.x, s.y))
		await secs(0.5)
		want(M.page == l, "a click goes into %s (%s)" % [l, M.page])
		await _far()
	mouse(_spot(-1000, 970))
	button(MOUSE_BUTTON_WHEEL_UP, true, _spot(-1000, 970))
	await secs(0.13)
	await pic("step_in")
	await secs(0.4)
	want(M.page == "moonwhisper", "the wheel forward too (%s)" % M.page)
	button(MOUSE_BUTTON_WHEEL_DOWN, true, M.get_global_rect().get_center())
	await secs(0.5)
	want(M.page == "world", "and the wheel back (%s)" % M.page)
	click(_spot(0, 1080))
	await secs(0.5)
	click(_spot(-60, 1150))
	await secs(0.5)
	want(M.near and M.page == "sunblossom", "a click on the land goes close to it")
	await pic("near")
	var was := M.see
	await drag(M.get_global_rect().get_center(), M.get_global_rect().get_center() + Vector2(160, 60))
	want(M.see.position.distance_to(was.position) > 30.0, "a held button moves it (%s)" % [M.see.position - was.position])
	want(M.near, "and is no click")
	await _far()
	want(not M.near and M.page == "sunblossom", "and back")

func _seen() -> void:
	UiPages.anew()
	UiPages.walk(-60, 1262)
	var one := UiPages.share("sunblossom")
	want(one[0] >= 1 and one[0] < 5 and one[1] == 11, "at first he has found %d of %d places" % one)
	Ui.open("map")
	await secs(0.3)
	await pic("seen_first")
	M._turn("moonwhisper")
	await secs(0.3)
	await pic("seen_never")
	M._turn("world")
	await secs(0.3)
	await pic("seen_world")
	Ui.close()
	await tp(250, 1110)
	await secs(1.6)
	want(UiPages.sees(250, 1110), "where he walks the cloud lifts")
	want(UiPages.share("sunblossom")[0] == one[0] + 1, "and the place is found")
	var kept: Dictionary = Save.parts.lands.give.call()
	kept = JSON.parse_string(JSON.stringify(kept))
	Save.parts.lands.take.call({})
	want(not UiPages.sees(250, 1110), "a new hero has seen nothing")
	Save.parts.lands.take.call(kept)
	want(UiPages.sees(250, 1110) and not UiPages.sees(-1000, 970), "it is kept (%d letters)" % str(kept.seen).length())
	Stones.known = {"hearthglade": true, "millbrook": true}
	Sheet.felled = {"green_slime": 4}
	Save.parts.lands.take.call({"in": ["sunblossom"]})
	UiPages.walk(-60, 1262)
	want(UiPages.sees(-190, 1270) and UiPages.sees(Zones.one("millbrook").x, Zones.one("millbrook").z) and not UiPages.sees(420, 1220), "a game from before that was kept: he has seen his towns, and where he has felled what lives there")
	Sheet.felled = {}

func _runs() -> void:
	await tp(-20, 1180, 40, 1040)
	key(KEY_W)
	await secs(0.6)
	var was := hero().at
	act("map")
	await secs(1.0)
	want("map" in Ui.shown and hero().at.distance_to(was) > 4.0, "he runs on while it opens (%.1f m)" % hero().at.distance_to(was))
	want(M._land.modulate.a < 0.8, "and it lets the world through (%.2f)" % M._land.modulate.a)
	await pic("runs")
	key(KEY_W, false)
	await secs(0.6)
	want(M._land.modulate.a > 0.95, "he stands, and it is whole")
	key(KEY_W)
	await secs(0.5)
	want(hero().speed > 1.0, "he can set off while it is open")
	key(KEY_W, false)

func _quest() -> void:
	var all := Quests.table().keys().filter(func(id: String) -> bool: return int(Quests.row(id).get("level", 99)) <= 6 and Quests.row(id).tasks.any(func(t: Dictionary) -> bool: return t.kind == "kill"))
	_log(all.slice(0, 2))
	Quests._stale = true
	Ui.open("map", {"quest": all[0]})
	await secs(0.4)
	var lit := M._things.filter(func(o: Dictionary) -> bool: return o.kind == "task" and not o.dim)
	want(M.page == "sunblossom" and lit.size() > 0, "the map opens where a task leads, and rings it (%d)" % lit.size())
	mouse(_spot(lit[0].at.x, lit[0].at.y))
	await secs(0.3)
	want(M._over.get("title", "") == str(Quests.row(all[0]).name), "and says whose it is (%s)" % M._over.get("title", ""))
	await pic("quest")
	await _far()
	await pic("quest_world")
	_log([])

func _travel() -> void:
	Sheet.set_level(24)
	Stones.known = {"hearthglade": true, "millbrook": true, "aurenhal": true, "lanternroot": true}
	UiMap.lands.moonwhisper = true
	Ui.open("map", {"travel": true, "from": "hearthglade"})
	await secs(0.5)
	want(M.page == "world" and M.travels, "to travel he sees the world")
	await pic("travel")
	var was := hero().at
	var a: Dictionary = Zones.one("anvilrest")
	click(_spot(a.x, a.z))
	await secs(0.4)
	want("map" in Ui.shown and hero().at.distance_to(was) < 3.0, "a stone he does not know brings him nowhere")
	a = Zones.one("lanternroot")
	click(_spot(a.x, a.z))
	await secs(4.0)
	want(not "map" in Ui.shown and hero().at.distance_to(Vector3(a.x, hero().at.y, a.z)) < 200.0, "one he knows brings him there (%.0f m from it)" % hero().at.distance_to(Vector3(a.x, hero().at.y, a.z)))

func _mob() -> void:
	for id: String in ["green_slime", "vexweave"]:
		Ui.open("map", {"mob": id})
		await secs(0.4)
		want(M.page == UiBeastLore.land(id) and M._things.any(func(o: Dictionary) -> bool: return o.kind == "home"), "the grounds of %s are ringed (%s)" % [id, M.page])
		await pic("mob_" + id)
		Ui.close()

## Every page as he sees it who is as far as that land; and all of it seen.
func _pages() -> void:
	for l: String in ["world", "aurenhal"] + LANDS:
		var z := Zones.one("crownlands" if l in ["world", "aurenhal"] else l)
		_tale(mini(60, (int(z.levels[0]) + int(z.levels[1])) / 2) if l != "world" else 24)
		if not l in ["world", "aurenhal"]:
			for a: Dictionary in Zones.areas(): if a.zone == l and a.get("mobs", []):
				_log(_some(l))
		Ui.open("map")
		M._turn(l)
		await secs(0.3)
		await pic("page_" + l)
		_apart(l)
		Ui.close()

## Every page with nothing left under cloud.
func _whole() -> void:
	_tale(60)
	for x in range(-1500, 1501, 150): for y in range(-1500, 1501, 150): UiPages.walk(x, y, 160.0)
	for h: Dictionary in Zones.hubs(): Stones.known[h.id] = true
	Ui.open("map")
	for l: String in ["world", "aurenhal"] + LANDS:
		M._turn(l)
		await secs(0.3)
		await pic("whole_" + l)
		_apart(l)

func _some(land_: String) -> Array:
	var o := []
	for id: String in Quests.table():
		var r: Dictionary = Quests.row(id)
		if o.size() >= 2 or r.get("cls", "warrior") != "warrior" or r.tasks[0].kind != "kill": continue
		if Quests._where(id, r.tasks[0]).any(func(m: Dictionary) -> bool: return Zones.at(m.at.x, m.at.z) == land_): o.append(id)
	return o

## He has taken these on, and nothing of them is done.
func _log(ids: Array) -> void:
	Quests.log.clear()
	for id: String in ids:
		var no := []
		for t: Dictionary in Quests.row(id).tasks: no.append(0)
		Quests.log.append({"id": id, "counts": no, "ready": false, "tracked": true, "dry": no.duplicate()})
	Quests._stale = true

## The compass rose lies on no sign and on no road.
func _rose(l: String) -> void:
	var r := M._rose(l)
	want(r.has_area() and UiMapPage.piece("compass") != null, "%s has its compass rose" % l)
	for o: Dictionary in M._things: if not o.kind in ["area", "home"] and r.grow(12.0).has_point(M.on(o.at) + o.off): want(false, "%s: the rose lies on %s" % [l, o.title])
	if _roads.is_empty():
		var t: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/land/roads.json"))
		_roads = t.roads
	var land_ := UiPages.outline("crownlands" if l == "aurenhal" else l) if l != "world" else PackedVector2Array()
	for w: Dictionary in _roads:
		for p: Array in w.pts:
			var q := Vector2(p[0], p[2])
			if r.has_point(M.on(q)) and (l == "world" or Geometry2D.is_point_in_polygon(q, land_)): return want(false, "%s: the rose lies on the road %s" % [l, w.id])

## No name on another, none past the edge.
func _apart(l: String) -> void:
	var R: Array[Rect2] = []
	for n: Array in M._names:
		var w := UiLook.wide(n[0], n[2], n[3])
		var r := Rect2(n[1].x - w * 0.5, n[1].y - n[2] * 0.72, w, n[2] * 0.9)
		if not Rect2(Vector2.ZERO, M.size).encloses(r): want(false, "%s: %s is cut by the edge" % [l, n[0]])
		for i in R.size(): if R[i].intersects(r): want(false, "%s: %s lies on %s" % [l, n[0], M._names[i][0]])
		for q: Rect2 in [M._ribbon(), M._back(), M._rose(l)]: if r.intersects(q): want(false, "%s: %s lies under the ribbon, the way back or the rose" % [l, n[0]])
		R.append(r)
	_rose(l)
	if l != "world": return
	var S: Array[Rect2] = []
	for q: Array in M._signs:
		var w := 0.0
		for n: String in q[2]: w = maxf(w, UiLook.wide(n, 30, UiLook.title))
		var r := Rect2(q[1].x - w * 0.5, q[1].y - 23.0, w, q[2].size() * 28.0 + (20.0 if q[0].levels[0] != q[0].levels[1] else 0.0)).grow_individual(0, 8, 0, 8)
		for i in S.size(): want(not S[i].intersects(r), "%s and %s keep apart" % [q[0].name, M._signs[i][0].name])
		want(not r.grow(-4.0).intersects(M._ribbon()) and not r.intersects(M._rose(l)), "%s hangs clear of the ribbon and the rose" % q[0].name)
		S.append(r)
