class_name UiPortrait
extends SubViewport
## A face for a frame. Not of him who runs and strikes out there, but of a body of its own that stands at ease in a small world of its own with a light of its own:
## so there is always a face, whatever he does and whatever the hour. Taken once, and anew only when something about the head has changed. Owner: Glenn.
##   take(unit)  tick(dt)  there(): the face is ready; until then mark() says what stands in the ring

const KEEP := 8            ## so many bodies wait behind the glass: one looks from one foe to the next and back
const HATS := 1.45         ## a hat may take so much more room than the bare head; what stands out over that is cut by the ring
const EYES := {"giant_spider": Vector2(0.75, 1.35), "fallen_guardian": Vector2(0.10, 0.72)}      ## whose eyes do not lie on the bone of his head: so much higher, so much wider
const NOT_HIS_FACE := [" legs", " feet", " hands"]
const SIGNS := {"slime": "drop", "beast": "claw", "insect": "leaf", "goblin": "bag", "fae": "star", "spider": "web", "plant": "tree", "kobold": "lantern", "harpy": "feather", "troll": "fist", "elemental": "crystal", "dragon": "flame",
	"human": "sword", "undead": "skull", "lizardman": "tooth", "giantkin": "feet", "giant": "fist", "seafolk": "pearl", "shadow": "ghost", "construct": "anvil"}

var side := 1.0            ## which way he looks a little: to the middle of the glass
var unit_: Unit
var key := ""              ## whose face stands in the picture
var taken := 0             ## how often one was taken
var _cam := Camera3D.new()
var _lamps := Node3D.new()
var _all := {}             ## key -> his body
var _wait := 0
var _drawn := -1
var _done := false

func _init(side_: float) -> void:
	side = side_
	size = Vector2i(224, 224)
	own_world_3d = true
	transparent_bg = true
	msaa_3d = Viewport.MSAA_4X
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	_cam.fov = 22.0
	_cam.near = 0.05
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_cam.environment = e
	_cam.compositor = Compositor.new()
	add_child(_cam)
	add_child(_lamps)
	for q: Array in [[Vector3(0.9 * side, 0.9, 1.0), Color("fff0d8"), 1.05], [Vector3(-1.2 * side, 0.2, 0.7), Color("8fb4ff"), 0.42], [Vector3(-0.4 * side, 0.9, -1.2), Color("7fe8e0"), 0.6]]:
		var l := OmniLight3D.new()
		l.position = q[0]
		l.light_color = q[1]
		l.light_energy = q[2]
		l.omni_range = 50.0
		l.omni_attenuation = 0.0      # as bright far as near: a giant is lit as a goblin is
		_lamps.add_child(l)

## of: whose face. anew: something on him has changed; if it has nothing to do with his head, the picture stays.
func take(of: Unit, anew := false) -> void:
	if of == unit_ and not anew: return
	if of != unit_: _done = false
	unit_ = of
	_wait = 2 if of else 0      # he is dressed by then

func there() -> bool: return unit_ != null and _done

## What stands in the ring until the face is there: the sign of his kind.
func mark() -> String:
	if unit_ is Mob: return SIGNS.get(str((unit_ as Mob).K.get("race", "")), "skull")
	return "skull" if unit_ and unit_.foe else "man"

func tick(_dt: float) -> void:
	if unit_ == null: return
	if _wait > 0:
		_wait -= 1
		if _wait > 0: return
		var k := _who(unit_)
		if k == "":            # he has no body yet
			_wait = 6
			return
		if k == key and _drawn >= 0:
			_done = true
			return
		_stand(k)
		return
	if not _done and _drawn >= 0 and Engine.get_frames_drawn() > _drawn + 1: _done = true

# ---------------------------------------------------------------- the body

static func _fig(u: Unit) -> Fig:
	var n: Node3D = u.node if is_instance_valid(u.node) else null
	if n is Hero: return (n as Hero).fig
	if n is Fig: return n
	if n: for c: Node in n.get_children(): if c is Fig: return c
	return null

static func _of_face(n: String) -> bool:
	for q: String in NOT_HIS_FACE: if n.ends_with(q): return false
	return true

## Whose face it is, in one word: another word, another picture.
static func _who(u: Unit) -> String:
	if u is Mob: return "%s %s %s" % [u.id, u.rank, (u as Mob).tint.to_html()]
	if not is_instance_valid(u.node): return ""
	var f := _fig(u)
	if f == null: return "it %d" % u.node.get_instance_id()
	var l := PackedStringArray([f.S.name])
	for n: String in f.parts: if f.parts[n].visible and _of_face(n): l.append("%s %s" % [n, f.parts[n].get_instance_shader_parameter("tint")])
	return "|".join(l)

func _stand(k: String) -> void:
	for q: String in _all: _all[q].visible = q == k
	if not _all.has(k):
		if _all.size() >= KEEP:
			var old: String = _all.keys()[0]
			_all[old].queue_free()
			_all.erase(old)
		_all[k] = _made(unit_)
	key = k
	taken += 1
	_look(_all[k])
	render_target_update_mode = SubViewport.UPDATE_ONCE
	_drawn = Engine.get_frames_drawn()

