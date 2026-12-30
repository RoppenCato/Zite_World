extends Bot
## ALL the people of Hearthglade and the first quests by the keys a player has: talk, take, gather, fell, hand in, wear, learn; then waystone, inn, charm, a mount, falling and rising, a save in the middle. Owner: Dale.
## sh tools/play.sh people C:/folder [cls=magician]      or: quests=<a land, or ids> (each quest by itself, by the keys), or: see=aurenhal (a picture of a hub, of each of its people, and what a frame of them costs)
## Where the land does not reach Hearthglade yet, all places are moved so that the hub lies on it (_bring_here). Mobs that are not there are felled by word (_fell).

## The houses, as long as main.gd does not start them itself (Chuck: docs/state/places.md); the people are set down anew on their floors.
func _houses() -> void:
	if is_instance_valid(Places.it): return
	say("(main.gd does not start the places: the test does)")
	Places.start(main)
	Folk._root.queue_free()
	Folk.start(main)
	_built = true
var _built := false
func _process(dt: float) -> void: if _built: Places.tick(dt, View.cam.global_position)

## What a quest sends him to he reaches on his feet (Ross: into the middle of the Moonpool, among wolves), and there is more of what he gathers than he needs.
func _underfoot() -> void:
	for id: String in Quests.table():
		var T: Array = Quests.table()[id].tasks
		for i in T.size():
			var t: Dictionary = T[i]
			if t.kind == "reach":
				var p := Quests.place(t.of)
				var r := float(t.get("r", p.r)) - 0.5
				var dry := 0
				for k in 16:
					var at := Vector2(p.x, p.z) + Vector2.from_angle(TAU * k / 16.0) * r
					if maxf(World.height(at.x, at.y), World.floor_at(at.x, at.y, World.water(at.x, at.y) + 1.0 if World.water(at.x, at.y) > -1e6 else 1e6)) > World.water(at.x, at.y) - 1.0: dry += 1
				want(dry >= 4, "%s: he can stand where it counts, on %d of 16 sides of %s" % [id, dry, t.of])
			elif t.kind == "gather" and t.has("at"):
				var n := Finds.places(id + str(i), Quests.place(t.at), int(t.n) * 2 + 2).size()
				want(n >= int(t.n) + 2, "%s: %d of them lie there for %d" % [id, n, int(t.n)])

func play() -> void:
	Save.began = true
	_houses()
	_underfoot()
	Sheet.make("Testling", str(Main.args.get("cls", "warrior")), {})
	Person.spares = false
	if Main.args.get("only", "") == "mounts":
		await _mounts_heard()
		return
	if Main.args.get("only", "") == "waits":
		await _waits()
		return
	if Main.args.get("only", "") == "clicks":
		await _clicks()
		return
	if Main.args.get("only", "") == "fast":
		await _fast()
		return
	if Main.args.has("moves_of"):
		await _all_moves(str(Main.args.moves_of))
		return
	if Main.args.has("passers"):
		await _passers(str(Main.args.passers))
		return
	if Main.args.has("quests"):
		await _each_quest(str(Main.args.quests))
		return
	if Main.args.has("squares"):
		await _squares(str(Main.args.squares))
		return
	if Main.args.has("looks_of"):
		await _line_up(str(Main.args.looks_of).split(","))
		return
	if Main.args.has("rises"):
		await _risings()
		return
	if Main.args.has("comes"):
		await _comes(str(Main.args.comes))
		return
	if Main.args.has("see"):
		await _see(str(Main.args.see))
		return
	Folk.to("hearthglade")
	await step(4)
	if dist(Zones.one("hearthglade").x, Zones.one("hearthglade").z) > 20.0: _bring_here("hearthglade", Vector2(60, 40))
	Folk.to("hearthglade")
	await secs(3.0)
	for q in Folk.list: say("%s '%s' %s %.1f m, high %.2f" % [q.id, q.mark, "grey" if q.dim else "", q.d, q.at.y])
	want(Folk.list.size() >= 7, "the people of the camp are there (%d)" % Folk.list.size())
	want(Folk.people["maela"].mark == "!", "Maela has something to say")
	await pic("hub")
	await _first_quests()

## He comes to every stone, falls beside it and rises: what he sees then. And the wayside: the sailor, the chest, the herbs.
func _risings() -> void:
	var all: Array[Image] = []
	Mobs.peace = true
	for h: Dictionary in Zones.hubs():
		if Main.args.rises != "all" and Main.args.rises != h.id: continue
		await tp(h.x, h.z + 12.0, h.x, h.z)
		await secs(1.0)
		want(Stones.been.has(h.id) and Stones.nearest(hero().at) == h.id, "he has been in %s and would rise there" % h.id)
		Combat.fell(Combat.hero, null)
		await secs(0.6)
		if want(not Stones.rises().is_empty(), "he lies"): Stones.rise()
		main.view.want = 9.0
		main.view.pitch = 0.30
		await secs(3.0)
		var s := Stones.spot(h.id)
		say("%s: %.1f m from the stone, eye %.1f m off" % [h.id, Vector2(hero().at.x - s.x, hero().at.z - s.z).length(), main.view.far])
		want(not hero().down, "he is up again")
		want(main.view.far > 6.0, "nothing stands behind him but his eye")
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.resize(600, 338, Image.INTERPOLATE_LANCZOS)
		all.append(im)
	for id: String in ["sb_drops", "sb_dress", "sb_talent"]:
		var c := Quests.card(id)
		say("%s: %s / %s" % [id, c.say.replace("\n", " "), c.tasks[0].words])
	want(Quests.card("sb_dress").tasks[0].words.ends_with("(%s)" % Ui.key_of("bag")) and Ui.key_of("bag") != "", "the task says the key")
	hero().visible = false
	for id: String in ["nils", "chest_wayside", "herb_wayside_1", "herb_wayside_2"]:
		var p := Vector3.ZERO
		if id == "nils": p = Folk.people[id].at
		else:
			for q: Dictionary in Finds.spots(): if q.id == id: p = Vector3(Finds._aside(q).x, 0, Finds._aside(q).y)
		if not want(p.x < 1.0e6, "%s has a place" % id): continue
		say("%s at %.0f %.0f, on %s, zone %s" % [id, p.x, p.z, World.ground(p.x, p.z), Zones.at(p.x, p.z)])
		await tp(p.x + 1.5, p.z + 7.0, p.x, p.z)
		main.view.pitch = 0.2
		if id == "nils":
			Sheet.set_level(3)
			await secs(1.0)
			Folk.speak("nils")
			await secs(1.0)
			want(Quests.state("sb_nephew") == "open", "he has something to ask")
		else:
			Ui.shut()
			main.view.want = 4.0
			main.view.far = 4.0
			await secs(2.0)
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.resize(600, 338, Image.INTERPOLATE_LANCZOS)
		all.append(im)
	hero().visible = true
	Mobs.peace = false
	var sheet := Image.create_empty(1800, 338 * ceili(all.size() / 3.0), false, all[0].get_format())
	for i in all.size(): sheet.blit_rect(all[i], Rect2i(0, 0, 600, 338), Vector2i(i % 3 * 600, i / 3 * 338))
	sheet.save_png(out.path_join("risings.png"))

## He rides in from 240 m, a drawn frame a step, and every frame's Folk is timed: what a town costs as it comes near.
func _comes(hub: String) -> void:
	var h := Zones.one(hub)
	var ids := {}
	for p: Person in Folk.people.values(): if p.row.hub == hub: ids[p.row.model] = true
	say("%d kinds of people in %s, read already: %d" % [ids.size(), hub, ids.keys().filter(func(m: String) -> bool: return Models._scenes.has(m)).size()])
	var t0 := Time.get_ticks_usec()
	Lent._all = {}
	Lent._for = {}
	Lent.start()
	say("the movements lent to everybody cost %.0f ms as the game is loaded" % ((Time.get_ticks_usec() - t0) / 1000.0))
	await tp(h.x - 240.0, h.z, h.x, h.z)
	var all: Array[float] = []
	var first := 0.0
	for k in 1400:
		var x := float(h.x) - maxf(20.0, 240.0 - k * 10.8 * F)
		hero().place(Vector3(x, World.height(x, h.z), h.z), PI / 2)
		var t := Time.get_ticks_usec()
		Folk.tick(F)
		all.append((Time.get_ticks_usec() - t) / 1000.0)
		if first == 0.0 and Folk.list.size() > 0: first = 240.0 - k * 10.8 * F
		await get_tree().process_frame
	var made := Folk.people.values().filter(func(p: Person) -> bool: return p.row.hub == hub and p.node != null).size()
	all.sort()
	say("the first of them seen from %.0f m, %d made; a frame of Folk: middle %.2f ms, one in a hundred %.2f, the worst %.2f" % [first, made, all[700], all[1386], all[1399]])
	want(made > 0, "they are there when he is")
	want(all[1399] < 25.0, "nothing hitches as he comes near")

