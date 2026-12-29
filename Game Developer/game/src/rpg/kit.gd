class_name RpgKit
extends Node3D
## The role-playing kit: the one part main.gd knows of ("kit": "rpg" in data/game.json). It has the hero's sheet, sets the others up and calls each in turn once a frame. RPG.md says how it hangs together.
##   sheet   who he is and what he has (sheet.gd; loot.gd, trade.gd and quests.gd are the rules that change it)
##   herds   who stands in the fields        powers   what his skills do        drops   what lies on the ground
##   town    the folk and what they offer     shine    the light of it all       boards/  what he sees over the glass

const RUNS := 5.0                  ## metres a second: a camp is six seconds from the next
const EYE := 7.5                   ## metres behind him
const AWAY := 5.0                  ## so long after the last blow, his or theirs, he rests and mends
const RESTS := 0.05                ## of his health and mana a second, then
const CHAIN := 6.0                 ## the next must fall within so long
const UP := 3.0                    ## seconds he lies when he has fallen
const KEEP := 10.0                 ## never writes a save sooner than this after the last
## How hard each of his blows is against a skill's power of 1; the rules reckon with one plain blow a swing (classes.json). PACE: his real blows are quicker than `swing` there (src/fight.gd); measured by tests/rpg_play.gd.
const BLOWS := {"light": 1.0, "last": 1.45, "heavy": 1.9, "leap": 2.1, "arrow": 1.0, "bash": 0.35, "skill": 1.0}
const PACE := {"sword": 0.72, "axe": 0.60, "spear": 0.70, "bow": 1.0, "staff": 0.75, "mace": 0.72}

## The words of the idea file that only the kit reads (src/idea.gd asks for them before it calls a word unknown).
const IDEA := {"hero": ["class"]}

static var it: RpgKit

var sheet: RpgSheet
var herds: RpgHerds
var powers: RpgPowers
var drops: RpgDrops
var town: RpgTown
var shine: RpgShine
var named: RpgNamed
var lands := {}
var zone := ""                     ## the zone of zones.json he stands in
var quiet := 99.0                  ## seconds since anybody struck
var chain := 0
var _chain := 0.0
var _blows := []                   ## his blows of this frame: {foe, hp, crit}: the number is told when it is seen that it went in
var _act: Variant = null
var _due := false
var _since := 99.0
var _fell := -1.0
var _town := false
var _hp_max := 0.0
var _home := 0.0                   ## seconds until the recall flask takes him
var _from := Vector3.ZERO
var _asks := false                 ## a new game: who he is is still to be chosen

func _ready() -> void:
	it = self
	name = "Rpg"
	lands = Data.table("rpg/lands")
	_arms()
	var H: Dictionary = Ui.idea.get("hero", {})
	sheet = RpgSheet.new(str(H.get("class", Main.args.get("class", "warden"))), int(Main.args.get("luck", 1 if Save.quiet() else randi() % 1000000)))
	_asks = not H.has("class") and not Main.args.has("class") and not Save.quiet()
	shine = RpgShine.new()
	add_child(shine)
	drops = RpgDrops.new(self)
	add_child(drops)
	herds = RpgHerds.new(self)
	add_child(herds)
	town = RpgTown.new(self)
	add_child(town)
	powers = RpgPowers.new(self)
	named = RpgNamed.new(self)
	_glass()
	Fight.his = _his
	Fight.theirs = _theirs
	Foes.it.fell.connect(_felled)
	var h := Hero.it
	h.struck.connect(func(_a = null, _b = null, _c = null) -> void: quiet = 0.0)
	h.died.connect(func() -> void:
		_fell = 0.0
		Ui.it._fell = -1.0)      # its board stays shut: the kit brings him up again
	World.on_built.append(_land)
	Save.keep("rpg", sheet.give, _take, RpgSheet.VERSION, {})
	Save.about = func() -> String: return "%s, level %d, %s" % [sheet.row().name, sheet.d.level, sheet.D.by.zones[sheet.d.zone].name if sheet.d.zone else "at the beginning"]
	_land()
	changed(true)
	powers.mana = sheet.stats().mana
	Main.it.view.want = EYE      # further off than the starter's own, so that a camp of three stands in the picture; the wheel is his
	Main.it.view.pitch = 0.36

