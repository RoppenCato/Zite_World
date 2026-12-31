extends Bot
## Records what the running game sounds like, silently: each scene to its own folder (scene=mage60,boss does both in one run), the whole and its three parts (effects, world, music) as raw numbers, with a list of every sound that began. Then measure.py weighs it.
## Not the game's own test: it lies in the Sound Director's folder and is begun by tools/mix/record.sh. scene=camp, out= a folder, for= seconds, mine=1: with the levels of Sound Director/out/game/sounds instead of the game's.

var PARTS := ["Master", "Effects", "World", "Music"]
var tape := {}
var ears := {}
var list: FileAccess
var on := false
var t := 0.0
var _said := {}
var _most := 0
var _beds_at := 0.0
var _heard := {}
var keep := false            ## he does not fall
var turns := true

func play() -> void:
	Save.began = true
	real = true
	Snd.play("tap")
	Save.settings.sound = Snd.LEVELS.duplicate()
	Snd._volumes()
	if AudioServer.get_bus_index("Water") >= 0: PARTS.append("Water")
	if Main.args.has("mine"): _mine()
	for b: String in PARTS:
		var c := AudioEffectCapture.new()
		c.buffer_length = 2.0
		AudioServer.add_bus_effect(AudioServer.get_bus_index(b), c)
		ears[b] = c
	var all := str(Main.args.get("scene", "camp")).split(",")
	var secs_ := str(Main.args.get("for", "60")).split(",")
	for i in all.size():
		if has_method("_" + all[i]) or all[i].begins_with("boss_"): await _scene(all[i], float(secs_[mini(i, secs_.size() - 1)]))
		else: say("!! no scene " + all[i])

func _scene(s: String, long: float) -> void:
	var to := out.path_join(str(Main.args.get("as", "")) + s)
	DirAccess.make_dir_recursive_absolute(to)
	for b: String in PARTS: tape[b] = FileAccess.open(to.path_join(b.to_lower() + ".f32"), FileAccess.WRITE)
	list = FileAccess.open(to.path_join("list.txt"), FileAccess.WRITE)
	FileAccess.open(to.path_join("rate.txt"), FileAccess.WRITE).store_string(str(AudioServer.get_mix_rate()))
	_most = 0
	_beds_at = 0.0
	_heard = {}
	keep = false
	if s.begins_with("boss_"): await _boss(long, s.trim_prefix("boss_"))
	else: await call("_" + s, long)
	on = false
	for b: String in PARTS: tape[b].close()
	list.store_line("most voices at once\t%d" % _most)
	for n: String in Snd.it._told: list.store_line("missing\t" + n)
	for n: String in _heard: if not Snd.it.index.sounds.has(n): list.store_line("asked, no row\t" + n)
	list.close()
	say("%s: %.1f s on tape, at most %d voices" % [s, t, _most])

## The levels as they lie in the studio; a file that differs is heard as it lies there.
func _mine() -> void:
	var d := str(Main.args.get("studio", ProjectSettings.globalize_path("res://").path_join("../../Sound Director").simplify_path())).path_join("out/game/sounds")
	Snd.it.index = JSON.parse_string(FileAccess.get_file_as_string(d.path_join("index.json")))
	var new := 0
	for t_: String in ["sounds", "music"]: for n: String in Snd.it.index[t_]: for f: String in Snd.it.index[t_][n].f:
		var here := FileAccess.open(d.path_join(f), FileAccess.READ)
		if here == null: continue
		var there := FileAccess.open("res://sounds/" + f, FileAccess.READ)
		if there != null and there.get_length() == here.get_length(): continue
		Snd.it.streams[f] = AudioStreamOggVorbis.load_from_file(d.path_join(f))
		if Snd.it.index[t_][n].has("loop"): Snd.it.streams[f].loop = true
		new += 1
	say("the studio's own levels, %d files of its own" % new)

func roll() -> void:
	for b: String in PARTS: ears[b].clear_buffer()
	_said = Snd.it.said.duplicate()
	t = 0.0
	on = true

func step(n := 1) -> void:
	for i in n:
		await super.step(1)
		if keep and Combat.hero and Combat.hero.share() < 0.55: Combat.hero.hp = Combat.hero.hp_max
		if on: _pull()

