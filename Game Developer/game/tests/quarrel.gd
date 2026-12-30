extends Bot
## The two who quarrel by the road to Millbrook (Camps._two, Minds._quarrels): are they there, does either lose health by it, do they keep to their place, who comes when he goes nearer, and does the one left behind live on?
##     M=1600 sh tools/play.sh quarrel C:/folder [snaps=8]      FLAGS=--headless for the numbers alone      Owner: Ross

func play() -> void:
	Save.began = true
	var S: Dictionary = Data.table("spawns").quarrel_millbrook
	var c := Vector3(S.x, 0, S.z)
	_be("warrior", 4, false, "common")
	await tp(c.x + 13.0, c.z - 6.5, c.x, c.z)
	Combat.lay(Combat.hero, {"id": "straw", "undying": true, "hidden": true})
	Mobs.lawless = false
	await secs(2.0)
	var L: Array = Camps.places("quarrel_millbrook").map(func(p: Dictionary) -> Mob: return p.mob)
	if not want(L.all(func(m: Mob) -> bool: return m != null and not m.dead), "both are there"): return
	var turns := 0
	var was := -1
	var far := 0.0
	var near := 99.0
	var apart_ := 0.0
	var pics := 0
	for i in roundi(40.0 / F):
		await step()
		var q: Dictionary = L[0].spot_.rival
		if int(q.turn) != was: turns += 1
		was = int(q.turn)
		for m: Mob in L: far = maxf(far, m.flat(c))
		near = minf(near, L[0].flat(L[1].at))
		apart_ = maxf(apart_, L[0].flat(L[1].at))
		if pics < int(Main.args.get("snaps", "0")) and i % 14 == 7 and i > 60:
			pics += 1
			await pic("quarrel_%d" % pics)
	say("40 s: %d turns, %.1f to %.1f m between them, never more than %.1f m from the middle; %s" % [turns, near, apart_, far, ", ".join(L.map(func(m: Mob) -> String: return "%s %s %d of %d" % [m.name, m.st, m.hp, m.hp_max]))])
	want(turns > 8 and far < 4.0 and near > 0.8, "they quarrel and keep to their place")
	want(L.all(func(m: Mob) -> bool: return m.hp >= m.hp_max and m.st == "calm"), "nobody is hurt and nobody has seen him")
	var t := 0.0
	hold("forward")
	while t < 12.0 and L.all(func(m: Mob) -> bool: return m.st == "calm"):
		look_at_(c.x, c.z)
		await step()
		t += F
	let("forward")
	say("seen after %.1f s at %.1f and %.1f m: %s, %s" % [t, L[0].flat(hero().at), L[1].flat(hero().at), L[0].st, L[1].st])
	await secs(4.0)
	say("four seconds later: %s, %s" % [L[0].st, L[1].st])
	want(L.filter(func(m: Mob) -> bool: return m.st == "fight").size() == 1, "one comes, the other lets him be")
	if int(Main.args.get("snaps", "0")): await pic("seen")
	var m: Mob = L[0] if L[0].st == "fight" else L[1]
	var o: Mob = L[1] if m == L[0] else L[0]
	Combat.harm(Combat.hero, m, m.hp_max * 3.0)
	await secs(1.0)
	var u: Vector3 = (hero().at - c).normalized() * 30.0
	await tp(c.x + u.x, c.z + u.z, c.x, c.z)
	await secs(8.0)
	say("the first is %s; the other is %s, %.1f m from its place" % ["dead" if m.dead else m.st, o.st, o.flat(o.home)])
	want(m.dead and not o.dead and o.st in ["calm", "home"], "the one left behind lives on")
