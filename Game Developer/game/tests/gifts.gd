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
var eye := NAN
func anew(cls: String, o := {}) -> void:
	Combat.let_go()
	var s := World.spot("start")
	if is_nan(eye): eye = main.view.yaw
	main.view.yaw = eye
	await tp(s.x, s.z)
	_be(cls, 60, o.get("two", true), "rare")
	for id: String in Rules.abilities(cls): Sheet.known[id] = maxi(1, int(Sheet.known.get(id, 0)))      # those a talent gives as well
	for id: String in o.get("talents", []):
		Sheet.points[id] = int(Talents.rows()[id].max)
	if o.has("trinket"): Sheet.gear.trinket1 = Items.make(o.trinket)
	if o.has("weapon"): Sheet.gear.weapon = o.weapon
	if o.has("second"): Sheet.gear.offhand = o.second
	Sheet.stale()
	Bus.it.stats_changed.emit()
	Hero.it.dress_sheet()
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
	await once()

## How hard an ability strikes on the average, its spread and its luck taken out: so many of them on whoever stands there.
func _mean(id: String) -> float: return sum(id) / maxf(1.0, did(id))

func _kill() -> void:
	var w := dummy(3.0, 60, {"mortal": true, "hp_max": 10.0})
	Combat.harm(h, w, 1e6, {"id": "swing"})
	Combat.others.erase(w)

func executioner() -> void:
	var X := {}
	var main_ := Data.table("abilities").keys().filter(func(id: String) -> bool: return not id.begins_with("_") and Rules.ability(id).get("main", false))
	want(main_.size() == 10, "Executioner: ten main skills")
	for id: String in main_:
		await anew("warrior", {"talents": ["executioner"], "two": id != "w_shield_slam"})
		X = Extras.on("executioner")
		var at: Variant = d.at if Rules.ability(id).aim == "place" else null
		if id == "w_headsman": d.hp = d.hp_max * 0.1
		Combat.dice.seed = 5
		await does(id, 2.2, at)
		var plain := sum(id)
		_kill()
		d.at = h.at + Vector3(sin(h.yaw), 0, cos(h.yaw)) * 2.2
		h.hp = h.hp_max * 0.3
		clean()
		var had: bool = h.has("executioner") and Combat.ready(id).glow and not Combat.ready("w_hamstring").glow
		await does("w_hamstring", 0.7)
		had = had and h.has("executioner")
		if id == "w_headsman": d.hp = d.hp_max * 0.1
		d.at = h.at + Vector3(sin(h.yaw), 0, cos(h.yaw)) * (9.0 if id == "w_skyfall" else 2.2)
		for i in 2: Combat.others[1 + i].at = d.at + Vector3(1.5 - 3.0 * i, 0, 0)
		Combat.dice.seed = 5
		clean()
		await does(id, 2.2, d.at if at != null else null)
		var more := sum(id) / plain * 100.0 - 100.0
		want(had and not h.has("executioner") and absf(more - float(X.v)) < 1.0, "Executioner: %s does %.1f %% more, heals %.1f %% of it" % [id, more, heals("executioner") / sum(id) * 100.0])
		want(absf(heals("executioner") / sum(id) - float(X.w) / 100.0) < 0.01, "   (%.0f %%)" % float(X.w))
		if not id in ["w_crushing_blow", "w_blood_frenzy"]: continue
		clean()
		Combat.dice.seed = 5
		await does(id, 2.2)
		want(heals("executioner") == 0.0 and sum(id) < plain * 1.02, "   once")
	await anew("warrior", {"talents": ["executioner"]})
	_kill()
	Combat.lift(h, "executioner")
	await secs(3.0)
	_kill()
	var soon := h.has("executioner")
	await secs(2.2)
	_kill()
	want(not soon and h.has("executioner"), "   another only 5 s after the last")
	await secs(20.2)
	want(not h.has("executioner"), "   and after 20 s it is gone")

