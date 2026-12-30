class_name Drops
extends Node3D
## What springs out of a body for him: weapons, armour, trinkets, bags, mounts ("with a flashy glow thats their rarity. So that you get surprised and happy when it happens.", Robin). Everything else stays on the body (Curt's Mob.gift).
## The body falls, a beat, the piece springs out in an arc and tumbles, touches down, bounces, rises a little and turns slowly in its light with its name over it. The rarer, the higher and the slower (ARC).
## He takes it by walking onto it, with E, with F when there is nobody to strike, or by a click. Bag full: it stays and says so. Rare and better come after him when he is AWAY; what lies is kept with the save. Owner: Neil.
##   Drops.lay(at, items, boss)      out of a body there; a boss's burst out one after the other in a ring, the best last and on his side
##   Drops.near() -> {"id", "name", "do", "at", "item", "rarity"}   what he can take where he stands, or {}
##   Drops.some("epic", 3) -> items  for tests and the word `drop`;      Drops.shows = ["common", "rare"]: the next bodies give one of these each (Try.bat)

const ARC := [[1.2, 0.62], [1.7, 0.74], [2.5, 0.94], [3.4, 1.18], [4.8, 1.60]]      ## how high it goes and how long it takes, common to legendary
const BEAT := 0.22                         ## the body lies, and then
const HUSH := 0.5                          ## so much longer nothing stirs before a legendary one
const NEXT := 0.34                         ## between two of a boss's
const TREAD := 0.95                        ## so near he has walked onto it
const REACH := 2.8                         ## E, F
const CLICK := 9.0                         ## and by a click
const SEEN := 0.55                         ## so long it has lain before he takes it by standing there: it wants to be seen
const AWAY := 80.0
const LIES := 600.0                        ## seconds an ordinary one lies there; a rare one for ever
const LARGE := 1.3               ## so much larger on the ground than in his hand,
const FLIES := 1.0               ## and how brightly it shines by itself in the air and as it lies
const LIES_ := 0.35
const TAG := 26.0                          ## its name is read from here

static var it: Drops
static var list: Array[Piece] = []
static var shows: Array = []
static var _dice := RandomNumberGenerator.new()
static var _beat := 0.0
static var _n := 0

class Piece:
	var id := 0
	var item := {}
	var rank := 0
	var from := Vector3.ZERO
	var to := Vector3.ZERO                 ## where it lies: the floor there
	var t := 0.0                           ## since it sprang; under nought it is still in the body
	var of := 1.0
	var high := 1.0
	var lain := -1.0                       ## seconds it has lain; under nought: not yet
	var age := 0.0
	var waited := 0.0
	var his := false                       ## there is no place for it here: it flies to him
	var full := false                      ## he has been told that his bags are full
	var told := false                      ## a mark on the map says where it was left
	var node: Node3D                       ## where it is
	var body: Node3D                       ## the thing itself, its middle at the node
	var half := Vector3.ONE * 0.3
	var lit: Array[MeshInstance3D] = []      ## what shines of it
	var tilt := 0.0
	var axis := Vector3.RIGHT
	var down := 0                          ## how often it has touched the ground
	var glow: Fx.Handle
	var flies: Fx.Handle
	var shown := 0.0
	func colour() -> Color: return Items.colour(item)

static func start(main: Node3D) -> void:
	it = Drops.new()
	it.name = "Drops"
	main.add_child(it)
	list = []
	shows = []
	var glass := CanvasLayer.new()
	glass.layer = 5
	it.add_child(glass)
	_names = Names.new()
	_names.set_anchors_preset(Control.PRESET_FULL_RECT)
	_names.mouse_filter = Control.MOUSE_FILTER_IGNORE
	glass.add_child(_names)
	_dice.randomize()
	Save.keep("drops", _give, _take)