func _pull() -> void:
	t += F
	for b: String in PARTS:
		var c: AudioEffectCapture = ears[b]
		var k := c.get_frames_available()
		if k > 0: tape[b].store_buffer(c.get_buffer(k).to_byte_array())
	var S := Snd.it
	var voices := 0
	for a: Node in S.pool + S.pool3: if a.playing: voices += 1
	_most = maxi(_most, voices)
	for n: String in Snd.heard: _heard[n] = 1
	for n: String in S.said:
		if _said.get(n, -9.0) == S.said[n]: continue
		_said[n] = S.said[n]
		var best: Node = null
		for a: Node in S.pool + S.pool3: if a.playing and a.get_meta("n", "") == n and (best == null or a.get_playback_position() < best.get_playback_position()): best = a
		if best == null: continue
		var far: float = best.position.distance_to(S.ear.position) if best is AudioStreamPlayer3D else 0.0
		list.store_line("%.2f\t%s\t%.1f\t%.1f\t%s\t%d" % [t, n, best.volume_db, far, best.bus, voices])
	if t >= _beds_at:
		_beds_at = t + 1.0
		var l := []
		for n: String in S.beds: if S.beds[n].v > 0.001: l.append("%s=%.1f" % [n, S._db(S.beds[n].v * S.beds[n].g)])
		list.store_line("%.2f\tbeds\t%s\tmusic %s\t%s" % [t, " ".join(l), ("%s %.2f" % [S.now.of, S.now.v]) if S.now else "-", "fight" if Combat.hero and Combat.hero.in_fight else ""])

func goes(id: String) -> void:
	Folk.to(id)
	await secs(1.0)

## He goes about for so long: runs a while, stands a while, turns.
func about(s: float, x: float, z: float, r: float) -> void:
	var end := t + s
	while t < end:
		var a := randf() * TAU
		await go(x + sin(a) * r * randf_range(0.3, 1.0), z + cos(a) * r * randf_range(0.3, 1.0), 3.0, minf(9.0, end - t))
		await secs(minf(randf_range(1.0, 3.0), maxf(0.0, end - t)))

# ---- the scenes ----

func _camp(s: float) -> void:
	World.at_hour(10.0)
	World.set_weather("clear", true)
	await goes("hearthglade")
	roll()
	await about(s, -60, 1290, 34.0)

func _city(s: float) -> void:
	World.at_hour(13.0)
	World.set_weather("clear", true)
	await goes("aurenhal")
	roll()
	await about(s, hero().at.x, hero().at.z, 45.0)

func _coast(s: float) -> void:
	World.at_hour(23.5)
	World.set_weather("storm", true)
	warrior(50)
	await goes("gullsrest")
	await secs(4.0)
	roll()
	await about(s, hero().at.x, hero().at.z, 50.0)

func _warrior5(s: float) -> void:
	World.at_hour(12.0)
	World.set_weather("clear", true)
	warrior(5, true, "common")
	keep = true
	Trial.area("windmill_fields")
	await secs(1.5)
	roll()
	await secs(3.0)
	await battle(s, ["meadow_wolf", "meadow_wolf", "wild_boar", "goblin_scavenger"], 2, 5)

func _mage60(s: float) -> void:
	World.at_hour(15.0)
	World.set_weather("clear", true)
	magician(60, true, "epic")
	for id in Rules.abilities("magician"):
		Sheet.known[id] = maxi(1, int(Sheet.known.get(id, 0)))
		if Rules.ability(id).has("talent"): Sheet.known[id] = Rules.ability(id).ranks.size()
	Sheet.stale()
	keep = true
	Trial.area("knights_field")
	await secs(1.0)
	roll()
	var all := ["m_fireball", "m_cinderbrand", "m_wildfire", "m_frostbolt", "m_frost_ring", "m_thunderbolt", "m_discharge", "m_meteor", "m_ice_lance", "m_blizzard", "m_chain_lightning", "m_ball_lightning", "m_glacier_orb", "m_combustion", "m_fireball", "m_stormcaller", "m_overload", "m_thunderbolt", "m_phoenix", "m_time_warp", "m_cataclysm", "m_frostbolt", "m_crystal_tomb"]
	var i := 0
	var waited := 0.0
	var used := []
	var missed := []
	while t < s:
		var near := Combat.near(Combat.hero.at, 30.0).filter(func(u: Unit) -> bool: return not u.dead)
		if near.size() < 3:
			for q: float in [-3.0, 0.0, 3.0]: Trial.mob(["dark_knight", "shadow_beast", "corrupted_mage"].pick_random(), 13.0 + absf(q), 60)
			await step(3)
			continue
		var to := Combat.nearest(34.0)
		Combat.aim_at(to)
		main.view.yaw = lerp_angle(main.view.yaw, atan2(to.at.x - hero().at.x, to.at.z - hero().at.z), 0.5)
		Combat.hero.power = Combat.hero.power_max
		var id: String = all[i % all.size()]
		waited += F
		if Combat.hero.cast.is_empty() and Combat.ready(id).can and Does.shared_left() <= 0.0 and (Does.num(id).aim in ["self", "round", "free"] or to.far(Combat.hero) <= maxf(8.0, float(Does.num(id).range))):
			if Combat.use(id, to.at if Does.num(id).aim in ["place", "line"] else null): used.append(id)
			i += 1
			waited = 0.0
			await secs(0.15)
		elif waited > 2.5 and Combat.hero.cast.is_empty():      # it will not be: the next
			missed.append("%s (%s)" % [id, Combat.ready(id).why])
			i += 1
			waited = 0.0
		await step()
	say("cast: %s" % " ".join(used))
	say("not cast: %s" % ", ".join(missed))

