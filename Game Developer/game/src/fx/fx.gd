class_name Fx
extends Node3D
## Every light, spark, bolt, ring, burst and ghost in the world. Owner: Stan. What there is: data/fx.json and the books in src/fx/book_*.gd. A name that is not there yet draws a decent one of its school and kind, and says so once.
##   var f := Fx.play("m_fireball_cast", {"unit": hero})                    stays with a unit until f.stop()
##   Fx.play("m_fireball_fly", {"from": a, "to": unit, "t": 0.4})           flies; the one who sent it says when it lands (left out: 26 m/s, f.t says how long)
##   Fx.play("m_fireball_hit", {"at": p, "crit": true})
##   Fx.mark("circle", {"at": p, "r": 5.0, "t": 1.8})                       a red shape on the ground that fills until t; follows {"unit": u}; no t: it stands until f.stop()
##       circle  r          ring  r, r0 (its hole)          cone  r, yaw, wide (its whole angle, radians)          line  begins at `at`, `long` along yaw, `wide` broad          own: true  the hero's own, blue: where his Blizzard will fall
## In `o`: at, from, to (Vector3 or Unit), unit, r, t, yaw, school, level (1 to 60: greater ranks look greater), crit, scale, tint, charges.
## What the end of a name says:  _cast gathers in the hands, _loop goes on, _fly a bolt, _hit a burst, _aura a glow about him, _area on the ground, _lie what stays there, _beam from here to there.
## Ids of the mobs (Curt): <mob>_<special> as it lands, _cast {unit} while it is told, _fly {from, to, t}, _lie {at, r, t} what stays on the ground, _beam {from, to}.
## For all of them: mob_spawn mob_die loot_glow {at, colour} elite_aura rare_aura boss_enter boss_act enrage mob_heal mob_shield
## Others: Fx.swing(unit, 0.3, "fire") the band behind his weapon; Fx.arm(unit, "fire") the element on it; Fx.coat(node, "frost") a coat of light over a figure; Fx.ghost(node, "frost") makes one of light.
##
## How it is made: nothing is a node. Each part is an instance on the RenderingServer, taken from a pool, drawn by a shader that knows from its own age where it is; so an effect that stands costs next to nothing.
## All goes by `clock` (fxT in the shaders): when the game stands, the sparks stand.

static var it: Fx
static var gold := 0.0                     ## how far the sky is gone over to the gold of the dawn scene, 0 to 1 (dawn_light); the sky reads it
static var hush := 0.0                     ## how far the light of the world is taken back in it, 0 to 1: at 1 it is as before the first bird
static var gold_to := 0.0
static var hush_to := 0.0
static var floor_: Variant = null          ## a test's own floor: its height; null: the land

class Handle:
	var node: Node3D                       ## none; kept because it was promised
	var one: FxOne
	var t := 0.0                           ## how long it flies or lives
	func stop() -> void:
		if one: one.stop()
	func move(to: Vector3) -> void:
		if one: one.move(to)
	## Turns a mark, a cone of breath, a beam that sweeps: it looks along (sin yaw, cos yaw).
	func turn(yaw: float) -> void:
		if one: one.turn(yaw)
	## A beam from here to there, each frame anew.
	func reach(from: Vector3, to: Vector3) -> void:
		if one: one.reach(from, to)
	## A number of its own that changes while it lasts: how many Static Charges.
	func set_n(n: int) -> void:
		if one: one.set_n(n)

const MOTES := 6144
const TRAILS := 40
const POINTS := 32
const LAMPS := 12
const MOST := 140                          ## so many effects at once; then the oldest that is only for show ends
## What a part is drawn with: its shader, when it is drawn among the see-through things.
const LOOKS := {"ground": ["ground", 1], "front": ["front", 1], "ground2": ["ground", 2], "low": ["flare", 2], "smoke": ["swarm", 3], "shell": ["shell", 4], "flame": ["flame", 5], "swarm": ["swarm", 6], "flare": ["flare", 6], "beam": ["beam", 6], "storm": ["storm", 6], "slash": ["slash", 7], "bird": ["bird", 6],
	"bolt": ["bolt", 8], "ice": ["ice", 0], "glass": ["glass", 3], "rock": ["rock", 0], "mark": ["mark", 30], "ring": ["ring", 31]}
