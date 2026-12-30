extends RefCounted
## What grows so near before the eye that it stands as a wall in the picture goes as a whole, over half a second, its leaves first; its shadow stays. (Point by point alone, the far side of the crown was left as a dark mass.)
## Each plant about the eye has a rough shape, an egg about its leaves and one about its trunk. A few rays through the picture say how much of it they cover nearer than half the way to the hero. Used by Plants; the shaders read `aside` (many.gdshaderinc).      Owner: Keith

const MOST := 8             ## as many can be gone at once; many.gdshaderinc has the same number
const SOFT := 0.5           ## seconds
const REACH := 13.0         ## metres from the eye to the edge of a crown: half of the eye's furthest place, and a little
const WIDE := 11            ## rays across the picture and a little past its edges, so that who turns finds it gone already
const HIGH := 5
static var wall := 3             ## so many of the 55 have to meet it

static var near := 0.5      ## of the way to him
static var on := true       ## off for a comparison (tests/woods.gd)
var gone := {}              ## foot (x, z) -> [how far, wanted]
var _blocks := {}           ## block -> [[foot, middle of the crown, half its width, half its height, the same three of its trunk]]
var _near := []
var _from := Vector3.INF
var _turn := 0
var _none := true

func tick(eye: Vector3, dt: float, jump: bool) -> void:
	var cam := View.cam
	if not is_instance_valid(cam) or World.walkers.is_empty(): return
	if jump or eye.distance_squared_to(_from) > 2.0: _gather(eye)
	var way := eye.distance_to(World.walkers[0] + Vector3(0, 1.2, 0))
	var rays := _rays(cam) if on and way < 24.5 and _near.size() else PackedVector3Array()
	var n := _near.size() if jump else mini(3, _near.size())      # three a frame
	if rays.is_empty(): for k: Vector2 in gone: gone[k][1] = 0.0
	else:
		for i in n:
			_turn = (_turn + 1) % _near.size()
			var q: Array = _near[_turn]
			var k := Vector2(q[0].x, q[0].z)
			var is_ := gone.has(k)
			if is_:      # it stays gone until the eye has left it, wherever he looks: else it would come and go with every turn; only when no place is left, one behind the eye gives up its own
				var stays := minf(_off(eye, q[1], q[2], q[3]), _off(eye, q[4], q[5], q[6])) < maxf(way * (near + 0.12), 2.4)
				gone[k][1] = 1.0 if stays and (gone.size() < MOST or (eye - q[1]).dot(cam.global_basis.z) > -q[2]) else 0.0
			elif gone.size() < MOST and _covers(q, eye, rays, maxf(way * near, 2.0)) >= wall: gone[k] = [0.0, 1.0]
	if gone.is_empty() and _none: return
	var l := PackedVector4Array()
	for k: Vector2 in gone.keys():
		var q: Array = gone[k]
		q[0] = q[1] if jump else move_toward(q[0], q[1], dt / SOFT)
		if q[0] <= 0.0 and q[1] <= 0.0: gone.erase(k)
		else: l.append(Vector4(k.x, k.y, maxf(q[0], 0.001), 0.0))
	_none = l.is_empty()
	l.resize(MOST)
	Plants.it.mats[0].set_shader_parameter("aside", l)

func _rays(cam: Camera3D) -> PackedVector3Array:
	var s := cam.get_viewport().get_visible_rect().size
	var up := tan(deg_to_rad(cam.fov) * 0.5)
	var b := cam.global_basis
	var l := PackedVector3Array()
	for j in HIGH:
		for i in WIDE: l.append((b * Vector3((i / (WIDE - 1.0) * 2.0 - 1.0) * 1.15 * up * s.x / s.y, (j / (HIGH - 1.0) * 2.0 - 1.0) * 0.84 * up, -1.0)).normalized())
	return l

## How far the eye is from an egg, about.
func _off(eye: Vector3, mid: Vector3, wide: float, high: float) -> float:
	if wide <= 0.0: return INF
	var o := eye - mid
	return o.length() * (1.0 - 1.0 / maxf(1.0, (o / Vector3(wide, high, wide)).length()))

## How many of the rays meet its crown or its trunk nearer than `most`.
func _covers(q: Array, eye: Vector3, rays: PackedVector3Array, most: float) -> int:
	return _meet(q[1], q[2], q[3], eye, rays, most) + (_meet(q[4], q[5], q[6], eye, rays, most) if q[5] > 0.0 else 0)

func _meet(mid: Vector3, wide: float, high: float, eye: Vector3, rays: PackedVector3Array, most: float) -> int:
	if _off(eye, mid, wide, high) > most: return 0
	var half := Vector3(wide, high, wide)
	var o := (eye - mid) / half
	var c := o.length_squared() - 1.0
	var n := 0
	for r in rays:
		var d := r / half
		var a := d.length_squared()
		var b := o.dot(d)
		if c > 0.0:
			var e := b * b - a * c
			if b >= 0.0 or e < 0.0 or (-b - sqrt(e)) / a > most: continue
		n += 1
	return n

func _gather(eye: Vector3) -> void:
	_from = eye
	_near.clear()
	const B := Plants.B
	for j in range(floori((eye.z - REACH - Land.x0) / B), floori((eye.z + REACH - Land.x0) / B) + 1):
		for i in range(floori((eye.x - REACH - Land.x0) / B), floori((eye.x + REACH - Land.x0) / B) + 1):
			var key := Vector2i(i, j)
			if not _blocks.has(key): _blocks[key] = _read(key)
			for q: Array in _blocks[key]:
				var m: Vector3 = q[1]
				var w: float = q[2] + REACH
				if absf(m.x - eye.x) < w and absf(m.z - eye.z) < w and eye.y < m.y + q[3] + REACH and eye.y > q[0].y - REACH: _near.append(q)
	for k: Vector2 in gone: if not _near.any(func(q: Array) -> bool: return q[0].x == k.x and q[0].z == k.y): gone[k][1] = 0.0      # left far behind

func _read(key: Vector2i) -> Array:
	var l := []
	for q: Array in Plants.it._by.get(key, []):
		var k := Plants.kinds[q[0]]
		if k.egg == Vector3.ZERO: continue
		var o: PackedFloat32Array = k.first[q[1]]
		for u in range(0, o.size(), 16):
			var s := o[u + 15]
			if s * k.egg.z < 0.6 or s * (k.egg.x + k.egg.y) < 1.1: continue      # too low and small to hide anything
			var foot := Vector3(o[u + 3], o[u + 7], o[u + 11])
			l.append([foot, foot + Vector3(0, k.egg.x * s, 0), k.egg.z * s, k.egg.y * s, foot + Vector3(0, k.stem.x * s * 0.8, 0), k.stem.y * s, k.stem.x * s])
	return l
