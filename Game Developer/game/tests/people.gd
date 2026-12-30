extends Bot
## ALL the people of Hearthglade and the first quests by the keys a player has: talk, take, gather, fell, hand in, wear, learn; then waystone, inn, charm, a mount, falling and rising, a save in the middle. Owner: Dale.
## sh tools/play.sh people C:/folder [cls=magician]      or: see=aurenhal (a picture of a hub, of each of its people, and what a frame of them costs)
## Where the land does not reach Hearthglade yet, all places are moved so that the hub lies on it (_bring_here). Mobs that are not there are felled by word (_fell).

## The houses, as long as main.gd does not start them itself (Chuck: docs/state/places.md); the people are set down anew on their floors.
func _houses() -> void:
	if is_instance_valid(Places.it): return
	say("(main.gd does not start the places: the test does)")
	Places.start(main)
	Folk._root.queue_free()
	Folk.start(main)
	_built = true
var _built := false
func _process(dt: float) -> void: if _built: Places.tick(dt, View.cam.global_position)

func play() -> void:
	Save.began = true
	_houses()
	Sheet.make("Testling", str(Main.args.get("cls", "warrior")), {})
	if Main.args.get("only", "") == "mounts":
		await _mounts_heard()
		return
	if Main.args.has("see"):
		await _see(str(Main.args.see))
		return
	Folk.to("hearthglade")
	await step(4)
	if dist(Zones.one("hearthglade").x, Zones.one("hearthglade").z) > 20.0: _bring_here("hearthglade", Vector2(60, 40))
	Folk.to("hearthglade")
	await secs(3.0)
	for q in Folk.list: say("%s '%s' %s %.1f m, high %.2f" % [q.id, q.mark, "grey" if q.dim else "", q.d, q.at.y])
	want(Folk.list.size() >= 7, "the people of the camp are there (%d)" % Folk.list.size())
	want(Folk.people["maela"].mark == "!", "Maela has something to say")
	await pic("hub")
	await _first_quests()

func _see(hub: String) -> void:
	var h := Zones.one(hub)
	Folk.to(hub)
	await step(4)
	if dist(h.x, h.z) > 20.0: _bring_here(hub, Vector2(60, 40))
	Sheet.set_level(int(Main.args.get("lvl", "20")))
	Folk.to(hub)
	await secs(4.0)
	var t := Time.get_ticks_usec()
	for i in 60: Folk.tick(F)
	say("%d of them near; a frame of Folk: %.2f ms" % [Folk.list.size(), (Time.get_ticks_usec() - t) / 60000.0])
	await pic(hub)
	var all: Array[Image] = []
	var who: Array = Folk.people.values().filter(func(p: Person) -> bool: return p.row.hub == hub)
	var from := int(Main.args.get("from", "0"))
	for p: Person in who.slice(from, from + 20):
		p.set_home(p.at, p.home_yaw)
		await tp(p.at.x + sin(p.yaw) * 3.0, p.at.z + cos(p.yaw) * 3.0, p.at.x, p.at.z)
		hero().place(Vector3(hero().at.x, p.at.y, hero().at.z), hero().yaw)      # on his floor, if he stands on a deck
		main.view.want = 0.9
		main.view.far = 0.9
		hero().visible = false
		await secs(1.4)
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		all.append(im.get_region(Rect2i(300, 60, 360, 400)))
	var s := Image.create_empty(360 * 5, 400 * ceili(all.size() / 5.0), false, all[0].get_format())
	for i in all.size(): s.blit_rect(all[i], Rect2i(0, 0, 360, 400), Vector2i(i % 5 * 360, i / 5 * 400))
	s.save_png(out.path_join("people_%s_%d.png" % [hub, from]))

func _bring_here(hub: String, to: Vector2) -> void:
	var h := Zones.one(hub)
	var by := Vector2(to.x - float(h.x), to.y - float(h.z))
	say("(the land ends before %s: all places are moved by %s)" % [hub, str(by)])
	for q: Dictionary in Zones.zones() + Zones.hubs() + Zones.areas() + (Data.table("npcs").people as Array) + (Data.table("npcs").waystones as Dictionary).values() + (Data.table("quests").places as Dictionary).values():
		q.x = float(q.x) + by.x
		q.z = float(q.z) + by.y
	Folk._root.queue_free()
	Finds._spots = []
	for s: Dictionary in Finds.spots():
		s.x = float(s.x) + by.x
		s.z = float(s.z) + by.y
	Folk.start(main)