## Robin's additions, before the game calls them: a fight in a storm with things that fall (news, 40 s); the Dawn Stair from its first note to its last, then under the water (dawn, 95 s). Both want mine=1.
func _news(s: float) -> void:
	World.at_hour(12.0)
	World.set_weather("clear", true)
	warrior(5, true, "common")
	keep = true
	Trial.area("windmill_fields")
	await secs(1.5)
	roll()
	var plan := [[4, "drop_common"], [7, "thunder_far"], [10, "drop_uncommon"], [15, "drop_rare"], [19, "thunder_near"], [24, "drop_epic"], [32, "drop_legendary"]]
	_drops(plan)
	Snd.bed("weather_storm", 1.0)
	await battle(s, ["meadow_wolf", "wild_boar", "goblin_scavenger"], 2, 5)
	Snd.bed("weather_storm", 0.0)

func _dawn(s: float) -> void:
	World.at_hour(17.0)
	World.set_weather("clear", true)
	warrior(35)
	var V: GDScript = load(ProjectSettings.globalize_path("res://").path_join("../../Sound Director/out/drop-11-dawnling/voices.gd").simplify_path())
	await goes("saffra")
	roll()
	Score.boss = "none"
	V.begin(["dawn_stair", "dawn_fire", "dawn_frost", "dawn_thunder"])
	for q: String in ["fire", "frost", "thunder"]:
		await secs(6.0)
		Snd.at("dawn_lit_" + q, hero().at + Vector3(5, 1, 0))
		V.more("dawn_" + q)
	await secs(6.0)
	V.once("dawn_opens")
	await secs(27.0)
	Snd.at("dawnling_hatch", hero().at + Vector3(0, 3, 4))
	await secs(9.0)
	Snd.at("dawnling_happy", hero().at + Vector3(0, 2, 2))
	await secs(12.0)
	V.end()
	Snd.play("water_dive")
	Snd.bed("water_under", 1.0)
	await secs(4.0)
	Snd.at("chest_sunken", hero().at + Vector3(2, 0, 0))
	await secs(5.0)
	Snd.bed("water_under", 0.0)
	Snd.play("water_rise")
	Snd.play("water_breath")
	await secs(3.0)
	Snd.play("elixir_drink")
	await secs(maxf(4.0, s - t))
	Score.boss = ""

func _drops(plan: Array) -> void:
	for q: Array in plan:
		while t < float(q[0]): await get_tree().process_frame      # not step: the clock is battle's
		Snd.at(q[1], hero().at + (Vector3(150, 60, 0) if str(q[1]).begins_with("thunder") else Vector3(2, 1, 1)))

# ---- Robin's additions as they have landed (Roland, GD, 2026-12-30): everything here is called by the game itself ----

## The Dawn Stair from the third crystal to its end and a little after; weather=sand: with the dunes blowing.
func _stair(s: float) -> void:
	World.at_hour(16.0)
	World.set_weather(str(Main.args.get("weather", "clear")), true)
	magician(30)
	for q: String in Quests.table(): if q != DawnScene.QUEST: Quests.done[q] = 1
	await tp(828, -330, 828, -384)
	await secs(3.0)
	Quests.take(DawnScene.QUEST)
	await secs(1.0)
	var t3: Vector3 = DawnScene._at.thunder
	var way_: Vector3 = ((DawnScene._at.great - t3) * Vector3(1, 0, 1)).normalized()
	var p := t3 + way_ * 7.0
	hero().place(Vector3(p.x, World.floor_at(p.x, p.z, t3.y + 1.5), p.z))
	look_at_(t3.x, t3.z)
	await secs(2.0)
	for q: String in ["fire", "frost"]: DawnScene.lit(q)
	await secs(9.0)
	roll()
	await secs(8.0)
	Combat.hero.power = Combat.hero.power_max
	Combat.aim_at(DawnScene._hits.thunder)
	Combat.use("m_thunderbolt")
	await until(func() -> bool: return DawnScene.shines("thunder"), 8.0)
	say("the third shines at %.1f" % t)
	Combat.attack(false)
	await secs(1.5)
	look_at_(DawnScene._at.great.x, DawnScene._at.great.z)
	await until(func() -> bool: return DawnScene.phase == "opens", 20.0)
	say("the great one begins at %.1f" % t)
	var named := false
	while t < s:
		if Ui.panel == "pet_name":
			say("its name is asked at %.1f" % t)
			await secs(3.0)
			Ui.shut("pet_name")
			named = true
		await step()
	if not named: say("!! its name was never asked")

## The same with the dunes blowing.
func _stairsand(s: float) -> void:
	Main.args.weather = "sand"
	await _stair(s)

