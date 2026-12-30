extends UiPanel
## Try.bat only (`-- try`): a hero of any level, dressed and taught, in a town or before a boss's gate, to look at what comes later without playing there first.
## Such heroes have a folder of their own (Save.folder): his real ones are never touched. Owner: Roland, GD.

static var cls := "warrior"
static var level := 20
static var dress := "rare"
static var falls := "each"         ## what the first bodies give: "each" one of every colour, one after another (Drops.shows); "" as in the game
static var where := ""            ## a hub's id, a boss's or one of NEWS; "": the town of his level
static var sky := ""              ## the weather that is held (Weather.KINDS), "own" the land's own wonder, "" as it comes
static var hour := -1.0           ## the time of day he comes at; -1: nine in the morning, as every new game

## Straight to what Robin added on 2026-12-30: [word, what stands on the button, level (0: as chosen), class ("": as chosen)]
const NEWS := [["craft", "A tailor or smith, with what they want in your bag", 0, ""], ["dawn", "The little dragon's dawn", 30, "magician"], ["sunk", "A sunken chest, and the elixir to breathe down there", 0, ""]]
const SKIES := [["", "As it comes"], ["clear", "Clear"], ["rain", "Rain"], ["rainbow", "Rainbow"], ["storm", "Storm"], ["snow", "Snow"], ["sand", "Sandstorm"], ["mist", "Mist"], ["own", "What only this land has"]]

func make() -> void:
	heading = "Try a hero"
	wide = 1060.0
	pauses = true

func fresh() -> void:
	clear()
	chips("Class", [["warrior", "Warrior"], ["magician", "Magician"]], cls, func(v: Variant) -> void: _pick(func() -> void: cls = v))
	chips("Level", [1, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60], level, func(v: Variant) -> void: _pick(func() -> void:
		level = int(v)
		where = ""))
	chips("Clothes and weapon", [["common", "Common"], ["uncommon", "Uncommon"], ["rare", "Rare"], ["epic", "Epic"], ["legendary", "Legendary"]], dress, func(v: Variant) -> void: _pick(func() -> void: dress = v))
	var here := where if where else town(level)
	chips("In a town", Zones.hubs().map(func(h: Dictionary) -> Array: return [h.id, str(h.name).get_slice(",", 0)]), here, func(v: Variant) -> void: _pick(func() -> void: where = v))
	chips("Or before a boss's gate, at its level", bosses().map(func(b: Array) -> Array: return [b[0], "%d  %s" % [b[1], b[2]]]), here, func(v: Variant) -> void: _pick(func() -> void:
		where = v
		level = boss_level(v)))
	chips("Or straight to something new", NEWS, here, func(v: Variant) -> void: _pick(func() -> void:
		where = v
		for q: Array in NEWS: if q[0] == v:
			if q[2]: level = q[2]
			if q[3]: cls = q[3]))
	chips("Weather", SKIES, sky, func(v: Variant) -> void: _pick(func() -> void: sky = v))
	chips("Time of day", [[-1.0, "Morning"], [12.0, "Noon"], [19.3, "Evening"], [23.0, "Night"]], hour, func(v: Variant) -> void: _pick(func() -> void: hour = float(v)))
	chips("What falls out of the first you fell", [["each", "One of every colour, common to legendary"], ["", "As in the game"]], falls, func(v: Variant) -> void: _pick(func() -> void: falls = v))
	note("All skills of the level are learnt, and the talent points are yours to give (N). These heroes are kept apart from your own.", "Small")
	into = foot_row()
	clear(into)
	button("Back", func() -> void: Ui.open("title"))
	fill()
	button("Go there", func() -> void: go(cls, level, dress, here), "Go")
	into = body

func _pick(act: Callable) -> void:
	act.call()
	Ui.fresh("try")

## The town where one of that level belongs.
static func town(l: int) -> String:
	if l < 4: return "hearthglade"
	if l == 20: return "aurenhal"
	var best := "millbrook"
	for h: Dictionary in Zones.hubs():
		var z := Zones.one(h.zone)
		if h.id != "hearthglade" and h.id != "aurenhal" and l >= int(z.levels[0]): if int(z.levels[0]) >= int(Zones.one(Zones.one(best).zone).levels[0]): best = h.id
	return best

