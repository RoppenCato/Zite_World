extends Bot
## ALL what is in the odd bottles: each elixir drunk by its button: how large he is, how he runs, falls, swims, shines; does the eye go with him gently; do elixirs and potions wait apart; does a save keep
## them, and is all of it gone when it is over? Owner: Neil.        T=300 sh tools/play.sh brews C:/folder        pics=1

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.clear()
	warrior(30)
	tp(-150, 1240)
	for id: String in ["elixir_bigly", "elixir_tiny_tea", "elixir_lightfoot", "elixir_feather", "elixir_firefly", "elixir_gillwater", "elixir_might_2", "potion_health_3"]: Sheet.give(Items.make(id), 3)
	await secs(1.0)
	if Main.args.has("lamp"):
		await _lamps()
		return
	_levels()
	await _waits()
	await _size()
	await _runs()
	await _falls()
	await _shines()
	await _saddle()
	await _keys()
	await _swims()
	await _kept()

func _drinks(id: String) -> bool:
	await secs(2.2)
	return Combat.use("potion:" + id)

func _dry() -> void:
	for a in Combat.hero.auras.duplicate(): Combat.lift(Combat.hero, a.id)

func _waits() -> void:
	var U := Combat.hero
	U.hp = U.hp_max * 0.5
	var n := Sheet.count("elixir_might_2")
	want(await _drinks("elixir_might_2") and U.auras.size() == 1 and Sheet.count("elixir_might_2") == n - 1, "an elixir is drunk, and it is on him (%s)" % [U.auras.map(func(a: Dictionary) -> String: return a.name)])
	await secs(0.6)
	want(Combat.use("potion:potion_health_3") and U.share() > 0.55, "his healing potion does not wait for it (%.2f)" % U.share())
	want(not Combat.use("potion:elixir_firefly"), "another elixir does, two seconds")
	await secs(2.0)
	want(Combat.use("item:elixir_firefly") and U.has("firefly"), "and then it goes, out of the bag too")
	_dry()

## So long, step by step: how far the eye went in one frame at the worst, and how large he came to be.
## The bar says no to what the bag says no to.
func _levels() -> void:
	var was := Sheet.level
	for q: Array in [[20, "elixir_might_1", true], [20, "elixir_might_2", false], [35, "elixir_might_1", false], [35, "elixir_might_2", true], [60, "elixir_might_3", true], [5, "elixir_gillwater", false]]:
		Sheet.set_level(q[0])
		Sheet.give(Items.make(q[1]))
		var r := Extras.ready("potion:" + q[1], {"left": 0.0, "of": 0.0, "can": true, "why": "", "charges": 0})
		want(r.can == q[2] and r.why == Sheet.why_not(Items.make(q[1])), "%s at %d: %s" % [q[1], q[0], r.why if r.why else "yes"])
	Sheet.set_level(was)

func _watch(s: float) -> float:
	var worst := 0.0
	var was := View.cam.global_position
	for i in roundi(s / F):
		await step()
		worst = maxf(worst, was.distance_to(View.cam.global_position))
		was = View.cam.global_position
	return worst