## A storm at Gull's Rest, along the water's edge.
func _seastorm(s: float) -> void:
	World.at_hour(15.0)
	World.set_weather("storm", true)
	warrior(50)
	await goes("gullsrest")
	var edge: Array[Vector2] = []
	for i in 72:
		for r_ in range(6, 90, 2):
			var q := Vector2(860 + sin(i * TAU / 72.0) * r_, -840 + cos(i * TAU / 72.0) * r_)
			if World.water(q.x, q.y) > World.height(q.x, q.y) + 0.3:
				edge.append(q - Vector2(sin(i * TAU / 72.0), cos(i * TAU / 72.0)) * 5.0)
				break
	say("%d places at the water" % edge.size())
	if edge.is_empty(): return
	edge.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.distance_to(edge[0]) < b.distance_to(edge[0]) if false else a.x < b.x)
	var k := edge.size() / 2
	await tp(edge[k].x, edge[k].y)
	await secs(12.0)
	roll()
	while t < s:
		k = (k + 1) % edge.size()
		await go(edge[k].x, edge[k].y, 2.5, minf(6.0, s - t))
		await secs(minf(2.0, maxf(0.0, s - t)))

## Down to a sunken chest, its lock, what is in it, and so long below that he has no breath left.
func _sunk(s: float) -> void:
	World.at_hour(13.0)
	World.set_weather("clear", true)
	magician(40)
	keep = true
	var c: Dictionary = Finds.spots().filter(func(q: Dictionary) -> bool: return q.id == str(Main.args.get("of", "sunken_goldsands_2")))[0]
	var face: float = World.water(float(c.x), float(c.z))
	hero().place(Vector3(float(c.x) + 1.2, face, float(c.z) + 0.6))
	hero().at.y = face - 1.2
	look_at_(float(c.x), float(c.z))
	await secs(3.0)
	roll()
	await secs(4.0)
	hold("dive")
	await until(func() -> bool: return Folk.near().get("id", "") == c.id, 14.0)
	say("at the chest at %.1f, %.1f s of breath" % [t, hero().breath])
	act("use")
	await until(func() -> bool: return not Finds._nodes.has(c.id), 6.0)
	say("it is open at %.1f" % t)
	await secs(3.0)
	let("dive")
	var out_ := Vector2(c.x, c.z) + Vector2(6, 5)
	look_at_(out_.x, out_.y)
	hold("forward")
	await secs(2.0)
	let("forward")
	hold("dive")
	await until(func() -> bool: return hero().spent, 25.0)
	say("no breath left at %.1f" % t)
	let("dive")
	await until(func() -> bool: return not hero().under, 14.0)
	say("up at %.1f" % t)
	await secs(maxf(4.0, s - t))

## A fight with five who fall one by one, and what flies out of them: the second gives a legendary piece while the others still strike.
func _legend(s: float) -> void:
	World.at_hour(12.0)
	World.set_weather("clear", true)
	warrior(8, true, "uncommon")
	keep = true
	Trial.area("windmill_fields")
	await secs(1.5)
	Drops.shows = ["common", "legendary", "uncommon", "epic", "rare", "common", "common", "uncommon"]
	roll()
	while t < s - 6.0:
		if Combat.near(Combat.hero.at, 18.0).filter(func(u: Unit) -> bool: return not u.dead).size() < 2: for k in 3: Trial.mob(["meadow_wolf", "wild_boar", "goblin_scavenger"].pick_random(), 6.0 + 2.0 * k, 8)
		await secs(0.4)
		await fight(minf(4.0, s - t))
	for q: Drops.Piece in Drops.list.duplicate(): if t < s: await go(q.to.x, q.to.z, 0.6, 2.5)

## Five scrolls, one after another, as fast as the board lets him.
func _scrolls(s: float) -> void:
	World.at_hour(11.0)
	World.set_weather("clear", true)
	warrior(30)
	await goes("millbrook")
	var lies := []
	for slot: String in ["weapon", "chest", "legs", "head", "feet", "hands"]:
		var piece: Dictionary = Sheet.gear.get(slot, {})
		if piece.is_empty() or lies.size() == 5: continue
		for id: String in Items.scroll_ids():
			var it := Items.make(id)
			if it.is_empty() or Sheet.scroll_fits(it, piece) != "" or id == "scroll_clean": continue
			Sheet.give(it, 1)
			for i in Sheet.bag.size(): if Sheet.bag[i] and Sheet.bag[i].item.id == id: lies.append([i, slot])
			break
	say("%d scrolls: %s" % [lies.size(), lies])
	await secs(8.0)
	roll()
	Ui.open("bag")
	Ui.open("character")
	await secs(3.0)
	for q: Array in lies:
		UiScrolls.lay(q[0], {"gear": q[1]}, Rect2(500, 300, 48, 48))
		await secs(UiScrolls.READ + UiScrolls.LONG * 0.6 + 0.25)
	Ui.close()
	Sheet.give(Items.make("elixir_might_2"), 1)
	await secs(3.0)
	if not Combat.use("potion:elixir_might_2"): say("!! he does not drink")
	await secs(maxf(5.0, s - t))