func _take(v: Variant) -> void:
	sheet.take(v)
	powers.reset()
	drops.clear()
	_land()
	changed(true)
	powers.mana = sheet.stats().mana
	Hero.it.hp = Hero.it.hp_max
	Ui.fresh()

## A land has been built, or a save read: its fields and folk are laid anew.
func _land() -> void:
	Foes.clear()
	drops.clear()
	herds.lay()
	town.lay()

# ---- his body ----

## Whatever of the sheet has changed is seen on him: health, speed, what he holds and wears.
func changed(anew := false) -> void:
	sheet.changed()
	var h := Hero.it
	var S := sheet.stats()
	if absf(S.hp - _hp_max) > 0.5 or anew:
		var share := h.hp / maxf(1.0, _hp_max) if _hp_max > 0.0 and not anew else 1.0
		_hp_max = S.hp
		h.hp_max = roundf(S.hp)
		h.hp = clampf(share, 0.0 if h.down else 0.01, 1.0) * h.hp_max
	h.stats["run"] = RUNS / 4.4 * (1.06 if sheet.light() else 1.0)
	h.stats["haste"] = S.haste
	h.stats["breath"] = 3.0          # his blows and steps cost little breath: the mana is what he spends
	h.stats["mend"] = 0.0            # and he mends by the rules here
	Ui.level = sheet.d.level
	_wear(h)
	Ui.fresh()

## The kit's own shapes and rows stand beside the starter's in its tables (data/rpg/arms.json).
func _arms() -> void:
	var A: Dictionary = Data.table("rpg/arms").arms
	for k: String in A: for n: String in A[k].shapes:
		var f := "res://data/rpg/shapes/%s.res" % n
		if ResourceLoader.exists(f): Data._shapes[n] = load(f)
		if A[k].has("row"): Data.table("weapons")["rpg_" + n] = {"like": A[k].row, "shape": n}.merged(A[k].get("set", {}))

## The shape a piece has: finer with its level and its rarity.
static func shape_of(p: Dictionary) -> String:
	var A: Dictionary = Data.table("rpg/arms")
	if not A.arms.has(p.kind): return ""
	var l: Array = A.arms[p.kind].shapes
	return l[mini(l.size() - 1, int(p.level / 12.0) + int(A.steps[p.rarity]))]

var _worn := ""
func _wear(h: Hero) -> void:
	var G: Dictionary = sheet.d.gear
	var key := str(["weapon", "off", "body", "feet", "head"].map(func(s: String) -> String: return "%s %d %s" % [G[s].kind, G[s].level, G[s].rarity] if G.has(s) else ""))
	if key == _worn: return
	_worn = key
	h.wield("rpg_" + shape_of(G.weapon) if G.has("weapon") else "fists", shape_of(G.off) if G.has("off") and G.off.kind == "shield" else "")
	var names := ["trousers"]
	var dye := {}
	if G.has("body"):
		names.append("tunic")
		dye["tunic"] = cloth(G.body.level)
	if G.has("feet"): names.append("shoes")
	h.dress(names, dye)

## Each metal has a cloth of its own colour, so that a new coat is seen.
static func cloth(level: float) -> Color: return Color(["8a7a5c", "6f7f56", "7a4a34", "4a6a80", "8a3a34", "4a4a72", "3f6a5a", "96763a", "5a3a5e", "2f4a6a", "7a2a3a", "c8c0a8"][clampi(int(level / 5.0), 0, 11)])

# ---- blows ----

