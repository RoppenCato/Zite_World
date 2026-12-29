extends "res://tests/rpg_play.gd"
## ALL the rarer turns of the role-playing kit: a gate into another land and back, a save read there, a fall, the flask that takes him home, a skill nobody knows, a full bag, what the named pieces do. In a game without the kit it has nothing to do.
##
##     sh tools/play.sh rpg_ways C:/folder file=res://data/rpg/idea.json only=gate,fall,recall,odd,full,named      and apart, for they take longer: boss (from=5), board_

const USUAL := "gate,fall,recall,odd,full,named"

func play() -> void:
	if RpgKit.it == null: return say("no role-playing kit in this game (file=res://data/rpg/idea.json has one)")
	K = RpgKit.it
	S = K.sheet
	Save.began = true
	Foes.it.fell.connect(func(_f: Foe, _b: Variant = null) -> void: all.felled += 1)
	for n: String in Main.args.get("only", USUAL).split(","):
		say(n)
		await call("_" + n)

func _gate() -> void:
	want(World.gates.size() > 0, "%s has %d gates" % [World.kind, World.gates.size()])
	var g: Dictionary = World.gates[0]
	var land: String = World.kind
	await tp(g.at.x + sin(g.a) * 5.0, g.at.z + cos(g.a) * 5.0, g.at.x, g.at.z)
	await go(g.at.x, g.at.z, 0.4, 6.0, func() -> bool: return World.kind != land)
	await step(6)
	if not want(World.kind == g.to, "he walks through the gate into %s" % World.kind): return
	await secs(1.5)
	want(K.herds.fields.size() > 0 and Foes.list.size() > 0, "there are beasts: %s, %d of them, he stands in '%s'" % [K.herds.fields.keys(), Foes.list.size(), K.zone])
	for id: String in K.herds.fields:
		var F: Dictionary = K.herds.fields[id]
		say("   field %s at %s r %.0f, he at %.0f %.0f, %d places, the nearest %.0f m off; town %s; start %s" % [id, F.at.round(), F.r, hero().at.x, hero().at.z, F.field.places.size(), F.field.places.map(func(p: Dictionary) -> float: return Vector2(p.w.x - hero().at.x, p.w.z - hero().at.z).length()).min() if F.field.places.size() else -1.0, K.town.where().round(), World.spot("start").round()])
	want(K.town.folk.size() == 0 or World.gates.is_empty(), "%d of the folk live here" % K.town.folk.size())
	if out:
		real = true
		await secs(2.0)
		await pic("ways_land")
		real = false
	var at := hero().at
	Save.write(3)
	K.go("brackenford")
	await step(4)
	want(World.kind == land, "the gate of a town takes him home")
	Save.read(3)
	await step(6)
	if not is_inside_tree(): return
	want(World.kind == g.to and hero().at.distance_to(at) < 3.0, "a save made there is read there: %s, %.0f m from where he stood" % [World.kind, hero().at.distance_to(at)])
	var back: Dictionary = World.gates[0] if World.gates.size() else {}
	if back.is_empty(): return say("   no gate leads back from here")
	await tp(back.at.x + sin(back.a) * 5.0, back.at.z + cos(back.a) * 5.0, back.at.x, back.at.z)
	await go(back.at.x, back.at.z, 0.4, 6.0, func() -> bool: return World.kind == land)
	await step(6)
	want(World.kind == land, "and the gate leads back")

func _fall() -> void:
	S.d.gold = 1000.0
	var d := K.herds.door("millfield")
	await tp(d.x, d.z)
	var f := K.herds.nearest(hero().at)
	await go(f.at.x, f.at.z, 2.0, 30.0)
	K.herds.wake(f)
	hero().hp = 1.0
	await until(func() -> bool: return hero().down, 12.0)
	if not want(hero().down, "a beast fells him"): return
	await secs(1.5)
	want(Ui.panel == "", "no board opens over it")
	if out: await pic("ways_fallen")
	await until(func() -> bool: return not hero().down, 6.0)
	want(not hero().down and hero().at.distance_to(d) < 6.0 and hero().hp > hero().hp_max * 0.9, "he stands again at the way into the field, whole")
	want(absf(S.d.gold - 950.0) < 60.0, "a twentieth of his gold is gone: %d left" % S.d.gold)

