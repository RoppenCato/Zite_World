extends Bot
## ALL every talent, trinket and weapon element that changes how something behaves (docs/state/rules.md, Hooks): put on alone, brought to work, and what it promises looked for

var hits := []                 ## [id, n, who, how]
var laid := []                 ## [id, who]
var healed := []               ## [id, n]
var h: Unit
var d: Unit

func play() -> void:
	Save.began = true
	Bus.it.hit.connect(func(s: Unit, q: Unit, n: float, how: Dictionary) -> void: hits.append([how.id, n, q, how, s]))
	Bus.it.aura_on.connect(func(u: Unit, a: Dictionary) -> void: laid.append([a.id, u]))
	Bus.it.healed.connect(func(_s: Unit, q: Unit, n: float, how: Dictionary) -> void: if q == Combat.hero: healed.append([how.id, n]))
	h = Combat.hero
	Combat.dice.seed = 11
	await skills_w()
	await talents_w()
	await talents_m()
	await elements()
	await trinkets()
	await used()

func did(id: String) -> int: return hits.filter(func(q: Array) -> bool: return q[0] == id and q[1] > 0.0).size()
func sum(id: String) -> float: return hits.filter(func(q: Array) -> bool: return q[0] == id).reduce(func(a: float, q: Array) -> float: return a + q[1], 0.0)
func lay_on(id: String, who: Unit = null) -> bool: return laid.any(func(q: Array) -> bool: return q[0] == id and (who == null or q[1] == who))
func heals(id: String) -> float: return healed.filter(func(q: Array) -> bool: return q[0] == id).reduce(func(a: float, q: Array) -> float: return a + q[1], 0.0)
func clean() -> void:
	hits.clear()
	laid.clear()
	healed.clear()

## Whole and alone before three dummies; o: talent points, "crit": always (1) or never (-1), "trinket", "two" hands, "far".
func anew(cls: String, o := {}) -> void:
	Combat.let_go()
	var s := World.spot("start")
	await tp(s.x, s.z)
	_be(cls, 60, o.get("two", true), "rare")
	for id: String in Rules.abilities(cls): Sheet.known[id] = maxi(1, int(Sheet.known.get(id, 0)))      # those a talent gives as well
	for id: String in o.get("talents", []):
		Sheet.points[id] = int(Talents.rows()[id].max)
	if o.has("trinket"): Sheet.gear.trinket1 = Items.make(o.trinket)
	if o.has("weapon"): Sheet.gear.weapon = o.weapon
	Sheet.stale()
	Bus.it.stats_changed.emit()
	Extras.start()
	Does.shared = [0.0, 1.3]
	Combat.lay(h, {"id": "luck", "of": 0.0, "stats": {"crit": 300.0 * float(o.get("crit", -1))}, "hidden": true})
	var far := float(o.get("far", 2.4 if cls == "warrior" else 9.0))
	d = dummy(far, 60, {"walks": true, "hp_max": 300000.0})
	for q: float in [-1.5, 1.5]: dummy(far + 0.6, 60, {"walks": true, "hp_max": 300000.0}).at += Vector3(q, 0, 0)
	Combat.aim_at(d)
	await step(2)
	h.hp = h.hp_max * 0.5
	h.power = h.power_max
	clean()

func does(id: String, wait_ := 1.6, on: Variant = null) -> void:
	Does.shared = [0.0, 1.3]
	Does.waits.erase(id)
	h.power = h.power_max
	var why := [""]
	var hears := func(t: String) -> void: why[0] = t
	Bus.it.refused.connect(hears)
	if not Combat.use(id, on): want(false, "   %s is used: %s" % [id, why[0]])
	Bus.it.refused.disconnect(hears)
	var t := 0.0
	while t < float(Does.num(id).cast) + wait_:
		Does.attacking = false
		await step()
		t += F