func _made(u: Unit) -> Node3D:
	if u is Mob:
		var m := u as Mob
		var b := MobFig.make(m.K, m.rank)
		add_child(b)
		b.scale = Vector3.ONE * float(m.K.scale)
		b.look(0.0, 0.0, m.tint)
		b.step(0.01)
		b.step(0.01)
		if b is MobFig.Old: _ease((b as MobFig.Old).f)
		return b
	var f := _fig(u)
	if f:
		var o := Fig.person({"file": f.S.name})
		add_child(o)
		for n: String in f.parts:
			var from: MeshInstance3D = f.parts[n]
			if not from.visible or o.parts.has(n): continue
			var m := MeshInstance3D.new()
			m.mesh = from.mesh
			m.skin = from.skin
			m.material_override = from.material_override
			m.transparency = from.transparency
			o.sk.add_child(m)
			m.skeleton = NodePath("..")
			o.parts[n] = m
			var c: Variant = from.get_instance_shader_parameter("tint")
			if c != null: m.set_instance_shader_parameter("tint", c)
		_ease(o)
		return o
	var d: Node3D = u.node.duplicate(0)      # a thing, or somebody brought in as he is
	add_child(d)
	d.transform = Transform3D(Basis.from_scale(d.scale), Vector3.ZERO)
	var ap: AnimationPlayer = d.find_child("AnimationPlayer", true, false)
	if ap and ap.has_animation("idle"):
		ap.play("idle", 0.0)
		ap.advance(0.01)
		ap.pause()
	return d

## At ease, at once.
static func _ease(f: Fig) -> void:
	f.play("idle", 1.0, 0.0)
	f.tick(0.01)
	f.sample()
	f.write()

# ---------------------------------------------------------------- the eye

func _look(n: Node3D) -> void:
	var box := _head(n)
	var most := INF
	if n is Fig:
		var bare := _head(n, true)
		most = maxf(bare.size.y, bare.size.x) * 0.54 * HATS
	var a := 0.42 * side
	var way := Vector3(sin(a), 0.10, cos(a)).normalized()
	var right := Vector3.UP.cross(way).normalized()
	var up := way.cross(right)
	var w := Vector2.ZERO
	var h := Vector2.ZERO
	var mid := box.get_center()
	for i in 8:
		var p := box.get_endpoint(i) - mid
		w = Vector2(minf(w.x, p.dot(right)), maxf(w.y, p.dot(right)))
		h = Vector2(minf(h.x, p.dot(up)), maxf(h.y, p.dot(up)))
	var half := maxf(0.08, maxf((w.y - w.x) * 0.46, (h.y - h.x) * 0.54))
	if half > most:            # the chin stays where it is, the tip of the hat goes
		mid -= up * (half - most)
		half = most
	var o: Vector2 = EYES.get(str(unit_.id) if unit_ is Mob else "", Vector2(0, 1))
	mid += up * half * o.x
	half *= o.y
	var far := half / tan(deg_to_rad(_cam.fov * 0.5)) + box.size.z * 0.35
	_cam.far = far * 4.0 + 10.0
	_cam.look_at_from_position(mid + way * far, mid)
	_lamps.position = mid
	_lamps.scale = Vector3.ONE * maxf(1.0, half * 3.0)

## Where his head is with all that is on it (bare: without his hat), as he stands there; of one who has no head: all of him.
static func _head(n: Node3D, bare := false) -> AABB:
	var l: Array[MeshInstance3D] = []
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): if m.visible and m.mesh: l.append(m)
	if bare:
		var F := (n as Fig).parts
		for q: String in F: if q.ends_with(" head"): l.erase(F[q])
	var box := AABB()
	var any := false
	var sk: Skeleton3D = n.find_children("*", "Skeleton3D", true, false).pop_front()
	var head := -1
	if sk: for b: String in ["Head", "head"]: if head < 0: head = sk.find_bone(b)
	if sk:
		for m in l:
			if m.skin == null: continue
			var L := _bones(m.mesh)
			for k in mini(L.size(), m.skin.get_bind_count()):
				if L[k].size.x < 0.0 or L[k].size == Vector3.ZERO: continue
				var b := m.skin.get_bind_bone(k)
				if b < 0: b = sk.find_bone(m.skin.get_bind_name(k))
				if not _under(sk, b, head): continue
				var q: AABB = sk.global_transform * sk.get_bone_global_pose(b) * m.skin.get_bind_pose(k) * L[k]
				box = box.merge(q) if any else q
				any = true
	if any: return box
	for m in l:
		var q := m.global_transform * m.get_aabb()
		box = box.merge(q) if any else q
		any = true
	return box if any else AABB(Vector3(-0.5, 0, -0.5), Vector3.ONE)

static func _under(sk: Skeleton3D, b: int, head: int) -> bool:
	if head < 0: return true
	while b >= 0:
		if b == head: return true
		b = sk.get_bone_parent(b)
	return false

static var _known := {}
## How far what hangs on each bone reaches, in the mesh's own measure.
static func _bones(m: Mesh) -> Array[AABB]:
	if _known.has(m): return _known[m]
	var o: Array[AABB] = []
	for i in m.get_surface_count():
		var L: Array = RenderingServer.mesh_get_surface(m.get_rid(), i).get("bone_aabbs", [])
		for k in L.size():
			if k >= o.size(): o.append(AABB(Vector3.ZERO, Vector3(-1, -1, -1)))
			if (L[k] as AABB).size.x < 0.0: continue
			o[k] = L[k] if o[k].size.x < 0.0 else o[k].merge(L[k])
	_known[m] = o
	return o