const TEX := {"noise": "noise", "sprites": "sprites", "runes_a": "runes_a", "runes_b": "runes_b", "masks": "ground", "streak": "streak"}
const SHADES := ["ground", "front", "flare", "swarm", "shell", "flame", "beam", "slash", "storm", "bird", "bolt", "ice", "glass", "rock", "mark", "ring", "edge", "trail", "mote", "skin", "ghost"]

var clock := 1.0
var ones: Array[FxOne] = []
var books: Array[RefCounted] = []
var _where := {}                           ## id -> Callable
var _said := {}
var _mats := {}
var _tex := {}
var _pool := {}
var ring: FxRing                           ## under whoever is chosen, pointed at or to be spoken to
var _all: Array[RID] = []
var _mm: RID
var _mi: RID
var _next := 0
var _trails: Array[Dictionary] = []
var _lamps: Array[OmniLight3D] = []
var _lit: Array[Dictionary] = []           ## {"at", "c", "e", "r", "born", "t" (0 stays), "over", "one", "on", "off", "n"}
var _scenario: RID
var made := 0                              ## parts made so far, for the tests

# ---------------------------------------------------------------- what others call

static func play(id: String, o := {}) -> Handle:
	var h := Handle.new()
	if it == null: return h
	h.one = it._play(id, o)
	h.t = h.one.flight if h.one else 0.0
	return h

static func mark(shape: String, o := {}) -> Handle:
	var h := Handle.new()
	if it == null: return h
	h.one = FxOne.new(it, "mark_" + shape, o, {"school": "own" if o.get("own", false) else "danger"})
	h.one.mark(shape, o)
	it.ones.append(h.one)
	h.t = float(o.get("t", 0.0))
	return h

## A lamp for a moment.
static func light(at: Vector3, colour: Color, energy := 2.0, r := 8.0, t := 0.3) -> void:
	if it: it._lit.append({"at": at, "c": colour, "e": energy, "r": r, "born": it.clock, "t": t, "over": INF, "n": randf()})

static func swing(unit: Unit, t := 0.3, school := "physical", o := {}) -> Handle: return play("swing", {"unit": unit, "t": t, "school": school}.merged(o))
static func arm(unit: Unit, school: String, o := {}) -> Handle: return play("elem_" + {"fire": "flaming", "frost": "frozen", "thunder": "thundering"}.get(school, "flaming"), {"unit": unit, "school": school}.merged(o))

## A coat of light over a whole figure: `Fx.coat(unit.node, "frost", 3.0)`; 0 s: until uncoat(node).
static func coat(node: Node, school: String, t := 0.0, thick := 0.35, grow := 0.02) -> void: if it: it._coat(node, school, t, thick, grow)
static func uncoat(node: Node) -> void: if it: it._uncoat(node)
## A figure of light: every mesh under the node is drawn as a ghost from now on.
static func ghost(node: Node, school := "ghost", foot := NAN) -> ShaderMaterial: return it._ghost(node, school, foot) if it else null

## Names there are, for the gallery and for whoever looks.
static func ids() -> Array:
	var l: Array = Data.table("fx").rows.keys()
	for k: String in it._where: if not k in l and not k.begins_with("_"): l.append(k)
	l.sort()
	return l

