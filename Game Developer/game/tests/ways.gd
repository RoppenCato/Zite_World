extends Bot
## He walks every road and every trail of world/land/roads.json with his own legs, over the game's own ground and round what stands there, and says where he sticks, swims or falls. A bridge counts only when his feet were on its deck.
## At the end: to which hubs and lairs an unbroken way leads from Hearthglade.   29 km, so in parts at once:
##     for p in 1 2; do FLAGS="--headless" PLACES=2 T=1700 MOST=1680 sh tools/play.sh ways C:/folder/$p part=$p/2 & done; wait; sh tools/play.sh ways C:/folder/sum sum=C:/folder/1,C:/folder/2
##     only=troll,gorrok  these alone      jump=1  he may jump where he sticks      trace=1  every step      back=1  and the way back
##     edge=828,-384  no way, but from that height over its edge, twelve ways out: how far down, what it costs him, where he stops      Owner: Ross

const LOOK := 4.0            ## so far ahead on the way he looks
const SLACK := 9.0           ## ends of ways nearer than this to another way are joined

var R: Dictionary
var ways: Array = []
var came := {}               ## way -> [[metres along, x, z, why], ...]: where it did not go on

func play() -> void:
	Save.began = true
	R = JSON.parse_string(FileAccess.get_file_as_string(Land.folder + "/roads.json"))
	ways = R.roads
	if Main.args.has("sum"):
		for f: String in str(Main.args["sum"]).split(","): came.merge(JSON.parse_string(FileAccess.get_file_as_string(f + "/ways.json")))
		return _tell()
	if not FileAccess.get_file_as_string("res://src/main.gd").contains("Places.start("): Places.start(main)      # till the game sets up what is built, the test does
	Camps.on = false
	Mobs.clear()
	if Main.args.has("edge"):
		await _edge(float(str(Main.args.edge).get_slice(",", 0)), float(str(Main.args.edge).get_slice(",", 1)))
		return
	Combat.lay(Combat.hero, {"id": "walker", "undying": true, "hidden": true})
	var part := str(Main.args.get("part", "1/1")).split("/")
	var only: Array = Array(str(Main.args.only).split(",")) if Main.args.has("only") else []
	var before := 0.0
	var all := 0.0
	for w: Dictionary in ways: all += _long(w)
	for w: Dictionary in ways:
		var mine := int(before / all * int(part[1])) + 1 == int(part[0])
		before += _long(w)
		if not mine or only.size() and not w.id in only: continue
		came[w.id] = await _walk(w)
		if only.size(): say("%s: %d m, from %.1f to %.1f high, %.1f s on foot" % [w.id, roundi(_long(w)), w.pts[0][1], w.pts[-1][1], took])
		if Main.args.has("back"):
			var r := w.duplicate(true)
			r.pts.reverse()
			var l := await _walk(r)
			came[w.id].append_array(l)
			say("%s back: %.1f s" % [w.id, took])
		for s: Array in came[w.id]: say("%s, %d m along, at %.0f, %.0f: %s" % [w.id, s[0], s[1], s[2], s[3]])
	if out:
		var f := FileAccess.open(out + "/ways.json", FileAccess.WRITE)
		f.store_string(JSON.stringify(came))
		f.close()
	if int(part[1]) == 1 and only.is_empty(): _tell()
	else: say("%d ways walked, %d with a stop in them" % [came.size(), came.values().filter(func(q: Array) -> bool: return q.size() > 0).size()])

## He runs from the middle over the edge and lets go when he has nothing under his feet.
func _edge(x: float, z: float) -> void:
	for k in 12:
		var a := k * TAU / 12.0
		await tp(x, z, x + sin(a) * 9.0, z + cos(a) * 9.0)
		await step(4)
		var high := hero().at.y
		var hp := Combat.hero.hp
		main.view.yaw = a
		hold("forward")
		var on := 0.0
		while on < 8.0 and hero().at.y > high - 1.5:
			await step()
			on += F
		let("forward")
		var least := Combat.hero.hp
		var was := INF
		var t := 0.0
		while t < 12.0 and (absf(hero().at.y - was) > 0.02 or t < 0.5):
			was = hero().at.y
			await secs(0.25)
			t += 0.25
			least = minf(least, Combat.hero.hp)
		say("%3d degrees: %.1f m down in %.1f s, he stands at %.0f, %.0f, %.0f of %.0f health%s" % [roundi(rad_to_deg(a)), high - hero().at.y, t, hero().at.x, hero().at.z, least, hp, "" if hero().ground else ", in the air"])
		want(least >= hp and hero().ground and not hero().down, "he comes down whole")