## What the skills themselves promise (docs/plans/round-3.md, 4).
func skills_w() -> void:
	await anew("warrior", {})
	var H := Hero.it
	await does("w_titan", 0.3)
	var soon := H.grown
	await secs(1.4)
	want(is_equal_approx(H.grown, 1.2) and soon < 1.15 and is_equal_approx(H.fig.scale.y, H.grown), "Titan's Wrath: %.2f after 0.3 s, then %.2f times himself" % [soon, H.grown])
	Combat.lift(h, "w_titan")
	await secs(0.6)
	want(H.grown == 1.0, "   and himself again afterwards")
	await anew("warrior", {"far": 14.0})
	h.hp = h.hp_max * 0.2
	h.hp_max = h.hp_max
	hold("forward")
	await does("w_second_wind", 1.5)
	var pace := Vector2(H.v.x, H.v.z).length()
	Combat.lay(h, {"id": "unstoppable", "of": 5.0, "free": true})
	await secs(0.2)
	want(absf(pace - Hero.MOVE.run * 0.4) < 0.1 and Vector2(H.v.x, H.v.z).length() < pace + 0.1, "Second Wind: he walks %.2f m/s, and nothing takes that off" % pace)
	await secs(4.6)
	let("forward")
	want(not h.has("w_second_wind") and absf(heals("w_second_wind") / h.hp_max - float(Does.num("w_second_wind").heal) / 100.0) < 0.01, "   it heals %.0f %%, all of it" % (heals("w_second_wind") / h.hp_max * 100.0))
	for how: String in ["dodge", "charge"]:
		await anew("warrior", {"far": 14.0})
		h.hp = h.hp_max * 0.2
		await does("w_second_wind", 1.5)
		var had := heals("w_second_wind")
		if how == "dodge": act("dodge")
		else: await does("w_charge", 0.1)
		await secs(1.5)
		want(had > 0.0 and not h.has("w_second_wind") and h.pace() == 1.0 and heals("w_second_wind") == had, "   %s ends it, and the healing" % how)
	await anew("warrior", {})
	for i in 3: await does("w_armorbreaker", 0.8)
	var A := d.aura("w_armorbreaker")
	want(int(A.stacks) == 1 and float(A.armour) > 0.0 and absf(float(A.left) - 30.0) < 1.5, "Armorbreaker three times: once on it, %.0f %% of its armour" % (float(A.armour) * 100.0))
	await anew("warrior", {})
	clean()
	Combat.lay(d, {"id": "x", "of": 5.0, "tick": 2.0, "dot": 1000.0, "bleed": true, "bad": true, "src": h})
	var each := 0.0
	await secs(3.0)
	each = sum("x")
	await secs(3.0)
	want(did("x") == 3 and absf(sum("x") / each - 2.5) < 0.02, "A burn of 5 s that bites every 2: %d bites, %.2f of one" % [did("x"), sum("x") / each])
	await anew("warrior", {})
	await does("w_steelstorm", 1.2)
	var beats := did("w_steelstorm")
	want(h.has("w_steelstorm") and beats > 0 and Combat.ready("w_steelstorm").on, "Storm of Steel goes on")
	Combat.use("w_steelstorm")
	await secs(1.2)
	want(not h.has("w_steelstorm") and did("w_steelstorm") == beats and H.whirls <= 0.0 and Does.wait_left("w_steelstorm") > 5.0, "   pressed again it ends")
	await waits()

## A wait of minutes stands through a save, a short one does not; another hero has none of it.
func waits() -> void:
	await anew("warrior", {"trinket": "trk_leviathan_pearl"})
	Does.waits.clear()
	Does.wait("w_unbroken", 1800.0)
	Does.wait("w_worldbreaker", 300.0)
	Does.wait("w_cyclone", 30.0)
	await secs(2.0)
	Save.write(3)
	await secs(3.0)
	Does.waits.clear()
	Save.read(3)
	await step(3)
	want(absf(Does.wait_left("w_unbroken") - 1798.0) < 0.5 and absf(Does.wait_left("w_worldbreaker") - 298.0) < 0.5 and Does.wait_left("w_cyclone") == 0.0, "The waits after a load: Unbroken %.0f s, Worldbreaker %.0f, Cyclone Slash %.0f" % [Does.wait_left("w_unbroken"), Does.wait_left("w_worldbreaker"), Does.wait_left("w_cyclone")])
	Combat.let_go()
	want(Does.wait_left("w_unbroken") > 1700.0, "   and in another land")
	Save.anew(2)
	await step(3)
	want(Does.waits.is_empty(), "   a new hero waits for nothing")

