extends Bot
## Pictures of the role-playing kit, to be looked at at full size:   W=1920 H=1080 sh tools/play.sh rpg_look C:/folder file=res://data/rpg/idea.json only=field,fight,town

func kit() -> RpgKit: return RpgKit.it

func play() -> void:
	Save.began = true
	var only: String = Main.args.get("only", "field,fight,town")
	for n: String in only.split(","):
		say(n)
		await call("_" + n)

func _field() -> void:
	var d := kit().herds.door("millfield")
	await tp(d.x, d.z)
	await secs(0.5)
	var f := kit().herds.nearest(hero().at)
	if not want(f != null, "somebody stands in the field"): return
	look_at_(f.at.x, f.at.z)
	await secs(0.6)
	await pic("field")

func _fight() -> void:
	var F: Dictionary = kit().herds.fields[Main.args.get("zone", "millfield")]
	await tp(F.at.x, F.at.y)
	await secs(0.5)
	var f := kit().herds.nearest(hero().at)
	if f == null: return
	await go(f.at.x, f.at.z, 2.0, 30.0)
	for id: String in Main.args.get("skill", "cross_cut").split(","):
		kit().sheet.d.level = maxi(kit().sheet.d.level, 60)
		kit().sheet.d.ranks[id] = 1
		kit().changed()
		kit().sheet.lay(id, 0)
		kit().powers.mana = 999.0
		f = kit().herds.nearest(hero().at)
		if f.d > 2.4: await go(f.at.x, f.at.z, 2.0, 12.0)
		look_at_(f.at.x, f.at.z)
		for q in Foes.list: q.hp = q.hp_max
		real = true
		if Main.args.has("side"):
			await secs(1.0)
			Main.it.view.yaw += float(Main.args.side)
			Main.it.view.want = 3.6
			await secs(0.6)
		if Main.args.has("plain"):
			for i in 3:
				act("strike")
				for k in 5:
					await secs(0.06)
					await pic("s_%s_%d" % [id, i * 5 + k])
		else:
			act("belt_1")
			for k in 15:
				await secs(0.05)
				await pic("s_%s_%d" % [id, k])
		real = false
		await secs(1.5)

## The greater ones, side by side with a common one.
func _great() -> void:
	var F: Dictionary = kit().herds.fields[Main.args.get("zone", "millfield")]
	var places: Array = F.field.places
	for rank: String in ["boss", "champion", "rare"]:
		for p: Dictionary in places:
			var b: Dictionary = F.field.beast(p)
			if b.rank != rank and not (rank == "champion" and p.camp >= 0 and p == places[1]): continue
			if rank == "champion" and b.rank != "champion":
				p.rank = "champion"
				if is_instance_valid(p.get("foe")):
					Foes.remove(p.foe)
					p.erase("foe")
			p.up = true
			await tp(p.w.x + 5.0, p.w.z + 4.0, p.w.x, p.w.z)
			await secs(0.6)
			if p.get("foe"): look_at_(p.foe.at.x, p.foe.at.z)
			await secs(0.3)
			say("%s: %s" % [rank, p.foe.name_ if p.get("foe") else "not there"])
			await pic("great_" + rank)
			break

func _town() -> void:
	for q: Dictionary in kit().town.folk: say("%s at %.0f %.0f" % [q.row.id, q.at.x, q.at.z])
	var c := kit().town.where()
	await tp(c.x, c.z + 13.0, c.x, c.z)
	await secs(1.0)
	await pic("town")
	for id: String in ["smith", "herbs"]:
		for q: Dictionary in kit().town.folk:
			if q.row.id != id: continue
			var at: Vector3 = q.at + Vector3(sin(q.yaw), 0, cos(q.yaw)) * 2.0
			await tp(at.x, at.z, q.at.x, q.at.z)
			await secs(0.6)
			await pic("folk_" + id)

## Something in his bag, of every colour, and a few levels: so that the boards have something to show.
func _rich() -> void:
	var S := kit().sheet
	while S.d.level < 12: S.gain(S.need())
	S.d.gold = 1460.0
	S.d.stones = 14
	for i in 19: S.d.bag.append(RpgRules.roll_piece(S.D, S.r, {"level": randi_range(6, 13), "cls": S.d.cls, "rarity": ["common", "common", "fine", "fine", "rare", "epic"][i % 6]}))
	for s: String in S.D.items.slots: S.d.gear[s] = RpgRules.roll_piece(S.D, S.r, {"level": 9, "cls": S.d.cls, "slot": s, "rarity": ["common", "fine", "rare"][randi() % 3]})
	S.d.bag.append(RpgLoot.named(S, S.D.items.named[0].id))
	for id: String in ["cross_cut", "cross_cut", "cross_cut", "shield_shove", "shield_shove", "rally"]: S.learn(id)
	S.add_gem("gem_attack", 0, 4)
	S.add_gem("gem_crit", 1, 1)
	S.d.gear.weapon.plus = 4
	for b: Dictionary in S.D.beasts.beasts.slice(0, 6): S.d.book[b.id] = randi_range(4, 130)
	S.d.gates = ["brackenford", "millfield", "briar_wood", "old_quarry", "reed_fen"]
	kit().changed(true)