## One by itself in the game, to look at (the word "fx" of tests and the console): as data/fx.json, show, says it wants to be seen; `p`: where it happens.
static func tried(id: String, p: Vector3) -> Handle:
	var S: Dictionary = Data.table("fx").get("show", {})
	var row: Dictionary = Data.table("fx").rows.get(id, {})
	var d: Dictionary = S.get("@" + str(row.get("do", row.get("like", id))), {}).merged(S.get(id, {}), true)
	var h := Combat.hero
	var foe: Unit = Combat.target
	if foe: p = foe.at
	var o := {"at": p, "level": 30.0, "yaw": atan2(h.at.x - p.x, h.at.z - p.z)}
	var end := id.get_slice("_", id.get_slice_count("_") - 1)
	var mine: bool = id.begins_with("m_") or id.begins_with("w_") or d.get("unit", "") == "me"
	for k: String in d: if not k in ["near", "far", "secs", "stops", "runs", "sweeps", "unit", "at", "from", "to", "yaw", "from_up", "across"]: o[k] = d[k]
	if end in ["cast", "loop", "aura"] or d.has("unit"):
		if mine or foe: o.unit = h if mine else foe
		if o.has("unit"): o.erase("at")
	if end in ["fly", "beam"] or d.has("from") or d.has("from_up") or d.has("across"):
		o.from = h.chest() if mine else p + Vector3(0, float(d.get("from_up", 1.3)), 0)
		o.to = p + Vector3(0, 0.0 if d.has("from_up") else 1.0, 0) if mine or d.has("from_up") else h.chest()
		o.t = d.get("t", 0.8)
	if d.get("at", "") == "chest": o.at = p + Vector3(0, 1.1, 0)
	var f := mark(id.trim_prefix("mark_"), {"r": 5.0, "long": 14.0, "wide": 1.4, "r0": 2.0, "t": 3.0}.merged(o, true)) if id.begins_with("mark_") else play(id, o)
	if f and f.one and f.one.stays: f.one.later(float(d.get("stops", d.get("secs", 4.0))), f.stop)
	return f

static func colours(school: String) -> Array: return it._pal(school)

## A test's own level floor instead of the land; null: the land again.
static func stage(y: Variant) -> void:
	floor_ = y
	if y == null: return it._land()
	var im := Image.create_empty(2, 2, false, Image.FORMAT_RF)
	im.fill(Color(float(y), 0, 0))
	it._tex.land = ImageTexture.create_from_image(im)
	RenderingServer.global_shader_parameter_set("fxH", it._tex.land)

static func ground(x: float, z: float) -> float: return World.height(x, z) if floor_ == null else float(floor_)

# ---------------------------------------------------------------- begin

## Main calls start() before this stands in the tree; what needs the world is made as it comes in.
func start() -> void: name = "Fx"

func _ready() -> void:
	it = self
	floor_ = null
	FxBoard.list.clear()
	gold = 0.0
	hush = 0.0
	gold_to = 0.0
	hush_to = 0.0
	FxMesh.fresh()
	_scenario = get_world_3d().scenario
	_land()
	if not World.on_built.has(_land): World.on_built.append(_land)
	for k: String in TEX: _tex[k] = load("res://world/fx/%s.png" % TEX[k])
	for k: String in LOOKS: _mats[k] = _mat(LOOKS[k][0], LOOKS[k][1])
	_motes()
	ring = FxRing.new(self)
	for i in TRAILS:
		var m := _mat("trail", 6)
		var r := _instance(FxMesh.of("strip60"), m)
		RenderingServer.instance_set_custom_aabb(r, AABB(Vector3(-4000, -600, -4000), Vector3(8000, 2400, 8000)))      # its points are places in the world: a box smaller than the land hides it out there
		_trails.append({"r": r, "m": m, "one": null, "till": 0.0})
	for i in LAMPS:
		var l := OmniLight3D.new()
		l.shadow_enabled = false
		l.visible = false
		l.omni_attenuation = 1.3
		l.light_specular = 0.3
		add_child(l)
		_lamps.append(l)
	books = [FxPlain.new(), FxMage.new(), FxWarrior.new(), FxMobs.new(), FxBosses.new(), FxWorld.new(), FxDawn.new(), FxRide.new()]
	for b in books:
		for m: Dictionary in (b.get_script() as Script).get_script_method_list():
			if not str(m.name).begins_with("_"): _where[m.name] = Callable(b, m.name)
	_warm()
	for q: Array in [[Bus.it.level_up, _level], [Bus.it.quest, _quest], [Bus.it.learned, _learned], [Bus.it.got, _got], [Bus.it.rose, _rose], [Bus.it.made, _made]]: (q[0] as Signal).connect(q[1])

