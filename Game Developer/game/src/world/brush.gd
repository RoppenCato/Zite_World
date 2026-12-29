class_name Brush
## Plants that are walked through: each bends from its foot like springy twigs, parts a little to both sides, and swings back. The bending itself is in shaders/thing.gdshaderinc ("push"); the grass bends in its own shader.
## Not in the low picture, where a plant is one of many and has no numbers of its own.

const CELL := 3.0
const MOST := 0.62

class Plant:
	var rids: Array[RID]
	var at := Vector2.ZERO
	var y := 0.0
	var wide := 0.6
	var tall := 1.0
	var bend := Vector2.ZERO      ## how far it leans, in metres for each metre up
	var speed := Vector2.ZERO
	var part := 0.0
	var way := 0.0                ## the way he went through it

static var cells := {}
static var by := {}
static var moving: Array[Plant] = []
static var rustled := 0.0         ## how fast he went into a plant this frame, 0 if into none: for the sound
static var _was: Array[Vector3] = []
static var _drag := Vector2.ZERO
static var _drag_v := Vector2.ZERO

static func start() -> void:
	cells = {}
	by = {}
	moving = []
	_was = []
	_drag = Vector2.ZERO
	_drag_v = Vector2.ZERO

static func add(g: int, rids: Array[RID], at: Transform3D, box: AABB) -> void:
	var p := Plant.new()
	p.rids = rids
	p.at = Vector2(at.origin.x, at.origin.z)
	p.y = at.origin.y
	var k := at.basis.get_scale().y
	p.wide = maxf(box.size.x, box.size.z) * 0.5 * k
	p.tall = maxf(0.2, box.end.y * k)
	var c := Vector2i(floori(p.at.x / CELL), floori(p.at.y / CELL))
	if not cells.has(c): cells[c] = []
	cells[c].append(p)
	by[g] = p

static func drop(g: int) -> void:
	var p: Plant = by.get(g)
	if p == null: return
	by.erase(g)
	cells[Vector2i(floori(p.at.x / CELL), floori(p.at.y / CELL))].erase(p)
	moving.erase(p)

## who: the feet of those who walk, the hero's first.
static func tick(dt: float, who: Array[Vector3]) -> void:
	rustled = 0.0
	if dt <= 0.0: return
	var touched := {}
	var his := Vector2.ZERO
	for i in who.size():
		var v := Vector2.ZERO
		if i < _was.size() and who[i].distance_to(_was[i]) < 2.0: v = Vector2(who[i].x - _was[i].x, who[i].z - _was[i].z) / dt
		if i == 0: his = v
		_touch(who[i], v, touched)
	_was = who.duplicate()
	for p: Plant in touched:
		if not p in moving:
			moving.append(p)
			rustled = maxf(rustled, his.length())
	for i in range(moving.size() - 1, -1, -1):
		var p := moving[i]
		var to: Vector2 = touched.get(p, Vector2.ZERO)
		var on: bool = touched.has(p)
		var w := 13.0 if on else 8.5 + 2.5 / p.tall      # held aside while he is in it; let go, it swings back past the middle a few times
		p.speed += ((to - p.bend) * w * w - p.speed * 2.0 * (0.8 if on else 0.17) * w) * dt
		p.bend = (p.bend + p.speed * dt).limit_length(MOST)
		p.part += ((1.0 if on else 0.0) - p.part) * minf(1.0, dt * (9.0 if on else 4.0))
		var done := not on and p.bend.length() < 0.004 and p.speed.length() < 0.03 and p.part < 0.01
		var q := Vector4.ZERO if done else Vector4(p.bend.x, p.bend.y, p.part, p.way)
		for r in p.rids: RenderingServer.instance_geometry_set_shader_parameter(r, "push", q)
		if done: moving.remove_at(i)
	# the low branches of the trees are drawn along by him, and spring back
	_drag_v += ((his.limit_length(4.0) * 0.055 - _drag) * 90.0 - _drag_v * 7.0) * dt
	_drag += _drag_v * dt
	Shade.put("uDrag", _drag)

static func _touch(at: Vector3, v: Vector2, into: Dictionary) -> void:
	var c := Vector2i(floori(at.x / CELL), floori(at.z / CELL))
	var here := Vector2(at.x, at.z)
	for i in range(-1, 2):
		for j in range(-1, 2):
			for p: Plant in cells.get(c + Vector2i(i, j), []):
				var d := here - p.at
				var l := d.length()
				var reach := p.wide + 0.22
				if l > reach or absf(at.y - p.y) > p.tall + 0.4: continue
				var deep := smoothstep(0.0, 0.55, reach - l)
				var go := minf(1.0, v.length() / 2.2)
				if go > 0.2 and p.part < 0.3: p.way = atan2(v.y, v.x)
				var off := -d / maxf(l, 0.12) * minf(1.0, l / 0.35)
				into[p] = into.get(p, Vector2.ZERO) + (off * 0.30 + v.normalized() * 0.34 * go) * deep