func _millrain(s: float) -> void:
	World.at_hour(11.0)
	World.set_weather("rain", true)
	warrior(12)
	await goes("millbrook")
	await secs(10.0)
	roll()
	await about(s, 80, 900, 40.0)

## The little dragon beside her: a fight as long as two thirds, then peace.
func _pet(s: float) -> void:
	World.at_hour(14.0)
	World.set_weather("clear", true)
	magician(35)
	keep = true
	say("the dragon: '%s'" % Sheet.gain_skill("m_dragon"))
	Dawnling.out = true
	Trial.area("whispering_waste")
	await secs(4.0)
	say("it is %s; breathes every %.1f s" % ["there" if Dawnling.it else "!! not there", float(Rules.dragon("fire").get("every", 0.0))])
	roll()
	await secs(3.0)
	await battle(s * 0.66, ["mummy", "sand_spirit", "scarab"].filter(func(q: String) -> bool: return Data.table("minds").has(q) or Data.table("mobs").has(q)), 2, 33)
	Mobs.peace = true
	await about(s, hero().at.x, hero().at.z, 20.0)
	Mobs.peace = false

## Any boss by scene=boss_<id>. One of more acts than two is brought to each of them in the time there is: his health is set down, the change is his own.
func _boss(s: float, who := "") -> void:
	if who == "": who = str(Main.args.get("who", "skarn"))
	World.at_hour(14.0)
	World.set_weather("clear", true)
	warrior(int(Data.table("bosses")[who].level), true, "epic")
	keep = true
	var b := Trial.boss(who) as Boss
	if b == null: return say("!! no boss " + who)
	await secs(0.5)
	roll()
	var n := b.acts.size()
	while t < s:
		var k := int(t / s * n)
		if k > b.act and not b.dead and b.share() > float(b.acts[b.act + 1].at): b.hp = b.hp_max * float(b.acts[b.act + 1].at) - 1.0
		await fight(minf(6.0, s - t))
		await secs(0.1)
	say("%s: act %d of %d, %d of 100 left" % [who, b.act + 1, n, roundi(b.share() * 100.0)])

## From fight to fight without a rest: does a song still come?
func _grind(s: float) -> void:
	World.at_hour(12.0)
	World.set_weather("clear", true)
	warrior(5, true, "common")
	keep = true
	Trial.area("windmill_fields")
	await secs(1.5)
	roll()
	await battle(s, ["meadow_wolf", "wild_boar", "goblin_scavenger"], 2, 5)

## Whoever is there, and new ones when they are down.
func battle(s: float, who: Array, many: int, level: int) -> void:
	while t < s:
		if Combat.near(Combat.hero.at, 16.0).filter(func(u: Unit) -> bool: return not u.dead).is_empty():
			for k in many: Trial.mob(who.pick_random(), 9.0 + 2.0 * k, level)
			await secs(0.6)
		await fight(minf(12.0, s - t))
		await secs(minf(0.8, maxf(0.0, s - t)))

func _ride(s: float) -> void:
	World.at_hour(9.0)
	World.set_weather("clear", true)
	warrior(45)
	Mounts.owned["mount_moonstag"] = true
	var road := _road("millbrook", "aurenhal").slice(12)
	await tp(road[0][0], road[0][1], road[2][0], road[2][1])
	await secs(1.0)
	roll()
	Folk.mount("mount_moonstag")
	await secs(3.0)
	if Folk.riding() == "": say("!! he does not ride")
	await way(road, s)

## The three mounts one after the other on the same road: the call, then at a run for a third of the time.
func _mounts(s: float) -> void:
	World.at_hour(9.0)
	World.set_weather("clear", true)
	warrior(60)
	var road := _road("millbrook", "aurenhal").slice(12)
	var ids := ["mount_moonstag", "mount_emberlion", "mount_starwyrm"]
	for id: String in ids: Mounts.owned[id] = true
	for id: String in ids:
		await tp(road[0][0], road[0][1], road[2][0], road[2][1])
		await secs(1.0)
		if id == ids[0]: roll()
		Folk.mount(id)
		await secs(5.5)
		if Folk.riding() == "": say("!! he does not ride " + id)
		say("%s runs at %.1f" % [id, t])
		var end := t + s / 3.0 - 6.5
		hold("forward")      # way() lets go of the key at every point of the road
		for q: Array in road:
			while t < end and dist(q[0], q[1]) > 5.0:
				look_at_(q[0], q[1])
				await step()
		say("%.1f m a second" % hero().speed)
		let("forward")
		await secs(0.6)
		Folk.mount(id)
		await secs(0.5)