# ---------------------------------------------------------------- the joyful ones, which nobody needs to call: told by Bus

var _quiet := 3.0                          ## before this (clock) nothing is new: a hero is made or loaded
func _joy(id: String, o := {}) -> void:
	if Combat.hero == null or clock < _quiet: return
	for e in ones: if e.id == id and e.t < 0.6: return      # three levels at once are one pillar
	play(id, {"unit": Combat.hero}.merged(o))
func _made() -> void: _quiet = clock + 1.5
func _level(_l: int) -> void: _joy("level_up")
func _quest(_id: String, state: String) -> void: if state == "done": _joy("quest_done")
func _learned(id: String, _rank: int) -> void: _joy("learned", {"school": school_of(id)})
func _got(i: Dictionary, _n: int) -> void: if str(i.get("rarity", "")) in ["epic", "legendary"]: _joy("treasure", {"colour": Items.COLOURS[i.rarity]})
func _rose() -> void: for b in books: if b is FxWorld: (b as FxWorld).rose = clock

func _exit_tree() -> void:
	for r in _all: RenderingServer.free_rid(r)
	_all.clear()
	if _mm.is_valid(): RenderingServer.free_rid(_mm)
	if it == self: it = null

func _mat(shader: String, prio: int) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/fx/%s.gdshader" % shader)
	m.render_priority = prio
	for k: String in TEX: m.set_shader_parameter(k, _tex[k])
	return m

## The land's height as a picture, so that what lies on the ground and what falls on it know where it is without asking us.
func _land() -> void:
	var f := "res://world/land/height.bin"
	var n := 0
	var im: Image
	var b := Vector4()
	if FileAccess.file_exists(f):
		var d := FileAccess.get_file_as_bytes(f)
		n = roundi(sqrt(d.size() / 4.0))
		im = Image.create_from_data(n, n, false, Image.FORMAT_RF, d)
		var size := (n - 1) * 2.0
		b = Vector4(-size / 2.0 - 1.0, -size / 2.0 - 1.0, 1.0 / (size + 2.0), 1.0 / (size + 2.0))
		if absf(World.height(20.0, 1080.0) - im.get_pixel((20 + int(size / 2.0)) / 2, (1080 + int(size / 2.0)) / 2).r) > 1.5: im = null      # another land than that one stands here
	if im == null:
		n = 257
		im = Image.create_empty(n, n, false, Image.FORMAT_RF)
		var step := 2.0
		for j in n: for i in n: im.set_pixel(i, j, Color(World.height((i - 128) * step, (j - 128) * step), 0, 0))
		b = Vector4(-128.5 * step, -128.5 * step, 1.0 / (n * step), 1.0 / (n * step))
	_tex.land = ImageTexture.create_from_image(im)
	RenderingServer.global_shader_parameter_set("fxH", _tex.land)
	RenderingServer.global_shader_parameter_set("fxHB", b)

func _motes() -> void:
	_mm = RenderingServer.multimesh_create()
	RenderingServer.multimesh_allocate_data(_mm, MOTES, RenderingServer.MULTIMESH_TRANSFORM_3D, true, true)
	RenderingServer.multimesh_set_mesh(_mm, FxMesh.of("quad"))
	for i in MOTES: RenderingServer.multimesh_instance_set_transform(_mm, i, Transform3D(Basis(Vector3.ZERO, Vector3.ZERO, Vector3.ZERO), Vector3.ZERO))
	RenderingServer.multimesh_set_custom_aabb(_mm, AABB(Vector3.ONE * -1e4, Vector3.ONE * 2e4))
	_mats.mote = _mat("mote", 5)
	_mi = _instance(_mm, _mats.mote)

func _instance(base: RID, m: Material) -> RID:
	var r := RenderingServer.instance_create2(base, _scenario)
	RenderingServer.instance_geometry_set_cast_shadows_setting(r, RenderingServer.SHADOW_CASTING_SETTING_OFF)
	RenderingServer.instance_geometry_set_material_override(r, m.get_rid())
	_all.append(r)
	return r

