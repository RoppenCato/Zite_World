extends Bot
## What lies on a body can be taken from the frame it falls (Robin: "It should be able to loot instantly"): every kind, fallen in every way, right-clicked where its body shows and taken with E beside it, in the same moment and later.
## FLAGS=--headless LIGHT=1 sh tools/play.sh loot_now C:/folder [who=green_slime,m_x] [of=1/3] [way=blow,air] [part=bodies,living,full,rises] [all=1: say every miss] [part=full pics=1]      living: a living one under the same pointer; full: his bags are; rises: the drowned dead      Owner: Curt.
## Ways: blow; special (in the middle of each of its specials); shoved; air (off its feet); burn; far (shot from 20 m, he runs up); water; slope.

const WHEN := [1, 5, 12, 24, 50]      ## frames after it fell: at once, falling, lying
var tries := {}
var takes := {}
var why := {}
var E_ := {}
var E_ok := {}
var unseen := {}
var spot := Vector3.ZERO

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.lawless = true
	var parts: Array = str(Main.args.get("part", "bodies,living,full,rises")).split(",")
	spot = World.spot("start")
	await tp(spot.x, spot.z)
	warrior(60)
	_steep()
	say("a slope at %.0f, %.0f" % [steep.x, steep.z])
	if "bodies" in parts: await bodies()
	for q: String in ["living", "full", "rises"]: if q in parts: await call(q)

func kinds() -> Array:
	if Main.args.has("who"): return str(Main.args.who).split(",")
	var l: Array = Data.table("minds").keys().filter(func(k: String) -> bool: return not k.begins_with("_") and not Mobs.kind(k).post)
	if not Main.args.has("of"): return l
	var q := str(Main.args.of).split("/")      # of=1/3: the first third of them
	return range(l.size()).filter(func(i: int) -> bool: return i % int(q[1]) == int(q[0]) - 1).map(func(i: int) -> String: return l[i])

func bodies() -> void:
	var ways: Array = str(Main.args.get("way", "blow,special,shoved,air,burn,far,water,slope")).split(",")
	for id: String in kinds():
		for w: String in ways: await one(id, w)
	for w: String in ways:
		say("%-8s clicks %d of %d took it, E %d of %d" % [w, takes.get(w, 0), tries.get(w, 0), E_ok.get(w, 0), E_.get(w, 0)])
		want(int(tries.get(w, 0)) > 0 and int(takes.get(w, 0)) == int(tries.get(w, 0)), "%s: every click on a body takes what lies on it" % w)
		want(int(E_ok.get(w, 0)) == int(E_.get(w, 0)), "%s: E beside it takes it" % w)
	say("why not: %s; not to be seen: %s" % [why, unseen])

func one(id: String, w: String) -> void:
	var h := Combat.hero
	var specials: Array = Mobs.kind(id).specials.map(func(s: Dictionary) -> String: return s.id) if w == "special" else [""]
	if w in ["shoved", "air"] and (Mobs.kind(id).firm or Mobs.is_boss(id)): return
	for sp: String in specials:
		Mobs.clear()
		Drops.clear()
		var K := Mobs.kind(id)
		if w == "water":
			if Mobs.is_boss(id): return
			var q := wet(K)
			await tp(q[0].x, q[0].z, q[1].x, q[1].z)
		elif w == "slope": await tp(steep.x, steep.z, steep.x + World.normal(steep.x, steep.z).x, steep.z + World.normal(steep.x, steep.z).z)
		else: await tp(spot.x, spot.z, spot.x, spot.z + 5.0)
		h.hp = h.hp_max
		h.auras.clear()
		Combat.lay(h, {"id": "straw", "undying": true, "hidden": true})
		var away := 20.0 if w == "far" else float(K.r) + 2.0
		var m := Mobs.spawn(id, Trial.before(away), Trial.level_of(id)) as Mob if not Mobs.is_boss(id) else Trial.boss(id, away) as Mob
		if m == null: return
		m.yaw = m.yaw_to(h.at)
		await secs(0.6)
		if m is Boss: await until(func() -> bool: return m.st == "fight" or m.st == "calm", 6.0)
		look_at_(m.at.x, m.at.z)
		match w:
			"special":
				Minds.roused(m, h)
				if not await until(func() -> bool:
					h.hp = h.hp_max
					return m.move != null and m.move.o.id == sp and m.move.t > float(m.move.o.get("told", 0.6)) * 0.5 + 0.5 * float(hash(id) % 3), 25.0): continue
			"shoved":
				Combat.throw(m, h.at, 5.0)
				await step(3)
			"air":
				Combat.throw(m, h.at, 2.0, 7.0)
				await step(8)
			"burn":
				m.hp = 2.0
				Combat.lay(m, {"id": "burn", "of": 5.0, "tick": 0.2, "dot": 40.0, "bad": true, "src": h, "school": "fire"})
				await until(func() -> bool: return m.dead or m.st == "down", 3.0)
		m.lives = 0
		if not m.dead: Combat.fell(m, h, {"id": "swing"})
		Mobs.peace = true
		await look(m, w)
		Mobs.peace = false

