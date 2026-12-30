class_name DawnScene
extends RefCounted
## The top of the Dawn Stair (Robin's additions, 6): three small crystals that want fire, frost and thunder, the great one that lights by itself, and what falls out of it. Owner: Dale.
## For whoever has the quest "gs_dawn" the small ones can be struck; each takes only a spell of its own school. When all three shine and nothing has happened for a while, the great one opens (Fx "dawn_light", Stan; Voices, Melvin, SD).
## **He never loses the dragon and never gets two:** until it falls nothing has been given: if he goes off, falls down, dies, or leaves the game, the crystal closes and does it all again when he stands there. In the one moment it falls he has the spell
## (Sheet.gain_skill) and the quest has its last step, both or neither. Its name comes after that and can wait: at Emrys' he may change it whenever he likes.
## While it lasts nobody minds the hero (Mobs.peace).

const QUEST := "gs_dawn"
const GREAT := "ruins/goldsands/dawn_great"
const SMALL := {"fire": "ruins/goldsands/dawn_fire", "frost": "ruins/goldsands/dawn_frost", "thunder": "ruins/goldsands/dawn_thunder"}
const NAMED := {"fire": "Crystal like a Flame", "frost": "Crystal like a Flower of Ice", "thunder": "Crystal like a Bolt"}
const WANTS := {"fire": "It stays dark. It wants fire", "frost": "It stays dark. It wants frost", "thunder": "It stays dark. It wants thunder"}
const TICKLES := "The staff only tickles it. It wants a real spell"
const SHELL := "ruins/goldsands/dawn_shell"
const HEART := 3.4               ## so high is the great one's heart
const SEEN := 200.0              ## from so near my own crystals stand there, dark or lit
const HEARD := 95.0              ## from so near its song is there; it goes 30 m farther off
const TOP := 34.0                ## so far from the great one he is still up there with it,
const DEEP := 8.0                ## and no deeper than this under it
const QUIET := 4.5               ## seconds in which nothing happens before it begins; meanwhile the great one glows faintly, so that she sees that something has begun
const WARMS := 3.2               ## so many seconds until that glow is whole
const GOLD := Color("ffc56e")
const CALLS := [1.9, 3.3]        ## so long after that it calls whoever has his back to it: a ring of light goes out from it over the floor and under his feet, and its sound comes from behind him; with the second ring the first word of somebody small
const RING := 1.6                ## seconds that a ring goes,
const WIDE := 15.0               ## and so far
# the scene, in seconds: Stan's effect calls at these times itself; should it not, they come from here, a little later
const OPENS := 4.0
const FALLS := 26.7
const NAME := 41.0               ## it is there and looks at him
const OVER := 46.0

static var phase := ""           ## "", "opens", "born" (it has fallen, the light is still there)
static var _t := 0.0
static var _still := 0.0         ## so long nothing has happened
static var _since := 0.0
static var _look := 0.0
static var _root: Node3D
static var _at := {}             ## fire frost thunder great: its foot
static var _as := []             ## how the four stand now
static var _shell: Node3D        ## what it lay in
static var _hits := {}           ## school: what can be struck
static var _fx: Fx.Handle
static var _calm := false        ## as Mobs.peace was
static var _sings := false
static var _opened := false
static var _asked := false
static var _hears := false
static var _glow: Node3D         ## the great one's faint glow, from the third small one until the scene has its own light
static var _warm := 0.0
static var _lamp := 0
static var _called := 0
static var _rings := []          ## [{"node", "t"}]

static func start(root: Node3D) -> void:
	_root = root
	phase = ""
	_t = 0.0
	_still = 0.0
	_look = 0.0
	_at = {}
	_as = []
	_shell = null
	_hits = {}
	_fx = null
	_sings = false
	_opened = false
	_asked = false
	_glow = null
	_warm = 0.0
	_lamp = 0
	_called = 0
	_rings = []
	if not Ui.it.boards.has("pet_name"): Ui.add("pet_name", load("res://src/folk/pet_name.gd"))
	if _hears: return
	_hears = true
	Bus.it.made.connect(_leaves)
	Bus.it.hit.connect(_struck)