## He goes to somebody and speaks with him by the key.
func _to(who: String) -> bool:
	if not Folk.people.has(who): return want(false, "%s lives" % who)
	var p: Person = Folk.people[who]
	if dist(p.at.x, p.at.z) > 30.0: await tp(p.at.x + 6.0, p.at.z + 3.0)
	await go(p.at.x, p.at.z, 2.0, 15.0)
	look_at_(p.at.x, p.at.z)
	hold("forward")
	await step(2)
	let("forward")
	await step(4)
	if Folk.near().get("id", "") != who: Folk.speak(who)
	else: act("use")
	await step(6)
	return want(Ui.panel != "", "%s speaks (%s)" % [who, Ui.panel])

func _fell(mob: String, n: int, l := 1) -> void:
	for i in n:
		var u := Unit.new()
		u.id = mob
		u.name = mob
		u.foe = true
		u.level = l
		u.at = Vector3(Quests.homes([mob])[0].x, 0, Quests.homes([mob])[0].z)
		Bus.it.felled.emit(u, Combat.hero)
	await step(2)

## One of Curt's, met where it lives and fought with the blade: it must count for the quest that asks for it.
func _fights(mob: String) -> void:
	var camp := Zones.one("dewdrop_glade")
	await tp(camp.x, camp.z)
	await secs(2.0)
	var l := Mobs.list.filter(func(u: Unit) -> bool: return u.id == mob and not u.dead)
	if not want(not l.is_empty(), "some %s live in the glade (%d)" % [mob, l.size()]): return
	l.sort_custom(func(a: Unit, b: Unit) -> bool: return dist(a.at.x, a.at.z) < dist(b.at.x, b.at.z))
	var u: Unit = l[0]
	var had := int(Quests.entry("sb_drops").counts[0])
	await tp(u.at.x + 5.0, u.at.z)
	Combat.aim_at(u)
	Combat.attack(true)
	var t := 0.0
	while not u.dead and not hero().down and t < 45.0:
		if dist(u.at.x, u.at.z) > 1.8: await go(u.at.x, u.at.z, 1.6, 3.0)
		look_at_(u.at.x, u.at.z)
		await secs(0.25)
		t += 0.25
	want(u.dead, "he fells it himself (%s, he has %d of %d left)" % [u.name, int(Combat.hero.hp), int(Combat.hero.hp_max)])
	await step(4)
	want(int(Quests.entry("sb_drops").counts[0]) > had, "and the quest counts it")
	await pic("felled")

## Presses the first of these words that stands on the board.
func _choose(words: Array) -> bool:
	for i in 40:      # the words may still be running in
		var l := _buttons()
		for w: String in words:
			for b: Button in l:
				if not w in _words_of(b): continue
				if b.disabled:      # he must say first which piece he will have
					var pick := l.filter(func(q: Button) -> bool: return q.has_meta("pick"))
					if pick.is_empty(): continue
					await _press(pick[0])
				if b.disabled: continue
				await _press(b)
				return true
		await step(2)
	return want(false, "one may choose %s: there is %s on '%s'" % [str(words), str(_choices()), Ui.panel])

const TAKE := ["I will do it", "I'll do it"]
const GIVE := ["Thank you", "(common)", "(uncommon)", "(rare)"]

func _shut() -> void:
	for i in 6:
		if Ui.panel == "": return
		Ui.shut()
		await step(4)

func _is(id: String, s: String) -> bool: return want(Quests.state(id) == s, "%s is %s (%s)" % [id, s, Quests.state(id)])

func _hand_in(id: String) -> void:
	_is(id, "ready")
	var had := Sheet.coins
	var xp := Sheet.level * 100000 + Sheet.xp
	await _to(Quests.ender(id))
	await _choose(GIVE)
	_is(id, "done")
	want(Sheet.level * 100000 + Sheet.xp > xp and Sheet.coins >= had, "it was worth it: level %d, %d xp, %d coins" % [Sheet.level, Sheet.xp, Sheet.coins])