## Eight seconds, all round him; he turns wide, uses nothing else, and nothing ends or slows it.
func bladestorm() -> void:
	await anew("warrior", {"talents": ["bladestorm"]})
	if not want(Does.known("w_bladestorm") > 0 and not Rules.numbers("w_bladestorm").is_empty(), "Bladestorm is his"): return
	var G: Dictionary = Does.num("w_bladestorm").goes
	Combat.lay(h, {"id": "x", "of": 20.0, "slow": 0.5, "bad": true, "src": d})
	Does.shared = [0.0, 1.3]
	var began := Combat.clock
	want(Combat.use("w_bladestorm") and not h.has("x"), "Bladestorm: he is off, and what slowed him falls off")
	await secs(1.0)
	Combat.lay(h, {"id": "x", "of": 20.0, "root": true, "stun": true, "bad": true, "src": d})
	for id: String in ["w_crushing_blow", "w_charge", "w_iron_skin", "w_bladestorm"]: Combat.use(id)
	act("dodge")
	act("jump")
	Mounts.owned["mount_moonstag"] = true
	want(not Combat.use("mount:mount_moonstag") and Folk.riding() == "", "   and no mount")
	await secs(0.3)
	want(not h.has("x") and not h.has("w_iron_skin") and h.has("w_bladestorm") and Hero.it.dash.is_empty() and Hero.it.ground, "   no other skill, no dodge, no jump, and nothing holds him")
	hold("forward")
	await secs(1.2)
	var fast := Hero.it.v.length()
	let("forward")
	hold("back")
	await secs(0.5)
	var still := Hero.it.v.normalized().dot(Vector3(sin(main.view.yaw), 0, cos(main.view.yaw)))
	await secs(1.2)
	var round_ := Hero.it.v.normalized().dot(Vector3(sin(main.view.yaw), 0, cos(main.view.yaw)))
	let("back")
	want(fast > 5.0 and still > 0.5 and round_ < -0.5, "   he runs %.1f m/s; half a second after he would turn back he still goes on, after 1.7 he comes" % fast)
	while h.has("w_bladestorm") and Combat.clock < began + 12.0: await step()
	var t := Combat.clock - began
	want(absf(t - float(G.of)) < 0.1, "   %.1f s" % t)
	want(absf(Does.wait_left("w_bladestorm") + t - 60.0) < 1.0, "   a minute to wait")
	await anew("warrior", {"talents": ["bladestorm", "steel_tempest"]})
	await does("w_bladestorm", 0.0)
	while h.has("w_bladestorm"): await step()      # each hit holds the clock for a moment
	var n := hits.filter(func(q: Array) -> bool: return q[0] == "w_bladestorm" and q[2] == d).size()
	var blade := sum("w_bladestorm")
	want(n == 16, "   %d beats on one, now %.1f m away" % [n, d.far(h)])
	await anew("warrior", {"talents": ["bladestorm"]})
	await does("w_steelstorm", 4.0)
	say("   Bladestorm %.1f times Storm of Steel" % (blade / sum("w_steelstorm")))
	want(Does.num("w_steelstorm").goes.of == 3.0 and Does.num("w_steelstorm").cd == 10.0, "   that one lasts %.0f s and waits %.0f" % [Does.num("w_steelstorm").goes.of, Does.num("w_steelstorm").cd])