static func _give() -> Dictionary: return {"lie": list.map(func(q: Piece) -> Dictionary: return {"item": Items.thin(q.item), "at": q.to, "age": q.age})}
static func _take(d: Dictionary) -> void:
	clear()
	for s: Dictionary in d.get("lie", []):
		var i := Items.whole(s.item)
		if i.is_empty(): continue
		var q := _piece(i)
		q.to = s.at
		q.to.y = _floor(s.at.x, s.at.z, s.at.y)
		q.from = q.to
		q.age = s.get("age", 0.0)
		q.t = 99.0
		q.lain = SEEN
		list.append(q)

static func clear() -> void:
	for q in list: _drop(q)
	list.clear()

## Whether a name on the glass would lie on that of a piece, or whoever it belongs to stands beside one: then he steps aside with it.
static func covers(at: Vector3, r: Rect2) -> bool:
	for q in list: if q.lain >= 0.0 and Vector2(at.x - q.to.x, at.z - q.to.z).length() < 2.0: return true
	for k: Variant in _tag_at: if (_tag_at[k] as Rect2).intersects(r): return true
	return false

## Whether it springs out, or stays on the body.
static func belongs(i: Dictionary) -> bool: return Items.flies(i)

# ---------------------------------------------------------------- out of the body

## r, tall: how large the body is; wait: until it lies.
static func lay(at: Vector3, items: Array, boss := false, r := 0.6, tall := 1.4, wait := 0.45) -> void:
	var l: Array = items.map(func(q: Dictionary) -> Dictionary: return q.item if q.has("item") else q).filter(belongs)
	if shows and not boss: l.append_array(some(shows.pop_front(), 1))
	if l.is_empty() or it == null: return
	l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return Items.RARITY.find(a.rarity) < Items.RARITY.find(b.rarity))
	var h := Hero.it.at
	var way := atan2(h.x - at.x, h.z - at.z) if Vector2(h.x - at.x, h.z - at.z).length() > 0.8 else Main.it.view.yaw + PI
	var side := 1.0 if _dice.randf() < 0.5 else -1.0
	var when := wait + BEAT
	for i in l.size():
		var q := _piece(l[i])
		var k := l.size() - 1 - i                    # nought is the best
		var a := way + (TAU * k / l.size() if boss else side * (0.75 + 1.1 * floorf(k / 2.0)) * (1.0 if k % 2 == 0 else -1.0))
		if q.rank == 4: when += HUSH
		elif boss and k == 0 and i > 0: when += NEXT
		q.from = at + Vector3(0, clampf(tall * 0.35, 0.35, 2.4), 0)
		var p: Variant = _place(at, a, r + (2.6 if boss else 1.35))
		q.his = p == null
		q.to = p if p != null else h
		q.t = -when
		when += NEXT
		q.axis = Vector3(_dice.randf_range(-1.0, 1.0), _dice.randf_range(-0.3, 0.3), _dice.randf_range(-1.0, 1.0)).normalized()
		_ahead(q)
		list.append(q)
		if q.rank >= 3: Fx.light(q.from, q.colour(), 1.4 + q.rank, 7.0, -q.t + 0.15)      # something wakes in there

static func _piece(i: Dictionary) -> Piece:
	var q := Piece.new()
	_n += 1
	q.id = _n
	q.item = i
	q.rank = maxi(0, Items.RARITY.find(i.rarity))
	q.high = ARC[q.rank][0]
	q.of = ARC[q.rank][1]
	return q

static func _floor(x: float, z: float, y: float) -> float: return World.floor_at(x, z, y + 0.9)

## A place for it by the body, the way it is meant to go first, then further round and further off; null: there is none, all water and walls.
static func _place(at: Vector3, a: float, r: float) -> Variant:
	var base := _floor(at.x, at.z, at.y)
	_green = _bushes(at, r + 5.0)
	for strict: int in [2, 1, 0]:
		for far: float in [0.0, 0.7, 1.7, 3.2] if strict == 2 else [0.0, 0.7, 1.7, 3.2, 5.0, 7.5, 10.0, 13.0]:
			for i in 13:
				var b := a + (i + 1) / 2 * 0.48 * (1.0 if i % 2 else -1.0)
				var p := Vector3(at.x + sin(b) * (r + far), base, at.z + cos(b) * (r + far))
				p.y = _floor(p.x, p.z, base)
				if _fits(p, at, base, strict): return p
	return null

