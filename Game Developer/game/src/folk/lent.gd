class_name Lent
## The movements of Percy's townspeople, all of them for everybody. Owner: Dale.
## His first files hold five, the later ones fifteen, the hero's ninety-five, all on the same bones and the same rest: whoever lacks one is lent it here, with the hips at his own height (a dwarf's are at half a man's).
## Some are put together out of two: the legs of one, the arms and the head of the other (MIX), so that two can talk as they go, and somebody can stand with a crate in his arms.

const FOLK := "folk/desert_f"                 ## she has all fifteen
const HERO := "hero/hero_m"
const HIS := ["sweep", "stir", "cheer", "talk2", "carry", "wave", "channel_loop", "interact", "pickup"]      ## what is taken of the hero's
const ROUND := ["idle", "walk", "talk", "talk2", "work", "tend", "sit", "sit_ground", "sit_drink", "stir", "sweep", "carry", "idle_look", "listen", "channel_loop", "interact"]      ## those that go round
const UPPER := ["Spine2", "Neck", "Head", "LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand", "RightShoulder", "RightArm", "RightForeArm", "RightHand"]
## name: [whose legs, whose arms, how far the head is turned: more than 0 to his left]
const MIX := {"walk_talk_l": ["walk", "talk", 0.7], "walk_talk_r": ["walk", "talk", -0.7], "walk_hear_l": ["walk", "", 0.6], "walk_hear_r": ["walk", "", -0.6], "hold": ["idle", "carry", 0.0], "walk_carry": ["walk", "carry", 0.0], "warm": ["idle", "channel_loop", 0.0]}

static var _all := {}             ## name: Animation, for hips at HIPS
static var _for := {}             ## the height of the hips in cm: {name: Animation}
static var _to := ""              ## what stands before a bone's name in a path
static var pace := 1.3            ## metres a second the feet of `walk` go, for hips at HIPS
const HIPS := 0.955
## So that nothing hitches: lifting all movements to the hips of a new height takes 6 ms, so it is done a little in each frame while his town is still far off (Folk.tick).
static var left := 0              ## microseconds this frame may still spend on it; Folk gives them out
static var _ready := {}           ## model -> true: its movements are there
static var _height := {}          ## model -> how high its hips are, against HIPS; 0: it needs nothing lent

static func start() -> void:
	if not _all.is_empty() or not Models.has(FOLK): return
	var n := Models.make(FOLK, "figure")
	var a := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
	var sk := n.find_child("Skeleton3D", true, false) as Skeleton3D
	if a == null or sk == null: return
	var h := sk.get_bone_rest(sk.find_bone("Hips")).origin.y
	_to = str(a.get_animation("idle").track_get_path(0)).get_slice(":", 0) + ":"
	for k in a.get_animation_list(): _all[k] = _lifted(a.get_animation(k), HIPS / h)
	if Models.has(HERO):
		var s := Fig.src(HERO)
		for k: String in HIS: if s.clips.has(k) and not _all.has(k): _all[k] = _his(s, s.clips[k])
	for k: String in ROUND: if _all.has(k): _all[k].loop_mode = Animation.LOOP_LINEAR
	for k: String in MIX: if _all.has(MIX[k][0]) and (MIX[k][1] == "" or _all.has(MIX[k][1])): _all[k] = _mixed(MIX[k])
	pace = _feet(sk, _all["walk"])
	n.free()

## The figure is read and its movements are there. If not, a few are laid ready, as many as `left` allows: ask again in the next frame.
static func ready(m: String) -> bool:
	if _ready.has(m): return true
	if not Models.ready(m) or left <= 0: return false
	if not _height.has(m):
		_height[m] = 0.0
		if Models.has(m):
			var n := Models.make(m, "figure")
			if not n.has_meta("own") and n.find_child("AnimationPlayer", true, false): _height[m] = _high(n.find_child("Skeleton3D", true, false))
			n.free()
	if _height[m] > 0.0 and not _lift(_height[m], false): return false
	_ready[m] = true
	return true

static func _high(sk: Skeleton3D) -> float: return sk.get_bone_rest(sk.find_bone("Hips")).origin.y / HIPS if sk and sk.find_bone("Hips") >= 0 else 1.0

## All movements for hips of that height; false: not all of them yet.
static func _lift(h: float, at_once: bool) -> bool:
	start()
	var key := roundi(h * 100.0)
	if not _for.has(key): _for[key] = {}
	var l: Dictionary = _for[key]
	for k: String in _all:
		if l.has(k): continue
		if not at_once and left <= 0: return false
		var t := Time.get_ticks_usec()
		l[k] = _all[k] if absf(h - 1.0) < 0.005 else _lifted(_all[k], h)
		left -= Time.get_ticks_usec() - t
	return true