## A great weapon in each hand: two swings, each by its own speed, with its own fire and family; and none without the talent.
func warcrime() -> void:
	var one_ := Items.make("greatsword_10", "rare", null, "flaming")
	var two_ := Items.make("greatmace_10", "rare", null, "frozen")
	await anew("warrior", {"weapon": one_, "second": two_})
	Combat.attack(true)
	await secs(8.0)
	want(not Hero.it.twin and Hero.it.held.has("back2") and not Hero.it.held.has("L") and hits.all(func(q: Array) -> bool: return not q[3].get("off", false)) and did("frozen") == 0, "Two great weapons without Warcrime: the second hangs on his back and does nothing")
	await anew("warrior", {"weapon": one_, "second": two_, "talents": ["warcrime", "weapon_lore", "bladestorm"]})
	want(Hero.it.twin and Hero.it.held.has("L") and not Hero.it.held.has("back2") and Hero.it.arms_l == "greatmace", "Warcrime: one in each hand")
	var W := Does.num("w_attack")
	var rage := [0.0, 0.0]
	var began := Combat.clock
	Combat.attack(true)
	while Combat.clock < began + 60.0:
		h.power = 0.0
		var was := hits.size()
		await step()
		for q: Array in hits.slice(was): if q[0] == "swing" and h.power > 0.0: rage[1 if q[3].get("off", false) else 0] = maxf(rage[1 if q[3].get("off", false) else 0], h.power)
	var R := hits.filter(func(q: Array) -> bool: return q[0] == "swing" and not q[3].get("off", false))
	var L := hits.filter(func(q: Array) -> bool: return q[0] == "swing" and q[3].get("off", false))
	want(absf(R.size() - 60.0 / float(W.every)) <= 1.5 and absf(L.size() - 60.0 / float(W.off.every)) <= 1.5, "   in a minute %d swings of the right, one every %.2f s, and %d of the left, one every %.2f" % [R.size(), W.every, L.size(), W.off.every])
	var mean := func(l: Array) -> float: return l.reduce(func(a: float, q: Array) -> float: return a + q[3].raw, 0.0) / l.size()
	var blow_l: float = (W.off.min + W.off.max) * 0.5
	want(absf(mean.call(L) / blow_l - 1.0) < 0.08 and absf(mean.call(R) / ((W.min + W.max) * 0.5) - 1.0) < 0.08, "   the left does %.0f, the right %.0f" % [mean.call(L), mean.call(R)])
	want(absf(rage[1] / rage[0] - 0.5 * float(two_.speed) / float(one_.speed)) < 0.06, "   the left gives %.1f rage, the right %.1f" % [rage[1], rage[0]])
	want(did("flaming") > 0 and did("frozen") == L.size(), "   each has its own fire: aflame %d bites, frosted %d times" % [did("flaming"), did("frozen")])
	Combat.attack(false)
	await secs(1.0)
	laid.clear()
	for i in 400: Combat.harm(h, d, 10.0, {"id": "swing"})
	var right := laid.filter(func(q: Array) -> bool: return q[0] == "dazed").size()
	for i in 400: Combat.harm(h, d, 10.0, {"id": "swing", "off": true})
	want(right == 0 and lay_on("dazed", d), "   and its own lore: the mace in the left stuns, the sword does not")
	clean()
	await does("w_crushing_blow", 0.9)
	want(did("w_crushing_blow") == 1 and did("frozen") == 0 and d.has("flaming"), "   a skill is the right hand's (%d, %d, %s)" % [did("w_crushing_blow"), did("frozen"), d.has("flaming")])
	want(Hero.it.held.L.get_parent() == Hero.it.fig.place("L"), "   the second in his hand")
	await does("w_bladestorm", 1.0)
	want(Hero.it.storms and Hero.it.held.L.get_parent() == Hero.it.fig.place("back2"), "   in the Bladestorm on his back: both hands swing the first")
	while h.has("w_bladestorm"): await step()
	await secs(1.0)
	want(not Hero.it.storms and Hero.it.held.L.get_parent() == Hero.it.fig.place("L"), "   and then in his hand again")

## A skill's whole sound is heard once a use, however many it strikes and however often (Melvin, SD, 2026-12-31: the horn of Storm of Steel blew at every beat).
func once() -> void:
	var bad: Array[String] = []
	var n := 0
	for cls: String in ["warrior", "magician"]:
		for id: String in Rules.abilities(cls):
			var N := Rules.numbers(id)
			if N.is_empty() or N.kind in ["passive", "swing"]: continue
			await anew(cls, {"two": id != "w_shield_slam", "far": 12.0 if id == "w_charge" else 2.4 if cls == "warrior" else 7.0})
			if N.has("under"): d.hp = d.hp_max * 0.1
			Does.charges = 3
			Snd.heard.clear()
			await does(id, 2.5 + minf(4.0, float((N.get("goes", {}) as Dictionary).get("of", 0.0))), d.at if N.aim in ["place", "line"] else null)
			n += 1
			var many := {}
			for s: String in Snd.heard: many[s] = int(many.get(s, 0)) + 1
			for s: String in many:
				if many[s] > 2 and Snd.has(s) and s.get_slice("_", s.get_slice_count("_") - 1) not in ["hit", "foe", "turn", "attack"] and s.begins_with(cls[0] + "_") and _long(s) > 0.6: bad.append("%s: %s %d times, %.1f s" % [id, s, many[s], _long(s)])
	want(bad.is_empty(), "%d skills, each with its whole sound once or twice a use %s" % [n, "; ".join(bad)])

func _long(s: String) -> float:
	var a := load(Snd.DIR + str(Snd.it.index.sounds[s].f[0])) as AudioStream
	return a.get_length() if a else 0.0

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
	for i in 1000: Combat.harm(h, d, 10.0, {"id": "w_crushing_blow"})
	var stuns := laid.filter(func(q: Array) -> bool: return q[0] == "dazed").size()
	var V := float(Extras.on("weapon_lore").v)
	want(absf(stuns / 10.0 - V) < 2.5 and float(d.aura("dazed").of) == 2.0 and d.is_("stun"), "Weapon Lore, mace: %.1f %% of the blows stun for %.0f s (%.0f %%)" % [stuns / 10.0, float(d.aura("dazed").get("of", 0.0)), V])
	want(hits.all(func(q: Array) -> bool: return absf(q[1] - hits[0][1]) < 1.0), "   and none strikes harder than another")
	d.rank = "boss"
	Combat.lift(d, "dazed")
	for i in 100: Combat.harm(h, d, 10.0, {"id": "w_crushing_blow"})
	want(not d.is_("stun"), "   a boss is not stunned")
	await anew("warrior", {"talents": ["gorestorm"]})
	await does("w_cyclone")
	want(lay_on("w_open_wounds", d), "Gorestorm: Cyclone Slash opens wounds")
	await executioner()
	await bladestorm()
	await warcrime()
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
	await phoenix()
	await fires()
	await frosts()
	await thunders()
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

