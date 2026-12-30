extends Bot
## Everyone who fights from afar harms one who stands at its full reach: each kind (archers, casters) stands off as far as it likes to, he does nothing, and its plain shot must reach him from there. Once none of them shot from beyond 14 metres, and whoever stood at 19 felled them unhurt.
## sh tools/play.sh afar C:/folder [who=forest_sprite,siren]        Owner: Norm.

const WAITS := 12.0

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.lawless = true
	var c := World.spot("start")
	await tp(c.x, c.z)
	Sheet.make("Straw", "warrior", {})
	var who: Array = Data.table("minds").keys().filter(func(k: String) -> bool: return not k.begins_with("_") and not Mobs.is_boss(k) and Mobs.kind(k).way in ["ranged", "caster"])
	if Main.args.has("who"): who = str(Main.args.who).split(",")
	var well := 0
	for id: String in who:
		Mobs.clear()
		Lies.clear()
		var h := Combat.hero
		var K := Mobs.kind(id)
		Sheet.set_level(Trial.level_of(id))
		h.auras.clear()
		Combat.lay(h, {"id": "straw", "undying": true, "hidden": true})
		var p := _open(float(K.range) + float(K.r) + h.r - 0.4)
		if p == Vector3.INF:
			say("!! %s: no open place to stand %.0f m off" % [id, K.range])
			continue
		var m := Mobs.spawn(id, p, Trial.level_of(id)) as Mob
		await step(2)
		var first := [INF, "", 0.0]
		var n := [0]
		var count := func(a: Unit, b: Unit, x: float, how: Dictionary) -> void:
			if a != m or b != h or x <= 0.0: return
			n[0] += 1
			if n[0] == 1:
				first[0] = m.d
				first[1] = how.id
				first[2] = x / h.hp_max
		Bus.it.hit.connect(count)
		Combat.harm(h, m, 1.0, {"id": "swing", "sure": true})      # it is awake
		var t := 0.0
		while t < WAITS:
			await step()
			t += F
			h.hp = h.hp_max
			h.dead = false
		Bus.it.hit.disconnect(count)
		if n[0] == 0: say("!! %s stands %.0f m off and never harms him in %.0f s" % [id, m.d, WAITS])
		elif first[0] < float(K.range) - 3.0: say("!! %s harms him only when it is %.1f m off (%s); it stands off at %.0f" % [id, first[0], first[1], K.range])
		else:
			well += 1
			say("%-18s from %4.1f m: %s, %.0f %% of his health; %d blows in %.0f s" % [id, first[0], first[1], first[2] * 100.0, n[0], WAITS])
	Mobs.clear()
	say("%d of %d reach him" % [well, who.size()])

## A place so far from him with nothing between them.
func _open(metres: float) -> Vector3:
	var at := Combat.hero.at
	for i in 24:
		var a := TAU * i / 24.0
		var p := at + Vector3(sin(a), 0, cos(a)) * metres
		p.y = World.floor_at(p.x, p.z, World.height(p.x, p.z) + 0.5)
		if absf(p.y - at.y) < 2.5 and World.clear(p + Vector3(0, 1.0, 0), at + Vector3(0, 1.2, 0)) > 0.99: return p
	return Vector3.INF