func _see(hub: String) -> void:
	var h := Zones.one(hub)
	Folk.to(hub)
	await step(4)
	if dist(h.x, h.z) > 20.0: _bring_here(hub, Vector2(60, 40))
	Sheet.set_level(int(Main.args.get("lvl", "20")))
	Folk.to(hub)
	await secs(4.0)
	var t := Time.get_ticks_usec()
	for i in 60: Folk.tick(F)
	say("%d of them near; a frame of Folk: %.2f ms" % [Folk.list.size(), (Time.get_ticks_usec() - t) / 60000.0])
	await pic(hub)
	var all: Array[Image] = []
	var who: Array = Folk.people.values().filter(func(p: Person) -> bool: return p.row.hub == hub)
	var from := int(Main.args.get("from", "0"))
	for p: Person in who.slice(from, from + 20):
		p.set_home(p.at, p.home_yaw)
		await tp(p.at.x + sin(p.yaw) * 3.0, p.at.z + cos(p.yaw) * 3.0, p.at.x, p.at.z)
		hero().place(Vector3(hero().at.x, p.at.y, hero().at.z), hero().yaw)      # on his floor, if he stands on a deck
		main.view.want = 0.9
		main.view.far = 0.9
		hero().visible = false
		await secs(1.4)
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		all.append(im.get_region(Rect2i(300, 60, 360, 400)))
	var s := Image.create_empty(360 * 5, 400 * ceili(all.size() / 5.0), false, all[0].get_format())
	for i in all.size(): s.blit_rect(all[i], Rect2i(0, 0, 360, 400), Vector2i(i % 5 * 360, i / 5 * 400))
	s.save_png(out.path_join("people_%s_%d.png" % [hub, from]))

## Percy's townspeople one by one beside the hero in an open field: standing, talking, working, and each movement a third of a second on. looks_of=all, or some of them.
func _line_up(which: PackedStringArray) -> void:
	var all: Array[String] = []
	for f in ResourceLoader.list_directory("res://models/folk"): if f.ends_with(".glb"): all.append(f.get_basename())
	if which[0] != "all": all.assign(Array(which))
	var field := Zones.one("dewdrop_glade")
	Mobs.peace = true
	var cells: Array[Image] = []
	for id: String in all:
		var row := {"id": "look " + id, "name": id.capitalize(), "words": "", "hub": "none", "spot": "", "x": field.x, "z": field.z, "yaw": 0.0, "model": "folk/" + id, "does": [], "say": []}
		var of: Array = Folk.people.values().filter(func(p: Person) -> bool: return p.row.model == "folk/" + id)
		if of: for k: String in ["tint", "tall"]: if of[0].row.has(k): row[k] = of[0].row[k]
		var p := Person.new(row)
		Folk.people[row.id] = p
		await tp(field.x - 1.25, field.z, field.x - 1.25, field.z + 5.0)
		await until(func() -> bool: return p.node != null, 6.0)
		if not want(p.node != null, "%s is made" % id): continue
		var high := 0.0
		var low := INF
		for m: MeshInstance3D in p.node.find_children("*", "MeshInstance3D", true, false):
			var b := m.get_aabb()
			high = maxf(high, b.end.y)
			low = minf(low, b.position.y)
		var a: AnimationPlayer = p._anim
		say("%s: %.2f m high, lowest %.2f, stands at %.2f on ground %.2f; %s" % [id, high * p.node.scale.y, low, p.node.position.y, World.floor_at(p.at.x, p.at.z, p.at.y + 0.5), str(a.get_animation_list()) if a else "by our own figure"])
		var does := "work"
		if of and of[0].row.has("clip"): does = of[0].row.clip
		for how: String in ["stand", "talk", "work"]:
			p.row.way = ("sit" if does.begins_with("sit") else "work") if how == "work" else "stand"
			p.row.clip = does
			p._busy = 9.0
			p.line = "..." if how == "talk" else ""
			p._line_t = 9.0 if how == "talk" else 0.0
			for k in 2:
				hero().place(Vector3(field.x - 1.25, hero().at.y, field.z) if how == "stand" else Vector3(field.x + 2.3, hero().at.y, field.z + 2.6), 0.0)
				await secs(1.1 if k == 0 else 0.37)
				if how == "stand" and k == 1: continue
				await _front(p, how == "stand")
				cells.append(_shot)
		Folk.people.erase(row.id)
		p.lose()
	Mobs.peace = false
	var W := 300
	var H := 400
	for part in ceili(cells.size() / 30.0):
		var l := cells.slice(part * 30, part * 30 + 30)
		var s := Image.create_empty(W * 10, H * ceili(l.size() / 10.0), false, l[0].get_format())
		for i in l.size(): s.blit_rect(l[i], Rect2i(0, 0, W, H), Vector2i(i % 10 * W, i / 10 * H))
		s.save_png(out.path_join("line_%d.png" % part))

