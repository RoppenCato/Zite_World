class_name Dawnling
extends Unit
## The magician's little dragon (Robin: "a small dragon that follows her and attacks enemies"). Its mind and its way in the air. Owner: Curt. It ticks with the mobs (Mobs.tick).
##   Dawnling.calls()            the spell: it comes, or goes off to play. Heard through Bus.used("m_dragon")
##   Dawnling.hatches(place)     out of the crystal at the end of its quest: it is his from now on (Sheet.known must have m_dragon)
##   Dawnling.christen("Pip")    the name the player gives it; Dawnling.says_name() gives it, or "Dawnling"
##   Dawnling.it                 it, or null; Dawnling.it.does says what it is about
## **What it never does** (Roland, GD): stand between the eye and him or whom he fights, push him, wake a mob, be struck. It is in no list of the fight: nobody can strike what is not there.
## **In the fight** it goes for his target from the side, and only for one who is in the fight already. Numbers: Rules.dragon(school) (Norm). School: what he last cast.
## **In peace** six habits: a loop beside him on the road, a look at what he looks at, a butterfly, his shoulder when he stands long, sleep when he sits, a somersault at a new level. A boss frightens it for a moment.
## Effects: dawnling_breath_<school> {from, to, t}, dawnling_come {at}. Sounds: dawnling_call _breath_<school> _happy _hatch _sleep _wing (Melvin, SD: in the key of the music, so it speaks seldom).
## Model: models/pets/dawnling.glb (Percy, AD); without it a young wyvern, small. Its head and its eyes are turned after the movement, to what it looks at: that is what makes it alive.

# ---- numbers to turn
const SIDE := 1.45                 ## so far beside him it flies,
const HIGH := 1.85                 ## so high over his feet,
const AHEAD := 0.45                ## and so far before him, that he sees its face
const RIDES := Vector3(2.2, 2.7, 2.6)      ## on a mount: aside, up, ahead
const LINE := 0.8                  ## so far it keeps from the line between the eye and him
const NEAR := 9.0                  ## from so near it breathes
const LOST := 30.0                 ## farther from him than this it is beside him at once: a waystone, a load
const AFRAID := 2.8                ## seconds it hides from a boss
const LOOP := 1.15                 ## seconds a loop takes
const LOOPS := [11.0, 24.0]        ## seconds on the road from one loop to the next
const CHASES := [16.0, 38.0]       ## seconds he stands about from one butterfly to the next
const CHASE := 7.5                 ## so long it goes after one
const PERCHES := 13.0              ## he stands so long: it comes to his shoulder
const BIG := 1.3                   ## times Percy's size as it flies: nine metres off he must find it at a glance;
const SMALL := 1.1                 ## and so large on his shoulder
const LONG := 0.35                 ## the same for the stand-in
const SPEAKS := [45.0, 100.0]      ## seconds from one word to the next, in peace
const HATCHES := 4.03
const TUMBLES := 1.13
const HUES := {"fire": "ff9a4a", "frost": "8fdcff", "thunder": "c9a2ff"}      ## its sparks

static var it: Dawnling
static var out := false            ## it is with him (kept in the save)
static var named := ""
static var school := "fire"        ## of what he last cast
static var _root: Node3D
static var _hears := false

var does := "beside"               ## beside loops chases shoulder sleeps mourns fights hides hatches leaves somersault
var v := Vector3.ZERO
var fig: MobFig
var side := -1.0                   ## at his left or his right, as one sees him
var own := false                   ## Percy's own model is there
var _t := 0.0                      ## in what it does now
var _clock := 0.0
var _still := 0.0
var _runs := 0.0
var _walled := 0.0                 ## seconds in which its place was not free
var _next_loop := 12.0
var _next_chase := 20.0
var _breathes := 0.8
var _scared := 0.0
var _met: Unit                     ## the boss it has been afraid of already
var _back := 6.0                   ## until it looks back at him from before his mount
var _fades := 1.0
var _pitch := 0.0
var _roll := 0.0
var _tip := 0.0                    ## round its own middle in a loop or a somersault
var _way := 0.0
var _voice := 30.0
var _look := Vector3.ZERO          ## where to its head is turned now, and
var _sees := Vector3.ZERO          ## what it looks at
var _fly: Butterfly
var _away: Array[Butterfly] = []
var _from := Vector3.ZERO
var _clip := ""
var _size := BIG
var _motes: MeshInstance3D
var _hue := ""
var _fire: Fx.Handle               ## the flames along its back

