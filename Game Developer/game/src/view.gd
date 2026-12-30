class_name View
extends RefCounted
## The eye behind him: free to look, close to the ground without going into it, out of walls, cliffs, hills and water. Trees, bushes and boulders never push it: they thin out between it and him (shaders/plant.gdshaderinc). Called once a frame, after he has moved: `view.tick(dt, hero)`. Owner: Neil.
## **Where it looks is the player's alone: it never turns by itself, and it never shakes** ("I also dont like how the camera takes a life on its own ... Its weird and immersion breaking", Robin, 2026-12-28).
## **With something at his back it goes up and over him**, not into him (LIFT); nearer than THIN he thins out, and what he holds with him. Only height and distance give way, never the way it looks (tests/back.gd).
## Numbers to turn: Save.settings.eye (how far off it stands; the wheel turns it, and it is kept), NEAREST and FARTHEST (the wheel), WIDE (the lens), EYE.

const LOOK := 0.0032        ## how far it turns for a pixel of the mouse
const EYE := 1.62           ## what it turns round: this high over his feet
const WIDE := 54.0          ## the angle it sees, up and down (Save.settings.lens, if the player chose another)
const CLOSE := 8.0          ## and how much wider it sees with a wall at its back, so that he stays in the picture in a small room
static var SIDE := 0.12      ## it stands so far to his right and
const BROAD := 0.9              ## and by so much more beside him who is large by an elixir, most of all from near: his back hid whom he struck
static var HIGH := 0.10      ## so much higher than straight behind him, for each metre it is off (up to 11): he does not hide whom he fights (tests/foe.gd)
const NEAREST := 1.6
const FARTHEST := 19.5        ## the tallest bosses are eleven metres; past twenty metres from him plants no longer thin out before the eye (plant.gdshaderinc)
const ROUND := 48           ## so many ways round him it is felt how far off it can be,
const WIDTH := 14           ## and so many to either side count
const SLOPE := 5.0          ## so many metres further off for every radian away from what stands in the way
const QUICK := 10.0         ## it never goes in faster than so many metres a second (only when he whips the mouse round),
const GLIDE := 7.0          ## and never out again faster than so many (the wheel is quick)
const LEAP := 10.5          ## in, up and aside together: so many metres a second at the most, unless he whips the mouse round
const SLOWLY := 0.36        ## as he grows or shrinks by an elixir: so much of his size a second
const DIP := 0.75           ## seconds it takes through the water's face, down or up
const LIFT := 1.9           ## so high over its place it goes at the most when there is no room behind him
const THIN := 1.4           ## nearer to him than this he begins to thin out; at half of it he is gone
const ELBOW := 1.25         ## so far it keeps from a wall beside it, if there is room on its other side: many a mesh reaches further than what is solid of it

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
var lift := 0.0             ## so much higher it stands now, because there is no room behind him
var aside := 0.0            ## so far to his right (SIDE), or away from a wall that stands there
var _over := PackedFloat32Array()      ## as _ring, felt from as high as it stands now
var _turns := 0.0           ## how quickly he turns it, radians a second
var _was_yaw := 0.0
var _was_pitch := 0.0
var _off := Vector3.INF     ## where it stood from him, turned along with it
var _shoulder := 0.0        ## how much of HIGH there is room for
var tall := 1.0             ## for a hero so large (Hero.build)
var _grows := 0.0
var sunk := 0.0             ## 0 to 1: it is under water (whoever draws or plays what is different there reads this)
var _dips := 0.0            ## the same, as he means it: 1 under water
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
	# large or small by an elixir: it goes with him, softly begun and never faster than a slow step: down and nearer with the small one, but only a third of the way up with the large, or he would look as before
	_grows = Hero.toward(_grows, clampf((h.build - tall) * 3.0, -SLOWLY, SLOWLY), 6.0, dt)
	tall = h.build if dt == 0.0 or absf(h.build - tall) < 0.001 else tall + _grows * dt
	far = Hero.toward(far, want * lerpf(1.0, tall, 0.5 if tall < 1.0 else 0.12), 9.0, dt)
	cam.fov = clampf(float(Save.settings.get("lens", WIDE)), 45.0, 90.0) + CLOSE * tight * (1.0 - smoothstep(0.6, 1.3, got))
	var eye := h.at.y + EYE * (tall if tall < 1.0 else lerpf(1.0, tall, 0.33)) * lerpf(1.0, 0.62, h.below)      # who swims lies along, and it turns round his back
	var flies: bool = not h.flight.is_empty()
	var follows := 5.0 if h.swim or flies else 11.0 if h.ground else 24.0
	y = eye if is_nan(y) or absf(y - eye) > (7.0 if flies else 2.5) else Hero.toward(y, eye, follows, dt)
	var from := Vector3(h.at.x, y, h.at.z)
	var out := Vector3(-sin(yaw) * cos(pitch), sin(pitch), -cos(yaw) * cos(pitch))
	if dt > 0.0: _turns = (absf(wrapf(yaw - _was_yaw, -PI, PI)) + absf(pitch - _was_pitch) * (got + 1.0) * 0.4) / dt
	_was_yaw = yaw
	_was_pitch = pitch
	var low := _room(dt, from, _ring)
	var floats: bool = h.swim and not h.under      # on the water there is no wall at his back; under it there may be a rock
	var fresh := _new or dt == 0.0      # set down elsewhere, or a blink: it is there at once
	_rise(dt, from, low, floats or flies, World.water(from.x, from.z) - 0.4 - from.y if h.under else INF)
	var room := low
	if lift > 0.02:
		if _over.size() != ROUND: _over = _ring.duplicate()
		room = _sight(from, out, lift, _room(dt, from + Vector3.UP * lift, _over))
	elif _over.size(): _over = PackedFloat32Array()
	_dips = float(h.under) if dt == 0.0 else move_toward(_dips, float(h.under), dt / DIP)
	if _dips > 0.0:      # it goes under with him, and stays there: nearer, where the water is shallow
		var top := World.water(from.x, from.z) - 0.4
		if out.y > 0.02: room = lerpf(room, clampf((top - from.y - lift) / out.y, minf(1.2, room), room), smoothstep(0.0, 1.0, _dips))
	var was := got
	_held = 1.0 if room < far - 0.3 else move_toward(_held, 0.0, dt / 1.5)      # something held it near him: it goes back slowly, and the wheel is quick again after that
	got = room if dt == 0.0 or _new else Hero.toward(got, room, 14.0 if room < got else 3.2 if _held > 0.0 else 9.0, dt)
	if dt > 0.0 and not _new: got = clampf(got, was - maxf(QUICK, 4.0 * _turns) * dt, was + (GLIDE if _held > 0.0 else 16.0) * dt)
	var t := got
	var up := Vector3.UP * lift
	var at := from + out * t
	var right := Vector3(-cos(yaw), 0, sin(yaw))
	var neck := from + out * minf(t, 0.30)
	_squeeze(dt, neck, at, right, room, floats)
	at = at.lerp(neck, tight * (1.0 - smoothstep(0.45, 0.6, t))) + up   # out of the wall it leans on
	at += right * beside
	_step_aside(dt, at, right, t)
	at += right * aside
	_new = false
	var high := Vector3.UP * HIGH * minf(t, 11.0) * smoothstep(1.2, 3.0, t)
	if high.y > 0.02:
		var free := World.clear(at, at + high * 1.4)
		_shoulder = Hero.toward(_shoulder, 1.0 if free >= 1.0 else maxf(0.0, free * 1.4 - 0.4), 5.0, dt) if dt > 0.0 else 1.0
		at += high * _shoulder
	at.y = maxf(at.y + tight * _low() * lerpf(0.75, 0.30, minf(1.0, absf(beside) / 0.7)), _least(at, _dips))
	# in and out, up and aside together: never further in a frame than this, or it is felt as a jerk
	var off := (at - from).rotated(Vector3.UP, -yaw)
	var most := maxf(LEAP, 4.4 * _turns) * dt
	if not fresh and _off != Vector3.INF and _held > 0.0 and off.distance_to(_off) > most:
		off = _off.move_toward(off, most)
		at = from + off.rotated(Vector3.UP, yaw)
		at.y = maxf(at.y, _least(at, _dips))
	_off = (at - from).rotated(Vector3.UP, -yaw)
	var lv := World.water(at.x, at.z)
	if _dips > 0.0 and lv > -1e6: at.y = maxf(lerpf(maxf(at.y, lv + 0.38), minf(at.y, lv - 0.3), smoothstep(0.0, 1.0, _dips)), World.height(at.x, at.z) + 0.35)
	sunk = clampf((lv - at.y) / 0.25, 0.0, 1.0) if lv > -1e6 else 0.0
	# steeply up the ground stops it close behind his feet: from there it goes to his own eyes, and he is out of the way
	own = Hero.toward(own, 0.0 if floats else smoothstep(0.38, 0.55, -pitch) * (1.0 - smoothstep(1.15, 1.6, t * cos(pitch))), 14.0, dt)
	if own > 0.002: at = at.lerp(from + Vector3(sin(yaw), 0, cos(yaw)) * 0.12 + Vector3(0, 0.05, 0), own)
	cam.global_transform = Transform3D(Basis.from_euler(Vector3(-pitch, yaw + PI, 0)), at)
	Fig.look_from(cam.global_transform)
	var trunk := Geometry3D.get_closest_point_to_segment(at, h.at + Vector3(0, 0.7 * h.build, 0), h.at + Vector3(0, 1.75 * h.build, 0))
	_hid = move_toward(_hid, 1.0 if own > 0.35 else 1.0 - smoothstep(THIN * 0.5, THIN, at.distance_to(trunk)), dt / 0.16)
	h.fig.visible = h.gone < 1.0
	h.fig.melt(maxf(_hid, h.gone))