func _boards() -> void:
	_rich()
	var c := kit().town.where()
	await tp(c.x, c.z + 13.0, c.x, c.z)
	kit().zone = "brackenford"
	await secs(3.5)
	var S := kit().sheet
	var town := kit().town.town()
	for q: Dictionary in RpgQuests.of_town(S.D, town).slice(0, 2):
		RpgQuests.accept(S, q.id)
		S.d.quests[q.id].n = q.count if q.id == RpgQuests.of_town(S.D, town)[0].id else 7
	var L := {
		"bag": func() -> void: act("bag"),
		"skills": func() -> void: tap(KEY_K),
		"log": func() -> void: tap(KEY_L),
		"board": func() -> void: Ui.open("rpg_quests", {"board": town}),
		"stall": func() -> void: Ui.open("rpg_stall", {"shop": "smith"}),
		"herbs": func() -> void: Ui.open("rpg_stall", {"shop": "herbs"}),
		"forge": func() -> void: Ui.open("rpg_forge"),
		"store": func() -> void: Ui.open("rpg_store"),
		"gate": func() -> void: Ui.open("rpg_gate"),
		"class": func() -> void: Ui.open("rpg_class"),
		"talk": func() -> void: kit().town.speak(kit().town.folk[0])}
	var only: String = Main.args.get("boards", "")
	for n: String in L:
		if only and not n in only.split(","): continue
		L[n].call()
		await secs(0.5)
		want(Ui.panel != "", "%s is open" % n)
		for p: String in Ui.shown:
			var r := Ui.get_panel(p).get_global_rect()
			want(Rect2(Vector2.ZERO, Ui.size()).grow(1.0).encloses(r), "%s is whole on the glass" % p + ("" if Rect2(Vector2.ZERO, Ui.size()).grow(1.0).encloses(r) else ": %s of %s" % [r, Ui.size()]))
		if n in ["bag", "stall"]:
			var b: UiCells = Ui.get_panel("bag")._bag
			mouse(b.get_global_transform() * b.rect(4).get_center())
		if n == "forge":
			Ui.get_panel("rpg_forge").lay(S.d.gear.weapon)
			await secs(0.3)
			await pic("board_forge")
			Ui.get_panel("rpg_forge")._strike(false)
			real = true
			await secs(1.35)
			await pic("board_forge_up")
			await secs(0.35)
			await pic("board_forge_told")
			real = false
			await secs(1.0)
			Ui.close()
			continue
		await secs(0.2)
		await pic("board_" + n)
		Ui.close()
		await secs(0.2)

## How often a beast's blow really comes, against `every` of its way: he stands still beside one of each kind for half a minute.
func _stand() -> void:
	for z: String in ["millfield", "briar_wood", "old_quarry"]:
		var F: Dictionary = kit().herds.fields[z]
		var seen := {}
		for p: Dictionary in F.field.places:
			if seen.has(p.kind) or p.rank == "rare": continue
			seen[p.kind] = true
			for f in Foes.list.duplicate(): Foes.remove(f)
			for q: Dictionary in F.field.places: q.erase("foe")
			for q: Dictionary in F.field.places: q.up = is_same(q, p)
			await tp(p.w.x + 2.0, p.w.z)
			await secs(0.5)
			if not is_instance_valid(p.get("foe")): continue
			var f: Foe = p.foe
			var W: Dictionary = F.field.beast(p).way
			f.hp_max = 1e9
			f.hp = 1e9
			var l := []
			var name_ := f.name_
			kit().herds.wake(f)
			var t := played
			while played - t < 30.0:
				hero().hp = hero().hp_max
				await step()
				if not is_instance_valid(f): break
				if hero().hp < hero().hp_max - 0.5: l.append([snappedf(played - t, 0.1), roundi((1.0 - hero().hp / hero().hp_max) * 100.0)])
			say("%s (%s): %d blows in 30 s, first after %.1f s, one each %.1f s (the tables say %.1f), each %d %% of his health" % [name_, p.kind, l.size(), l[0][0] if l else 0.0, (l[-1][0] - l[0][0]) / maxf(1, l.size() - 1) if l else 0.0, W.every, l[-1][1] if l else 0])

