class_name Casting
extends RefCounted
## What takes a moment, is seen on the cast bar and may be broken off by moving (and, if it is said, by a blow): the Homeward Charm, getting on a mount, opening a chest. Owner: Dale.
##   Casting.begin("home", "Homeward Charm", 5.0, func(): ..., true)      false: he cannot now
## An ability he begins meanwhile (Combat) puts an end to it.

static var now := false
static var id := ""
static var _cast := {}
static var _done := Callable()
static var _at := Vector3.ZERO
static var _soft := false            ## a blow breaks it
static var _hp := 0.0
static var _hears := false
static var _sound := ""
static var _light: Fx.Handle

static func start() -> void:
	now = false
	id = ""
	_sound = ""
	_light = null
	if _hears: return
	_hears = true
	Bus.it.cast_began.connect(func(u: Unit, what: String, _s: float) -> void: if now and u == Combat.hero and what != id: stop("let go"))
	Bus.it.hit.connect(func(_s: Unit, u: Unit, much: float, _h: Dictionary) -> void: if now and _soft and u == Combat.hero and much > 0.0: stop("broken"))

static func begin(what: String, name: String, secs: float, done: Callable, soft := false) -> bool:
	var h := Hero.it
	if now or h.down: return false
	if Vector2(h.v.x, h.v.z).length() > 0.5 or not h.ground or h.swim:
		Bus.it.refused.emit("Stand still")
		return false
	if Combat.hero and Combat.hero.cast: return false
	now = true
	id = what
	_soft = soft
	_done = done
	_at = h.at
	_hp = h.hp
	_cast = {"id": what, "name": name, "icon": what, "t": 0.0, "of": secs, "channel": false, "can_break": soft, "school": "holy"}
	if Combat.hero: Combat.hero.cast = _cast
	Bus.it.cast_began.emit(Combat.hero, what, secs)
	return true

## What is seen and heard as long as it is cast.
static func shows(name: String) -> void:
	_sound = name
	Snd.play(name)
	_light = Fx.play(name, {"unit": Combat.hero, "at": Hero.it.at, "t": _cast.of}) if Combat.hero else null

static func _dark() -> void:
	if _sound: Snd.cut(_sound)
	if _light: _light.stop()
	_sound = ""
	_light = null

static func stop(why: String) -> void:
	if not now: return
	now = false
	_dark()
	if Combat.hero and is_same(Combat.hero.cast, _cast): Combat.hero.cast = {}
	Bus.it.cast_broken.emit(Combat.hero, id, why)

static func tick(dt: float) -> void:
	if not now: return
	var h := Hero.it
	if h.down: return stop("broken")
	if Vector2(h.at.x - _at.x, h.at.z - _at.z).length() > 0.35 or not h.ground: return stop("moved")
	_cast.t += dt
	if Combat.hero: Combat.hero.cast = _cast
	if _cast.t < _cast.of: return
	now = false
	_dark()
	if Combat.hero: Combat.hero.cast = {}
	Bus.it.cast_done.emit(Combat.hero, id)
	_done.call()