func _his(n: float, f: Foe, o: Dictionary) -> float:
	quiet = 0.0
	if o.get("reckoned", false): return n
	var kind: String = sheet.d.gear.weapon.kind if sheet.d.gear.has("weapon") else ""
	if kind == "staff" and o.how in ["light", "last"]: return 0.01      # it throws: the bolt is what bites (_throws)
	var m: float = BLOWS.get(o.how, 1.0) * PACE.get(kind, 0.7) * (o.open if o.get("open") is float and o.open > 1.0 else 1.0)
	if o.how == "arrow": m *= clampf(n / 30.0, 0.25, 1.0)                    # half drawn, half as hard
	var d := powers.reckon(f, m)
	_blows.append({"foe": f, "hp": f.hp, "crit": powers.crit})
	return d

func _theirs(n: float, _f: Foe, _A: Dictionary) -> float:
	quiet = 0.0
	var S := sheet.stats()
	if _f == null: return n / 100.0 * S.hp
	if sheet.r.one() < S.sum.dodge:
		Ui.number(Hero.it.at + Vector3(0, 2.0, 0), "missed", "miss")
		return 0.0
	var d := n * RpgRules.through(S.armour, sheet.d.level) * (1.0 + 0.04 * RpgRules.above(sheet.d.level, herds.level_of(_f)))
	named.struck(_f, d)
	return d

## A staff throws: each stroke with it sends a bolt as it lands.
func _throws(dt: float) -> void:
	var h := Hero.it
	if is_same(h.one, _act): return
	_act = h.one
	if not h.one.has("blow") or h.one.has("skilled") or not sheet.d.gear.has("weapon") or sheet.d.gear.weapon.kind != "staff": return
	var near: Variant = h.one.get("foe")      # whom the blow itself is meant for, or else the one he looks at
	var f: Foe = near if is_instance_valid(near) and near.alive else powers.aim(20.0)
	if f: h.face_to = atan2(f.at.x - h.at.x, f.at.z - h.at.z)
	var c := Color(str(powers.looks.classes[sheet.d.cls].hue))
	powers.soon(maxf(0.0, h.one.dur * h.one.hit - dt), func() -> void:
		var from := powers._hand()
		Snd.play("spell_go", 0.5)
		RpgShine.bolt({"from": from, "to": powers._breast(f) if f else from + Vector3(sin(h.yaw), 0, cos(h.yaw)) * 20.0, "speed": 30.0, "hue": c, "size": 0.42, "on": func() -> void:
			if f: powers.strike(f, BLOWS.light * PACE.staff, {"hue": c})}))

func _tell() -> void:
	for q: Dictionary in _blows:
		if not is_instance_valid(q.foe): continue
		var n: float = q.hp - maxf(0.0, q.foe.hp)
		if n > 0.5:
			named.landed(q.foe)
			powers.took(q.foe, n, q.crit)
	_blows.clear()

# ---- one has fallen ----

func _felled(f: Foe, _by := {}) -> void:
	var p: Variant = f.K.get("place")
	if p == null: return
	var b: Dictionary = f.K.beast
	herds.fell(f)
	named.felled(f)
	var at := f.at
	var got := RpgRules.xp_for(sheet.d.level, b.level, b.xp)
	chain = chain + 1 if _chain > 0.0 else 1
	_chain = CHAIN
	if b.rank in ["boss", "last"]:
		if not b.row.id in sheet.d.beaten: sheet.d.beaten.append(b.row.id)
		Snd.play("quest_done", 0.8)
	drops.fall(at, RpgLoot.fall(sheet, b))
	if not sheet.capped():
		Ui.number(at + Vector3(0, f.K.tall + 0.5, 0), "+%d" % roundi(got), "xp")
		gain(got)
	for q: Dictionary in RpgQuests.felled(sheet, b.row.id, World.day):
		if not q.ready: continue
		Ui.say("Done: %s. The board pays for it." % quest_name(q.id), "good")
		Snd.play("quest_new", 0.6)
	if int(sheet.d.book[b.row.id]) in sheet.D.beasts.book.steps: Ui.say("Book of beasts: %d %ss felled" % [sheet.d.book[b.row.id], b.row.name], "good")
	for w: String in sheet.d.track: _goal(w)
	dirty()

