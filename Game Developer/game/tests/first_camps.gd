extends "res://tests/first_hour.gd"
## The errands among the beasts in the first hour, by Ross's own player (first_hour.gd): he comes from the town's side, in what a hero of that level really has on, and hunts until the errand is done or he falls. How often does he fall, who fells him, how many were at him then?
##     FLAGS=--headless M=2400 sh tools/play.sh first_camps C:/folder area=bramble_run cls=magician level=2 [n=20] [potions=3] [kills=7]      Owner: Curt.

const Plays := preload("res://tests/plays.gd")
## What they wore in Ross's hours: [kind, tier, rarity], at that level and until the next one named.
const WORE := {
	"magician": {
		1: [["staff", 0, "common"], ["magician_legs", 0, "common"], ["magician_feet", 0, "common"]],
		4: [["staff", 0, "common"], ["magician_legs", 0, "common"], ["magician_feet", 0, "common"], ["magician_chest", 0, "common"], ["magician_head", 0, "common"], ["magician_hands", 0, "common"]],
		6: [["wand", 1, "uncommon"], ["orb", 0, "common"], ["magician_legs", 0, "common"], ["magician_feet", 1, "uncommon"], ["magician_chest", 0, "common"], ["magician_head", 0, "common"], ["magician_hands", 0, "common"], ["magician_shoulders", 0, "common"]]},
	"warrior": {
		1: [["sword", 0, "common"], ["shield", 0, "common"], ["warrior_legs", 0, "common"], ["warrior_feet", 0, "common"]],
		4: [["sword", 0, "common"], ["shield", 0, "common"], ["warrior_legs", 0, "common"], ["warrior_feet", 0, "common"], ["warrior_chest", 0, "common"], ["warrior_head", 0, "common"], ["warrior_hands", 0, "common"]],
		6: [["mace", 1, "uncommon"], ["shield", 0, "common"], ["warrior_legs", 0, "common"], ["warrior_feet", 1, "uncommon"], ["warrior_chest", 0, "common"], ["warrior_head", 0, "common"], ["warrior_hands", 0, "common"], ["warrior_shoulders", 0, "common"]]}}
const ERRAND := {"bramble_run": [["wild_boar"], 7], "bristle_hollow": [["wild_boar", "meadow_wolf"], 10]}
var fell_ := 0
var by := {}
var worst := {}
var who := ""

func play() -> void:
	Save.began = true
	Mobs.lawless = false
	Trial.watches = true
	_busy = true      # no pictures
	_log = FileAccess.open(out.path_join("notes.txt"), FileAccess.WRITE)
	_net()
	cls = str(Main.args.get("cls", "magician"))
	var id := str(Main.args.get("area", "bramble_run"))
	var level := int(Main.args.get("level", "2"))
	var mobs: Array = ERRAND[id][0]
	Bus.it.felled.connect(func(u: Unit, b: Unit) -> void:
		if u != Combat.hero:
			fell_ += 1 if u.id in mobs else 0
			return
		var at_him := Mobs.list.filter(func(m: Unit) -> bool: return m.in_fight and not m.dead)
		who = "felled by %s at (%.0f, %.0f), %s at him" % [b.name if b else "?", hero().at.x, hero().at.z, ", ".join(at_him.map(func(m: Unit) -> String: return "%s %d (%.0f %%)" % [m.name, m.level, m.share() * 100.0]))])
	Bus.it.hit.connect(func(s: Unit, u: Unit, n_: float, how: Dictionary) -> void:
		if u != Combat.hero or not s is Mob: return
		var k := "%s %s" % [s.name, str(how.get("id", "?")).trim_prefix(s.id + "_")]
		by[k] = float(by.get(k, 0.0)) + n_ / u.hp_max
		worst[k] = maxf(float(worst.get(k, 0.0)), n_ / u.hp_max))
	var n := int(Main.args.get("n", "20"))
	var kills := int(Main.args.get("kills", str(ERRAND[id][1])))
	var falls_ := 0
	var long := 0.0
	var all_ := 0
	for i in n:
		var o := await _errand(id, level, mobs, kills)
		falls_ += 1 if o.fell else 0
		long += o.t
		all_ += o.n
		if o.fell or o.n < kills: say("   %d: %s after %.0f s, %d felled%s" % [i + 1, "HE FELL" if o.fell else "no end", o.t, o.n, ", " + who if o.fell else ""])
	var l := by.keys()
	l.sort_custom(func(x: String, y: String) -> bool: return by[x] > by[y])
	say("%s, %s of %d: fell in %d of %d errands (%d beasts, %.1f falls in 100 of them), %.0f s each; harm for each beast: %s" % [id, cls, level, falls_, n, all_, 100.0 * falls_ / maxf(1.0, all_), long / n, ", ".join(l.slice(0, 7).map(func(k: String) -> String: return "%s %.3f (worst %.2f)" % [k, by[k] / maxf(1.0, all_), worst[k]]))])

func _errand(id: String, level: int, mobs: Array, kills: int) -> Dictionary:
	Mobs.clear()
	Lies.clear()
	Trial.reds.clear()
	Combat.let_go()
	var A: Dictionary = Camps.all[id]
	for p: Dictionary in A.places:
		p.back = 0.0
		p.new = true
	var a: Dictionary = A.row
	var hub: Dictionary = {}
	for q: Dictionary in Zones.hubs(): if hub.is_empty() or Vector2(q.x - a.x, q.z - a.z).length() < Vector2(hub.x - a.x, hub.z - a.z).length(): hub = q
	var u := Vector2(hub.x - a.x, hub.z - a.z).normalized() * (float(a.r) + 12.0)
	if hero().down: Combat.rise(Vector3(a.x + u.x, 0, a.z + u.y))
	await tp(a.x + u.x, a.z + u.y, a.x, a.z)
	_be(cls, level, false, "common")
	Sheet.gear.clear()
	var wore: Array = []
	for at_: int in WORE[cls]: if level >= at_: wore = WORE[cls][at_]
	for q: Array in wore:
		var item := Items.make("%s_%02d" % [q[0], q[1]], q[2])
		Sheet.gear[str(item.slot)] = item
	Sheet._changed()
	Plays.points(Plays.tree(cls))
	Sheet.take("potion_health_1", Sheet.count("potion_health_1"))
	Sheet.give(Items.make("potion_health_1"), int(Main.args.get("potions", "3" if level < 5 else "2")))
	Extras._waits.clear()
	var h := Combat.hero
	h.auras.clear()
	h.dead = false
	h.hp = h.hp_max
	if h.power_kind == "mana": h.power = h.power_max
	if by.is_empty(): say("(%s of %d: %.0f health; %s)" % [cls, level, h.hp_max, _has_on()])
	fell_ = 0
	who = ""
	await secs(2.0)
	var t := played
	while played - t < 600.0 and fell_ < kills and not hero().down and not h.dead: await _hunts(mobs, a)
	return {"fell": hero().down or h.dead, "t": played - t, "n": fell_}