static func _fits(p: Vector3, at: Vector3, base: float, strict: int) -> bool:
	if absf(p.y - base) > 1.2 + 0.25 * Vector2(p.x - at.x, p.z - at.z).length() or World.water(p.x, p.z) - p.y > 0.3: return false
	if World.push(p, 0.45).distance_squared_to(p) > 0.0004: return false
	for d: Vector2 in [Vector2(0.45, 0), Vector2(-0.45, 0), Vector2(0, 0.45), Vector2(0, -0.45)]: if absf(_floor(p.x + d.x, p.z + d.y, p.y) - p.y) > 0.45: return false
	if strict == 0: return Vector2(p.x - Hero.it.at.x, p.z - Hero.it.at.z).length() < 40.0
	if Vector2(p.x - Hero.it.at.x, p.z - Hero.it.at.z).length() < 1.6: return false      # not into his arms: he goes and takes it
	for q in list: if Vector2(p.x - q.to.x, p.z - q.to.z).length() < 1.5: return false
	if strict == 2: for g in _green: if Vector2(p.x - g.x, p.z - g.y).length() < g.z + 0.3: return false      # it is to be seen: not in a bush
	if World.clear(Vector3(at.x, base + 1.0, at.z), p + Vector3(0, 0.7, 0), true) < 0.999: return false
	var n := maxi(2, ceili(Vector2(p.x - at.x, p.z - at.z).length() / 0.5))      # and he can walk there from the body
	var y := base
	for i in range(1, n + 1):
		var g := lerpf(at.x, p.x, float(i) / n)
		var k := lerpf(at.z, p.z, float(i) / n)
		var f := _floor(g, k, y)
		if absf(f - y) > 0.6 or World.water(g, k) - f > 0.9: return false
		y = f
	return true

static var _green: Array[Vector3] = []

## What grows by the body as high as a piece lies, and hides it: x, z and how far it reaches.
static func _bushes(at: Vector3, r: float) -> Array[Vector3]:
	var o: Array[Vector3] = []
	if Plants.it == null: return o
	var keys := {}
	for d: Vector2 in [Vector2(r, r), Vector2(-r, r), Vector2(r, -r), Vector2(-r, -r)]: keys["%d_%d" % [floori((at.x + d.x - Land.x0) / Plants.B), floori((at.z + d.y - Land.x0) / Plants.B)]] = true
	for k in Plants.kinds:
		if k.tall < 0.5 or k.tall > 3.2: continue
		for b: String in keys:
			if not k.first.has(b): continue
			var P: PackedFloat32Array = k.first[b]
			for u in range(0, P.size(), 16): if absf(P[u + 3] - at.x) < r and absf(P[u + 11] - at.z) < r and P[u + 15] * k.tall > 0.45: o.append(Vector3(P[u + 3], P[u + 11], k.wide * 0.5 * P[u + 15]))
	return o

# ---------------------------------------------------------------- one frame

static func tick(dt: float) -> void:
	if list.is_empty():
		if _names.l: _tags(dt)
		return
	var h := Hero.it
	_beat += dt
	var looks := _beat > 1.0
	if looks: _beat = 0.0
	for q: Piece in list.duplicate():
		q.age += dt
		if q.lain < 0.0:
			_goes(q, dt)
			continue
		q.lain += dt
		var off := Vector2(q.to.x - h.at.x, q.to.z - h.at.z).length()
		_lies(q, dt, off)
		if h.down: continue
		if off > REACH: q.full = false
		elif off < TREAD and q.lain > SEEN and absf(h.at.y - q.to.y) < 1.9 and not q.full: take(q)
		if looks and off > AWAY: _left(q)
		elif looks and q.rank < 2 and q.age > LIES and off > 12.0: _gone(q)
	_tags(dt)
	var n := near()
	if n and h.v.length() < 0.5 and Folk.near().is_empty() and Ui.panel == "" and not Combat.hero.cast and not Combat.hero.in_fight: Ui.prompt(str(n.do))

