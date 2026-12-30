class_name Mobs
extends Node3D
## Everybody who lives out there: who stands where (data/zones.json, data/spawns.json), who wakes, who comes back, and the bosses in their lairs. Owner: Curt.
## What others may call is written here first, and stays.
##   Mobs.list                       every Unit near the hero, the dead too until they are gone (`dead`); those who live there, a boss's helpers, test ones
##   Mobs.spawn(id, at, level, rank) one more; Mobs.boss(id) the boss if it stands; Mobs.clear() nobody any more; Mobs.peace = true: nobody minds the hero (talk, a quest scene)
##   Mobs.corpse(at, reach) -> Unit  the nearest body with something on it;  Mobs.take(unit)  everything on it into his bag (E, right click)
##   Mobs.lies_under(from, dir) -> Mob     the body with something on it that the pointer is on, standing yet, falling, in the air or lying (Does, and whoever draws the pointer)
##   Mobs.wake(unit, by)             it comes for him, its pack too
## What a mob asks of the fight: src/mobs/mob.gd (auras it reads: slow, root, stun, silence; `shoved(to, secs, up)`); what it lays on the hero: slow, root, stun, fear, frog, dot with tick.
## Where things are: mob.gd one of them; minds.gd how it thinks, by its way; mob_move.gd and mob_moves.gd its specials; lies.gd what lies on the ground and flies; boss.gd and bosses/ the nineteen; camps.gd who stands where.

const AWAKE := 40            ## at most so many near him
const FAR := 175.0           ## nobody is there beyond this

static var it: Mobs
static var list: Array[Unit] = []                            ## all that stand near the hero, dead ones until they are gone
static var clock := 0.0
static var beat := 0
static var lawless := false               ## they fight in hubs too (tests in a land without zones)
static var peace := false
static var at_him := -99.0   ## when one of those who come one at a time was last at him
static var told := -9.0      ## when the last special began: two never begin in the same moment
static var took := 0.0       ## milliseconds of the last tick
static var _kinds := {}
static var _later: Array = []
static var _hub := ""
static var _hub_t := 0.0

static func start(main: Node3D) -> void:
	list.clear()
	clock = 0.0
	beat = 0
	peace = false
	told = -9.0
	at_him = -99.0
	_kinds.clear()
	_later.clear()
	_hub = ""
	_hub_t = 0.0
	it = Mobs.new()
	it.name = "Mobs"
	main.add_child(it)
	Lies.clear()
	Camps.start()
	Dawnling.start(main)
	if not Bus.it.hit.is_connected(_on_hit):
		Bus.it.hit.connect(_on_hit)
		Bus.it.felled.connect(_on_felled)
		Bus.it.cast_broken.connect(_on_broken)

static func him() -> Unit: return Combat.hero

## An aura of theirs on him. aura: as in data/minds.json; `dot` is said there in plain swings, `of` in seconds.
static func lay(m: Mob, aura: Dictionary, what: String) -> void:
	var a := aura.duplicate()
	if a.has("dot"): a.dot = float(a.dot) * m.dmg
	a.merge({"src": m, "icon": what, "school": m.K.school, "bad": true})
	Combat.lay(him(), a)
static func lift(id: String) -> void: Combat.lift(him(), id)

static var his_pace := Vector3.ZERO      ## how he goes just now, metres a second
static var _was_at := Vector3.ZERO
static func throw_him(from: Vector3, metres: float, secs := 0.3, up := 0.0) -> void:
	var u := (him().at - from) * Vector3(1, 0, 1)
	u = u.normalized() if u.length() > 0.05 else Vector3.FORWARD
	Combat.shove(him(), him().at + u * metres, secs, up)
## A little that way, this frame: a pull, a current.
static func drag_him(by: Vector3) -> void:
	var h := Hero.it
	if h == null or him().dead: return
	var p := World.push(h.at + by, 0.35)
	h.at.x = p.x
	h.at.z = p.z
	if h.ground: h.at.y = World.floor_at(p.x, p.z, h.at.y + 0.6)
	him().at = h.at