# ---------------------------------------------------------------- from outside

static func start(main: Node3D) -> void:
	_root = main
	it = null
	out = false
	named = ""
	school = "fire"
	Save.keep("dawnling", func() -> Dictionary: return {"out": out, "named": named, "school": school}, _take)
	if _hears: return
	_hears = true
	var b := Bus.it
	b.used.connect(_used)
	b.level_up.connect(func(_l: int) -> void: if it: it._begins("somersault"))
	b.boss_began.connect(func(u: Unit) -> void: if it: it._frightened(u))

static func _used(id: String) -> void:
	if id == "m_dragon": return calls()
	var s := str(Rules.ability(id).get("school", ""))
	if s in ["fire", "frost", "thunder"]: school = s

static func _take(d: Dictionary) -> void:
	out = bool(d.get("out", false))
	named = str(d.get("named", ""))
	school = str(d.get("school", "fire"))
	if it: it._ends()

## Sunfire (Robin, 2026-12-31: "Turns it into a flaming version of itself"): its breath is always fire, and whom it is at burns for as long as it is.
static func flames() -> bool: return not Extras.on("sunfire").is_empty()
static func breathes() -> String: return "fire" if flames() else school
static func known() -> bool: return int(Sheet.known.get("m_dragon", 0)) > 0
static func says_name() -> String: return named if named else "Dawnling"
static func christen(n: String) -> void:
	named = n.strip_edges().left(16)
	if it: it.name = says_name()
	Combat.lift(Combat.hero, "m_dragon")      # it comes back with the new name

static func calls() -> void:
	out = not out
	if out: Models.ahead("pets/dawnling")
	elif it: it._begins("leaves")

static func hatches(place: Vector3) -> void:
	out = true
	if it: it._ends()
	it = Dawnling.new()
	it.at = place
	it._fades = 0.0      # it falls out of the light as it is
	it._begins("hatches")
	it._sound("dawnling_hatch")

## Once a frame, after the hero has moved.
static func tick(dt: float) -> void:
	if dt <= 0.0 or Combat.hero == null or Hero.it == null: return
	if it and (not known() or it.does == "leaves" and it._t > 1.3):
		it._ends()
		Combat.lift(Combat.hero, "m_dragon")
	if it == null:
		if not out or not known() or Combat.hero.dead or not Models.ready("pets/dawnling"): return
		it = Dawnling.new()
		it._comes()
	elif it.does == "leaves" and out: it._begins("beside")      # called again before it was gone
	if out != Combat.hero.has("m_dragon"):      # its picture among his: it is with him
		if out: Combat.lay(Combat.hero, {"id": "m_dragon", "name": says_name(), "text": "%s is with you." % says_name(), "school": "holy"})
		else: Combat.lift(Combat.hero, "m_dragon")
	it._step(dt)

# ---------------------------------------------------------------- it comes and goes

func _init() -> void:
	id = "dawnling"
	name = says_name()
	foe = false
	r = 0.2
	tall = 0.5
	own = Models.has("pets/dawnling")
	var K := Mobs.kind("young_wyvern").duplicate()
	K.id = "dawnling"
	if own: K.merge({"model": "dawnling", "folder": "pets/", "when": {}, "of": {}}, true)
	fig = MobFig.make(K, "")
	node = Node3D.new()
	node.name = "Dawnling"
	_root.add_child(node)
	node.add_child(fig)
	_next_loop = randf_range(LOOPS[0], LOOPS[1])
	_next_chase = randf_range(CHASES[0], CHASES[1])

func chest() -> Vector3: return at + Vector3(0, tall * 0.5, 0)
func spot(what: String) -> Vector3:
	var p: Variant = fig.spot(what) if fig else null
	return p if p is Vector3 else chest() + Vector3(sin(yaw), 0, cos(yaw)) * 0.3

