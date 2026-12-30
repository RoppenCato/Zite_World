extends Bot
## ALL what springs out of a body: two hundred bodies in all lands and every boss at his lair: does each piece come down where he can walk, is each taken (by his feet, by E, by F, by a click), is
## nothing lost by a full bag, by a save in between, by going away? Owner: Neil.
##     T=900 MOST=880 sh tools/play.sh drops C:/folder        n=200  bosses=0  seed=7        pics=1: a picture of the first of each rarity

var took := 0
var lay := 0
var afoot := 0
var by := {"feet": 0, "E": 0, "F": 0, "click": 0, "air": 0}
var far_ := 0.0
var worst := ""

func play() -> void:
	if DisplayServer.get_name() == "headless": get_window().size = Vector2i(1600, 900)      # else the bars cover all of the glass and nothing can be clicked
	Save.began = true
	Camps.on = false
	Mobs.clear()
	warrior(30)
	Bus.it.got.connect(func(_i: Dictionary, _n: int) -> void: took += 1)
	await _bodies(int(Main.args.get("n", "200")))
	if Main.args.get("bosses", "1") == "1": await _bosses()
	await _names()
	await _bag()
	await _kept()
	await _away()
	await _bodies_keep()
	say("%d pieces lay, %d came to him: %s; the longest way to one %.1f m (%s)" % [lay, afoot, by, far_, worst])

func _empty_bag() -> void: for i in Sheet.bag.size(): Sheet.bag[i] = {}

func _pieces() -> Array: return Drops.list.filter(func(q: Drops.Piece) -> bool: return q.lain >= 0.0)

## He runs to it by the keys; true when it is his.
func _walks(q: Drops.Piece, most := 7.0) -> bool:
	var t := 0.0
	hold("forward")
	while q in Drops.list and t < most:
		look_at_(q.to.x, q.to.z)
		await step()
		t += F
	let("forward")
	return not q in Drops.list

func _bodies(n: int) -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = int(Main.args.get("seed", "7"))
	var A := Zones.areas()
	var shown := {}
	var bad := 0
	for i in n:
		var a: Dictionary = A[i % A.size()]
		if not a.get("mobs", []): continue
		var k: Dictionary = a.mobs[dice.randi() % a.mobs.size()]
		var p := Vector3.INF
		for t in 40:      # where one of them may well stand: anywhere there he can stand too, by trees and stones, on a bank
			var w := Vector2(a.x, a.z) + Vector2.from_angle(dice.randf() * TAU) * float(a.r) * sqrt(dice.randf())
			var y := World.floor_at(w.x, w.y, World.height(w.x, w.y) + 1.0)
			var v := Vector3(w.x, y, w.y)
			if World.water(w.x, w.y) - y > 0.6 or World.push(v, 0.6).distance_to(v) > 0.05 or World.normal(w.x, w.y).y < 0.8: continue
			p = v
			break
		if p == Vector3.INF: continue
		Drops.clear()
		_empty_bag()
		await tp(p.x + sin(i) * 2.2, p.z + cos(i) * 2.2)
		var r: String = Items.RARITY[i % 5]
		var things := Drops.some(r, 1 + (1 if i % 7 == 0 else 0))
		if i % 4 == 0:      # out of a real one that falls
			var m := Mobs.spawn(k.id, p, int(k.levels[0]))
			Drops.shows = [r]
			things = [0]
			await step(3)
			if m: Combat.fell(m, Combat.hero, {"id": "swing"})
			else: Drops.lay(p, Drops.some(Drops.shows.pop_front(), 1))
		else: Drops.lay(p, things)
		lay += Drops.list.size()
		if Drops.list.size() < things.size():
			bad += 1
			say("!! %s at %.0f, %.0f: %d pieces, %d of them sprang out" % [k.id, p.x, p.z, things.size(), Drops.list.size()])
		var before := took
		var all := Drops.list.size()
		if not await until(func() -> bool: return Drops.list.all(func(q: Drops.Piece) -> bool: return q.lain >= 0.0), 9.0): say("!! a piece at %.0f, %.0f never comes to lie" % [p.x, p.z])
		if Main.args.has("pics") and not shown.has(r) and Drops.list:
			shown[r] = true
			look_at_(Drops.list[0].to.x, Drops.list[0].to.z)
			await secs(1.0)
			await pic(r)
		for q: Drops.Piece in Drops.list.duplicate():
			var deep := World.water(q.to.x, q.to.z) - q.to.y
			if deep > 0.35 and not q.his: say("!! %s lies %.1f m under water at %.1f, %.1f" % [q.item.name, deep, q.to.x, q.to.z])
			if World.push(q.to, 0.3).distance_to(q.to) > 0.02: say("!! %s lies in a wall at %.1f, %.1f" % [q.item.name, q.to.x, q.to.z])
			var d := q.to.distance_to(p)
			if d > far_:
				far_ = d
				worst = "%s at %.0f, %.0f" % [a.id, p.x, p.z]
			if await _walks(q): by.feet += 1
			else:
				bad += 1
				say("!! he does not come to %s at %.1f, %.1f, %.1f from %.1f, %.1f (%s): he stands at %.1f, %.1f, %.1f" % [q.item.name, q.to.x, q.to.y, q.to.z, p.x, p.z, a.id, hero().at.x, hero().at.y, hero().at.z])
		by.air += all - (took - before) if took - before < all else 0
		afoot += took - before
		if took - before != all: say("!! %d pieces, %d in his bag" % [all, took - before])
		Mobs.clear()
	want(bad == 0, "every piece out of %d bodies can be walked to and is his" % n)

