extends Bot
## things=1: does a way on foot lead to everything a quest asks him to gather, to every chest and herb? From each of them outwards till one is 30 m off; also how far about it is for one who sees it before him. Under a minute.
## Where can one fall in and not get out again? A net of half a metre over every hub (and lair): from its waystone he goes everywhere his feet carry him, and falls wherever he can; then from every such place back. What has no way back is a trap. And which of the people nobody gets to.
##     FLAGS=--headless T=900 MOST=880 sh tools/play.sh traps C:/folder [hub=aurenhal,millbrook or hub=lairs]        a line for each true trap: where he falls, how deep; all=1 says every place the net found; tries=30: so many of a town's suspects, the largest first, are run at by his own feet      Owner: Ross

const S := 0.5
const UP := 0.72             ## so much higher he comes with a step of half a metre: a slope of 1.35, or a ledge he steps on
const LEAP := 1.0            ## and so much with a leap
const N8 := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)]

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.clear()
	await secs(0.5)
	if Main.args.has("things"): return _things()
	var what := str(Main.args.get("hub", ""))
	for h: Dictionary in Zones.hubs() + Zones.areas():
		if what == "lairs" and h.get("boss", "") == "" or what == "" and h.has("mobs") or not what in ["", "lairs"] and not h.id in what.split(","): continue
		await _look(h)
		await step()

const OUT := 30.0
func _things() -> void:
	var L := []
	for id: String in Quests.table():
		var T: Array = Quests.row(id).tasks
		for i in T.size():
			if T[i].kind != "gather" or not T[i].has("at"): continue
			var j := 0
			for v: Vector3 in Finds.places(id + str(i), Quests.place(T[i].at), int(T[i].n) * 2 + 2):
				j += 1
				L.append(["%s, %s %d of %d" % [id, T[i].of, j, int(T[i].n) * 2 + 2], v])
	for q: Dictionary in Finds.spots(): if q.kind in ["chest", "herb"]:
		var v := Finds._aside(q)
		if v == Vector2.INF: say("!! %s stands nowhere" % q.id)
		else: L.append([q.id, Vector3(v.x, 0, v.y)])
	var bad := 0
	for q: Array in L:
		var o := _comes(q[1])
		if o.out: continue
		bad += 1
		say("!! %s at %.1f, %.1f: nobody comes there on foot; shut in with %d places, up to %.0f m off" % [q[0], q[1].x, q[1].z, o.n, o.far])
	say("%d things, %d of them out of reach" % [L.size(), bad])

## Backwards from a thing: from where could he have stepped here? The farthest first, so in the open it is out at once. He takes it from 2 m off (Finds.near).
func _comes(v: Vector3) -> Dictionary:
	var open_ := []
	var seen := {}
	for i in range(-3, 4): for j in range(-3, 4):
		var x := v.x + i * S
		var z := v.z + j * S
		if Vector2(i, j).length() * S > 1.8: continue
		var w := Vector3(x, maxf(World.floor_at(x, z, World.height(v.x, v.z) + 1.0), World.water(x, z) - 1.1), z)
		if World.push(w, 0.4).distance_to(w) > 0.25: continue
		seen[Vector3i(i, j, roundi(w.y / 0.6))] = true
		open_.append([0.0, Vector2i(i, j), w])
	var far := 0.0
	var n := 0
	while open_.size() and n < 40000:
		var k := open_.size() - 1
		for i in range(maxi(0, k - 60), k): if open_[i][0] > open_[k][0]: k = i
		var q: Array = open_.pop_at(k)
		n += 1
		far = maxf(far, q[0])
		if q[0] > OUT: return {"out": true, "n": n, "far": far}
		var p: Vector3 = q[2]
		for d: Vector2i in N8:
			var c: Vector2i = q[1] + d
			var x := v.x + c.x * S
			var z := v.z + c.y * S
			for up: float in [0.7, 3.5]:
				var y := maxf(World.floor_at(x, z, p.y + up), World.water(x, z) - 1.1)
				var key := Vector3i(c.x, c.y, roundi(y / 0.6))
				if seen.has(key) or p.y - y > (UP if d.x == 0 or d.y == 0 else UP * 1.41): continue
				var w := Vector3(x, y, z)
				if World.push(w, 0.4).distance_to(w) > 0.25 or _barred(w, p): continue
				seen[key] = true
				open_.append([Vector2(x - v.x, z - v.z).length(), c, w])
	return {"out": false, "n": n, "far": far}