func _comes() -> void:
	at = _free(_beside(_him(), 0.0) + Vector3(0, 1.6, 0))
	v = Vector3(0, -2.0, 0)
	yaw = _him().yaw
	_way = yaw
	_glows()
	_sound("dawnling_call")

func _glows() -> void:
	_fades = 1.0
	Fx.play("dawnling_come", {"at": at, "school": breathes(), "level": Sheet.level})

func _ends() -> void:
	for b in _away: b.queue_free()
	_away.clear()
	if _fly: _fly.queue_free()
	_fly = null
	if _fire: _fire.stop()
	_fire = null
	if is_instance_valid(node): node.queue_free()
	node = null
	fig = null
	if it == self: it = null

func _begins(what: String) -> void:
	if does == what or does == "leaves" and what != "beside": return
	if _fly:
		_fly.leaves = 0.01
		_away.append(_fly)
		_fly = null
	does = what
	_t = 0.0
	_tip = 0.0
	_from = at
	match what:
		"somersault": _sound("dawnling_happy")
		"loops": _sound("dawnling_wing", 0.6)
		"sleeps": _sound("dawnling_sleep", 0.5)
		"chases":
			_fly = Butterfly.new()
			_root.add_child(_fly)
			_fly.home = _him().at + _right() * side * 2.6 + _ahead() * 1.6
			_fly.position = _fly.home + Vector3(0, 0.9, 0)

func _frightened(u: Unit) -> void:
	if u == null or u == _met: return
	_met = u
	_scared = AFRAID
	_begins("hides")

func _sound(n: String, loud := 0.8, pitch := 1.0) -> void: if Snd.has(n): Snd.at(n, at, loud, pitch)

# ---------------------------------------------------------------- one frame

static func _him() -> Unit: return Combat.hero
static func _eye() -> Vector3: return View.cam.global_position if View.cam and View.cam.is_inside_tree() else _him().at + Vector3(0, 3, 0)
static func _view() -> float: return Main.it.view.yaw if Main.it and Main.it.view else _him().yaw
static func _right() -> Vector3: return Vector3(-cos(_view()), 0, sin(_view()))
static func _ahead() -> Vector3: return Vector3(sin(_view()), 0, cos(_view()))

func _step(dt: float) -> void:
	var h := _him()
	var H := Hero.it
	var hv := Vector3(H.v.x, 0, H.v.z)
	var run := hv.length()
	_clock += dt
	_t += dt
	var calm := not h.in_fight and not h.dead and not H.swim
	_still = _still + dt if calm and run < 0.4 and H.ground and H.mount == null and not H.busy() and h.cast.is_empty() else 0.0
	_runs = _runs + dt if calm and run > 3.0 else 0.0
	if at.distance_to(h.at) > LOST and not does in ["hatches", "leaves"]:
		_begins("beside")
		at = _free(_beside(h, 0.0))
		v = Vector3.ZERO
		_glows()
	_chooses(dt, h, H)
	for b: Butterfly in _away.duplicate():
		b.flits(dt, h.at)
		if b.leaves > 3.0:
			_away.erase(b)
			b.queue_free()
	var goal := at
	var look := yaw
	var quick := 8.0 + run
	var k := 3.4
	var lands := false
	var to := _whom(h)
	match does:
		"fights":
			goal = _at_the_foe(h, to)
			look = _toward(to.at)
			_sees = to.chest()
			_breath(dt, to)
		"hides":
			var u := Vector3(_met.at.x - h.at.x, 0, _met.at.z - h.at.z).normalized()
			goal = h.at - u * 0.5 + _right() * side * 0.75 + Vector3(sin(_clock * 31.0) * 0.02, 1.15, 0)
			k = 6.0
			look = _toward(_met.at)
			_sees = _met.head()
		"loops":
			var f := hv / run if run > 1.0 else _ahead()
			var a := TAU * clampf(_t / LOOP, 0.0, 1.0)
			_tip = -a
			goal = _beside(h, run) + f * (sin(a) * 0.95 + 0.25) + Vector3(0, (1.0 - cos(a)) * 0.95, 0)
			k = 9.0
			quick += 6.0
			look = atan2(f.x, f.z)
		"chases":
			_fly.flits(dt, h.at)
			goal = _fly.position - (_fly.position - at).normalized() * 0.45 + Vector3(0, -0.12, 0)
			look = _toward(_fly.position)
			_sees = _fly.position
			k = 2.4
			quick = 4.6
		"shoulder":
			goal = _shoulder(H)
			look = h.yaw + side * 0.25 * sin(_clock * 0.5)
			_gaze(h, H, 0.0, hv, dt)
			lands = true
			k = 6.0
		"sleeps", "mourns":
			goal = h.at + Vector3(cos(h.yaw), 0, -sin(h.yaw)) * 0.95 + Vector3(sin(h.yaw), 0, cos(h.yaw)) * (0.75 if does == "sleeps" else 0.0)
			goal.y = World.floor_at(goal.x, goal.z, h.at.y + 0.6)
			look = _toward(h.at) if does == "mourns" else h.yaw + 0.9
			_sees = h.at
			lands = true
		"hatches":
			goal = _from
			look = _toward(h.at)
		"leaves":
			goal = at + Vector3(sin(_way), 1.1, cos(_way)) * 3.0
			look = _way
		_:
			goal = _beside(h, run)
			look = _gaze(h, H, run, hv, dt)
			if does == "somersault" and not own: _tip = -TAU * smoothstep(0.0, 1.0, _t / 0.8)
	var free := not lands and does != "hatches" and does != "leaves"
	if free: goal = _free(_clear_of(goal, h, to, 0.45 if does == "hides" else 1.0))
	_moves(dt, goal, hv if does in ["beside", "loops", "hides", "somersault"] else Vector3.ZERO, k, quick, free)
	var there := lands and at.distance_to(goal) < 0.3
	if does == "shoulder" and there and _t > 0.4: at = at.lerp(goal, minf(1.0, (_t - 0.4) * 0.6))      # from now on it goes with him
	if free: at = at.lerp(_clear_of(at, h, to, 0.3 if does == "hides" else 0.8), 1.0 - exp(-9.0 * dt))      # he has turned the eye: it gives way
	_shows(dt, look, there)

