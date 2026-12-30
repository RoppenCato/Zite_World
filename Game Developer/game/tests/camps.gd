extends Bot
## Who lives where: every area filled (how many, on dry and level ground, off the roads, levels as the design says), every lair with its boss in it; nobody comes back before his eyes or beside him; and what forty awake cost.
## cost=1: only what they cost, in the budget of 2.5 ms a frame (Roland, GD), at places where many stand and with forty at him at once.
## ride=1: in real time at a gallop through three lands (roads=hearthglade:millbrook,...): the longest frames, and whether somebody was made in them. With nomobs=1 the same ride without them, to know whose the hitch is.
## sh tools/play.sh camps C:/folder [quick=1] [area=dewdrop_glade] [cost=1] [ride=1]      Owner: Curt.

func play() -> void:
	Save.began = true
	Mobs.lawless = false
	magician(60)
	await secs(0.5)
	if Main.args.has("ride"):
		await ride()
		return
	if Main.args.has("lonely"):
		lonely()
		return
	if Main.args.has("cost"):
		await cost()
		return
	var sum := 0
	var few := []
	var ways: Array = Camps.all.keys().filter(func(k: String) -> bool: return Camps.all[k].has("line"))
	var beside := {}
	var by := 0
	for id: String in ways:
		for p: Dictionary in Camps.places(id):
			by += 1
			beside["%s %d" % [p.id, p.level]] = int(beside.get("%s %d" % [p.id, p.level], 0)) + 1
			if Camps.road(p.x, p.z) < 10.0: say("!! %s stands %.0f m from the road at %.0f,%.0f" % [p.id, Camps.road(p.x, p.z), p.x, p.z])
	say("beside the roads: %d in %d pieces, %s" % [by, ways.size(), beside])
	if by < ways.size(): say("!! few beside the roads")
	var ids: Array = Camps.all.keys().filter(func(k: String) -> bool: return not k in ways)
	for id: String in ids:
		if Main.args.has("area") and id != Main.args.area: continue
		var A: Dictionary = Camps.all[id]
		var t0 := Time.get_ticks_msec()
		var L := Camps.places(id)
		var ms := Time.get_ticks_msec() - t0
		var levels := {}
		var kinds := {}
		var bad := []
		var near := 1e9
		for p: Dictionary in L:
			levels[p.level] = 1
			kinds[p.id] = int(kinds.get(p.id, 0)) + 1
			var wet := World.water(p.x, p.z) - World.height(p.x, p.z)
			var K := Mobs.kind(p.id)
			if wet > 0.2 and not K.swims and float(K.hover) <= 0.0: bad.append("%s stands %.1f m deep at %.0f,%.0f" % [p.id, wet, p.x, p.z])
			for q: Dictionary in Zones.hubs(): near = minf(near, Vector2(p.x - q.x, p.z - q.z).length() - float(q.r))
		sum += L.size()
		var want_ := int(Data.table("spawns").get(id, {}).get("n", 20))
		if L.size() < want_ * 0.8: few.append("%s %d of %d" % [id, L.size(), want_])
		say("%-22s %2d of %2d, %d ms, levels %s, %s%s" % [id, L.size(), want_, ms, levels.keys(), kinds, "" if near > 20.0 else ", %.0f m from a hub" % near])
		for b: String in bad.slice(0, 2): say("!! " + b)
		var known: Array = A.row.mobs.map(func(q: Dictionary) -> String: return q.id)
		for k: String in known: if not kinds.has(k): say("!! nowhere in %s: %s" % [id, k])
		if ms > 60: say("!! %s took %d ms to lay out" % [id, ms])
	say("%d mobs in %d areas" % [sum, ids.size()])
	if not few.is_empty(): say("!! too few places: %s" % ", ".join(few))
	if Main.args.has("quick") or Main.args.has("area"): return
	# the lairs: he comes there, and somebody waits
	for id: String in Camps.lairs:
		var L: Dictionary = Camps.lairs[id]
		await tp(L.at.x + 20.0, L.at.z + 50.0)
		await secs(1.0)
		var b := Mobs.boss(id) as Boss
		if b == null: say("!! %s is not in its lair at %.0f, %.0f" % [id, L.at.x, L.at.z])
		else:
			var up := 0.0
			var down := 0.0
			for i in 24:
				var p := b.on_floor(TAU * i / 24.0, float(b.lair.r) * 0.9)
				up = maxf(up, p.y - b.lair.at.y)
				down = minf(down, p.y - b.lair.at.y)
			say("%-18s lvl %d in its lair, r %.0f, the floor from %.1f to %.1f m, water %.1f" % [id, b.level, b.lair.r, down, up, World.water(b.at.x, b.at.z) - b.lair.at.y])
			if up - down > 3.0: say("!! the floor of %s is uneven: %.1f m" % [id, up - down])
	# he comes back, but not before his eyes nor beside him
	var a: Dictionary = Camps.all["dewdrop_glade"]
	await tp(a.at.x, a.at.z)
	await secs(1.5)
	var fell_ := 0
	for u in Mobs.list.duplicate():
		if u is Mob and not u.dead and u.d < 90.0:
			Combat.fell(u, Combat.hero, {"id": "swing"})
			fell_ += 1
	var known := {}
	for u in Mobs.list: known[u] = true
	var back := 0
	for i in roundi(130.0 / F):
		await step()
		hero().at = Vector3(a.at.x, hero().at.y, a.at.z)
		if i % 60 == 0: main.view.yaw += 0.5      # in steps: turned in every frame, the look here is one frame after theirs, and one just outside the picture seemed to have come before his eyes
		for u in Mobs.list:
			if known.has(u) or not u is Mob: continue
			known[u] = true
			back += 1
			if u.far(Combat.hero) < 24.0: say("!! one came back %.0f m from him" % u.far(Combat.hero))
			if Camps.seen(u.at) and u.far(Combat.hero) < 85.0: say("!! one came back before his eyes, %.0f m off" % u.far(Combat.hero))
	say("%d fell, %d are back within 130 s" % [fell_, back])
	if back < fell_ / 2: say("!! too few are back")
	await cost()