## The wild phoenix: only of one who is badly hurt, one at a time, as hard as a Fireball, and gone with him.
func phoenix() -> void:
	await anew("magician", {"talents": ["heart_of_the_phoenix"]})
	for i in 40: Extras.wild(d)
	want(not Called.has("wild_phoenix"), "Heart of the Phoenix: none for one who is whole")
	d.hp = d.hp_max * 0.28
	d.set("mortal", true)
	var came := 0
	for i in 400:
		Extras.wild(d)
		if Called.has("wild_phoenix"):
			came += 1
			Called.clear("wild_phoenix")
	want(absf(came / 4.0 - 30.0) < 7.0, "   %.0f %% of the Fireballs call one" % (came / 4.0))
	while not Called.has("wild_phoenix"): Extras.wild(d)
	for i in 50: Extras.wild(d)
	want(Called.list.filter(func(t: Called.Thing) -> bool: return t.id == "wild_phoenix").size() == 1, "   one at a time")
	clean()
	await secs(12.2)
	var N := Does.num("m_fireball")
	want(did("wild_phoenix") == 4, "   it strikes %d times in 12 s" % did("wild_phoenix"))
	var n := 0.0
	for q: Array in hits: if q[0] == "wild_phoenix": n = maxf(n, q[3].raw)
	want(n >= N.min and n <= N.max * 1.001, "   %.0f before its armour, a Fireball %.0f to %.0f" % [n, N.min, N.max])
	Combat.harm(h, d, 1e9, {"id": "swing"})
	await secs(0.2)
	want(d.dead and not Called.has("wild_phoenix"), "   and gone with him")

func fires() -> void:
	for t: Array in [["slow_burn", []], ["pyre", []]]:
		await anew("magician", {})
		var was: Dictionary = Does.num("m_fireball").lays[0].duplicate()
		await anew("magician", {"talents": [t[0]]})
		var now: Dictionary = Does.num("m_fireball").lays[0]
		if t[0] == "slow_burn":
			want(is_equal_approx(float(now.of), float(was.of) + 5.0) and is_equal_approx(float(now.dot), float(was.dot)), "Slow Burn: a Fireball burns %.0f s, not %.0f, each bite as before" % [now.of, was.of])
			await does("m_fireball", float(now.of) + 2.0)
			var S: float = hits.filter(func(q: Array) -> bool: return q[0] == "m_fireball" and q[3].dot).reduce(func(a: float, q: Array) -> float: return a + q[3].raw, 0.0)
			want(absf(S / float(now.dot) - float(now.of) / float(now.tick)) < 0.05, "   %.2f bites" % (S / float(now.dot)))
		else:
			await does("m_fireball", 0.9)
			await does("m_fireball", 0.9)
			await does("m_fireball", 0.9)
			want(int(d.aura("m_fireball").stacks) == 2, "Pyre: twice over, not more")
	await anew("magician", {"talents": ["sunfire"], "far": 7.0})
	Sheet.known.m_dragon = 1
	Dawnling.school = "frost"
	Dawnling.out = false
	Dawnling.calls()
	Combat.harm(h, d, 1.0, {"id": "swing"})
	await secs(9.0)
	want(d.has("sunfire") and d.has("m_dragon_burn") and did("m_dragon_burn") >= 4 and did("m_dragon") > 0 and hits.all(func(q: Array) -> bool: return q[0] != "m_dragon" or q[3].school == "fire"), "Sunfire: whom the dragon is at burns (%d bites), and it breathes fire" % did("m_dragon_burn"))
	var other: Unit = Combat.others[1]
	var F_ := Does.num("m_fireball").merged({"min": 100.0, "max": 100.0, "crit": -999.0}, true)
	var on_it: float = Rules.against(100.0, F_, h, d).amount
	var on_other: float = Rules.against(100.0, F_, h, other).amount
	want(not other.has("sunfire") and absf(on_it / on_other * 100.0 - 100.0 - float(Extras.on("sunfire").v)) < 0.1, "   her fire does %.0f there and %.0f on another (%s)" % [on_it, on_other, other.has("sunfire")])
	Dawnling.calls()
	await secs(8.0)
	want(not d.has("sunfire") and Dawnling.it == null, "   and it goes out when the dragon has left (%s, %s)" % [d.has("sunfire"), Dawnling.it])