## What it is about now.
func _chooses(dt: float, h: Unit, H: Hero) -> void:
	if does == "leaves" or does == "hatches" and _t < HATCHES: return
	if does == "hatches": return _begins("beside")
	_scared = maxf(0.0, _scared - dt)
	if h.dead: return _begins("mourns")
	if does == "hides" and _scared > 0.0 and not _met.dead: return
	if _whom(h): return _begins("fights")
	if does == "somersault" and _t < TUMBLES: return
	if h.in_fight: return _begins("beside")
	if _met and _met.dead: _met = null
	if H.sits(): return _begins("sleeps")
	if does == "loops" and _t < LOOP: return
	if does == "chases" and _t < CHASE and _runs <= 0.0 and h.at.distance_to(_fly.position) < 9.0: return
	if does == "chases": _sound("dawnling_happy", 0.5)
	if _still > 2.0:
		_next_chase -= dt
		if _next_chase <= 0.0:
			_next_chase = randf_range(CHASES[0], CHASES[1])
			if _meadow(h.at): return _begins("chases")
	if _still > PERCHES: return _begins("shoulder")
	_begins("beside")
	if _runs > 5.0 and H.mount == null:
		_next_loop -= dt
		if _next_loop <= 0.0:
			_next_loop = randf_range(LOOPS[0], LOOPS[1])
			_begins("loops")

## Where a butterfly may be: on grass, by day, under the sky.
static func _meadow(p: Vector3) -> bool:
	var hour := fposmod(World.clock, 24.0)
	return hour > 6.5 and hour < 19.5 and World.ground(p.x, p.z) == "grass" and World.floor_at(p.x, p.z, p.y + 0.5) < World.height(p.x, p.z) + 0.3

# ---------------------------------------------------------------- its places

## Beside him, or ahead of him when he rides.
func _beside(h: Unit, run: float) -> Vector3:
	var H := Hero.it
	var w := Vector3(sin(_clock * 0.83) * 0.22, sin(_clock * 1.9) * 0.12, cos(_clock * 0.61) * 0.22)
	var f := Vector3(H.v.x, 0, H.v.z) / run if run > 2.0 else _ahead()
	if H.mount: return h.at + _right() * side * RIDES.x + Vector3(0, RIDES.y, 0) + f * (RIDES.z if run > 2.0 else 1.2) + w * 1.6
	return h.at + _right() * side * SIDE + Vector3(0, HIGH * maxf(1.0, H.grown), 0) + f * (AHEAD + 0.06 * run) + w