## Who has somewhere to go: a town (or all) by day and by night. Their ways are found, everybody gets about, nobody goes through a wall or stands in water or gets stuck; at night the half have gone home. passers=all [long=90] [night=0]
func _passers(which: String) -> void:
	Mobs.peace = true
	Person.spares = not Main.args.has("near")
	var all: Array[Image] = []
	var long := float(Main.args.get("long", "80"))
	for h: Dictionary in Zones.hubs():
		if which != "all" and not h.id in which.split(","): continue
		var parts: Array = Data.table("passers").towns.keys().filter(func(t: String) -> bool: return Data.table("passers").towns[t].get("hub", t) == h.id)
		World.clock = 10.0
		await tp(h.x, h.z + 12.0, h.x, h.z)
		if Stones.placed.get(h.id, {}).has("y"): Folk.to(h.id)
		await until(func() -> bool: return parts.all(func(t: String) -> bool: return Streets.towns.has(t) and Streets.towns[t].lives), 40.0)
		for id: String in parts:
			if not want(Streets.towns.has(id) and Streets.towns[id].ready, "the ways of %s are found" % id): return
			var t: Streets.Town = Streets.towns[id]
			var kinds := {}
			for p in t.places: kinds[p.kind] = kinds.get(p.kind, 0) + 1
			say("%s: %d ms beside the game, %d cells to walk on, places %s" % [id, t.ms, Array(t.y).filter(func(y: float) -> bool: return y > -INF).size(), kinds])
			var who: Array = Folk.people.values().filter(func(p: Person) -> bool: return p is Passer and p.row.town == id)
			for p: Passer in who:
				if p._mate: continue
				var r: Dictionary = t.rounds.get(p.id, {"at": [], "door": -1})
				say("  %s: %s%s" % [p.row.name, " > ".join(r.at.map(func(i: int) -> String: return "%s %d,%d" % [t.places[i].kind, t.places[i].at.x, t.places[i].at.z])), " home %d,%d" % [t.places[r.door].at.x, t.places[r.door].at.z] if r.door >= 0 else " no door"])
				want(r.at.size() >= 2, "%s has somewhere to go" % p.row.name)
				if not p.row.get("stays", false): want(r.door >= 0, "%s has a door to go home to" % p.row.name)
			if t.mid.distance_to(Vector3(hero().at.x, 0, hero().at.z)) > 60.0:
				await tp(t.mid.x, t.mid.z + 12.0, t.mid.x, t.mid.z)
			await until(func() -> bool: return who.all(func(p: Passer) -> bool: return p.node != null), 8.0)
			want(who.all(func(p: Passer) -> bool: return p.node != null), "all of them are there: %d" % who.filter(func(p: Passer) -> bool: return p.node != null).size())
			var close: Array[Image] = []
			var went := {}
			var visits := {}
			var stood := {}
			var bad := {}
			var was := {}
			for p: Passer in who:
				went[p] = 0.0
				visits[p] = {}
				stood[p] = 0.0
				was[p] = p.at
			for k in int(long * 4.0):
				await secs(0.25)
				for p: Passer in who:
					var l := Vector2(p.at.x - was[p].x, p.at.z - was[p].z).length()
					went[p] += l
					stood[p] = stood[p] + 0.25 if p.goes and l < 0.05 else 0.0
					if stood[p] > 4.0: bad["%s is stuck at %d,%d" % [p.id, p.at.x, p.at.z]] = true
					if l > 1.5: bad["%s jumps %.1f m at %d,%d" % [p.id, l, p.at.x, p.at.z]] = true
					if absf(p.at.y - was[p].y) > 1.0: bad["%s falls or climbs %.1f m at %d,%d" % [p.id, p.at.y - was[p].y, p.at.x, p.at.z]] = true
					was[p] = p.at
					if World.water(p.at.x, p.at.z) > p.at.y + 0.3: bad["%s wades at %d,%d" % [p.id, p.at.x, p.at.z]] = true
					var out_ := World.push(p.at, 0.1)
					if p._in == 0.0 and Vector2(out_.x - p.at.x, out_.z - p.at.z).length() > 0.06 and not p._now.begins_with("sit") and not (p.town.places.any(func(q: Dictionary) -> bool: return q.kind in ["bench", "cushions"] and (q.at as Vector3).distance_to(p.at) < 1.4)): bad["%s stands in a wall at %d,%d (%s)" % [p.id, p.at.x, p.at.z, p._now]] = true
					if not p.goes and p._mate == null and p.place >= 0: visits[p][p.place] = true
				if Main.args.has("near") and k % 24 == 12 and k < 24 * 5: for p: Passer in who: close.append(await _close(p))
				if k == 60: all.append(await _from_above(t.mid, "square_" + id))
			for b: String in bad: want(false, b)
			if close:
				var c := Image.create_empty(300 * who.size(), 400 * (close.size() / who.size()), false, close[0].get_format())
				for i in close.size(): c.blit_rect(close[i], Rect2i(0, 0, 300, 400), Vector2i(i % who.size() * 300, i / who.size() * 400))
				c.save_png(out.path_join("near_%s.png" % id))
			var had := t.places.map(func(p: Dictionary) -> String: return p.taken)      # every place taken: a look over a shoulder, and on
			for p in t.places: p.taken = "somebody"
			for p: Passer in who:
				if p._mate or p.place < 0: continue
				p._act = 3
				p._come(false)
			await secs(1.5)
			for i in had.size(): if t.places[i].taken == "somebody": t.places[i].taken = had[i]
			for p: Passer in who: want(went[p] > 12.0, "%s got about: %.0f m, %d places in %.0f s" % [p.id, went[p], visits[p].size(), long])
			Folk.tick(F)
			var us := Time.get_ticks_usec()
			for i in 90: Folk.tick(F)
			var ms := (Time.get_ticks_usec() - us) / 90000.0
			us = Time.get_ticks_usec()
			for i in 90: for p in Folk._about: if p.node: p.tick(F, hero().at, Folk._root, false, false)
			say("%s: %d people near, a frame of Folk %.2f ms, %.2f of it they themselves" % [id, Folk.list.size(), ms, (Time.get_ticks_usec() - us) / 90000.0])
			want(ms < 0.6, "the people cost under 0.6 ms")
			var each_ := {"marks": func() -> void: Folk._marks(hero().at), "quests": func() -> void: Quests.tick(F, hero().at), "stones": func() -> void: Stones.tick(F), "finds": func() -> void: Finds.tick(F, hero().at),
				"places": func() -> void: Folk._places(F, hero().at), "nearest": func() -> void: Folk._nearest(hero()), "told": func() -> void: for p in Folk._about: if p.node: p.told(), "streets": func() -> void: Streets.tick(hero().at)}
			for k: String in each_:
				us = Time.get_ticks_usec()
				for i in 90: each_[k].call()
				each_[k] = "%.3f" % ((Time.get_ticks_usec() - us) / 90000.0)
			say("  %s" % each_)
			if Main.args.get("night", "1") == "0": continue
			World.clock = 21.7
			var left: Array = who.filter(func(p: Passer) -> bool: return not p.row.get("stays", false))
			await until(func() -> bool: return left.all(func(p: Passer) -> bool: return p.gone), 170.0)
			await secs(0.5)
			want(left.all(func(p: Passer) -> bool: return p.gone and p.node == null), "at night %d of %d are at home: still about %s" % [left.filter(func(p: Passer) -> bool: return p.gone).size(), who.size(), left.filter(func(p: Passer) -> bool: return not p.gone).map(func(p: Passer) -> String: return "%s at %d,%d for %d, %s, %d of %d, %.1f s left, his turn %.1f" % [p.id, p.at.x, p.at.z, p.place, "goes" if p.goes else "stands", p._pi, p._path.size(), p._until, p._line_t])])
			want(who.all(func(p: Passer) -> bool: return p.gone or p.row.get("stays", false) and p.node != null), "the others are about by night")
			all.append(await _from_above(t.mid, "night_" + id))
			World.clock = 7.2
			await secs(12.0)
			want(left.all(func(p: Passer) -> bool: return not p.gone), "in the morning they come out again")
	Mobs.peace = false
	if all.is_empty(): return
	var s := Image.create_empty(1920, 540 * ceili(all.size() / 2.0), false, all[0].get_format())
	for i in all.size(): s.blit_rect(all[i], Rect2i(0, 0, 960, 540), Vector2i(i % 2 * 960, i / 2 * 540))
	s.save_png(out.path_join("passers.png"))

## A sheet of the squares with whoever is about, each from where most of them are seen, without the glass: squares=all [hour=22]
func _squares(which: String) -> void:
	Mobs.peace = true
	if Main.args.has("one"):      # one of them alone, close by, fifteen times: squares=millbrook one=by_millbrook_4
		var o: Passer = Folk.people[str(Main.args.one)]
		await tp(o.at.x, o.at.z + 9.0, o.at.x, o.at.z)
		World.clock = 10.0
		await until(func() -> bool: return o.node != null, 40.0)
		var l := Image.create_empty(1500, 1200, false, Image.FORMAT_RGB8)
		for i in 15:
			await secs(1.0 if o.goes else 0.6)
			var im := await _close(o)
			im.convert(Image.FORMAT_RGB8)
			l.blit_rect(im, Rect2i(0, 0, 300, 400), Vector2i(i % 5 * 300, i / 5 * 400))
			if i == 2: await until(func() -> bool: return o._now == str(Main.args.get("until", "sweep")), 90.0)
		l.save_png(out.path_join("one.png"))
		return
	var all: Array[Image] = []
	for id: String in Data.table("passers").towns:
		var h := Zones.one(Data.table("passers").towns[id].get("hub", id))
		if which != "all" and not id in which.split(","): continue
		World.clock = float(Main.args.get("hour", "10"))
		var x := float(Data.table("passers").towns[id].get("x", h.x))
		var z := float(Data.table("passers").towns[id].get("z", h.z))
		await tp(x, z + 9.0, x, z)
		if Stones.placed.get(h.id, {}).has("y"): Folk.to(h.id)
		await until(func() -> bool: return Streets.towns.has(id) and Streets.towns[id].lives, 40.0)
		var who: Array = Folk.people.values().filter(func(p: Person) -> bool: return p is Passer and p.row.town == id)
		await until(func() -> bool: return who.all(func(p: Passer) -> bool: return p.node != null or p.gone), 8.0)
		var best: Image = null
		var most := -INF
		for k in 7:
			await secs(5.0)
			var y := hero().at.y
			var at := Transform3D()
			var much := -INF
			for i in 16:
				for r: float in [11.0, 16.0]:
					var a := i * TAU / 16.0
					var eye := Vector3(x + sin(a) * r, y + 4.6, z + cos(a) * r)
					if World.push(eye, 1.0).distance_to(eye) > 0.05: continue
					var low := Vector3(eye.x, y, eye.z)      # nothing right before the eye
					if [0.0, 1.5, 3.0].any(func(f: float) -> bool: return World.push(low.move_toward(Vector3(x, y, z), f), 1.0).distance_to(low.move_toward(Vector3(x, y, z), f)) > 0.05): continue
					var t := Transform3D(Basis.looking_at(Vector3(x, y + 0.6, z) - eye), eye)
					var sum := 0.0
					for p: Person in Folk._about:
						if p.node == null: continue
						var q := t.affine_inverse() * (p.at + Vector3(0, 1, 0))
						if q.z > -3.0 or absf(q.x / q.z) > 0.82 or absf(q.y / q.z) > 0.45 or q.z < -34.0: continue
						if World.clear(eye, p.at + Vector3(0, 1.2, 0)) < 0.98: continue
						sum += (3.0 if p is Passer else 1.0) * clampf(1.4 + q.z / 34.0, 0.3, 1.2)
					if sum > much:
						much = sum
						at = t
			if much <= most: continue
			most = much
			Person.spares = false
			hero().visible = false
			Ui.it.visible = false
			for i in 3:
				await get_tree().process_frame
				View.cam.global_transform = at
				View.cam.fov = 52.0
				Fig.look_from(at)
			await RenderingServer.frame_post_draw
			best = get_viewport().get_texture().get_image()
			hero().visible = true
			Ui.it.visible = true
		say("%s: %.1f of them seen" % [id, most])
		best.save_png(out.path_join("sheet_%s.png" % id))
		best.resize(960, 540, Image.INTERPOLATE_LANCZOS)
		all.append(best)
	Mobs.peace = false
	var s := Image.create_empty(1920, 540 * ceili(all.size() / 2.0), false, all[0].get_format())
	for i in all.size(): s.blit_rect(all[i], Rect2i(0, 0, 960, 540), Vector2i(i % 2 * 960, i / 2 * 540))
	s.save_png(out.path_join("squares.png"))

