extends Bot
## Pictures from the command line, for whoever wants to see one thing now:
##     sh tools/run.sh looks="a:0,0,45,10/b:start/c:house,90" out=C:/folder clock=20 world=snow        name:x,z[,way he looks and the eye behind him, degrees[,how high the eye looks[,how far off]]], or a place's name instead of x,z
##     sh tools/run.sh play="tp 0,0; hold forward; secs 1; act jump; secs 0.2; snap up; foe wolf 4; strip blow 8,3; open bag; snap bag" out=C:/folder
## In play= : tp x,z | go x,z | look degrees | hold act | let act | act act | key K | secs s | open board (or: board name) | shut | say words | snap name | strip name pictures,frames between | side 1.6,0.3,3.6 (the pictures are taken from beside him: Bot.side; side off) | tell | hud off | give thing n | hub hearthglade (or somebody's id: he stands before him) | quest sb_drops [ready, done, or the number of a task]
##   who he is: cls magician | him f hair 2 hair_colour 4 skin 3 face 1 (before lvl and gear) | lvl 40 | gear 40 epic [one] [flaming] (one: one hand and a shield, or a wand and an orb) | learn all | talent name points
##   the fight: dummy metres [metres to his left] [level] | target boar 6 (a mob so far before him, or `target dummy 6`, or `target near`, `target none`) | use w_cyclone [here|target] | attack | fight secs | rage n | mobs (what each is about) | clear
##   what falls: drop <common uncommon rare epic legendary> [n] [boss] (out of a body five metres before him; boss: one after the other, in a ring)
##   who lives here: mob wild_boar 8 [level] [elite] | boss skarn [metres] (he stands at the edge of its lair; with metres: it comes before him where he is) | area dewdrop_glade (he is there) (Curt)
## W= and H= the size, hud=0 nothing on the glass, theme= and clock= as ever.