func _bosses() -> void:
	for a: Dictionary in Zones.areas():
		if not a.has("boss"): continue
		Drops.clear()
		_empty_bag()
		Mobs.clear()
		var at: Vector3 = Camps.lair(a.boss).at
		await tp(at.x, at.z + 6.0)
		Drops.lay(at, Drops.some("rare", 4) + Drops.some("legendary", 1), true, 2.0, 4.0)
		var all := Drops.list.size()
		var last: Drops.Piece = Drops.list[-1]
		want(last.item.rarity == "legendary", "%s: the best comes last" % a.boss)
		await until(func() -> bool: return Drops.list.all(func(q: Drops.Piece) -> bool: return q.lain >= 0.0), 12.0)
		lay += all
		var got := took
		for q: Drops.Piece in Drops.list.duplicate():
			if World.water(q.to.x, q.to.z) - q.to.y > 0.35: say("!! %s: %s lies in the water" % [a.boss, q.item.name])
			if q in Drops.list and not await _walks(q, 10.0): say("!! %s: he does not come to %s at %.1f, %.1f, %.1f; he stands at %.1f, %.1f, %.1f" % [a.boss, q.item.name, q.to.x, q.to.y, q.to.z, hero().at.x, hero().at.y, hero().at.z])
		afoot += took - got
		want(took - got == all, "%s: all %d are his" % [a.boss, all])

## A place level and open, and one piece before him.
func _one(r: String, n := 1) -> Drops.Piece:
	Drops.clear()
	await tp(-150, 1240)
	Drops.lay(hero().at + Vector3(sin(hero().yaw), 0, cos(hero().yaw)) * 4.0, Drops.some(r, n))
	await until(func() -> bool: return Drops.list.all(func(q: Drops.Piece) -> bool: return q.lain > 0.7), 9.0)
	return Drops.list[0]

func _near(q: Drops.Piece, d := 2.0) -> void:
	hero().place(q.to + Vector3(d, 0, 0), -PI * 0.5)
	main.view.yaw = -PI * 0.5
	await step(20)

## Many names: from every side they stand clear of each other.
func _names() -> void:
	await _one("epic", 9)
	var on := 0
	var most := 0
	for i in 24:
		main.view.yaw = TAU * i / 24.0
		await step(12)
		var R: Array = Drops._tag_at.values()
		most = maxi(most, R.size())
		for a in R.size(): for b in a: if (R[a] as Rect2).intersects(R[b]): on += 1
	want(on == 0 and most > 5, "nine names from all sides: none lies on another (%d do; %d at once)" % [on, most])

