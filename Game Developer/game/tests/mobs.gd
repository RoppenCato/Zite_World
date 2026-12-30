extends Bot
## One after the other every kind of mob fights a man of straw who gives plain blows (a warrior near, then a magician from afar): does it come, strike, use its special, stay on the ground, fall, melt away?
## sh tools/play.sh mobs C:/folder [who=green_slime,wild_boar] [secs=20] [pics=1] [on=old_bristleback] [stones=1] [many=5] [heels=1: the rare ones, pics=1]      Owner: Curt.

var blows := 0
var harm_ := 0.0
var used := {}
var red_till := 0.0      ## when the last red about him ends or ended (late=1 tells how long after it a blow meets him)
var pressed := 0.0
var met := {}           ## the same without those that missed him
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
			used[k] = int(used.get(k, 0)) + 1
			if n > 0.0: met[k] = int(met.get(k, 0)) + 1
			if Main.args.has("late"): say("      %s %s, %.2f s after its red ends (%s), he pressed %.2f s before" % [k, "meets him" if n > 0.0 else "misses", Mobs.clock - red_till, "none" if red_till == 0.0 else "%.2f" % red_till, Mobs.clock - pressed]))
	if Main.args.has("stones"):
		await stones()
		return
	if Main.args.has("heels"):
		await heels()
		return
	if Main.args.has("tea"):
		await tea(at)
		return
	if Main.args.has("many"):
		await many(at)
		return
	var who: Array = str(Main.args.who).split(",") if Main.args.has("who") else Array(Data.table("minds").keys()).filter(func(k: String) -> bool: return not k.begins_with("_") and not Mobs.is_boss(k) and not Mobs.kind(k).post)
	await taken_away()
	for id: String in Data.table("minds"): if not id.begins_with("_") and Trial.wears(id) != "": say("!! %s %s" % [id, Trial.wears(id)])
	for id: String in who: await one(id, at)

## many=5: so many of a kind about him at once: do at most two of them aim at him at the same time, and only one with a red shape? (Ross's find B8)
func many(at: Vector3) -> void:
	for id: String in (str(Main.args.who).split(",") if Main.args.has("who") else ["bone_archer", "goblin_hunter"]):
		Mobs.clear()
		if Main.args.has("home"): for a: Dictionary in Zones.areas(): if a.get("mobs", []).any(func(q: Dictionary) -> bool: return q.id == id): at = Vector3(a.x, 0, a.z)      # home=1: in their own land
		await tp(at.x, at.z)
		warrior(Trial.level_of(id))
		var h := Combat.hero
		h.auras.clear()
		Combat.lay(h, {"id": "straw", "undying": true, "hidden": true})
		var L: Array[Mob] = []
		for i in int(Main.args.many): L.append(Mobs.spawn(id, h.at + Vector3.FORWARD.rotated(Vector3.UP, (i - (int(Main.args.many) - 1) * 0.5) * 0.45) * (11.0 + i % 2 * 2.0), Trial.level_of(id)) as Mob)
		var most := 0
		var reds := 0
		var turns := []
		var was := []
		for m in L:
			turns.append(0)
			was.append(null)
		var pics := 0
		var t := 0.0
		while t < 40.0:
			await step()
			t += F
			h.hp = h.hp_max
			look_at_(L[int(Main.args.many) / 2].at.x, L[int(Main.args.many) / 2].at.z)
			var n := 0
			var r := 0
			var ripe := false
			for i in L.size():
				var v := L[i].move
				if v != was[i] and v: turns[i] += 1
				was[i] = v
				if v == null or not v.o.kind in Minds.AIMS: continue
				n += 1
				if float(v.o.get("told", 0.0)) > 0.0:
					r += 1
					ripe = v.t > float(v.o.told) * 0.7
			most = maxi(most, n)
			reds = maxi(reds, r)
			if ripe and pics < 2 and Main.args.has("pics") and t > 3.0 + pics * 12.0:
				pics += 1
				await pic("%s_many%d" % [id, pics])
		say("%s%d of %s about him for 40 s: at most %d aimed at once, %d with a red shape; each aimed so often: %s" % ["!! " if most > Minds.AIM_AT_ONCE or reds > 1 or turns.min() == 0 else "", L.size(), id, most, reds, turns])

## Whether he stands in a red.
func _in_it(h: Unit, r: Dictionary) -> bool:
	var q: Dictionary = r.q
	match r.shape:
		"circle": return MobMove.in_circle(h, q.at, q.r)
		"ring": return MobMove.in_ring(h, q.at, q.r0, q.r)
		"cone": return MobMove.in_cone(h, q.at, q.yaw, q.wide, q.r)
		"line": return MobMove.in_line(h, q.at, q.yaw, q.long, q.wide)
	return false

