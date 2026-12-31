extends Bot
## How his plain blows look, filmed as they go by the row in data/moves.json for what he holds.
##     W=1280 H=720 T=200 sh tools/play.sh cuts C:/folder arms=sword|axe|mace|greatsword|greataxe|greatmace|staff|wand [lvl=20] [sex=f] [secs=6] [view=game|side angle=1.15 off=5.2] [run=1] [low=1] [does=w_crushing_blow]
## Pictures f0000.jpg on, 60 a second; ffmpeg lays two films side by side. low=1: at something low; does: this ability instead of the plain blows.
## Owner: Roland, GD.

const D := 1.0 / 60.0

func play() -> void:
	Save.began = true
	Mobs.peace = true
	Camps.on = false
	Mobs.clear()
	var arms := str(Main.args.get("arms", "sword"))
	var mage := arms in ["staff", "wand"]
	if Main.args.has("sex"): Sheet.look = {"sex": str(Main.args.sex)}
	var s := World.spot("start")
	var lvl := int(Main.args.get("lvl", "20"))
	var two: bool = Hero.GRIPS[arms] in ["2h", "staff"]
	_be("magician" if mage else "warrior", lvl, two, "rare")
	Sheet.gear.weapon = Items.make("%s_%02d" % [arms, Items.tier_of(lvl)], "rare")
	Bus.it.worn.emit("weapon", Sheet.gear.weapon)
	await tp(s.x, s.z)
	await secs(0.6)
	want(Hero.it.arms == arms, "he holds what was asked for: %s" % Hero.it.arms)
	var d := dummy(8.0 if mage else 2.2, lvl, {"hp_max": 9.0e6}.merged({"tall": 0.8} if Main.args.has("low") else {}))
	Combat.aim_at(d)
	if str(Main.args.get("view", "game")) == "side": side = [float(Main.args.get("angle", "1.15")), 0.5, float(Main.args.get("off", "5.2")), 0.7 if not Main.args.has("off") else 0.0]
	await secs(0.6)
	var does := str(Main.args.get("does", ""))
	if does == "": Combat.attack(true)
	if Main.args.has("run"): hold("right")
	for i in roundi(float(Main.args.get("secs", "6")) / D):
		if does and i % 120 == 10:
			Does.waits = {}
			Combat.hero.power = Combat.hero.power_max
			Combat.use(does)
		if Main.args.has("run"):      # who he fights keeps before him
			var f := hero().at + Vector3(sin(hero().yaw), 0, cos(hero().yaw)) * 2.0
			d.at = Vector3(f.x, World.floor_at(f.x, f.z, hero().at.y + 2.0), f.z)
		Input.flush_buffered_events()
		main.hands.read(D)
		main.step(D)
		played += D
		await get_tree().process_frame
		_aside()
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(out.path_join("f%04d.jpg" % i), 0.92)
	Combat.attack(false)
	let("right")
