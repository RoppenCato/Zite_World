extends Bot
## The eye as far off as the wheel goes, in narrow places: four ways round in each of places=silk_cathedral,colossus_vault,throne_of_night,aurenhal; off=19.5, down=0.22 (how far it looks down). What stops it, and pictures: is he to be seen, and the head of whoever stands there?

func play() -> void:
	Save.began = true
	magician(60)
	Combat.lay(Combat.hero, {"id": "walker", "undying": true, "hidden": true})
	var V := main.view
	V.pitch = float(Main.args.get("down", 0.22))
	for n: String in str(Main.args.get("places", "silk_cathedral,colossus_vault,throne_of_night,aurenhal")).split(","):
		if World._spots.get(n, {}).get("kind", "") == "lair":
			var boss := ""
			for id: String in Data.table("bosses"): if Data.table("bosses")[id] is Dictionary and Data.table("bosses")[id].get("lair", "") == n: boss = id
			Mobs.clear()
			if boss:
				var b := Trial.boss(boss)
				var d := (hero().at - b.at).normalized() * (b.r + 7.0)
				hero().place(b.on_floor(atan2(d.x, d.z), b.r + 7.0), atan2(-d.x, -d.z))
				V.yaw = hero().yaw
			else:
				say("no boss is known to live in %s" % n)
				await tp(World.spot(n).x, World.spot(n).z)
		else: await tp(World.spot(n).x, World.spot(n).z)
		await secs(1.5)
		V.want = float(Main.args.get("off", 19.5))
		var way := V.yaw
		for i in 4:
			V.yaw = way + i * PI / 2.0
			await secs(1.6)
			say("%s, %d degrees round: the eye %.1f m off of %.1f" % [n, i * 90, V.got, V.want])
			await pic("%s_%d" % [n, i], true)
