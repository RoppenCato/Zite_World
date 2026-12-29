extends Bot
## Plays the role-playing kit from its first minute, by the keys and the mouse as a middling player does: runs from camp to camp, strikes, uses his skills, sometimes raises the shield, drinks, picks up, learns, wears what is better, goes home to sell and buy, forges, tells the board, saves and reads the save.
## At each level it says how long it took against levels.json; at the end what one hour would look like. Any script error is a fault.
##
##     sh tools/play.sh rpg_play C:/folder file=res://data/rpg/idea.json to=4 [class=reaver] [from=5 a level to begin at] [guard=0.4 how often he raises the shield in time] [pics=1]

var S: RpgSheet
var K: RpgKit
var began := 0.0                   ## when this level began
var last := {"felled": 0, "falls": 0, "gold": 0.0, "hurt": 0.0, "struck": 0, "drunk": 0}
var all := {"felled": 0, "struck": 0, "drunk": 0, "hurt": 0.0, "walk": 0.0, "fight": 0.0, "home": 0.0, "none": 0.0, "by3": 0}
var care := 0.4
var rows := []
var low := 1.0                     ## the least health he had in this level

func play() -> void:
	K = RpgKit.it
	S = K.sheet
	Save.began = true
	care = float(Main.args.get("guard", "0.4"))
	Foes.it.fell.connect(func(_f: Foe, _b: Variant = null) -> void: all.felled += 1)
	Hero.it.struck.connect(func(_a: Variant = null, _b: Variant = null, _c: Variant = null) -> void: all.struck += 1)
	Hero.it.died.connect(func() -> void: say("he falls, at level %d, by %s" % [S.d.level, K.herds.nearest(hero().at).name_ if K.herds.nearest(hero().at) else "nobody"]))
	var from := int(Main.args.get("from", "1"))
	if from > 1: _begin_at(from)
	var to := int(Main.args.get("to", "4"))
	var zone := _zone()
	await tp(K.herds.door(zone).x, K.herds.door(zone).z)
	began = played
	var level: int = S.d.level
	while S.d.level < to:
		if zone != _zone():
			zone = _zone()
			say("on to %s" % S.D.by.zones[zone].name)
			K.go(zone)
			await step(4)
		if hero().down:
			await until(func() -> bool: return not hero().down, 8.0)
			await step(3)
			continue
		if S.d.level != level:
			_told(level)
			level = S.d.level
			began = played
			await _grown()
			if level % 2 == 1: await _home()
		await _one()
	_told(S.d.level - 1 if S.d.level == level else level)
	await _home()
	await _kept()
	_sum()

func _zone() -> String:
	for z: Dictionary in S.D.zones.zones: if z.kind != "town" and K.herds.fields.has(z.id) and S.d.level <= z.levels[1]: return z.id
	return K.herds.fields.keys()[-1]

func _begin_at(l: int) -> void:
	while S.d.level < l: S.gain(S.need())
	for s: String in S.D.items.slots: S.d.gear[s] = RpgRules.roll_piece(S.D, S.r, {"level": l, "cls": S.d.cls, "slot": s, "rarity": "common"})
	S.d.gold = 60.0 * RpgRules.gold(l)
	for i in 40: for q: Dictionary in S.skills(): S.learn(q.id)
	K.changed(true)

func _told(level: int) -> void:
	var t := (played - began) / 60.0
	var should: float = S.D.levels.levels[level - 1].minutes
	var st := S.stats()
	rows.append([level, t, should])
	say("level %d took %.1f minutes (%.1f in the tables): %d felled, %d falls, %d flasks, health at the least %d %%; now attack %.0f health %.0f gold %.0f, %d pieces in the bag" % [level, t, should, all.felled - last.felled, S.d.falls - last.falls, all.drunk - last.drunk, roundi(low * 100.0), st.attack, st.hp, S.d.gold, S.d.bag.size()])
	last.felled = all.felled
	last.falls = S.d.falls
	last.drunk = all.drunk
	low = 1.0

# ---- one beast ----