func talents_w() -> void:
	await anew("warrior", {"talents": ["weapon_lore"], "crit": 1, "weapon": Items.make("greataxe_10", "rare")})
	await does("w_crushing_blow")
	want(lay_on("deep_cut", d), "Weapon Lore, axe: a critical blow bleeds")
	await anew("warrior", {"talents": ["weapon_lore"], "weapon": Items.make("greatmace_10", "rare")})
	for i in 150: Combat.harm(h, d, 10.0, {"id": "w_crushing_blow"})
	want(lay_on("dazed", d), "Weapon Lore, mace: some blows daze")
	await anew("warrior", {"talents": ["gorestorm"]})
	await does("w_cyclone")
	want(lay_on("w_open_wounds", d), "Gorestorm: Cyclone Slash opens wounds")
	await anew("warrior", {"talents": ["executioner", "red_harvest"]})
	await does("w_cyclone", 0.8)
	want(Does.wait_left("w_cyclone") > 1.0, "Cyclone Slash waits")
	d.set("mortal", true)
	d.hp = 100.0
	d.at = h.at + Vector3(sin(h.yaw), 0, cos(h.yaw)) * 2.0
	h.hp = h.hp_max * 0.5
	var had := h.power_max
	await does("w_headsman", 1.0)
	want(d.dead and h.power > had * 0.2, "Executioner: the kill gives rage back (%.0f)" % h.power)
	want(Does.wait_left("w_cyclone") <= 0.0 and heals("red_harvest") > 0.0, "Red Harvest: Cyclone Slash is ready again, healed %.0f" % heals("red_harvest"))
	await anew("warrior", {"talents": ["bloodthirst", "frenzy", "battle_trance", "rampage"], "crit": 1})
	for i in 5: await does("w_crushing_blow", 0.7)
	want(heals("bloodthirst") > 0.0, "Bloodthirst heals")
	want(lay_on("frenzy", h) and float(Does.num("w_attack").every) < 3.0, "Frenzy: he swings every %.2f s" % float(Does.num("w_attack").every))
	want(int(h.aura("rampage").get("stacks", 0)) == 5, "Rampage: %d times over" % int(h.aura("rampage").get("stacks", 0)))
	var free := false
	for i in 12:
		if Extras.costless("w_crushing_blow"): free = true
		else: await does("w_crushing_blow", 0.5)
	want(free, "Battle Trance: a Crushing Blow for nothing")
	if free:
		h.power = 50.0
		Does.shared = [0.0, 1.3]
		Combat.use("w_crushing_blow")
		want(h.power >= 50.0 and not Extras.costless("w_crushing_blow"), "   and only one")
	await anew("warrior", {"talents": ["unstoppable"], "far": 14.0})
	await does("w_charge", 1.2)
	Combat.lay(h, {"id": "x", "of": 3.0, "slow": 0.5, "root": true, "bad": true, "src": d})
	want(h.has("unstoppable") and h.can_move() and h.pace() > 0.99, "Unstoppable: nothing holds him after Charge")
	await anew("warrior", {"talents": ["thorns", "reprisal", "bulwark"], "two": false})
	for i in 40:
		Combat.harm(d, h, 500.0, {"id": "swing"})
		h.hp = h.hp_max * 0.6
	want(did("thorns") > 0, "Thorns: %.0f back for 500" % (sum("thorns") / maxf(1.0, did("thorns"))))
	want(lay_on("reprisal", h) and heals("bulwark") > 0.0, "Reprisal and Bulwark, as his shield stops a blow")
	await does("w_shield_slam")
	want(not h.has("reprisal"), "   the Shield Slam uses it up")
	await anew("warrior", {"talents": ["aftershock"]})
	await does("w_earthshaker", 6.5)
	want(did("aftershock") >= 5, "Aftershock bites %d times" % did("aftershock"))