static func bosses() -> Array:
	var l: Array = []
	for a: Dictionary in Zones.areas(): if a.has("boss"): l.append([a.boss, int(a.level), Mobs.kind(a.boss).name])
	l.sort_custom(func(a: Array, b: Array) -> bool: return a[1] < b[1])
	return l

static func boss_level(id: String) -> int:
	for b in bosses(): if b[0] == id: return b[1]
	return level

static func go(cls_: String, level_: int, dress_: String, where_: String) -> void: Ui._behind(func() -> void:
	Ui.close()
	Save.anew(1)
	Sheet.make("Traveller", cls_, {})
	Sheet.made = true
	Bus.it.made.emit()
	Sheet.set_level(level_)
	Sheet.outfit(level_, dress_, true)
	Sheet.learn_all()
	Sheet.gain_coins(Rules.coins(level_) * 200)
	for kind: String in ["health", "mana"] if cls_ == "magician" else ["health"]: Sheet.give(Items.make(Loot.potion(level_, null, kind)), 5)
	for id: String in trinkets(cls_, level_): Sheet.give(Items.make(id))
	pack(cls_, level_)
	for h: Dictionary in Zones.hubs(): Stones.known[h.id] = true
	for m: String in Mounts.ALL: if int(Data.table("goods")[m].level) <= level_: Mounts.owned[m] = true
	Combat.left_with(1e9, 1e9 if Combat.hero.power_kind == "mana" else 0.0)
	_knows(level_)
	if cls_ == "magician" and level_ >= 30 and where_ != "dawn": Sheet.gain_skill("m_dragon")
	if Mobs.is_boss(where_): _gate(where_)
	else: match where_:
		"craft": Folk.to(maker(cls_, level_))
		"dawn": _dawn()
		"sunk": _sunk()
		_: Folk.to(where_)
	World.set_weather(own() if sky == "own" else sky, true)
	if hour >= 0.0: World.at_hour(hour)
	Ui.it.hud.hush()      # not sixty levels and a bag full of things told one after the other
	if falls: Drops.shows = Items.RARITY.duplicate()
	Save.began = true
	Save.write(1))

## Of all that Robin added on 2026-12-30 something in his bag, to be tried at once: two bags hung and one to hang, scrolls of each strength, every elixir, and what the smith, the tailor and the scribe want for two pieces of his level.
static func pack(cls_: String, l: int) -> void:
	var G := Data.table("goods")
	var bags := G.keys().filter(func(id: String) -> bool: return G[id] is Dictionary and G[id].get("kind", "") == "bag" and int(G[id].level) <= maxi(l, 6))
	bags.sort_custom(func(a: String, b: String) -> bool: return int(G[a].level) > int(G[b].level))
	for i in 3:
		Sheet.give(Items.make(bags[i % bags.size()]))
		if i < 2: for k in Sheet.bag.size(): if not Sheet.bag[k].is_empty() and Sheet.bag[k].item.id == bags[i % bags.size()]:
			Sheet.hang(k)
			break
	var size := clampi(ceili(l / 10.0), 1, 6)
	for id: String in Items.scroll_ids(): if id == "scroll_clean" or id.ends_with("_%d" % size): Sheet.give(Items.make(id), 2 if id == "scroll_clean" else 5)
	for id: String in G: if G[id] is Dictionary and G[id].get("kind", "") == "elixir" and int(G[id].level) <= maxi(l, 10):
		if not id.right(1).is_valid_int() or id.right(1) == str(clampi(1 + l / 20, 1, 3)): Sheet.give(Items.make(id), 2)
	var made := made_for(cls_, l)
	for id: String in made: for q: Dictionary in Craft.needs(id): Sheet.give(Items.make(q.id), int(q.n))

## The one who makes what his class wears, in the town of his level.
static func maker(cls_: String, l: int) -> String:
	var hub := town(maxi(l, 5))
	for p: Dictionary in Data.table("npcs").people: if p.hub == hub and p.get("craft", "") == ("smith" if cls_ == "warrior" else "tailor"): return p.id
	return hub