static func has_it() -> bool: return Sheet.known.has("m_dragon")
static func wanted() -> bool: return not Quests.entry(QUEST).is_empty() and not has_it()
## Is this small one lit?
static func shines(school: String) -> bool:
	if has_it(): return true
	var q := Quests.entry(QUEST)
	if q.is_empty(): return false
	var T: Array = Quests.row(QUEST).tasks
	for i in T.size(): if T[i].get("what", "") == school: return int(q.counts[i]) > 0
	return false
static func heart() -> Vector3: return _at.great + Vector3(0, HEART, 0)

## Is he up there with it?
static func up(at: Vector3) -> bool:
	var g: Vector3 = _at.great
	return Vector2(at.x - g.x, at.z - g.z).length() < TOP and at.y > g.y - DEEP

static func tick(dt: float, at: Vector3) -> void:
	if phase: _goes(dt, at)
	_warms(dt)
	_rounds(dt)
	_since += dt
	_look -= dt
	if _look > 0.0: return
	_look = 0.2
	var past := _since
	_since = 0.0
	if _at.is_empty(): _seeks()
	var g: Vector3 = _at.great
	var off := Vector2(at.x - g.x, at.z - g.z).length()
	_stands(off < SEEN + (30.0 if _as and _as[0] else 0.0))
	_songs(off)
	_strikes(off < 60.0 and at.y > g.y - DEEP and wanted() and phase == "")
	if phase or off > TOP or not wanted() or not SMALL.keys().all(shines):
		_still = 0.0
		_called = 0
		return
	var h := Combat.hero
	_still = _still + past if up(at) and not h.in_fight and not h.dead and h.cast.is_empty() and Ui.panel == "" else 0.0
	if _still <= 0.0: _called = 0
	while _called < CALLS.size() and _still >= CALLS[_called]: _calls()
	if _still >= QUIET: _begins()

## Where Chuck has set them; places of my own on Ross's round as long as he has not.
const ELSE := {"great": Vector3(834.5, 98, -384), "fire": Vector3(828, 98, -376.5), "frost": Vector3(828, 98, -391.5), "thunder": Vector3(821.2, 98, -387.2)}
static func _seeks() -> void:
	for s: String in ELSE:
		_at[s] = Places.where(GREAT if s == "great" else SMALL[s])
		if _at[s] == Vector3.INF: _at[s] = Vector3(ELSE[s].x, World.height(ELSE[s].x, ELSE[s].z), ELSE[s].z)

## Each of the four as it is now: the small ones dead or lit, the great one closed, or open for ever once the dragon has come. Whoever has lit nothing sees the dead ones that always stand there.
static func _stands(near: bool) -> void:
	var now := [near, phase != ""] + (SMALL.keys() + ["great"]).map(func(s: String) -> bool: return has_it() if s == "great" else shines(s))
	if now == _as: return
	_as = now
	for s: String in SMALL:
		if near and shines(s): Places.wake(SMALL[s])
		else: Places.doze(SMALL[s])
	if phase: return      # the scene has it
	if near and has_it(): _moves("opened")
	else: Places.doze(GREAT)
	if not near and is_instance_valid(_shell): _shell.queue_free()

static func _moves(clip: String, then := "", lit_ := true) -> void:
	var n := Places.wake(GREAT, lit_)
	if n == null: return
	for p: AnimationPlayer in n.find_children("*", "AnimationPlayer", true, false):
		if not p.has_animation(clip) or p.current_animation == clip: continue
		p.play(clip, 0.3)
		if then: p.queue(then)