## What he does over and over with nobody there: ten swings into the air, five rolls, and Tab through some of them; then the map.
func _alone(_s: float) -> void:
	World.at_hour(10.0)
	World.set_weather("clear", true)
	warrior(12)
	await goes("hearthglade")
	roll()
	await secs(1.0)
	for i in 10:
		Heard.swing(0.5)
		await secs(1.6)
	say("rolls at %.1f" % t)
	for i in 6:
		Snd.play("dodge_roll_plate" if i < 3 else "dodge_roll")
		await secs(3.0)
	say("targets at %.1f" % t)
	for i in 5:
		Snd.play("target_on")
		await secs(0.8)
	Snd.play("target_off")
	await secs(1.0)
	Snd.play("target_folk")
	await secs(1.5)
	say("map at %.1f" % t)
	for n: String in ["map_open", "map_zone_out", "map_zone_in", "map_zone_out", "map_zone_in", "map_close"]:
		Ui.sound(n)
		await secs(1.3)
	await secs(2.0)

## His plain blows by themselves, each weapon for an eighth of the time: at a post that counts as a boar and never falls. blades.txt: every frame how fast the point of it goes, seen from him; every landing. what= only these.
func _weapons(s: float) -> void:
	World.at_hour(11.0)
	World.set_weather("clear", true)
	Trial.area("windmill_fields")
	Mobs.peace = true
	Camps.on = false
	Mobs.clear()
	var kinds := str(Main.args.get("what", "sword axe mace greatsword greataxe greatmace staff wand")).split(" ")
	var f := FileAccess.open(out.path_join(str(Main.args.get("as", "")) + "weapons/blades.txt"), FileAccess.WRITE)
	var lands := func(src: Unit, _d: Unit, n: float, how: Dictionary) -> void: if src == Combat.hero: f.store_line("%.3f\tlands\t%s\t%.0f\t%s" % [t, how.id, n, "crit" if how.crit else ""])
	Bus.it.hit.connect(lands)
	for k: String in kinds:
		var mage := k in ["staff", "wand"]
		_be("magician" if mage else "warrior", 20, Hero.GRIPS[k] in ["2h", "staff"], "rare")
		Sheet.gear.weapon = Items.make("%s_%02d" % [k, Items.tier_of(20)], "rare")
		Bus.it.worn.emit("weapon", Sheet.gear.weapon)
		var d := dummy(9.0 if mage else 2.0, 20, {"hp_max": 9.0e6, "id": "wild_boar", "race": "beast"})
		await secs(1.0)
		if k == kinds[0]: roll()
		Combat.aim_at(d)
		var end := t + s / kinds.size() - 1.5
		f.store_line("%.3f\tholds\t%s" % [t, Hero.it.arms])
		Combat.attack(true)
		var was := hero().spot("tip") - hero().at
		while t < end:
			await step()
			var now := hero().spot("tip") - hero().at
			f.store_line("%.3f\ttip\t%.1f\t%s" % [t, now.distance_to(was) / F, hero().one.get("move", "-")])
			was = now
		Combat.attack(false)
		await secs(0.5)
		Combat.aim_at(null)
		(d as PracticeDummy).gone()
	Bus.it.hit.disconnect(lands)
	f.close()
	Mobs.peace = false

## A long fight with one beast that does not fall, with nothing but his plain attack: does the ear tire? arms= what he holds.
func _longfight(s: float) -> void:
	World.at_hour(12.0)
	World.set_weather("clear", true)
	var k := str(Main.args.get("arms", "sword"))
	_be("warrior", 5, Hero.GRIPS[k] == "2h", "common")
	Sheet.gear.weapon = Items.make("%s_%02d" % [k, Items.tier_of(5)], "common")
	Bus.it.worn.emit("weapon", Sheet.gear.weapon)
	keep = true
	Trial.area("windmill_fields")
	await secs(1.5)
	Mobs.clear()
	Camps.on = false
	Trial.mob("wild_boar", 5.0, 5)
	await secs(0.5)
	roll()
	while t < s:
		var u := Combat.nearest(30.0)
		if u:
			u.hp = u.hp_max
			Combat.aim_at(u)
			main.view.yaw = lerp_angle(main.view.yaw, atan2(u.at.x - hero().at.x, u.at.z - hero().at.z), 0.3)
			hold("forward", u.far(Combat.hero) > 1.8)
			if not Does.attacking: Combat.attack(true)
		await step()
	let("forward")
	Combat.attack(false)
	Camps.on = true

## Real fights with all he has, his attack going on between: a warrior with a great axe (axefight), a magician with a staff (sparks).
func _axefight(s: float) -> void: await _with("greataxe", 20, s)
func _sparks(s: float) -> void: await _with("staff", 8, s)
func _with(k: String, lvl: int, s: float) -> void:
	World.at_hour(12.0)
	World.set_weather("clear", true)
	_be("magician" if k in ["staff", "wand"] else "warrior", lvl, Hero.GRIPS[k] in ["2h", "staff"], "rare")
	Sheet.gear.weapon = Items.make("%s_%02d" % [k, Items.tier_of(lvl)], "rare")
	Bus.it.worn.emit("weapon", Sheet.gear.weapon)
	keep = true
	Trial.area("windmill_fields")
	await secs(1.5)
	roll()
	await battle(s, ["meadow_wolf", "wild_boar", "goblin_scavenger"], 2, lvl)

