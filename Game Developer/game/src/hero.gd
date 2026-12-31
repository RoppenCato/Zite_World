class_name Hero
extends Node3D
## He whom the player moves: how he goes, turns, jumps, dodges, swims, leaps and rides, what he wears and holds, and how all of it looks. Owner: Neil.
##   - the keys answer in the same frame: full speed at once, a dead stop at once; only the body's turning and the movements are eased, never where he is;
##   - he runs the way the keys point from where the eye looks, and turns that way; with the right button held he faces where the eye looks and his legs go any way;
##   - a jump is a clean arc that keeps the way it began, and he lands running; he keeps to the ground going downhill and slides along what he meets.
## He reads Main.it.hands, never the keyboard. What he does in a fight comes from src/combat/ (`act` through body/moves.gd, `carry`, `leap`, `rush_to`, `whirl`, `grow`); his health is Combat.hero's.
##
## **Numbers to turn:** MOVE (his speeds, the jump), DASH_T, DASH_WAIT, STEEP. The run: 6.1 "felt like i was running way too fast" (Robin, 2026-12-28); 5.4 here.
## **For others:** Hero.it.ride(node, 1.6) puts him on a mount (a child `seat` of it is where he sits), ride(null) off it; Hero.it.dress_sheet() shows what Sheet.gear holds (it comes by itself on Bus.worn);
## Hero.it.spot("tip" "hand_r" "hand_l" "chest" "head" "feet") is where things leave him; Hero.it.place(at, yaw) sets him down.

signal died
signal rose

const MOVE := {"dash": 11.5, "run": 5.4, "walk": 1.6, "back": 3.9, "swim": 3.2, "g": 17.6, "jump": 7.0, "r": 0.32}
const RUNS := 3.6                ## from this on he runs, and is heard running
const SPRINTS := 6.6             ## and from this on he goes with a long stride, his body forward: something makes him quicker
const DASH_T := 0.34             ## how long the dodge carries him
const DASH_WAIT := 3.0           ## and how long until the next (Robin, 2026-12-30)
const EVADES := 0.35             ## so long from its first moment no blow and no spell meets him (Roland, GD)
const STEEP := 1.35              ## steeper than this he does not get up: a slope over his whole next PACE; a ledge within it he steps up on
const SLIDES := 1.30             ## and where the land is steeper than this (52 degrees) he finds no foothold: he slides down, and has one low jump, not another till he has stood on something level
const PACE := 0.8
const LEDGE := 0.45
## Where in its round each of these begins, so that one passes into the other on the same foot.
const GO := {"walk": 0.98, "jog": 0.95, "run": 0.94, "run_two_great": 0.94}

static var it: Hero

# ---- how he is
var hp: float:                   ## the fight's (Combat.hero); here for whoever asks the figure
	get: return Combat.hero.hp if Combat.hero else 100.0
var hp_max: float:
	get: return Combat.hero.hp_max if Combat.hero else 100.0
var down := false                ## he has fallen

# ---- where he is
var at := Vector3.ZERO           ## his feet
var v := Vector3.ZERO
var yaw := 0.0                   ## the way he faces: he looks along (sin, cos)
var drawn := 0.0                 ## the height he is shown at: his feet's, smoothed over steps
var ground := true
var swim := false
var slid := 0.0                  ## he slides down a steep place: so fast, m/s along it
var _hops := 1                   ## the one jump he has there
var _held := 0.0                 ## something holds him there: so long already
var _hold_at := Vector3.INF      ## and where: a foothold
var hill := 0.0                  ## how steeply it goes up (or down, under nought) the way he goes
var wet := 0.0                   ## how deep he stands
var speed := 0.0                 ## how fast he means to go
var clip := "idle"               ## what his legs do
var deck := -INF                 ## the top of what he stands on, when it is not the ground itself

# ---- what the fight sets
var face_to: Variant = null      ## the way he turns while he stands: whom he strikes, where he casts. Told anew each frame
var turn_to: Variant = null      ## the way he turns while an act goes on, wherever he goes
var stance: Body.Pose = null     ## a pose held: Strokes.POSE.wall ...
var reach := {"R": null, "L": null}   ## a hand led somewhere (Stance)
var hold := {}                   ## a movement held by the body: {name, rate, at (a place in it), full (the legs too, when he stands), k}
var twist := 0.0
var pitch := 0.0
var bowed := 0.0        ## how far his chest is bowed over what he does (Second Wind)
var look: Variant = null         ## what he looks at, a place in the world
var alert := false               ## something near means him harm
var shove: Variant = null        ## what pushes him, metres a second
var fixed: Variant = null        ## he sits, lies or rides: {x, y, z, yaw, clip, rate, tilt, roll, lie, look}; null: he goes free
var one := {}                    ## the act under way (`act`)
var dash := {}
var dash_wait := 0.0             ## seconds until he may dodge again
var _evades := 0.0
var _keen := 0.0                 ## a press on it a little too early, in the air or before the wait is over, is kept so long
var rush := {}                   ## he runs at somebody by himself: {to, speed, t, on, r}
var flight := {}                 ## he is carried through the air or over the ground: {t, of, v, y0, y1, high, on, his}
var whirls := 0.0                ## seconds he still spins
var storms := false              ## and with both hands on one great weapon (bladestorm_loop); a second one is on his back meanwhile
var rearward := false            ## his legs go backwards
var grown := 1.0                 ## how large he is, all together
var grows := 1.0                 ## so large a skill makes him (grow)
var build := 1.0                 ## and so large an elixir (Unit.times("size")); the eye goes with this one only
var _swells := 1.0
var _grew := [1.0, 0.0]          ## as large as he was when it began, and the seconds since
static var BREATH := float(Data.table("moves").dive.breath)      ## seconds under water; the number is in data/moves.json
const SINKS := 2.9               ## metres a second up or down by the keys; out of breath he rises a little faster
var under := false               ## he has dived
var below := 0.0                 ## 0 to 1, gently: for the eye and how he lies in the water
var breath := BREATH
static var _told := false
var below_for := 0.0            ## seconds under water since he went down
var spent := false               ## it is out: he rises by himself until his head is in the air
var mount: Node3D                ## what he rides
var gone := 0.0                  ## 0 to 1: he is not to be seen (between the two places of a blink)
var aloud := true                ## his feet are heard

# ---- his gear
var fig: Fig
var body: Body
var grip := ""                   ## what is in his hands, as data/moves.json says it: 1h 2h staff wand, "" nothing
var arms := ""                   ## and what it is, as the items say it: sword axe mace greatsword greataxe greatmace staff wand, "" nothing
var _stowed := false             ## what he holds is on his back
var _second := false             ## the one in his left hand is
var _wields := 0.0               ## seconds he still keeps it in his hands in the water
var in_hand := {}                ## what is where: "R", "L", "arm" (the shield)
var held := {}                   ## and the thing itself
var tip_l := Vector3(0, 0.95, 0) ## of the one in his left hand
var tip := Vector3(0, 0.95, 0)   ## the end of his weapon, in its own measure
var hang: Hang
var twin := false                 ## a great weapon in each hand (Warcrime; Sheet.second): each is then led as a weapon for one hand is
var arms_l := ""                 ## and what the left one is
var palm := {"R": "open", "L": "open"}

# ---- how he is shown
var real := 0.0
var off := 0.0                   ## his hips aside of the way he faces, and his legs aside of his hips
var leg := 0.0
var lean := 0.0
var tilt := 0.0
var sink := 0.0
var turned := 0.0
var land := 0.0
var air := 0.0
var jumped := false
var still := false               ## he sprang from a stand
var leapt := 0.0
var lead := 1.0
var gait := 0.0
var going := false
var stands := true
var fast := false
var backing := false
var stuck := 0.0
var got := 1.0
var _arc := 0.0                  ## how far on its way his leap is: 0.5 at the top, 1 as he meets the ground
var _bow := 0.0
var _spun := 0.0                 ## how far round the whirl has him
var _spin_v := 0.0
var _pace := 1.0                 ## how fast the mount is
var _sits := false
var _worn := {}                  ## slot -> what is shown there
var _long := 1.0
var _tipped := 0.0               ## his hips tipped forward for the sprint, in degrees
var _glance := 0.0
var _wing := 0.0
var _bend := 0.0
var _dashed := 9.0
var _hopped := false
var _idle := 7.0
var _wink := 3.0
var _lids := 0.0
var _brow := 0.0
var _grit := 0.0
var _paces := 0.0
var _side := 1.0
var _key0: Variant = null
var _fresh := 0.0
var _hot := false
var _both := false
var _shown := Body.Pose.new()    ## the pose of a stroke, or of the air

func start(where: Vector3, way := 0.0) -> void:
	it = self
	_figure(_file())
	Moves.start()
	dress_sheet()
	place(where, way)
	if not Bus.it.worn.is_connected(_wears): Bus.it.worn.connect(_wears)
	if not Bus.it.made.is_connected(dress_sheet): Bus.it.made.connect(dress_sheet)

## Percy's hero, him or her.
static func _file() -> String: return "hero/hero_" + Heard.sex()

func _figure(file: String) -> void:
	if fig: fig.queue_free()
	in_hand = {}
	held = {}
	fig = Fig.person({"file": file})
	fig.split()
	add_child(fig)
	fig.top_level = true
	for n: String in ["R", "L", "arm"]: fig.place(n)
	body = Body.new(fig)
	fig.body = body
	fig.over = true
	hang = Hang.new(fig)
	hang.between = true      # a cape is held off his legs, which run under it
	hang.weight = 0.35
	_stowed = false
	_second = false
	fig.position = at
	fig.size = grown
	fig.scale = Vector3.ONE * grown
	_out_of_the_movements()