## The row of a kind: what data/mobs.json or bosses.json says over what data/minds.json says over PLAIN. A copy: a mob may change its own.
const PLAIN := {"name": "", "race": "beast", "way": "melee", "hp": 1.0, "dmg": 1.0, "swing": 2.0, "reach": 1.6, "run": 5.2, "walk": 1.4, "see": 12.0, "r": 0.5, "tall": 1.3, "scale": 1.0, "pack": 1,
	"roam": 7.0, "hover": 0.0, "hops": 0.0, "lives": 0, "specials": [], "tint": "", "colour": "c0b8a8", "school": "physical", "voice": "", "pitch": 1.0, "lands": 0.45, "firm": false, "swims": false,
	"lies_on_slopes": 0.0, "range": 18.0, "bolt": {}, "model": "", "ghost": 0.0, "turns": 7.0, "flees": 0.0, "mends": 0.0, "post": false, "resist": {}}
const MINE := ["special", "specials", "roam", "hover", "hops", "tint", "colour", "bolt", "model", "voice", "pitch", "like", "when", "strikes"]      ## of these minds.json has the last word
static func kind(id: String) -> Dictionary:
	if not _kinds.has(id):
		var mind: Dictionary = Data.table("minds").get(id, {})
		var o: Dictionary = kind(mind.like) if mind.has("like") else PLAIN.duplicate(true)
		o.merge(mind.duplicate(true), true)
		if mind.has("like") and not mind.has("model") and Models.has("%s%s" % [o.get("folder", "bosses/" if o.get("boss", false) else "mobs/"), id]):      # a cousin's mind in a skin of its own: the copy came with the cousin's model in it
			o.model = id
			o.tint = ""
		for f: String in ["mobs", "bosses"]:
			var row: Dictionary = _table(f).get(id, {})
			for k: String in row: if not k in MINE: o[k] = row[k]
			if row.is_empty(): continue
			var by := {}      # how often and how hard, by Norm's hand; `part`: the share of it each stroke of one has that strikes several times
			for s: Dictionary in ([row.special] if row.get("special") else []) + row.get("moves", []): by[s.id] = s
			for s: Dictionary in o.specials:
				if not by.has(s.id): continue
				if float(by[s.id].every) > 0.0: s.every = by[s.id].every
				if float(by[s.id].x) > 0.0: s.hit = float(by[s.id].x) * float(s.get("part", 1.0))
		for f: String in ["mobs", "bosses"]:      # Norm's rows of the rare ones give their girth as they stand; here it is before it is made larger
			var row: Dictionary = _table(f).get(id, {})
			if float(row.get("scale", 1.0)) != 1.0: o.r = float(row.get("r", o.r)) / float(row.scale)
		var fig: Dictionary = _table("mob_figures").get(o.model if o.model != "" else id, {})      # what the model itself measures
		if not fig.is_empty():
			o.tall = fig.tall
			o.feet = fig.feet
			o.broad = fig.broad
			if o.feet.has("walk") and o.hops <= 0.0 and o.hover <= 0.0: o.walk = clampf(float(o.feet.walk) * 1.25, 0.7, maxf(0.9, float(o.walk)))
		if o.way in ["ranged", "caster"] and float(o.reach) > 6.0:
			o.range = o.reach
			o.reach = 1.7 + float(o.r) * 0.5
		if o.name == "": o.name = id.capitalize()
		if o.model == "": o.model = id
		o.id = id
		_kinds[id] = o
	return _kinds[id].duplicate(true)

static func _table(f: String) -> Dictionary: return Data.table(f) if FileAccess.file_exists("res://data/%s.json" % f) else {}
static func known(id: String) -> bool: return Data.table("minds").has(id)
static func is_boss(id: String) -> bool: return Data.table("minds").get(id, {}).get("boss", false)

# ---------------------------------------------------------------- coming and going

