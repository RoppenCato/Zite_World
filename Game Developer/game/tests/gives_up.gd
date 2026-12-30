extends Bot
## Who cannot come to him lets him go: into deep water, under it, or with a wall between. Owner: Curt.
##     LIGHT=1 FLAGS=--headless T=600 MOST=580 sh tools/play.sh gives_up C:/folder [part=water,dive,wall,boss] [who=enchanted_wolf,bone_archer]
## water: he swims 15 m out from a shore, one of each kind comes after him: how deep does it go, does it strike him, when does it go home, and is it whole there?      dive: he goes under in the midst of it: does anybody begin a blow?
## wall: Castle Rime, a wall between him and one who shoots, at many places: does it find where it sees him, or go home, within 40 seconds?      boss: Thalassor and Mawgrim, set into the open sea, while he is under: they wait, and go home after ten seconds.

const LAND := ["enchanted_wolf", "wild_boar", "giant_spider", "giant_scorpion", "mountain_troll", "bone_archer", "swamp_witch", "mummy_priest"]
const OTHERS := ["giant_leech", "lizardman_shaman", "frost_wraith", "harpy"]
var struck := 0
var _ways := []

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.lawless = true
	Bus.it.hit.connect(func(a: Unit, b: Unit, _n: float, _h: Dictionary) -> void: if b == Combat.hero and a is Mob: struck += 1)
	var parts := str(Main.args.get("part", "water,dive,wall,boss")).split(",")
	if "water" in parts: for id: String in _who(LAND + OTHERS): await _water(id, false)
	if "dive" in parts: for id: String in _who(LAND + OTHERS): await _water(id, true)
	if "wall" in parts: for id: String in _who(["frost_wraith", "bone_archer", "swamp_witch", "enchanted_wolf", "dark_knight"]): await _wall(id)
	if "boss" in parts: for id: String in ["thalassor", "mawgrim"]: await _boss(id)

func _who(all: Array) -> Array: return Array(str(Main.args.who).split(",")) if Main.args.has("who") else all
func _deep(p: Vector3) -> float: return maxf(0.0, World.water(p.x, p.z) - World.height(p.x, p.z))

func _he(level: int) -> void:
	warrior(level)
	Combat.hero.auras.clear()
	Combat.lay(Combat.hero, {"id": "straw", "undying": true, "hidden": true})

## A shore of the Moonpool: [where he swims, where the land begins, which way it lies].
func _shore() -> Array:
	var c := Vector3(-1010, 0, 940)
	for i in 48:
		var a := i * TAU / 48.0
		var f := Vector3(sin(a), 0, cos(a))
		var was := 0.0
		for m in range(0, 90):
			var p := c + f * m
			var w := _deep(p)
			if was > 0.05 and w <= 0.0:
				var out_ := c + f * (m - 15.0)
				var on := c + f * (m + 7.0)
				on.y = World.height(on.x, on.z)
				if _deep(out_) > 1.9 and _deep(on) <= 0.0 and World.normal(on.x, on.z).y > 0.85 and World.push(on, 1.4).distance_to(on) < 0.05: return [out_, p, f]
			was = w
	return []

