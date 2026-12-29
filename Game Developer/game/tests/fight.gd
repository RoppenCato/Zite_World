extends Bot
## ALL he fights one of each foe with the real keys till one of them falls, stops a blow with his shield, and rises again when he has fallen      (foes=wolf,captain  weapon=axe  pics with out=C:/folder)

var hits := 0
var hurts := 0

func play() -> void:
	World.go("flat")
	Foes.clear()
	await tp(0, 0)
	hero().struck.connect(func(_a: Variant = null, _b: Variant = null, _c: Variant = null) -> void: hits += 1)
	hero().hurt_by.connect(func(_a: Variant = null, _b: Variant = null, _c: Variant = null) -> void: hurts += 1)
	var T := Data.table("foes")
	var L: Array = str(Main.args.foes).split(",") if Main.args.has("foes") else T.keys().filter(func(k: String) -> bool: return not k.begins_with("_"))
	for k: String in L: await one(k)
	await guard(str(Main.args.get("guard", "swordsman")))
	await falls("captain")

func one(k: String) -> void:
	Foes.clear()
	hero().rise(Vector3.ZERO)
	hero().wield(Main.args.get("weapon", hero().weapon), hero().shield)
	await step(10)
	hits = 0
	hurts = 0
	var f := Foes.add(k, hero().at + Vector3(sin(hero().yaw), 0, cos(hero().yaw)) * 6.0, {"still": true} if Data.table("foes")[k].get("mind") == "shy" else {})      # a shy one hears him too far off for a blade: it is held
	var t := 0.0
	var next := 0.0
	var shot := false
	while not f.dead and not hero().down and t < 70.0:
		look_at_(f.at.x, f.at.z)
		hold("forward", f.d > 1.9)
		if f.d < 2.6 and t > next:
			act("strike")
			next = t + 0.42
		await step()
		t += F
		if not shot and hits > 0:
			shot = true
			await pic(k)
	hold("forward", false)
	want(f.dead or hero().down, "%s: %s after %.0f s, %d blows given, %d taken, he has %d left" % [k, "it fell" if f.dead else "he fell" if hero().down else "nobody fell", t, hits, hurts, hero().hp])
	want(hits > 0, "his blows find it")
	await secs(1.5)

## The shield up: a blow from the front takes little or nothing.
func guard(k: String) -> void:
	Foes.clear()
	hero().rise(Vector3.ZERO)
	await step(10)
	var f := Foes.add(k, hero().at + Vector3(sin(hero().yaw), 0, cos(hero().yaw)) * 4.0)
	hold("guard")
	var was := hero().hp
	for i in 300:
		look_at_(f.at.x, f.at.z)
		hero().yaw = lerp_angle(hero().yaw, main.view.yaw, 0.3)
		await step()
	let("guard")
	want(hero().hp > was * 0.55, "ten seconds behind the shield against a %s: %d of %d left" % [k, hero().hp, was])

func falls(k: String) -> void:
	Foes.clear()
	hero().rise(Vector3.ZERO)
	hero().hp = 1.0
	Foes.add(k, hero().at + Vector3(0, 0, 3))
	want(await until(func() -> bool: return hero().down, 30.0), "he falls when his health is gone")
	want(await until(func() -> bool: return Ui.panel == "over", 6.0), "and the board of it comes")
	Foes.clear()
	await press_on("Rise again")
	await secs(1.0)
	want(not hero().down and Ui.panel == "" and hero().hp > 1.0, "he rises with %d health" % hero().hp)