func quest_name(id: String) -> String:
	if sheet.D.by.quests.has(id): return RpgQuests.words(sheet.D, sheet.D.by.quests[id])
	return RpgQuests.words(sheet.D, RpgQuests.small(sheet, World.day)[int(id.right(1))])

func gain(n: float) -> void:
	var up := sheet.gain(n)
	if up > 0: _level(up)

func _level(_n: int) -> void:
	var h := Hero.it
	changed()
	h.hp = h.hp_max
	powers.mana = sheet.stats().mana
	powers.waits.clear()
	var c := Color("ffd873")
	RpgShine.pillar(h.at, c, 1.05, 5.5, 1.7, h)
	RpgShine.ring(h.at, 5.5, c, 0.9, 1.05)
	RpgShine.pool(h.at, 2.8, c, 1.4)
	RpgShine.motes(h.at + Vector3(0, 0.3, 0), c, 40, 5.0, -2.0, 1.3)
	Snd.play("level_up")
	var says := []
	if sheet.skill_points() > 0: says.append("a point for a skill (%s)" % Ui.key_of("rpg_skills"))
	var new_ := sheet.skills().filter(func(s: Dictionary) -> bool: return int(s.level) == sheet.d.level)
	if new_.size(): says.append("%s can be learnt" % new_[0].name)
	Ui.head("Level %d" % sheet.d.level, _up(", ".join(PackedStringArray(says))))
	town.marks()

static func _up(s: String) -> String: return s.left(1).to_upper() + s.substr(1)

# ---- what he is given ----

func got_piece(p: Dictionary, what: String) -> void:
	var row := RpgThings.piece(sheet, p, {"plain": true})
	if what == "sold":
		Ui.say("No room: %s sold" % row.name)
		return
	Ui.got(row.name, row.icon, 1, row.rare)
	Snd.play("loot_heavy" if p.rarity in ["rare", "epic", "named"] else "loot_small", 0.7)
	if not sheet.d.gear.has(p.slot) and sheet.unfit(p) == "" and sheet.wear(p):      # a bare place is filled at once
		Ui.say("You put it on", "good")
		changed()
	elif sheet.unfit(p) == "" and sheet.better(p) > 0.02: Ui.say("Better than yours: %s (%s)" % [row.name, Ui.key_of("bag")], "good")
	Ui.fresh()
	dirty()

func used(_id: String) -> void: quiet = 0.0

## A skill lays something on him for a while.
func buff(s: Dictionary, up: float) -> void:
	sheet.buff(s.id, s.gives, up, s.secs)
	changed()

# ---- the glass ----

func _glass() -> void:
	const B := "res://src/rpg/boards/"
	Ui.add("bag", load(B + "bag.gd"), KEY_TAB, "The bag")
	Ui.add("rpg_skills", load(B + "skills.gd"), KEY_K, "Skills")
	Ui.add("rpg_quests", load(B + "quests.gd"), KEY_L, "The log")
	Ui.add("rpg_stall", load(B + "stall.gd"))
	Ui.add("rpg_forge", load(B + "forge.gd"))
	Ui.add("rpg_store", load(B + "store.gd"))
	Ui.add("rpg_gate", load(B + "gate.gd"))
	Ui.add("rpg_class", load(B + "class.gd"))
	Ui.it.over_.add_child(RpgWorn.new())
	# the flasks lie by his running hand, on F and G; the player may choose others
	for q: Array in [["belt_9", KEY_F], ["belt_0", KEY_G]]:
		if Save.settings.keys.has(q[0]): continue
		InputMap.action_erase_events(q[0])
		var e := InputEventKey.new()
		e.physical_keycode = q[1]
		InputMap.action_add_event(q[0], e)
	Ui.words_for["belt_9"] = "Red flask"
	Ui.words_for["belt_0"] = "Blue flask"
	Ui.belt = _belt
	Ui.belt_use = func(i: int) -> void:
		if i < RpgSheet.BELT: powers.press(i)
		else: powers.drink("health" if i == 8 else "mana")