func _long(w: Dictionary) -> float:
	var s := 0.0
	for i in range(1, w.pts.size()): s += Vector2(w.pts[i][0] - w.pts[i - 1][0], w.pts[i][2] - w.pts[i - 1][2]).length()
	return s

## One way from its first point to its last. Where he cannot go on he is set down a little further, so that every fault is found in one go.
var took := 0.0      ## seconds, the last one
func _walk(w: Dictionary) -> Array:
	took = 0.0
	var P := PackedVector2Array()
	var S := PackedFloat32Array()
	for q: Array in w.pts:
		var v := Vector2(q[0], q[2])
		S.append(0.0 if P.is_empty() else S[-1] + v.distance_to(P[-1]))
		P.append(v)
	var bad := []
	var bridges: Array = (R.bridges as Array).filter(func(b: Dictionary) -> bool: return b.way == w.id and b.kind != "ford")
	var crossed := {}
	var s := 0.0
	var best := 0.0
	var since := 0.0
	var tried := 0
	await _down(P[0], P[1])
	hold("forward")
	while s < S[-1] - 1.2:
		var here := Vector2(hero().at.x, hero().at.z)
		s = _along(P, S, here, s)
		var to := _at(P, S, s + LOOK)
		main.view.yaw = atan2(to.x - here.x, to.y - here.y) + ([0.0, 0.0, 0.9, -0.9, 1.4, -1.4][tried] if since > 0.9 else 0.0)
		await step()
		since += F
		took += F
		if Main.args.has("trace") and _n % 10 == 0: print("   %5.1f m  at %.1f, %.1f  y %.1f, the land %.1f%s%s" % [s, here.x, here.y, hero().at.y, World.height(hero().at.x, hero().at.z), "" if hero().ground else "  in the air", "  swims" if hero().swim else ""])
		if s > best + 0.6:
			best = s
			since = 0.0
			tried = 0
		for b: Dictionary in bridges:
			if absf(here.x - b.x) + absf(here.y - b.z) < 3.0 and hero().ground and hero().deck > float(b.face) + 0.35: crossed[b.id] = true
		var why := ""
		if hero().swim: why = "he swims, the water is %.1f m deep" % (World.water(here.x, here.y) - World.height(here.x, here.y))
		elif here.distance_to(_at(P, S, s)) > 14.0: why = "he was led %.0f m off the way" % here.distance_to(_at(P, S, s))
		elif since > 1.9:      # as one does: a step to the side, the other side. No jump: a road asks for none, and Main.args.jump shows what one can climb by it
			since = 0.9
			tried += 1
			if tried == 1 and Main.args.has("jump"): act("jump")
			if tried > 5: why = _why(here, to)
		if why == "": continue
		var b_ := bridges.filter(func(b: Dictionary) -> bool: return here.distance_to(Vector2(b.x, b.z)) < float(b.half) + 16.0)
		if b_.size(): why = "no bridge to walk on (%s, %s): %s" % [b_[0].id, b_[0].kind, why]
		bad.append([roundi(s), here.x, here.y, why])
		s = minf(S[-1], s + (12.0 if b_.is_empty() else 2.0 * float(b_[0].half) + 14.0))
		best = s
		since = 0.0
		tried = 0
		await _down(_at(P, S, s), _at(P, S, s + 2.0))
		hold("forward")
		if bad.size() > 14: break
	let("forward")
	await step(3)
	for b: Dictionary in bridges:
		if not crossed.has(b.id) and not bad.any(func(q: Array) -> bool: return b.id in str(q[3])): bad.append([0, b.x, b.z, "no bridge to walk on (%s, %s): he went under it or round it" % [b.id, b.kind]])
	return bad

func _down(at: Vector2, to: Vector2) -> void:
	let("forward")
	await tp(at.x, at.y, to.x + 0.001, to.y)
	await step(4)

## How far along the way he is now: the nearest point not far from where he was.
func _along(P: PackedVector2Array, S: PackedFloat32Array, at: Vector2, s: float) -> float:
	var b := s
	var least := INF
	for i in range(1, P.size()):
		if S[i] < s - 6.0 or S[i - 1] > s + 9.0: continue
		var c := Geometry2D.get_closest_point_to_segment(at, P[i - 1], P[i])
		var d := c.distance_to(at)
		if d < least:
			least = d
			b = S[i - 1] + c.distance_to(P[i - 1])
	return b