## Every few frames after it fell: clicks on five places of its body that are to be seen, and E.
func look(m: Mob, w: String) -> void:
	var t := 0
	Drops.clear()      # what sprang out of it is another matter
	for k: int in WHEN:
		while t < k:
			await step()
			t += 1
		if w == "far" and k == WHEN[2]: await go(m.at.x, m.at.z, m.r + 2.0, 8.0)
		if m.fig == null: return
		look_at_(m.at.x, m.at.z)
		await step()
		t += 1
		var near := Combat.hero.at.distance_to(m.at) - m.r < 8.5
		for i in 5:
			if not near: break
			var p := body(m)[i]      # anew each time: it falls
			var at := View.cam.unproject_position(p)
			if View.cam.is_position_behind(p) or not Rect2(Vector2(8, 8), get_viewport().get_visible_rect().size - Vector2(16, 16)).has_point(at):
				unseen[w + " beside the picture"] = int(unseen.get(w + " beside the picture", 0)) + 1
				continue
			if World.clear(View.cam.global_position, p) < 0.95:
				unseen[w + " behind something"] = int(unseen.get(w + " behind something", 0)) + 1
				if Main.args.has("all"): say("  %s hidden: eye %s, him %s, it %s, clear %.2f" % [m.id, View.cam.global_position, Combat.hero.at, p, World.clear(View.cam.global_position, p)])
				continue
			mouse(get_viewport().get_final_transform() * at / Ui.unit)
			if get_viewport().gui_get_hovered_control():      # his bar lies over it: there he uses E
				unseen[w + " under a board"] = int(unseen.get(w + " under a board", 0)) + 1
				continue
			gives(m)
			tries[w] = int(tries.get(w, 0)) + 1
			click(get_viewport().get_final_transform() * at / Ui.unit, MOUSE_BUTTON_RIGHT)      # the camera counts in the glass inside, a pointer in the window
			await step()
			if m.has_gift(): miss(m, w, k, at, p)
			else: takes[w] = int(takes.get(w, 0)) + 1
		if not near: continue
		if Combat.hero.at.distance_to(m.at) - m.r > 4.3: continue
		gives(m)
		E_[w] = int(E_.get(w, 0)) + 1
		act("use")
		await step()
		if not m.has_gift(): E_ok[w] = int(E_ok.get(w, 0)) + 1
		else:
			note("%s: E, %d frames after" % [w, k], m)
			if Main.args.has("all"): say("   %s %s, %d frames: E did not (%.1f m from its edge, %s %s, gone %.2f, near folk %s, pieces %d)" % [m.id, w, k, Combat.hero.at.distance_to(m.at) - m.r, m.st, m.dead, m.gone, Folk.near(), Drops.list.size()])
	clean()

func gives(m: Mob) -> void:
	clean()
	m.t = minf(m.t, 3.0)      # what is taken melts soon after
	m.gift = {"items": [{"item": Items.make("potion_health_1"), "n": 1}]}