## With his own keys: Q for the dodge, standing and running; Tab through foes, and a person; M, in and out with the wheel, and M again.
func _keys(_s: float) -> void:
	World.at_hour(10.0)
	World.set_weather("clear", true)
	Trial.area("windmill_fields")
	warrior(12)
	keep = true
	await secs(1.5)
	Mobs.clear()
	Mobs.peace = true
	roll()
	for cls: String in ["warrior", "magician"]:
		if cls == "magician": magician(12)
		say("%s dodges at %.1f" % [cls, t])
		for i in 4:
			hold("forward", i >= 2)
			await secs(0.8)
			tap(KEY_Q)
			await secs(2.6)
		let("forward")
	say("targets at %.1f" % t)
	for q: float in [-4.0, 0.0, 4.0]: Trial.mob("wild_boar", 9.0 + absf(q), 5)
	await secs(1.0)
	for i in 6:
		tap(KEY_TAB)
		await secs(0.9)
	Combat.aim_at(null)
	await secs(1.0)
	say("the map at %.1f" % t)
	Mobs.clear()
	tap(KEY_M)
	await secs(2.0)
	var mid: Vector2 = Ui.size() * 0.5
	mouse(mid)
	for b: int in [MOUSE_BUTTON_WHEEL_DOWN, MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN, MOUSE_BUTTON_WHEEL_UP]:
		button(b, true, mid)
		button(b, false, mid)
		await secs(1.6)
	tap(KEY_M)
	await secs(1.5)
	Mobs.peace = false

## From the camp to the city by the road, on foot, then riding: about three minutes and a half, whatever for= says.
func _walk(s: float) -> void:
	World.at_hour(8.0)
	World.set_weather("clear", true)
	warrior(60)
	Mounts.owned["mount_moonstag"] = true
	await goes("hearthglade")
	roll()
	await about(24.0, -60, 1290, 24.0)
	await way(_road("hearthglade", "millbrook"), 60.0)
	Folk.mount("mount_moonstag")
	await secs(2.5)
	var on_ := _road("hearthglade", "millbrook")
	await way(on_.slice(_nearest(on_)), 60.0)
	await way(_road("millbrook", "aurenhal"), 90.0)
	if Folk.riding(): Folk.mount()
	await go(0, 150, 4.0, 14.0)
	await about(25.0, 0, 110, 40.0)

func _nearest(p: Array) -> int:
	var b := 0
	for i in p.size(): if dist(p[i][0], p[i][1]) < dist(p[b][0], p[b][1]): b = i
	return mini(b + 1, p.size() - 1)

func way(p: Array, s: float) -> void:
	var end := t + s
	for q: Variant in p:
		if t >= end: return
		await go(q[0], q[1], 5.0, end - t)

## The road as it lies in the land (world/land/roads.json), from a to b.
func _road(a: String, b: String) -> Array:
	for r: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://world/land/roads.json")).roads:
		if r.id == a + "-" + b: return r.pts.map(func(p: Array) -> Array: return [p[0], p[2]])
	say("!! no road %s-%s" % [a, b])
	return []

## A ring of beasts that do not fall round a level 60 with a great weapon.
func _ring(k: String, many: int) -> Array:
	World.at_hour(12.0)
	World.set_weather("clear", true)
	Trial.area("windmill_fields")
	Mobs.peace = true
	Camps.on = false
	Mobs.clear()
	_be("warrior", 60, Hero.GRIPS[k] == "2h", "epic")
	Sheet.gear.weapon = Items.make("%s_%02d" % [k, Items.tier_of(60)], "epic")
	Bus.it.worn.emit("weapon", Sheet.gear.weapon)
	for id in Rules.abilities("warrior"): Sheet.known[id] = Rules.ability(id).ranks.size()
	Sheet.stale()
	keep = true
	await secs(1.0)
	var l := []
	for i in many:
		var a := TAU * i / many
		var p := hero().at + Vector3(sin(a), 0, cos(a)) * (2.4 + 0.5 * (i % 2))
		l.append(Combat.dummy(Vector3(p.x, World.floor_at(p.x, p.z, hero().at.y + 2.0), p.z), 60, {"hp_max": 9.0e8, "id": "wild_boar", "race": "beast"}))
	await secs(0.5)
	return l

func _does(id: String, at: Variant = null) -> void:
	Combat.hero.power = Combat.hero.power_max
	Does.waits.erase(id)
	if not Combat.use(id, at): say("!! %s: %s" % [id, Combat.ready(id).why])