## He has gone on: a rare one comes after him as soon as there is room for it; what is ordinary goes in time.
static func _left(q: Piece) -> void:
	if q.rank < 2:
		if q.age > LIES * 0.25: _gone(q)
		return
	if Sheet.give(q.item): return _gone(q)
	if q.told: return
	q.told = true
	Ui.mark("drop %d" % q.id, q.to, "star", str(q.item.name))
	Ui.say("Your bags are full. %s lies where it fell" % q.item.name)

static func _gone(q: Piece) -> void:
	list.erase(q)
	_drop(q)

static func _drop(q: Piece) -> void:
	for f: Fx.Handle in [q.glow, q.flies]: if f: f.stop()
	if q.told: Ui.mark("drop %d" % q.id)
	if q.node and is_instance_valid(q.node): q.node.queue_free()
	q.node = null

## In the air, in three hops: the great one, and two small ones as it comes down.
static func _goes(q: Piece, dt: float) -> void:
	if q.t < 0.0 and q.t + dt >= 0.0:
		if not _read(q) and q.waited < 2.0:      # it is still being read: rather a breath later than a hitch
			q.waited += dt
			return
		_springs(q)
	q.t += dt
	if q.t < 0.0: return
	if q.node == null: _springs(q)
	var to := Hero.it.at + Vector3(0, 0.9, 0) if q.his else q.to
	var hop := 0.26 + 0.03 * q.rank
	var a := q.from.lerp(q.to, 0.80)
	var b := q.from.lerp(q.to, 0.95)
	a.y = _floor(a.x, a.z, q.to.y)
	b.y = _floor(b.x, b.z, q.to.y)
	var up := Vector3(0, minf(q.half.x, q.half.y) + 0.06, 0)
	var p := to
	if q.his: p = _hop(q.from, to, q.high, q.t / q.of)
	elif q.t < q.of: p = _hop(q.from, a + up, q.high, q.t / q.of)
	elif q.t < q.of + hop: p = _hop(a + up, b + up, 0.24 + 0.05 * q.rank, (q.t - q.of) / hop)
	else: p = _hop(b + up, q.to + up, 0.07, minf(1.0, (q.t - q.of - hop) / 0.16))
	q.node.position = p
	var w := clampf(q.t / q.of, 0.0, 1.0)
	q.node.scale = Vector3.ONE * (0.75 + 0.63 * smoothstep(0.0, 0.25, w) - 0.38 * smoothstep(0.6, 1.0, w))      # larger in the air: his eye is far off
	_lights(q, lerpf(FLIES, LIES_, smoothstep(0.7, 1.0, w)))
	if q.flies and q.flies.one: q.flies.move(p)
	var all := q.of + hop + 0.16
	var u := clampf(q.t / all, 0.0, 1.0)
	q.body.transform = Transform3D(Basis(q.axis, TAU * (1.0 + 0.5 * q.rank) * (1.0 - u) * (1.0 - 0.35 * u)) * Basis(Vector3.BACK, q.tilt * u), Vector3.ZERO)
	if q.his:
		if q.t >= q.of:
			q.to = Hero.it.at
			if not take(q): q.lain = 0.0      # nowhere to lie and no room: it floats beside him
		return
	var down := 0 if q.t < q.of else 1 if q.t < q.of + hop else 2
	if down > q.down:
		q.down = down
		_touches(q, a if down == 1 else b, down)
	if q.t >= all:
		q.lain = 0.0
		q.node.position = q.to + up

static func _hop(a: Vector3, b: Vector3, high: float, u: float) -> Vector3:
	u = clampf(u, 0.0, 1.0)
	return a.lerp(b, u) + Vector3(0, 4.0 * high * u * (1.0 - u), 0)