func play() -> void:
	Save.began = true
	if not Sheet.made: Sheet.make("Wanderer", str(Main.args.get("cls", "warrior")), {})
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
		"look":      # degrees, or `look target`: he and the eye turn to whom he has chosen, or to the nearest
			var to := Combat.target if Combat.target else Combat.nearest(90.0)
			for u in Mobs.list: if u.rank == "boss" and not u.dead and Combat.target == null: to = u
			main.view.yaw = atan2(to.at.x - hero().at.x, to.at.z - hero().at.z) if x == "target" and to else deg_to_rad(float(x))
			hero().yaw = main.view.yaw
		"hold": hold(x)
		"let": let(x)
		"act": act(x)
		"key": tap(OS.find_keycode_from_string(x))
		"secs":
			real = true
			await secs(float(x))
			real = false
		"cls": Sheet.make(Sheet.name, x, Sheet.look)
		"him":
			var L := {"sex": x if x else "m"}
			for k in range(2, w.size() - 1, 2): L[w[k]] = int(w[k + 1])
			Sheet.make(Sheet.name, Sheet.cls, L)
		"lvl": Sheet.set_level(int(x))
		"gear": Sheet.outfit(int(x), w[2] if w.size() > 2 else "common", not "one" in w, w[-1] if w[-1] in ["flaming", "frozen", "thundering"] else "")
		"learn": Sheet.learn_all()
		"talent":
			Sheet.points[x] = int(w[2]) if w.size() > 2 else 1
			Sheet._talents()
		"dummy": Combat.dummy(_before(float(x), float(w[2]) if w.size() > 2 else 0.0), int(w[3]) if w.size() > 3 else Sheet.level)
		"target":
			if x == "none": Combat.aim_at(null)
			elif x == "near": Combat.aim_at(Combat.nearest(60.0))
			else:
				var p := _before(float(w[2]) if w.size() > 2 else 6.0, float(w[3]) if w.size() > 3 else 0.0)
				var u := Combat.dummy(p, Sheet.level) if x == "dummy" else Mobs.spawn(x, p, Sheet.level)
				if u: Combat.aim_at(u)
				else: say("!! no mob '%s'" % x)
		"use":
			var at: Variant = null
			if w.size() > 2 and w[2] == "here": at = hero().at
			elif w.size() > 2 and w[2] == "target" and Combat.target: at = Combat.target.at
			if not Combat.use(x, at): say("he could not use %s: %s" % [x, Combat.ready(x).why])
		"attack": Combat.attack(true)
		"rage": Combat.gain(float(x))
		"fight":
			real = Main.args.has("out")
			say("fight: %s" % str(await fight(float(x))))
			real = false
		"mobs": for u in Mobs.list + Combat.others: say("%s: level %d, health %.0f of %.0f, %.1f m from him%s" % [u.name if u.name else u.id, u.level, u.hp, u.hp_max, u.far(Combat.hero), ", dead" if u.dead else ""])
		"weather": World.set_weather(x, true)
		"hour": World.at_hour(float(x))
		"clear":
			Mobs.clear()
			for u in Combat.others.duplicate(): if u.has_method("gone"): u.call("gone")
		"fx": Fx.tried(x, _before(float(w[2]) if w.size() > 2 else 8.0, float(w[3]) if w.size() > 3 else 0.0))      # fx <id> [metres] [so far to his left]: an effect by itself; mark_ring and the like too (Stan)
		"drop": Drops.lay(_before(5.0, 0.0 if "boss" in w else 1.8), Drops.some(x, int(w[2]) if w.size() > 2 else 1), "boss" in w)
		"side": side = [] if x == "off" else Array(x.split_floats(","))
		"mob":      # mob <id> <metres> [level] [elite]; boss <id> [metres]; area <id>: he stands among them (Curt)
			if Trial.mob(x, float(w[2]) if w.size() > 2 else 8.0, int(w[3]) if w.size() > 3 else 0, w[4] if w.size() > 4 else "") == null: say("!! no mob '%s'" % x)
		"boss": if Trial.boss(x, float(w[2]) if w.size() > 2 else 0.0) == null: say("!! no boss '%s'" % x)
		"area":
			if not Trial.area(x): say("!! no area '%s'" % x)
			await secs(1.0)
		"tell":
			var h := hero()
			say("%s: at %.2f, %.2f, %.2f, %.2f m/s, doing %s, health %.0f, %s %.0f, the eye %.2f off" % [Sheet.about(), h.at.x, h.at.y, h.at.z, Vector2(h.v.x, h.v.z).length(), h.one.get("deed", h.one.get("name", h.clip)), h.hp, Combat.hero.power_kind, Combat.hero.power, main.view.got])
		"give": Sheet.give(Items.make(x), int(w[2]) if w.size() > 2 else 1)
		"open", "board": Ui.open(x)
		"shut": Ui.close()
		"say": Ui.say(q.trim_prefix("say "))
		"ride":      # ride mount_moonstag | ride off
			if x == "off": Mounts.off()
			else:
				Mounts.owned[x] = true
				Mounts.mount(x)
		"hub":      # hub <id of a hub, or of one of the people>: he stands there (Dale)
			Folk.to(x)
			await secs(1.0)
		"quest": Quests.test(x, w[2] if w.size() > 2 else "")
		"hud": Ui.it.hud.unseen = x == "off"
		"snap": await pic(x)
		"strip": await strip(x, int(w[2].get_slice(",", 0)), int(w[2].get_slice(",", 1)))
		_: say("!! shot.gd does not know '%s'" % q)

## A place so far before him, so far to his left, on the ground.
func _before(m: float, left := 0.0) -> Vector3:
	var f := Vector3(sin(main.view.yaw), 0, cos(main.view.yaw))
	var p := hero().at + f * m + Vector3(f.z, 0, -f.x) * left
	return Vector3(p.x, World.floor_at(p.x, p.z, hero().at.y + 2.0), p.z)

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