## heels=1 (dodge=1: and he presses the dodge as the blow comes): who stands at the heels of a rare one and only strikes: does its great blow come, is it told, does it meet him, and does it stand open afterwards? (Robin felled Dewdrop so at level 1: she needed two metres for her leap, and he gave her none.)
func heels() -> void:
	if Main.args.has("dodge") or Main.args.has("late"): Trial.watches = true
	for id: String in (str(Main.args.who).split(",") if Main.args.has("who") else Data.table("minds").keys().filter(func(k: String) -> bool: return k.begins_with("rare_"))):
		Mobs.clear()
		var level := Trial.level_of(id)
		warrior(level)
		var h := Combat.hero
		h.auras.clear()
		Combat.lay(h, {"id": "straw", "undying": true, "hidden": true})
		await tp(World.spot("start").x, World.spot("start").z)
		if Main.args.has("pics"):
			main.view.yaw += 0.9
			main.view.pitch = 0.4
		var m := Trial.mob(id, 2.0) as Mob
		Minds.roused(m, h)
		var great: Array = m.specials.filter(func(q: Dictionary) -> bool: return q.has("open")).map(func(q: Dictionary) -> String: return q.id)
		if not want(not great.is_empty(), "%s has a great blow after which it stands open" % id): continue
		met.clear()
		var came := []
		var open_ := 0.0
		var was: MobMove = null
		var n := {}
		var t := 0.0
		while t < 40.0:
			await step()
			t += F
			h.hp = h.hp_max
			if m.move == null and not m.out and m.d > 0.5: main.hero.place(main.hero.at.move_toward(m.at + (main.hero.at - m.at).normalized() * (m.r + 0.8), 0.25), main.hero.yaw)
			Trial.reds = Trial.reds.filter(func(r: Dictionary) -> bool: return r.until > Mobs.clock - 0.02)
			for r: Dictionary in Trial.reds: red_till = r.until
			if pressed > 0.0 and Mobs.clock - pressed > 0.3: hold("right", false)
			if Main.args.has("dodge") and m.move and m.move.o.id in great and main.hero.dash_wait <= 0.0 and Trial.reds.any(func(r: Dictionary) -> bool: return r.until - Mobs.clock < 0.3 and _in_it(h, r)):      # to the side, as anybody would
				hold("right")
				act("dodge")
				pressed = Mobs.clock
			if m.move != was and m.move and m.move.o.id in great:
				came.append(snappedf(t, 0.1))
				if Main.args.has("pics") and came.size() == 1:
					for k: float in [0.7, 0.75, 0.6, 0.6]:
						await secs(k)
						t += k
						n.pic = int(n.get("pic", 0)) + 1
						real = true
						await step()
						await pic("%s_%d" % [id, n.pic])
						real = false
			was = m.move
			if m.is_("stun"): open_ += F
		var hits: int = great.reduce(func(x: int, k: String) -> int: return x + int(met.get("%s_%s" % [id, k], 0)), 0)
		if Main.args.has("dodge"):
			var rolls: int = m.specials.filter(func(q: Dictionary) -> bool: return q.id in great).map(func(q: Dictionary) -> int: return int(q.get("passes", 1))).max()      # one that comes three times is quicker than his dodge comes back: he must step out of one of them
			want(came.size() >= 3 and hits * 2 <= came.size() * rolls, "%s: he only pressed the dodge as it came: %d great blows of %d, %d hits" % [id, came.size(), rolls, hits])
			continue
		want(came.size() >= 3 and came[0] < 11.0 and hits >= came.size() - 2 and open_ > 1.2 * (came.size() - 1), "%s: its great blow came at %s, met him who stood %d times, and it stood open for %.1f s in all" % [id, came, hits, open_])