static func _springs(q: Piece) -> void:
	_figure(q)
	q.node.position = q.from
	_sound("drop_" + str(q.item.rarity), "loot_" + str(q.item.rarity), q.from, 1.0, 0.84)
	q.flies = Fx.play("drop_fly", {"from": q.from, "to": q.to, "t": q.of, "high": q.high, "rarity": q.rank, "colour": q.colour(), "node": q.node})
	Fx.light(q.from, q.colour(), 2.0 + 1.6 * q.rank, 5.0 + 2.0 * q.rank, 0.35 + 0.1 * q.rank)

static func _touches(q: Piece, p: Vector3, n: int) -> void:
	if n == 1:
		_sound("drop_land", "drop", p, 0.8, 1.05 - 0.04 * q.rank)
		Bits.cloud(p, 0.22)
		if q.rank: Bits.burst("star", p + Vector3(0, 0.15, 0), 2 + 4 * q.rank, 0.2, 0.7 + 0.12 * q.rank)
		_shines(q)

static func _shines(q: Piece) -> void: q.glow = Fx.play("loot_glow", {"at": q.to + Vector3(0, 0.04, 0), "r": 0.5, "rarity": q.rank, "colour": q.colour(), "scale": 1.0 + q.rank * 0.2})

static func _sound(n: String, or_: String, at: Vector3, loud: float, pitch: float) -> void:
	if Snd.has(n) or not Snd.here() or not Snd.has(or_): Snd.at(n, at, loud, 1.0)
	else: Snd.at(or_, at, loud, pitch)

## It hangs a hand's breadth over the ground and turns.
static func _lies(q: Piece, dt: float, off: float) -> void:
	if off > 90.0:
		if q.node: q.node.visible = false
		if q.glow: q.glow.stop()
		q.glow = null
		return
	if q.node == null:
		if not _read(q): return
		_figure(q)
	if q.glow == null or q.glow.one == null or q.glow.one.gone: _shines(q)
	q.node.visible = true
	var rise := smoothstep(0.0, 0.7, q.lain)
	var low := minf(q.half.x, q.half.y) + 0.06
	var stands := absf(q.half.y * cos(q.tilt)) + absf(q.half.x * sin(q.tilt)) + 0.16
	q.node.position = q.to + Vector3(0, lerpf(low, stands, rise) + 0.035 * sin(q.age * 2.1) * rise, 0)
	q.body.transform = Transform3D(Basis(Vector3.UP, 1.15 * maxf(0.0, q.lain - 0.2)) * Basis(Vector3.BACK, q.tilt), Vector3.ZERO)

# ---------------------------------------------------------------- he takes it

static func take(q: Piece) -> bool:
	if not Sheet.give(q.item):
		if not q.full: Bus.it.refused.emit("Your bags are full")
		q.full = true
		return false
	list.erase(q)
	var p := q.node.position if q.node else q.to
	Fx.play("drop_taken", {"at": p, "rarity": q.rank, "colour": q.colour()})
	if q.node:
		it.remove_child(q.node)
		Bits.to_him(q.node, p)
		q.node = null
	_drop(q)
	return true

static func _nearest(r := REACH) -> Piece:
	var best: Piece = null
	var h := Hero.it.at
	for q in list:
		if q.lain < 0.0 or absf(h.y - q.to.y) > 2.4: continue
		var d := Vector2(q.to.x - h.x, q.to.z - h.z).length()
		if d >= r: continue
		r = d
		best = q
	return best

static func near() -> Dictionary:
	var q := _nearest()
	return {} if q == null else {"id": "drop %d" % q.id, "name": q.item.name, "do": "Take %s" % q.item.name, "at": q.to, "item": q.item, "rarity": q.item.rarity}

## E, and F when there is nobody to strike: true if there was something.
static func take_near() -> bool:
	var q := _nearest()
	if q:
		q.full = false
		take(q)
	return q != null

## The piece under the pointer: the thing itself or its name.
static func under(mouse: Vector2) -> Piece:
	var c := View.cam
	var o := c.project_ray_origin(mouse)
	var d := c.project_ray_normal(mouse)
	var best: Piece = null
	var least := INF
	for q in list:
		if q.lain < 0.0 or q.node == null: continue
		var p := q.node.position - o
		var k := p.dot(d)
		if k < 0.5 or k > 60.0 or k >= least: continue
		if (p - d * k).length() < maxf(0.45, q.half.length() * 0.7) + 0.006 * k or _tag_at.get(q.id, Rect2()).has_point(mouse):
			least = k
			best = q
	return best