## All three shine and it has not begun: it glows, first hardly, and then as a lamp behind a curtain. Stan's light takes over from it.
static func _warms(dt: float) -> void:
	if _at.is_empty(): return
	var on: bool = (phase == "" or phase == "opens" and _t < 1.5) and not _as.is_empty() and _as[0] and wanted() and SMALL.keys().all(shines)
	if not on and _warm <= 0.0: return
	_warm = move_toward(_warm, 1.0 if on else 0.0, dt / WARMS)
	if _warm <= 0.0:
		if is_instance_valid(_glow): _glow.queue_free()
		Lamps.drop(_lamp)
		_glow = null
		_lamp = 0
		return
	if not is_instance_valid(_glow):
		_glow = Node3D.new()
		_root.add_child(_glow)
		_glow.global_position = heart()
		_glow.add_child(Glow.orb(GOLD, 3.0, 2.6))
		var m := Glow.motes(GOLD, 1.9, 3.4, 16)
		m.position.y = -1.6
		_glow.add_child(m)
		_lamp = Lamps.add(heart(), {"kind": "lamp", "reach": 17.0, "strength": 0.0, "always": true, "color": GOLD})
	var k := smoothstep(0.0, 1.0, _warm)
	Glow.much(_glow.get_child(0), 0.55 * k)
	Glow.much(_glow.get_child(1), 0.8 * k * (smoothstep(4.0, 8.0, View.cam.global_position.distance_to(heart())) if View.cam else 1.0))      # not before the lens
	if Lamps.all.has(_lamp): Lamps.all[_lamp].much = 1.1 * k

static func _calls() -> void:
	_called += 1
	var g: Vector3 = _at.great
	var r := Glow.ring(GOLD, 0.1)
	_root.add_child(r)
	r.global_position = Vector3(g.x, World.floor_at(g.x - 7.0, g.z, g.y + 1.0) + 0.07, g.z)
	_rings.append({"node": r, "t": 0.0})
	if Snd.has("dawn_calls"): Snd.at("dawn_calls", heart())      # asked of Melvin, SD; until then the frost's bell, deep
	else: Snd.at("dawn_lit_frost", heart(), 0.55, 0.62)
	if _called == CALLS.size(): Snd.at("dawnling_call", heart(), 0.7, 1.335)

static func _rounds(dt: float) -> void:
	for q: Dictionary in _rings.duplicate():
		q.t += dt
		var u: float = q.t / RING
		if u >= 1.0 or not is_instance_valid(q.node):
			if is_instance_valid(q.node): q.node.queue_free()
			_rings.erase(q)
			continue
		var w := lerpf(3.0, WIDE, 1.0 - pow(1.0 - u, 1.7)) / 0.86
		q.node.scale = Vector3(w, 1.0, w)
		Glow.much(q.node, 0.9 * smoothstep(0.0, 0.12, u) * (1.0 - smoothstep(0.5, 1.0, u)))

static func _songs(off: float) -> void:
	var may := wanted() and phase == "" and off < HEARD + (30.0 if _sings else 0.0)
	if may == _sings: return
	_sings = may
	if not may:
		if phase == "": Voices.end()
		return
	Voices.begin(["dawn_stair", "dawn_fire", "dawn_frost", "dawn_thunder"])
	for s: String in SMALL: if shines(s): Voices.more("dawn_" + s)

# ---------------------------------------------------------------- the small ones

static func _strikes(may: bool) -> void:
	for s: String in SMALL:
		var here := may and not shines(s)
		if here and not _hits.has(s):
			_hits[s] = Small.new(s, _at[s])
			Combat.others.append(_hits[s])
		elif not here and _hits.has(s):
			_hits[s].gone()
			_hits.erase(s)

## A crystal is nobody to fight with: unless somebody else is at him the fight is over with the next breath. Also what strikes one that has just been lit, a second leap of the thunder.
static func _struck(_src: Unit, dst: Unit, _n: float, _how: Dictionary) -> void:
	if dst is Small: Combat._fight = maxf(Combat._fight, Combat.AWAY)

## It has what it wanted.
static func lit(s: String) -> void:
	if not wanted() or shines(s) or phase: return
	var foot: Vector3 = _at[s]
	Quests.did("light", s)
	Fx.play("dawn_answer", {"at": foot, "school": s, "to": heart()})
	Snd.at("dawn_lit_" + s, foot + Vector3(0, 1.3, 0))
	Voices.more("dawn_" + s)
	_look = 0.0
	_still = 0.0