## One of them from a little before him, as he goes.
func _close(p: Person) -> Image:
	hero().visible = false
	for i in 2:
		await get_tree().process_frame
		var eye := p.at + Vector3(sin(p.yaw + 0.45), 0.42, cos(p.yaw + 0.45)) * 4.4
		View.cam.global_transform = Transform3D(Basis.looking_at(p.at + Vector3(0, 0.95, 0) - eye), eye)
		View.cam.fov = 40.0
		Fig.look_from(View.cam.global_transform)
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	hero().visible = true
	return im.get_region(Rect2i(im.get_width() / 2 - 150, im.get_height() / 2 - 200, 300, 400))

## The square from over the roofs.
func _from_above(mid: Vector3, name_: String) -> Image:
	hero().visible = false
	await get_tree().process_frame
	var y := hero().at.y
	View.cam.global_transform = Transform3D(Basis.looking_at(Vector3(0, -0.62, -1.0)), Vector3(mid.x, y + 17.0, mid.z + 24.0))
	View.cam.fov = 55.0
	Fig.look_from(View.cam.global_transform)
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.save_png(out.path_join(name_ + ".png"))
	hero().visible = true
	im.resize(960, 540, Image.INTERPOLATE_LANCZOS)
	return im

## Every movement there is, two moments of each, by one of them: moves_of=villager_m_2 [from the side: aside=1]
func _all_moves(id: String) -> void:
	var field := Zones.one("dewdrop_glade")
	Mobs.peace = true
	await tp(field.x + 6.0, field.z + 6.0, field.x, field.z)
	var p := Person.new({"id": "look", "name": "", "words": "", "hub": "none", "spot": "", "x": field.x, "z": field.z, "yaw": 1.57 if Main.args.has("aside") else 0.0, "model": "folk/" + id, "does": [], "say": []})
	p._make(main)
	say("the feet of walk go %.2f m/s, his legs are %.2f of the hero's" % [Lent.pace, p._legs])
	var cells: Array[Image] = []
	var names: PackedStringArray = str(Main.args.get("only_moves", ",".join(p._anim.get_animation_list()))).split(",")
	for n in names:
		for k in 2:
			p._anim.play(n)
			p._anim.seek(p._anim.get_animation(n).length * (0.2 + 0.4 * k), true)
			p.node.position = World.floor_at(p.at.x, p.at.z, World.height(p.at.x, p.at.z)) * Vector3.UP + Vector3(p.at.x, 0, p.at.z)
			p.at = p.node.position
			await _front(p, false)
			cells.append(_shot)
	say("in rows of ten, two of each: " + ", ".join(names))
	p.lose()
	var s := Image.create_empty(3000, 400 * ceili(cells.size() / 10.0), false, cells[0].get_format())
	for i in cells.size(): s.blit_rect(cells[i], Rect2i(0, 0, 300, 400), Vector2i(i % 10 * 300, i / 10 * 400))
	s.save_png(out.path_join("moves.png"))
	Mobs.peace = false

var _shot: Image
## A picture from before somebody: he alone, or with the hero beside him.
func _front(p: Person, both: bool) -> void:
	for i in 3: await get_tree().process_frame
	var to := p.at + Vector3(-0.6 if both else 0.0, 0.95, 0)
	View.cam.global_transform = Transform3D(Basis.looking_at(Vector3(-0.5, -0.25, -4.2)), to + Vector3(0.5, 0.25, 4.2))
	View.cam.fov = 40.0
	Fig.look_from(View.cam.global_transform)
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	_shot = im.get_region(Rect2i(im.get_width() / 2 - 150, im.get_height() / 2 - 200, 300, 400))

func _bring_here(hub: String, to: Vector2) -> void:
	var h := Zones.one(hub)
	var by := Vector2(to.x - float(h.x), to.y - float(h.z))
	say("(the land ends before %s: all places are moved by %s)" % [hub, str(by)])
	for q: Dictionary in Zones.zones() + Zones.hubs() + Zones.areas() + (Data.table("npcs").people as Array) + (Data.table("npcs").waystones as Dictionary).values() + (Data.table("quests").places as Dictionary).values():
		q.x = float(q.x) + by.x
		q.z = float(q.z) + by.y
	Folk._root.queue_free()
	Finds._spots = []
	for s: Dictionary in Finds.spots():
		s.x = float(s.x) + by.x
		s.z = float(s.z) + by.y
	Folk.start(main)

## He goes to somebody and speaks with him by the key.
func _to(who: String) -> bool:
	if not Folk.people.has(who): return want(false, "%s lives" % who)
	var p: Person = Folk.people[who]
	var far := dist(p.at.x, p.at.z) > 30.0
	for side_: Vector2 in [Vector2(6, 3), Vector2(-5, 4), Vector2(4, -6), Vector2(-6, -4)]:
		if far: await tp(p.at.x + side_.x, p.at.z + side_.y)
		await go(p.at.x, p.at.z, 2.0, 15.0)
		look_at_(p.at.x, p.at.z)
		hold("forward")
		await step(2)
		let("forward")
		await step(4)
		if Folk.near().get("id", "") != who: Folk.speak(who)
		else: act("use")
		await step(6)
		if Ui.panel != "": break
		say("(%s is %.1f m off, the key is for %s: from another side)" % [who, dist(p.at.x, p.at.z), str(Folk.near().get("do", "nobody"))])
		far = true
	return want(Ui.panel != "", "%s speaks (%s)" % [who, Ui.panel])

func _fell(mob: String, n: int, l := 1) -> void:
	for i in n:
		var u := Unit.new()
		u.id = mob
		u.name = mob
		u.foe = true
		u.level = l
		u.at = Vector3(Quests.homes([mob])[0].x, 0, Quests.homes([mob])[0].z)
		Bus.it.felled.emit(u, Combat.hero)
	await step(2)

## One of Curt's, met where it lives and fought with the blade: it must count for the quest that asks for it.
func _fights(mob: String) -> void:
	var camp := Zones.one("dewdrop_glade")
	await tp(camp.x, camp.z)
	await secs(2.0)
	var l := Mobs.list.filter(func(u: Unit) -> bool: return u.id == mob and not u.dead)
	if not want(not l.is_empty(), "some %s live in the glade (%d)" % [mob, l.size()]): return
	l.sort_custom(func(a: Unit, b: Unit) -> bool: return dist(a.at.x, a.at.z) < dist(b.at.x, b.at.z))
	var u: Unit = l[0]
	var had := int(Quests.entry("sb_drops").counts[0])
	await tp(u.at.x + 5.0, u.at.z)
	Combat.aim_at(u)
	Combat.attack(true)
	var t := 0.0
	while not u.dead and not hero().down and t < 45.0:
		if dist(u.at.x, u.at.z) > 1.8: await go(u.at.x, u.at.z, 1.6, 3.0)
		look_at_(u.at.x, u.at.z)
		await secs(0.25)
		t += 0.25
	Combat.attack(false)
	want(u.dead, "he fells it himself (%s, he has %d of %d left)" % [u.name, int(Combat.hero.hp), int(Combat.hero.hp_max)])
	await step(4)
	want(int(Quests.entry("sb_drops").counts[0]) > had, "and the quest counts it")
	await pic("felled")

## Presses the first of these words that stands on the board.
func _choose(words: Array) -> bool:
	for i in 40:      # the words may still be running in
		var l := _buttons()
		for w: String in words:
			for b: Button in l:
				if not w in _words_of(b): continue
				if b.disabled:      # he must say first which piece he will have
					var pick := l.filter(func(q: Button) -> bool: return q.has_meta("pick"))
					if pick.is_empty(): continue
					await _press(pick[0])
				if b.disabled: continue
				await _press(b)
				return true
		await step(2)
	return want(false, "one may choose %s: there is %s on '%s'" % [str(words), str(_choices()), Ui.panel])

