class_name Goal
extends RefCounted
## What is to be done, as the idea says ("goal" in data/game.json), and whether it is won or lost. One of five kinds:
##   {"kind": "fell",   "what": "Boar", "count": 8}         so many felled; what: a foe's name or its kind; "" is anybody
##   {"kind": "gather", "what": "Flint", "count": 5, "at": "far", "from": "Boar"}      so many picked up: they lie about at `at` (or round the start), or fall from those named in `from`
##   {"kind": "reach",  "at": "far"}                          he stands there (a place's name, or [x, z]); it is marked on the map
##   {"kind": "last",   "seconds": 180}                       he is still on his feet after so long
##   {"kind": "none"}, or none at all                         nothing is won or lost
## and with any of them: seconds (it must be done within so long), say (told as it begins), won, lost (told at the end). He loses when he falls.
## **Begun again with F5**, or by the board at the end. Another part of the game may count for it: `Main.it.goal.count(1)`, or end it: `Main.it.goal.end(true)`.

signal ended(won: bool)

const NEAR := 3.5          ## metres: he has reached it
const TAKES := 1.3         ## and he picks up what lies so near

var kind := "none"
var row := {}
var n := 0                 ## how many he has
var of := 0                ## and how many it takes
var left := 0.0            ## seconds left; 0: no clock
var over := false
var at := Vector3.INF
var things: Array[Node3D] = []
var _down := -1.0
var _shown := ""

func _init(idea: Dictionary) -> void:
	row = idea.get("goal", {}) if idea.get("goal") is Dictionary else {}
	kind = str(row.get("kind", "none"))
	if not kind in ["none", "fell", "gather", "reach", "last"]:
		Idea.tell("no goal of the kind '%s'; there are: fell gather reach last" % kind)
		kind = "none"
	if kind == "none": return
	left = float(row.get("seconds", 60.0 if kind == "last" else 0.0))
	of = int(row.get("count", 1)) if kind in ["fell", "gather"] else 0
	Foes.it.fell.connect(_fell)
	Main.it.hero.died.connect(func() -> void: _down = 0.0)
	if kind == "reach":
		at = _place(row.get("at", "far"))
		Ui.mark("goal", at, "star", str(row.get("say", "")))
	elif kind == "gather" and not row.has("from"): _strew()
	if row.get("say"): Ui.say(row.say)
	_tell()

static func _place(q: Variant) -> Vector3:
	if q is Array: return Vector3(float(q[0]), World.height(float(q[0]), float(q[1])), float(q[1]))
	return World.spot(str(q))

func _is(b: Foe, what: String) -> bool:
	var w := what.to_lower()
	return w == "" or b.name_.to_lower() == w or b.kind == w or str(b.K.body) == w

func _fell(b: Foe, by: Dictionary) -> void:
	if kind == "fell" and by.him and _is(b, str(row.get("what", ""))): count(1)
	elif kind == "gather" and row.has("from") and _is(b, str(row.from)): _lay(b.at)

func count(more: int) -> void:
	if over: return
	n += more
	_tell()
	if of > 0 and n >= of: end(true)

func end(won: bool) -> void:
	if over: return
	over = true
	Ui.goal("")
	Ui.mark("goal")
	Snd.play("quest_done" if won and Snd.has("quest_done") else "quest_new" if won else "die", 0.9)
	ended.emit(won)
	Ui.over(won, str(row.get("won" if won else "lost", "")))

func tick(dt: float) -> void:
	if kind == "none" or over: return
	var h: Hero = Main.it.hero
	if _down >= 0.0:      # a moment to see him fall
		_down += dt
		if _down > 1.8: end(false)
		return
	if left > 0.0:
		left -= dt
		if left <= 0.0:
			end(kind == "last")
			return
		_tell()
	if kind == "reach" and Vector2(h.at.x - at.x, h.at.z - at.z).length() < NEAR: end(true)
	for i in range(things.size() - 1, -1, -1):
		var t := things[i]
		t.rotate_y(dt * 1.6)
		t.position.y = t.get_meta("y") + 0.10 * sin(Main.it.now() * 2.4 + i)
		if not over and h.at.distance_to(t.position) < TAKES + 0.4:
			things.remove_at(i)
			var from := t.position
			t.get_parent().remove_child(t)
			Bits.to_him(t, from, func() -> void: Snd.play("take", 0.8, 1.2))
			count(1)

## The line at the edge of the picture; only when it has changed.
func _tell() -> void:
	var s: String = str(row.get("say", ""))
	if left > 0.0: s += "%s%d:%02d" % ["  " if s else "", int(ceilf(left)) / 60, int(ceilf(left)) % 60]
	if s + str(n) == _shown: return
	_shown = s + str(n)
	Ui.goal(s, n, of)

# ---- what there is to gather

func _strew() -> void:
	var c := _place(row.at) if row.has("at") else World.spot("start")
	var R := RandomNumberGenerator.new()
	R.seed = 11
	var tries := 0
	while things.size() < of + 2 and tries < 400:
		tries += 1
		var p := Vector2.from_angle(R.randf() * TAU) * R.randf_range(8.0, 40.0)
		if World.open(c.x + p.x, c.z + p.y, 0.8): _lay(Vector3(c.x + p.x, World.height(c.x + p.x, c.z + p.y), c.z + p.y))

func _lay(p: Vector3) -> void:
	var what := str(row.get("what", "")).to_lower().replace(" ", "_")
	var m: MeshInstance3D
	if Data.mesh(what):
		m = MeshInstance3D.new()
		m.mesh = Data.mesh(what)
		m.material_override = Data.held()
	else: m = _gem()
	m.position = p + Vector3(0, 0.55, 0)
	m.set_meta("y", m.position.y)
	Main.it.add_child(m)
	things.append(m)

## What stands for anything that has no shape of its own in game/shapes: a small bright stone.
static func _gem() -> MeshInstance3D:
	var s := SphereMesh.new()
	s.radius = 0.16
	s.height = 0.42
	s.radial_segments = 6
	s.rings = 1
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("ffcf5a")
	mat.emission_enabled = true
	mat.emission = Color("ffb52e")
	mat.emission_energy_multiplier = 0.6
	mat.roughness = 0.3
	var m := MeshInstance3D.new()
	m.mesh = s
	m.material_override = mat
	return m