## A click on it: it comes to him, if it is not too far. Gives why not, or "".
static func click(q: Piece) -> String:
	if Vector2(q.to.x - Hero.it.at.x, q.to.z - Hero.it.at.z).length() > CLICK: return "Too far away"
	q.full = false
	take(q)
	return ""

# ---------------------------------------------------------------- its name

static var _tag_at := {}                   ## piece -> where its name stands on the glass
static var _names: Names

## Written as every other name in the world is (Glenn's UiLook), under his boards.
class Names extends Control:
	var l := []                            ## [words, where, size, colour, where the arrow stands when it is better than what he wears]
	func _draw() -> void:
		for q: Array in l:
			UiLook.write(self, q[0], q[1], q[2], q[3], UiLook.strong, 0.5, 3.0)
			if q[4] is Vector2: UiCells.arrow(self, q[4], q[2] * 0.56, q[3].a)

## The nearest first; one that would lie on another's goes up over it. What a boss says is read before any of them: a name goes over or under his words, whichever is nearer.
static func _tags(dt: float) -> void:
	_tag_at.clear()
	_names.l = []
	var hide := Ui.pauses() or Ui.shown.has("map") or Ui.it.hud.unseen
	var c := View.cam
	var l := list.filter(func(q: Piece) -> bool: return q.lain >= 0.0 and q.node != null)
	l.sort_custom(func(a: Piece, b: Piece) -> bool: return a.node.position.distance_squared_to(c.global_position) < b.node.position.distance_squared_to(c.global_position))
	var words := Ui.it.hud.words_now()
	var took: Array[Rect2] = []
	if words.has_area(): took.append(words)
	for q: Piece in l:
		q.shown = move_toward(q.shown, 1.0 if not hide and q.to.distance_to(Hero.it.at) < TAG * (1.0 if q.rank < 3 else 1.6) else 0.0, dt * 4.0)
		if q.shown <= 0.0: continue
		var p: Variant = UiHud.on_glass(q.node.position + Vector3(0, q.half.y + 0.24, 0))
		if p == null: continue
		var size := 16 + q.rank
		var up := UiBagTools.better(q.item)
		var w := UiLook.wide(str(q.item.name), size, UiLook.strong) + (size * 1.4 if up else 0.0)
		var r := Rect2((p as Vector2) - Vector2(w * 0.5 + 5.0, size), Vector2(w + 10.0, size + 6.0))
		if r.intersects(words) and r.get_center().y > words.get_center().y and Sheet.cls != "magician":      # under them, if nothing is there; hers are the charges and what she casts
			var low := Rect2(Vector2(r.position.x, words.end.y + 1.0), r.size)
			if not took.any(func(o: Rect2) -> bool: return o.intersects(low)): r = low
		var i := 0
		while i < took.size():      # up over whichever it would lie on, and from there all of them are asked again
			if took[i].intersects(r):
				r.position.y = took[i].position.y - r.size.y - 0.5
				i = -1
			i += 1
		took.append(r)
		_tag_at[q.id] = r
		if r.has_point(Main.it.hands.mouse): size += 2
		_names.l.append([str(q.item.name), Vector2(r.get_center().x + (size * 0.7 if up else 0.0), r.end.y - 6.0).round(), size, Color(q.colour().lightened(0.22), q.shown), Vector2(r.position.x + size * 0.55, r.end.y - 5.0 - size * 0.36) if up else null])
	_names.queue_redraw()

# ---------------------------------------------------------------- the thing itself