## Each kind of thing is drawn once before the eye while the game begins, too faint to be seen: the first of a kind else stops the game for a moment.
func _warm() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var at := cam.global_position - cam.global_basis.z * 6.0
	for k: String in LOOKS:
		var e := FxOne.new(self, "warm", {"at": at}, {})
		var p := e.part(k, {"ground": "box", "ground2": "box", "front": "box", "mark": "box", "ring": "box", "shell": "ball", "flame": "flame5", "swarm": "swarm12", "smoke": "swarm12", "beam": "strip24", "slash": "strip40", "storm": "blades7", "bird": "bird", "bolt": "bolt", "ice": "crystals9", "glass": "crystals9", "rock": "rock"}.get(k, "quad"), Transform3D(Basis.from_scale(Vector3.ONE * 0.02), Vector3.ZERO), 0.4, {"a": 0.004})
		p.free = true
		ones.append(e)

# ---------------------------------------------------------------- playing one

func _play(id: String, o: Dictionary) -> FxOne:
	var rows: Dictionary = Data.table("fx").rows
	var row: Dictionary = rows.get(id, {})
	var from := id
	for i in 4:      # as another, with what differs
		if not row.has("like"): break
		from = row.like
		var own := row.duplicate()
		own.erase("like")
		row = (rows.get(from, {}) as Dictionary).merged(own, true)
	var does: String = row.get("do", from)
	if not _where.has(does) and does == id: row = _guess(id).merged(row)
	does = row.get("do", does)
	if not _where.has(does):
		if not _said.has(id): push_warning("Fx: there is no '%s' (%s)" % [does, id])
		_said[id] = true
		does = "burst"
	if ones.size() > MOST:
		for q in ones:
			if not q.stays:
				q.free_all()
				ones.erase(q)
				break
	var e := FxOne.new(self, id, o, row)
	_where[does].call(e)
	ones.append(e)
	return e

## What a name says by itself: its school from the ability or the mob it begins with, its kind from its end.
func _guess(id: String) -> Dictionary:
	var ends := {"_cast": "cast", "_loop": "cast", "_fly": "fly", "_hit": "burst", "_aura": "aura", "_area": "area", "_lie": "lie", "_beam": "beam", "_heal": "mend"}
	var kind := "burst"
	var stem := id
	for q: String in ends:
		if id.ends_with(q):
			kind = ends[q]
			stem = id.trim_suffix(q)
	if not _said.has(id):
		_said[id] = true
		print("Fx: '%s' is not made yet; a plain %s stands in" % [id, kind])
	return {"do": kind, "school": school_of(stem)}

func school_of(stem: String) -> String:
	var s := own_school(stem)
	if s != "": return s
	if ResourceLoader.exists("res://data/abilities.json") or FileAccess.file_exists("res://data/abilities.json"):
		var a: Dictionary = Rules.ability(stem)
		if a.has("school"): return a.school
	return "physical"

## A school that a name has by itself: "m_blink" is holy by its harm and blue to look at.
func own_school(id: String) -> String:
	var of: Dictionary = Data.table("fx").of
	if of.has(id): return of[id]
	for q: String in of: if id.begins_with(q): return of[q]
	return ""

## The three colours of a school: the heart, the body, the rim, linear, with how bright, how much light, how thick.
func _pal(school: String) -> Array:
	if not _pals.has(school):
		var s: Dictionary = Data.table("fx").schools.get(school, {})
		if s.is_empty(): s = Data.table("fx").schools.physical
		var l := []
		for i in 3:
			var c := Color(str(s.c[i])).srgb_to_linear()
			l.append(Vector4(c.r, c.g, c.b, [float(s.get("hot", 1.2)), float(s.get("light", 0.6)), 1.0][i]))
		_pals[school] = l
	return _pals[school]
var _pals := {}

func school(name_: String) -> Dictionary:
	var S: Dictionary = Data.table("fx").schools
	return S.get(name_, S.physical)

# ---------------------------------------------------------------- the pool