func _water(id: String, dives: bool) -> void:
	Mobs.clear()
	var s := _shore()
	if not want(not s.is_empty(), "a shore of the Moonpool with deep water before it"): return
	var level: int = Trial.level_of(id)
	_he(level)
	await tp(s[0].x, s[0].z)
	await secs(1.0)
	var on: Vector3 = s[1] + s[2] * 7.0
	var K := Mobs.kind(id)
	var land: bool = not K.swims and K.hover <= 0.0
	if not land: on = s[1]
	var m := Mob.new(id, on, level)
	Mobs.add(m)
	Minds.begin(m)
	struck = 0
	var deepest := 0.0
	var home := -1.0
	var t := 0.0
	var blows := 0
	if dives:
		await secs(1.5)
		hold("dive")
		await until(func() -> bool: return Hero.it.under, 3.0)
		if not want(Hero.it.under, "he is under (%s)" % id): return let("dive")
		struck = 0
	var had := m.blow.is_empty() and m.move == null
	while t < 25.0:
		await step()
		t += F
		Combat.hero.hp = Combat.hero.hp_max
		if dives:
			Hero.it.breath = Hero.BREATH
			Hero.it.below_for = 0.0
		deepest = maxf(deepest, _deep(m.at))
		var free := m.blow.is_empty() and m.move == null
		if had and not free: blows += 1
		had = free
		if m.st == "home" and home < 0.0: home = t
		if home >= 0.0 and m.st in ["calm", "wait"]: break
	if dives: want(Hero.it.under, "he stayed under (%s)" % id)
	let("dive")
	say("%s %s: it goes %.2f m deep (it is %.2f m high), struck him %d times, began %d blows, %s" % ["under" if dives else "swims", id, deepest, m.tall, struck, blows, "never went home in %.0f s" % t if home < 0.0 else "home after %.1f s, there and %.0f %% whole after %.1f" % [home, m.share() * 100.0, t]])
	if land:
		want(deepest <= m.tall * 0.55 + 0.15, "%s goes no deeper than its chest" % id)
		if not dives and struck > 0 and m.d < K.reach + 1.0: say("   (%s stands to its chest and reaches him)" % id)
		elif K.way in ["melee", "charger", "ambusher"] or dives: want(home >= 0.0 and home < 12.0, "%s lets him go" % id)
	if dives: want(blows == 0, "%s begins nothing while he is under" % id)
	if home >= 0.0: want(m.share() > 0.99, "%s is whole at home" % id)

## Pairs of places at Castle Rime with a wall between, both fit to stand on.
func _pairs(n: int) -> Array:
	var L := []
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	for i in 6000:
		var p := Vector3(-1177 + dice.randf_range(-45, 45), 0, -1236 + dice.randf_range(-45, 45))
		var q := p + Vector3(0, 0, dice.randf_range(6.0, 15.0)).rotated(Vector3.UP, dice.randf() * TAU)
		if not (_fine(p) and _fine(q)): continue
		p.y = World.height(p.x, p.z)
		q.y = World.height(q.x, q.z)
		if absf(p.y - q.y) > 3.0 or World.clear(p + Vector3(0, 1.4, 0), q + Vector3(0, 1.2, 0)) > 0.9: continue
		if L.any(func(o: Array) -> bool: return (o[0] as Vector3).distance_to(p) < 7.0): continue
		L.append([p, q])
		if L.size() >= n: break
	return L
func _fine(p: Vector3) -> bool:
	var g := Vector3(p.x, World.height(p.x, p.z), p.z)
	return _deep(p) <= 0.0 and World.normal(p.x, p.z).y > 0.85 and World.push(g, 0.9).distance_to(g) < 0.05

## The way on foot from one to the other, metres, over a net of one metre; INF: there is none within 45 m.
func _way(a: Vector3, b: Vector3) -> float:
	var R := 45
	var c := (a + b) * 0.5
	var to := Vector2i(roundi(b.x - c.x), roundi(b.z - c.z))
	var open: Array[Vector2i] = [Vector2i(roundi(a.x - c.x), roundi(a.z - c.z))]
	var far := {open[0]: 0.0}
	var y := {open[0]: World.floor_at(a.x, a.z, a.y + 0.7)}
	while not open.is_empty():
		var least := 0
		for i in open.size(): if far[open[i]] < far[open[least]]: least = i
		var p := open[least]
		open.remove_at(least)
		if (p - to).length() < 1.6: return far[p]
		for s: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)]:
			var q := p + s
			if absi(q.x) > R or absi(q.y) > R: continue
			var n: float = far[p] + Vector2(s).length()
			if far.has(q) and far[q] <= n: continue
			var g := Vector3(c.x + q.x, 0, c.z + q.y)
			g.y = World.floor_at(g.x, g.z, float(y[p]) + 0.7)
			if g.y - float(y[p]) > 1.2 or World.push(g, 0.5).distance_to(g) > 0.12: continue
			far[q] = n
			y[q] = g.y
			if not q in open: open.append(q)
	return INF

