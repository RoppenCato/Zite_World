extends Bot
## Who falls into the water of a town: how long does he swim to a way out? A net of half a metre from the waystone on, by what his feet can do (Hero, Solid): from every bit of water less than NEAR from where
## one can stand, the seconds to the nearest place where he comes out AND from which he gets back to the waystone without swimming. Then twenty of them for truth, by the keys: the worst and some by lot.
##     FLAGS=--headless T=900 MOST=880 sh tools/play.sh swim C:/folder [hub=gullsrest,stiltmere] [all=1: every way out] [only=1: the net alone] [pics=1: seen from the water]        a fault: more than MOST_ seconds      Owner: Chuck

const S := 0.5
const NEAR := 24.0           ## so far from where one can stand the water still belongs to the town
const MOST_ := 15.0          ## nobody swims longer (Roland, GD)
const N8 := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)]

var at: Array[Vector3] = []
var swims := PackedByteArray()
var into: Array[PackedInt32Array] = []      ## who comes to it in one step
var long := PackedFloat32Array()            ## seconds to a way out
var next := PackedInt32Array()              ## and the next place on the way there

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.clear()
	await secs(0.5)
	for h: Dictionary in Zones.hubs():
		if Main.args.has("hub") and not h.id in str(Main.args.hub).split(","): continue
		var t: Dictionary = h.duplicate()      # as wide as it is laid out, not as Zones has it: Stiltmere's deep water lies at its rim
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://world/places/%s.json" % h.id))
		if d is Dictionary: t.merge({"x": float(d.x), "z": float(d.z), "r": float(d.r)}, true)
		await tp(t.x, t.z + 9.0)
		await secs(2.5)
		await _town(t)

## One step of S from p to x, z: [where he is then, does he swim], or [] if something stops him.
func _to(p: Vector3, wet: bool, x: float, z: float) -> Array:
	var y := p.y
	var g0 := World.height(p.x, p.z)
	for t: float in [0.34, 0.67, 1.0]:
		var m := Vector3(lerpf(p.x, x, t), y, lerpf(p.z, z, t))
		if World.push(m, 0.34).distance_to(m) > 0.12: return []
		var g := World.height(m.x, m.z)
		if g > y - 0.02 and g - g0 > 0.03 and World.normal(m.x, m.z).y < 0.64: return []      # too steep a bank (1.2), whichever way he goes at it
		var fl := maxf(g, World.floor_at(m.x, m.z, y))
		var lv := World.water(m.x, m.z)
		if lv - g > (0.90 if wet else 1.22) and not (fl > g + 0.02 and fl > lv - 1.1):
			if y > lv - 1.18 + 0.6: continue      # still in the air over it: he falls at the end of the step
			y = lv - 1.18
			wet = true
		else:
			if y - fl > 0.55 and t < 1.0: continue
			y = fl
			wet = false
	var g1 := World.height(x, z)
	var lv1 := World.water(x, z)
	var fl1 := maxf(g1, World.floor_at(x, z, y))
	wet = lv1 - g1 > 0.90 and not (fl1 > g1 + 0.02 and fl1 > lv1 - 1.1)
	var w := Vector3(x, lv1 - 1.18 if wet else fl1, z)
	return [] if World.push(w, 0.34).distance_to(w) > 0.12 else [w, wet]