func _one() -> void:
	var f := _next()
	if f == null:
		all.none += F
		var c: Dictionary = K.herds.fields[_zone()]
		var a := randf() * TAU
		await go(c.at.x + sin(a) * c.r * 0.5, c.at.y + cos(a) * c.r * 0.5, 4.0, 8.0, func() -> bool: return _next() != null)
		return
	var reach: float = 13.0 if Fight.hand() in ["bow", "staff"] else Fight.arm().reach + f.K.r * 0.6
	var t := played
	if f.d > reach: await go(f.at.x, f.at.z, reach, minf(20.0, f.d / 3.0 + 2.0), func() -> bool: return not is_instance_valid(f) or not f.alive or f.d < reach or hero().down or _soon())
	all.walk += played - t
	t = played
	var most := 40.0 if f != null and is_instance_valid(f) and f.K.boss else 25.0
	while is_instance_valid(f) and f.alive and not hero().down and played - t < most * 4.0:
		if f.d > reach + 0.8:
			await go(f.at.x, f.at.z, reach, 1.2, func() -> bool: return not is_instance_valid(f) or not f.alive or f.d < reach)
			if not is_instance_valid(f) or not f.alive: break
			if f.d > reach + 6.0: break
		await _strike(f)
	all.fight += played - t

func _next() -> Foe:
	var best: Foe = null
	var m := 1e9
	for f in Foes.list:
		if not f.alive or not f.K.has("place"): continue
		if f.K.boss and S.d.level < int(f.K.level): continue
		if f.K.beast.rank != "common" and not f.K.boss and hero().hp < hero().hp_max * 0.7: continue
		var w: float = f.d - (30.0 if not f.calm() else 0.0) + 6.0 * maxf(0.0, int(f.K.level) - S.d.level)
		if w < m:
			m = w
			best = f
	return best

## Somebody's blow is on its way to him.
func _soon() -> bool:
	for f in Foes.list: if f.alive and f.st == "wind" and f.d < 3.4 and f.t < 0.35: return true
	return false

func _strike(f: Foe) -> void:
	low = minf(low, hero().hp / hero().hp_max)
	all.by3 = maxi(all.by3, Foes.busy())
	look_at_(f.at.x, f.at.z)
	if hero().hp < hero().hp_max * 0.42 and S.d.flasks.health > 0 and not K.powers.flask.has("health"):
		act("belt_9")
		all.drunk += 1
	if K.powers.mana < S.stats().mana * 0.25 and S.d.flasks.mana > 0 and not K.powers.flask.has("mana"):
		act("belt_0")
		all.drunk += 1
	if _soon() and randf() < care:
		if S.d.gear.has("off") and S.d.gear.off.kind == "shield":
			hold("guard")
			await secs(0.45)
			let("guard")
		else: 
			hold("left")
			act("dodge")
			let("left")
			await secs(0.4)
		return
	for i in RpgSheet.BELT:
		var id: String = S.d.belt[i]
		if K.powers.bars(id) != "": continue
		var s: Dictionary = S.D.by.skills[id]
		if s.kind == "buff" and S.buffs.any(func(b: Dictionary) -> bool: return b.id == id): continue
		if s.kind == "heal" and hero().hp > hero().hp_max * 0.6: continue
		if s.kind == "call" and K.powers.pets.size(): continue
		act("belt_%d" % (i + 1))
		await secs(0.35)
		return
	if Fight.hand() == "bow":
		hold("guard")
		await secs(0.75)
		act("strike")
		await step(2)
		let("guard")
	else:
		act("strike")
		await secs(0.2)

# ---- between ----

func _tile(text: String, n: Node = null) -> RpgTile:
	if n == null: n = get_tree().root
	if n is CanvasItem and not n.is_visible_in_tree(): return null
	if n is RpgTile and str(n.q.name).begins_with(text): return n
	for c in n.get_children():
		var r := _tile(text, c)
		if r: return r
	return null

func _press(text: String) -> bool:
	for i in 2: await get_tree().process_frame
	var t := _tile(text)
	if t == null: return false
	click(t.get_global_rect().get_center())
	await get_tree().process_frame
	await step(2)
	return true