const TAKE := ["I will do it", "I'll do it"]
const GIVE := ["Thank you", "(common)", "(uncommon)", "(rare)"]

func _shut() -> void:
	for i in 6:
		if Ui.panel == "": return
		Ui.shut()
		await step(4)

func _is(id: String, s: String) -> bool: return want(Quests.state(id) == s, "%s is %s (%s)" % [id, s, Quests.state(id)])

func _hand_in(id: String) -> void:
	_is(id, "ready")
	var had := Sheet.coins
	var xp := Sheet.level * 100000 + Sheet.xp
	await _to(Quests.ender(id))
	await _choose(GIVE)
	_is(id, "done")
	want((Sheet.level * 100000 + Sheet.xp > xp or Sheet.level == 60) and Sheet.coins >= had, "it was worth it: level %d, %d xp, %d coins" % [Sheet.level, Sheet.xp, Sheet.coins])

## quests=sunblossom (all of a land that are no boss's) or quests=sb_ducks,sb_snore: each by itself, by the keys: asked for, the place gone to, what lies there picked up, looked at, brought and told. What must fall falls by word (_fell); whether it lives there is looked at.
func _each_quest(which: String) -> void:
	Mobs.peace = true
	var l := Array(which.split(",")) if not Zones.zones().any(func(z: Dictionary) -> bool: return z.id == which) else Quests.table().keys().filter(func(id: String) -> bool: return Quests.row(id).zone == which and not Quests.hard(id))
	for id: String in l:
		if not want(Quests.table().has(id), "there is a quest %s" % id): continue
		var r := Quests.row(id)
		if r.get("cls", Sheet.cls) != Sheet.cls: continue
		await _shut()
		Quests.log.clear()
		Quests.done = {}
		for q: String in Quests.table(): if q != id: Quests.done[q] = 1
		Sheet.set_level(int(r.level))
		for b in Sheet.bag.size(): Sheet.bag[b] = {}
		Quests._stale = true
		Finds._stale = true
		await _to(Quests.giver(id))
		await secs(0.6)
		await pic(id + "_a", true)
		await _choose(TAKE)
		await _shut()
		if not want(Quests.state(id) in ["taken", "ready"], "%s is taken (%s)" % [id, Quests.state(id)]): continue      # a word to bring is ready at once
		for i: int in r.tasks.size(): await _does(id, i, r.tasks[i])
		if r.tasks[-1].kind == "talk" and Quests.entry(id).get("counts", [0]).size() == 1:
			await _to(Quests.ender(id))
			await secs(0.6)
			await pic(id + "_c", true)
			await _choose(GIVE)
			_is(id, "done")
		else: await _hand_in(id)
		say("%s: done" % id)
	await _shut()

func _does(id: String, i: int, t: Dictionary) -> void:
	var there := func() -> bool: return int(Quests.entry(id).get("counts", [99, 99, 99])[i]) >= int(t.n)
	if t.kind == "talk": return
	if t.kind == "have":      # what falls and from whom is tried by folk.sh; here he has it
		want(not Quests._where(id, t).is_empty(), "%s: the map shows where a %s is to be had" % [id, Items.make(t.of).name])
		Sheet.give(Items.make(t.of), int(t.n))
		await step(3)
		want(there.call(), "%s: he has %d %s" % [id, int(t.n), Items.make(t.of).name])
		return
	if t.kind == "do":
		if t.of not in ["craft", "scroll"]: return
		Sheet.gain_coins(200)
		await _shut()
		await _to(t.by)
		if t.of == "craft":
			await _choose(["Can you make me something?"])
			await secs(0.6)
			await pic(id + "_b", true)
			if Ui.panel == "craft": Craft.make(Craft.list(Folk.who(t.by).craft, Sheet.cls).filter(func(q: Dictionary) -> bool: return q.why == "" and t.get("what", q.id) == q.id)[0].id)      # its own board is tried by Glenn
		else:
			await _choose(["Read one of my scrolls for me"])
			await secs(0.6)
			await pic(id + "_b", true)
			for k in int(t.n) - 1: await _choose(["Another one"])
		await step(4)
		want(there.call(), "%s: it is done (%s)" % [id, t.of])
		await _shut()
		return
	if t.kind == "reach":
		var p := Quests.place(t.of)
		var r := float(t.get("r", p.r))
		await tp(p.x + (r + 14.0) * 0.8, p.z + (r + 14.0) * 0.6, p.x, p.z)
		await secs(1.5)
		if there.call(): say("%s: he was there before he went" % id)
		await go(p.x, p.z, r * 0.6, 25.0, there)
		await secs(0.6)
		want(there.call(), "%s: he has been there (%.0f m from it)" % [id, dist(p.x, p.z)])
		look_at_(p.x, p.z)
		for a: Dictionary in Zones.areas(): if a.has("boss") and dist(a.x, a.z) < 100.0: look_at_(a.x, a.z)
		await secs(1.5)
		want(not Mobs.list.any(func(u: Unit) -> bool: return u.rank == "boss" and u.in_fight), "%s: no boss has noticed him" % id)
		await pic(id + "_b", true)
		return
	var mobs: Array = t.get("from", Quests._list(t.of))
	if t.kind == "gather" and not t.has("from"):
		Quests._stale = true
		await step(2)
		var all := Finds._things.filter(func(q: Dictionary) -> bool: return q.quest == id)
		want(all.size() >= int(t.n), "%s: enough lies there: %d for %d" % [id, all.size(), int(t.n)])
		var n := 0
		for q: Dictionary in all:
			if there.call(): break
			await tp(q.at.x + 4.0, q.at.z + 3.0, q.at.x, q.at.z)
			await until(func() -> bool: return Finds._nodes.has(q.id), 3.0)
			await go(q.at.x, q.at.z, 1.2, 8.0)
			if n == 0:
				await step(10)
				side = [0.5, 2.6, 5.0]
				await pic(id + "_b", true)
				side = []
			await until(func() -> bool: return Folk.near().get("kind", "") == "thing", 1.0)
			var had := int(Quests.entry(id).counts[i])
			act("use")
			await secs(0.9)
			if n == 0: await pic(id + "_got", true)
			if int(Quests.entry(id).get("counts", [0])[i]) == had: say("%s: one at %.0f, %.0f is not to be had (%s)" % [id, q.at.x, q.at.z, str(Folk.near().get("do", "nothing near"))])
			n += 1
		want(there.call(), "%s: he has them all" % id)
		return
	var a: Dictionary = Quests.place(t.at) if t.has("at") else Quests.homes(mobs, int(Quests.row(id).level))[0]
	await tp(a.x, a.z)
	await until(func() -> bool: return Mobs.list.any(func(u: Unit) -> bool: return u.id in mobs and not u.dead), 6.0)
	want(Mobs.list.any(func(u: Unit) -> bool: return u.id in mobs and not u.dead), "%s: some %s live in %s" % [id, str(mobs), a.name])
	for k in 60:
		if there.call(): break
		var u := Unit.new()
		u.id = mobs[k % mobs.size()]
		u.name = u.id
		u.foe = true
		u.level = int(Quests.row(id).level)
		u.at = Vector3(a.x, 0, a.z)
		Bus.it.felled.emit(u, Combat.hero)
	await step(2)
	want(there.call(), "%s: enough have fallen" % id)