const DEAR := 2.5      ## milliseconds for all of them together in the middle one of 300 frames; the mean may be a little more: other programs run beside a test

func cost() -> void:
	magician(1)      # everybody dares
	Combat.lay(Combat.hero, {"id": "straw", "undying": true, "hidden": true})
	Mobs.weighs = true
	for id: String in str(Main.args.get("where", "mistveil_view_5,gleamcap_path,dewdrop_glade,duskhowl_wood,gravewood")).split(","):
		if not World._spots.has(id): continue
		var at := World.spot(id)
		await tp(at.x, at.z)
		await secs(4.0)
		await _weigh(id)
		# and with all who stand within 45 m at him
		for u in Mobs.list: if u is Mob and u.d < 45.0 and u.st in ["calm", "wait"]: Minds.begin(u)
		await secs(1.5)
		await _weigh(id + ", fight")
	Camps.on = false
	Mobs.lawless = true
	Mobs.clear()
	await tp(Camps.lair("old_bristleback").at.x, Camps.lair("old_bristleback").at.z)
	for i in 40: Mobs.spawn(["meadow_wolf", "wild_boar", "green_slime", "forest_sprite", "lizardman_warrior"][i % 5], Trial.before(8.0 + i % 8 * 2.5, (i / 8 - 2) * 4.0), 5)
	await secs(0.5)
	for u in Mobs.list: if u is Mob: Minds.begin(u)
	await secs(2.5)
	await _weigh("forty at him")
	Mobs.weighs = false

func _weigh(what: String) -> void:
	Mobs.parts = {}
	var L := PackedFloat32Array()
	for i in 300:
		Combat.hero.hp = Combat.hero.hp_max
		await step()
		L.append(Mobs.took)
	L.sort()
	var sum := 0.0
	for q in L: sum += q
	var near := {"60": 0, "90": 0, "far": 0, "awake": 0}
	for u in Mobs.list:
		if not u is Mob or u.dead: continue
		near["60" if u.d < 60.0 else "90" if u.d < 90.0 else "far"] += 1
		if u.awake(): near.awake += 1
	var parts := []
	for k: String in Mobs.parts: parts.append("%s %.2f" % [k, Mobs.parts[k] / 300000.0])
	var line := "%-16s %.2f ms a frame (the middle one %.2f), one in twenty over %.2f, the worst %.2f; %s; within 60 m %d, 90 m %d, farther %d, awake %d" % [what, sum / 300.0, L[150], L[285], L[299], ", ".join(parts), near["60"], near["90"], near.far, near.awake]
	say(("!! too dear: " if L[150] > DEAR or sum / 300.0 > DEAR * 1.4 else "") + line)