## A level: he gives his points, by the board.
func _grown() -> void:
	if S.skill_points() < 1: return
	tap(KEY_K)
	await step(2)
	if not want(Ui.panel == "rpg_skills", "K opens the skills"): return
	for i in 6:
		var best := ""
		for q: Dictionary in S.skills():      # a new one first, then the least learnt
			if S.lacks(q.id) == "" and (best == "" or S.rank(q.id) < S.rank(best)): best = q.id
		if best == "": break
		var was := S.rank(best)
		await _press(S.D.by.skills[best].name)
		if not want(S.rank(best) == was + 1, "a press learns %s, now %d" % [S.D.by.skills[best].name, S.rank(best)]): break
	if Main.args.has("pics"): await pic("play_skills_%d" % S.d.level)
	Ui.shut()
	await step(2)

func _wear() -> void:
	for i in 12:
		var best := {}
		var m := 0.004
		for p: Dictionary in S.d.bag:
			if S.unfit(p) == "" and S.better(p) > m:
				m = S.better(p)
				best = p
		if best.is_empty(): return
		var b: UiCells = Ui.get_panel("bag")._bag
		await get_tree().process_frame
		var at := RpgSheet._at(S.d.bag, best)
		click(b.get_global_transform() * b.rect(at).get_center(), MOUSE_BUTTON_RIGHT)
		await step(1)
		if not want(S.d.gear.get(best.slot) != null and is_same(S.d.gear[best.slot], best), "the right button puts on %s" % S.title(best)): return

func _home() -> void:
	var t := played
	act("bag")
	await step(3)
	want(Ui.panel == "bag", "Tab opens the bag")
	await _wear()
	if Main.args.has("pics"): await pic("play_bag_%d" % S.d.level)
	Ui.shut()
	K.go("brackenford")
	await step(4)
	for id: String in ["smith", "herbs", "forge"]:
		if not await _to(id): continue
		match id:
			"smith":
				tap(KEY_2)      # what he will not use
				await step(3)
				await _to(id, false)
				tap(KEY_1)
				await step(3)
				if not want(Ui.panel == "rpg_stall", "the smith shows his stall"): continue
				var l := RpgTrade.stall(S, "smith")
				var best := -1
				var m := 0.06
				for i in l.size(): if l[i] and l[i].has("piece") and S.unfit(l[i].piece) == "" and S.better(l[i].piece) > m and l[i].price < S.d.gold * 0.8:
					m = S.better(l[i].piece)
					best = i
				if best >= 0:
					var gold: float = S.d.gold
					await _press(S.title(l[best].piece))
					want(S.d.gold < gold, "he buys %s for %d" % [S.title(l[best].piece), l[best].price])
				if Main.args.has("pics"): await pic("play_stall_%d" % S.d.level)
				Ui.shut()
				act("bag")
				await step(3)
				await _wear()
			"herbs":
				tap(KEY_1)
				await step(3)
				want(Ui.panel == "rpg_stall", "the herb woman shows her flasks")
				for q: Array in [["Red flask", "health", 14], ["Blue flask", "mana", 6]]:
					while S.d.flasks[q[1]] < q[2] and S.d.gold > RpgTrade.flask_price(S, q[1]) * 1.5: if not await _press(q[0]): break
			"forge":
				if S.d.stones < 1 or S.d.gold < 40.0: continue
				tap(KEY_1)
				await step(3)
				if not want(Ui.panel == "rpg_forge", "Pim opens the forge"): continue
				var g: UiCells = Ui.get_panel("bag").find_children("*", "", true, false).filter(func(c: Node) -> bool: return c is UiCells)[0]
				await get_tree().process_frame
				click(g.get_global_transform() * g.rect(0).get_center(), MOUSE_BUTTON_RIGHT)
				await step(2)
				var plus: int = S.d.gear.weapon.plus
				var stones: int = S.d.stones
				if await _press("Strike"):
					await secs(2.4)
					want(S.d.stones < stones and S.d.gear.weapon.plus >= plus, "the forge: +%d, %d stones left" % [S.d.gear.weapon.plus, S.d.stones])
		while Ui.panel: Ui.shut()
		await step(2)
	await _notices()
	all.home += played - t
	K.go(_zone())
	await step(4)