func _out_of_the_movements() -> void:
	# the movement of being struck staggers off two metres on its own: the shove carries him, not the movement
	var c: Fig.Clip = fig.S.clips.get("hit")
	if c and not c.has_meta("calm"):
		c.set_meta("calm", true)
		for i in c.p.size(): c.p[i] = c.p[0].lerp(c.p[i], 0.12)

## Set down somewhere else, at once.
func place(to: Vector3, way := yaw) -> void:
	at = Vector3(to.x, World.floor_at(to.x, to.z, maxf(to.y, World.height(to.x, to.z)) + 0.3), to.z)
	at.y = maxf(at.y, World.water(at.x, at.z) - 1.18 * grown)      # in deep water at the top of it
	under = false
	spent = false
	breath = BREATH
	drawn = at.y
	position = at
	v = Vector3.ZERO
	yaw = way
	ground = true
	dash = {}
	flight = {}
	rush = {}
	shove = null
	body.foot_l.away = true
	body.foot_r.away = true

# ---------------------------------------------------------------- what the fight does to him

## Up again where he is set.
func rise(where := World.spot("start")) -> void:
	down = false
	one = {}
	fig.melt(0.0)
	place(where)
	if Combat.hero and Combat.hero.dead: Combat.rise(where)
	rose.emit()

func falls() -> void:
	if down: return
	down = true
	ride(null)
	whirls = 0.0
	rush = {}
	flight = {}
	one = {}
	_sits = false
	fixed = null
	act("fall_dead" if fig.has_clip("fall_dead") else "death", {"dur": 1.5, "hit": 0.65, "root": true, "stay": true, "k": 16.0, "on": func() -> void: Snd.play("fall", 1.0)})
	Heard.play("hero_%s_death" % Heard.sex(), null, 1.0, 1.0, "shout_die")
	died.emit()

## A blow has met him: his body gives, and when it was a hard one he reels. He keeps his keys: nothing of it holds him.
func struck(src: Unit, n: float, how: Dictionary) -> void:
	if down or n <= 0.0: return
	var part := n / hp_max
	if how.dot:
		if part > 0.03 and one.is_empty(): fig.flash(0.10)
		return
	var from: Vector3 = how.get("from", src.at if src else at)
	var u := Vector3(at.x - from.x, 0, at.z - from.z)
	u = u.normalized() if u.length() > 0.05 else -Vector3(sin(yaw), 0, cos(yaw))
	body.knock(u.x, u.z, clampf(0.55 + part * 6.0, 0.55, 2.0))
	fig.flash(clampf(0.16 + part, 0.16, 0.34))
	if part > 0.10 and one.is_empty() and ground and not swim and whirls <= 0.0 and Combat.hero.cast.is_empty():
		act("idle", {"track": "flinch", "dur": 0.34, "hit": 0.5, "hurt": true, "soft": true, "side": 1.0 if u.dot(Vector3(cos(yaw), 0, -sin(yaw))) > 0.0 else -1.0})

func busy() -> bool: return not one.is_empty() and (one.has("deed") or one.has("root")) or not rush.is_empty() or not flight.is_empty() and flight.his
func free_hands() -> bool: return not (down or under or fixed != null)
## At the surface he fights as on land (Roland, GD): what he holds comes into his hands with the first of it, and hangs on his back again a little after.
func wields() -> bool: return swim and not under and _wields > 0.0
static func _deed(id: String) -> bool: return id.begins_with("w_") or id.begins_with("m_")
func moves() -> bool: return Main.it.hands.run.length() > 0.05 or not rush.is_empty() or not flight.is_empty()
func way() -> float: return yaw if Main.it.hands.steer or not moves() else atan2(v.x, v.z) if Vector2(v.x, v.z).length() > 0.5 else yaw
func turn(to: Vector3) -> void: if Vector2(to.x - at.x, to.z - at.z).length() > 0.1: face_to = atan2(to.x - at.x, to.z - at.z)

## The act under way gives way to another; what it was for is done all the same, if it was so far that it would have been.
## Seconds until he may dodge again, 0: now (for the bars).
static func dodge_left() -> float: return it.dash_wait if it else 0.0

## In the first moment of a dodge whatever a foe does to him goes by (Combat.harm, lay, shove). What burns or bleeds already goes on.
func evades() -> bool: return _evades > 0.0

func finish() -> void:
	var o := one
	if o.is_empty(): return
	one = {}
	if not o.get("did") and o.get("on") and o.has("deed"):
		o.did = true
		o.on.call()

## He is carried over the ground (up: thrown up at so many metres a second) to a place, stopped by walls. his: it is his own deed, and `on` is called when his feet are down.
func carry(to: Vector3, secs: float, up := 0.0) -> void: _fly(to, maxf(secs, 2.0 * up / float(MOVE.g)), up * up / (2.0 * float(MOVE.g)), Callable(), false)
func leap(to: Vector3, secs: float, high: float, on := Callable()) -> void:
	_fly(to, secs, high, on, true)
	yaw = atan2(to.x - at.x, to.z - at.z) if Vector2(to.x - at.x, to.z - at.z).length() > 0.3 else yaw
	Snd.play("jump", 1.0, 0.85)

func _fly(to: Vector3, secs: float, high: float, on: Callable, his: bool) -> void:
	ride(null)
	rush = {}
	dash = {}
	secs = maxf(0.05, secs)
	flight = {"t": 0.0, "of": secs, "v": Vector3(to.x - at.x, 0, to.z - at.z) / secs, "y0": at.y, "high": high, "to": to, "on": on, "his": his}
	jumped = his and high > 0.3
	leapt = 1.0
	_arc = 0.0
	air = 0.0
	if high > 0.05: ground = false

## He runs at somebody by himself, over the ground, until he is within r of them; then `on` is called with true, or with false when something stopped him.
func rush_to(to: Unit, speed: float, r: float, on: Callable) -> void: rush = {"to": to, "speed": speed, "r": r, "t": 0.0, "on": on, "stuck": 0.0}

func whirl(secs: float, great := false) -> void:
	if whirls <= 0.0: _spin_v = 9.0
	storms = great and (grip == "2h" or twin)
	whirls = maxf(whirls, secs)

## A skill makes him so large. He grows in three surges, or the light it comes with hides it all; and is himself again in one breath.
const SURGES := 1.25               ## seconds the three take
func grow(to: float) -> void:
	grows = to
	_grew = [_swells, 0.0]
static func _surge(u: float) -> float:
	var f := fmod(u * 3.0, 1.0) - 1.0
	return (floorf(u * 3.0) + 1.0 + 2.7 * f * f * f + 1.7 * f * f) / 3.0

func sit(on := true) -> void:
	if on == _sits: return
	if on and (down or swim or mount or not ground or moves()): return
	_sits = on
	fixed = {"x": at.x, "y": at.y, "z": at.z, "yaw": yaw, "clip": "sit_ground"} if on else null

func sits() -> bool: return _sits

## On a mount: `node` stands in the world already and goes where he goes; its child `seat` is where he sits. pace: his run times this. null: off it.
func ride(node: Node3D, pace := 1.6) -> void:
	if mount == node: return
	if mount and is_instance_valid(mount): mount.queue_free()
	mount = node
	_pace = pace
	if node == null: return
	sit(false)
	finish()
	if node.get_parent() == null: get_parent().add_child(node)
	node.global_position = at

# ---------------------------------------------------------------- where things leave him

## The blade as it is now, from the hand to its point.
func blade(hand := "R") -> Array:
	var g: Node3D = held.get(hand)
	if g == null: return [spot("hand_r"), spot("hand_r") + Vector3(sin(yaw), 0, cos(yaw)) * 0.2]
	var T := g.global_transform
	var end := tip if hand == "R" else tip_l
	return [T * (end * 0.12), T * end]

func spot(what: String) -> Vector3:
	match what:
		"tip", "weapon":
			if held.has("R"): return blade()[1]
			return spot("hand_r")
		"tip_l": return blade("L")[1]
		"grip": return blade()[0] if held.has("R") else spot("hand_r")
		"hand_r", "hand": return fig.place("R").global_position if fig.place("R") else at + Vector3(0, 1.1, 0)
		"hand_l", "orb":
			var g := fig.place("L")
			return g.global_position + Vector3(0, 0.10 if held.has("L") and not twin else 0.0, 0) if g else at + Vector3(0, 1.1, 0)
		"head", "mouth": return fig.bone("Head").origin
		"feet": return at
	return at + Vector3(0, 1.2 * grown, 0)

func both() -> bool: return grip == "2h"

# ---------------------------------------------------------------- what he wears and holds

func _wears(_slot: String, _item: Dictionary) -> void: dress_sheet()

## What Sheet.gear holds, on him and in his hands. Until there is a sheet: a sword and a shield, or a staff.
func dress_sheet() -> void:
	if fig.S.name != _file(): _figure(_file())
	_clothe()
	var W: Dictionary = Sheet.gear.get("weapon", {})
	var O: Dictionary = Sheet.gear.get("offhand", {})
	if W.is_empty() and not Sheet.made:
		W = {"kind": "sword"} if Sheet.cls == "warrior" else {"kind": "staff"}
		if Sheet.cls == "warrior": O = {"kind": "shield"}
	wield(W, O)

const WORN := ["head", "shoulders", "chest", "hands", "legs", "feet"]
static var _heads := {}                ## models/armor/heads.json: which hats and helmets hide his hair or his beard