func frosts() -> void:
	await anew("magician", {"talents": ["cold_blood", "frozen_heart"], "crit": -1})
	var plain := float(Combat.stats().armour)
	h.power = 0.0
	Combat.lay(h, {"id": "none", "of": 0.0, "stats": {"mana_regen": -999.0}, "hidden": true})
	var n := 0
	for i in 400:
		Combat.lift(h, "cold_blood")
		Combat.harm(h, d, 5.0, {"id": "m_frostbolt", "school": "frost"})
		if h.has("cold_blood"): n += 1
	want(absf(n / 4.0 - 30.0) < 7.0, "Cold Blood: %.0f %% of her frost" % (n / 4.0))
	for i in 40: Combat.harm(h, d, 5.0, {"id": "m_frostbolt", "school": "frost"})
	var armour := float(Combat.stats().armour)
	want(int(h.aura("cold_blood").stacks) == 1 and absf(armour / plain * 100.0 - 100.0 - float(Extras.on("frozen_heart").v)) < 1.0, "   once on her; Frozen Heart: %.0f %% more armour" % (armour / plain * 100.0 - 100.0))
	Combat.harm(h, d, 5.0, {"id": "m_fireball", "school": "fire"})
	var gives: float = h.aura("cold_blood").power
	await secs(10.1)
	want(not h.has("cold_blood") and is_equal_approx(gives * 10.0, h.power_max * float(Extras.on("cold_blood").v) / 100.0) and float(Combat.stats().armour) == plain, "   %.0f mana over 10 s, then it is gone" % (gives * 10.0))
	for i in 60: Combat.harm(h, d, 5.0, {"id": "m_fireball", "school": "fire"})
	want(not h.has("cold_blood"), "   and not from fire")

func thunders() -> void:
	await anew("magician", {"talents": ["grounded"], "crit": -1})
	var guard := float(Combat.stats().guard)
	hold("forward")
	await secs(0.6)
	var runs := h.has("grounded")
	let("forward")
	await secs(0.4)
	var soon := h.has("grounded")
	await secs(0.3)
	want(not runs and not soon and h.has("grounded") and absf(float(Combat.stats().guard) - guard - 8.0) < 0.01, "Grounded: half a second after she stands (%.0f %% less, %.0f %% of spells)" % [Combat.stats().guard, Combat.stats().guard_spell])
	await does("m_frostbolt", 0.2)
	want(h.has("grounded"), "   casting is standing")
	hold("forward")
	await secs(0.1)
	let("forward")
	want(not h.has("grounded") and float(Combat.stats().guard) == guard, "   and it goes with the first step (%s, %.0f)" % [h.has("grounded"), Combat.stats().guard])
	await anew("magician", {"talents": ["static_overload"], "crit": -1})
	var O := Extras.on("static_overload")
	if not want(not O.is_empty(), "Static Overload is hers"): return
	for i in 60:
		Does.waits.clear()
		h.power = h.power_max
		(Does.deeds.m as Magician)._leaps(Does.num("m_chain_lightning"), d, [], 1.0)
		await step(2)
	await secs(1.0)
	var leapt := hits.filter(func(q: Array) -> bool: return q[0] == "m_chain_lightning" and q[2] != d)
	var over := hits.filter(func(q: Array) -> bool: return q[0] == "static_overload")
	want(absf(100.0 * over.size() / leapt.size() - float(O.v)) < 14.0 and over.all(func(q: Array) -> bool: return q[2] != d), "Static Overload: %d of %d leaps (%.0f %%), never on the first" % [over.size(), leapt.size(), float(O.v)])
	var a: float = leapt.reduce(func(x: float, q: Array) -> float: return x + q[1], 0.0) / leapt.size()
	var b: float = over.reduce(func(x: float, q: Array) -> float: return x + q[1], 0.0) / maxf(1.0, over.size())
	want(absf(b / a - float(O.w) / 100.0) < 0.06, "   and %.0f %% of what the leap did" % (b / a * 100.0))

func elements() -> void:
	for e: String in ["flaming", "frozen", "thundering"]:
		await anew("warrior", {"weapon": Items.make("greatsword_10", "epic", null, e)})
		for i in 40: Combat.harm(h, d, 300.0, {"id": "swing"})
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
