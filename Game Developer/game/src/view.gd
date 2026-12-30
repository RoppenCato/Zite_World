class_name View
extends RefCounted
## The eye behind him: free to look, close to the ground without going into it, out of walls, cliffs, hills and water. Trees, bushes and boulders never push it: they thin out between it and him (shaders/plant.gdshaderinc). Called once a frame, after he has moved: `view.tick(dt, hero)`. Owner: Neil.
## **Where it looks is the player's alone: it never turns by itself, and it never shakes** ("I also dont like how the camera takes a life on its own ... Its weird and immersion breaking", Robin, 2026-12-28).
## Numbers to turn: Save.settings.eye (how far off it stands; the wheel turns it, and it is kept), NEAREST and FARTHEST (the wheel), WIDE (the lens), EYE.

const LOOK := 0.0032        ## how far it turns for a pixel of the mouse
const EYE := 1.62           ## what it turns round: this high over his feet
const WIDE := 54.0          ## the angle it sees, up and down (Save.settings.lens, if the player chose another)
const CLOSE := 8.0          ## and how much wider it sees with a wall at its back, so that he stays in the picture in a small room
static var SIDE := 0.12      ## it stands so far to his right and
static var HIGH := 0.10      ## so much higher than straight behind him, for each metre it is off (up to 11): he does not hide whom he fights (tests/foe.gd)
const NEAREST := 1.6
const FARTHEST := 19.5        ## the tallest bosses are eleven metres; past twenty metres from him plants no longer thin out before the eye (plant.gdshaderinc)
const ROUND := 48           ## so many ways round him it is felt how far off it can be,
const WIDTH := 9            ## and so many to either side count
const SLOPE := 5.0          ## so many metres further off for every radian away from what stands in the way
const QUICK := 16.0         ## and it never goes in or out faster than so many metres a second

static var cam: Camera3D

var yaw := 0.0
var pitch := 0.24            ## how far it looks down as he begins: the flattest at which a goblin and a boar show their heads past him (tests/foe.gd)
var want := 9.0             ## how far off the player has set it, how far it would be now, how far it can be
var far := 8.0
var got := 8.0
var y := NAN                ## the height it turns round, a little behind his own; NAN: at once where he is
var tight := 0.0            ## 0 to 1: something at its back keeps it close to him, and it stands beside him and over his shoulder
var beside := 0.0           ## so far to his right, or left
var own := 0.0              ## 0 to 1: it is at his own eyes, for he looks steeply up
var _by := 0.0
var _ring := PackedFloat32Array()
var _ring_at := Vector3.INF
var _next := 3
var _new := true
var _held := 0.0
var _shoulder := 0.0        ## how much of SIDE and HIGH there is room for
var _hid := 0.0             ## 0 to 1: he melts away, for the eye is in him

func _init(main: Node3D) -> void:
	cam = Camera3D.new()
	cam.near = 0.12
	cam.far = 6000.0      # the sky is a dome 2300 m out
	cam.current = true
	main.add_child(cam)
	yaw = main.hero.yaw
	want = clampf(float(Save.settings.get("eye", want)), NEAREST, FARTHEST)
	far = want
	got = want
	tick(0.0, main.hero)

## d: radians to the right and down.
func look(d: Vector2) -> void:
	yaw = wrapf(yaw - d.x, -PI, PI)
	pitch = clampf(pitch + d.y, -1.05, 1.45)

func zoom(by: float) -> void:
	want = clampf(want * by, NEAREST, FARTHEST)
	Save.settings.eye = snappedf(want, 0.01)
	Combat.never("eye")
	Combat.later(1.5, Save.save_settings, "eye")      # once the wheel has come to rest

func tick(dt: float, h: Hero) -> void:
	far = Hero.toward(far, want, 9.0, dt)
	cam.fov = clampf(float(Save.settings.get("lens", WIDE)), 45.0, 90.0) + CLOSE * tight * (1.0 - smoothstep(0.6, 1.3, got))
	var eye := h.at.y + EYE
	var flies: bool = not h.flight.is_empty()
	var follows := 5.0 if h.swim or flies else 11.0 if h.ground else 24.0
	y = eye if is_nan(y) or absf(y - eye) > (7.0 if flies else 2.5) else Hero.toward(y, eye, follows, dt)
	var from := Vector3(h.at.x, y, h.at.z)
	var out := Vector3(-sin(yaw) * cos(pitch), sin(pitch), -cos(yaw) * cos(pitch))
	var room := _room(dt, from)
	var was := got
	_held = 1.0 if room < far - 0.3 else move_toward(_held, 0.0, dt / 1.5)      # something held it near him: it goes back slowly, and the wheel is quick again after that
	got = room if dt == 0.0 or _new else Hero.toward(got, room, 14.0 if room < got else 3.2 if _held > 0.0 else 9.0, dt)
	if dt > 0.0 and not _new: got = clampf(got, was - QUICK * dt, was + QUICK * dt)
	_new = false
	var t := got
	var at := from + out * t
	var right := Vector3(-cos(yaw), 0, sin(yaw))
	var neck := from + out * minf(t, 0.30)
	_squeeze(dt, neck, at, right, room, h.swim)
	at = at.lerp(neck, tight * (1.0 - smoothstep(0.45, 0.6, t)))   # out of the wall it leans on
	at += right * beside
	var over := (right * SIDE + Vector3.UP * HIGH) * minf(t, 11.0) * smoothstep(1.2, 3.0, t)
	if over.length() > 0.02:
		var free := World.clear(at, at + over * 1.4)
		_shoulder = Hero.toward(_shoulder, 1.0 if free >= 1.0 else maxf(0.0, free * 1.4 - 0.4), 5.0, dt) if dt > 0.0 else 1.0
		at += over * _shoulder
	at.y = maxf(at.y + tight * lerpf(0.75, 0.30, minf(1.0, absf(beside) / 0.7)), _least(at))
	# steeply up the ground stops it close behind his feet: from there it goes to his own eyes, and he is out of the way
	own = Hero.toward(own, 0.0 if h.swim else smoothstep(0.38, 0.55, -pitch) * (1.0 - smoothstep(1.15, 1.6, t * cos(pitch))), 14.0, dt)
	if own > 0.002: at = at.lerp(from + Vector3(sin(yaw), 0, cos(yaw)) * 0.12 + Vector3(0, 0.05, 0), own)
	cam.global_transform = Transform3D(Basis.from_euler(Vector3(-(pitch + 0.10 * tight), yaw + PI, 0)), at)
	Fig.look_from(cam.global_transform)
	var within := Vector2(at.x - h.at.x, at.z - h.at.z).length() < (0.58 if tight > 0.5 else 0.55) and at.y < h.at.y + (2.5 if tight > 0.5 else 2.0)
	_hid = move_toward(_hid, 1.0 if own > 0.35 or within else 0.0, dt / 0.16)
	h.fig.melt(maxf(_hid, h.gone))