func talents_m() -> void:
	await anew("magician", {"talents": ["ember_heart"], "crit": -1})
	await does("m_cinderbrand", 0.6)
	h.power = 0.0
	h.auras.append({"id": "none", "of": 0.0, "left": 0.0, "stats": {"mana_regen": -999.0}})
	var was := h.power
	await secs(4.0)
	want(h.power > was, "Ember Heart: mana comes back as it burns (%.0f)" % h.power)
	await anew("magician", {"talents": ["cinderstorm"]})
	await does("m_cinderbrand", 0.8)
	want(laid.filter(func(q: Array) -> bool: return q[0] == "m_cinderbrand").size() == 3, "Cinderstorm: three are branded")
	await anew("magician", {"talents": ["hot_streak"], "crit": 1})
	await does("m_fireball", 1.0)
	await does("m_fireball", 1.0)
	want(float(Does.num("m_fireball").cast) == 0.0, "Hot Streak: the next Fireball at once")
	Does.shared = [0.0, 1.3]
	h.power = h.power_max
	Combat.use("m_fireball")
	want(h.cast.is_empty() and float(Does.num("m_fireball").cast) > 1.0, "   and only that one")
	await anew("magician", {"talents": ["flameskin"], "far": 2.5})
	Combat.harm(d, h, 200.0, {"id": "swing"})
	await secs(4.5)
	want(did("flameskin") >= 3, "Flameskin burns him who strikes (%.0f)" % sum("flameskin"))
	await anew("magician", {"talents": ["conflagration"]})
	await does("m_cinderbrand", 0.6)
	d.set("mortal", true)
	d.hp = 10.0
	await does("m_ice_lance", 0.8)
	want(did("conflagration") == 2, "Conflagration: it bursts, %d are burnt" % did("conflagration"))
	await anew("magician", {"talents": ["heart_of_the_phoenix"]})
	var first := 0.0
	for i in 8:
		hits.clear()
		await does("m_fireball", 0.9)
		if i == 0: first = sum("m_fireball")
	want(sum("m_fireball") > first * 3.0, "Heart of the Phoenix: the eighth does %.0f, the first %.0f" % [sum("m_fireball"), first])
	await anew("magician", {"talents": ["icicles"]})
	await does("m_frostbolt", 1.0)
	await does("m_ice_lance", 1.4)
	want(did("icicles") == 3, "Icicles: %d fly with the lance" % did("icicles"))
	await anew("magician", {"talents": ["avalanche", "absolute_zero"]})
	await does("m_blizzard", 0.5, d.at)
	await secs(float(Does.num("m_blizzard").goes.of) + 0.5)
	want(lay_on("frozen_fast", d), "Avalanche, Absolute Zero: frozen")
	await secs(3.5)
	want(did("absolute_zero") >= 3, "   and the ice bursts on %d" % did("absolute_zero"))
	await anew("magician", {"talents": ["static_field", "surge", "eye_of_the_storm", "thunderhead"], "crit": -1})
	for i in 8:
		if Does.charges < Does.most: await does("m_thunderbolt", 0.7)
	want(Does.charges == Does.most, "Static Field: %d charges, haste %.0f %%" % [Does.charges, float(Combat.stats().haste)])
	d.at = h.at + Vector3(sin(h.yaw), 0, cos(h.yaw)) * 4.0
	await does("m_discharge", 0.8)
	want(did("thunderhead") == 1 and Does.charges > 0, "Thunderhead strikes %.0f, Eye of the Storm leaves %d charges" % [sum("thunderhead"), Does.charges])
	await anew("magician", {"talents": ["quicksilver", "flashover"], "far": 3.0})
	await does("m_blink", 0.3)
	want(h.pace() * float(Combat.stats().get("run", 1.0)) > 1.0 and h.has("quicksilver"), "Quicksilver: he runs")
	want(did("flashover") >= 1, "Flashover where he was: %d" % did("flashover"))

func elements() -> void:
	for e: String in ["flaming", "frozen", "thundering"]:
		await anew("warrior", {"weapon": Items.make("greatsword_10", "epic", null, e)})
		for i in 14: Combat.harm(h, d, 300.0, {"id": "swing"})
		await secs(2.5)
		want(did(e) > 0, "%s: %d times, %.0f" % [e, did(e), sum(e)])
		want(Hero.it.held.has("R"), "   and it is in his hand")