func take(look: String, mesh: String) -> RID:
	var k := look + ":" + mesh
	var l: Array = _pool.get_or_add(k, [])
	made += 1
	if l.size():
		var r: RID = l.pop_back()
		RenderingServer.instance_set_visible(r, true)
		return r
	return _instance(FxMesh.of(mesh), _mats[look])

func give(r: RID, key: String) -> void:
	RenderingServer.instance_set_visible(r, false)
	_pool[key].append(r)

func take_trail(one: FxOne) -> Dictionary:
	var best := _trails[0]
	for q in _trails:
		if q.one == null and q.till < clock:
			best = q
			break
		if q.till < best.till: best = q
	best.one = one
	best.till = INF
	RenderingServer.instance_set_visible(best.r, true)
	return best

## One mote in the air, and it is forgotten: it finds its way by itself. sprite: which shape (world/fx/sprites.png, from 0); add: light (1) or paint (0).
func mote(at: Vector3, v: Vector3, c: Color, sprite: int, life: float, s0: float, s1: float, fall := 0.0, air := 1.0, add := 1.0, stretch := 0.0) -> void:
	_next = (_next + 1) % MOTES
	RenderingServer.multimesh_instance_set_transform(_mm, _next, Transform3D(Basis(at, v, Vector3(clock, life, s0)), Vector3(s1, fall, air)))
	RenderingServer.multimesh_instance_set_color(_mm, _next, c)
	RenderingServer.multimesh_instance_set_custom_data(_mm, _next, Color(sprite, add, stretch, randf()))

# ---------------------------------------------------------------- one frame

func tick(dt: float) -> void:
	clock += dt
	RenderingServer.global_shader_parameter_set("fxT", clock)
	_whom()
	for i in range(ones.size() - 1, -1, -1):
		var e := ones[i]
		if not e.tick(dt):
			e.free_all()
			ones[i] = ones[-1]
			ones.pop_back()
	for q in _trails:
		if q.one == null and q.till < clock and q.till > 0.0:
			q.till = 0.0
			RenderingServer.instance_set_visible(q.r, false)
	_light(dt)
	FxBoard.tick(dt)
	gold = move_toward(gold, gold_to, dt * 0.5)      # never at once, whatever ends the scene
	hush = move_toward(hush, hush_to, dt * 0.5)
	_charm(dt)
	ring.tick(dt)
	(books[-1] as FxRide)._tick(dt)
	if _later.size(): undress()

## The scrolls that have taken on the weapon in his hand: from +5 it has a light of its own (weapon_plus). Looked at twice a second; nobody need call it.
func _charm(dt: float) -> void:
	_looks -= dt
	if _looks > 0.0: return
	_looks = 0.5
	var u := Combat.hero
	var n := Items.plus(Sheet.gear.get("weapon", {})) if u and not u.dead else 0
	if n < 5: n = 0
	if n == _plus and (n == 0 or _charmed and _charmed.one and not _charmed.one.gone and _charmed.one.unit == u): return
	if _charmed: _charmed.stop()
	_plus = n
	_charmed = play("weapon_plus", {"unit": u, "n": n}) if n else null
var _looks := 0.0
var _plus := 0
var _charmed: Handle

## Whom she has chosen is told to all that is drawn: nothing solid may stand between him and the eye (fx.gdshaderinc, `way`).
func _whom() -> void:
	var u := Combat.target
	var w := Vector4(u.at.x, u.at.y, u.at.z, maxf(u.r, 0.4)) if u and not u.dead else Vector4(0, -1e4, 0, 0.5)
	if w.distance_squared_to(_foe) < 1e-4: return
	_foe = w
	for k: String in _mats: (_mats[k] as ShaderMaterial).set_shader_parameter("foe", w)
	(Look.mat("crystal") as ShaderMaterial).set_shader_parameter("foe", w)      # the land's crystals thin out before him too
	if is_instance_valid(Plants.it) and Plants.it.mats.size() > 1: Plants.it.mats[1].set_shader_parameter("foe", w)
var _foe := Vector4.ZERO