## What the fallen leave, one of each colour, and a level gained.
func _loot() -> void:
	var d := kit().herds.door("millfield")
	await tp(d.x, d.z)
	kit().sheet.changed()
	await secs(3.0)
	var S := kit().sheet
	var u := Vector3(sin(hero().yaw), 0, cos(hero().yaw))
	var side := Vector3(u.z, 0, -u.x)
	var i := 0
	for r: String in ["common", "fine", "rare", "epic"]:
		kit().drops.fall(World.push(hero().at + u * 4.4 + side * (i - 1.5) * 1.9, 0.3), [{"what": "piece", "piece": RpgRules.roll_piece(S.D, S.r, {"level": 1, "cls": S.d.cls, "rarity": r, "slot": ["weapon", "off", "body", "weapon"][i]})}])
		i += 1
	kit().drops.fall(hero().at + u * 6.0, [{"what": "gold", "n": 40.0}, {"what": "stone", "n": 1}, {"what": "flask", "of": "health"}])
	real = true
	await secs(0.3)
	await pic("loot_up")
	await secs(0.5)
	await pic("loot_down")
	S.gain(S.need())
	kit()._level(1)
	for k in 4:
		await secs(0.22)
		await pic("level_%d" % k)
	real = false

## The figure in the bag beside himself in the world, with each shield there is and with none.
func _shields() -> void:
	var S := kit().sheet
	var h := kit().town.home()
	await tp(h.x, h.z)
	for q: Array in [["none", 0, ""], ["plain", 1, "common"], ["painted", 1, "fine"], ["whole", 1, "rare"], ["finest", 1, "epic"]]:
		S.d.gear.erase("off")
		if q[2]: S.d.gear["off"] = RpgRules.roll_piece(S.D, S.r, {"level": q[1], "cls": "warden", "rarity": q[2], "slot": "off"})
		kit().changed()
		await secs(0.6)
		say("%s: %s on his arm, the piece's own shape is %s" % [q[0], hero().in_hand.get("arm", "nothing"), RpgKit.shape_of(S.d.gear.off) if S.d.gear.has("off") else "none"])
		real = true
		Main.it.view.yaw = hero().yaw + PI
		Main.it.view.want = 3.6
		await secs(0.6)
		await pic("shield_%s_world" % q[0])
		act("bag")
		await secs(0.4)
		await pic("shield_%s_bag" % q[0])
		Ui.shut()
		await secs(0.2)
		real = false

## The boss of a field: from ten metres, close from the side, and in a fight with another beast nearer than he is: the bar at the top is his.
func _boss() -> void:
	var F: Dictionary = kit().herds.fields[Main.args.get("zone", "millfield")]
	var p: Dictionary = F.field.places.filter(func(q: Dictionary) -> bool: return q.rank == "boss")[0]
	p.up = true
	await tp(p.w.x + 7.0, p.w.z + 7.0, p.w.x, p.w.z)
	await secs(5.0)
	var f: Foe = p.get("foe")
	if not want(is_instance_valid(f), "he stands there"): return
	real = true
	f.yaw = atan2(hero().at.x - f.at.x, hero().at.z - f.at.z) + 1.2
	look_at_(f.at.x, f.at.z)
	await secs(0.5)
	say("%s, %.1f m off, %.2f m high at the back" % [f.name_, f.d, f.K.tall])
	await pic("boss_far")
	Main.it.view.want = 4.0
	await tp(f.at.x + sin(f.yaw + 1.2) * 3.2, f.at.z + cos(f.yaw + 1.2) * 3.2, f.at.x, f.at.z)
	Main.it.view.yaw += 0.5
	await secs(0.3)
	await pic("boss_near")
	Main.it.view.want = RpgKit.EYE
	kit().herds.wake(f)
	hero().hp = hero().hp_max
	await secs(0.5)
	var other := Foes.add("wolf", World.push(hero().at + Vector3(1.2, 0, 0.8), 0.4), {"name": "A stray", "level": 1, "hp": 9999.0, "blow": 1.0})      # one that stands nearer and is after him too
	other.wake()
	other.set_about("close")
	for i in 3:
		act("strike")
		await secs(0.4)
		hero().hp = hero().hp_max
	want(Fight.near == f, "the bar at the top is his: %s (he %.1f m off, the stray %.1f m)" % [Fight.near.name_ if Fight.near else "nobody's", f.d, other.d])
	await pic("boss_fight")
	real = false