## Gives a figure what it lacks. How high his hips are, against HIPS.
static func lend(a: AnimationPlayer, sk: Skeleton3D) -> float:
	var h := _high(sk)
	var key := roundi(h * 100.0)
	_lift(h, true)
	var mine := a.get_animation_library("")
	for k: String in _for[key]: if not mine.has_animation(k): mine.add_animation(k, _for[key][k])
	for k: String in ROUND: if mine.has_animation(k): mine.get_animation(k).loop_mode = Animation.LOOP_LINEAR
	return h

## The same with the hips k times as high.
static func _lifted(a: Animation, k: float) -> Animation:
	var o: Animation = a.duplicate()
	for t in o.get_track_count():
		if o.track_get_type(t) != Animation.TYPE_POSITION_3D or not str(o.track_get_path(t)).ends_with(":Hips"): continue
		for i in o.track_get_key_count(t): o.track_set_key_value(t, i, (o.track_get_key_value(t, i) as Vector3) * k)
	return o

## One of the hero's, out of his poses.
static func _his(s: Fig.Src, c: Fig.Clip) -> Animation:
	var o := Animation.new()
	o.length = c.t
	var many := c.q.size() / maxi(1, c.n)      # bones in a pose
	for b in many:
		var t := o.add_track(Animation.TYPE_ROTATION_3D)
		o.track_set_path(t, _to + s.bones[b])
		for i in range(0, c.n, 2):
			var q := c.q[i * many + b]
			o.rotation_track_insert_key(t, c.t * i / maxi(1, c.n - 1), Quaternion(q.x, q.y, q.z, q.w).normalized())
	var t := o.add_track(Animation.TYPE_POSITION_3D)
	o.track_set_path(t, _to + "Hips")
	for i in range(0, c.n, 2): o.position_track_insert_key(t, c.t * i / maxi(1, c.n - 1), c.p[i])
	return o

static func _mixed(m: Array) -> Animation:
	var low: Animation = _all[m[0]]
	var up: Animation = _all[m[1]] if m[1] else low
	var times := maxi(1, roundi(up.length / low.length)) if up.length > low.length else 1      # so often the legs go round while the arms do once
	var o := Animation.new()
	o.length = low.length * times
	o.loop_mode = Animation.LOOP_LINEAR
	for t in low.get_track_count():
		var bone := str(low.track_get_path(t)).get_slice(":", 1)
		var turns := low.track_get_type(t) == Animation.TYPE_ROTATION_3D
		if not turns and low.track_get_type(t) != Animation.TYPE_POSITION_3D: continue
		var from := low
		var ft := t
		if turns and bone in UPPER and up != low:
			ft = up.find_track(low.track_get_path(t), Animation.TYPE_ROTATION_3D)
			if ft < 0: ft = t
			else: from = up
		var w := o.add_track(low.track_get_type(t))
		o.track_set_path(w, low.track_get_path(t))
		var n := ceili(o.length * 12.0)
		for i in n + 1:
			var at := o.length * i / n
			var look := fposmod(at, low.length) if from == low else at / o.length * up.length if up.length > low.length else fposmod(at, up.length)
			if from != low and up.length <= low.length: look = fposmod(at / o.length * up.length * maxi(1, roundi(low.length / up.length)), up.length)
			if turns:
				var q := from.rotation_track_interpolate(ft, look)
				if m[2] != 0.0 and bone in ["Neck", "Head"]: q = Quaternion(Vector3.UP, float(m[2]) * (0.4 if bone == "Neck" else 0.6)) * q
				o.rotation_track_insert_key(w, at, q)
			else: o.position_track_insert_key(w, at, low.position_track_interpolate(t, look))
	return o

## Where a bone is in a movement, in the skeleton's own space.
static func pose(sk: Skeleton3D, a: Animation, at: float, bone: String) -> Transform3D:
	var x := Transform3D()
	var b := sk.find_bone(bone)
	while b >= 0:
		var r := sk.get_bone_rest(b)
		var path := NodePath(_to + sk.get_bone_name(b))
		var t := a.find_track(path, Animation.TYPE_ROTATION_3D)
		if t >= 0: r.basis = Basis(a.rotation_track_interpolate(t, at))
		t = a.find_track(path, Animation.TYPE_POSITION_3D)
		if t >= 0: r.origin = a.position_track_interpolate(t, at)
		x = r * x
		b = sk.get_bone_parent(b)
	return x

## How fast the ground goes under a foot that stands: the pace at which a walk does not slide.
static func _feet(sk: Skeleton3D, a: Animation) -> float:
	var was := Vector3.INF
	var fast: Array[float] = []
	for i in 40:
		var x := pose(sk, a, a.length * i / 40.0, "LeftToeBase")
		if was != Vector3.INF and x.origin.z < was.z: fast.append((was.z - x.origin.z) / (a.length / 40.0))
		was = x.origin
	fast.sort()
	var h := sk.get_bone_rest(sk.find_bone("Hips")).origin.y / HIPS
	return maxf(0.6, fast[fast.size() / 2] / h) if fast.size() > 4 else 1.3