## At the side of whom he fights, a little towards him.
func _at_the_foe(h: Unit, to: Unit) -> Vector3:
	var u := Vector3(to.at.x - h.at.x, 0, to.at.z - h.at.z)
	u = u.normalized() if u.length() > 0.3 else _ahead()
	var a := Vector3(-u.z, 0, u.x)
	if a.dot(_right()) * side < 0.0: a = -a
	var high := clampf(to.tall * 0.55 + 0.7, 1.4, 4.5) + sin(_clock * 2.3) * 0.18
	return to.at + a * (to.r + 2.5) - u * (1.1 + 0.5 * sin(_clock * 0.9)) + Vector3(0, high, 0)

func _shoulder(H: Hero) -> Vector3:
	var b := "LeftArm" if side < 0.0 else "RightArm"
	if H.fig and H.fig.S.at.has(b): return H.fig.bone(b).origin + Vector3(cos(H.yaw), 0, -sin(H.yaw)) * 0.05 * -side + Vector3(0, 0.09, 0)
	return H.at + Vector3(0, 1.5, 0) + Vector3(cos(H.yaw), 0, -sin(H.yaw)) * 0.2 * -side

## Out of the line from the eye to him, and to whom he fights: it never hides them.
func _clear_of(p: Vector3, h: Unit, to: Unit, share_ := 1.0) -> Vector3:
	var e := _eye()
	p = _off_line(p, e, h.at + Vector3(0, 1.1, 0), LINE * share_)
	if to: p = _off_line(p, e, to.at + Vector3(0, to.tall * 0.5, 0), (LINE + minf(to.r * 0.8, 1.8)) * share_)
	return p

func _off_line(p: Vector3, a: Vector3, b: Vector3, need: float) -> Vector3:
	var c := Geometry3D.get_closest_point_to_segment(p, a, b)
	var u := p - c
	var l := u.length()
	if l >= need: return p
	var away := u / l if l > 0.05 else _right() * side
	if absf(away.dot((b - a).normalized())) > 0.7: return p      # beyond its end, not before it
	return c + away * need

## In the open: over the ground and the water, and nothing solid between him and there.
func _free(p: Vector3) -> Vector3:
	var h := _him()
	var head := h.at + Vector3(0, 1.5, 0)
	var d := p - head
	var way := World.clear(head, p)
	if way < 0.98 and d.length() > 0.1: p = head + d * maxf(0.0, way - 0.35 / d.length())
	_walled = _walled + 0.016 if way < 0.6 else 0.0
	if _walled > 0.5:      # a wall at this side: the other
		side = -side
		_walled = 0.0
	p.y = maxf(p.y, maxf(World.floor_at(p.x, p.z, maxf(h.at.y + 1.0, p.y)), World.water(p.x, p.z)) + 0.55)
	return p

# ---------------------------------------------------------------- the flight

func _moves(dt: float, goal: Vector3, along: Vector3, k: float, quick: float, free: bool) -> void:
	v = v.lerp(along + ((goal - at) * k).limit_length(quick), 1.0 - exp(-(9.0 if k > 5.0 else 6.5) * dt))
	at += v * dt
	if not free: return
	var soon := at + Vector3(v.x, 0, v.z) * 0.22      # a step, a bank, a roof before it: it rises in time, and does not leap
	var low := maxf(lerpf(at.y, _least(soon), 1.0 - exp(-14.0 * dt)), _least(at))
	at.y = maxf(at.y, minf(low, at.y + 14.0 * dt))
	var p := World.push(at, 0.22)
	if p.distance_to(at) < 0.8: at = p

func _least(p: Vector3) -> float: return maxf(World.floor_at(p.x, p.z, p.y + 0.4), World.water(p.x, p.z)) + 0.3

func _toward(p: Vector3) -> float: return atan2(p.x - at.x, p.z - at.z) if Vector2(p.x - at.x, p.z - at.z).length() > 0.05 else yaw

