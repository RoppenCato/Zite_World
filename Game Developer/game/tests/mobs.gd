extends Bot
## One after the other every kind of mob fights a man of straw who gives plain blows (a warrior near, then a magician from afar): does it come, strike, use its special, stay on the ground, fall, melt away?
## sh tools/play.sh mobs C:/folder [who=green_slime,wild_boar] [secs=20] [pics=1] [on=old_bristleback]      Owner: Curt.

var blows := 0
var harm_ := 0.0
var used := {}
var marks := 0

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.lawless = true
	var at := World.spot("start")
	if Main.args.has("on"): at = Camps.lair(str(Main.args.on)).at      # on=old_bristleback: on the floor of a lair
	await tp(at.x, at.z)
	if Main.args.has("pics"): Ui.it.hud.unseen = true
	Bus.it.hit.connect(func(s: Unit, u: Unit, n: float, how: Dictionary) -> void:
		if u == Combat.hero and s is Mob:
			blows += 1
			harm_ += n
			var k := str(how.get("id", "?"))
			used[k] = int(used.get(k, 0)) + 1)
	var who: Array = str(Main.args.who).split(",") if Main.args.has("who") else Array(Data.table("minds").keys()).filter(func(k: String) -> bool: return not k.begins_with("_") and not Mobs.is_boss(k) and not Mobs.kind(k).post)
	await taken_away()
	for id: String in who: await one(id, at)

func one(id: String, at: Vector3) -> void:
	var L := float(Main.args.get("secs", "20"))
	for far in [false, true]:
		Mobs.clear()
		Lies.clear()
		var h := Combat.hero
		await tp(at.x, at.z)
		var level := Trial.level_of(id)
		if far: magician(level)
		else: warrior(level)
		h.auras.clear()
		Combat.lay(h, {"id": "straw", "undying": true, "hidden": true})
		var m := Trial.mob(id, 14.0) as Mob
		if m == null:
			say("!! %s: nobody comes" % id)
			return
		var full := m.hp_max
		blows = 0
		harm_ = 0.0
		used = {}
		var moves := {}
		var t := 0.0
		var swing := 1.0
		var seen := {}
		var fell_at := 0.0
		var low := 1e9
		var next_pic := 0
		var hp0 := h.hp_max
		while t < L:
			await step()
			t += F
			swing -= F
			h.hp = h.hp_max      # he is of straw
			h.dead = false
			seen[m.st] = float(seen.get(m.st, 0.0)) + F
			if m.move and not moves.has(m.move.o.id):
				moves[m.move.o.id] = t
			if Main.args.has("pics") and m.move and next_pic < 3 and m.move.t > 0.5 + next_pic * 0.5:
				next_pic += 1
				real = true
				var mid := (m.at + main.hero.at) * 0.5
				side = [1.45, 0.55, clampf(m.d * 0.9 + m.tall * 1.5, 7.0, 22.0), clampf(m.d * 0.5, 0.0, 9.0)] if mid else []
				await pic("%s_%s%d" % [id, "far" if far else "near", next_pic])
				real = false
			low = minf(low, m.at.y - World.height(m.at.x, m.at.z))
			if not is_finite(m.at.x + m.at.y + m.at.z + m.yaw): return say("!! %s: its place is no number" % id)
			look_at_(m.at.x, m.at.z)
			h.yaw = main.view.yaw
			if swing <= 0.0 and not m.dead:
				var near := m.d < 2.6
				if (far and m.d < 28.0 or near) and not m.out:
					swing = 2.0
					Combat.harm(h, m, Rules.curve("par_power", level) * 2.0 * 0.35, {"id": "swing", "school": "fire" if far else "physical"})
				elif not far and m.d < 25.0: main.hero.place(main.hero.at.move_toward(m.at, 3.0), main.view.yaw)      # he walks up to it
			if m.dead and fell_at == 0.0: fell_at = t
		var special: Array = m.specials.map(func(s: Dictionary) -> String: return s.id)
		var missing := special.filter(func(k: String) -> bool: return not moves.has(k) and not m.specials.any(func(q: Dictionary) -> bool: return q.id == k and q.get("behind", false)))      # what strikes behind it he never sees, for he stands before it: tests/looks.gd
		var each := harm_ / hp0
		var line := "%-18s %s lvl %d: %2d blows, %.2f of his health, of them %s, specials %s, states %s%s" % [id, "far " if far else "near", level, blows, each, used, moves.keys(), seen.keys(), ", fell at %.0f" % fell_at if fell_at > 0.0 else ""]
		say(line)
		if blows == 0 and not (far and fell_at > 0.0): say("!! %s never touched him" % id)
		if not missing.is_empty() and fell_at == 0.0: say("!! %s never used %s (hp %.0f of %.0f, cd %s)" % [id, missing, m.hp, full, m.cd])
		if low < -0.6: say("!! %s was %.1f m under the ground" % [id, -low])
		if not m.dead: Combat.fell(m, h, {"id": "swing"})
		await secs(0.4)
		if m.st != "dead": say("!! %s does not lie (%s)" % [id, m.st])
		var things: Array = m.gift.get("items", [])
		await secs(1.0)
		if not things.is_empty():
			var c := Mobs.corpse(m.at, 3.0)
			if c != m: say("!! %s: its loot is not found" % id)
			else: Mobs.take(m)
			m.gift = {}      # his bags are full after a while
		await secs(12.0 + (m.fig.long("death") if m.fig else 0.0))
		if m in Mobs.list: say("!! %s still lies there" % id)

## One that is taken away (its camp let it go, he was carried off) while something burns on it and a bolt is under way: nobody is struck, nobody falls.
func taken_away() -> void:
	warrior(8)
	var fell := [0]
	var count := func(_u: Unit, _by: Unit) -> void: fell[0] += 1
	Bus.it.felled.connect(count)
	for id: String in ["forest_sprite", "meadow_wolf"]:
		var m := Trial.mob(id, 6.0) as Mob
		await secs(0.3)
		Combat.lay(m, {"id": "burn", "of": 5.0, "tick": 0.2, "dot": 1.0, "bad": true, "src": Combat.hero, "school": "fire"})
		await secs(0.5)
		Mobs.remove(m)
		for q: Dictionary in [{"id": "late"}, {"id": "late", "dot": true}, {"id": "late", "crit": true}]: Combat.harm(Combat.hero, m, 9999.0, q)
		m.struck(Combat.hero, 5.0, {"crit": true})
		await secs(1.0)
	Bus.it.felled.disconnect(count)
	want(fell[0] == 0 and Mobs.list.filter(func(u: Unit) -> bool: return u is Mob).is_empty(), "what is taken away is struck by nobody and falls for nobody")