## Of all that would shine the nearest and strongest get the lamps there are. They breathe a little, no two alike.
func _light(_dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var eye := cam.global_position
	var l := []
	for i in range(_lit.size() - 1, -1, -1):
		var q := _lit[i]
		var t: float = clock - q.born
		if q.has("one") and q.one.gone or (q.t > 0.0 and t >= q.t) or clock > q.over + 0.4:
			_lit.remove_at(i)
			continue
		if t < 0.0: continue
		if q.has("one"): q.at = q.one.place(q.on) + q.one._basis * (q.off as Vector3)
		var k: float = smoothstep(0.0, 0.10, t)
		if q.t > 0.0: k *= pow(1.0 - t / q.t, 1.4)
		else: k *= 0.90 + 0.07 * sin(clock * 7.3 + q.n * 40.0) + 0.05 * sin(clock * 11.9 + q.n * 90.0)
		if clock > q.over: k *= 1.0 - (clock - q.over) / 0.4
		q.now = q.e * k
		l.append([q.now * q.r / (6.0 + eye.distance_to(q.at)), q])
	l.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	for i in LAMPS:
		var o := _lamps[i]
		if i >= l.size():
			if o.visible: o.visible = false
			continue
		var q: Dictionary = l[i][1]
		o.visible = true
		o.position = q.at
		o.light_color = q.c
		o.light_energy = q.now
		o.omni_range = q.r

func clear() -> void:
	for e in ones: e.free_all()
	ones.clear()
	_lit.clear()
	for i in MOTES: RenderingServer.multimesh_instance_set_transform(_mm, i, Transform3D(Basis(Vector3.ZERO, Vector3.ZERO, Vector3(-1e6, 0.01, 0.0)), Vector3.ZERO))

## What it costs just now, for the tests: effects, parts, lamps wanted.
func tell() -> Dictionary:
	var n := 0
	for e in ones: n += e.parts.size()
	return {"effects": ones.size(), "parts": n, "lamps": _lit.size(), "pool": _all.size()}

# ---------------------------------------------------------------- coats and ghosts

func _meshes(n: Node, l: Array[GeometryInstance3D] = []) -> Array[GeometryInstance3D]:
	if n is MeshInstance3D: l.append(n)
	for c in n.get_children(): _meshes(c, l)
	return l

func _dress(shader: String, school_: String) -> ShaderMaterial:
	var m := _mat(shader, 2)
	var p := _pal(school_)
	for i in 3: m.set_shader_parameter("k%d" % i, p[i])
	m.set_shader_parameter("born", clock)
	return m

func _coat(node: Node, school_: String, t: float, thick: float, grow: float) -> void:
	if node == null or not is_instance_valid(node): return
	var m := _dress("skin", school_)
	m.set_shader_parameter("thick", thick)
	m.set_shader_parameter("grow", grow)
	if t > 0.0: m.set_shader_parameter("over", clock + t)
	for g in _meshes(node):
		if g.visible: g.material_overlay = m
	node.set_meta("fx_coat", m)
	if t > 0.0: _later.append([clock + t + 0.45, node.get_instance_id(), m])

func _uncoat(node: Node) -> void:
	if node == null or not is_instance_valid(node) or not node.has_meta("fx_coat"): return
	var m: ShaderMaterial = node.get_meta("fx_coat")
	m.set_shader_parameter("over", clock)
	_later.append([clock + 0.45, node.get_instance_id(), m])
var _later: Array[Array] = []

## Coats whose time is over are taken off; called by the effects' own tick.
func undress() -> void:
	for i in range(_later.size() - 1, -1, -1):
		if _later[i][0] > clock: continue
		var n := instance_from_id(_later[i][1])
		if n is Node:
			for g in _meshes(n): if g.material_overlay == _later[i][2]: g.material_overlay = null
			if n.has_meta("fx_coat") and n.get_meta("fx_coat") == _later[i][2]: n.remove_meta("fx_coat")
		_later.remove_at(i)

func _ghost(node: Node, school_: String, foot: float) -> ShaderMaterial:
	var m := _dress("ghost", school_)
	m.set_shader_parameter("foot", foot if not is_nan(foot) else (node as Node3D).global_position.y if node is Node3D else 0.0)
	for g in _meshes(node): g.material_override = m
	return m