func clean() -> void: for i in Sheet.bag.size(): Sheet.bag[i] = {}

func miss(m: Mob, w: String, k: int, at: Vector2, p: Vector3) -> void:
	var u := Does.under(at)
	var g: Variant = Does.ground(at)
	var t := "nothing under it"
	if Mobs.lies_under(View.cam.project_ray_origin(at), View.cam.project_ray_normal(at)) != m: t = "the pointer does not meet it"
	elif u: t = "a living one is there"
	elif Drops.under(at): t = "a piece lies there"
	elif not Does._person(at).is_empty(): t = "a person"
	elif g == null: t = "no ground"
	elif Combat.hero.at.distance_to(g) >= 6.0: t = "the ground behind it is too far from him"
	elif Mobs.corpse(g, 2.2) == null: t = "the ground behind it is too far from its middle"
	note("%s: %s" % [w, t], m)
	if Main.args.has("all"): say("   %s %s, %d frames: %s (its middle %.1f m from him, the place %.1f up and %.1f off)" % [m.id, w, k, t, Combat.hero.at.distance_to(m.at), p.y - m.at.y, Vector2(p.x - m.at.x, p.z - m.at.z).length()])

func note(k: String, m: Mob) -> void:
	if not why.has(k): why[k] = {}
	why[k][m.id] = int(why[k].get(m.id, 0)) + 1

## Five places of its body where it is now: joints of its bones, or the middles of its parts.
func body(m: Mob) -> Array[Vector3]:
	var l: Array[Vector3] = []
	for q: Node in m.fig.find_children("*", "", true, false):
		if q is Skeleton3D:
			for i in q.get_bone_count(): if q.get_bone_parent(i) >= 0: l.append(q.global_transform * q.get_bone_global_pose(i).origin)
		elif q is MeshInstance3D and l.size() < 200 and q.skin == null: l.append(q.global_transform * q.get_aabb().get_center())
	l = l.filter(func(p: Vector3) -> bool: return p.y > World.floor_at(p.x, p.z, p.y + 1.0) - 0.1)
	if l.is_empty(): return [m.at + Vector3(0, 0.3, 0)]
	var o: Array[Vector3] = []
	for i in 5: o.append(l[(i * 7919 + int(played * 30.0) * 31) % l.size()])
	return o

func _deep(p: Vector3) -> float: return maxf(0.0, World.water(p.x, p.z) - World.height(p.x, p.z))
## The Moonpool: [where he is, where it is]; who swims or flies in deep water, the others in to their chest.
func wet(K: Dictionary) -> Array:
	var c := Vector3(-1010, 0, 940)
	var most: float = 2.6 if K.swims or float(K.hover) > 0.0 else float(K.tall) * 0.5
	for i in 48:
		var f := Vector3(sin(i * TAU / 48.0), 0, cos(i * TAU / 48.0))
		var on := c
		for k in range(0, 90):
			var p := c + f * k
			if _deep(p) > 0.05: on = p
			if _deep(p) <= most and _deep(on) > 0.05: return [p - f * (float(K.r) + 2.0), p]
	return [c, c + Vector3(2.5, 0, 0)]

var steep := Vector3.ZERO
func _steep() -> void:
	for i in 4000:
		var p := spot + Vector3.FORWARD.rotated(Vector3.UP, i * 2.4) * (20.0 + i * 0.1)
		var n := World.normal(p.x, p.z)
		if n.y > 0.8 and n.y < 0.88 and _deep(p) <= 0.0 and World.push(p, 2.0).distance_to(p) < 0.05 and World.normal(p.x + 3.0, p.z).y > 0.78 and World.normal(p.x - 3.0, p.z).y > 0.78:
			steep = p
			return

func _fresh() -> void:
	Mobs.clear()
	Drops.clear()
	Combat.aim_at(null)
	await tp(spot.x, spot.z, spot.x, spot.z + 5.0)
	Combat.hero.auras.clear()
	Combat.lay(Combat.hero, {"id": "straw", "undying": true, "hidden": true})