## Where it looks in peace: along its way; standing, at what he looks at; before his mount, back at him now and then.
func _gaze(h: Unit, H: Hero, run: float, hv: Vector3, dt: float) -> float:
	if run > 1.0:
		_back -= dt
		if _back < 0.0:
			if _back < -1.3: _back = randf_range(5.0, 9.0)
			_sees = h.at + Vector3(0, 1.65, 0)
			if H.mount: return _toward(h.at)
		else: _sees = at + hv * 4.0
		return atan2(hv.x, hv.z)
	var n := Folk.near()
	var who: Person = Folk.people.get(n.get("id", "")) if n.get("kind", "") == "person" else null
	if Combat.target and not Combat.target.dead: _sees = Combat.target.head()
	elif who: _sees = who.at + Vector3(0, 1.6, 0)
	elif fmod(_clock, 9.0) < 2.6: _sees = h.at + Vector3(0, 1.65, 0)      # and at him
	else: _sees = _eye() + View.cam.global_transform.basis.z * -26.0
	return _toward(_sees)

func _shows(dt: float, look: float, down: bool) -> void:
	var was := yaw
	yaw = lerp_angle(yaw, look, 1.0 - exp(-(3.2 if does == "beside" and v.length() < 1.0 else 7.0) * dt))      # standing in the air its head goes first
	if v.length() > 2.0: _way = atan2(v.x, v.z)
	var flat := Vector2(v.x, v.z).length()
	_pitch = lerpf(_pitch, 0.0 if down else clampf(-atan2(v.y, maxf(3.0, flat)), -0.7, 0.7), 1.0 - exp(-6.0 * dt))
	_roll = lerpf(_roll, 0.0 if down else clampf(-angle_difference(was, yaw) / dt * 0.16, -0.6, 0.6), 1.0 - exp(-5.0 * dt))
	_fades = move_toward(_fades, 1.0 if does == "leaves" and _t > 0.5 else 0.0, dt * 2.2)
	var close := 1.0 - smoothstep(0.7, 1.5, at.distance_to(_eye()))      # the eye is at it: it thins out
	fig.look(0.0, maxf(close, _fades), Color.WHITE)
	_size = lerpf(_size, SMALL if does == "shoulder" else BIG, 1.0 - exp(-4.0 * dt))
	fig.scale = Vector3.ONE * _size * (1.0 if own else LONG)
	if flames() != (_fire != null):
		if _fire: _fire.stop()
		_fire = Fx.play("dawnling_sunfire_aura", {"unit": self, "school": "fire", "level": Sheet.level}) if flames() else null
	if _hue != breathes():      # it takes after him
		_hue = breathes()
		if _motes: _motes.queue_free()
		_motes = Glow.motes(Color(str(HUES.get(_hue, "ffd98a"))), 0.38, 0.7, 7)
		node.add_child(_motes)
		Glow.much(_motes, 0.8)
	_motes.visible = _fades < 0.5 and does != "shoulder"
	var mid := Vector3(0, tall * 0.5, 0)
	var turn := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, _pitch + _tip) * Basis(Vector3.BACK, _roll)
	node.global_transform = Transform3D(turn, at + mid - turn * mid)
	_plays(down, flat)
	fig.step(dt)
	_turns_head(dt)
	_voice -= dt
	if _voice > 0.0: return
	_voice = randf_range(3.5, 6.0) if does == "sleeps" else randf_range(SPEAKS[0], SPEAKS[1])
	if does == "sleeps" and _t < 60.0: _sound("dawnling_sleep", 0.4)
	elif does == "beside": _sound("dawnling_call", 0.35)