class Small extends Unit:
	var school := ""
	var _said := -99.0
	var _tickled := false
	func _init(s: String, foot: Vector3) -> void:
		school = s
		id = "dawn_crystal"
		name = NAMED[s]
		level = Sheet.level
		race = "construct"
		r = 0.9
		tall = 2.4
		hp_max = roundf(Rules.curve("mob_hp", level) * 4.0)
		hp = hp_max
		at = foot
		Bus.it.hit.connect(_hit)
	## Nothing can break it.
	func lives_on() -> bool:
		hp = hp_max
		return true
	func tick(_dt: float) -> void:
		hp = hp_max
		in_fight = false
	func _hit(_src: Unit, dst: Unit, _n: float, how: Dictionary) -> void:
		if dst != self or how.get("miss", false): return
		if str(how.get("school", "")) == school: DawnScene.lit.call_deferred(school)
		elif how.get("id", "") in ["swing", "m_wand"]:      # her staff's own bolts, one after the other: it says so once
			if not _tickled: Ui.say(TICKLES)
			_tickled = true
		elif Combat.clock - _said > 5.0 or Combat.clock < _said:
			_said = Combat.clock
			Ui.say(WANTS[school])
	func gone() -> void:
		Combat.bare(self)
		Combat.others.erase(self)
		if Combat.target == self: Combat.aim_at(null)
		if Bus.it.hit.is_connected(_hit): Bus.it.hit.disconnect(_hit)

# ---------------------------------------------------------------- the great one

static func _begins() -> void:
	phase = "opens"
	_t = 0.0
	_still = 0.0
	_opened = false
	_asked = false
	_calm = Mobs.peace
	Mobs.peace = true
	Models.ahead(SHELL)
	_moves("closed", "", false)
	Voices.once("dawn_opens")
	_sings = false
	var from := SMALL.keys().map(func(s: String) -> Vector3: return _at[s] + Vector3(0, 1.3, 0))
	_fx = Fx.play("dawn_light", {"at": _at.great, "from": from, "opens": _opens, "falls": _falls, "left": _breaks, "small": _where})

static func _where() -> Vector3: return Dawnling.it.at if Dawnling.it else heart()

static func _goes(dt: float, at: Vector3) -> void:
	_t += dt
	if phase == "opens":
		if not wanted() or Combat.hero.dead or not up(at): return _breaks()
		if _t > OPENS + 0.4: _opens()
		if _t > FALLS + 0.5: _falls()
		return
	if _t > NAME and not _asked and Ui.panel == "" and not Combat.hero.in_fight and not Combat.hero.dead:
		_asked = true
		Ui.open("pet_name")
	elif _t > OVER: _ends()

static func _opens() -> void:
	if phase != "opens" or _opened: return
	_opened = true
	_moves("open", "opened")

## The one moment in which it becomes his.
static func _falls() -> void:
	if phase != "opens": return
	phase = "born"
	_opens()
	if Sheet.gain_skill("m_dragon") == "": Dawnling.hatches(heart())
	Quests.did("dawn")
	if Models.has(SHELL):
		_shell = Models.make(SHELL, "built")
		_root.add_child(_shell)
		var w: Vector3 = _at.great + Vector3(-3.2, 1.0, 2.6)      # on his side of it, not where he stands ("great" in Chuck's place)
		_shell.global_position = Vector3(w.x, World.floor_at(w.x, w.z, w.y), w.z)

## He went, or fell, or gave the quest back: it closes, and all of it can be done again. The small ones go on shining.
static func _breaks() -> void:
	if phase != "opens": return
	_leaves()
	Ui.say("The crystal closes again. It can wait")

## Another game is read in, or it is broken off: nothing of the scene goes on.
static func _leaves() -> void:
	if phase == "": return
	if _fx: _fx.stop()
	Voices.end(1.5)
	if is_instance_valid(_shell): _shell.queue_free()
	_ends()

static func _ends() -> void:
	phase = ""
	_fx = null
	_look = 0.0
	Mobs.peace = _calm

## Whoever shows it to him by hand (tests, Try.bat): all three are lit and he stands before it.
static func ready() -> void:
	Quests.log.clear()
	Quests.take(QUEST)
	for s: String in SMALL: Quests.did("light", s)