## The skills whose blows had no sound of their own: Storm of Steel, Faultline, then a giant who strikes.
func _storms(s: float) -> void:
	var l: Array = await _ring("greataxe", 6)
	Combat.aim_at(l[0])
	roll()
	await secs(1.0)
	_does("w_steelstorm")
	await secs(7.0)
	_does("w_faultline", hero().at + Vector3(0, 0, 12))
	await secs(3.0)
	_does("w_titan")
	Combat.attack(true)
	while t < s: await step()
	Combat.attack(false)
	for d: Unit in l: d.gone()
	Mobs.peace = false

## Talents given and worn (from Neil's tests/gifts.gd), for drop 18. two: a weapon for each hand.
func _gifted(cls: String, talents: Array, two: Array = []) -> void:
	for id: String in Rules.abilities(cls): Sheet.known[id] = maxi(1, int(Sheet.known.get(id, 0)))
	for id: String in talents: Sheet.points[id] = int(Talents.rows()[id].max)
	if two:
		Sheet.gear.weapon = Items.make(two[0], "rare")
		Sheet.gear.offhand = Items.make(two[1], "rare")
	Sheet.stale()
	Bus.it.stats_changed.emit()
	Hero.it.dress_sheet()
	Extras.start()
	await secs(0.5)

## Robin's new warrior, by his own skills: the Bladestorm among six, Second Wind as he and as she (walking), a kill and the great blow after it, twice. mine=1
func _bladestorm(s: float) -> void:
	var l: Array = await _ring("greataxe", 6)
	await _gifted("warrior", ["executioner"])
	Combat.aim_at(l[0])
	roll()
	await secs(1.0)
	_does("w_bladestorm")
	await secs(11.0)
	for sex: String in ["m", "f"]:
		_as(sex)
		_does("w_second_wind")
		await secs(8.0)
	_as("m")
	for i in 2:
		var p := hero().at + Vector3(sin(main.view.yaw), 0, cos(main.view.yaw)) * 2.2
		var weak := Combat.dummy(Vector3(p.x, World.floor_at(p.x, p.z, hero().at.y + 2.0), p.z), 60, {"hp_max": 10.0, "id": "wild_boar", "race": "beast"})
		weak.set("mortal", true)
		Combat.harm(Combat.hero, weak, 99.0, {"id": "swing"})
		if not Combat.hero.has("executioner"): say("!! no Executioner after a kill")
		await secs(2.0)
		_does("w_crushing_blow", null)
		await secs(4.0)
	while t < s:
		Does.attacking = false
		await step()
	for d: Unit in l: d.gone()
	Mobs.peace = false

func _as(sex: String) -> void:
	Sheet.look.sex = sex
	Combat.lift(Combat.hero, "w_second_wind")

## Two great weapons by Warcrime: a great axe and a great mace, his plain attack alone. mine=1
func _twohands(s: float) -> void:
	var l: Array = await _ring("greataxe", 1)
	await _gifted("warrior", ["warcrime"], ["greataxe_10", "greatmace_10"])
	if not Hero.it.twin: say("!! not one in each hand")
	Combat.aim_at(l[0])
	roll()
	Combat.attack(true)
	while t < s: await step()
	Combat.attack(false)
	for d: Unit in l: d.gone()
	Mobs.peace = false

## Her new talents by themselves: Fireballs at one who is badly hurt until a wild phoenix comes and hunts it, chain lightning among five with bolts of Static Overload, Frostbolts for Cold Blood, the Dawnling in flames beside her. mine=1
func _wildfire(s: float) -> void:
	World.at_hour(12.0)
	World.set_weather("clear", true)
	magician(60, true, "epic")
	Trial.area("windmill_fields")
	Mobs.peace = true
	Camps.on = false
	Mobs.clear()
	await _gifted("magician", ["heart_of_the_phoenix", "static_overload", "cold_blood", "sunfire"])
	keep = true
	Dawnling.school = "frost"
	Dawnling.out = false
	var l := []
	for i in 5:
		var p := hero().at + Vector3(sin(main.view.yaw + (i - 2) * 0.22), 0, cos(main.view.yaw + (i - 2) * 0.22)) * 12.0
		l.append(Combat.dummy(Vector3(p.x, World.floor_at(p.x, p.z, hero().at.y + 2.0), p.z), 60, {"hp_max": 9.0e8, "id": "wild_boar", "race": "beast"}))
	l[2].hp = l[2].hp_max * 0.28
	l[2].set("mortal", true)
	Combat.aim_at(l[2])
	await secs(0.5)
	roll()
	Dawnling.calls()
	await secs(4.0)
	Combat.harm(Combat.hero, l[2], 1.0, {"id": "swing"})
	var next := 0.5
	while t < s:
		if Combat.hero.cast.is_empty() and t >= next:
			_does("m_fireball" if t < s * 0.45 else "m_chain_lightning" if t < s * 0.62 else "m_frostbolt")
			next = t + 0.3
		if t > s * 0.45 and Called.has("wild_phoenix"): Called.clear("wild_phoenix")
		await step()
	for d: Unit in l: d.gone()
	Mobs.peace = false