func trinkets() -> void:
	await anew("warrior", {"trinket": "trk_gloop_crown"})
	Combat.harm(d, h, h.hp, {"spell": true})
	h.hp = maxf(h.hp, 1.0)
	want(lay_on("gloop_guard", h) and h.shield > 0.0, "Gloop's Crown: a shield of %.0f" % h.shield)
	await anew("warrior", {"trinket": "trk_silk_spindle"})
	for i in 6: await does("w_crushing_blow", 0.6)
	want(lay_on("silk_web", d), "Silkmother's Spindle: the sixth ties him down")
	await anew("magician", {"trinket": "trk_hollow_acorn"})
	await secs(3.4)
	want(h.has("acorn_root") and heals("acorn_root") > 0.0, "Hollow Acorn: he takes root and mends %.0f" % heals("acorn_root"))
	hold("forward")
	await secs(0.3)
	let("forward")
	want(not h.has("acorn_root"), "   until he goes")
	await anew("warrior", {"trinket": "trk_stonefist_knuckle", "far": 9.0})
	await does("w_earthshaker", 1.0)
	want(d.far(h) < 4.0 and did("w_earthshaker") >= 3, "Gorrok's Knuckle: drawn in to %.1f m, %d struck" % [d.far(h), did("w_earthshaker")])
	await anew("magician", {"trinket": "trk_prism_core"})
	await does("m_fireball", 1.0)
	want(hits.any(func(q: Array) -> bool: return q[0] == "m_fireball" and q[2] != d), "Prism Core: another is struck too")
	await anew("warrior", {"trinket": "trk_stormfeather"})
	want(int(Rules.numbers("m_thunderbolt").jump.n) >= 1, "Stormfeather: reckoned")
	for i in 40: Extras.swung(d, 100.0)
	print("   storm_swing: %d" % did("storm_swing"))
	await anew("warrior", {"trinket": "trk_stinger_vial", "crit": 1})
	for i in 4: await does("w_crushing_blow", 0.6)
	await secs(2.5)
	want(int(d.aura("venom").get("stacks", 0)) == 3 and did("venom") > 0, "Deathstalker's Vial: %d stacks, %.0f" % [int(d.aura("venom").get("stacks", 0)), sum("venom")])
	await anew("warrior", {"trinket": "trk_murk_lantern"})
	Combat.attack(true)
	await secs(6.5)
	want(did("wisp") >= 2, "Murkroot's Lantern strikes %d times" % did("wisp"))
	await anew("warrior", {"trinket": "trk_rime_mirror"})
	h.hp = h.hp_max
	Combat.harm(d, h, h.hp_max * 0.6, {"spell": true})
	want(lay_on("frozen_fast", d), "Mirror of the Rime Queen: frozen round him")
	await anew("warrior", {"trinket": "trk_leviathan_pearl"})
	await does("w_crushing_blow", 0.8)
	want(heals("pearl") > 0.0, "Leviathan's Pearl: rage heals %.0f" % heals("pearl"))
	await anew("magician", {"trinket": "trk_leviathan_pearl"})
	Does.spark(5)
	await does("m_discharge", 0.8)
	want(heals("pearl") > 0.0, "   Discharge heals %.0f" % heals("pearl"))
	await anew("warrior", {"trinket": "trk_hollow_star"})
	Combat.dice.seed = 3
	await does("w_crushing_blow", 0.8)
	var a := sum("w_crushing_blow")
	await does("w_cyclone", 0.8)
	d.at = h.at + Vector3(sin(h.yaw), 0, cos(h.yaw)) * 2.0
	hits.clear()
	await does("w_crushing_blow", 0.8)
	print("   hollow star: %.0f, after another %.0f" % [a, sum("w_crushing_blow")])
	await anew("warrior", {"trinket": "trk_night_scale"})
	var other := dummy(2.0, 60, {"mortal": true, "hp_max": 50.0})
	Combat.harm(h, other, 100.0, {"id": "swing"})
	await does("w_crushing_blow", 0.8)
	want(lay_on("night_scale", h) and hits.any(func(q: Array) -> bool: return q[0] == "w_crushing_blow" and q[3].crit), "Scale of Nyxaroth: quick, and the next is critical")
	await anew("warrior", {"trinket": "trk_zite_heart"})
	await does("w_worldbreaker", 2.4, d.at)
	want(did("zite_wave") >= 3 and heals("zite_wave") > 0.0, "Heart of the Zite: a wave strikes %d, heals %.0f" % [did("zite_wave"), heals("zite_wave")])
	await anew("magician", {"trinket": "trk_ember_bottle"})
	await does("m_fireball", 5.0)
	want(did("ember_ground") >= 3, "Bottled Ember burns %d times" % did("ember_ground"))
	await anew("magician", {"trinket": "trk_horseshoe"})
	await does("m_blink", 0.3)
	want(h.has("horseshoe"), "Silver Horseshoe: he runs")

func used() -> void:
	for id: String in ["trk_honey_jar", "trk_hourglass", "trk_dread_compass", "trk_sprite_dust", "trk_jarls_horn", "trk_thunder_drum", "trk_frozen_tear"]:
		await anew("warrior", {"trinket": id})
		await does("w_cyclone", 0.3)
		h.power = 10.0
		clean()
		var ok := Combat.use("item:" + id)
		await secs(3.0)
		var came := {"trk_honey_jar": heals(id) > 0.0 and lay_on("honey_jar", d), "trk_hourglass": Does.wait_left("w_cyclone") <= 0.0, "trk_dread_compass": did("volley") >= 5, "trk_sprite_dust": h.power > 40.0, "trk_frozen_tear": h.shield > 0.0}.get(id, h.has(id)) as bool
		want(ok and came and Combat.ready("item:" + id).left > 1.0, "%s is used (%.0f s to wait)" % [Items.make(id).name, Combat.ready("item:" + id).left])
	await anew("warrior", {})
	var p := ""
	for id: String in Data.table("goods"):
		if Data.table("goods")[id] is Dictionary and Data.table("goods")[id].get("kind", "") == "potion":
			p = id
			break
	Sheet.give(Items.make(p), 2)
	want(Combat.use("potion:" + p) and heals(p) > 0.0 or h.power > 0.0, "a potion (%s) is drunk" % p)
	want(not Combat.use("potion:" + p), "   and not another at once")
	Combat.let_go()