func _belt(i: int) -> Dictionary:
	if i >= RpgSheet.BELT:
		var of := "health" if i == 8 else "mana"
		var w: Array = powers.flask.get(of, [0.0, 1.0])
		return {"icon": RpgThings.FLASK[of][1], "n": int(sheet.d.flasks.get(of, 0)), "left": w[0], "of": w[1]}
	var id: String = sheet.d.belt[i]
	if not powers.known(id): return {}
	var w: Array = powers.waits.get(id, [0.0, 1.0])
	return {"icon": powers.look(id).icon, "left": w[0], "of": w[1], "dim": powers.mana < sheet.D.by.skills[id].get("mana", 0.0), "on": sheet.buffs.any(func(b: Dictionary) -> bool: return b.id == id)}

func _goal(id: String) -> void:
	if not sheet.D.by.quests.has(id): return
	var q: Dictionary = sheet.D.by.quests[id]
	var s := RpgQuests.at(sheet, id)
	Ui.goal(RpgQuests.words(sheet.D, q), minf(s.n, q.count), q.count)

## What he follows at the side, or nothing: his own choice.
func track(id := "") -> void:
	sheet.d.track = [id] if id else []
	if id: _goal(id)
	else: Ui.goal("")

# ---- once a frame ----

func step(dt: float) -> void:
	var h := Hero.it
	sheet.d.played += dt
	quiet += dt
	_since += dt
	var on := sheet.buffs.size()
	sheet.pass_time(dt)
	if sheet.buffs.size() != on: changed()
	if _chain > 0.0:
		_chain -= dt
		if _chain <= 0.0: chain = 0
	_tell()
	named.tick(dt)
	_throws(dt)
	powers.tick(dt)
	if quiet > AWAY and not h.down:
		h.heal(h.hp_max * RESTS * dt)
		powers.mana = minf(sheet.stats().mana, powers.mana + sheet.stats().mana * RESTS * dt)
	_goes_home(dt)
	if _asks and Save.began and Ui.panel == "":
		_asks = false
		if sheet.d.played < 5.0: Ui.open("rpg_class")
	_where(h)
	herds.step(dt)
	# a boss that is after him has the bar at the top, whoever else stands nearer
	for f in Foes.list: if f.alive and f.K.boss and f.awake() and f.d < 26.0: Fight.near = f
	var hands: Hands = Main.it.hands
	var use := hands.use and Ui.panel == "" and not h.down
	if _fell >= 0.0: _lies(dt, hands.use)
	elif town.step(dt, use): hands.use = false
	elif drops.step(dt, use): hands.use = false
	shine.step(dt)
	Ui.bar("mana", minf(powers.mana, roundf(sheet.stats().mana)), roundf(sheet.stats().mana), {"hue": "mana"})
	Ui.bar("xp", sheet.d.xp, 1.0 if sheet.capped() else sheet.need(), {"hue": "xp"})
	if _due and _since > KEEP and Save.began and not h.down and quiet > 1.0:
		_due = false
		_since = 0.0
		if Save.settings.self: Save.write()

func dirty() -> void: _due = true

func _where(h: Hero) -> void:
	var z := herds.zone_at(h.at)
	if z == "" or z == zone: return
	zone = z
	sheet.d.zone = z
	if not z in sheet.d.gates: sheet.d.gates.append(z)
	dirty()