## Read beside the game while the body falls.
static func _file(q: Piece) -> String:
	var i := q.item
	if i.slot in ["weapon", "offhand"]:
		for t in range(int(str(i.model).right(2)), -1, -1): if Models.has("weapons/%s_%02d" % [str(i.model).left(-3), t]): return "weapons/%s_%02d" % [str(i.model).left(-3), t]
	elif i.kind == "armour":
		for t in range(int(str(i.model).right(2)), -1, -1): if Models.has("armor/%s_%02d" % [str(i.model).left(-3), t]): return "armor/%s_%02d" % [str(i.model).left(-3), t]
	return ""
static func _ahead(q: Piece) -> void:
	var f := _file(q)
	if f: Models.ahead(f)
static func _read(q: Piece) -> bool:
	var f := _file(q)
	return f == "" or Models.ready(f)

static func _figure(q: Piece) -> void:
	q.node = Node3D.new()
	q.body = Node3D.new()
	q.node.add_child(q.body)
	var i := q.item
	var m: Node3D = null
	var size := Vector2(0.85, 1.2)              # no smaller, no larger than this at its longest
	if i.slot in ["weapon", "offhand"]:
		m = Hero.arm(str(i.model))
		size = Vector2(1.0, 1.9)
		q.tilt = 0.0 if i.kind in ["shield", "orb"] else 0.42
	elif i.kind == "armour":
		var g := _garment(str(i.model), str(i.slot))
		if g:
			m = MeshInstance3D.new()
			(m as MeshInstance3D).mesh = g
			(m as MeshInstance3D).material_override = Fig.material()
	var b := _box(m) if m else AABB()
	var coin := b.size.length() < 0.05
	if coin:
		if m: m.free()
		m = _disc(i)
		b = AABB(Vector3(-0.4, -0.4, -0.03), Vector3(0.8, 0.8, 0.06))
	var long := maxf(b.size.x, maxf(b.size.y, b.size.z))
	var k := clampf(long, size.x, size.y) / long
	k *= LARGE
	m.scale *= k
	m.position = m.position * k - b.get_center() * k
	q.half = b.size * 0.5 * k
	if not coin: _shone(q, m)
	q.body.add_child(m)
	it.add_child(q.node)

static var _coats: Array[ShaderMaterial] = [null, null, null, null, null]

## Its own light, in its own colour. A coin has its rim and wants none.
static func _shone(q: Piece, m: Node3D) -> void:
	q.lit.clear()
	if _coats[q.rank] == null:
		_coats[q.rank] = ShaderMaterial.new()
		_coats[q.rank].shader = load("res://shaders/ownlight.gdshader")
		_coats[q.rank].set_shader_parameter("hue", q.colour())
	for g: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false) + ([m] if m is MeshInstance3D else []):
		g.material_overlay = _coats[q.rank]
		q.lit.append(g)
	_lights(q, LIES_)

static func _lights(q: Piece, much: float) -> void: for g in q.lit: g.set_instance_shader_parameter("much", much)

static func _box(n: Node3D) -> AABB:
	var o := AABB()
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false) + ([n] if n is MeshInstance3D else []):
		if m.mesh == null: continue
		var T := Transform3D.IDENTITY
		var p: Node = m
		while p and p is Node3D:
			T = (p as Node3D).transform * T
			if p == n: break
			p = p.get_parent()
		var b := T * m.mesh.get_aabb()
		o = b if o.size == Vector3.ZERO else o.merge(b)
	return o

static var _garments := {}

## A piece of armour by itself, as nobody wears it: out of his (or her) suit, without bones. What comes in twos (gloves, boots, shoulders) is laid side by side; gloves stand with their fingers up.
static func _garment(model: String, slot: String) -> Mesh:
	var x := Heard.sex()
	var key := "%s %s %s" % [model, slot, x]
	if _garments.has(key): return _garments[key]
	var f := Hero._piece(model, "%s_%s" % [slot, x])
	var from: Mesh = Fig.src(f).meshes["%s_%s" % [slot, x]] if f else null
	_garments[key] = _apart(from, slot) if from else null
	return _garments[key]