func _wall(id: String) -> void:
	var L := _pairs(int(Main.args.get("n", "12")))
	var sees := []
	var homes := []
	var never := []
	var let_go := []
	if _ways.is_empty(): for q: Array in L: _ways.append(_way(q[0], q[1]))
	for q: Array in L:
		Mobs.clear()
		_he(Trial.level_of(id))
		await tp(q[1].x, q[1].z)
		await secs(0.3)
		var m := Mob.new(id, q[0], Trial.level_of(id))
		Mobs.add(m)
		Minds.begin(m)
		var t := 0.0
		var got := false
		while t < 40.0 and not got:
			await step()
			t += F
			Combat.hero.hp = Combat.hero.hp_max
			if m.st == "home":
				homes.append(t)
				let_go.append(_ways[L.find(q)])
				got = true
			elif (m.move != null or not m.blow.is_empty()) and m.sees_him():
				sees.append(t)
				got = true
		if not got: never.append(q)
	var mean := func(l: Array) -> float: return l.reduce(func(a: float, b: float) -> float: return a + b, 0.0) / maxf(1.0, l.size())
	say("wall: %s at %d places: comes to strike or shoot %d times (after %.1f s, the longest %.1f), goes home %d times (after %.1f s, the longest %.1f), neither in 40 s %d times %s" % [id, L.size(), sees.size(), mean.call(sees), sees.max() if sees else 0.0, homes.size(), mean.call(homes), homes.max() if homes else 0.0, never.size(), never.map(func(q: Array) -> String: return "(%.0f, %.0f to %.0f, %.0f)" % [q[0].x, q[0].z, q[1].x, q[1].z])])
	say("      the way round on foot where it went home, metres: %s; at all places: %s" % [let_go.map(func(f: float) -> String: return "%.0f" % f), _ways.map(func(f: float) -> String: return "%.0f" % f)])
	want(never.is_empty(), "%s comes round the wall or goes home" % id)

## He fights a boss who lives in the water, and dives.
func _boss(id: String) -> void:
	Mobs.clear()
	_he(Trial.level_of(id))
	var at := Vector3(1152, 0, -1080)      # no lair has water one can dive in (2026-12-30: none within 20 m of any), so he stands in the open sea
	await tp(at.x, at.z)
	if not want(_deep(at) > 3.0, "deep water at the Siren Skerries"): return
	var b := Camps.stand_boss(id, at + Vector3(6, 0, 0)) as Boss
	await tp(at.x, at.z)
	b._enters()
	await until(func() -> bool: return b.st in ["fight", "move"], 8.0)
	b.hp = b.hp_max * 0.6
	await secs(4.0)
	hold("dive")
	await until(func() -> bool: return Hero.it.under, 3.0)
	if not want(Hero.it.under, "he is under at %s" % id): return let("dive")
	await until(func() -> bool: return b.move == null, 6.0)
	var t := 0.0
	var blows := 0
	var had := true
	var share := b.share()
	while t < 16.0 and b.began:
		await step()
		t += F
		Hero.it.breath = Hero.BREATH
		Hero.it.below_for = 0.0
		Combat.hero.hp = Combat.hero.hp_max
		var free := b.move == null and b.blow.is_empty()
		if had and not free: blows += 1
		had = free
		if b.began: share = b.share()
	let("dive")
	say("boss: %s: he is under; it began %d blows, had %.0f %% until it turned back, %s" % [id, blows, share * 100.0, "turned back after %.1f s" % t if not b.began else "never turned back"])
	want(blows == 0 and not b.began and share < 0.62, "%s waits, keeps what it has lost, and goes home after ten seconds" % id)