static func spawn(id: String, at: Vector3, level := 0, rank := "") -> Unit:
	if not known(id):
		push_warning("no mob '%s' in data/minds.json" % id)
		return null
	if is_boss(id): return Camps.stand_boss(id, at, level)
	if rank == "" and id.begins_with("rare_"): rank = "rare"
	var m := Mob.new(id, at, level if level > 0 else int(kind(id).get("level", 1)), rank)
	add(m)
	return m

static func add(m: Mob) -> void:
	list.append(m)
	m.dress()

## He has fallen and stands again somewhere: whoever was after him goes home and mends, a boss too, and even in the middle of its entrance.
static func let_go() -> void:
	for u in list.duplicate():
		var m := u as Mob
		if m == null or m.dead or m.passive or not m in list: continue
		if m is Boss:
			if (m as Boss).began: (m as Boss).gives_up()
		elif m.in_fight or m.st == "warn": Minds.go_home(m)

static func clear() -> void:
	for u in list: if u is Mob: u.free_all()
	list.clear()
	_later.clear()
	Lies.clear()
	Camps.clear()

static func remove(m: Mob) -> void:
	m.free_all()
	list.erase(m)
	if Combat.target == m: Combat.aim_at(null)

static func boss(id: String) -> Unit:
	for u in list: if u.id == id and u is Boss: return u
	return null

## Something is done a while from now, by the game's own clock.
static func later(secs: float, what: Callable) -> void: _later.append([clock + secs, what])

# ---------------------------------------------------------------- one frame

## Rays to him and feelers over the ground are what costs most: only so many in a frame; whoever has waited half a second is not refused.
const ASKS := 6
static var asks := 0
static func may_ask(waited: float) -> bool: return asks < ASKS or waited > 0.5
static var drawn := 0               ## figures that have moved in this frame
static var crowd := 1.0             ## 1 to 3: how many stand within 30 m, in dozens; in a crowd each thinks and is drawn anew a little less often
static var _near := 0

static var weighs := false          ## a test asks what each part of a frame costs
static var parts := {}              ## microseconds, all frames together: camps spread think goes shows lies
static func weigh(k: String, t0: int) -> int:
	var t1 := Time.get_ticks_usec()
	parts[k] = int(parts.get(k, 0)) + t1 - t0
	return t1

static func tick(dt: float) -> void:
	if it == null or dt <= 0.0: return
	var t0 := Time.get_ticks_usec()
	clock += dt
	beat += 1
	asks = 0
	drawn = 0
	crowd = clampf(_near / 12.0, 1.0, 3.0)
	_near = 0
	for i in range(_later.size() - 1, -1, -1):
		if _later[i][0] <= clock:
			var f: Callable = _later[i][1]
			_later.remove_at(i)
			if f.is_valid(): f.call()
	_hub_t -= dt
	if _hub_t <= 0.0:
		_hub_t = 0.4
		_hub = Zones.hub_at(him().at.x, him().at.z).get("id", "")
	his_pace = ((him().at - _was_at) / dt).limit_length(12.0)
	_was_at = him().at
	var t1 := Time.get_ticks_usec() if weighs else 0
	Camps.tick(dt)
	if weighs: t1 = weigh("camps", t1)
	_spread()
	if weighs: weigh("spread", t1)
	for i in range(list.size() - 1, -1, -1):
		if i >= list.size(): continue
		var m := list[i] as Mob
		if m == null: continue
		# what is at peace and far off thinks and moves every few frames
		m._wait_dt += dt
		if m.d < 30.0 and not m.dead: _near += 1
		if m.fig and m.move == null and (m.st == "calm" or m.st == "wait") and m.d > 25.0:
			if (beat + m._n) % (3 if m.d < 60.0 else 10 if m.d < 90.0 else 20):
				if m.d < 90.0: m.glides(dt)
				continue
			if m.d > 90.0:
				m.stands_far()
				m._wait_dt = 0.0
				continue
		m.tick(m._wait_dt)
		m._wait_dt = 0.0
		if m.gone >= 1.0: remove(m)
	if weighs: t1 = Time.get_ticks_usec()
	Lies.tick(dt)
	if weighs: t1 = weigh("lies", t1)
	Dawnling.tick(dt)
	if weighs: weigh("dawnling", t1)
	took = (Time.get_ticks_usec() - t0) / 1000.0