## How far off it can be, looking that way. Not only what stands right behind him counts: what stands to either side of that draws it nearer already before it gets there, so that it goes softly in and
## out as he turns by a house's corner or runs past one; it leapt up to 4.5 m in one frame without this, which felt like a stutter. A thin post alone does not draw it in.
## R: _ring, as he stands; _over, from as high as it stands now.
func _room(dt: float, from: Vector3, R: PackedFloat32Array) -> float:
	var low := is_same(R, _ring)
	if low and (R.size() != ROUND or dt == 0.0 or from.distance_to(_ring_at) > 1.5):
		R.resize(ROUND)
		_new = true
	if low: _ring_at = from
	var mid := roundi(yaw / TAU * ROUND)
	var ask := range(-WIDTH - 1, WIDTH + 2) if _new else [0, -1, 1]      # the three behind him each frame, the others in turn
	if not _new:
		if low: _next = 2 + (_next - 1) % WIDTH
		ask.append_array([_next, -_next])
	for i: int in ask: R[posmod(mid + i, ROUND)] = _feel(from, (mid + i) * TAU / ROUND)
	var best := far
	var slope := maxf(SLOPE, far / (WIDTH * TAU / ROUND))
	for i in range(-WIDTH, WIDTH + 1):
		var k := posmod(mid + i, ROUND)
		var free := maxf(R[k], minf(R[posmod(k - 1, ROUND)], R[(k + 1) % ROUND]))      # one alone between two that are free: a post
		best = minf(best, free + slope * maxf(0.0, absf(yaw - (mid + i) * TAU / ROUND) - TAU / ROUND))
	return best