func _recall() -> void:
	var d := K.herds.door("millfield")
	await tp(d.x, d.z)
	S.d.flasks.recall = 2
	K.recall()
	await secs(S.D.zones.rules.recall_seconds + 0.5)
	want(K.town.home().distance_to(hero().at) < 5.0 and S.d.flasks.recall == 1, "the flask takes him to the town")

func _boss() -> void:
	_begin_at(int(Main.args.get("from", "6")))
	S.d.flasks.health = 14
	K.go("millfield")
	await step(4)
	var F: Dictionary = K.herds.fields.millfield
	var p: Dictionary = F.field.places.filter(func(q: Dictionary) -> bool: return q.rank == "boss")[0]
	await tp(p.w.x + 6.0, p.w.z)
	await secs(0.6)
	var f: Foe = p.get("foe")
	if not want(is_instance_valid(f), "the boss stands there"): return
	for q: Dictionary in S.D.zones.quests: if q.of == "grubsnout": RpgQuests.accept(S, q.id)
	var t := played
	low = 1.0
	while is_instance_valid(f) and f.alive and played - t < 240.0:
		if hero().down: await until(func() -> bool: return not hero().down, 6.0)
		if not is_instance_valid(f) or not f.alive: break
		if f.d > Fight.arm().reach + 1.0: await go(f.at.x, f.at.z, Fight.arm().reach + 0.6, 1.0, func() -> bool: return not is_instance_valid(f) or not f.alive)
		if is_instance_valid(f) and f.alive: await _strike(f)
	want(not is_instance_valid(f) or not f.alive, "Old Grubsnout falls after %.0f s at level %d, %d flasks, health at the least %d %%, he fell %d times" % [played - t, S.d.level, all.drunk, roundi(low * 100.0), S.d.falls])
	await secs(2.0)
	if out: await pic("ways_boss")
	var ready: Array = S.D.zones.quests.filter(func(q: Dictionary) -> bool: return q.of == "grubsnout" and RpgQuests.state(S, q.id) == "ready")
	if not want(ready.size() > 0, "his quest is ready"): return
	K.go("brackenford")
	await step(4)
	await tp(K.town.board.x, K.town.board.z)
	await secs(0.2)
	act("use")
	await step(3)
	await _press(RpgQuests.words(S.D, ready[0]))
	want(Ui.get_panel("rpg_quests").pick != "", "the board lets him choose between two")
	if out: await pic("ways_choice")
	await _press("")
	want(RpgQuests.state(S, ready[0].id) == "done", "and he takes one")
	while Ui.panel: Ui.shut()

## A skill of a table that has changed since.
func _odd() -> void:
	S.d.belt[5] = "no_such_skill"
	S.d.ranks["no_such_skill"] = 2
	act("belt_6")
	await secs(0.5)
	tap(KEY_K)
	await secs(0.3)
	Ui.shut()
	var was: Dictionary = S.give()
	S.take(was)
	want(not S.d.ranks.has("no_such_skill") and S.d.belt[5] == "", "a skill nobody knows is passed over, and gone from the next save")
	K.changed(true)

func _full() -> void:
	S.d.bag.clear()
	while S.weighs() < S.carries() - 1.0: S.d.bag.append(RpgRules.roll_piece(S.D, S.r, {"level": 1, "cls": S.d.cls, "rarity": "common"}))
	var n: int = S.d.bag.size()
	var gold: float = S.d.gold
	var d := K.herds.door("millfield")
	await tp(d.x, d.z)
	K.drops.fall(hero().at, [{"what": "piece", "piece": RpgRules.roll_piece(S.D, S.r, {"level": 1, "cls": S.d.cls, "rarity": "common", "slot": "body"})}])
	await secs(1.5)
	want(S.d.bag.size() == n and S.d.gold > gold, "with a full bag a piece is sold where it lies (%d in the bag)" % n)

