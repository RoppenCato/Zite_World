class_name Idea
extends RefCounted
## The game as a file: data/game.json (or `file=C:/some/idea.json` on the command line) says where it is played, who he is, whom he meets, what is to be done and how it sounds. The form is told
## in Baldr's concepts/examples/README.md. What a file leaves out takes this starter's own value; what the starter does not know is said once in the log ("idea: ...") and passed over.
## A whole new game of a known sort is therefore a file and no code. The goal is src/goal.gd's; the world's part goes to World.build, the title's to Ui.
##
##   foes: rows of {name, body, count, at, after, again, hp, blow, run, size, tint, and any other field of data/foes.json}
##     body    a row of data/foes.json (wolf boar deer swordsman archer captain ...); "man" is the one who fights with his `weapon` (sword axe spear club bow)
##     at      "round" (somewhere about him), "far" (the world's far end), "middle" (halfway there), a place's name (World.spot) or [x, z]
##     mood    "hunts": they come for him from wherever they are; "waits": they live where they are put. Not said, they hunt in a game that is to be lasted through (goal `last`),
##             and in any other against the clock those of them that come "round" him; else they wait
##     after   seconds before they come; again: seconds until one that fell has another in its place; left out: none comes

const KNOWN := ["name", "line", "starter", "view", "world", "look", "hero", "can", "foes", "goal", "sound", "kit", "theme", "names", "bag", "_"]
const HERO := ["name", "weapon", "shield", "hp", "run", "tint", "wear", "arrows"]      ## and what the kit names in its own `IDEA`
const CAN := {"strike": ["strike"], "shoot": ["strike", "guard"], "guard": ["guard"], "jump": ["jump"], "dodge": ["dodge"], "sprint": ["sprint"], "sneak": ["sneak"], "use": ["use"], "skills": []}
const MEN := {"axe": "axeman", "spear": "spearman", "club": "clubman", "bow": "archer"}
const NEAR := [15.0, 30.0]         ## "round": so far from him

static var _told := {}
static var _herds: Array[Dictionary] = []      ## {kind, o, at, n, again, due: seconds until each that is to come, live}
static var _clock := ""                        ## against the clock: "last" or "seconds"
static var _land := ""
static var _rng := RandomNumberGenerator.new()

static func tell(words: String) -> void:
	if _told.has(words): return
	_told[words] = true
	print("idea: " + words)

static func read(file: String) -> Dictionary:
	var f := file if file else "res://data/game.json"
	_herds = []
	_land = ""
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else null
	if not d is Dictionary:
		tell("%s %s; the starter begins with its own values" % [f, "cannot be read (a comma too many or too few?)" if FileAccess.file_exists(f) else "is not there"])
		return {}
	for k: String in d: if not k in KNOWN: tell("'%s' is not known here" % k)
	return d

## The world's part; `world=snow` on the command line goes before it.
static func world(idea: Dictionary, args: Dictionary) -> Dictionary:
	var w: Dictionary = idea.get("world", {}).duplicate() if idea.get("world") is Dictionary else {}
	if args.has("world"): w.kind = args.world
	if w.get("kind", "") == "forest": w.kind = "dark_forest"
	return w

## The kit the idea asks for ("kit": "rpg"): the script src/rpg/kit.gd, or null. Its constant IDEA = {"hero": ["class"]} names the words of the file that only it reads.
static func kit(idea: Dictionary) -> GDScript:
	var name_ := str(idea.get("kit", ""))
	if name_ in ["", "none"]: return null
	var f := "res://src/%s/kit.gd" % name_
	if ResourceLoader.exists(f): return load(f)
	tell("no kit '%s' here" % name_)
	return null

## Who he is and what he can.
static func lay(idea: Dictionary, h: Hero) -> void:
	var H: Dictionary = idea.get("hero", {})
	var K := kit(idea)
	var more: Array = K.get_script_constant_map().get("IDEA", {}).get("hero", []) if K else []
	for k: String in H: if not k in HERO and not k in more: tell("hero.%s is not known here" % k)
	var weapon := str(H.get("weapon", "sword"))
	if weapon and not Data.table("weapons").has(weapon):
		tell("no weapon '%s' in data/weapons.json; he has a sword" % weapon)
		weapon = "sword"
	var shield: Variant = H.get("shield", weapon == "sword")
	if shield is bool: shield = "shield" if shield else ""
	var wear: Variant = H.get("wear", ["tunic", "trousers", "shoes"])
	if wear is String: wear = [] if wear == "rags" else [wear]
	var on := []
	for n: String in wear:
		if Data.table("wear").has(n): on.append(n)
		else: tell("nothing to wear called '%s' in data/wear.json" % n)
	var dye := {}
	if H.get("tint", ""): for n: String in ["tunic"]: dye[n] = Color(H.tint)
	h.dress(on, dye)
	h.wield(weapon, shield)
	h.hp_max = float(H.get("hp", 100.0))
	h.hp = h.hp_max
	if H.has("run"): h.stats.run = float(H.run) / Hero.MOVE.run
	Fight.arrows = int(H.get("arrows", -1))
	var hands: Hands = Main.it.hands
	hands.may = {}
	if idea.has("can"):
		for n: String in ["strike", "guard", "jump", "dodge", "sneak"]: hands.may[n] = false
		for n: String in idea.can:
			if not CAN.has(n): tell("'%s' is nothing he can here" % n)
			for q: String in CAN.get(n, []): hands.may[q] = true
	if idea.get("view", "behind") == "eyes": Main.it.view.eyes = true
	var S: Dictionary = idea.get("sound", {})
	if S.has("place"): Snd.place(S.place)
	if S.has("music"): Snd.music(S.music)