## The bag full: it stays and says so, once; with room it is taken by E, by F, by a click.
func _bag() -> void:
	for i in Sheet.bag.size(): Sheet.bag[i] = {"item": Items.make("sword_02"), "n": 1}
	var said := [0]
	var hears := func(why: String) -> void: said[0] += 1 if "full" in why else 0
	Bus.it.refused.connect(hears)
	var q := await _one("epic")
	await _near(q, 0.3)
	await secs(2.0)
	want(q in Drops.list and said[0] == 1, "his bags are full: it stays and says so once (%d)" % said[0])
	Bus.it.refused.disconnect(hears)
	Sheet.bag[0] = {}
	await _near(q)
	want(q in Drops.list, "from two metres off he does not take it by himself")
	act("use")
	await step(3)
	want(not q in Drops.list and not Sheet.bag[0].is_empty(), "E takes it")
	by.E += 1
	_empty_bag()
	q = await _one("rare")
	await _near(q)
	act("attack")
	await step(3)
	want(not q in Drops.list, "F takes it when nobody is near")
	by.F += 1
	q = await _one("uncommon")
	await _near(q, 5.0)
	await secs(0.5)
	var at: Vector2 = main.view.cam.unproject_position(q.node.position)
	click(at)
	await step(6)
	want(not q in Drops.list, "a click on it from five metres off takes it")
	by.click += 1
	q = await _one("uncommon")
	await _near(q, 5.0)
	await secs(0.5)
	click(Drops._tag_at.get(q.id, Rect2()).get_center())
	await step(6)
	want(not q in Drops.list, "and a click on its name")

## A save in between, one piece lying and one still in the air.
func _kept() -> void:
	_empty_bag()
	var q := await _one("legendary")
	Drops.lay(q.to + Vector3(4, 0, 0), Drops.some("epic", 1))
	await secs(1.2)
	var were := Drops.list.map(func(w: Drops.Piece) -> String: return "%s %d %s" % [w.item.id, int(w.item.seed), w.item.rarity])
	Save.write(3)
	Drops.clear()
	hero().place(World.spot("millbrook"), 0.0)
	await secs(0.5)
	want(Save.read(3), "the save is read")
	await secs(1.0)
	var are := Drops.list.map(func(w: Drops.Piece) -> String: return "%s %d %s" % [w.item.id, int(w.item.seed), w.item.rarity])
	want(were == are, "after a save the same lie there: %s, %s" % [were, are])
	Save.anew(3)
	want(Drops.list.is_empty(), "a new game begins with nothing on the ground")

## He goes away: rare ones come after him, at once or when there is room; ordinary ones go in time.
func _away() -> void:
	warrior(30)
	_empty_bag()
	await _one("rare")
	await _go_off()
	want(Drops.list.is_empty() and not Sheet.bag[0].is_empty(), "a rare one comes after him when he goes away")
	for i in Sheet.bag.size(): Sheet.bag[i] = {"item": Items.make("sword_02"), "n": 1}
	await _one("epic")
	await _go_off()
	want(Drops.list.size() == 1, "with full bags it lies on")
	Sheet.bag[5] = {}
	await secs(1.5)
	want(Drops.list.is_empty() and Sheet.bag[5].item.rarity == "epic", "and comes as soon as there is room")
	_empty_bag()
	await _one("common")
	await _go_off()
	want(Drops.list.size() == 1, "a common one lies on for a while")
	Drops.list[0].age = Drops.LIES
	await secs(1.5)
	want(Drops.list.is_empty() and Sheet.bag[0].is_empty(), "and goes in time")

func _go_off() -> void:
	await tp(-150, 1120)
	await secs(2.2)

## What does not spring out stays on the body, and is taken there.
func _bodies_keep() -> void:
	_empty_bag()
	Drops.clear()
	await tp(-150, 1240)
	var m := Trial.mob("goblin_scavenger", 3.0) as Mob
	await step(3)
	m.gift = {}
	Combat.fell(m, Combat.hero, {"id": "swing"})
	want(m.gift.get("items", []).all(func(q: Dictionary) -> bool: return not Drops.belongs(q.get("item", q))), "nothing on the body that should have sprung out")