func _first_quests() -> void:
	# a word
	await _to("maela")
	await pic("talk")
	await _choose(TAKE)
	await _shut()
	_is("sb_awake", "ready")
	await _hand_in("sb_awake")
	# fell: the next is offered in the same breath
	await _choose(TAKE)
	_is("sb_drops", "taken")
	await _shut()
	await _fights("green_slime")
	await _fell("green_slime", 3 - int(Quests.entry("sb_drops").counts[0]))
	want(int(Quests.entry("sb_drops").get("counts", [0])[0]) == 3, "three of five")
	# herbs
	await _to("maela")
	await _choose(TAKE)
	await _shut()
	_is("sb_dew", "taken")
	var g := Zones.one("dewdrop_glade")
	want(Finds._things.size() >= 5, "dewcups grow in the glade (%d)" % Finds._things.size())
	var got := 0
	for t: Dictionary in Finds._things.duplicate():
		if Quests.state("sb_dew") != "taken": break
		if dist(t.at.x, t.at.z) > 25.0: await tp(t.at.x + 4.0, t.at.z + 3.0)
		await until(func() -> bool: return Finds._nodes.has(t.id), 2.0)
		await go(t.at.x, t.at.z, 1.2, 12.0)
		if got == 0:
			await step(12)
			await pic("dewcup")
		await until(func() -> bool: return Folk.near().get("kind", "") == "thing", 1.0)
		act("use")
		await secs(0.9)
		got += 1
		if got == 2:      # saved in the middle, gone on with
			want(Save.write(5), "the game is saved")
			var was := JSON.stringify([Quests.log, Quests.done])
			await _fell("green_slime", 2)
			_is("sb_drops", "ready")
			want(Save.read(5), "and opened")
			want(JSON.stringify([Quests.log, Quests.done]) == was, "the quests are as they were")
			await secs(0.5)
			await tp(t.at.x, t.at.z)
	_is("sb_dew", "ready")
	await _fell("green_slime", 2)
	await _hand_in("sb_dew")
	await _shut()
	await _hand_in("sb_drops")
	await _choose(TAKE)
	_is("sb_dress", "taken")
	await _shut()
	var boots := range(Sheet.bag.size()).filter(func(b: int) -> bool: return not Sheet.bag[b].is_empty() and Sheet.bag[b].item.slot == "feet" and Sheet.why_not(Sheet.bag[b].item) == "")      # a slime may have dropped a pair that is not for him
	if want(not boots.is_empty(), "Odrin's boots are in his bag"): want(Sheet.wear(boots[0]) == "", "he puts the boots on")
	await _hand_in("sb_dress")
	# learn, and a talent
	if Sheet.level < 2: Sheet.gain_xp(Rules.xp_to(1) - Sheet.xp)
	await _shut()
	await _to("odrin")
	for i in 3:
		if Quests.state("sb_teacher") == "taken": break
		await _choose(TAKE)
	_is("sb_teacher", "taken")
	await _shut()
	var who := Quests.ender("sb_teacher")
	await _to(who)
	await pic("trainer")
	for i in 3: if Ui.panel != "trainer": await _choose(["Teach me", "Something else", "I am on my way", "Not now"])
	await step(4)
	await pic("skills")
	say("he has %d coins; %s" % [Sheet.coins, str(Sheet.can_learn(8).slice(0, 4))])
	var first: Dictionary = Sheet.can_learn(8)[0]
	want(first.ok, "he can learn something now: %s %s" % [first.id, first.why])
	if Ui.panel == "trainer": want(Sheet.learn(first.id, int(first.rank)) == "", "he learns")
	else: await _choose(["rank"])
	await _shut()
	await _hand_in("sb_teacher")
	await _choose(TAKE)
	_is("sb_talent", "taken")
	await _shut()
	for t: String in Talents.rows(): if Sheet.points_free() > 0: Sheet.put_talent(t)
	await _hand_in("sb_talent")
	await _shut()
	await _places()

# ---------------------------------------------------------------- the inn, the stones, the charm, a mount, falling

func _places() -> void:
	var stone := Stones.spot("hearthglade")
	await tp(stone.x + 7.0, stone.z + 5.0, stone.x, stone.z)
	await secs(1.5)
	await pic("stone")
	await go(stone.x, stone.z, 2.8, 8.0)
	want(Folk.near().get("kind", "") == "waystone", "the waystone answers (%s)" % str(Folk.near().get("do", "")))
	Stones.known["millbrook"] = true
	Folk.travel("millbrook")
	await secs(0.55)
	await pic("travel")
	await secs(1.6)
	var to := Stones.spot("millbrook")
	want(hero().fixed == null and Ui.it.curtain.color.a < 0.05, "he is his own again after the journey")
	say("he stands %.1f m from Millbrook's stone (the land may end before it)" % dist(to.x, to.z))
	Folk.home()
	await secs(1.0)
	want(not Combat.hero.cast.is_empty(), "the charm is being cast")
	hold("forward")
	await secs(0.6)
	let("forward")
	want(Combat.hero.cast.is_empty() and Folk.charm().left == 0.0, "moving breaks it off")
	await secs(0.8)
	Folk.home()
	await secs(7.2)
	to = Stones.spot("hearthglade")
	want(dist(to.x, to.z) < 6.0 and Folk.charm().left > 590.0, "it brings him home (%.1f m), and sleeps %.0f s" % [dist(to.x, to.z), Folk.charm().left])
	# a mount
	Folk.mount()
	await secs(1.6)
	want(Folk.riding() == "", "without one he does not ride")
	Mounts.owned["mount_moonstag"] = true
	Folk.mount()
	await secs(1.6)
	want(Folk.riding() == "mount_moonstag", "he rides")
	main.view.yaw += 2.4
	hold("forward")
	await secs(1.0)
	var a := hero().at
	await secs(1.0)
	say("%.1f m/s" % Vector2(hero().at.x - a.x, hero().at.z - a.z).length())
	await pic("ride")
	side = [1.4, 0.2, 5.0]
	await pic("ride_side")
	side = []
	act("jump")
	await secs(0.3)
	await pic("ride_jump")
	await secs(1.0)
	let("forward")
	await secs(0.6)
	Folk.mount()
	await secs(0.3)
	want(Folk.riding() == "" and hero().fixed == null, "and gets off")
	await _mounts_heard()
	# falling
	Combat.fell(Combat.hero, null)
	await secs(1.0)
	want(not Folk.rises().is_empty(), "fallen: he will rise at %s in %.0f s" % [Folk.rises().get("name", "?"), Folk.rises().get("in", 0.0)])
	if Main.args.has("wait"): await secs(8.0)      # by himself; else he does not wait for it
	else: Folk.rise()
	await secs(0.5)
	want(not hero().down and dist(to.x, to.z) < 6.0, "he has risen at the stone (%.1f m)" % dist(to.x, to.z))
	await _shut()
	await _trade()

## Each of the three calls as he gets on, is heard walking, says something standing, and the wyrm beats its wings in a jump.
func _mounts_heard() -> void:
	var field := Zones.one("dewdrop_glade")      # in the open: the camp has fences
	await tp(field.x, field.z)
	Mobs.peace = true
	for id: String in Mounts.ALL:
		Mounts.owned[id] = true
		await secs(0.5)
		Snd.heard.clear()
		Folk.mount(id)
		await until(func() -> bool: return Folk.riding() == id, 2.0)
		if not want(Folk.riding() == id, "he rides %s" % id): continue
		var leant := 0.0      # it rears as it calls, and he with it, as the whole seat does
		var off := 0.0
		for i in int(1.3 / F):
			await step()
			var up: Vector3 = hero().fig.global_basis.y.normalized()
			leant = maxf(leant, rad_to_deg(up.angle_to(Vector3.UP)))
			off = maxf(off, rad_to_deg(up.angle_to(Mounts.seat_now().basis.y.normalized())))
			if Main.args.has("course"): say("%s %d %s: he %.0f, the seat %.0f" % [id.substr(6), i, Mounts._gait, rad_to_deg(up.angle_to(Vector3.UP)), rad_to_deg(Mounts.seat_now().basis.y.normalized().angle_to(Vector3.UP))])
			if i == int(0.45 / F):
				side = [1.6, 0.2, 7.0]
				await pic("rears_" + id)
				side = []
		want(leant > 2.0 and off < 1.2 + rad_to_deg(absf(Mounts._lie.x)) * 0.5, "it rears, and he leans with its back (%.0f degrees, never more than %.0f from the seat)" % [leant, off])
		Mounts._still = 0.2      # it would be a while
		await secs(0.6)
		want(hero().fig.global_basis.y.normalized().angle_to(Vector3.UP) < 0.25, "and sits upright again")
		hold("forward")
		await secs(1.2)
		var was: float = Mounts._anim.current_animation_position if Mounts._anim else 0.0
		await step(3)
		want(Mounts._anim == null or Mounts._anim.is_playing() and Mounts._anim.current_animation_position != was, "its legs go on after the first stride (%s, x%.2f)" % [Mounts._gait, Mounts._anim.speed_scale if Mounts._anim else 0.0])
		side = [1.6, 0.2, 7.0]
		await pic("run_" + id)
		side = []
		act("jump")
		await secs(1.2)
		let("forward")
		await secs(0.4)
		side = [1.6, 0.2, 7.0]
		await pic("on_" + id)
		side = []
		var l: Array = ["_call", "_idle", "_run" if Snd.has(id + "_run") else "_step"] + (["_wing"] if id == "mount_starwyrm" else [])
		var none := l.filter(func(q: String) -> bool: return not id + q in Snd.heard or not Snd.has(id + q))
		want(none.is_empty(), "and it is heard: %s, %d steps%s" % [", ".join(l), Snd.heard.count(id + l[2]), "" if none.is_empty() else ", but not " + str(none)])
		if id != "mount_starwyrm": want(not "mount_starwyrm_wing" in Snd.heard, "no wings on it")
		Folk.mount()
		await secs(0.3)
	Mobs.peace = false
	Folk.to("hearthglade")
	await secs(0.5)