func _first_quests() -> void:
	# a word
	await _to("maela")
	await pic("talk")
	await _choose(TAKE)
	await _shut()
	_is("sb_awake", "ready")
	await _hand_in("sb_awake")
	# fell: the next is offered in the same breath
	await _choose(TAKE)
	_is("sb_drops", "taken")
	await _shut()
	await _fights("green_slime")
	await _fell("green_slime", 3 - int(Quests.entry("sb_drops").counts[0]))
	want(int(Quests.entry("sb_drops").get("counts", [0])[0]) == 3, "three of five")
	# herbs
	await _to("maela")
	await _choose(TAKE)
	await _shut()
	_is("sb_dew", "taken")
	var g := Zones.one("dewdrop_glade")
	want(Finds._things.size() >= 5, "dewcups grow in the glade (%d)" % Finds._things.size())
	var got := 0
	for t: Dictionary in Finds._things.duplicate():
		if Quests.state("sb_dew") != "taken": break
		if dist(t.at.x, t.at.z) > 25.0: await tp(t.at.x + 4.0, t.at.z + 3.0)
		await until(func() -> bool: return Finds._nodes.has(t.id), 2.0)
		await go(t.at.x, t.at.z, 1.2, 12.0)
		if got == 0:
			await step(12)
			await pic("dewcup")
		await until(func() -> bool: return Folk.near().get("kind", "") == "thing", 1.0)
		act("use")
		await secs(0.9)
		got += 1
		if got == 2:      # saved in the middle, gone on with
			want(Save.write(5), "the game is saved")
			var was := JSON.stringify([Quests.log, Quests.done])
			await _fell("green_slime", 2)
			_is("sb_drops", "ready")
			want(Save.read(5), "and opened")
			want(JSON.stringify([Quests.log, Quests.done]) == was, "the quests are as they were")
			await secs(0.5)
			await tp(t.at.x, t.at.z)
	_is("sb_dew", "ready")
	await _fell("green_slime", 2)
	await _hand_in("sb_dew")
	await _shut()
	await _hand_in("sb_drops")
	await _choose(TAKE)
	_is("sb_dress", "taken")
	await _shut()
	var boots := range(Sheet.BAG).filter(func(b: int) -> bool: return not Sheet.bag[b].is_empty() and Sheet.bag[b].item.slot == "feet" and Sheet.why_not(Sheet.bag[b].item) == "")      # a slime may have dropped a pair that is not for him
	if want(not boots.is_empty(), "Odrin's boots are in his bag"): want(Sheet.wear(boots[0]) == "", "he puts the boots on")
	await _hand_in("sb_dress")
	# learn, and a talent
	if Sheet.level < 2: Sheet.gain_xp(Rules.xp_to(1) - Sheet.xp)
	await _shut()
	await _to("odrin")
	for i in 3:
		if Quests.state("sb_teacher") == "taken": break
		await _choose(TAKE)
	_is("sb_teacher", "taken")
	await _shut()
	var who := Quests.ender("sb_teacher")
	await _to(who)
	await pic("trainer")
	for i in 3: if Ui.panel != "trainer": await _choose(["Teach me", "Something else", "I am on my way", "Not now"])
	await step(4)
	await pic("skills")
	say("he has %d coins; %s" % [Sheet.coins, str(Sheet.can_learn(8).slice(0, 4))])
	var first: Dictionary = Sheet.can_learn(8)[0]
	want(first.ok, "he can learn something now: %s %s" % [first.id, first.why])
	if Ui.panel == "trainer": want(Sheet.learn(first.id, int(first.rank)) == "", "he learns")
	else: await _choose(["rank"])
	await _shut()
	await _hand_in("sb_teacher")
	await _choose(TAKE)
	_is("sb_talent", "taken")
	await _shut()
	for t: String in Talents.rows(): if Sheet.points_free() > 0: Sheet.put_talent(t)
	await _hand_in("sb_talent")
	await _shut()
	await _places()

# ---------------------------------------------------------------- the inn, the stones, the charm, a mount, falling