## So high up it goes back only as far as his head can still be seen from there: not behind the rock he leans on.
func _sight(from: Vector3, out: Vector3, high: float, far_: float) -> float:
	var a := 0.45
	var b := far_
	if b <= a or World.clear(from, from + out * b + Vector3.UP * high) >= 0.97: return b
	for i in 5:
		var m := (a + b) * 0.5
		if World.clear(from, from + out * m + Vector3.UP * high) >= 0.97: a = m
		else: b = m
	return a

## Up and over him when there is no room: a little over his head before a wall, the higher the more room there is up there (behind a rock, a low wall, a slope).
func _rise(dt: float, from: Vector3, low: float, off: bool, most: float) -> void:
	var to := 0.0
	var crowd := (1.0 - smoothstep(1.3, 3.6, low)) * smoothstep(0.3, 1.2, far - low)
	if crowd > 0.0 and not off:
		var top := maxf(0.0, World.clear(from, from + Vector3.UP * (LIFT + 0.35)) * (LIFT + 0.35) - 0.35)
		top = clampf(top, 0.0, maxf(0.0, most))
		var out := Vector3(-sin(yaw) * cos(pitch), sin(pitch), -cos(yaw) * cos(pitch))
		var there := _sight(from, out, top, _feel(from + Vector3.UP * top, yaw))
		to = crowd * minf(top, 0.30 + 0.55 * maxf(0.0, there - 0.45))
	if dt == 0.0 or _new: lift = to
	else: lift = clampf(Hero.toward(lift, to, 6.0, dt), lift - 3.0 * dt, lift + 5.0 * dt)
	if lift < 0.02 and to == 0.0: lift = 0.0