## Percy's hero: his own face, hair and beard in their colours, and of every piece of armour the mesh made for his body or hers (armor/warrior_04.glb: chest_m, chest_f ..). A piece that is not made yet: the nearest lower tier's.
func _clothe() -> void:
	var L := Sheet.look
	var x := Heard.sex()
	var D := dyes()
	var skin: Color = D.SKIN[int(L.get("skin", 1)) % D.SKIN.size()]
	var hue: Color = D.HAIR[int(L.get("hair_colour", 1)) % D.HAIR.size()]
	var face := "_%d" % (int(L.get("face", 0)) + 1)
	var on := {"body": skin, "face" + face: skin, "eyes" + face: Color.WHITE, "iris" + face: D.EYES[int(L.get("eyes", 2)) % D.EYES.size()], "brows" + face: hue.darkened(0.15)}
	if _heads.is_empty():
		var j: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://models/armor/heads.json")) if FileAccess.file_exists("res://models/armor/heads.json") else null
		_heads = j if j is Dictionary else {"": {}}
	var bare := {"head": true, "chest": true, "legs": true}
	var hides := {}
	var firm := 0.0
	for slot: String in WORN:
		var q: Dictionary = Sheet.gear.get(slot, {})
		if q.is_empty(): continue
		var f := _piece(str(q.get("model", "")), "%s_%s" % [slot, x])
		if f == "": continue
		on[_put(fig, f, slot, x)] = Color.WHITE
		bare.erase(slot)
		if slot == "head": hides = _heads.get(f.get_file(), {})
		if slot == "chest": firm = 0.0 if "magician" in f else 0.5 if f.ends_with("_00") or f.ends_with("_01") else 0.8      # cloth, the first leather, plate (mine)
	if bare.has("legs"): on["under"] = Color.WHITE
	if bare.has("chest") and fig.S.meshes.has("shirt"): on["shirt"] = Color.WHITE      # once Percy, AD's bodies have one
	var hair := int(L.get("hair", 0)) + 1
	hair = int(hides.get("flatter_hair", {}).get(x, {}).get(str(hair), hair))      # one that would stand out through this hat
	if not hides.get("hides_hair", false): on["hair_%d" % hair] = hue
	if x == "m" and int(L.get("beard", 0)) > 0 and not hides.get("hides_beard", false): on["beard_%d" % int(L.beard)] = hue
	for n: String in on:
		if not fig.parts.has(n): fig.put_on(n, fig.S)
		fig.tint(n, on[n])
	for n: String in fig.parts: fig.parts[n].visible = on.has(n)
	if hang: hang.firm = firm

## One piece on any figure with his bones; gives what it is called among the figure's parts.
static func _put(who: Fig, f: String, slot: String, x: String) -> String:
	var n := f.get_file() + " " + slot
	if who.parts.has(n): return n
	var from := Fig.src(f)
	var m := MeshInstance3D.new()
	m.mesh = from.meshes["%s_%s" % [slot, x]]
	m.skin = Fig.bound(from, who.S)
	m.material_override = Fig.material()
	who.sk.add_child(m)
	m.skeleton = NodePath("..")
	who.parts[n] = m
	return n

## Somebody else in armour of that class and tier (the ancestors).
static func another(model: String, tall := 1.0, face := 1) -> Fig:
	var f := Fig.person({"file": "hero/hero_m", "tall": tall})
	for n: String in ["body", "under", "face_%d" % face, "eyes_%d" % face, "beard_%d" % face]: f.put_on(n, f.S)
	for slot: String in WORN:
		var q := _piece(model, slot + "_m")
		if q: _put(f, q, slot, "m")
	return f

## The file a piece is in, or "": models/armor/<class>_<tier>.
static func _piece(model: String, mesh: String) -> String:
	var k := model.rfind("_")
	if k < 0: return ""
	for t in range(int(model.substr(k + 1)), -1, -1):
		var f := "armor/%s_%02d" % [model.left(k), t]
		if Fig.has(f) and Fig.src(f).meshes.has(mesh): return f
	return ""

## The colours one may choose among, as Percy, AD mixed them for his bodies (models/hero/colours.json): {"SKIN", "HAIR", "EYES"}. Until then Glenn's (src/ui/looks.gd).
static func dyes() -> Dictionary:
	if _dyes.is_empty():
		_dyes = {"SKIN": UiLooks.SKIN, "HAIR": UiLooks.HAIR, "EYES": UiLooks.EYES}
		if FileAccess.file_exists("res://models/hero/colours.json"):
			var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://models/hero/colours.json"))
			for k: String in _dyes: _dyes[k] = (j[k.to_lower()] as Array).map(func(q: Dictionary) -> Color: return Color(str(q.multiply)))
	return _dyes
static var _dyes := {}

const GRIPS := {"sword": "1h", "axe": "1h", "mace": "1h", "greatsword": "2h", "greataxe": "2h", "greatmace": "2h", "staff": "staff", "wand": "wand"}

## Items as Items.make gives them ({kind, model, element ..}); {} is nothing.
func wield(w: Dictionary, o := {}) -> void:
	var k := str(w.get("kind", ""))
	grip = GRIPS.get(k, "")
	arms = k
	arms_l = str(o.get("kind", ""))
	var great: bool = grip == "2h" and GRIPS.get(arms_l, "") == "2h"
	twin = great and Sheet.two_great()
	if twin: grip = "1h"
	_give("R", w)
	_give("arm", o if o.get("kind") == "shield" and grip != "2h" and grip != "staff" else {})
	_give("L", o if twin or o.get("kind") == "orb" and grip != "2h" and grip != "staff" else {})
	_give("back2", o if great and not twin else {})      # he may no longer hold two, and his bag is full: it hangs on his back
	_stowed = false
	_second = false
	fists()
	Extras.glow(str(w.get("element", "")), str(o.get("element", "")) if twin else "")

func _give(where: String, q: Dictionary) -> void:
	var n := str(q.get("model", q.get("kind", "")))
	if in_hand.get(where, "") == n: return
	if n: in_hand[where] = n
	else: in_hand.erase(where)
	var m := _thing(q) if n else null
	fig.hold(where, m)
	if m: held[where] = m
	else: held.erase(where)
	if m == null: return
	if where == "R": tip = _end(m)
	elif where == "L": tip_l = _end(m)

## The point of a weapon, from where it is held.
static func _end(m: Node3D) -> Vector3:
	var t := m.find_child("tip", true, false) as Node3D
	if t: return m.transform * _within(t, m)
	var o := Vector3(0, 0.9, 0)
	for c: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false) + ([m] if m is MeshInstance3D else []): if c.mesh: o = Vector3(0, c.mesh.get_aabb().end.y * c.scale.y, 0)
	return o

static func _within(n: Node3D, root: Node3D) -> Vector3:
	var T := Transform3D.IDENTITY
	var q: Node = n
	while q and q != root:
		T = (q as Node3D).transform * T
		q = q.get_parent()
	return T.origin

## models/weapons/<kind>_<tier>, or the nearest lower tier's while that one is not made.
func _thing(q: Dictionary) -> Node3D:
	var n := str(q.get("model", str(q.get("kind", "sword")) + "_00"))
	return arm(n)

static func arm(n: String) -> Node3D:
	for t in range(int(n.right(2)), -1, -1):
		var id := "weapons/%s_%02d" % [n.left(-3), t]
		if Models.has(id):
			var m := Models.make(id)
			if _thins == null:
				_thins = ShaderMaterial.new()
				_thins.shader = load("res://shaders/carried.gdshader")
			for c: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false) + ([m] if m is MeshInstance3D else []): c.material_override = _thins
			return m
	return Node3D.new()

static var _thins: ShaderMaterial      ## what he carries is drawn as any thing, but it thins out with him (Fig.melt)

## Nobody swims with a sword in his fist: in the water what he holds hangs on his back, and the orb is put away, unless he fights there.
func _stows() -> void:
	var away := swim and not wields()
	var second := away or storms and twin
	if _stowed == away and _second == second: return
	_stowed = away
	_second = second
	for q: Array in [["R", "back", away], ["arm", "shieldBack", away], ["L", "back2" if twin else "", second]]:
		var m: Node3D = held.get(q[0])
		if m == null: continue
		var to: Node3D = (fig.place(q[1]) if q[1] else null) if q[2] else fig.place(q[0])
		m.visible = to != null
		if to: m.reparent(to, false)
	fists()

func bears() -> bool: return in_hand.has("arm")

## Each hand has three shapes, one shown: round what it holds, or as `palm` says ("open", "loose", "fist").
func fists() -> void:
	for s in ["R", "L"]:
		var full: bool = not _stowed and (in_hand.has(s) or s == "L" and (bears() or _both))
		var k: String = "fist" if full else palm[s]
		for q: Array in [["arm", "open"], ["loose", "loose"], ["fist", "fist"]]: if fig.parts.has(q[0] + s): fig.parts[q[0] + s].visible = k == q[1]

func grasp(s: String, k: String) -> void:
	if palm[s] == k: return
	palm[s] = k
	fists()

## One act: the movement `name_` of his file, or a stroke laid over his movements (track: a name out of Strokes.TRACK), in `dur` seconds; `on` is called at `hit` (a part of the act), `done` at its end.
## More: from, to (the stretch of the movement), root (he stands still for it), slow (his speed meanwhile), k, body, chest, kin, stay, face, blow, up, ease.
func act(name_: String, o := {}) -> Dictionary:
	one = {"name": name_, "from": 0.0, "to": 1.0, "dur": 0.6, "hit": 0.5, "t": 0.0, "k": 22.0}
	one.merge(o, true)
	if one.get("track") is String: one.track = Strokes.TRACK[one.track]
	return one