func _press(p: Vector3, b := MOUSE_BUTTON_RIGHT) -> void:
	click(get_viewport().get_final_transform() * View.cam.unproject_position(p) / Ui.unit, b)
	await step()

## A body and a living one under the same pointer: whoever is nearer to the eye is meant.
func living() -> void:
	await _fresh()
	Mobs.peace = true
	var m := Trial.mob("goblin_scavenger", 4.0) as Mob
	await secs(0.5)
	Combat.fell(m, Combat.hero, {"id": "swing"})
	await secs(1.5)
	Drops.clear()
	var other := Trial.mob("goblin_scavenger", 5.2) as Mob
	await step(3)
	gives(m)
	await _press(body(m)[0])
	want(not m.has_gift(), "a body before the feet of a living one is taken")
	gives(m)
	Combat.aim_at(null)
	await _press(other.chest())
	want(m.has_gift() and Combat.target == other, "and the living one behind it is chosen by a click on his breast")
	other.at = Trial.before(2.2)
	await step(3)
	Combat.aim_at(null)
	await _press(other.chest())
	want(m.has_gift() and Combat.target == other, "a living one who stands before the body is meant himself")
	Mobs.remove(other)
	await _press(body(m)[0], MOUSE_BUTTON_LEFT)
	want(not m.has_gift(), "the left button takes too")
	Mobs.peace = false

## The light is on it as it falls; with full bags it keeps what it has, and gives it as soon as there is room.
func full() -> void:
	var lit := 0
	var had := 0
	for i in 60:
		if i % 10 == 0: await _fresh()
		var m := Trial.mob("meadow_wolf", 3.0) as Mob
		await step(2)
		Combat.fell(m, Combat.hero, {"id": "swing"})
		if m.has_gift():
			had += 1
			if m._glow: lit += 1
	if Main.args.has("pics"):
		await _fresh()
		await secs(1.0)
		var w := Trial.mob("goblin_scavenger", 3.0) as Mob
		await secs(0.5)
		Combat.fell(w, Combat.hero, {"id": "swing"})
		Drops.clear()
		gives(w)
		w.glow(true)
		main.view.yaw += 1.1      # from the side: he does not stand before it
		main.view.pitch = 0.45
		main.view.want = 6.0
		real = true
		for i: int in [1, 6, 10, 20, 30]:      # so many frames after the last one
			await step(i)
			await pic("falls_%02d" % i)
		real = false
	want(had > 5 and lit == had, "%d of 60 wolves left something, and %d were lit in the same moment" % [had, lit])
	await _fresh()
	var m := Trial.mob("meadow_wolf", 3.0) as Mob
	await step(3)
	Combat.fell(m, Combat.hero, {"id": "swing"})
	Drops.clear()
	gives(m)
	for i in Sheet.bag.size(): Sheet.bag[i] = {"item": Items.make("potion_mana_1"), "n": 1}
	for i in Sheet.bag.size(): Sheet.bag[i].n = int(Sheet.bag[i].item.get("stack", 20))
	act("use")
	await step()
	want(m.has_gift(), "with full bags it stays on the body")
	Sheet.bag[0] = {}
	act("use")
	await step()
	want(not m.has_gift(), "and is taken as soon as there is room")
	clean()

## The drowned dead goes down, and rises; what it has is there the moment it falls for good, and not before.
func rises() -> void:
	await _fresh()
	var m := Trial.mob("drowned_dead", 3.0) as Mob
	await step(3)
	Combat.harm(Combat.hero, m, m.hp_max * 20.0, {"id": "swing", "sure": true})
	want(m.st == "down" and not m.dead and not m.has_gift(), "it goes down and has nothing on it (%s)" % m.st)
	await until(func() -> bool: return m.st == "fight", 5.0)
	Combat.harm(Combat.hero, m, m.hp_max * 20.0, {"id": "swing", "sure": true})
	Drops.clear()
	gives(m)
	act("use")
	await step()
	want(m.dead and not m.has_gift(), "the second time it lies, and gives at once")
