class_name Score
extends RefCounted
## What is heard because of where he is and what happens: the music of a zone, a hub, a fight, a boss; the air of the place; the small joys (a level, a find, a quest). Owner: Roland, GD.
## Numbers and names: data/airs.json. The sounds themselves: Snd, sounds/index.json. A name that has no sound yet is silent.

static var place := ""               ## the zone or hub whose air is round him
static var boss := ""
static var _fight := 0.0             ## seconds a fight goes on, or, under nought, since it ended
static var _next := {}
static var _look := 0.0
static var _end := 0.0               ## so long the ending's song still has its turn
static var _rich := 0.0

static func start() -> void:
	place = ""
	boss = ""
	_fight = -99.0
	_next = {}
	var b := Bus.it
	for q: Array in [[b.level_up, _level], [b.learned, _learned], [b.got, _got], [b.coins, _coins], [b.quest, _quest], [b.waystone, _waystone], [b.boss_began, _boss_on], [b.boss_ended, _boss_off], [b.boss_act, _boss_act], [b.rose, _rose], [b.worn, _worn], [b.talents_changed, _talent]]:
		if not q[0].is_connected(q[1]): q[0].connect(q[1])

static func airs() -> Dictionary: return Data.table("airs")

static func tick(dt: float) -> void:
	var h := Main.it.hero
	if h == null: return
	_look -= dt
	if _look <= 0.0:
		_look = 0.5
		var hub: Dictionary = Zones.hub_at(h.at.x, h.at.z)
		var at := str(hub.id) if hub else Zones.at(h.at.x, h.at.z)
		if at != place:
			place = at
			Snd.place("")
			Snd.around(_row().get("round", {}))
	if _end > 0.0:
		_end -= dt
		if _end <= 0.0 and boss == "ending": boss = ""
	var fights: bool = Combat.hero != null and Combat.hero.in_fight
	_fight = maxf(0.0, _fight) + dt if fights else minf(0.0, _fight) - dt
	Snd.music(_wish())
	Snd.fighting = fights
	_air(dt)

## The hub's own row laid over its zone's.
static func _row() -> Dictionary:
	var A := airs()
	var q := Zones.one(place)
	var r: Dictionary = A.get(q.get("zone", place), {}).duplicate(true)
	if q.has("zone"): r.merge(A.get(place, A.get("hub", {})), true)
	return r

static func _wish() -> String:
	if Ui.panel == "title": return "title"
	if Voices.on: return "none"      # the Dawn Stair has a song of its own (DawnScene)
	if boss != "": return boss
	var z: String = Zones.one(place).get("zone", place)
	for n: String in [place, "hub" if z != place else "", z]: if n and Snd.has_music(n): return n
	return ""

static func _air(dt: float) -> void:
	var r := _row()
	var night := float(World.now.get("night", 0.0))
	var wet := clampf(float(World.now.get("rain", 0.0)), 0.0, 1.0)      # birds and bees hold their peace in the rain, and a storm does not lie on the land's own wind at its full
	for q: Dictionary in r.get("beds", []):
		var k := float(q.g) * (1.0 if not q.has("when") else night if q.when == "night" else 1.0 - night)
		Snd.bed(q.n, k * (1.0 - 0.6 * wet))
	for n: String in Snd.beds_of("air_"):      # those of the place he has left
		if not r.get("beds", []).any(func(q: Dictionary) -> bool: return q.n == n): Snd.bed(n, 0.0)
	for q: Dictionary in r.get("now", []):
		_next[q.n] = float(_next.get(q.n, randf_range(0.2, 1.0) * float(q.every[1]))) - dt
		if _next[q.n] > 0.0: continue
		_next[q.n] = randf_range(q.every[0], q.every[1])
		if q.has("when") and (night > 0.5) != (q.when == "night"): continue
		if wet > 0.4 and q.get("when", "") == "day": continue
		var a := randf() * TAU
		Snd.at(q.n, Main.it.hero.at + Vector3(sin(a), 0.0, cos(a)) * randf_range(14.0, 34.0) + Vector3.UP * float(q.get("high", 4.0)), randf_range(0.5, 1.0) * float(q.get("g", 1.0)))

# ---- what happens ----

static func _level(_l: int) -> void: Snd.play("level_up")
static func _learned(_i: String, _r: int) -> void: if DawnScene.phase == "": Snd.play("learn")      # not into the first sound the little dragon makes
static func _got(item: Dictionary, _n: int) -> void: Snd.play("loot_" + str(item.get("rarity", "common")))
static func _coins(n: int, _all: int) -> void: if n > 0: Snd.play("coins")
static func _quest(_id: String, state: String) -> void: if state in ["taken", "ready", "done"] and DawnScene.phase == "": Snd.play("quest_" + state)
static func _waystone(_id: String) -> void: Snd.play("waystone")
static func _rose() -> void: Snd.play("rise")
static func _worn(_s: String, item: Dictionary) -> void: if item: Snd.play("ui_wear")
static func _talent() -> void: Snd.play("ui_talent")
static func _boss_on(u: Unit) -> void:
	boss = "boss"
	for n: String in ["boss_" + u.id, "boss_" + str(Zones.one(str(Data.table("bosses").get(u.id, {}).get("lair", ""))).get("zone", "")), "boss_%d" % (1 + absi(hash(u.id)) % 3), "boss_1"]:
		if Snd.has_music(n):
			boss = n
			break
	Snd.play("boss_enter")
static func _boss_act(u: Unit, act: int) -> void:
	if Snd.has_music("boss_%s_%d" % [u.id, act]): boss = "boss_%s_%d" % [u.id, act]
	Snd.play("boss_act")
static func _boss_off(u: Unit, won: bool) -> void:
	boss = ""
	if won: Snd.play("boss_won")
	if won and u.id == "zithrael":      # the last of them: the ending's song, once
		boss = "ending"
		_end = 150.0