## A rail or a wall between two places of the net: he walks at the height he comes from, and only then falls.
func _barred(p: Vector3, w: Vector3) -> bool:
	for t: float in [0.34, 0.67, 1.0]:
		var m := p.lerp(w, t)
		m.y = maxf(p.y, w.y)
		if World.push(m, 0.4).distance_to(m) > 0.3: return true
	return false

## By his own feet: stands at the door of each trap and runs at it. Does he fall in?
func _falls(h: Dictionary, t: Array, at: Array[Vector3], back: PackedByteArray) -> void:
	for d: Array in t[4]:
		var p := d[0] as Vector3
		var w := d[1] as Vector3
		var o := w + (w - p) * Vector3(6, 0, 6)
		hero().place(p, atan2(w.x - p.x, w.z - p.z))
		await step(4)
		var y0 := hero().at.y
		look_at_(o.x, o.z)
		hold("forward")
		await secs(1.2)
		let("forward")
		await secs(0.8)
		if hero().at.y > y0 - 1.0: continue
		var near := 0
		for u in at.size(): if at[u].distance_squared_to(hero().at) < at[near].distance_squared_to(hero().at): near = u
		if back[near]: continue
		var o_ := hero().at
		for i in 8:      # he tries to leap out, to every side
			main.view.yaw = i * TAU / 8.0
			hold("forward")
			act("jump")
			await secs(1.0)
			let("forward")
			if hero().at.distance_to(o_) > 3.5 or hero().at.y > o_.y + 1.1: break
		if hero().at.distance_to(o_) <= 3.5 and hero().at.y <= o_.y + 1.1: say("!! %s: from %.1f, %.1f (%.1f) he falls to %.1f, %.1f (%.1f), and there is no way back" % [h.id, p.x, p.z, y0, o_.x, o_.z, o_.y])