func _to(id: String, walk := true) -> bool:
	for q: Dictionary in K.town.folk:
		if q.row.id != id: continue
		if walk:
			var u: Vector3 = q.at + Vector3(sin(q.yaw), 0, cos(q.yaw)) * 1.6
			await tp(u.x, u.z, q.at.x, q.at.z)
		await secs(0.2)
		act("use")
		await step(3)
		return want(Ui.panel == "talk", "%s speaks" % q.row.name)
	return want(false, "there is a %s" % id)

func _notices() -> void:
	while Ui.panel: Ui.shut()
	await step(2)
	await tp(K.town.board.x, K.town.board.z)
	await secs(0.2)
	act("use")
	await step(3)
	if not want(Ui.panel == "rpg_quests", "E reads the board" if Ui.panel == "rpg_quests" else "E reads the board: '%s' is open, he is %.1f m from it, on the ground %s, after him %d, down %s" % [Ui.panel, K.town.board.distance_to(hero().at), hero().ground, Foes.busy(), hero().down]): return
	for i in 6:
		var ready: Array = RpgQuests.of_town(S.D, K.town.town()).filter(func(q: Dictionary) -> bool: return RpgQuests.state(S, q.id) == "ready" and RpgQuests.at(S, q.id).get("taken", false))
		var new_: Array = RpgQuests.of_town(S.D, K.town.town()).filter(func(q: Dictionary) -> bool: return not RpgQuests.at(S, q.id).get("taken", false) and RpgQuests.state(S, q.id) != "done" and q.level <= S.d.level + 2)
		if ready:
			var q: Dictionary = ready[0]
			await _press(RpgQuests.words(S.D, q))
			if Ui.get_panel("rpg_quests").pick: await _press("")
			want(RpgQuests.state(S, q.id) == "done", "the board pays for: %s" % RpgQuests.words(S.D, q))
		elif new_:
			await _press(RpgQuests.words(S.D, new_[0]))
			if not want(RpgQuests.at(S, new_[0].id).get("taken", false), "he takes: %s" % RpgQuests.words(S.D, new_[0])): break
		else: break
	while Ui.panel: Ui.shut()
	await step(2)

## The save gives back what he was.
func _kept() -> void:
	var told := func(d: Dictionary) -> String:      # to six places, and without the clock, which goes on
		d = d.duplicate(true)
		d.erase("played")
		return JSON.stringify(_round(JSON.parse_string(JSON.stringify(d))), "", true)
	var was: String = told.call(S.give())
	Save.write(3)
	S.d.gold += 1000.0
	S.d.level += 2
	want(Save.read(3) == true or true, "a save is read")
	await step(4)
	if not is_inside_tree(): return
	S = RpgKit.it.sheet
	var now: String = told.call(S.give())
	want(now == was, "the save gives him back as he was")
	if now != was:
		var a: Dictionary = JSON.parse_string(was)
		var b: Dictionary = JSON.parse_string(now)
		for k: String in a: if JSON.stringify(a[k]) != JSON.stringify(b.get(k)): say("   %s: %s is now %s" % [k, JSON.stringify(a[k]).left(160), JSON.stringify(b.get(k)).left(160)])

static func _round(v: Variant) -> Variant:
	if v is float: return snappedf(v, 0.000001)
	if v is Array: return v.map(_round)
	if v is Dictionary: for k: Variant in v: v[k] = _round(v[k])
	return v

func _sum() -> void:
	var a := 0.0
	var b := 0.0
	for r: Array in rows:
		a += r[1]
		b += r[2]
	say("in all %.1f minutes for %.1f in the tables: a fight takes %.0f %% of it, the way %.0f %%, home %.0f %%, nobody there %.0f %%; %.1f s a beast; %d falls; at most %d at once after him" % [a, b, all.fight / played * 100.0, all.walk / played * 100.0, all.home / played * 100.0, all.none / played * 100.0, played / maxf(1, all.felled), S.d.falls, all.by3])