func _at(P: PackedVector2Array, S: PackedFloat32Array, s: float) -> Vector2:
	for i in range(1, P.size()): if S[i] >= s: return P[i - 1].lerp(P[i], (s - S[i - 1]) / maxf(0.01, S[i] - S[i - 1]))
	return P[-1]

func _why(at: Vector2, to: Vector2) -> String:
	var d := (to - at).normalized()
	var up := World.height(at.x + d.x * 0.8, at.y + d.y * 0.8) - World.height(at.x, at.y)
	if up > 0.7: return "too steep, %d degrees" % roundi(rad_to_deg(atan(up / 0.8)))
	for m: float in [0.6, 1.2, 1.8]:
		var p := Vector3(at.x + d.x * m, hero().at.y, at.y + d.y * m)
		if World.push(p, 0.35).distance_to(p) > 0.05: return "something stands in the way%s" % _what(p)
	return "he does not get on, nobody knows why"

## The name of what stands there, when it has one.
func _what(p: Vector3) -> String:
	var n := ""
	var least := 3.0
	if Plants.it:
		for k: Plants.Kind in Plants.kinds:
			if k.solid <= 0.0: continue
			var key := "%d_%d" % [int((p.x - Land.x0) / Plants.B), int((p.z - Land.x0) / Plants.B)]
			if not k.first.has(key): continue
			var o: PackedFloat32Array = k.first[key]
			for i in range(0, o.size(), 16):
				var d := Vector2(o[i + 3] - p.x, o[i + 11] - p.z).length() - k.solid * o[i + 5]
				if d < least:
					least = d
					n = " (%s)" % k.id
	return n

## What is joined to Hearthglade by ways without a stop.
func _tell() -> void:
	var seen := {}
	var hubs := Zones.hubs()
	var at: Dictionary = hubs.filter(func(h: Dictionary) -> bool: return h.id == "hearthglade")[0]
	var good := ways.filter(func(w: Dictionary) -> bool: return came.has(w.id) and came[w.id].is_empty())
	var todo := good.filter(func(w: Dictionary) -> bool: return _off(w, at.x, at.z) < 20.0)
	for w: Dictionary in todo: seen[w.id] = true
	while todo.size():
		var w: Dictionary = todo.pop_back()
		for o: Dictionary in good:
			if not seen.has(o.id) and _meet(w, o):
				seen[o.id] = true
				todo.append(o)
	var hub_no := []
	var lair_no := []
	var got := [0, 0]
	for h: Dictionary in hubs:
		if good.any(func(w: Dictionary) -> bool: return seen.has(w.id) and _off(w, h.x, h.z) < (218.0 if h.id == "aurenhal" else 20.0)): got[0] += 1
		else: hub_no.append(h.id)
	for a: Dictionary in Zones.areas().filter(func(q: Dictionary) -> bool: return q.has("boss")):
		if good.any(func(w: Dictionary) -> bool: return seen.has(w.id) and _off(w, a.x, a.z) < 12.0): got[1] += 1
		else: lair_no.append(a.id)
	var halt := 0
	for id: String in came:
		if came[id].size(): halt += 1
	say("%d ways walked, %d without a stop" % [came.size(), came.size() - halt])
	want(hub_no.is_empty(), "from Hearthglade he comes to %d of %d hubs%s" % [got[0], hubs.size(), "" if hub_no.is_empty() else ", not to " + ", ".join(hub_no)])
	want(lair_no.is_empty(), "and to %d of %d lairs%s" % [got[1], got[1] + lair_no.size(), "" if lair_no.is_empty() else ", not to " + ", ".join(lair_no)])

func _off(w: Dictionary, x: float, z: float) -> float:
	var least := INF
	for q: Array in w.pts: least = minf(least, Vector2(q[0] - x, q[2] - z).length())
	return least

func _meet(a: Dictionary, b: Dictionary) -> bool:
	for q: Array in [a.pts[0], a.pts[-1]]: if _off(b, q[0], q[2]) < SLACK: return true
	for q: Array in [b.pts[0], b.pts[-1]]: if _off(a, q[0], q[2]) < SLACK: return true
	return false