## What each named piece does, by the numbers.
func _named() -> void:
	_begin_at(12)
	var d := K.herds.door("millfield")
	await tp(d.x, d.z)
	K.go("millfield")
	await step(4)
	var f: Foe = K.herds.nearest(hero().at)
	await tp(f.at.x + 2.0, f.at.z, f.at.x, f.at.z)
	f.hp_max = 1e6
	f.hp = 1e6
	for id: String in RpgNamed.WORKS:
		var N: Dictionary = S.D.by.named[id]
		var had: Variant = S.d.gear.get(N.slot)
		S.d.gear[N.slot] = RpgLoot.named(S, id)
		S.changed()
		var was := f.hp
		var said := ""
		match id:
			"grubsnouts_tusk":
				for i in 5: K.named.landed(f)
				said = "the fifth blow lays it down: %s" % (f.dazed > 0.0)
			"the_clapper":
				f.dazed = 0.0
				for i in 10: K.named.landed(f)
				said = "the tenth dazes: %s" % (f.dazed > 0.0)
			"briar_crown":
				K.named.struck(f, 50.0)
				said = "a blow of 50 costs it %.0f" % (was - f.hp)
			"foremans_gloves":
				f.K.boss = true
				K.powers.reckon(f, 1.0)
				said = "critical on a boss: %s" % K.powers.crit
				f.K.boss = false
			"kings_puddle":
				K.named.felled(f)
				K.named.tick(0.01)
				said = "it goes at %.1f" % f.slowed[0]
			"grave_lantern":
				var n := K.powers.pets.size()
				for i in 60: K.named.felled(f)
				said = "%d of 60 rise" % (K.powers.pets.size() - n)
				K.powers.reset()
			"megs_button":
				await secs(2.2)
				said = "after standing %.1f, then %.1f" % [K.named.hits(f), K.named.hits(f)]
			"winters_hide":
				K.named._ran = 2.5
				said = "after a run %.1f, then %.1f" % [K.named.hits(f), K.named.hits(f)]
			"second_opinion":
				var n := 0
				for i in 1000: n += int(K.named.spares())
				said = "%d of 1000 free" % n
			"cinder_heart":
				var h: float = S.stats().haste
				K.named.felled(f)
				said = "speed %.2f to %.2f" % [h, S.stats().haste]
			"her_reflection":
				f.set_about("rouse", 5.0)
				await tp(f.at.x + 2.0, f.at.z, f.at.x, f.at.z)
				was = f.hp
				Fight.tally.parry += 1
				await step(2)
				said = "a parry costs it %.0f, its blow is %.0f" % [was - f.hp, f.K.blow]
			"what_was_below":
				for i in 10: K.named.landed(f)
				said = "after ten %.2f" % K.named.hits(f)
		say("   %s: %s. %s" % [N.name, N.power, said])
		if had == null: S.d.gear.erase(N.slot)
		else: S.d.gear[N.slot] = had
		S.changed()

## The board read from all round, and from the way he comes.
func _board_() -> void:
	for i in 12:
		var a := i * TAU / 12.0
		var b := K.town.board
		await tp(b.x + sin(a) * 6.0, b.z + cos(a) * 6.0, b.x, b.z)
		await go(b.x, b.z, 1.4, 4.0)
		act("use")
		await step(3)
		say("   from %3d degrees: '%s', %.1f m from it, on the ground %s" % [rad_to_deg(a), Ui.panel, b.distance_to(hero().at), hero().ground])
		while Ui.panel: Ui.shut()
		await step(2)