func _size() -> void:
	var h := hero()
	var hp := Combat.hero.hp_max
	var high := View.cam.global_position.y - h.at.y
	want(await _drinks("elixir_bigly"), "Bigly")
	var w := await _watch(3.0)
	want(absf(h.grown - 1.6) < 0.01 and absf(h.fig.scale.x - 1.6) < 0.01 and absf(Combat.hero.tall - 1.8 * 1.6) < 0.03, "he is more than half as large again (%.2f)" % h.grown)
	want(Combat.hero.hp_max > hp * 1.04, "with more health (%.0f, was %.0f)" % [Combat.hero.hp_max, hp])
	want(w < 0.05, "the eye rises gently: %.3f m a frame at most" % w)
	want(View.cam.global_position.y - h.at.y > high + 0.3, "and stands higher (%.2f m, was %.2f)" % [View.cam.global_position.y - h.at.y, high])
	if Main.args.has("pics"): await pic("bigly")
	want(await _drinks("elixir_tiny_tea"), "Tiny Tea")
	w = await _watch(4.5)
	want(absf(h.grown - 0.5) < 0.01 and not Combat.hero.has("bigly"), "he is half his size, and no longer large (%.2f)" % h.grown)
	want(w < 0.07, "the eye sinks gently: %.3f m a frame at most" % w)
	want(Combat.hero.times("seen") == 0.5, "and is seen from half as far")
	if Main.args.has("pics"): await pic("tiny")
	hold("forward")
	await secs(1.5)
	if Main.args.has("pics"): await pic("tiny_runs")
	let("forward")
	want(h.speed < 0.2 or h.v.length() > 5.0, "he runs as fast as ever (%.2f)" % h.v.length())
	h.grow(1.45)
	await secs(1.5)
	want(absf(h.grown - 0.725) < 0.01, "a skill that makes him large still does (%.2f)" % h.grown)
	h.grow(1.0)
	await secs(1.5)
	_dry()
	await secs(3.0)
	want(h.grown == 1.0 and h.fig.scale.x == 1.0, "and all of it goes again (%.3f)" % h.grown)

func _speed() -> float:
	hold("forward")
	await secs(1.0)
	var a := hero().at
	await secs(1.0)
	let("forward")
	return Vector2(hero().at.x - a.x, hero().at.z - a.z).length()

func _runs() -> void:
	tp(-150, 1240)
	main.view.yaw = 1.2
	var before := await _speed()
	want(await _drinks("elixir_lightfoot"), "Lightfoot")
	tp(-150, 1240)
	main.view.yaw = 1.2
	var after := await _speed()
	want(after > before * 1.15 and after < before * 1.25, "he runs a fifth faster (%.2f, was %.2f)" % [after, before])
	_dry()

## Down from twelve metres: how long, and how far he came sideways while he held the key.
func _drops(steer: bool) -> Array:
	tp(-150, 1240)
	await secs(0.3)
	var h := hero()
	var from := h.at
	h.at.y += 12.0
	h.ground = false
	h.v = Vector3.ZERO
	var t := 0.0
	if steer: hold("forward")
	while not h.ground and t < 20.0:
		await step()
		t += F
		if Main.args.has("pics") and steer and absf(t - 1.5) < F * 0.6: await pic("feather")
	let("forward")
	return [t, Vector2(h.at.x - from.x, h.at.z - from.z).length()]

func _falls() -> void:
	var plain: Array = await _drops(false)
	want(await _drinks("elixir_feather"), "Feather Fizz")
	var slow: Array = await _drops(false)
	var steered: Array = await _drops(true)
	want(plain[0] < 1.4 and slow[0] > 3.5 and slow[0] < 7.0, "twelve metres take him %.1f s, and %.1f s with it" % [plain[0], slow[0]])
	want(steered[1] > 8.0, "and he may choose where (%.1f m)" % steered[1])
	_dry()

func _shines() -> void:
	tp(-150, 1240)
	World.at_hour(23.5)
	await secs(1.0)
	want(await _drinks("elixir_firefly"), "Firefly Syrup")
	await secs(2.0)
	want(Brews.it.visible and Brews.it.lamp.light_energy > 1.0, "he shines (%.2f)" % Brews.it.lamp.light_energy)
	Sheet.outfit(30, "epic", true)      # he puts on something else while he shines
	await secs(1.0)
	want(_on(Brews.HIS) and not _on(1), "the lamp is for the ground, not for him, nor for what he puts on")
	if Main.args.has("pics"): await pic("firefly")
	hold("forward")
	await secs(1.5)
	if Main.args.has("pics"): await pic("firefly_runs")
	var far_ := 0.0
	for p in Brews.it._p: far_ = maxf(far_, p.distance_to(hero().at))
	let("forward")
	want(far_ < 7.0, "they come after him (the last %.1f m behind)" % far_)
	_dry()
	await secs(1.6)
	want(not Brews.it.visible, "and are gone with it")
	World.at_hour(11.0)
	want(_on(1) and not _on(Brews.HIS), "and when it is over he is as he was")