func _town(h: Dictionary) -> void:
	var t0 := Time.get_ticks_msec()
	var R := float(h.r) + 30.0
	var n := int(R * 2.0 / S) + 1
	var X := float(h.x) - R
	var Z := float(h.z) - R
	var a := Stones.stand(h.id).at as Vector3
	var i0 := Vector2i(roundi((a.x - X) / S), roundi((a.z - Z) / S))
	at = []
	swims = PackedByteArray()
	into = []
	var out: Array[PackedInt32Array] = []
	var cells := {}      # a cell: its places, one for each floor
	var add := func(c: Vector2i, p: Vector3, wet: bool) -> int:
		var k := c.y * n + c.x
		for u: int in cells.get(k, PackedInt32Array()): if absf(at[u].y - p.y) < 0.3 and swims[u] == int(wet): return u
		var l: PackedInt32Array = cells.get(k, PackedInt32Array())
		l.append(at.size())
		cells[k] = l
		at.append(p)
		swims.append(int(wet))
		into.append(PackedInt32Array())
		out.append(PackedInt32Array())
		return at.size() - 1
	add.call(i0, Vector3(X + i0.x * S, World.floor_at(X + i0.x * S, Z + i0.y * S, a.y + 0.3), Z + i0.y * S), false)
	var i := 0
	while i < at.size():
		var p := at[i]
		var c := Vector2i(roundi((p.x - X) / S), roundi((p.z - Z) / S))
		for q: Vector2i in N8:
			var v := c + q
			if v.x < 0 or v.y < 0 or v.x >= n or v.y >= n: continue
			var w := _to(p, swims[i] == 1, X + v.x * S, Z + v.y * S)
			if w.is_empty(): continue
			var u: int = add.call(v, w[0], w[1])
			into[u].append(i)
			out[i].append(u)
		i += 1
	# dry again: from where he comes back to the stone on foot
	next = PackedInt32Array()
	next.resize(at.size())
	next.fill(-1)
	var dry := PackedByteArray()
	dry.resize(at.size())
	dry[0] = 1
	var l := PackedInt32Array([0])
	var j := 0
	while j < l.size():
		for u in into[l[j]]: if not dry[u] and not swims[u]:
			dry[u] = 1
			next[u] = l[j]
			l.append(u)
		j += 1
	# the water near where one can stand
	var far := {}
	var ring: Array[Vector2i] = []
	for u in l:
		var c := Vector2i(roundi((at[u].x - X) / S), roundi((at[u].z - Z) / S))
		if not far.has(c):
			far[c] = 0.0
			ring.append(c)
	j = 0
	while j < ring.size():
		var c := ring[j]
		j += 1
		if far[c] >= NEAR: continue
		for q: Vector2i in N8:
			if far.has(c + q): continue
			far[c + q] = far[c] + S * q.length()
			ring.append(c + q)
	# seconds to a way out, from the ways out on, against the arrows
	long = PackedFloat32Array()
	long.resize(at.size())
	long.fill(INF)
	var steps: Array[PackedInt32Array] = [PackedInt32Array()]      # by tenths of a second
	var ways := []
	for u in at.size(): if swims[u]: for v in out[u]: if dry[v] and long[u] == INF:
		long[u] = 0.1
		next[u] = v
		steps[0].append(u)
		if ways.all(func(e: Vector3) -> bool: return e.distance_to(at[u]) > 4.0): ways.append(at[u])
	j = 0
	while j < steps.size():
		var k := 0
		while k < steps[j].size():
			var u := steps[j][k]
			k += 1
			if int(long[u] * 10.0) < j: continue
			for v in into[u]:
				if dry[v]: continue
				var t := long[u] + at[u].distance_to(at[v]) / (3.2 if swims[v] else 5.4)
				if t >= long[v] - 0.001: continue
				long[v] = t
				next[v] = u
				var b := int(t * 10.0)
				while steps.size() <= b: steps.append(PackedInt32Array())
				steps[b].append(v)
		j += 1
	var mine: Array[int] = []
	var lost := 0
	var late := 0
	var worst := -1
	for u in at.size():
		if not swims[u]: continue
		var c := Vector2i(roundi((at[u].x - X) / S), roundi((at[u].z - Z) / S))
		if not far.has(c) or Vector2(at[u].x - h.x, at[u].z - h.z).length() > float(h.r) + 18.0: continue
		mine.append(u)
		if long[u] == INF: lost += 1
		if long[u] > MOST_: late += 1
		if worst < 0 or long[u] > long[worst]: worst = u
	if mine.is_empty():
		say("%s: no water; %d places, %d ms" % [h.id, at.size(), Time.get_ticks_msec() - t0])
		return
	say("%s: %d m2 of water, %d ways out, the longest swim %.0f s from %.1f, %.1f; %d m2 over %.0f s, %d m2 without any; %d places, %d ms" % [h.id, mine.size() * S * S, ways.size(), long[worst], at[worst].x, at[worst].z, late * S * S, MOST_, lost * S * S, at.size(), Time.get_ticks_msec() - t0])
	if Main.args.has("all"):
		for e: Vector3 in ways: say("   out at %.1f, %.1f" % [e.x, e.z])
		var seen: Array[Vector3] = []
		mine.sort_custom(func(q: int, w: int) -> bool: return long[q] > long[w])
		for u in mine:
			if long[u] <= MOST_ or seen.size() > 11: break
			if seen.all(func(e: Vector3) -> bool: return e.distance_to(at[u]) > 14.0):
				seen.append(at[u])
				say("   late: %.1f, %.1f: %.0f s" % [at[u].x, at[u].z, long[u]])
	if Main.args.has("count"):
		var deep := 0
		var held := 0
		var near_ := 0
		for x_ in range(int(h.x - h.r - 18), int(h.x + h.r + 18)): for z_ in range(int(h.z - h.r - 18), int(h.z + h.r + 18)):
			if World.water(x_, z_) - World.height(x_, z_) > 0.9 and Vector2(x_ - h.x, z_ - h.z).length() < h.r + 18.0:
				deep += 1
				var c := Vector2i(roundi((x_ - X) / S), roundi((z_ - Z) / S))
				if far.has(c): near_ += 1
				if cells.has(c.y * n + c.x) and Array(cells[c.y * n + c.x]).any(func(u: int) -> bool: return swims[u] == 1): held += 1
		say("   by the land %d m2 are deep, %d of them near, %d of them in the net as water" % [deep, near_, held])
	want(late == 0, "%s: nobody swims more than %.0f s to a way out" % [h.id, MOST_])
	if not Main.args.has("only"): await _swim(h, mine)