func _places() -> void:
	var stone := Stones.spot("hearthglade")
	await tp(stone.x + 7.0, stone.z + 5.0, stone.x, stone.z)
	await secs(1.5)
	await pic("stone")
	await go(stone.x, stone.z, 2.8, 8.0)
	want(Folk.near().get("kind", "") == "waystone", "the waystone answers (%s)" % str(Folk.near().get("do", "")))
	Stones.known["millbrook"] = true
	Folk.travel("millbrook")
	await secs(0.55)
	await pic("travel")
	await secs(1.6)
	var to := Stones.spot("millbrook")
	want(hero().fixed == null and Ui.it.curtain.color.a < 0.05, "he is his own again after the journey")
	say("he stands %.1f m from Millbrook's stone (the land may end before it)" % dist(to.x, to.z))
	Folk.home()
	await secs(1.0)
	want(not Combat.hero.cast.is_empty(), "the charm is being cast")
	hold("forward")
	await secs(0.6)
	let("forward")
	want(Combat.hero.cast.is_empty() and Folk.charm().left == 0.0, "moving breaks it off")
	await secs(0.8)
	Folk.home()
	await secs(7.2)
	to = Stones.spot("hearthglade")
	want(dist(to.x, to.z) < 6.0 and Folk.charm().left > 590.0, "it brings him home (%.1f m), and sleeps %.0f s" % [dist(to.x, to.z), Folk.charm().left])
	# a mount
	Folk.mount()
	await secs(1.6)
	want(Folk.riding() == "", "without one he does not ride")
	Mounts.owned["mount_moonstag"] = true
	Folk.mount()
	await secs(1.6)
	want(Folk.riding() == "mount_moonstag", "he rides")
	main.view.yaw += 2.4
	hold("forward")
	await secs(1.0)
	var a := hero().at
	await secs(1.0)
	say("%.1f m/s" % Vector2(hero().at.x - a.x, hero().at.z - a.z).length())
	await pic("ride")
	side = [1.4, 0.2, 5.0]
	await pic("ride_side")
	side = []
	act("jump")
	await secs(0.3)
	await pic("ride_jump")
	await secs(1.0)
	let("forward")
	await secs(0.6)
	Folk.mount()
	await secs(0.3)
	want(Folk.riding() == "" and hero().fixed == null, "and gets off")
	await _mounts_heard()
	# falling
	Combat.fell(Combat.hero, null)
	await secs(1.0)
	want(not Folk.rises().is_empty(), "fallen: he will rise at %s in %.0f s" % [Folk.rises().get("name", "?"), Folk.rises().get("in", 0.0)])
	if Main.args.has("wait"): await secs(8.0)      # by himself; else he does not wait for it
	else: Folk.rise()
	await secs(0.5)
	want(not hero().down and dist(to.x, to.z) < 6.0, "he has risen at the stone (%.1f m)" % dist(to.x, to.z))
	await _shut()
	await _trade()

## Each of the three calls as he gets on, is heard walking, says something standing, and the wyrm beats its wings in a jump.
func _mounts_heard() -> void:
	var field := Zones.one("dewdrop_glade")      # in the open: the camp has fences
	await tp(field.x, field.z)
	Mobs.peace = true
	for id: String in Mounts.ALL:
		Mounts.owned[id] = true
		await secs(0.5)
		Snd.heard.clear()
		Folk.mount(id)
		await until(func() -> bool: return Folk.riding() == id, 2.0)
		if not want(Folk.riding() == id, "he rides %s" % id): continue
		var leant := 0.0      # it rears as it calls, and he with it, as the whole seat does
		var off := 0.0
		for i in int(1.3 / F):
			await step()
			var up: Vector3 = hero().fig.global_basis.y.normalized()
			leant = maxf(leant, rad_to_deg(up.angle_to(Vector3.UP)))
			off = maxf(off, rad_to_deg(up.angle_to(Mounts.seat_now().basis.y.normalized())))
			if Main.args.has("course"): say("%s %d %s: he %.0f, the seat %.0f" % [id.substr(6), i, Mounts._gait, rad_to_deg(up.angle_to(Vector3.UP)), rad_to_deg(Mounts.seat_now().basis.y.normalized().angle_to(Vector3.UP))])
			if i == int(0.45 / F):
				side = [1.6, 0.2, 7.0]
				await pic("rears_" + id)
				side = []
		want(leant > 2.0 and off < 1.0, "it rears, and he leans with its back (%.0f degrees, never more than %.0f from the seat)" % [leant, off])
		Mounts._still = 0.2      # it would be a while
		await secs(0.6)
		want(hero().fig.global_basis.y.normalized().angle_to(Vector3.UP) < 0.25, "and sits upright again")
		hold("forward")
		await secs(1.2)
		var was: float = Mounts._anim.current_animation_position if Mounts._anim else 0.0
		await step(3)
		want(Mounts._anim == null or Mounts._anim.is_playing() and Mounts._anim.current_animation_position != was, "its legs go on after the first stride (%s, x%.2f)" % [Mounts._gait, Mounts._anim.speed_scale if Mounts._anim else 0.0])
		side = [1.6, 0.2, 7.0]
		await pic("run_" + id)
		side = []
		act("jump")
		await secs(1.2)
		let("forward")
		await secs(0.4)
		side = [1.6, 0.2, 7.0]
		await pic("on_" + id)
		side = []
		var l: Array = ["_call", "_idle", "_step"] + (["_wing"] if id == "mount_starwyrm" else [])
		var none := l.filter(func(q: String) -> bool: return not id + q in Snd.heard or not Snd.has(id + q))
		want(none.is_empty(), "and it is heard: %s, %d steps%s" % [", ".join(l), Snd.heard.count(id + "_step"), "" if none.is_empty() else ", but not " + str(none)])
		if id != "mount_starwyrm": want(not "mount_starwyrm_wing" in Snd.heard, "no wings on it")
		Folk.mount()
		await secs(0.3)
	Mobs.peace = false
	Folk.to("hearthglade")
	await secs(0.5)