## Whether the act under way has this mark.
func is_(n: String) -> bool:
	return one.has(n) and one[n]

static func toward(a: float, b: float, k: float, dt: float) -> float:
	return b + (a - b) * exp(-k * dt)

func _under(x: float, z: float) -> float: return World.floor_at(x, z, at.y + 0.25)

# ---------------------------------------------------------------- one frame

func tick(dt: float) -> void:
	var I: Hands = Main.it.hands
	var U := Combat.hero
	real = dt / 0.03 if dt < 0.0016 else dt    # a blow that lands holds his time an instant (Feel.flow)
	dash_wait = maxf(0.0, dash_wait - dt)
	_evades = maxf(0.0, _evades - dt)
	alert = U.in_fight
	var size := U.times("size")
	if _swells != grows or build != size:
		if _swells != grows:
			_grew[1] += dt
			var u: float = _grew[1] / (SURGES if grows > _grew[0] else 0.35)
			_swells = lerpf(_grew[0], grows, _surge(u) if grows > _grew[0] else smoothstep(0.0, 1.0, u)) if u < 1.0 else grows
		build = toward(build, size, 3.5, dt) if absf(build - size) > 0.002 else size
		grown = _swells * build
		fig.size = grown
		fig.scale = Vector3.ONE * grown
	if _sits and (I.run.length() > 0.05 or I.jump or alert or not one.is_empty()): sit(false)
	_wields = 2.5 if U.in_fight or Does.attacking or _deed(str(one.get("deed", ""))) or _deed(str(U.cast.get("id", ""))) else maxf(0.0, _wields - dt)
	Moves.carry(self, dt)
	if fixed != null:
		_fixed(dt)
		return
	var frog := U.is_("frog")
	var fear := U.is_("fear")
	var may := not down and U.can_move() and not U.is_("still")
	if not may or not one.is_empty() and is_("root") and one.get("t", 0.0) < one.dur * (one.hit + 0.25): I.run = Vector2.ZERO
	if not may or frog or U.has("w_bladestorm"): I.jump = false
	var fwd := I.run.y
	var side := I.run.x
	var push := minf(1.0, I.run.length())
	var moves := push > 0.05 or fear and may
	var eye: float = Main.it.view.yaw
	var face: bool = I.steer and not fear and not swim
	var g0 := World.height(at.x, at.z)
	var lv := World.water(at.x, at.z)
	var dry := deck > g0 + 0.05 and deck > lv - 0.05
	wet = 0.0 if dry else maxf(0.0, lv - g0)
	var sea := wet > (0.90 if swim else 1.22) * grown and at.y < lv - 0.6 * grown
	if sea and mount: ride(null)
	var back := fwd < -0.01 and face
	var base: float = MOVE.swim if sea else MOVE.back if back else MOVE.run
	if push < 0.92 and base > MOVE.walk and not fear: base = lerpf(MOVE.walk, base, clampf((push - 0.35) / 0.57, 0.0, 1.0))      # a stick pushed half way
	base *= U.pace() * float(Combat.stats().get("run", 1.0)) * (_pace if mount else 1.0) * (0.36 if frog else 1.0)
	var sp := base * float(one.get("slow", 1.0)) if moves else 0.0
	if not sea and wet > 0.35 * grown: sp *= 1.0 - 0.45 * minf(1.0, (wet / grown - 0.35) / 0.8)
	var w := Vector3.ZERO
	var way_ := _ahead(I, eye)
	if sp > 0.0: w = _afraid(U) if fear else (Vector3(sin(way_), 0, cos(way_)) * fwd + Vector3(-cos(way_), 0, sin(way_)) * side).normalized()
	if frog and sp > 0.0 and ground: v.y = 0.0
	var rises := (World.height(at.x + w.x * PACE, at.z + w.z * PACE) - g0) / PACE if sp > 0.0 and ground and not dry and not sea else 0.0
	hill = toward(hill, clampf(rises, -1.6, 1.6), 9.0, dt)
	sp *= 1.0 - 0.38 * smoothstep(0.85, STEEP, hill)      # the steepest he takes with shorter strides, not at a stop
	w *= sp
	var storm := U.has("w_bladestorm")
	if storm:      # a heavy thing in motion: it comes round wide, about a second after he would have it
		_heft = _heft.move_toward(w if stuck < 0.1 else Vector3.ZERO, HEFT * (1.0 if stuck < 0.1 else 4.0) * dt)
		w = _heft
		sp = w.length()
	else: _heft = Vector3(v.x, 0, v.z)
	var meant := w
	# the dodge: a third of a second the way the keys point, or back from what he faces
	if storm and I.dodge:
		Does.no("Not while you spin")
		I.dodge = false
	if I.dodge: _keen = 0.25
	if _keen > 0.0 and may and ground and not sea and dash.is_empty() and flight.is_empty() and rush.is_empty() and not mount:
		if dash_wait > 0.0:
			if I.dodge and dash_wait > _keen: Does.no("Not ready yet")
		else:
			_keen = 0.0
			_evades = EVADES
			var a := atan2(w.x, w.z) if sp > 0.0 else yaw + PI
			dash = {"t": 0.0, "x": sin(a), "z": cos(a), "back": sp == 0.0, "hop": sp == 0.0 or face and cos(a - yaw) < 0.4}
			dash_wait = DASH_WAIT * Extras.dodge_wait()
			finish()
			Does.broken("moved")
			Extras.dodged()
			Heard.play("dodge_roll_plate" if Sheet.cls == "warrior" else "dodge_roll", null, 1.0, 1.0, "dodge")
			Fx.play("dodge", {"unit": U, "way": Vector3(dash.x, 0, dash.z), "far": MOVE.dash * DASH_T * 0.69, "t": DASH_T})
			Bits.cloud(at, 0.7)
	_keen = maxf(0.0, _keen - dt)
	I.dodge = false
	if not dash.is_empty():
		dash.t += dt
		if dash.t > DASH_T: dash = {}
		else: w = Vector3(dash.x, 0, dash.z) * MOVE.dash * (1.0 - 0.62 * dash.t / DASH_T)
	if not rush.is_empty(): w = _rushes(dt)
	if shove != null:
		w += Vector3(shove.x, 0, shove.z)
		shove *= exp(-7.0 * dt)
		if shove.length() < 0.2: shove = null
	var flies := not flight.is_empty()
	if flies: w = flight.v
	_turn(dt, face, w, sp, eye)
	if rush.is_empty() and not flies: w = _slides(dt, w, dry or sea or swim)
	if ground or swim or flies or not rush.is_empty():      # a charge goes on through the air (Robin, 2026-12-30)
		v.x = w.x
		v.z = w.z
	elif still:      # a jump keeps the way it began; a jump on the spot may be nudged
		v.x = w.x * 0.45
		v.z = w.z * 0.45
	elif sp > 0.0 and U.times("falls") < 1.0:      # as slowly as a feather he may well choose where
		v.x = toward(v.x, w.x, 2.5, dt)
		v.z = toward(v.z, w.z, 2.5, dt)
	if sea or swim: _dives(dt, I, sp, w, eye)
	elif under or breath < BREATH: _breathes(dt)
	below = toward(below, 1.0 if under else 0.0, 7.0, dt) if absf(below - float(under)) > 0.004 else float(under)
	if I.jump and (ground or swim) and not under and not flies and rush.is_empty() and (slid <= 0.0 or _hops > 0):
		v.y = 4.2 if swim else float(MOVE.jump) if slid <= 0.0 else 2.4
		if slid > 0.0: _hops -= 1
		ground = false
		still = sp == 0.0
		air = 0.0
		jumped = true
		leapt = minf(1.25, Vector2(w.x, w.z).length() / float(MOVE.run))
		_arc = 0.0
		lead = -1.0 if gait > 0.25 and gait < 0.75 else 1.0
		Does.broken("moved")
		Snd.play("jump", 0.8)
		if randf() < 0.4: Heard.play("hero_%s_jump" % Heard.sex(), null, 0.5)
	I.jump = false
	var was := at
	_go(dt, dry)
	if flies: _carried(dt)
	else: _stand(dt, Vector2(v.x, v.z).length() * dt)
	_steps(dt, sp)
	_whirls(dt)
	_show(dt, I, face, back, fwd, side, moves, sp, was, meant)
	face_to = null

## In fear he runs from whoever frightened him, a little to and fro.
func _afraid(U: Unit) -> Vector3:
	var from := at - Vector3(sin(yaw), 0, cos(yaw))
	for a in U.auras: if a.get("fear") and a.get("src"): from = (a.src as Unit).at
	var u := Vector3(at.x - from.x, 0, at.z - from.z)
	u = u.normalized() if u.length() > 0.1 else Vector3(sin(yaw), 0, cos(yaw))
	return u.rotated(Vector3.UP, sin(Main.it.clock * 2.1) * 0.7)

## Over the ground at somebody; a wall, deep water or an edge ends it.
func _rushes(dt: float) -> Vector3:
	var to: Unit = rush.to
	rush.t += dt
	var d := Vector3(to.at.x - at.x, 0, to.at.z - at.z)
	var left := d.length() - to.r - 0.35 - float(rush.r)
	var u := d.normalized()
	if not ground and not swim:      # out of a jump or over an edge he comes down on whom he charges, and strikes him when he is as low
		v.y = minf(v.y, -1.5)
		if left <= 0.05 and at.y - to.at.y > 1.5 and not to.dead and rush.t < 2.5: return Vector3.ZERO
	var n := at + u * 0.8
	var blocked: bool = World.water(n.x, n.z) - World.height(n.x, n.z) > 1.1 and World.floor_at(n.x, n.z, at.y) < World.water(n.x, n.z) - 0.6
	if dt > 0.004: rush.stuck = float(rush.stuck) + dt if got < float(rush.speed) * 0.3 and rush.t > 0.12 else 0.0
	if left <= 0.05 or to.dead or blocked or rush.stuck > 0.16 or rush.t > 2.5:
		var on: Callable = rush.on
		var there := left <= 0.3 and not to.dead
		rush = {}
		v = Vector3.ZERO
		on.call(there)
		return Vector3.ZERO
	return u * minf(float(rush.speed), left / maxf(dt, 0.008))