static func _apart(from: Mesh, slot: String) -> Mesh:
	var two := slot in ["hands", "feet", "shoulders"]
	var turn := PI * 0.5 if slot == "hands" else 0.0
	var L := Basis(Vector3.BACK, turn)
	var R := Basis(Vector3.BACK, -turn)
	var box := [AABB(), AABB()]
	var has := [false, false]
	var all := []
	for s in from.get_surface_count():
		var A := from.surface_get_arrays(s)
		all.append(A)
		if not two: continue
		for v: Vector3 in A[Mesh.ARRAY_VERTEX]:
			var i := 0 if v.x > 0.0 else 1
			var w := (L if i == 0 else R) * v
			box[i] = box[i].expand(w) if has[i] else AABB(w, Vector3.ZERO)
			has[i] = true
	var off := [Vector3.ZERO, Vector3.ZERO]
	if two:
		var gap: float = 0.03 if slot != "shoulders" else 0.10
		for i in 2: off[i] = Vector3((box[i].size.x * 0.5 + gap) * (1.0 if i == 0 else -1.0), 0, 0) - box[i].get_center()
	var o := ArrayMesh.new()
	for s in all.size():
		var A: Array = all[s]
		A[Mesh.ARRAY_BONES] = null
		A[Mesh.ARRAY_WEIGHTS] = null
		if two:
			var V: PackedVector3Array = A[Mesh.ARRAY_VERTEX]
			var N: PackedVector3Array = A[Mesh.ARRAY_NORMAL]
			for k in V.size():
				var i := 0 if V[k].x > 0.0 else 1
				var B := L if i == 0 else R
				V[k] = B * V[k] + off[i]
				if N: N[k] = B * N[k]
			A[Mesh.ARRAY_VERTEX] = V
			A[Mesh.ARRAY_NORMAL] = N
			A[Mesh.ARRAY_TANGENT] = null
		var custom := 0
		for c in 4: custom |= from.surface_get_format(s) & (Mesh.ARRAY_FORMAT_CUSTOM_MASK << (Mesh.ARRAY_FORMAT_CUSTOM_BASE + c * Mesh.ARRAY_FORMAT_CUSTOM_BITS))
		o.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A, [], {}, custom)
	return o

## What has no body of its own (a trinket, a bag, a mount): its picture, as a coin with a rim in its colour.
static func _disc(i: Dictionary) -> Node3D:
	var n := Node3D.new()
	var m := MeshInstance3D.new()
	var s := QuadMesh.new()
	s.size = Vector2(0.8, 0.8)
	m.mesh = s
	var M := ShaderMaterial.new()
	M.shader = load("res://shaders/coin.gdshader")
	var pic := Icons.of(str(i.icon))
	var made := Icons.made(str(i.icon))
	M.set_shader_parameter("pic", pic if pic else Icons._sign(made[0]))
	M.set_shader_parameter("painted", 1.0 if pic else 0.0)
	M.set_shader_parameter("ground", made[1])
	M.set_shader_parameter("hue", Items.colour(i))
	m.material_override = M
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	n.add_child(m)
	return n

# ---------------------------------------------------------------- for a test, and to look at

## So many things of that colour, of his level: a weapon first, then armour for both classes, then a trinket.
static func some(rarity: String, n := 1) -> Array:
	var o := []
	var tier := Items.tier_of(Sheet.level)
	var K: Array = Data.table("classes")[Sheet.cls].kinds
	var S := ["chest", "hands", "head", "feet", "shoulders", "legs"]
	var T: Array = Data.table("trinkets").keys().filter(func(t: String) -> bool: return not t.begins_with("_") and Data.table("trinkets")[t].rarity == rarity)
	for i in n:
		if i % 4 == 0: o.append(Items.make("%s_%02d" % [K[_dice.randi() % K.size()], tier], rarity, _dice))
		elif i % 4 == 3 and T: o.append(Items.make(T[_dice.randi() % T.size()]))
		else: o.append(Items.make("%s_%s_%02d" % [Sheet.cls if i % 8 < 4 else "magician" if Sheet.cls == "warrior" else "warrior", S[_dice.randi() % S.size()], tier], rarity, _dice))
	return o