## Nobody stands in anybody: each is moved out of those near it, a sixth of them each frame.
static func _spread() -> void:
	var n := list.size()
	var h := him()
	for i in range(beat % 6, n, 6):
		var a := list[i] as Mob
		if a == null or a.dead: continue
		if a.d > 60.0:
			a.apart = Vector2.ZERO      # or it would slide on for ever with the last push it had when he went away
			continue
		var p := Vector2.ZERO
		for j in n:
			if j == i: continue
			var b := list[j] as Mob
			if b == null or b.dead or b.out or b.d > 64.0: continue
			var u := Vector2(a.at.x - b.at.x, a.at.z - b.at.z)
			var need := (a.r + b.r) * 0.95 + 0.25
			var l := u.length()
			if l < need: p += (u / l if l > 0.02 else Vector2.from_angle(a._n * 2.4)) * (need - l) * 3.2 * clampf(b.r / a.r, 0.3, 1.5)
		var u2 := Vector2(a.at.x - h.at.x, a.at.z - h.at.z)      # and not in him either
		var need2 := a.r + h.r + 0.15
		if u2.length() < need2 and not a.rank == "boss" and a.move == null and not a.has_meta("tomb"): p += (u2.normalized() if u2.length() > 0.02 else Vector2.RIGHT) * (need2 - u2.length()) * 4.0
		a.apart = p.limit_length(3.0)

# ---------------------------------------------------------------- what is told

static func _on_hit(src: Unit, dst: Unit, amount: float, how: Dictionary) -> void:
	if dst is Mob: (dst as Mob).struck(src, amount, how)

static func _on_felled(unit: Unit, by: Unit) -> void:
	if unit is Mob: (unit as Mob).fall(by)

static func _on_broken(unit: Unit, _id: String, _why: String) -> void:
	if unit is Mob and unit.move and unit.move.is_cast: unit.stop_move(true)

## One has fallen: his coins at once; weapons, armour, trinkets and bags spring out of it (Drops, Neil), the rest lies on it until he takes it.
static func fallen(m: Mob, by: Unit) -> void:
	if not m.spot_.is_empty(): Camps.fell(m)
	if m.owner_ or by and by.foe: return
	var dice := RandomNumberGenerator.new()
	dice.randomize()
	var got := Loot.roll(m.id, m.level, m.rank, dice)
	if int(got.get("coins", 0)) > 0: Sheet.gain_coins(int(got.coins))
	var all: Array = got.get("items", [])
	m.gift = {"items": all.filter(func(q: Dictionary) -> bool: return not Drops.belongs(q.item if q.has("item") else q))}
	Drops.lay(m.at, all, m.rank == "boss", m.r, m.tall, clampf((m.fig.long("death") if m.fig and m.fig.has("death") else 0.8) * 0.6, 0.45, 2.2))
	if m.has_gift(): m.glow(true)      # at once: that is how he sees that there is something on it (Robin: "It should be able to loot instantly")

## The nearest body with something on it, `reach` metres from its edge.
static func corpse(at: Vector3, reach := 4.0) -> Unit:
	var best: Unit = null
	var least := reach
	for u in list:
		if u is Mob and u.dead and u.has_gift() and u.gone <= 0.0 and absf(u.at.y - at.y) < 6.0:
			var far_ := Vector2(u.at.x - at.x, u.at.z - at.z).length() - u.r
			if far_ < least:
				least = far_
				best = u
	return best

## Everything on it into his bag; what does not fit stays. true: it is empty now.
static func take(unit: Unit) -> bool:
	var m := unit as Mob
	if m == null or not m.has_gift(): return false
	var left := []
	for q: Dictionary in m.gift.items:
		var n := int(q.get("n", 1)) if q.has("item") else 1
		if not Sheet.give(q.item if q.has("item") else q, n): left.append(q)
	m.gift.items = left
	if left.is_empty():
		m.glow(false)
		m.t = maxf(m.t, float(m.K.get("lies", Mob.LIES)) - 2.0)
	else: Bus.it.refused.emit("Your bags are full")
	return left.is_empty()

