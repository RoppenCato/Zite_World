class_name FxRing
extends RefCounted
## Who is chosen, whom the pointer is on, and to whom E would speak: a ring on the ground under them, and an edge of light round whoever the pointer is on (Robin's round 1, 9). Owner: Stan.
## It looks for itself, ten times a second (Combat.target, Does.under, Folk.near); nobody need call it. Red: a foe; gold: people; pale blue: what can be taken or touched.

const HUES := {"foe": ["ffc9b8", "ff1218", "260103"], "folk": ["fffdf0", "ffcf26", "3a1a00"], "thing": ["ffffff", "6fdcff", "04202e"]}
const SIZE := {"person": 0.84, "waystone": 2.3, "chest": 0.95, "herb": 0.6, "thing": 0.8}
const LOOK := 0.1
const FAINT := 0.55              ## of the pointer's ring, when he has not chosen it

class One:
	var r: RID
	var who: Variant             ## a Unit, a name in Folk.people, or what Folk.near() told
	var hue := ""
	var much := 0.0              ## how much of it is there
	var t := 0.0                 ## since it was chosen
	var yaw := NAN
	var at := Vector3.ZERO
	var wide := 0.7
	var faint := false

var fx: Fx
var chosen := One.new()
var pointed := One.new()
var spoken := One.new()
var glass := Vector2.INF         ## a test's own pointer
var _next := 0.0
var _edge := {}                  ## hue: the material
var _worn: Array[GeometryInstance3D] = []
var _on: Variant                 ## who wears the edge

func _init(f: Fx) -> void:
	fx = f
	pointed.faint = true
	for q: One in [spoken, pointed, chosen]:
		q.r = f._instance(FxMesh.of("box"), f._mats.ring)
		RenderingServer.instance_set_custom_aabb(q.r, AABB(Vector3(-14, -14, -14), Vector3(28, 28, 28)))
		RenderingServer.instance_set_visible(q.r, false)
	for h: String in HUES:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/fx/edge.gdshader")
		m.set_shader_parameter("colour", Color(HUES[h][1]).lerp(Color(HUES[h][0]), 0.35))
		_edge[h] = m

func tick(dt: float) -> void:
	_next -= dt
	if _next <= 0.0:
		_next = LOOK
		_look()
	for q: One in [chosen, pointed, spoken]: _draw(q, dt)

func _look() -> void:
	var h := Combat.hero
	var u := Combat.target
	_take(chosen, u if u and not u.dead and u != h else null, "foe" if u and u.foe else "folk")
	var on: Variant = null
	var hue := "foe"
	var near: Variant = null
	if h and not h.dead:
		var g := _glass()
		if g != Vector2.INF:
			var p := Does.under(g)
			if p:
				on = p
				hue = "foe" if p.foe else "folk"
			else:
				var f := Does._person(g)
				if f and Folk.people.has(f.id):
					on = str(f.id)
					hue = "folk"
				else:
					var to: Variant = Does.ground(g)
					var c: Unit = Mobs.corpse(to, 2.2) if to != null else null
					if c:
						on = c
						hue = "thing"
		if Ui.panel == "" and h.cast.is_empty() and Drops.near().is_empty():      # what E would do, in its own order (Does._use_key); a piece that fell has a light of its own
			var c := Mobs.corpse(h.at, 3.0)
			if c: near = c
			else:
				var f := Folk.near()
				if f: near = str(f.id) if f.kind == "person" else f
	_wear(on, hue)
	if _same(on, chosen.who) or _same(on, near): on = null      # one ring under one
	_take(pointed, on, hue)
	_take(spoken, near, "folk" if near is String else "thing")

## Where the pointer is on the picture; INF: it turns the eye, lies on a board, or he plays with a gamepad.
func _glass() -> Vector2:
	if glass != Vector2.INF: return glass
	var I: Hands = Main.it.hands
	if I.pad or I._hid or I.mouse == Vector2.ZERO or Ui.pauses(): return Vector2.INF
	return I.mouse if fx.get_viewport().gui_get_hovered_control() == null else Vector2.INF