## Its head goes to what it looks at, up to 35 degrees out of the movement, and the eyes a little farther.
func _turns_head(dt: float) -> void:
	var g := fig as MobFig.Glb
	if not own or g == null or g.sk == null: return
	var rests := does in ["sleeps", "hatches", "somersault"] or not g._one.is_empty() and does != "fights"
	var front := Vector3(0, 0, 1)
	var to := front
	if not rests and _sees != Vector3.ZERO:
		var d := node.global_transform.basis.orthonormalized().inverse() * (_sees - (at + Vector3(0, 0.45, 0)))
		if d.length() > 0.2: to = d.normalized()
		if to.z < -0.35: to = front      # it is behind: the whole of it turns first
	_look = (to if _look == Vector3.ZERO else _look.lerp(to, 1.0 - exp(-7.0 * dt))).normalized()
	var a := front.angle_to(_look)
	if a < 0.02: return
	var W := g.sk.global_transform.basis.orthonormalized().inverse() * node.global_transform.basis.orthonormalized()
	var axis := (W * front.cross(_look)).normalized()
	_bends(g.sk, "head", axis, minf(a, deg_to_rad(35.0)))
	var more := clampf(a - deg_to_rad(35.0), 0.0, deg_to_rad(12.0))
	for b: String in ["eyeL", "eyeR"]: if more > 0.0: _bends(g.sk, b, axis, more)

func _bends(sk: Skeleton3D, b: String, axis: Vector3, a: float) -> void:
	var i := sk.find_bone(b)
	if i < 0: return
	var up := sk.get_bone_global_pose(sk.get_bone_parent(i)).basis.orthonormalized() if sk.get_bone_parent(i) >= 0 else Basis.IDENTITY
	sk.set_bone_pose_rotation(i, (up.inverse() * Basis(axis, a) * sk.get_bone_global_pose(i).basis.orthonormalized()).get_rotation_quaternion())

## The movement for what it is about. The stand-in has no sit, no sleep, no somersault: it flies, stands, and is turned over by hand.
func _plays(down: bool, flat: float) -> void:
	var n := "fly"
	match does:
		"sleeps": n = "sleep" if down else "fly"
		"shoulder", "mourns": n = "sit" if down else "fly"
		"hatches": n = "hatch"
		"somersault": n = "somersault"
		_: if own and flat < 0.7: n = "idle"
	if not fig.has(n): n = "idle" if down else "fly"
	if n == _clip: return
	_clip = n
	if n in ["hatch", "somersault"]:
		fig.keep("")
		fig.one(n, HATCHES if n == "hatch" else TUMBLES)
	else: fig.keep(n, 1.0 if n != "fly" else 1.35)

# ---------------------------------------------------------------- the fight

## Whom it goes for: his target, else the nearest who is after him. Never one who is at peace, nor a frog that a blow would wake.
func _whom(h: Unit) -> Unit:
	if not h.in_fight or h.dead: return null
	var u := Combat.target
	if _may(u) and u.far(h) < 30.0: return u
	var best: Unit = null
	for q in Combat.near(h.at, 14.0): if _may(q) and (best == null or q.far(h) < best.far(h)): best = q
	return best

static func _may(u: Unit) -> bool: return u != null and u.foe and not u.dead and u.in_fight and not u.is_("frog") and not u.is_("gone")

func _breath(dt: float, to: Unit) -> void:
	_breathes -= dt
	if flames(): _alight(to)
	if _breathes > 0.0 or _t < 0.5: return
	var B := Rules.dragon(breathes())
	if B.is_empty(): return
	if at.distance_to(to.chest()) > NEAR + to.r or World.clear(chest(), to.chest()) < 0.9:
		_breathes = 0.2
		return
	_breathes = float(B.every)
	if fig.has("breath"): fig.one("breath", 1.23 if own else 0.85)
	var leaves := 0.57 if own else 0.22
	Combat.later(leaves - 0.1, func() -> void: if it == self: _sound("dawnling_breath_" + str(B.school), 0.6))
	Combat.later(leaves, func() -> void:
		if it != self or to.dead: return
		Fx.play("dawnling_breath_" + str(B.school), {"from": spot("mouth"), "to": to, "t": 0.22, "school": B.school, "level": Sheet.level})
		Combat.later(0.2, _burns.bind(B, to)))

## Whom the dragon of flame is at burns: as its breath burns, but without an end while it is there, and two seconds more.
func _alight(to: Unit) -> void:
	if not _may(to) or at.distance_to(to.chest()) > NEAR + to.r: return
	var a := to.aura("sunfire")
	if a:
		a.left = a.of
		return
	var L: Array = Rules.dragon("fire").get("lays", [])
	if L: Combat.lay(to, {"id": "sunfire", "name": "Sunfire", "icon": "sunfire", "school": "fire", "of": 2.0, "tick": L[0].tick, "dot": L[0].dot, "bad": true, "src": _him(), "text": Talents.words("sunfire"), "fx": Fx.play("sunfire_burn_aura", {"unit": to, "school": "fire"})})