func _carried(dt: float) -> void:
	var F := flight
	F.t += dt
	var u := clampf(F.t / F.of, 0.0, 1.0)
	var fl := maxf(World.height(at.x, at.z), World.floor_at(at.x, at.z, at.y + 0.3))
	fl = maxf(fl, World.water(at.x, at.z) - 1.18)
	if F.high > 0.05:
		var y1 := maxf(World.floor_at(F.to.x, F.to.z, maxf(F.to.y, F.y0) + 1.0), World.water(F.to.x, F.to.z) - 1.18)
		at.y = maxf(lerpf(F.y0, y1, u) + 4.0 * float(F.high) * u * (1.0 - u), fl)
		ground = false
		air += dt
		_arc = u
	else: at.y = fl if at.y - fl < 1.2 else at.y - 8.0 * dt
	if u < 1.0: return
	flight = {}
	v = Vector3.ZERO
	if at.y - fl > 0.5:      # a wall stopped him on his way: he comes down where he is
		ground = false
		v.y = -4.0
	else:
		at.y = fl
		ground = true
		jumped = false
		land = 1.0 if F.high > 0.4 else 0.0
	if (F.on as Callable).is_valid(): F.on.call()

func spun() -> float: return _spun

## Round and round; when it is over the last turn is brought to its end.
func _whirls(dt: float) -> void:
	if whirls > 0.0:
		whirls -= dt
		_spin_v = toward(_spin_v, TAU / 0.5 if Combat.hero.has("w_bladestorm") else 14.5, 8.0, dt)      # Bladestorm: one turn to each blow
		_spun += _spin_v * dt
		if whirls <= 0.0 or not twin or storms: _spun = fposmod(_spun, TAU)
	elif _spun > 0.0:
		_spun += maxf(2.5, (TAU - _spun) * 9.0) * dt
		if _spun >= TAU: _spun = 0.0
	else: storms = false

## Where "forward" is: where the eye looks. But while only the eye is turned (the left button or the wheel) he keeps the way he runs, and goes on so afterwards until he steers or takes other keys.
func _ahead(I: Hands, eye: float) -> float:
	if I.steer or I.run == Vector2.ZERO or not I.look and not I.run.is_equal_approx(_ran): _keeps = NAN
	elif I.look and is_nan(_keeps): _keeps = eye + I.turn.x      # as it was before this frame's turn
	_ran = I.run
	return eye if is_nan(_keeps) else _keeps
const HEFT := 7.0                  ## Bladestorm: metres a second he can change his way by in each second: a second and a half to turn right round
var _heft := Vector3.ZERO
var _keeps := NAN
var _ran := Vector2.ZERO

func _turn(dt: float, face: bool, w: Vector3, sp: float, eye: float) -> void:
	var to := yaw
	if turn_to != null and not one.is_empty(): to = turn_to
	elif not rush.is_empty() or not flight.is_empty(): to = atan2(w.x, w.z) if w.length() > 0.5 and (not rush.is_empty() or flight.his) else yaw
	elif not dash.is_empty(): to = eye if face else yaw if dash.back else atan2(w.x, w.z)
	elif sp <= 0.0 and face_to != null and (is_("blow") or Does.engaged() or not Combat.hero.cast.is_empty()): to = face_to      # he strikes and casts at whom he chose, wherever the eye looks
	elif face: to = eye
	elif sp > 0.0: to = atan2(w.x, w.z)
	elif face_to != null: to = face_to
	var d := angle_difference(yaw, to) * (1.0 - exp(-(34.0 if is_("blow") and sp <= 0.0 else 26.0 if face else 15.0) * dt))
	yaw = wrapf(yaw + d, -PI, PI)
	if dt > 0.0: turned = toward(turned, d / dt, 8.0, dt)

## Where the land is too steep to stand on: down it, quicker and quicker; across it he may still steer, up it he may not. What he stands on himself (a stone, a stair) holds him, and so does what stops his slide.
func _slides(dt: float, w: Vector3, firm: bool) -> Vector3:
	if firm: _hops = 1
	if firm or not ground:
		slid = 0.0 if firm else slid
		return w
	var q := World.normal(at.x, at.z)
	var steep := sqrt(maxf(0.0, 1.0 - q.y * q.y)) / maxf(0.01, q.y)
	if slid > 1.5 and got < 0.35: _held += dt
	else: _held = 0.0
	if _held > 0.3: _hold_at = at
	var holds := _hold_at.distance_to(at) < 0.5
	if holds or steep < (SLIDES if slid <= 0.0 else 1.0):
		slid = 0.0
		if holds or steep < 1.0: _hops = 1
		return w
	slid = minf(10.0, slid + 14.0 * dt)
	var down := Vector3(q.x, 0, q.z).normalized()
	w = (w - down * minf(0.0, w.dot(down))) * 0.5
	if fmod(Main.it.clock, 0.16) < dt: Bits.burst("dust", at + Vector3(0, 0.05, 0), 2, 0.4)
	return w + down * slid / sqrt(1.0 + steep * steep)

## Where he goes, in steps no longer than a hand, sliding along what he meets.
func _go(dt: float, dry: bool) -> void:
	var far := Vector2(v.x, v.z).length() * dt
	var n := maxi(1, ceili(far / 0.12))
	for i in n:
		var to := World.push(Vector3(at.x + v.x * dt / n, at.y, at.z + v.z * dt / n), MOVE.r)
		var nx := to.x
		var nz := to.z
		var run := Vector2(nx - at.x, nz - at.z).length()
		if ground and not dry and run > 1e-5 and not (swim and World.height(nx, nz) < at.y):   # too steep to walk up: along it (what lies under a swimmer does not stop him)
			var h0 := World.height(at.x, at.z)
			if _too_steep(nx, nz, h0, run):
				var q := World.normal(nx, nz)
				var m := maxf(0.001, Vector2(q.x, q.z).length())
				var out := ((nx - at.x) * q.x + (nz - at.z) * q.z) / m
				nx -= q.x / m * out
				nz -= q.z / m * out
				if _too_steep(nx, nz, h0, run):
					nx = at.x
					nz = at.z
		elif not ground and flight.is_empty() and run > 1e-5 and World.height(nx, nz) > at.y + 0.02:      # in the air a wall of the land stops him too: a jump at it does not set him on it
			var q := World.normal(nx, nz)
			if q.y < 1.0 / sqrt(1.0 + SLIDES * SLIDES):
				var m := maxf(0.001, Vector2(q.x, q.z).length())
				var out := minf(0.0, ((nx - at.x) * q.x + (nz - at.z) * q.z) / m)
				nx -= q.x / m * out
				nz -= q.z / m * out
				if World.height(nx, nz) > at.y + 0.02:
					nx = at.x
					nz = at.z
		at.x = nx
		at.z = nz

## What stops him is a slope over his whole next pace; asked of every hand's breadth, one uneven bit stopped him dead.
func _too_steep(nx: float, nz: float, h0: float, run: float) -> bool:
	var up := World.height(nx, nz) - h0
	if up <= run * 1.25: return false
	if up > LEDGE: return true
	var k := PACE / maxf(1e-5, Vector2(nx - at.x, nz - at.z).length())
	return World.height(at.x + (nx - at.x) * k, at.z + (nz - at.z) * k) - h0 > STEEP * PACE