## All of him lies on this layer (or, for "not", none of him).
func _on(layer: int) -> bool:
	var l := hero().fig.find_children("*", "VisualInstance3D", true, false).filter(func(n: Node) -> bool: return not n is Light3D)
	var n := l.filter(func(m: VisualInstance3D) -> bool: return m.layers & layer != 0).size()
	if n > 0 and n < l.size(): say("    %d of %d lie on layer %d" % [n, l.size(), layer])
	return n == l.size()

## lamp=2,3,5: only pictures of his light, so strong, by night in three lands; in pale clothes and in what he has on, and on a mount.
func _lamps() -> void:
	magician(40)
	Sheet.give(Items.make("elixir_firefly"), 3)
	Sheet.give(Items.make("mount_moonstag"))
	World.at_hour(23.0)
	for at: Array in [["moon", -900, 1010], ["ever", 40, -760], ["sun", -150, 1240]]:
		tp(at[1], at[2])
		_dry()
		await secs(4.0)
		await pic(at[0] + "_dark")
		want(await _drinks("elixir_firefly"), at[0])
		await secs(2.0)
		for s: String in str(Main.args.lamp).split(","):
			Brews.STRONG = float(s)
			await secs(0.4)
			await pic("%s_%s" % [at[0], s])
	Brews.STRONG = 4.5
	Combat.use("mount:mount_moonstag")
	await secs(4.0)
	await pic("rides")

## In the saddle: a potion and an elixir leave him there, for bread he gets down.
func _saddle() -> void:
	tp(-150, 1240)
	var bread := "food_1"
	Sheet.give(Items.make(bread), 2)
	Mounts.owned["mount_moonstag"] = true
	await secs(1.0)
	Mounts.mount("mount_moonstag")
	await secs(2.5)
	want(Mounts.on != "", "he is in the saddle")
	Combat.hero.hp = Combat.hero.hp_max * 0.5
	Extras._waits.clear()
	want(await _drinks("potion_health_3"), "he drinks a potion there")
	if Main.args.has("pics"): for i in 4:
		await secs(0.15)
		await pic("saddle%d" % i)
	await secs(0.5)
	want(Mounts.on != "" and Combat.hero.share() > 0.55, "and stays up (%.2f)" % Combat.hero.share())
	want(await _drinks("elixir_lightfoot") and Mounts.on != "", "an elixir too")
	await secs(1.0)
	want(Combat.use("food:" + bread) and Mounts.on == "", "for bread he gets down")
	await secs(0.5)
	want(hero().sits() and Combat.hero.has("eating"), "and sits with it")
	var left := Sheet.count(bread)
	hold("forward")
	await secs(0.5)
	want(not Combat.use("food:" + bread) and Sheet.count(bread) == left, "running he keeps his bread")
	let("forward")
	await secs(0.5)
	_dry()
	hero().sit(false)
	await secs(1.0)