## He has fallen: after a moment he stands again, at the way into the field or, if he presses E meanwhile, in the town. No board opens for it; a twentieth of his gold is gone and nothing else.
func _lies(dt: float, use: bool) -> void:
	_fell += dt
	if _fell > 0.8: Ui.prompt("Wake in the town")
	if _fell > 0.8 and use: _town = true
	if _fell > UP: rise("town" if _town else "field")

func rise(where: String) -> void:
	var lost := sheet.fall()
	_fell = -1.0
	_town = false
	var at := town.home() if where == "town" else herds.door(zone)
	Hero.it.rise(at)
	Hero.it.hp = Hero.it.hp_max
	powers.reset()
	quiet = 99.0
	herds.calm()
	if lost >= 1.0: Ui.say("You left %d gold behind" % roundi(lost))
	RpgShine.pillar(at, Color("ffe8b0"), 0.9, 3.5, 1.2, Hero.it)

## He stands in another land.
func arrived() -> void:
	zone = ""
	powers.reset()
	dirty()

func sell_junk() -> void:
	var l := RpgTrade.junk(sheet)
	var sum := 0.0
	for p: Dictionary in l: sum += RpgTrade.sell(sheet, p)
	Ui.say("%d things sold for %d gold" % [l.size(), roundi(sum)] if l.size() else "Nothing you would not miss", "coin" if l.size() else "hud")
	if l.size(): Snd.play("coins")
	changed()
	dirty()

## A new game: who he is has been chosen.
func begin(cls: String) -> void:
	sheet.d = RpgSheet.fresh(sheet.D, cls, sheet.d.seed)
	sheet.r = RpgRules.Luck.new(int(sheet.d.luck))
	powers.reset()
	changed(true)
	powers.mana = sheet.stats().mana
	town.marks()
	if Save.began: Save.write()

## What the board has paid him.
func paid(g: Dictionary) -> void:
	Ui.number(Hero.it.at + Vector3(0, 2.2, 0), "+%d" % roundi(g.xp), "xp")
	Ui.say("%d gold" % roundi(g.gold), "coin")
	for l: Dictionary in g.got:
		match l.what:
			"piece":
				var row := RpgThings.piece(sheet, l.piece, {"plain": true})
				Ui.got(row.name, row.icon, 1, row.rare)
			"gem":
				var row := RpgThings.gem(sheet, l.of, l.step)
				Ui.got(row.name, row.icon, 1, row.rare)
			"stone": Ui.got("Forging stone", "ore", int(l.n))
	Snd.play("quest_done")
	if g.levels > 0: _level(g.levels)
	if sheet.d.track.is_empty(): Ui.goal("")
	changed()
	town.marks()
	dirty()

## The flask that takes him to the town: some seconds in which he stands still and nobody strikes him.
func recall() -> void:
	if sheet.d.flasks.recall < 1 or Hero.it.down or _home > 0.0: return
	_home = float(sheet.D.zones.rules.recall_seconds)
	_from = Hero.it.at
	Snd.play("spell_grow", 0.7)
	RpgShine.pool(_from, 2.2, Color("a8d8ff"), _home)

func _goes_home(dt: float) -> void:
	if _home <= 0.0: return
	if Hero.it.at.distance_to(_from) > 1.0 or quiet < 0.1 or Hero.it.down:
		_home = 0.0
		return
	_home -= dt
	if _home > 0.0: return
	sheet.d.flasks.recall -= 1
	go("brackenford" if herds.land_of(town.town()) == "" else town.town())

## Through a gate or by a flask: to a zone, in this land or another.
func go(z: String) -> void:
	drops.gather()
	var land := herds.land_of(z)
	if land != "" and land != World.kind: World.go(land)
	var at := town.home() if sheet.D.by.zones[z].kind == "town" else herds.door(z)
	Hero.it.place(at)
	arrived()
	Snd.play("spell_back", 0.7)
	RpgShine.pillar(at, Color("a8d8ff"), 0.9, 3.5, 1.0, Hero.it)