func _look(h: Dictionary) -> void:
	var t0 := Time.get_ticks_msec()
	var R := float(h.r) + 12.0
	var n := int(R * 2.0 / S) + 1
	var X := float(h.x) - R
	var Z := float(h.z) - R
	var a := Stones.stand(h.id).at as Vector3 if not h.has("mobs") else Vector3(h.x, World.height(h.x, h.z), h.z)
	var s := Vector2i(roundi((a.x - X) / S), roundi((a.z - Z) / S))
	# floors of one place: he may come to it at more than one height (under a bridge, on a deck); a node is place and floor
	var Y: Array[PackedFloat32Array] = []
	Y.resize(n * n)
	var id := {}
	var at: Array[Vector3] = []
	var to: Array[PackedInt32Array] = []
	var first := Vector3(X + s.x * S, World.floor_at(X + s.x * S, Z + s.y * S, a.y + 0.7), Z + s.y * S)
	var open_: Array[Vector2i] = [Vector2i(s.y * n + s.x, 0)]
	Y[s.y * n + s.x] = PackedFloat32Array([first.y])
	at.append(first)
	to.append(PackedInt32Array())
	id[Vector2i(s.y * n + s.x, 0)] = 0
	var i := 0
	while i < open_.size():
		var u := open_[i]
		var p := at[i]
		var c := Vector2i(u.x % n, u.x / n)
		for q: Vector2i in N8:
			var v := c + q
			if v.x < 0 or v.y < 0 or v.x >= n or v.y >= n: continue
			var x := X + v.x * S
			var z := Z + v.y * S
			for up: float in [0.7, LEAP + 0.05]:
				var y := World.floor_at(x, z, p.y + up)
				y = maxf(y, World.water(x, z) - 1.1)      # he swims
				if y - p.y > (UP if up == 0.7 else LEAP) * (1.0 if q.x == 0 or q.y == 0 else 1.41 if up == 0.7 else 1.0): continue
				var w := Vector3(x, y, z)
				if World.push(w, 0.4).distance_to(w) > 0.25: continue
				if _barred(p, w): continue
				if up != 0.7 and World.normal(p.x, p.z).y < 0.61 and p.y < World.height(p.x, p.z) + 0.05: continue      # from a slope on which he slides he does not leap
				var k := v.y * n + v.x
				var f := -1
				for j in Y[k].size(): if absf(Y[k][j] - y) < 0.3: f = j
				if f < 0:
					f = Y[k].size()
					Y[k].append(y)
					id[Vector2i(k, f)] = at.size()
					open_.append(Vector2i(k, f))
					at.append(w)
					to.append(PackedInt32Array())
				to[i].append(id[Vector2i(k, f)])
				break
		i += 1
	# whom he cannot get to on foot
	for f: Person in Folk.people.values():
		if f.row.hub != h.id or f is Passer: continue      # who goes about has no place of his own
		var w := f._ground(f.home)
		var near := INF
		for u: Vector3 in at: near = minf(near, u.distance_to(w))
		if near > 1.8: say("   %s: nobody gets nearer than %.1f m to %s at %.1f, %.1f (%.1f high)" % [h.id, near, f.row.name, w.x, w.z, w.y])
		var in_ := World.push(w, 0.3).distance_to(w)
		if in_ > 0.35: say("   %s: %s stands %.1f m in something at %.1f, %.1f" % [h.id, f.row.name, in_, w.x, w.z])
	# back: against the arrows
	var into: Array[PackedInt32Array] = []
	into.resize(at.size())
	for u in at.size(): for v in to[u]: into[v].append(u)
	var back := PackedByteArray()
	back.resize(at.size())
	back[0] = 1
	var l := PackedInt32Array([0])
	for q: Vector2i in id: if q.x % n in [0, n - 1] or q.x / n in [0, n - 1]:      # where the net ends he goes on
		back[id[q]] = 1
		l.append(id[q])
	var j := 0
	while j < l.size():
		for u in into[l[j]]: if not back[u]:
			back[u] = 1
			l.append(u)
		j += 1
	var lost := {}
	for u in at.size(): if not back[u]: lost[u] = true
	var traps := []
	while lost:
		var g := PackedInt32Array([lost.keys()[0]])
		lost.erase(g[0])
		var k := 0
		var mid := Vector3.ZERO
		var door := []
		var steps := []
		while k < g.size():
			mid += at[g[k]]
			for u in into[g[k]]: if back[u] and door.size() < 3 and door.all(func(q: Vector3) -> bool: return q.distance_to(at[u]) > 4.0): door.append(at[u]); steps.append([at[u], at[g[k]]])
			for v in to[g[k]] + into[g[k]]: if lost.has(v):
				lost.erase(v)
				g.append(v)
			k += 1
		traps.append([g.size() * S * S, at[g[g.size() / 2]], mid / g.size(), door, steps])
	traps.sort_custom(func(q: Array, w: Array) -> bool: return q[0] > w[0])
	say("%s: %d places, %d of them (%.0f m2) in %d traps; %d ms" % [h.id, at.size(), at.size() - l.size(), (at.size() - l.size()) * S * S, traps.size(), Time.get_ticks_msec() - t0])
	for t: Array in traps.slice(0, 14): if t[0] >= 0.5 and Main.args.has("all"): say("   %.1f m2 at %.1f, %.1f (%.1f high); its middle %.0f, %.0f; one gets in from %s" % [t[0], t[1].x, t[1].z, t[1].y, t[2].x, t[2].z, ", ".join(t[3].map(func(q: Vector3) -> String: return "%.1f, %.1f (%.1f)" % [q.x, q.z, q.y]))])
	# the net is thinner than he is: only where he falls in by his own feet is it a trap
	var most := int(Main.args.get("tries", "30"))
	var real_ := traps.filter(func(t: Array) -> bool: return t[0] >= 0.5)
	for t: Array in real_.slice(0, most): await _falls(h, t, at, back)
	if real_: say("   %s: %d of %d such places tried by his own feet%s" % [h.id, mini(most, real_.size()), real_.size(), "" if real_.size() <= most else " (tries=%d for all)" % real_.size()])