## Its breath comes there. It is his: told, counted and paid as his own, but it sets off none of his trinkets.
func _burns(B: Dictionary, to: Unit) -> void:
	if not _may(to): return
	_strikes(B, to, 1.0)
	for a: Dictionary in B.lays: if not to.dead and not flames(): Combat.lay(to, a.merged({"src": _him()}))
	if B.jump.is_empty(): return
	var done: Array[Unit] = [to]
	for i in int(B.jump.n):
		var q: Unit = null
		for u in Combat.near(to.at, float(B.jump.r)): if _may(u) and not u in done and (q == null or u.far(to) < q.far(to)): q = u
		if q == null: return
		done.append(q)
		Fx.play("dawnling_breath_thunder", {"from": to.chest(), "to": q, "t": 0.12, "school": "thunder", "level": Sheet.level})
		Extras.overload(q, _strikes(B, q, float(B.jump.share)))

## Gives how hard it was, before armour.
func _strikes(B: Dictionary, to: Unit, much: float) -> float:
	var S := Rules.strike(B, to, Combat.dice, "", 0.0, much)
	Combat.harm(_him(), to, S.amount, {"id": "m_dragon", "school": S.school, "crit": S.crit, "spell": true, "proc": true, "still": true, "from": at})
	return S.amount

# ---------------------------------------------------------------- a butterfly, for it alone

class Butterfly extends Node3D:
	const HUES := ["ffd257", "8fd8ff", "ff9ec8", "ffffff"]
	static var _wing: ArrayMesh
	var home := Vector3.ZERO
	var leaves := 0.0                ## seconds since it had enough of it: up and away
	var _t := 0.0
	var _w: Array[MeshInstance3D] = []
	func _init() -> void:
		name = "Butterfly"
		scale = Vector3.ONE * 1.9      # large enough to be seen from where the player's eye is
		if _wing == null:
			var s := SurfaceTool.new()
			s.begin(Mesh.PRIMITIVE_TRIANGLES)
			for p: Vector3 in [Vector3(0, 0, 0.012), Vector3(0.075, 0, 0.07), Vector3(0.085, 0, 0.015), Vector3(0, 0, 0.012), Vector3(0.085, 0, 0.015), Vector3(0, 0, -0.01), Vector3(0, 0, -0.008), Vector3(0.06, 0, -0.01), Vector3(0.045, 0, -0.06)]:
				s.set_normal(Vector3.UP)
				s.add_vertex(p)
			_wing = s.commit()
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(str(HUES[randi() % HUES.size()]))
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.emission_enabled = true
		m.emission = m.albedo_color
		m.emission_energy_multiplier = 0.25
		for i in 2:
			var w := MeshInstance3D.new()
			w.mesh = _wing
			w.material_override = m
			w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			w.scale.x = 1.0 if i == 0 else -1.0
			add_child(w)
			_w.append(w)
	## Here and there round its place, never the same way twice.
	func flits(dt: float, him: Vector3) -> void:
		_t += dt
		if leaves > 0.0: leaves += dt
		var p := home + Vector3(sin(_t * 1.3) * 1.2 + sin(_t * 3.7) * 0.35, 0, cos(_t * 1.05) * 1.1 + sin(_t * 2.9) * 0.4)
		p.y = maxf(World.height(p.x, p.z), World.floor_at(p.x, p.z, him.y + 0.8)) + 0.95 + sin(_t * 2.2) * 0.3 + sin(_t * 5.3) * 0.12 + leaves * 3.0
		var d := p - position
		position = position.lerp(p, 1.0 - exp(-3.0 * dt))
		if Vector2(d.x, d.z).length() > 0.02: rotation.y = lerp_angle(rotation.y, atan2(d.x, d.z), 1.0 - exp(-5.0 * dt))
		var f := sin(_t * 26.0) * 0.95
		_w[0].rotation.z = f
		_w[1].rotation.z = -f