static func _same(a: Variant, b: Variant) -> bool:
	if a == null or b == null or typeof(a) != typeof(b): return false
	return a.get("id") == b.get("id") if a is Dictionary else a == b

func _take(q: One, who: Variant, hue: String) -> void:
	if who != null and not _same(who, q.who):
		q.t = 0.0
		q.much = 0.0
		q.yaw = NAN
	q.who = who
	if who == null or q.hue == hue: return
	q.hue = hue
	for i in 3:
		var c := Color(HUES[hue][i]).srgb_to_linear()
		RenderingServer.instance_geometry_set_shader_parameter(q.r, "c%d" % i, Vector4(c.r, c.g, c.b, 1.0))

func _draw(q: One, dt: float) -> void:
	q.t += dt
	q.much = move_toward(q.much, 0.0 if q.who == null else FAINT if q.faint else 1.0, dt * (9.0 if q.who != null else 5.0))
	RenderingServer.instance_set_visible(q.r, q.much > 0.0)
	if q.much <= 0.0: return
	var yaw := q.yaw      # when it goes out it stays as it was
	if q.who is Unit:
		var u: Unit = q.who
		q.at = u.at
		q.wide = maxf(0.62, u.r * 1.15 + 0.22)
		yaw = NAN if u.dead else u.yaw
	elif q.who is String and Folk.people.has(q.who):
		var p: Person = Folk.people[q.who]
		q.at = p.at
		q.wide = SIZE.person
		yaw = p.yaw
	elif q.who is Dictionary:
		q.at = q.who.at
		q.wide = SIZE.get(q.who.get("kind", ""), 0.8)
		yaw = NAN
	var arrow := 0.0 if is_nan(yaw) else 1.0
	q.yaw = yaw if is_nan(q.yaw) or is_nan(yaw) else lerp_angle(q.yaw, yaw, 1.0 - exp(-14.0 * dt))
	var land := Fx.ground(q.at.x, q.at.z)
	var w := World.water(q.at.x, q.at.z) if Fx.floor_ == null else -INF
	if w < -1000.0: w = -10000.0
	var face := maxf(land, w)
	var floor_ := World.floor_at(q.at.x, q.at.z, q.at.y + 0.3) if Fx.floor_ == null else land
	var flat := floor_ > face + 0.4 and absf(floor_ - q.at.y) < 1.2
	var free := not flat and (q.at.y > face + 1.6 or w > land + 0.5 and q.at.y < w - 1.6)      # high in the air, or deep under the water: nothing by it to lie on
	var wide := q.wide * (1.0 + 0.55 * exp(-q.t * 11.0)) if not q.faint else q.wide
	RenderingServer.instance_set_transform(q.r, Transform3D(Basis(Vector3.UP, 0.0 if is_nan(q.yaw) else q.yaw), Vector3(q.at.x, q.at.y if free else floor_ if flat else face, q.at.z)))
	RenderingServer.instance_geometry_set_shader_parameter(q.r, "R", Vector4(wide, q.much, arrow, 1.0 if free else 0.0))
	RenderingServer.instance_geometry_set_shader_parameter(q.r, "L", Vector4(1.0 if flat else 0.0, floor_, w, 2.5 + wide * 1.2))

## An edge of light round the figure the pointer is on.
func _wear(who: Variant, hue: String) -> void:
	if who == null and _on == null or _same(who, _on): return
	for g in _worn: if is_instance_valid(g) and g.material_overlay in _edge.values(): g.material_overlay = null
	_worn.clear()
	_on = who
	var n: Node = null
	if who is Unit: n = (who as Unit).node
	elif who is String: n = Folk.people[who].node
	if n == null or not is_instance_valid(n): return
	for g in fx._meshes(n):
		if not g.visible or g.material_overlay: continue      # who wears a coat of ice keeps it
		g.material_overlay = _edge[hue]
		_worn.append(g)