# ---------------------------------------------------------------- the mounts that come to him (waits.gd)

## Level 20, 40 and 60: the letter, the way there, the hand held out, the first ride back to who wrote it. What the new level's board, the trainer and the spellbook say of it.
func _waits() -> void:
	Mobs.peace = true
	Sheet.set_level(17)
	Folk.to("hearthglade")
	await secs(4.0)
	want(Waits.sent.is_empty() and Quests.log.is_empty() and Mounts.next().get("level", 0) == 20, "no letter before its time; the next mount is spoken of at 20")
	want(Mounts.news(18) == ["At level 20 a mount waits for you"] and Mounts.news(17).is_empty(), "a new level's board looks forward: %s" % str(Mounts.news(18)))
	for q: Array in [[20, "cr_saddle", "winifred"], [40, "cr_lion", "torvald"], [60, "en_wyrm", "lumi"]]:
		var id: String = q[1]
		var r := Quests.row(id)
		var animal: String = r.brings
		Folk.to(["stiltmere", "aurenhal", "lastlight"][int(q[0]) / 20 - 1])
		await secs(0.5)
		Sheet.set_level(int(q[0]) - 1)
		Sheet.gain_xp(Rules.xp_to(int(q[0]) - 1) + 1)      # as it happens: with the board of a new level
		want(Sheet.level == int(q[0]), "level %d" % Sheet.level)
		await secs(1.6)
		await pic("level_%d" % q[0])
		await until(func() -> bool: return Quests.state(id) == "taken", 8.0)
		if not want(Quests.state(id) == "taken" and Waits.sent.has(id) and Quests.entry(id).tracked, "a letter comes at level %d: %s" % [q[0], r.name]): continue
		await until(func() -> bool: return Ui.it.hud.fan._now.get("kind", "") == "event", 12.0)
		await secs(1.0)
		want(Ui.it.hud.fan._now.get("title", "") == "A letter for you", "and the board says so")
		await pic("letter_%d" % q[0])
		want(Quests.marks().any(func(m: Dictionary) -> bool: return m.id == id and m.kind == "area"), "its place is on the map")
		await secs(5.0)
		var p := Quests.place(r.waits)
		await tp(p.x + 13.0 * sin(float(p.yaw)), p.z + 13.0 * cos(float(p.yaw)), p.x, p.z)
		await until(func() -> bool: return Waits._at.has("node"), 10.0)
		if not want(Waits._at.get("id", "") == animal, "%s stands there" % animal): continue
		await secs(2.5)
		await pic("waits_%d" % q[0])
		await go(p.x, p.z, 2.8, 12.0)
		await secs(0.5)
		if r.has("shy"):
			key(KEY_E)
			await step(2)
			key(KEY_E, false)
			await secs(2.6)
			want(not Mounts.owned.has(animal), "it does not come as long as it wants something: %s" % Waits._wants())
			if q[0] == 40: Sheet.give(Items.make("food_4"), 4)
			else:
				for t: Dictionary in Finds._things.duplicate(): if t.quest == id and int(Quests.entry(id).counts[0]) < 5: Quests.found(Quests.entry(id), 0, t.at)
			await secs(0.5)
		want(Folk.near().get("kind", "") == "mount", "E holds out his hand: %s" % str(Folk.near().get("do", "")))
		await pic("near_%d" % q[0])
		key(KEY_E)
		await step(2)
		key(KEY_E, false)
		await secs(1.0)
		await pic("hand_%d" % q[0])
		await until(func() -> bool: return Mounts.owned.has(animal), 4.0)
		await secs(0.4)
		if not want(Mounts.owned.has(animal) and Folk.riding() == animal and Quests.state(id) == "ready", "it is his, he sits on it, and the quest is ready"): continue
		if q[0] == 40: want(Sheet.count("food_4") == 1, "it has eaten three")
		await secs(1.2)
		await pic("his_%d" % q[0])
		hold("forward")
		await secs(1.5)
		var a := hero().at
		await secs(1.0)
		want(absf(Vector2(hero().at.x - a.x, hero().at.z - a.z).length() / (5.4 * Mounts.pace(animal)) - 1.0) < 0.25, "it runs %.1f m/s, %s" % [Vector2(hero().at.x - a.x, hero().at.z - a.z).length(), Mounts.how_fast(animal)])
		await pic("rides_%d" % q[0])
		let("forward")
		await secs(0.5)
		tap(KEY_Z)
		await secs(0.6)
		want(Folk.riding() == "", "Z lets it go")
		tap(KEY_Z)
		await secs(1.8)
		want(Folk.riding() == animal, "and calls the best he has")
		await _to(q[2])
		Folk.speak(q[2])
		await secs(0.4)
		Speech.quest(q[2], id)
		await secs(0.4)
		await pic("told_%d" % q[0])
		Quests.finish(id)
		want(Quests.done.has(id), "%s hears of it" % q[2])
		await _shut()
	want(Mounts.next().is_empty() and Mounts.best() == "mount_starwyrm", "he has all three, and the fastest comes")
	Mounts.choose("mount_moonstag")
	want(Mounts.best() == "mount_moonstag", "or the one he would rather have")
	Ui.open("book")
	await secs(0.3)
	Ui.get_panel("book").tab = "mounts"
	Ui.get_panel("book").fresh()
	await secs(0.4)
	await pic("book_mounts")
	Ui.shut("book")
	var kept := Stones._give().duplicate(true)
	Stones._take(kept)
	want(Mounts.pick == "mount_moonstag" and Waits.sent.size() == 3, "and it is kept")
	Mobs.peace = false

## "It should be easy to see you got them highlighted and interact with them" (Robin): from every side and far off a click beside him is still for him, his name and his mark are his too; E from 4.5 m;
## a boar, a body and a piece that lie by him do not take it from him; he looks up.
func _clicks() -> void:
	Mobs.peace = true
	Sheet.set_level(8)
	for who: String in ["odrin", "maela", "hettie", "bergit", "florian"]:
		if not Folk.people.has(who): continue
		var p: Person = Folk.people[who]
		var hits := 0
		var of := 0
		var said := []
		for far: float in [4.0, 12.0, 25.0]:
			for side_: float in [0.4, -0.9]:
				var a := p.home_yaw + side_
				await tp(p.at.x + sin(a) * far, p.at.z + cos(a) * far, p.at.x, p.at.z)
				await secs(1.5)
				var clear := World.clear(View.cam.global_position, p.at + Vector3(0, p.tall * 0.55, 0)) >= 0.9
				var right := View.cam.global_basis.x
				for o: Array in [["his feet", right * 0.0 + Vector3(0, 0.15, 0)], ["his middle", Vector3(0, p.tall * 0.5, 0)], ["left of him", right * -0.55 + Vector3(0, p.tall * 0.6, 0)], ["right of him", right * 0.55 + Vector3(0, p.tall * 0.4, 0)], ["over his head", Vector3(0, p.tall + 0.35, 0)]]:
					var g := View.cam.unproject_position(p.at + o[1])
					if not clear: continue
					of += 1
					if Does._person(g).get("id", "") == who or Folk.pointed_off < INF: hits += 1      # or it is on the very body of another (a child who runs about there)
					else: said.append("%s at %.0f m: %s" % [o[0], far, str(Does._person(g).get("id", "nobody"))])
		want(of > 0 and hits >= of * 0.9, "%s: %d of %d points round him are his%s" % [who, hits, of, " (%s)" % ", ".join(said) if said else ""])
		var y := p.home_yaw
		await tp(p.at.x + sin(y) * 4.4, p.at.z + cos(y) * 4.4, p.at.x, p.at.z)
		await secs(1.2)
		want(Folk.near().get("id", "") == who, "E from %.1f m is for %s: %s" % [p.d, who, str(Folk.near().get("do", ""))])
		var m := Trial.mob("goblin_scavenger", 2.0, 8)      # one walks up beside him, and one lies there
		m.at = p.at + Vector3(cos(y), 0, -sin(y)) * 1.1
		await step(2)
		m.at = p.at + Vector3(cos(y), 0, -sin(y)) * 1.1
		var u := Does.under(View.cam.unproject_position(p.at + Vector3(0, p.tall * 0.5, 0)))
		want(u == null and Folk.near().get("id", "") == who, "with a goblin beside him a click on him is for him (%s)" % ("him" if u == null else u.name))
		want(Does.under(View.cam.unproject_position(m.chest())) == m, "and one on the goblin is for the goblin")
		m.hp = 1.0
		Combat.fell(m, Combat.hero, {"id": "w_attack"})
		Combat.hero.in_fight = false
		await secs(1.5)
		key(KEY_E)
		await step(2)
		key(KEY_E, false)
		await secs(0.6)
		want(Folk.with == who, "beside a body E still speaks to %s (%s)" % [who, Folk.with])
		var to_him := absf(angle_difference(p.yaw, atan2(hero().at.x - p.at.x, hero().at.z - p.at.z)))
		want(to_him < 0.35 or p.row.get("way", "") == "sit", "he has turned to him (%.0f degrees off)" % rad_to_deg(to_him))
		await pic("speaks_" + who)
		await _shut()
		Mobs.clear()
	Mobs.peace = false