## The potion keys: the best he has and may drink, all of that sort counted; what he laid there himself until it is used up; a save.
func _keys() -> void:
	Sheet.make("Wanderer", "magician", {})
	Sheet.set_level(14)
	for i in Sheet.bag.size(): Sheet.bag[i] = {}
	Bus.it.bar_changed.emit()
	want(UiBars.at(9) == "potion:potion_health_2" and Extras.many(Sheet.bar[9]) == 0, "with none in his bag the key shows the one for his level, and a nought (%s)" % UiBars.at(9))
	Sheet.give(Items.make("potion_health_1"), 1)
	Sheet.give(Items.make("potion_health_2"), 2)
	Sheet.give(Items.make("potion_health_4"), 3)
	Sheet.give(Items.make("potion_mana_1"), 2)
	want(UiBars.at(9) == "potion:potion_health_2" and Extras.many(Sheet.bar[9]) == 3, "the best that he may drink at 14, and all of its sort (%s, %d)" % [UiBars.at(9), Extras.many(Sheet.bar[9])])
	want(UiBars.at(10) == "potion:potion_mana_1", "the mana key likewise")
	for n: Array in [["potion_health_2", 1], ["potion_health_2", 0], ["potion_health_1", 0]]:
		Combat.hero.hp = Combat.hero.hp_max * 0.3
		Extras._waits.clear()
		act("bar_10")
		await secs(0.4)
		want(Combat.hero.share() > 0.4 and Sheet.count(n[0]) == n[1], "the key drinks: %d left of %s, it shows %s" % [Sheet.count(n[0]), n[0], UiBars.at(9)])
	Extras._waits.clear()
	want(not Combat.ready(Sheet.bar[9]).can and Sheet.count("potion_health_4") == 3, "what he may not drink yet it leaves alone")
	Sheet.give(Items.make("potion_health_1"), 1)
	Sheet.give(Items.make("potion_health_2"), 1)
	Sheet.set_bar(4, "potion:potion_health_1")
	want(UiBars.at(4) == "potion:potion_health_1", "what he lays there himself stays that")
	Save.write(3)
	want(Save.read(3) and Sheet.bar[4] == "potion:potion_health_1" and Sheet.bar[9] == Extras.HEALS, "through a save too")
	await secs(1.0)
	Extras._waits.clear()
	Combat.hero.hp = Combat.hero.hp_max * 0.3
	act("bar_5")
	await secs(0.4)
	want(Sheet.count("potion_health_1") == 0 and UiBars.at(4) == "potion:potion_health_2", "until it is used up: then it is the best he has (%s)" % UiBars.at(4))
	warrior(30)
	tp(-150, 1240)
	for id: String in ["elixir_gillwater", "elixir_tiny_tea", "elixir_bigly", "elixir_might_2"]: Sheet.give(Items.make(id), 3)
	await secs(1.0)

func _swims() -> void:
	var L := Vector2.INF
	for a: Dictionary in Zones.areas():
		for i in 60:
			var p := Vector2(a.x, a.z) + Vector2.from_angle(i * 2.4) * float(a.r) * sqrt(i / 60.0)
			if World.water(p.x, p.y) - World.height(p.x, p.y) > 3.0:
				L = p
				break
		if L != Vector2.INF: break
	if not want(L != Vector2.INF, "there is deep water"): return
	for id: String in ["", "elixir_bigly", "elixir_tiny_tea"]:
		_dry()
		await secs(2.5)
		tp(L.x, L.y)
		if id: want(await _drinks(id), id)
		await secs(3.0)
		var head := hero().spot("head").y - World.water(hero().at.x, hero().at.z)
		want(hero().swim and head > 0.0 and head < 0.6, "%s: he treads water with his head out (%.2f m over it)" % [id if id else "as he is", head])
		if Main.args.has("pics"): await pic("swim_" + (id if id else "plain"))
	_dry()
	tp(-150, 1240)

func _kept() -> void:
	want(await _drinks("elixir_tiny_tea") and await _drinks("elixir_might_2"), "two of them on him")
	await secs(3.0)
	Save.write(3)
	_dry()
	await secs(3.0)
	want(hero().grown == 1.0, "without them he is himself")
	want(Save.read(3), "the save is read")
	await secs(4.0)
	var a := Combat.hero.aura("tiny")
	want(absf(hero().grown - 0.5) < 0.01 and Combat.hero.has("elixir") and a and a.left < 598.0, "after a save he is small again, for as long as was left (%.2f, %.0f s)" % [hero().grown, float(a.get("left", 0.0))])
	if a: a.left = 0.1
	await secs(3.0)
	want(hero().grown == 1.0, "when it is over he is himself (%.2f)" % hero().grown)