## How far off it can be, looking that way. Not only what stands right behind him counts: what stands to either side of that draws it nearer already before it gets there, so that it goes softly in and
## out as he turns by a house's corner or runs past one; it leapt up to 4.5 m in one frame without this, which felt like a stutter. A thin post alone does not draw it in.
func _room(dt: float, from: Vector3) -> float:
	if _ring.size() != ROUND or dt == 0.0 or from.distance_to(_ring_at) > 1.5:
		_ring.resize(ROUND)
		_new = true
	_ring_at = from
	var mid := roundi(yaw / TAU * ROUND)
	var ask := range(-WIDTH - 1, WIDTH + 2) if _new else [0, -1, 1]      # the three behind him each frame, the others in turn
	if not _new:
		_next = 2 + (_next - 1) % WIDTH
		ask.append_array([_next, -_next])
	for i: int in ask: _ring[posmod(mid + i, ROUND)] = _feel(from, (mid + i) * TAU / ROUND)
	var best := far
	for i in range(-WIDTH, WIDTH + 1):
		var k := posmod(mid + i, ROUND)
		var free := maxf(_ring[k], minf(_ring[posmod(k - 1, ROUND)], _ring[(k + 1) % ROUND]))      # one alone between two that are free: a post
		best = minf(best, free + SLOPE * maxf(0.0, absf(yaw - (mid + i) * TAU / ROUND) - TAU / ROUND))
	return best

func _feel(from: Vector3, way: float) -> float:
	var out := Vector3(-sin(way) * cos(pitch), sin(pitch), -cos(way) * cos(pitch))
	var free := World.clear(from, from + out * (far + 0.3))
	var l := far if free >= 1.0 else minf(far, free * (far + 0.3) - 0.3)
	for i in range(1, 9):
		var a := from + out * l * i / 8.0
		if a.y < World.height(a.x, a.z) + 0.5: return maxf(0.45, l * (i - 1) / 8.0)
	return maxf(0.45, l)

## With a wall or a tree close behind him the eye would sit in his neck and hide whom he meets. It keeps the way it looks, but stands beside him, on the side that has room, and a little higher.
func _squeeze(dt: float, neck: Vector3, at: Vector3, right: Vector3, room: float, off: bool) -> void:
	var on := 0.0 if off else 1.0 - smoothstep(1.2, 2.6, room)
	tight = Hero.toward(tight, on, 7.0 if on > tight else 3.0, dt)
	if tight < 0.01:
		beside = 0.0
		_by = 0.0
		return
	var free := _both(neck, at, right * _by) if _by != 0.0 else 0.0
	if free < 0.5:
		var r := _both(neck, at, right)
		var l := _both(neck, at, -right)
		if _by == 0.0 or maxf(r, l) > free + 0.25: _by = 1.0 if r >= l - 0.1 else -1.0
		free = r if _by > 0.0 else l
	beside = Hero.toward(beside, _by * minf(free, 0.10 + 0.80 * maxf(got, 0.45)) * tight, 7.0, dt)

## Room to that side, by his neck and also where the eye stands behind him.
func _both(neck: Vector3, at: Vector3, right: Vector3) -> float: return minf(_beside(neck, right, 0.8), _beside(at, right, 0.8))

## How far it may step aside without going through something there.
func _beside(at: Vector3, right: Vector3, much: float) -> float:
	if much < 0.05: return much
	var free := World.clear(at, at + right * (much + 0.25))
	return much if free >= 1.0 else maxf(0.0, free * (much + 0.25) - 0.25)

static func _least(a: Vector3) -> float: return maxf(World.height(a.x, a.z) + 0.55, World.water(a.x, a.z) + 0.38)