## Twenty for truth: the worst ones, not two at one place, then by lot.
func _swim(h: Dictionary, mine: Array[int]) -> void:
	var some: Array[int] = []
	if Main.args.has("from"):      # from=907,-835: from there alone
		var x := float(str(Main.args.from).get_slice(",", 0))
		var z := float(str(Main.args.from).get_slice(",", 1))
		mine = mine.duplicate()
		mine.sort_custom(func(q: int, w: int) -> bool: return Vector2(at[q].x - x, at[q].z - z).length() < Vector2(at[w].x - x, at[w].z - z).length())
		mine = mine.slice(0, 1)
	var by := mine.duplicate()
	by.sort_custom(func(q: int, w: int) -> bool: return long[q] > long[w])
	for u: int in by: if some.size() < 8 and long[u] < INF and some.all(func(v: int) -> bool: return at[v].distance_to(at[u]) > 9.0): some.append(u)
	var dice := RandomNumberGenerator.new()
	dice.seed = 11
	for i in 400:
		var u := mine[dice.randi() % mine.size()]
		if some.size() < 20 and long[u] < INF and some.all(func(v: int) -> bool: return at[v].distance_to(at[u]) > 3.0): some.append(u)
	var good := 0
	var most := 0.0
	for u in some:
		hero().place(at[u], 0.0)
		await step(6)
		var t := 0.0
		var v := u
		var from := hero().at
		hold("forward")
		var on := 0.0
		while t < long[u] + 12.0:
			while next[v] >= 0 and Vector2(at[v].x - hero().at.x, at[v].z - hero().at.z).length() < 0.4: v = next[v]      # nearer than a step's width: at 0.9 he aimed through the flank of a stair
			look_at_(at[v].x, at[v].z)
			await step()
			t += F
			if Main.args.has("trace") and fmod(t, 0.5) < F and t > long[u] - 1.0 and t < long[u] + 5.0: say("      %.1f s: he %.2f, %.2f, %.2f swims %s ground %s, to %.1f, %.1f (%.2f) dry %s; floor %.2f, land %.2f, water %.2f, pushed %s" % [t, hero().at.x, hero().at.y, hero().at.z, hero().swim, hero().ground, at[v].x, at[v].z, at[v].y, next[v] < 0, World.floor_at(at[v].x, at[v].z, hero().at.y), World.height(hero().at.x, hero().at.z), World.water(hero().at.x, hero().at.z), World.push(at[v], 0.32) - at[v]])
			on = 0.0 if hero().swim else on + F
			if on > 1.0: break      # he goes on up, towards the stone: who only touched the edge falls back
		let("forward")
		if on > 1.0:
			good += 1
			most = maxf(most, t - on)
			if t - on > MOST_ + 1.5: say("!! %s: from %.1f, %.1f he swims %.1f s (%.1f by the net)" % [h.id, from.x, from.z, t - on, long[u]])
		else: say("!! %s: from %.1f, %.1f he does not come out: after %.0f s he is at %.1f, %.1f (%.1f high)" % [h.id, from.x, from.z, t, hero().at.x, hero().at.z, hero().at.y])
	say("%s: %d of %d come out by their own strokes, the slowest after %.1f s" % [h.id, good, some.size(), most])