## lonely=1: on every road, outside hubs and lairs, the longest stretch on which nobody stands within 30 m of him (Ross's find B11).
const MET := 30.0
const LONELY := 150.0
func lonely() -> void:
	var folk: Array[Vector2] = []
	for id: String in Camps.all: for p: Dictionary in Camps.places(id): folk.append(Vector2(p.x, p.z))
	var j: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://world/land/roads.json"))
	var out_ := []
	for r: Dictionary in (j if j is Array else j.roads):
		var long := 0.0
		var most := 0.0
		var a := Vector2.ZERO
		var worst := []
		var was := Vector2(r.pts[0][0], r.pts[0][2])
		for q: Array in r.pts:
			var p := Vector2(q[0], q[2])
			var by := Zones.hubs().any(func(h: Dictionary) -> bool: return Vector2(h.x, h.z).distance_to(p) < float(h.r) + 30.0) or Camps.lairs.values().any(func(l: Dictionary) -> bool: return Vector2(l.at.x, l.at.z).distance_to(p) < float(l.r) + 30.0) or folk.any(func(f: Vector2) -> bool: return f.distance_to(p) < MET)
			if by: long = 0.0
			else:
				if long == 0.0: a = p
				long += p.distance_to(was) + 0.001
				if long > most:
					most = long
					worst = [a, p]
			was = p
		if most > 60.0: out_.append([most, r.id, worst])
	out_.sort_custom(func(x: Array, y: Array) -> bool: return x[0] > y[0])
	for o: Array in out_: say("%s%-28s %4.0f m with nobody, from %.0f,%.0f to %.0f,%.0f in %s" % ["!! " if o[0] > LONELY else "", o[1], o[0], o[2][0].x, o[2][0].y, o[2][1].x, o[2][1].y, Zones.at(o[2][0].x, o[2][0].y)])

func ride() -> void:
	magician(60)
	Combat.lay(Combat.hero, {"id": "straw", "undying": true, "hidden": true})
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	for w: String in str(Main.args.get("roads", "hearthglade:millbrook,anvilrest:copperdig,lastlight:fallen_abbey")).split(","):
		var a := World.spot(w.split(":")[0])
		var b := World.spot(w.split(":")[1])
		await tp(a.x, a.z, b.x, b.z)
		await secs(1.0)
		for i in 60: await get_tree().process_frame
		var d := (b - a) * Vector3(1, 0, 1)
		var gone := 0.0
		var all: Array = []
		var was := Time.get_ticks_usec()
		var made := 0
		var known := {}
		for u in Mobs.list: known[u.get_instance_id()] = true
		while gone < d.length():
			var now := Time.get_ticks_usec()
			var whole := (now - was) / 1000.0
			was = now
			var dt := minf(whole / 1000.0, 0.1)
			gone += 14.0 * dt
			var p := a + d.normalized() * gone
			hero().place(Vector3(p.x, maxf(World.height(p.x, p.z), World.water(p.x, p.z)), p.z), atan2(d.x, d.z))
			Input.flush_buffered_events()
			main.hands.read(dt)
			var t0 := Time.get_ticks_usec()
			Mobs.weighs = true
			Mobs.parts = {}
			main.step(dt)
			var ours := (Time.get_ticks_usec() - t0) / 1000.0
			var new_: Array = Mobs.list.filter(func(u: Unit) -> bool: return not known.has(u.get_instance_id())).map(func(u: Unit) -> String: return str(u.id))
			for u in Mobs.list: known[u.get_instance_id()] = true
			made += new_.size()
			await get_tree().process_frame
			all.append([(Time.get_ticks_usec() - now) / 1000.0, ours, Mobs.took, new_, gone, Mobs.parts])
		var t: Array = all.map(func(q: Array) -> float: return q[0])
		t.sort()
		say("%-26s %d frames, %d made; the middle one %.1f ms, one in a hundred over %.1f, the longest %.1f" % [w, all.size(), made, t[t.size() / 2], t[int(t.size() * 0.99)], t[-1]])
		var with_: Array = all.filter(func(q: Array) -> bool: return not q[3].is_empty()).map(func(q: Array) -> float: return q[0])
		with_.sort()
		if not with_.is_empty(): say("   the %d frames in which somebody was made: the middle one %.1f ms, the longest %.1f" % [with_.size(), with_[with_.size() / 2], with_[-1]])
		all.sort_custom(func(x: Array, y: Array) -> bool: return x[0] > y[0])
		for q: Array in all.slice(0, 5): say("   %.0f ms (our code %.1f, the mobs %.1f) after %.0f m, made %s" % [q[0], q[1], q[2], q[4], q[3]])
		all.sort_custom(func(x: Array, y: Array) -> bool: return x[2] > y[2])
		for q: Array in all.slice(0, 4):
			var P: Dictionary = q[5]
			var k := P.keys()
			k.sort_custom(func(x: String, y: String) -> bool: return P[x] > P[y])
			say("   the mobs %.1f ms after %.0f m: %s" % [q[2], q[4], ", ".join(k.slice(0, 5).map(func(x: String) -> String: return "%s %.1f" % [x, P[x] / 1000.0]))])