## Whatever lives below his level he has met: the Book of Beasts is half written, the rest of it still dark.
static func _knows(l: int) -> void:
	for a: Dictionary in Zones.areas():
		for m: Dictionary in a.get("mobs", []): if int(m.levels[0]) < l - 2: Sheet.felled[m.id] = 5 + hash(m.id) % 60
		if a.has("boss") and int(a.level) < l - 4: Sheet.felled[a.boss] = 1 + hash(a.boss) % 3

## The weather that only the land he stands in has.
static func own() -> String:
	for k: String in Data.table("moods").zones.get(Zones.at(Hero.it.at.x, Hero.it.at.z), {}).get("weather", {}): if k in Weather.OWN and k != "rainbow": return k
	return "storm"

## On top of the Dawn Stair with the quest in his book; the three crystals are his to light.
static func _dawn() -> void:
	for q: String in Quests.row("gs_dawn").get("after", []) + ["gs_sparks"]: Quests.done[q] = 1      # what comes before it, without its materials
	Quests.take("gs_dawn")
	Hero.it.place(Places.spot("dawn_stair", "top"), Places.turn("dawn_stair", "top"))
	Main.it.view.yaw = Hero.it.yaw

## On the shore by a chest that lies deep, his face to it.
static func _sunk() -> void:
	var c := World.spot("sunken_crownlands_2")
	var face := World.water(c.x, c.z)
	for r in range(6, 160, 2): for i in 24:
		var p := c + Vector3(sin(i * TAU / 24), 0, cos(i * TAU / 24)) * r
		p.y = World.height(p.x, p.z)
		if p.y < face + 0.3 or p.y > face + 3.0 or World.push(p, 0.6).distance_to(p) > 0.2: continue
		Hero.it.place(p, atan2(c.x - p.x, c.z - p.z))
		Main.it.view.yaw = Hero.it.yaw
		return

## Two pieces of his level that somebody can make for him: something for the hands and a weapon.
static func made_for(cls_: String, l: int) -> Array[String]:
	var o: Array[String] = []
	for slot: String in ["hands", "weapon"]:
		var best := ""
		for who: String in ["smith", "tailor", "scribe"]: for id: String in Craft.ids(who):
			var i := Items.make(id)
			if i.slot == slot and i.cls in ["", cls_] and Craft.at_level(id) <= l and (best == "" or Craft.at_level(id) > Craft.at_level(best)): best = id
		if best: o.append(best)
	return o

## The four newest trinkets one of that level may wear, for him to choose from.
static func trinkets(cls_: String, l: int) -> Array:
	var T := Data.table("trinkets")
	var all: Array = T.keys().filter(func(id: String) -> bool: return T[id] is Dictionary and int(T[id].get("level", 99)) <= l and T[id].get("cls", cls_) in ["", "both", cls_])
	all.sort_custom(func(a: String, b: String) -> bool: return int(T[a].level) > int(T[b].level))
	return all.slice(0, 4)

## On the road to it, outside the edge of the lair, his face to it.
static func _gate(id: String) -> void:
	var b := Camps.stand_boss(id, Camps.lair(id).at) as Boss
	var c := b.at
	var p := b.on_floor(b.lair.yaw, float(b.lair.r) + 12.0)
	var least := INF
	for w: Dictionary in (JSON.parse_string(FileAccess.get_file_as_string(Land.folder + "/roads.json")) as Dictionary).roads:
		var q: Array = w.pts[-1]
		if Vector2(q[0] - c.x, q[2] - c.z).length() > 12.0: continue
		for k in w.pts.size():
			var off := absf(Vector2(w.pts[k][0] - c.x, w.pts[k][2] - c.z).length() - float(b.lair.r) - 14.0)
			if off < least:
				least = off
				p = Vector3(w.pts[k][0], World.floor_at(w.pts[k][0], w.pts[k][2], World.height(w.pts[k][0], w.pts[k][2]) + 1.0), w.pts[k][2])
	Hero.it.place(p, atan2(c.x - p.x, c.z - p.z))
	Main.it.view.yaw = Hero.it.yaw