## Off the straight line behind him: over his right shoulder, or as far as a wall beside it asks.
func _step_aside(dt: float, at: Vector3, right: Vector3, t: float) -> void:
	var to := (SIDE * minf(t, 11.0) + BROAD * clampf((tall - 1.0) / 0.6, 0.0, 1.0) * (1.0 - 0.6 * smoothstep(4.0, 8.0, t))) * smoothstep(1.2, 3.0, t)
	var r := World.clear(at, at + right * 2.4) * 2.4 - ELBOW
	var l := World.clear(at, at - right * 2.4) * 2.4 - ELBOW
	to = clampf(to, -l, r) if -l <= r else (r - l) * 0.5
	aside = to if dt == 0.0 else clampf(Hero.toward(aside, to, 6.0, dt), aside - 3.0 * dt, aside + 3.0 * dt)

func _feel(from: Vector3, way: float) -> float:
	var out := Vector3(-sin(way) * cos(pitch), sin(pitch), -cos(way) * cos(pitch))
	var free := World.clear(from, from + out * (far + 0.3))
	var l := far if free >= 1.0 else minf(far, free * (far + 0.3) - 0.3)
	for i in range(1, 9):
		var a := from + out * l * i / 8.0
		if a.y < World.height(a.x, a.z) + 0.5: return maxf(0.45, l * (i - 1) / 8.0)
	return maxf(0.45, l)

## With a wall or a tree close behind him the eye would sit in his neck and hide whom he meets. Where it cannot go up over him (_rise) it stands beside him, on the side that has room, and a little higher.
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
	beside = Hero.toward(beside, _by * minf(free, 0.10 + 0.80 * maxf(got, 0.45)) * tight * _low(), 7.0, dt)

## Room to that side, by his neck and also where the eye stands behind him.
func _both(neck: Vector3, at: Vector3, right: Vector3) -> float: return minf(_beside(neck, right, 0.8), _beside(at, right, 0.8))

## How far it may step aside without going through something there.
func _beside(at: Vector3, right: Vector3, much: float) -> float:
	if much < 0.05: return much
	var free := World.clear(at, at + right * (much + 0.25))
	return much if free >= 1.0 else maxf(0.0, free * (much + 0.25) - 0.25)

## 1: it is no higher than it would be with room behind him; 0: it stands over him.
func _low() -> float: return 1.0 - clampf(lift / 0.3, 0.0, 1.0)

static func _least(a: Vector3, dips := 0.0) -> float: return maxf(World.height(a.x, a.z) + 0.55, World.water(a.x, a.z) + 0.38 if dips <= 0.0 else -INF)