## On the ground, in the water or in the air.
func _stand(dt: float, far: float) -> void:
	var g := World.height(at.x, at.z)
	var fl := maxf(g, World.floor_at(at.x, at.z, at.y))
	deck = fl if fl > g + 0.02 else -INF
	var lv := World.water(at.x, at.z)
	var rest := lv - 1.18 * grown
	var deep := lv - g > (0.90 if swim else 1.22) * grown and not deck > lv - 1.1 * grown
	var was := swim
	if deep and (was and ground or at.y <= rest + 0.06 and (v.y <= 0.0 or ground)):   # the water carries him: he goes under by the speed he came with, and rides the swell
		if not was:
			if v.y < -2.4:
				Bits.splash(at.x, at.z, minf(1.6, -v.y / 5.0))
				Snd.play("splash", minf(1.0, -v.y / 7.0))
			jumped = false
		if not under and at.y < rest - 1.6: under = true      # he fell deep
		if under:
			if v.y > 0.0 and World.clear(at + Vector3(0, 0.9, 0), at + Vector3(0, 1.75 * grown, 0)) < 1.0: v.y = 0.0      # a roof, a hull
			var low := minf(fl, maxf(g, rest))
			at.y += v.y * dt
			if at.y <= low:      # the bottom
				at.y = low
				v.y = maxf(v.y, 0.0)
			ground = true
			swim = true
			if at.y >= rest - 0.03 and v.y >= 0.0:
				under = false
				at.y = minf(at.y, maxf(rest, g))
				v.y = minf(v.y, 1.6)
				_splashes("dive_out")
				if spent or below_for > 8.0: Combat.later(0.3, func() -> void: Feel.sound("hero_gasp", null, 1.0, 1.0, "swim"))
				below_for = 0.0
				spent = false
			return
		v.y += ((rest - at.y) * 44.0 - v.y * 7.5) * dt
		at.y = maxf(g, at.y + v.y * dt)
		ground = true
		swim = true
		return
	swim = false
	if under:      # he comes out on foot
		under = false
		spent = false
	if was and not deep: v.y = 0.0
	if ground and not deep:
		if at.y - fl > 0.55 + far * 1.2:
			ground = false
			still = false
			air = 0.0
			_arc = 0.5
			v.y = 0.0
		else:
			at.y = fl
			return
	ground = false
	var falls_ := Combat.hero.times("falls") if v.y < 0.0 else 1.0
	v.y -= MOVE.g * falls_ * dt
	if falls_ < 1.0: v.y = maxf(v.y, -14.0 * falls_)
	at.y += v.y * dt
	air += dt
	if v.y > 0.0: at.y = maxf(at.y, g)      # he leaps up a hill faster than he rises: along it, not into it (Dale: on the Starwyrm he went 3 m under)
	if at.y > fl or v.y > 0.0: return
	var hard := -v.y
	at.y = fl
	land = minf(1.0, hard / 11.0)
	v.y = 0.0
	ground = true
	if jumped and leapt > 0.3:       # he runs on from the foot he reached out with
		gait = 0.57 if lead > 0.0 else 0.07
		going = true
	jumped = false
	if lv - g > 0.12 and not deck > lv:
		Bits.splash(at.x, at.z, minf(1.0, hard / 9.0))
		Snd.play("splash", minf(0.8, hard / 10.0))
	elif hard > 4.5:
		if deck == -INF: Bits.burst("dust", at + Vector3(0, 0.04, 0), 5, 0.5)
		Snd.play("land", minf(1.0, hard / 9.0))

## Down with Ctrl, up with Space, and forward the way he looks (the eye looks a little down on him by itself: that much counts as straight on). At the bottom he goes along it.
func _dives(dt: float, I: Hands, sp: float, w: Vector3, _eye: float) -> void:
	var U := Combat.hero
	var may := not down and U.can_move()
	if not under:
		_breathes(dt)
		if swim and not _told and World.water(at.x, at.z) - World.height(at.x, at.z) > 3.0:      # once a day he is told how
			_told = true
			Ui.say("%s: dive     %s: up again" % [Ui.key_of("dive"), Ui.key_of("jump")])
		if I.down and may and not spent and swim and not one.get("root", false) and World.water(at.x, at.z) - World.height(at.x, at.z) > 1.9 * grown:
			finish()      # a blow under way is done first: down there he strikes nobody
			under = true
			v.y = minf(v.y, -2.0)
			_splashes("dive_in")
		return
	var climb := 0.0
	if may and sp > 0.0:
		var a: float = Main.it.view.pitch - 0.24
		a = signf(a) * maxf(0.0, absf(a) - 0.10) * (I.run.y if absf(I.run.y) > 0.05 else 0.0)
		a = clampf(a * 1.15, -1.45, 1.45)
		climb = -sin(a) * sp
		v.x = w.x * cos(a)
		v.z = w.z * cos(a)
	if may: climb = clampf(climb + (float(I.up) - float(I.down)) * SINKS, -3.4, 3.4)
	if climb >= 0.0 and at.y > World.water(at.x, at.z) - (1.18 + 0.7) * grown: climb = maxf(climb, 1.0)      # so near the top the water lifts him
	_breathes(dt)
	if spent: climb = 3.6
	elif down: climb = 1.0
	v.y = toward(v.y, climb, 5.0, dt)

func _breathes(dt: float) -> void:
	if under: below_for += dt
	if under and not Combat.hero.has("gills"):
		var was := breath
		breath = maxf(0.0, breath - dt)
		if breath < 6.0 and breath > 0.0 and int(was / 2.0) != int(breath / 2.0): Feel.sound("breath_low", null, 0.8, 1.0, "swim")      # his heart, every two seconds of the last six
		if breath <= 0.0 and not spent:
			spent = true
			Does.no("Out of breath")
			Feel.sound("breath_out", null, 1.0, 1.0, "swim")
			Dive.puff(spot("mouth"), 12, 0.12)
	else: breath = minf(BREATH, breath + dt * 14.0)

## Through the water's face, either way.
func _splashes(n: String) -> void:
	Bits.splash(at.x, at.z, 0.55)
	Feel.sound(n, null, 0.8, 1.0, "splash")
	if n == "dive_in": Dive.puff(at + Vector3(0, 0.7, 0), 16, 0.4, Vector3(0, -1.0, 0))

## His feet are heard; a swimmer leaves rings.
func _steps(dt: float, sp: float) -> void:
	if swim:
		_paces += dt
		if under:
			if v.length() > 0.6 and _paces > 0.9:
				_paces = 0.0
				Feel.sound("swim_under", null, 0.4, 1.0, "swim")
			return
		if sp > 0.0 and _paces > 0.62:
			_paces = 0.0
			_side = -_side
			if _side > 0.0: Snd.play("swim", 0.7)
			Bits.ring(Vector3(at.x + sin(yaw) * 0.5, World.water(at.x, at.z) + 0.02, at.z + cos(yaw) * 0.5), 0.7, 0.6, 1.2)
		return
	if not ground or not dash.is_empty() or mount: return
	var q := Vector2(v.x, v.z).length()
	_paces += q * dt / grown
	if _paces < (1.75 if q > 7.0 else 1.5 if q > 5.0 else 1.15 if q > 2.6 else 0.72): return
	_paces = 0.0
	_side = -_side
	if aloud: Snd.foot("wood" if deck > World.height(at.x, at.z) + 0.05 else World.ground(at.x, at.z), clampf(0.9 * grown, 0.5, 1.3), null, clampf(pow(grown, -0.7), 0.7, 1.4))
	if build > 1.1 and speed > 0.5: Bits.burst("dust", at + Vector3(0, 0.04, 0), 5, 0.5, 1.2)

# ---------------------------------------------------------------- how it looks

func _show(dt: float, I: Hands, face: bool, back: bool, fwd: float, side: float, moves: bool, sp: float, was: Vector3, meant: Vector3) -> void:
	# his feet at once, his body turned toward the way he goes
	var o := 0.0
	var l := 0.0
	var rev := back
	if face and moves:
		var a := -atan2(side, fwd)
		rev = absf(a) > 1.6
		if rev: a = wrapf(a + PI, -PI, PI)
		o = clampf(a, -PI / 4.0, PI / 4.0)
		l = a - o
	if ground or not jumped:
		off = toward(off, o, 11.0, dt)
		leg = toward(leg, l, 11.0, dt)
	drawn = toward(drawn, at.y, 28.0, dt) if ground and not swim else at.y
	drawn = clampf(drawn, at.y - 0.35, at.y + 0.35)
	land = toward(land, 0.0, 9.0, dt)
	sink = toward(sink, (0.17 if sp > 0.0 else 0.27) if swim else 0.0, 6.0, dt)
	if not under: tilt = toward(tilt, ((0.55 if wields() else 1.34) if sp > 0.0 else 0.10) if swim else 0.0, 6.0, dt)      # who fights has his chest out of the water
	if under:      # along the way he goes, head first; upright where he only hangs there
		var q := Vector2(v.x, v.z).length()
		tilt += (toward(tilt, clampf(PI * 0.5 + atan2(-v.y, maxf(q, 0.05)) * 0.8, 0.25, 2.5) if v.length() > 0.5 else 0.12, 5.0, dt) - tilt) if below > 0.02 else 0.0
	lean = toward(lean, clampf(turned * -0.035, -0.20, 0.20) if sp > RUNS and ground and not face else 0.0, 7.0, dt)
	var hopping: bool = not dash.is_empty() and dash.hop
	var a := yaw + off + (_spun if twin and not storms else 0.0)      # the turning is in his movements spin_loop and bladestorm_loop
	var y := drawn + (tilt * 0.77 - land * 0.05 - sink) * grown
	if hopping: y += sin(PI * minf(1.0, dash.t / DASH_T)) * 0.15
	var turn := Vector3(tilt, a, lean)
	if down:           # fallen: he comes to lie along the ground, whichever way it slopes
		var sx := sin(a)
		var sz := cos(a)
		var u := minf(1.0, one.get("t", 9.0))
		var e := u * u * (3.0 - 2.0 * u)
		var hd := _under(at.x - sx * 1.35 * grown, at.z - sz * 1.35 * grown)
		var ft := _under(at.x + sx * 0.35 * grown, at.z + sz * 0.35 * grown)
		var lf := _under(at.x - sx * 0.5 + sz * 0.3, at.z - sz * 0.5 - sx * 0.3)
		var rt := _under(at.x - sx * 0.5 - sz * 0.3, at.z - sz * 0.5 + sx * 0.3)
		turn = Vector3(clampf(atan2(hd - ft, 1.7 * grown), -0.5, 0.5) * e, a, clampf(atan2(lf - rt, 0.6), -0.5, 0.5) * e)
		y += clampf(ft + (hd - ft) * 0.35 / 1.7 - at.y - 0.05, -0.5, 0.5) * e
	fig.position = Vector3(at.x - sin(a) * tilt * 0.7 * grown, y, at.z - cos(a) * tilt * 0.7 * grown)
	if below > 0.0:      # there he turns about his middle
		var c := lerpf(0.95, 0.75, sin(tilt))
		var o_ := 0.9 * sin(tilt) * grown
		fig.position = fig.position.lerp(Vector3(at.x - sin(a) * o_, at.y + (c - 0.9 * cos(tilt)) * grown, at.z - cos(a) * o_), below)
	fig.rotation = turn
	position = at
	if mount: _rides()
	# what his legs do is what he means to do, not what shoves him; and where a wall holds him he stands
	if dt > 0.004: got = toward(got, Vector2(at.x - was.x, at.z - was.z).length() / dt, 14.0, dt)
	if sp <= 0.2: stuck = 0.0
	elif ground and not swim and dash.is_empty(): stuck = stuck + dt if got < sp * 0.25 else 0.0
	speed = 0.0 if stuck > 0.12 else Vector2(v.x, v.z).length() if not ground or swim or not dash.is_empty() else sp if sp > 0.2 else 0.0
	var way := -1.0 if rev else 1.0
	rearward = rev
	var r := 1.0
	var k := 13.0
	clip = "idle"
	if swim:
		clip = "swim" if sp > 0.0 or under and v.length() > 0.7 else "tread"
		r = 1.05 if clip == "swim" else 0.8
	elif not ground and (jumped or air > 0.12):
		clip = "leap"
		k = 18.0
	elif speed > 0.2:
		if speed < 2.6:
			clip = "walk"
			r = speed / 1.43 * way * (1.25 if rev else 1.0)
		elif speed < RUNS:
			clip = "jog"
			r = 24.0 / 30.0 * speed / 2.55 * way
		else:
			clip = "run"
			r = 22.0 / 30.0 * minf(speed, 9.0) / 3.77 * way
	if speed > 0.2 and ground and not swim: r /= lerpf(1.0, grown, 0.75)      # short legs go faster over the same ground, long ones slower
	stands = speed <= 0.2 and not swim and ground
	fast = speed > SPRINTS and not face
	backing = rev and clip == "walk"
	_bend = 0.0
	if swim or not ground or down: pass
	elif whirls > 0.0 or not rush.is_empty(): pass
	elif not dash.is_empty(): _bend = 0.28 if hopping else 0.0
	elif is_("root"): pass
	elif speed > SPRINTS and not face: _bend = 0.26
	elif speed > RUNS and not face: _bend = 0.06
	if mount: clip = _seat_clip()
	_clips(dt, r, k, sp > 0.2)