# ---------------------------------------------------------------- a stall, the inn, a bounty, a chest, an herb

func _trade() -> void:
	Sheet.set_level(20)
	Sheet.gain_coins(5000)
	await _to("pim")
	await _choose(["Show me"])
	await step(6)
	want(Ui.panel == "shop" and not Trade.now.is_empty() and Trade.now.sells.size() > 3, "the stall is open: %s" % str(Trade.now.get("sells", []).map(func(w: Dictionary) -> String: return "%s %d %s" % [w.item.id, w.cost, w.why])))
	await pic("stall")
	var had := Sheet.coins
	want(Trade.buy(0, 2) == "" and Sheet.coins < had, "he buys two potions")
	await _shut()
	Stones.bound = "millbrook"
	await _to("dovey")
	if Ui.panel == "quest" or "Not now" in str(_choices()): await _choose(["Not now"])
	await _choose(["Let this be my home"])
	want(Stones.bound == "hearthglade", "the inn is his home")
	await _shut()
	await _to("odrin")
	for i in 4: if "Not now" in str(_choices()): await _choose(["Not now"])
	await _choose(["What is on the board"])
	await pic("board")
	await _choose(["Bounty:"])
	await _choose(TAKE)
	await _shut()
	var b := Quests.log.filter(func(q: Dictionary) -> bool: return q.id.begins_with("b."))
	if want(b.size() == 1, "he has taken a bounty"):
		Quests.test(b[0].id, "ready")
		await _to("odrin")
		await _choose(GIVE)
		want(Quests.entry(b[0].id).is_empty(), "and handed it in")
	await _shut()
	# what lies about: made here before him, whatever the land is like
	var h := hero()
	var f := Vector3(sin(main.view.yaw), 0, cos(main.view.yaw))
	var side_ := Vector3(-f.z, 0, f.x)
	var i := 0
	for l: String in ["flower", "mushroom", "crystal", "herb", "page", "tablet", "wisp", "lantern", "keg", "box", "chest"]:
		Finds._make("show %s" % l, h.at + f * (4.5 if i % 2 else 3.2) + side_ * (i - 5) * 0.75, {"looks": l, "glow": "#8affb0" if l == "herb" else "#ffe08a" if l == "chest" else "#9ad8ff"}, {})
		i += 1
	hero().visible = false
	await secs(0.6)
	await pic("finds")
	hero().visible = true
	for l: String in Finds._nodes.keys(): if l.begins_with("show "): Finds._lose(l)
	for k: String in ["chest", "herb"]:
		var s: Array = Finds.spots().filter(func(q: Dictionary) -> bool: return q.kind == k and Finds._good(float(q.x), float(q.z)))
		s.sort_custom(func(a: Dictionary, c: Dictionary) -> bool: return dist(a.x, a.z) < dist(c.x, c.z))
		if not want(not s.is_empty(), "there is a %s on the land" % k): continue
		say("the nearest %s: %s, %.0f m from the camp" % [k, s[0].id, dist(s[0].x, s[0].z)])
		await tp(float(s[0].x) + 5.0, float(s[0].z))
		await secs(0.6)
		await go(float(s[0].x), float(s[0].z), 1.3, 8.0)
		await until(func() -> bool: return Folk.near().get("kind", "") == k, 1.0)
		had = Sheet.coins
		act("use")
		await secs(1.0)
		want(not Finds._nodes.has(s[0].id), "the %s is his" % k)
		if k == "chest": want(Sheet.coins > had, "with coins in it (%d)" % (Sheet.coins - had))
	await _shut()

## The buttons one can see, by the hand of the glass; a row that draws its words itself keeps them in "words".
func _buttons() -> Array[Button]:
	var o: Array[Button] = []
	_gather(get_tree().root, o)
	return o
func _gather(n: Node, o: Array[Button]) -> void:
	if n is CanvasItem and not n.is_visible_in_tree(): return
	if n is Button and not n.is_queued_for_deletion(): o.append(n)
	for c in n.get_children(): _gather(c, o)
func _words_of(b: Button) -> String: return b.text if b.text else str(b.get_meta("words", ""))
func _choices() -> Array: return _buttons().map(_words_of).filter(func(w: String) -> bool: return w != "")
func _press(b: Button) -> void:
	var s := b.get_parent()
	while s and not s is ScrollContainer: s = s.get_parent()
	if s: (s as ScrollContainer).ensure_control_visible(b)
	await get_tree().process_frame
	click(b.get_global_rect().get_center())
	await step(8)
