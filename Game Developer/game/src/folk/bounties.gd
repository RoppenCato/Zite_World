class_name Bounties
extends RefCounted
## The endless ones, from level 20 on: three in every hub ("fell 12 of ..."), and a boss a day; in Aurenhal from all lands about his level. Nothing of them is written down: an id says all of it, "b.<hub>.<place 0 to 3>.<turn>.<his level then>", and the same id always makes the same quest.
## When one is told a new one hangs in its place. Owner: Dale. Who has them: `bounty` in data/npcs.json.

const FROM := 20
const PLACES := 3                ## and one more for the boss of the day
const SAY := [
	"%s, too many of them. It is always too many. A good dozen fewer would do nicely, or as near as you can count.", "The travellers are complaining about the %s. The %s aren't complaining at all, which is worse.",
	"Somebody has drawn a very rude picture of the %s on the board. Below it: 'Please help.'", "%s again. I had hoped that they'd get bored.", "It says here: %s, seen, heard, and in one case smelt. See to it, would you?",
	"There is a fair price on %s this week. Ask me why, and I'll tell you about my cousin's cart."]
const BOSS := ["%s has been seen up and about again. You'd think that once would be enough. It never is.", "I don't know how %s does it. Up again, and in a mood. One name for the board, today only.", "%s. Back. I've stopped being surprised, and started being organised."]
const DONE := ["Crossed out! That's my favourite part. Here is yours.", "Very good. I'll tell them it was easy. It wasn't? I'll tell them that too.", "All of them? You counted? I shan't check.", "Done and dusted. Mind the dust."]

static var turns := {}           ## hub: [turns of each place]
static var boss_day := {}        ## hub: the day its boss was last told
static var _rows := {}

static func start() -> void:
	turns = {}
	boss_day = {}
	_rows = {}
static func give() -> Dictionary: return {"turns": turns.duplicate(true), "boss_day": boss_day.duplicate()}
static func take(d: Dictionary) -> void:
	turns = (d.get("turns", {}) as Dictionary).duplicate(true)
	boss_day = (d.get("boss_day", {}) as Dictionary).duplicate()

## What hangs in a hub today, those he has taken left out: [ids]
static func list(hub: String) -> Array:
	var o := []
	if Sheet.level < FROM: return o
	var t: Array = turns.get(hub, [0, 0, 0, 0])
	for i in PLACES + 1:
		if i == PLACES and int(boss_day.get(hub, -1)) == World.day: continue
		if Quests.log.any(func(q: Dictionary) -> bool: return q.id.begins_with("b.%s.%d." % [hub, i])): continue
		var id := "b.%s.%d.%d.%d" % [hub, i, int(t[i]), Sheet.level]
		if row(id) and Sheet.level >= Quests.first(id): o.append(id)
	return o

static func over(id: String) -> void:
	var p := id.split(".")
	var t: Array = turns.get_or_add(p[1], [0, 0, 0, 0])
	t[int(p[2])] = int(t[int(p[2])]) + 1
	if int(p[2]) == PLACES: boss_day[p[1]] = World.day

static func row(id: String) -> Dictionary:
	if _rows.has(id): return _rows[id]
	var p := id.split(".")
	if p.size() != 5: return {}
	var hub := Zones.one(p[1])
	var giver := Folk.with_deed("bounty", p[1])
	var lvl := int(p[4])
	var dice := RandomNumberGenerator.new()
	dice.seed = hash(id)
	var city: bool = hub.get("zone", "") == "crownlands"
	var boss := int(p[2]) == PLACES
	var l := []                   # [mob, level, area]
	for a: Dictionary in Zones.areas():
		if not city and a.zone != hub.get("zone", ""): continue
		if boss:
			if a.has("boss") and (not city or int(a.level) <= lvl + 2 and int(a.level) >= lvl - 8): l.append([a.boss, int(a.level), a])
		else:
			for m: Dictionary in a.get("mobs", []):
				var top := int(m.levels[-1])
				if m.id != "ancient_dragon" and not l.any(func(q: Array) -> bool: return q[0] == m.id) and int(m.levels[0]) <= lvl + (1 if city else Quests.EARLY) and (not city or top >= lvl - 5): l.append([m.id, clampi(lvl, int(m.levels[0]), top), a])
	if l.is_empty(): return {}
	# the three beside each other want different things
	var i := int(p[2])
	var w: Array = l[(dice.randi() if boss else i + PLACES * ((hash(p[1]) + int(p[3])) % maxi(1, ceili((l.size() - i) / float(PLACES))))) % l.size()]
	var many := 1 if boss else 10 + dice.randi() % 4
	var name_ := mob_name(w[0], not boss)
	var far := clampf(1.0 - 0.12 * maxf(0.0, lvl - int(w[1]) - 4.0), 0.1, 1.0)      # what is far below him gives little
	var say: String = (BOSS if boss else SAY)[dice.randi() % (BOSS if boss else SAY).size()]
	var r := {"name": ("Wanted: %s" if boss else "Bounty: %s") % name_, "zone": w[2].zone, "level": int(w[1]), "giver": giver, "ender": giver, "after": [],
		"say": say.replace("%s", name_), "wait": "Still on the board. So are you, in a way.", "done": DONE[dice.randi() % DONE.size()],
		"tasks": [{"kind": "boss" if boss else "kill", "of": w[0], "n": many, "words": "%s felled" % name_}], "xp": (0.18 if boss else 0.11) * far, "coins": 12.0 if boss else 5.0}
	_rows[id] = r
	return r


static func mob_name(id: String, many := false) -> String:
	var n := str(Data.table("bosses" if Zones.areas().any(func(a: Dictionary) -> bool: return a.get("boss", "") == id) else "mobs").get(id, {}).get("name", "")) if _there(id) else ""
	if n == "": n = id.capitalize()
	if not many: return n
	for e: Array in [["wolf", "wolves"], ["Wolf", "Wolves"], ["Harpy", "Harpies"], ["harpy", "harpies"], ["Witch", "Witches"], ["Mummy", "Mummies"], ["Dead", "Dead"], ["Yeti", "Yeti"], ["beast", "beasts"], ["Leech", "Leeches"]]:
		if n.ends_with(e[0]): return n.trim_suffix(e[0]) + e[1]
	return n + "s"
static func _there(id: String) -> bool:
	var t := "bosses" if Zones.areas().any(func(a: Dictionary) -> bool: return a.get("boss", "") == id) else "mobs"
	return ResourceLoader.exists("res://data/%s.json" % t) or FileAccess.file_exists("res://data/%s.json" % t)