## What his legs do and what his arms do: an act over all, else as the legs go; then his body over the movements (src/body/body.gd).
func _clips(dt: float, r: float, k: float, moving: bool) -> void:
	var lo := clip
	var up := clip
	var rl := r
	var ru := r
	var kl := k
	var ku := k
	var hopping: bool = not dash.is_empty() and dash.hop
	var h := hold
	if not dash.is_empty():
		_dashed = 0.0
		_hopped = hopping
	else: _dashed += dt
	if _dashed < 0.10:       # he comes out of a dash as he went in, not in one frame
		kl = 4.0 + _dashed * 110.0
		ku = kl
	if not dash.is_empty() and one.is_empty():
		lo = "sneak" if hopping else "dodge"
		up = lo
		kl = 10.0 + minf(20.0, dash.t * 260.0)
		ku = kl
	if not h.is_empty():
		if h.has("begins") and fig.up.act(h.name).w < 0.01:      # it begins somewhere on its way
			fig.up.act(h.name).t = h.begins * fig.span(h.name)
			fig.low.act(h.name).t = fig.up.act(h.name).t
		up = h.name
		ru = h.get("rate", 1.0)
		ku = h.get("k", 14.0)
		if h.get("full") and not moving and not swim or h.get("legs"):
			lo = up
			rl = ru
			kl = ku
	# at rest he looks about him now and then
	var rest := clip == "idle" and stands and one.is_empty() and h.is_empty() and stance == null and dash.is_empty() and fixed == null
	if rest:
		_idle -= dt
		if _idle < 0.0:
			lo = "idle_look"
			up = lo
			rl = 1.0
			ru = 1.0
			kl = 5.0
			ku = 5.0
			if _idle < -6.2: _idle = 8.0 + randf() * 7.0
	else: _idle = maxf(_idle, 5.0)
	var o := one
	var over_ := ""      # up in the air, before he comes down with the blow
	var acts := not o.is_empty()
	var tracked: bool = acts and o.get("track") != null
	if acts:
		var hurts := is_("hurt")
		o.t += maxf(dt, real) if hurts and o.t < 0.05 else dt
		var u := minf(1.0, o.t / o.dur)
		var e := u
		if o.get("bite") and u > o.hit:      # the blade stays in what it struck a moment, and is drawn back
			var c := smoothstep(0.30, 1.0, (u - o.hit) / (1.0 - o.hit))
			e = o.hit * (1.0 - 0.42 * c) if tracked else o.at - 0.17 * c
		elif o.has("ease"): e = o.ease.call(u)
		elif o.get("warp", 0.0) > 0.0: e = u / o.hit * o.warp if u < o.hit else o.warp + (u - o.hit) / (1.0 - o.hit) * (1.0 - o.warp)
		if o.get("ready", 0.0) > 0.0 and not flight.is_empty() and u >= o.ready and flight.of - flight.t > o.dur * (o.hit - o.ready):      # up over him, and held there while he falls
			o.t = o.dur * o.ready
			u = o.ready
			e = u
			if o.get("air"): over_ = "leap_up" if flight.t < 0.36 else "leap_air"
		if not o.get("did") and u >= o.hit:
			o.did = true
			if o.get("on"): o.on.call()
		if not tracked:
			up = o.get("up", o.name)
			if o.has("up"): ru = 1.0
			ku = o.k
			if o.get("full", true) and not moving and ground and not swim or (o.get("root") or o.get("air")) and (down or not swim):      # a swimmer's legs swim on
				lo = o.name
				kl = o.k
			if over_:
				up = over_
				lo = over_
		o.q = o.from + (o.to - o.from) * e
		if u >= 1.0 and not o.get("stay"):
			if is_same(one, o): one = {}
			if o.get("done"): o.done.call()
	var L := fig.low
	var U := fig.up
	# one clock for the steps of walk, jog and run, so that one passes into the other on the same foot; from a stand it begins with a push
	var gc := GO.has(lo)
	if gc:
		if not going: gait = 0.45 if r < 0.0 else gait if not dash.is_empty() else 0.30
		gait = fposmod(gait + rl * dt / fig.span(lo), 1.0)
		going = true
	elif dash.is_empty(): going = false
	L.mix(lo, rl, dt, kl)
	U.mix(up, ru, dt, ku)
	for n: String in GO:
		var q := fposmod(gait + GO[n], 1.0)
		L.act(n).set_part(q)
		U.act(n).set_part(q)
	if over_ == "leap_up":
		U.act(over_).set_part(flight.t / 0.4)
		L.act(over_).set_part(flight.t / 0.4)
	elif over_: pass
	elif acts and not tracked:
		if not o.has("up"): U.act(o.name).set_part(o.q)
		if lo == o.name: L.act(o.name).set_part(o.q)
	elif not acts and h.get("at") != null:
		U.act(h.name).set_part(h.at)
		if lo == h.name: L.act(h.name).set_part(h.at)
	if not dash.is_empty() and not acts and not hopping:
		var q: float = dash.t / DASH_T * 0.56
		L.act("dodge").set_part(q)
		U.act("dodge").set_part(q)
		if dash.t > 0.17: gait = 0.80
	if lo == "leap":
		var q := 0.98 * (minf(1.0, air / 0.8) if jumped else 0.6)
		L.act("leap").set_part(q)
		if up == "leap": U.act("leap").set_part(q)
	elif lo == up and not gc and not (acts and not tracked) and not h.has("at") and dash.is_empty(): U.act(up).t = L.act(lo).t
	_stows()
	L.advance(dt)
	U.advance(dt)
	fig.sample()
	_pose(dt, o, acts, tracked, hopping, rest, lo, up)
	body.tick(dt)
	fig.write()
	fig.pale(real)
	hang.swing_hair(dt)
	hang.swing_soft(dt)
	hang.coat = 0.12 if mount else 0.05 if not ground else 0.02      # off the saddle, off his legs as he jumps
	hang.swing_cape(dt, swim, func(x: float, z: float) -> float: return World.height(x, z)) if down else hang.swing_cape(dt, swim)
	_face(dt)

## How far on its way his leap is: up by his own speed, down by how soon he will meet what lies under him there, a ledge or a slope.
func _aloft() -> float:
	if v.y > 0.0: _arc = maxf(_arc, 0.5 - 0.5 * minf(1.0, v.y / float(MOVE.jump)))
	else:
		var x := at.x + v.x * 0.2
		var z := at.z + v.z * 0.2
		var under := World.floor_at(x, z, at.y)
		under = maxf(under, World.water(x, z) - 1.18)
		var deep := maxf(0.0, at.y - under)
		var soon := (v.y + sqrt(v.y * v.y + 2.0 * float(MOVE.g) * deep)) / float(MOVE.g)
		_arc = maxf(_arc, minf(1.0, maxf(0.5, 1.0 - 0.5 * soon / 0.40)))
	return _arc