## stones=1: in the ring of stones round the well of the Dewdrop Glade a stone lies between it and him: does it find its way round, and how soon? (Ross's find 27)
func stones() -> void:
	for id: String in (str(Main.args.who).split(",") if Main.args.has("who") else ["green_slime", "wild_boar", "treant", "goblin_slinger"]):
		var took := []
		var chosen := []
		for q: Array in [[-173.3, 1279.0], [-175.87, 1286.07], [-182.39, 1289.83], [-189.8, 1288.53], [-194.64, 1275.24], [-182.39, 1268.17]]:
			Mobs.clear()
			var o := (Vector3(q[0], 0, q[1]) - Vector3(-184.13, 0, 1277.01)).normalized()
			var h := Combat.hero
			await tp(q[0] + o.x * 2.6, q[1] + o.z * 2.6)
			warrior(Trial.level_of(id))
			h.auras.clear()
			Combat.lay(h, {"id": "straw", "undying": true, "hidden": true})
			var m := Mob.new(id, Vector3(q[0] - o.x * 4.0, 0, q[1] - o.z * 4.0), Trial.level_of(id))
			Mobs.add(m)
			m.quiet = true
			look_at_(m.at.x, m.at.z)
			await step(20)
			# can he choose it there? by Tab, and by a click on each part of it that is in the picture
			Combat.aim_at(null)
			Combat._tabbed.clear()
			Combat.next_target()
			var tab := Combat.target == m
			var hits := 0
			var shows := 0
			var there := m.at
			var across := Vector3(View.cam.global_basis.x.x, 0, View.cam.global_basis.x.z).normalized()
			for out_: float in [0.0, 1.0, 1.4, 1.8, 2.2, -1.0, -1.4, -1.8, -2.2]:      # behind the middle of the stone, and half beside it
				m.at = there + across * out_
				m.at.y = World.floor_at(m.at.x, m.at.z, there.y + 1.0)
				for up: float in [0.3, 0.5, 0.8]: for aside: float in [-0.8, 0.0, 0.8]:
					var p := m.at + across * m.r * aside + Vector3(0, m.air + m.tall * up, 0)
					if World.clear(View.cam.global_position, p) < 0.99: continue
					shows += 1
					if Does.under(View.cam.unproject_position(p)) == m: hits += 1
			m.at = there
			if Main.args.has("pics"): await pic("%s_stone%d" % [id, chosen.size()])
			chosen.append("%s %d/%d" % ["Tab" if tab else "no Tab", hits, shows])
			if not tab: say("!! %s behind the stone at %.0f,%.0f is not chosen by Tab" % [id, q[0], q[1]])
			if hits < shows: say("!! %s behind the stone at %.0f,%.0f: a click takes it at %d of the %d points that are seen" % [id, q[0], q[1], hits, shows])
			Combat.aim_at(null)
			m.quiet = false
			blows = 0
			Combat.harm(h, m, m.hp_max * 0.1, {"id": "swing", "sure": true})
			var t := 0.0
			while t < 16.0 and blows == 0:
				await step()
				t += F
				h.hp = h.hp_max
			took.append("%.1f" % t)
			if blows == 0: say("!! %s does not come round the stone at %.0f,%.0f: it is %.1f m from him, %s, stuck %.1f, lost %.1f" % [id, q[0], q[1], m.d, m.st, m.stuck, m.lost])
		say("%-16s round six stones, strikes after s: %s; chosen from behind them: %s" % [id, ", ".join(took), ", ".join(chosen)])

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
					Combat.harm(h, m, maxf(Rules.curve("par_power", level) * 2.0 * 0.35, m.hp_max * 0.08), {"id": "swing", "school": "fire" if far else "physical"})
				elif not far and m.d < 25.0: main.hero.place(main.hero.at.move_toward(m.at, 3.0), main.view.yaw)      # he walks up to it
			if far and t > L * 0.4 and m.d > 3.5 and not m.dead and m.specials.any(func(q: Dictionary) -> bool: return q.get("away", false) and not moves.has(q.id)):
				main.hero.place(m.at.move_toward(main.hero.at, 2.5), main.view.yaw)      # what leaps away from him does so only when he stands before it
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
		await secs(maxf(9.0, float(m.K.get("lies", 9.0))) + 5.0)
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

## tea=1: from how far a wolf notices him as he walks up to its face, plain and with the Tiny Tea in him.
func tea(at: Vector3) -> void:
	var far := []
	for small: bool in [false, true]:
		Mobs.clear()
		Combat.lift(Combat.hero, "tiny")
		await tp(at.x, at.z + 25.0, at.x, at.z)
		var m := Mob.new("meadow_wolf", at, Sheet.level)
		m.roam = 0.0
		m.yaw = 0.0      # its face to him
		Mobs.add(m)
		if small:      # the real bottle, out of his bag
			Sheet.give(Items.make("elixir_tiny_tea"))
			want(Combat.use("item:elixir_tiny_tea"), "he drinks the Tiny Tea")
		hold("forward")
		await until(func() -> bool: return m.st != "calm", 12.0)
		let("forward")
		far.append(snappedf(m.d, 0.1))
	say("a wolf notices him at %.1f m, with the Tiny Tea at %.1f m" % [far[0], far[1]])
	want(far[1] < far[0] * 0.7, "the Tiny Tea hides him")
