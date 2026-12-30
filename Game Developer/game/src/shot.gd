extends Bot
## Pictures from the command line, for whoever wants to see one thing now:
##     sh tools/run.sh looks="a:0,0,45,10/b:start/c:house,90" out=C:/folder clock=20 world=snow        name:x,z[,way he looks and the eye behind him, degrees[,how high the eye looks[,how far off]]], or a place's name instead of x,z
##     sh tools/run.sh play="tp 0,0; hold forward; secs 1; act jump; secs 0.2; snap up; foe wolf 4; strip blow 8,3; open bag; snap bag" out=C:/folder
## In play= : tp x,z | go x,z | look degrees | hold act | let act | act act | key K | secs s | foe kind metres [metres to his left] [still] | foes (what each is about) | clear | fight secs well (or mash, stand) | aim secs | skill stroke | wield weapon shield away | give thing n | open board | shut | say words | snap name | strip name pictures,frames between | side 1.6,0.3,3.6 (the pictures are taken from beside him: Bot.side; side off) | tell | hud off | hub hearthglade (or somebody's id: he stands before him) | quest sb_drops [ready, done, or the number of a task]
## W= and H= the size, hud=0 nothing on the glass, theme= and clock= as ever.

func play() -> void:
	Save.began = true
	if Main.args.get("hud") == "0": Ui.it.hud.unseen = true
	if out == "": out = ProjectSettings.globalize_path("user://")
	if Main.args.has("looks"):
		for q: String in str(Main.args.looks).split("/", false): await one(q)
	for q: String in str(Main.args.get("play", "")).split(";", false): await do(q.strip_edges())
	if Main.args.has("shot"): await pic(str(Main.args.shot))

func one(q: String) -> void:
	var n := q.get_slice(":", 0)
	var a := Array(q.get_slice(":", 1).split(","))
	if not str(a[0]).is_valid_float():
		var s := World.spot(a.pop_front())
		if a.is_empty(): a = [rad_to_deg(World.turn(q.get_slice(":", 1)))]
		a = [s.x, s.z] + a
	await tp(float(a[0]), float(a[1]))
	if a.size() > 2:
		main.view.yaw = deg_to_rad(float(a[2]))
		hero().yaw = main.view.yaw
	if a.size() > 3: main.view.pitch = deg_to_rad(float(a[3]))
	if a.size() > 4:
		main.view.want = float(a[4])
		main.view.far = main.view.want
	real = true
	await secs(1.2)
	real = false
	await pic(n)
	say("%s: %.0f, %.0f, %s" % [n, hero().at.x, hero().at.z, World.zone(hero().at.x, hero().at.z).get("say", World.kind)])

func do(q: String) -> void:
	var w := q.split(" ", false)
	if w.is_empty(): return
	var x := w[1] if w.size() > 1 else ""
	match w[0]:
		"tp": await tp(float(x.get_slice(",", 0)), float(x.get_slice(",", 1)))
		"go": want(await go(float(x.get_slice(",", 0)), float(x.get_slice(",", 1))), "he comes there")
		"look": main.view.yaw = deg_to_rad(float(x))
		"hold": hold(x)
		"let": let(x)
		"act": act(x)
		"key": tap(OS.find_keycode_from_string(x))
		"secs":
			real = true
			await secs(float(x))
			real = false
		"foe":
			var f := Vector3(sin(main.view.yaw), 0, cos(main.view.yaw))
			var left := float(w[3]) if w.size() > 3 and w[3].is_valid_float() else 0.0
			Foes.add(x, hero().at + f * float(w[2] if w.size() > 2 else "4") + Vector3(f.z, 0, -f.x) * left, {"yaw": main.view.yaw + PI, "still": w[-1] == "still"})
		"foes": for b in Foes.list: say("%s: %s, health %.0f, %.1f m from him, %.1f m/s, guard %.1f" % [b.name_, b.st if b.alive else "dead", b.hp, b.d, b.v, maxf(0.0, b.up)])
		"clear": Foes.clear()
		"fight":
			real = Main.args.has("out")
			say("fight: %s %s" % [await fight(float(x), w[2] if w.size() > 2 else "well"), Fight.tally])
			real = false
		"aim": await aim(float(x))
		"skill": Fight.skill(x)
		"side": side = [] if x == "off" else Array(x.split_floats(","))
		"tell":
			var h := hero()
			say("he is at %.2f, %.2f, %.2f, %.2f m/s, doing %s, health %.0f, breath %.0f, the eye %.2f off" % [h.at.x, h.at.y, h.at.z, Vector2(h.v.x, h.v.z).length(), h.one.get("name", h.clip), h.hp, h.breath, main.view.got])
		"wield": hero().wield(x, w[2] if w.size() > 2 and w[2] != "away" else "", w[-1] == "away")
		"give": Bag.give({"it": x}, int(w[2]) if w.size() > 2 else 1, false)
		"open": Ui.open(x)
		"shut": Ui.close()
		"say": Ui.say(q.trim_prefix("say "))
		"hub":      # hub <id of a hub, or of one of the people>: he stands there (Dale)
			Folk.to(x)
			await secs(1.0)
		"quest": Quests.test(x, w[2] if w.size() > 2 else "")
		"hud": Ui.it.hud.unseen = x == "off"
		"snap": await pic(x)
		"strip": await strip(x, int(w[2].get_slice(",", 0)), int(w[2].get_slice(",", 1)))
		_: say("!! shot.gd does not know '%s'" % q)

## A row of pictures, so many frames of 1/30 s between them, four in a line: how something moves.
func strip(n: String, many: int, between: int) -> void:
	real = true
	var all: Array[Image] = []
	for i in many:
		_aside()
		await RenderingServer.frame_post_draw
		all.append(get_viewport().get_texture().get_image())
		await step(maxi(1, between))
	real = false
	var s := all[0].get_size()
	var im := Image.create_empty(s.x * mini(4, many), s.y * ceili(many / 4.0), false, all[0].get_format())
	for i in many: im.blit_rect(all[i], Rect2i(Vector2i.ZERO, s), Vector2i(i % 4 * s.x, i / 4 * s.y))
	im.save_png(out.path_join(n + ".png"))