## The pose laid over the movements, and all else that is asked of the body this frame.
func _pose(dt: float, o: Dictionary, acts: bool, tracked: bool, hopping: bool, rest: bool, lo: String, up: String) -> void:
	var B := body
	var F := fixed != null
	var blow: bool = acts and o.get("blow", false)
	var hurts: bool = acts and o.get("hurt", false)
	var on_haft: bool = stance != null and (stance.haft != 0.0 or stance.track != null and stance.track.two) or reach.L is Dictionary and reach.L.has("haft")
	var two: bool = in_hand.has("R") and not in_hand.has("L") and not bears() and (o.track.two if tracked else on_haft)
	if two != _both:
		_both = two
		fists()
		B.left.known = false
	var P: Body.Pose = null
	var key: Variant = null
	var aloft := not ground and not swim and not F and not down and (jumped or air > 0.12)
	if tracked:
		var q := pow(o.t / 0.07, 2.0) * 160.0
		var sl := minf(1.0, 0.40 + o.t / 0.03 * 0.60) if blow else 1.0
		P = _shown
		P.track = o.track
		P.u = o.q
		P.k = 42.0 + q
		P.kh = (50.0 + q) * sl
		P.kin = o.get("kin", 48.0) * sl
		P.cap = blow and o.q < o.hit * 0.6
		P.body = o.get("body", 1.0)
		P.chest = o.get("chest", 1.0)
		P.head = 1.0 if o.track.has_hd else -1.0
		P.free = o.has("kick") or not swim and is_("root") or o.get("ready", 0.0) > 0.0 and (not ground or o.q < 0.72)      # running too he gets his leg up; and in the air there is no ground to run on
		P.sway = false
		key = o
	elif hopping and not acts:
		var d := Vector3(dash.x, 0, dash.z).rotated(Vector3.UP, -yaw)
		P = _free_pose(Strokes.hop(dash.t / DASH_T, d.x, d.z), 60.0, 60.0)
		key = "free"
	elif aloft and not acts:
		P = _free_pose(Strokes.leap(_aloft(), leapt, lead, clampf((-v.y - 10.0) / 4.0, 0.0, 1.0), air), 34.0, 26.0)
		var free: bool = stance == null and hold.is_empty()
		P.chest = 1.0 if free else 0.0
		P.kh = 26.0
		# what lies easy in his hand goes with the arm; a spear, a shield stay as they are carried
		P.has_r = free and (reach.R == null or is_same(reach.R, Moves.LOW) or is_same(reach.R, Moves.HIGH))
		P.has_l = free and reach.L == null and not in_hand.has("L")
		key = "free"
	elif acts and not blow: P = null
	elif stance != null: P = stance
	elif land > 0.12 and stands and not F and not acts:
		P = _free_pose(Strokes.POSE.crouch.v, 20.0, 20.0 * land + 6.0)
		P.free = false
		P.body = minf(0.8, land * 1.4)
		P.chest = minf(0.6, land)
		P.head = 0.0
		key = "land"
	if key == null and P != null: key = P
	B.clear()
	B.take(P)
	# a stance taken up is reached for, not put on: slower out of a stroke
	if not is_same(key, _key0) and not (key is String and _key0 is String and key == _key0):
		_fresh = 0.0
		_hot = _key0 is Dictionary
		_key0 = key
	else: _fresh += dt
	if P != null and not tracked and _fresh < (0.10 if _hot else 0.034):
		B.kh = minf(B.kh, 28.0 if _hot else 45.0)
		B.kin = minf(B.kin, 26.0 if _hot else 32.0)
		B.cap = true
	_glance = toward(_glance, 1.0 if rest and _idle < 0.0 else 0.0, 5.0, dt)
	var spread := 0.0
	if hurts and tracked: spread = 1.1 * (1.0 - o.t / o.dur)
	_wing = toward(_wing, spread, 40.0 if hurts else 14.0, maxf(dt, real) if hurts else dt)
	_bow = toward(_bow, 0.0 if F or P != null and P.chest != 0.0 else _bend + bowed, 10.0, dt)
	_long = toward(_long, 1.19 if fast else 0.8 if backing and speed > 0.2 else 1.0, 6.0 if fast else 9.0, dt)
	B.real = real
	B.yaw = yaw
	B.off = off
	B.leg = 0.0 if F else leg
	B.stand = stands and not F and not down and dash.is_empty() and not (acts and not tracked and o.get("root", false)) and whirls <= 0.0 and _spun <= 0.0
	B.rigid2 = not dash.is_empty() and not hopping or _spun > 0.0
	B.rigid = F or down or swim or tilt > 0.05 or mount != null
	if swim: B.nod = lerpf((-0.30 if wields() else -0.62) if speed > 0.2 else -0.16, -0.25, below)
	elif ground and not stands: B.dy = -0.11 * land      # his knees take it as he runs on
	B.stride = _long
	if lo in ["walk", "jog", "run"] and not (F or down or swim) and dash.is_empty() and ground:
		B.step = "sprint" if fast else lo
		B.step_u = fig.low.act(lo).t / fig.span(lo)
	B.step_up = up in ["walk", "jog", "run"]
	B.alive = 0.0 if P != null and P.by_q else 1.0
	B.felt = dash.is_empty() and shove == null and flight.is_empty() and rush.is_empty() and not F and not down
	B.glance = _glance
	B.wing = _wing
	if stands and P != null and (P.sway or P.by_q): B.poise = 1.0
	if (not dash.is_empty() or _dashed < 0.4) and not _hopped: B.least = 0.56
	B.numb = hurts and o.t < 0.05
	B.calm = rest
	B.still = stands
	B.quick = 1.0 if blow else 0.0
	B.lean = _bow * (0.4 if P != null else 1.0)
	_tipped = toward(_tipped, 8.0 if fast else 0.0, 8.0, dt)
	B.pelvis = _tipped if _tipped > 0.02 else 0.0
	B.twist = twist
	B.pitch = pitch
	B.look = fixed.get("look") if F else null if down or swim else look
	B.out = 4.0 + _dashed * 80.0 if _hopped and _dashed < 0.10 else 14.0 if acts else 10.0
	B.puff = 2.5 if Combat.hero.has("w_second_wind") else 1.8 if fast else 1.0
	B.gait = gait
	B.one_hand = not bears()
	B.empty_l = B.one_hand and not in_hand.has("L") and reach.L == null and not F
	B.reach_r = reach.R if reach.R != null else {}
	B.reach_l = reach.L if reach.L != null else {}
	if bears() and not (F or down or swim): B.laden = 0.55 if alert else 1.15 if fast else 1.0
	if not (F or swim or down):
		B.earth = _under
		if not (aloft or hopping or tilt > 0.05): B.floor_at = _under

func _free_pose(v_: PackedVector4Array, k: float, kin: float) -> Body.Pose:
	var P := _shown
	P.track = null
	P.v = v_
	P.k = k
	P.kin = kin
	P.kh = 60.0
	P.has_r = false
	P.has_l = false
	P.free = true
	P.body = 1.0
	P.chest = 1.0
	P.head = -1.0
	P.cap = false
	P.sway = false
	return P

## Sitting, lying or riding: he is where he is put, and only his body moves. hero.fixed = {"x": 3, "y": 0, "z": 4, "yaw": 0, "clip": "sit_ground"}
func _fixed(dt: float) -> void:
	var F: Dictionary = fixed
	Main.it.hands.jump = false
	Main.it.hands.dodge = false
	v = Vector3.ZERO
	speed = 0.0
	at = Vector3(F.x, F.y, F.z)
	drawn = at.y
	yaw = F.yaw
	off = 0.0
	leg = 0.0
	ground = true
	swim = false
	stands = true
	dash = {}
	one = {}
	stance = null
	position = at
	fig.position = at
	fig.rotation = Vector3(F.get("tilt", 0.0), yaw, F.get("roll", 0.0))
	clip = F.clip
	hold = {"name": F.clip, "rate": F.get("rate", 1.0), "full": true, "k": F.get("k", 9.0)}
	if F.has("at"): hold.at = F.at
	_clips(dt, hold.rate, hold.k, false)

## On a mount: it goes where he goes, and he sits where its `seat` is.
func _rides() -> void:
	if not is_instance_valid(mount):
		mount = null
		return
	mount.global_position = Vector3(at.x, drawn, at.z)
	mount.rotation.y = yaw + off
	mount.scale = Vector3.ONE * build      # what he rides has had of it too
	var s := mount.find_child("seat", true, false) as Node3D
	var p := s.global_position if s else at + Vector3(0, 1.1, 0)
	fig.position = p - Vector3(0, fig.at.y * fig.size, 0)

func _seat_clip() -> String:
	var n := "ride_run" if speed > 0.4 else "ride_idle"
	return n if fig.has_clip(n) else "sit"

## He blinks, his brows go down in a fight, his teeth show in a heavy blow and when he is hurt.
func _face(dt: float) -> void:
	var hurts: bool = is_("hurt") or one.get("name") == "hit"
	var hard: bool = is_("blow") and (is_("end") or is_("heavy"))
	var shut: bool = fixed != null and fixed.get("lie", false) or down and one.get("t", 9.0) > 0.9
	_wink -= dt
	if _wink < -0.16: _wink = 2.4 + randf() * 3.6
	_lids = toward(_lids, 1.0, 8.0, dt) if shut else sin(PI * minf(1.0, -_wink / 0.16)) if _wink < 0.0 else 0.6 if hurts else 0.0
	_brow = toward(_brow, 0.0 if shut else 1.0 if hurts else 0.9 if stance != null or is_("blow") or alert else 0.3 if fast else 0.0, 9.0, dt)
	_grit = toward(_grit, 1.0 if not shut and (hurts or hard) else 0.0, 16.0, dt)
	var m: MeshInstance3D = fig.parts.get("face")
	if m == null: return
	if m.get_blend_shape_count() > 2:
		m.set_blend_shape_value(0, _lids)
		m.set_blend_shape_value(1, _brow)
		m.set_blend_shape_value(2, _grit)
	var t: Variant = one.get("track")
	var k := "open" if swim and not wields() or t != null and is_same(t, Strokes.TRACK.pick) else "loose"
	grasp("R", k)
	grasp("L", k)