## Whom he meets. Called when everything else stands.
static func people(idea: Dictionary) -> void:
	_rng.seed = 7
	_land = World.kind
	_herds = []
	var g: Dictionary = idea.get("goal", {}) if idea.get("goal") is Dictionary else {}
	_clock = "last" if g.get("kind") == "last" else "seconds" if g.has("seconds") else ""
	for r: Dictionary in idea.get("foes", []):
		var body := str(r.get("body", r.get("kind", "wolf")))
		if body == "man": body = MEN.get(r.get("weapon", ""), "swordsman")
		if not Foes.has(body):
			tell("no foe '%s' in data/foes.json; a swordsman comes" % body)
			body = "swordsman"
		var o := {}
		for k: String in r:
			if k in ["body", "kind", "count", "at", "after", "again", "mood", "weapon"] or r[k] is String and r[k] == "": continue
			if k == "wear" and not r[k] is Array or Foes.PLAIN.has(k) and typeof(r[k]) != typeof(Foes.PLAIN[k]) and not (r[k] is float and (Foes.PLAIN[k] is int or Foes.PLAIN[k] is float)):
				tell("a foe's '%s' cannot be %s" % [k, r[k]])
				continue
			o[k] = r[k]
		var n := int(r.get("count", 1))
		var due := []
		for i in n: due.append(float(r.get("after", 0.0)))
		_herds.append({"kind": body, "o": o, "at": r.get("at", "round"), "mood": r.get("mood", ""), "again": float(r.get("again", 0.0)), "due": due, "live": []})
	tick(0.0)

## Another land has been built: those of the first one stand there and nowhere else.
static func landed() -> void:
	for q in _herds:
		for i in q.live.size(): q.due.append(0.0)
		q.live = []

static func tick(dt: float) -> void:
	if _land != World.kind: return
	for q in _herds:
		for i in range(q.live.size() - 1, -1, -1):
			var b: Variant = q.live[i]
			if is_instance_valid(b) and b.alive: continue
			q.live.remove_at(i)
			if q.again > 0.0: q.due.append(q.again)
		for i in range(q.due.size() - 1, -1, -1):
			q.due[i] -= dt
			if q.due[i] > 0.0: continue
			var at := _where(q.at)
			if at == Vector3.INF:
				q.due[i] = 1.0
				continue
			q.due.remove_at(i)
			q.live.append(_come(q, at))

static func _come(q: Dictionary, at: Vector3) -> Foe:
	var h := Hero.it
	var hunts: bool = Foes.row(q.kind).mind != "shy" and (q.mood == "hunts" or q.mood == "" and (_clock == "last" or _clock == "seconds" and q.at is String and q.at == "round"))
	var o: Dictionary = q.o.duplicate()
	if hunts: o.merge({"leash": 1e6, "yaw": atan2(h.at.x - at.x, h.at.z - at.z)}, true)
	var b := Foes.add(q.kind, at, o)
	if hunts: b.hunt()
	return b

static func _where(at: Variant) -> Vector3:
	var near := Hero.it.at
	if at is String and at == "round":
		for i in 14:
			var a := _rng.randf() * TAU
			var r := _rng.randf_range(NEAR[0], NEAR[1])
			var x := near.x + sin(a) * r
			var z := near.z + cos(a) * r
			if World.open(x, z, 1.2): return Vector3(x, World.height(x, z), z)
		return Vector3.INF
	var c: Vector3
	if at is Array and at.size() > 1: c = Vector3(float(at[0]), 0.0, float(at[1]))
	elif at is String and at == "middle": c = (World.spot("start") + World.spot("far")) * 0.5
	else: c = World.spot(str(at))
	for i in 14:
		var x := c.x + _rng.randf_range(-7.0, 7.0) * minf(1.0, i / 4.0 + 0.3)
		var z := c.z + _rng.randf_range(-7.0, 7.0) * minf(1.0, i / 4.0 + 0.3)
		if World.open(x, z, 1.0): return Vector3(x, World.height(x, z), z)
	return Vector3(c.x, World.height(c.x, c.z), c.z)