## The fastest of them where it is hard: through a town and its gates, along water and into it, up and down what is steep, a door. The land must be there, his feet on it, and the eye behind him.
func _fast() -> void:
	Mobs.peace = true
	Sheet.set_level(60)
	Mounts.owned["mount_starwyrm"] = true
	Places.tells = true
	for leg: Array in [["the road from Hearthglade to Millbrook", -60, 1262, 80, 930], ["up to Anvilrest", -1050, 60, -880, 0], ["over the Feather Crags", -1250, -260, -1050, 40], ["Emberhall to the terraces", -840, -790, -860, -1060], ["Last Light to the castle", 0, -700, 0, -1200], ["the coast", 860, -800, 1080, -1000]]:
		await tp(float(leg[1]), float(leg[2]), float(leg[3]), float(leg[4]))
		await secs(3.0)
		Mounts._get_on("mount_starwyrm")
		await secs(0.4)
		Places.told.clear()
		var o := {"low": 0.0, "near": 9.0, "far": 0.0, "fast": 0.0, "off": 0, "was": hero().at, "jump": 0.0, "where": ""}
		var look := func() -> bool:
			var h := hero()
			if h.at.y - World.height(h.at.x, h.at.z) < o.low:
				o.low = h.at.y - World.height(h.at.x, h.at.z)
				o.where = "%.1f, %.1f, %.1f, from %.1f, %.1f, %.1f, the floor %.1f, %s" % [h.at.x, h.at.y, h.at.z, o.was.x, o.was.y, o.was.z, World.floor_at(h.at.x, h.at.z, h.at.y + 0.9), "on it" if h.ground else "in the air"]
			var e: float = View.cam.global_position.distance_to(h.at)
			o.near = minf(o.near, e)
			o.far = maxf(o.far, e)
			o.fast = maxf(o.fast, h.speed)
			o.jump = maxf(o.jump, absf(h.at.y - o.was.y))
			o.was = h.at
			if Folk.riding() == "":
				o.off += 1
				if not h.swim and h.ground: Mounts._get_on("mount_starwyrm")
			return false
		var there: bool = await go(float(leg[3]), float(leg[4]), 14.0, 90.0, look)
		want(o.low > -0.5 and o.far < 14.0, "%s: %s, at most %.1f m/s, never more than %.2f m under the land, the eye %.1f to %.1f m off, the greatest step in a frame %.2f m, off it %d frames, %d things late" % [leg[0], "there" if there else "held up %.0f m before, at %.0f, %.0f (he only knows straight on)" % [dist(float(leg[3]), float(leg[4])), hero().at.x, hero().at.z], o.fast, -o.low, o.near, o.far, o.jump, o.off, Places.told.filter(func(l: String) -> bool: return l.begins_with("LATE")).size()])
		if o.low < -0.3: say("  under it at " + o.where)
		for l: String in Places.told.filter(func(l: String) -> bool: return l.begins_with("LATE")).slice(0, 4): say("  " + l)
	# into the city by each of its roads, over the bridges and through the gates
	var city := Zones.one("aurenhal")
	for q: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://world/land/roads.json")).roads:
		if q.kind != "road": continue
		var way: Array = (q.pts as Array).map(func(a: Array) -> Vector2: return Vector2(float(a[0]), float(a[2])))
		if way[-1].length() < way[0].length(): way.reverse()
		if way[0].distance_to(Vector2(float(city.x), float(city.z))) > float(city.r) + 20.0: continue
		way = way.filter(func(a: Vector2) -> bool: return a.length() < 330.0)
		way.reverse()
		if way.size() < 3: continue
		await tp(way[0].x, way[0].y, way[1].x, way[1].y)
		await secs(3.0)
		Mounts._get_on("mount_starwyrm")
		var ok := true
		var top := 0.0
		for a: Vector2 in way.slice(1):
			if not ok: break
			ok = await go(a.x, a.y, 5.0, 15.0)
			top = maxf(top, hero().speed)
		want(ok and Folk.riding() != "", "into Aurenhal from %.0f, %.0f to %.0f, %.0f%s" % [way[0].x, way[0].y, way[-1].x, way[-1].y, "" if ok else ": stuck at %.0f, %.0f" % [hero().at.x, hero().at.z]])
	Mobs.peace = false

# ---------------------------------------------------------------- a stall, the inn, a bounty, a chest, an herb

func _trade() -> void:
	Sheet.set_level(20)
	Sheet.gain_coins(5000)
	await _to("pim")
	await _choose(["Show me"])
	await step(6)
	want(Ui.panel == "shop" and not Trade.now.is_empty() and Trade.now.sells.size() > 3, "the stall is open: %s" % str(Trade.now.get("sells", []).map(func(w: Dictionary) -> String: return "%s %d %s" % [w.item.id, w.cost, w.why])))
	await pic("stall")
	var had := Sheet.coins
	want(Trade.buy(0, 2) == "" and Sheet.coins < had, "he buys two potions")
	await _shut()
	Stones.bound = "millbrook"
	await _to("dovey")
	if Ui.panel == "quest" or "Not now" in str(_choices()): await _choose(["Not now"])
	await _choose(["Let this be my home"])
	want(Stones.bound == "hearthglade", "the inn is his home")
	await _shut()
	await _to("odrin")
	for i in 4: if "Not now" in str(_choices()): await _choose(["Not now"])
	await _choose(["What is on the board"])
	await pic("board")
	await _choose(["Bounty:"])
	await _choose(TAKE)
	await _shut()
	var b := Quests.log.filter(func(q: Dictionary) -> bool: return q.id.begins_with("b."))
	if want(b.size() == 1, "he has taken a bounty"):
		Quests.test(b[0].id, "ready")
		await _to("odrin")
		await _choose(GIVE)
		want(Quests.entry(b[0].id).is_empty(), "and handed it in")
	await _shut()
	# what lies about: made here before him, whatever the land is like
	var h := hero()
	var f := Vector3(sin(main.view.yaw), 0, cos(main.view.yaw))
	var side_ := Vector3(-f.z, 0, f.x)
	var i := 0
	for l: String in ["flower", "mushroom", "crystal", "herb", "page", "tablet", "wisp", "lantern", "keg", "box", "chest"]:
		Finds._make("show %s" % l, h.at + f * (4.5 if i % 2 else 3.2) + side_ * (i - 5) * 0.75, {"looks": l, "glow": "#8affb0" if l == "herb" else "#ffe08a" if l == "chest" else "#9ad8ff"}, {})
		i += 1
	hero().visible = false
	await secs(0.6)
	await pic("finds")
	hero().visible = true
	for l: String in Finds._nodes.keys(): if l.begins_with("show "): Finds._lose(l)
	for k: String in ["chest", "herb"]:
		var s: Array = Finds.spots().filter(func(q: Dictionary) -> bool: return q.kind == k and Finds._good(float(q.x), float(q.z)))
		s.sort_custom(func(a: Dictionary, c: Dictionary) -> bool: return dist(a.x, a.z) < dist(c.x, c.z))
		if not want(not s.is_empty(), "there is a %s on the land" % k): continue
		say("the nearest %s: %s, %.0f m from the camp" % [k, s[0].id, dist(s[0].x, s[0].z)])
		await tp(float(s[0].x) + 5.0, float(s[0].z))
		await secs(0.6)
		await go(float(s[0].x), float(s[0].z), 1.3, 8.0)
		await until(func() -> bool: return Folk.near().get("kind", "") == k, 1.0)
		had = Sheet.coins
		act("use")
		await secs(1.0)
		want(not Finds._nodes.has(s[0].id), "the %s is his" % k)
		if k == "chest": want(Sheet.coins > had, "with coins in it (%d)" % (Sheet.coins - had))
	await _shut()

## The buttons one can see, by the hand of the glass; a row that draws its words itself keeps them in "words".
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