## What is seen of it counts, limb by limb, not the ground behind it: that lies metres further off as long as it stands or falls, and he could take nothing for a second and more after its death.
static func lies_under(from: Vector3, dir: Vector3) -> Mob:
	var best: Mob = null
	var least := 90.0
	for u in list:
		var m := u as Mob
		if m == null or not m.dead or m.gone > 0.0 or not m.has_gift() or m.fig == null: continue
		var c := m.at + Vector3(0, m.air + m.tall * 0.5, 0)
		var k := (c - from).dot(dir)
		if k < -m.tall or k > least + 4.0 or (from + dir * k).distance_to(c) > m.tall * 1.5 + m.r + 1.5: continue
		var thick := maxf(0.25, m.r * 0.6) + m.fall_v * 0.05      # what comes down is where he pointed a moment ago
		for q: Array in m.fig.limbs_now():
			var p := Geometry3D.get_closest_points_between_segments(from, from + dir * 90.0, q[0], q[1])
			var away := from.distance_to(p[0])
			if away >= least or p[0].distance_to(p[1]) > thick + 0.012 * away: continue
			if World.clear(from, p[0]) < 0.95 and World.clear(from, c) < 0.95: break      # behind a wall
			least = away
			best = m
	return best

static func wake(unit: Unit, by: Unit = null) -> void:
	if unit is Mob: Minds.roused(unit, by if by else him())

## Whether he may be struck at all: not in a hub, not while he lies fallen.
static func fair() -> bool: return not peace and not in_hub() and not him().dead
static func in_hub() -> bool: return _hub != "" and not lawless
## How much further the eye of one carries, by the levels: far lower ones hardly mind him.
static func dares(m: Mob) -> float: return clampf(1.0 + (m.level - hero_level()) * 0.07, 0.3, 1.4) * noticed()
## What makes him small or quiet has him noticed from so much less far: the Tiny Tea ("seen": 0.5 on an aura of his).
static func noticed() -> float: return him().times("seen")
static func hero_level() -> int: return maxi(him().level, Sheet.level)
## How many are about a special now.
static func busy() -> int:
	var n := 0
	for u in list: if u is Mob and not u.dead and u.move and u.move.o.get("told", 0.0) > 0.0: n += 1
	return n

## Somebody says something: a boss as he comes, changes and falls.
static func says(u: Unit, words: String) -> void: Ui.say("%s: %s" % [u.name.get_slice(",", 0), words])

# ---------------------------------------------------------------- heard

const BLOWS := {"physical": "brute_slam", "fire": "m_meteor_hit", "frost": "m_frost_ring", "thunder": "m_stormcaller_hit", "arcane": "m_discharge", "shadow": "shadow_hit", "nature": "nature_hit", "light": "holy_hit", "holy": "holy_hit", "water": "wave"}
const CASTS := {"physical": "tell", "fire": "m_fireball_cast", "frost": "m_frostbolt_cast", "thunder": "m_thunderbolt_cast", "arcane": "m_chain_lightning_cast", "shadow": "shadow_cast", "nature": "nature_cast", "light": "spell_grow", "holy": "spell_grow", "water": "spell_grow"}
## A sound of theirs by its own name (`<mob>_<special>`, `_tell _cast _land`); as long as Melvin, SD has not made it, one of its school that is there.
static func heard(n: String, at: Vector3, loud := 1.0, pitch := 1.0, school := "physical") -> void:
	if Snd.has(n) or not Snd.here(): return Snd.at(n, at, loud, pitch)
	if n.ends_with("_tell") or n.ends_with("_cast"): Snd.at(CASTS.get(school, "tell"), at, loud * 0.8, pitch * 0.8)
	else: Snd.at(BLOWS.get(school, "brute_slam"), at, loud * 0.9, pitch * 0.85)
