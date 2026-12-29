class_name Hero
extends Node3D
## He whom the player moves: how he goes, turns, jumps, dodges and swims, what he wears and holds, his health and breath, and how all of it looks.
##   - the keys answer in the same frame: full speed at once, a dead stop at once; only the body's turning and the movements are eased, never where he is;
##   - he runs the way the keys point from where the player looks, and turns that way; when `facing` he keeps his face to what he looks at and his legs go any way;
##   - a jump is a clean arc that keeps the way it began, and he lands running; he keeps to the ground going downhill and slides along what he meets.
## He reads Main.it.hands, never the keyboard. What he strikes and who strikes him is src/fight.gd's: it sets `stance`, `reach`, `facing` ... anew each frame before `tick`.
##
## **Numbers to turn:** MOVE (his speeds, the jump), DASH_T, STEEP. They were played for weeks and changed by feel: run 6.1 and sprint 8.4 "felt like i was running way too fast" (Robin, 2026-12-28).
## **For other systems** (a role-playing kit, clothes, a potion): `stats.run = 1.1` multiplies one of his numbers, `adds.append(func(name): return 3.0 if name == "armour" else 0.0)` adds points to it;
## the signals below tell what happens to him.

signal struck(foe: Foe, n: float)        ## he hit somebody for so much
signal hurt_by(foe: Foe, n: float)       ## somebody (or null) hit him for so much
signal died
signal rose

const MOVE := {"guard": 2.2, "dash": 11.5, "run": 4.4, "sprint": 6.8, "walk": 1.6, "back": 3.0, "sneak": 1.6, "swim": 2.9, "g": 17.6, "jump": 7.0, "r": 0.32}
const RUNS := 3.6                ## from this on he runs, and is heard running
const SPRINTS := 5.8             ## and from this on he sprints: breath, a long stride, his body forward
const DASH_T := 0.34             ## how long the dodge carries him
const STEEP := 1.45              ## steeper than this he does not get up: a slope over his whole next PACE; a ledge within it he steps up on
const PACE := 0.8
const LEDGE := 0.45
const BREATH := {"sprint": 7.0, "back": 26.0, "waits": 0.7, "least": 4.0, "again": 25.0}     ## a second of sprinting; how fast it comes back and after how long; less than `least`: he cannot strike; empty he does not run until `again`
const MEND := {"waits": 8.0, "back": 0.45}      ## unhurt so long, his health comes back so much a second
## Where in its round each of these begins, so that one passes into the other on the same foot.
const GO := {"walk": 0.98, "jog": 0.95, "run": 0.94}
const SIDE_ON := 1.25            ## the archer's hips on the move, off the way to his mark, in radians; standing 1.58
const TIPS := 0.085              ## and so far he leans the way he goes

static var it: Hero

# ---- how he is
var hp := 100.0
var hp_max := 100.0
var breath := 100.0
var breath_max := 100.0
var down := false                ## he has fallen
var stats := {}                  ## what multiplies his numbers: run, blow, breath, haste, mend (1 when not said)
var adds: Array[Callable] = []   ## func(name: String) -> float: points on top: blow, armour
var _spent := 9.0                ## since he last spent breath
var _hurt := 9.0                 ## since he was last hurt

# ---- where he is
var at := Vector3.ZERO           ## his feet
var v := Vector3.ZERO
var yaw := 0.0                   ## the way he faces: he looks along (sin, cos)
var drawn := 0.0                 ## the height he is shown at: his feet's, smoothed over steps
var ground := true
var swim := false
var hill := 0.0                  ## how steeply it goes up (or down, under nought) the way he goes
var wet := 0.0                   ## how deep he stands
var speed := 0.0                 ## how fast he means to go
var clip := "idle"               ## what his legs do
var deck := -INF                 ## the top of what he stands on, when it is not the ground itself

# ---- what others set
var facing := false              ## he keeps his face where the player looks, or to `face_to`
var face_to: Variant = null      ## the way he turns for a blow or a guard
var turn_to: Variant = null      ## the way he turns while an act goes on
var stance: Body.Pose = null     ## a pose held: Strokes.POSE.wall ...
var reach := {"R": null, "L": null}   ## a hand led somewhere (Stance)
var hold := {}                   ## a movement held by the body: {name, rate, at (a place in it), full (the legs too, when he stands), k}
var twist := 0.0
var pitch := 0.0
var look: Variant = null         ## what he looks at, a place in the world
var alert := false               ## something near means him harm
var guarding := false            ## the guard is up
var shove: Variant = null        ## what pushes him, metres a second
var step: Variant = null         ## he is carried so for a moment: {x, z, t}
var fixed: Variant = null        ## he sits, lies or rides: {x, y, z, yaw, clip, rate, tilt, roll, lie, look}; null: he goes free
var one := {}                    ## the act under way (`act`)
var dash := {}
var spring := 0.0                 ## the next jump goes up this fast instead of MOVE.jump (Fight.leap)
var aloud := true                ## his feet are heard

# ---- his gear
var fig: Fig
var body: Body
var wear := []                   ## the names of what he has on (data/wear.json)
var weapon := ""                 ## the name of what he fights with (data/weapons.json); "": his fists
var shield := ""                 ## the shape of his shield; "": none
var put_away := false            ## the weapon hangs at his belt
var in_hand := {}                ## what is where: "R", "L", "arm", "back", "shieldBack", "hip", "quiverHip", "shaft"
var held := {}                   ## and the thing itself
var sling: Sling                 ## the shield on its way between his arm and his back
var hang: Hang
var palm := {"R": "open", "L": "open"}
var bow_q := Quaternion()        ## how the archer's chest stands to his mark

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
var _long := 1.0
var _tipped := 0.0               ## his hips tipped forward for the sprint, in degrees
var _sidles := 0.0               ## he goes with the bow drawn: sideways, 0 to 1
var _tips := Vector3.ZERO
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
var _up := 0.0                   ## how long the shield has been up
var _shown := Body.Pose.new()    ## the pose of a stroke, or of the air

func start(where: Vector3, way := 0.0) -> void:
	it = self
	fig = Fig.person({"file": "hero"})
	fig.split()
	add_child(fig)
	fig.top_level = true
	for n: String in fig.S.meshes: fig.put_on(n, fig.S)
	for n: String in ["R", "L", "arm"]: fig.place(n)
	body = Body.new(fig)
	fig.body = body
	fig.over = true
	sling = Sling.new(fig)
	hang = Hang.new(fig)
	_out_of_the_movements()
	dress(["tunic", "trousers", "shoes"])
	place(where, way)

func _out_of_the_movements() -> void:
	# the movement of being struck staggers off two metres on its own: the shove carries him, not the movement
	var c: Fig.Clip = fig.S.clips.hit
	if not c.has_meta("calm"):
		c.set_meta("calm", true)
		for i in c.p.size(): c.p[i] = c.p[0].lerp(c.p[i], 0.12)
	# how the archer's chest stands to his mark: it is held there whatever his legs do
	c = fig.S.clips.bow_draw
	var o := int((c.n - 1) * 0.97) * fig.S.own
	var q := Quaternion()
	for i in [Body.HIPS, Body.SPINE, Body.SPINE1, Body.SPINE2]:
		var w := c.q[o + i]
		q *= Quaternion(w.x, w.y, w.z, w.w)
	bow_q = (q * body.back[Body.SPINE2]).normalized()

## Set down somewhere else, at once.
func place(to: Vector3, way := yaw) -> void:
	at = Vector3(to.x, World.floor_at(to.x, to.z, maxf(to.y, World.height(to.x, to.z)) + 0.3), to.z)
	drawn = at.y
	position = at
	v = Vector3.ZERO
	yaw = way
	ground = true
	dash = {}
	step = null
	shove = null
	body.foot_l.away = true
	body.foot_r.away = true

# ---------------------------------------------------------------- health and breath

func stat(n: String) -> float: return float(stats.get(n, 1.0))

func more(n: String) -> float:
	var s := 0.0
	for f in adds: if f.is_valid(): s += float(f.call(n))
	return s

## He takes a blow for n from that place. How it looks and what a guard does to it is Fight's.
func hurt(n: float, from: Vector3) -> void: Fight.hit(null, n, from)

func heal(n: float) -> void: hp = minf(hp_max, hp + n)

## Spends breath; false when he has not enough left for it.
func tire(n: float) -> bool:
	if breath < BREATH.least: return false
	breath = maxf(0.0, breath - n / stat("breath"))
	_spent = 0.0
	if breath <= 0.0: Main.it.hands.wind = false
	return true

## Up again where he is set, whole.
func rise(where := World.spot("start")) -> void:
	down = false
	hp = hp_max
	breath = breath_max
	one = {}
	place(where)
	rose.emit()

func _breathe(dt: float, runs: bool) -> void:
	_spent += dt
	_hurt += dt
	if runs:
		breath = maxf(0.0, breath - BREATH.sprint * dt / stat("breath"))
		_spent = 0.0
		if breath <= 0.0: Main.it.hands.wind = false
	elif _spent > BREATH.waits: breath = minf(breath_max, breath + BREATH.back * dt)
	if breath > BREATH.again: Main.it.hands.wind = true
	if _hurt > MEND.waits and not down: heal(MEND.back * hp_max / 100.0 * stat("mend") * dt)

# ---------------------------------------------------------------- what he wears and holds

## The names of what he has on, rows of data/wear.json ({on: meshes, off: meshes it hides, sleeve, tint}). Nothing: his shirt and shorts. dye: {name: Color}.
func dress(names: Array, dye := {}) -> void:
	wear = names
	var on := {}
	for n: String in ["shirt", "bare", "wrap", "shorts", "legs", "feet", "body", "face"]: on[n] = true
	fig.sleeve = 0.0
	var W := Data.table("wear")
	for n: String in names:
		var K: Dictionary = W.get(n, {})
		for m: String in K.get("on", []):
			on[m] = true
			if not fig.parts.has(m): fig.put_on(m)
			fig.tint(m, dye.get(n, Color(String(K.get("tint", "ffffff")))))
		for m: String in K.get("off", []): on.erase(m)
		fig.sleeve += float(K.get("sleeve", 0.0))
	for m: String in fig.parts: if not m in ["baldric", "loop"] and not m.begins_with("arm") and not m.begins_with("fist") and not m.begins_with("loose"): fig.parts[m].visible = on.has(m)
	hang.sleeve = fig.sleeve
	fists()

## What he fights with, a row of data/weapons.json; with: the shape of his shield, or "". Put away it hangs at his belt and the shield on his back.
func wield(n: String, with := shield, away := false) -> void:
	if n == weapon and with == shield and away == put_away and not in_hand.is_empty(): return
	var at_once := in_hand.is_empty() or Main.it.clock < 0.1 or not one.is_empty() or fixed != null or swim or not dash.is_empty() or down
	weapon = n
	shield = with
	put_away = away
	if at_once: _in_hand()
	else:
		Snd.play("lay" if away else "draw", 0.4)
		act("idle", {"track": "draw", "dur": 0.38, "hit": 0.40, "soft": true, "body": 0.0, "chest": 0.6, "slow": 1.0, "on": _in_hand})

## What he bears is put where it belongs: in his hands, on his arm, at his hip, on his back.
func _in_hand() -> void:
	var n := weapon
	var with := shield
	var away := put_away
	var K: Dictionary = Fight.row(n)
	var shape: String = K.get("shape", "")
	var bow: bool = K.get("hand") == "bow"
	var sheath: String = K.get("sheath", "")
	var both: bool = bow or K.get("both", false)
	give("R", "" if away or bow else shape)
	give("L", shape if bow and not away else "")
	give("arm", with if not both and not away else "")
	give("shieldBack", with if both or away else "")
	give("back", "quiver" if bow and with == "" else "")
	give("quiverHip", "quiver" if bow and with != "" else "")
	var shaft: bool = K.get("hand") == "spear"
	give("shaft", shape if away and shaft else "")
	give("hip", "" if shape == "" or bow or shaft else (shape + "+" + sheath if sheath else shape) if away else sheath)

## A thing put in a hand ("R", "L"), on the arm ("arm", the shield), or hung on him: "back" and "quiverHip" (the quiver), "shieldBack", "hip" ("sword+scabbard": a blade in its scabbard). "" empties it.
func give(where: String, n: String) -> void:
	if in_hand.get(where, "") == n: return
	if n: in_hand[where] = n
	else: in_hand.erase(where)
	if where in ["arm", "shieldBack", "back", "quiverHip"]:      # hung on him by the sling, that carries them from one place to the other
		fists()
		return
	var m := fig.hold(where, n)
	if m: held[where] = m
	else: held.erase(where)
	if where == "hip":
		fig.parts.loop.visible = n != "" and not n.contains("scabbard")
		if m and not n.contains("scabbard"):      # what is heavy at its end hangs by its head, the haft down
			m.transform = Transform3D(Basis(Vector3.RIGHT, PI), Vector3(0, (m as MeshInstance3D).mesh.get_aabb().end.y - 0.03, 0))
	fists()

func bears() -> bool: return in_hand.has("arm")

func _stow(dt: float) -> void:
	var S := sling
	var back := in_hand.has("shieldBack")
	S.want(S.shield, in_hand.get("arm", in_hand.get("shieldBack", "")), back, dt, Sling.TO_BACK if back else Sling.AT_ONCE if guarding or alert else Sling.TO_ARM)
	var q: String = in_hand.get("back", in_hand.get("quiverHip", ""))
	S.want(S.quiver, q, in_hand.has("quiverHip"), dt, Sling.TO_BACK)
	fig.parts.baldric.visible = q != "" and S.quiver.u < 0.5

## Each hand has three shapes, one shown: round what it holds, or as `palm` says ("open", "loose", "fist").
func fists() -> void:
	for s in ["R", "L"]:
		var full: bool = in_hand.has(s) or s == "L" and (bears() or _both or sling.busy())
		var k: String = "fist" if full else palm[s]
		fig.parts["arm" + s].visible = k == "open"
		fig.parts["loose" + s].visible = k == "loose"
		fig.parts["fist" + s].visible = k == "fist"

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
	real = dt / 0.03 if dt < 0.0016 else dt    # a blow that lands holds his time an instant (src/fight.gd)
	if fixed != null:
		_breathe(dt, false)
		_fixed(dt)
		return
	var fwd := I.run.y
	var side := I.run.x
	var push := minf(1.0, I.run.length())
	var moves := push > 0.05
	var eye: float = Main.it.view.yaw
	var face: bool = facing or is_("face") or turn_to != null and not one.is_empty() or Main.it.view.eyes and not swim      # through his own eyes he goes sideways and does not turn away
	var rooted: bool = is_("root") or down
	if rooted: I.jump = false
	var g0 := World.height(at.x, at.z)
	var lv := World.water(at.x, at.z)
	var dry := deck > g0 + 0.05 and deck > lv - 0.05
	wet = 0.0 if dry else maxf(0.0, lv - g0)
	var sea := wet > (0.90 if swim else 1.22) and at.y < lv - 0.6
	if I.sneak and (I.sprint or sea): I.sneak = false
	var back := fwd < -0.01 and face
	var runs: bool = I.sprint and I.wind and moves
	var base: float = MOVE.swim if sea else MOVE.sneak if I.sneak else MOVE.guard if facing else MOVE.back if back else MOVE.walk if I.walk and not I.sprint else MOVE.sprint if runs else MOVE.run
	if push < 0.92 and base > MOVE.walk: base = lerpf(MOVE.walk, base, clampf((push - 0.35) / 0.57, 0.0, 1.0))      # a stick pushed half way
	var sp := base * float(one.get("slow", 1.0)) * stat("run") if moves else 0.0
	if rooted: sp = 0.0
	if not sea and wet > 0.35: sp *= 1.0 - 0.45 * minf(1.0, (wet - 0.35) / 0.8)
	var w := Vector3.ZERO
	if sp > 0.0: w = (Vector3(sin(eye), 0, cos(eye)) * fwd + Vector3(-cos(eye), 0, sin(eye)) * side).normalized()
	var rises := (World.height(at.x + w.x * PACE, at.z + w.z * PACE) - g0) / PACE if sp > 0.0 and ground and not dry and not sea else 0.0
	hill = toward(hill, clampf(rises, -1.6, 1.6), 9.0, dt)
	sp *= 1.0 - 0.38 * smoothstep(0.85, STEEP, hill)      # the steepest he takes with shorter strides, not at a stop
	w *= sp
	var meant := w
	# the dash: a third of a second the way the keys point, or back from what he faces
	if I.dodge and ground and not sea and dash.is_empty() and not rooted and Fight.may_dash(self):
		var a := atan2(w.x, w.z) if sp > 0.0 else yaw + PI
		dash = {"t": 0.0, "x": sin(a), "z": cos(a), "back": sp == 0.0, "hop": sp == 0.0 or face and cos(a - yaw) < 0.4}
		one = {}
		I.sneak = false
	I.dodge = false
	if not dash.is_empty():
		dash.t += dt
		if dash.t > DASH_T: dash = {}
		else: w = Vector3(dash.x, 0, dash.z) * MOVE.dash * (1.0 - 0.62 * dash.t / DASH_T)
	if step != null:
		step.t -= dt
		if not dash.is_empty() or step.t < -dt: step = null
		else: w = Vector3(step.x, 0, step.z)
	if shove != null:
		w += Vector3(shove.x, 0, shove.z)
		shove *= exp(-7.0 * dt)
		if shove.length() < 0.2: shove = null
	_turn(dt, face, w, sp, eye)
	if ground or swim or step != null:      # (a blow struck in the air carries him to whom it is meant for)
		v.x = w.x
		v.z = w.z
	elif still:      # a jump keeps the way it began; a jump on the spot may be nudged
		v.x = w.x * 0.45
		v.z = w.z * 0.45
	if I.jump and (ground or swim):
		v.y = 4.2 if swim else spring if spring > 0.0 else float(MOVE.jump)
		spring = 0.0
		ground = false
		still = sp == 0.0
		air = 0.0
		jumped = true
		leapt = minf(1.25, Vector2(w.x, w.z).length() / float(MOVE.run))
		_arc = 0.0
		lead = -1.0 if gait > 0.25 and gait < 0.75 else 1.0
		I.sneak = false
		Snd.play("jump", 0.8)
	I.jump = false
	var was := at
	_go(dt, dry)
	_stand(dt, Vector2(v.x, v.z).length() * dt)
	_steps(dt, sp)
	_breathe(dt, runs and sp > RUNS and got > 1.0 and ground)
	_show(dt, I, face, back, fwd, side, moves, sp, was, meant)

func _turn(dt: float, face: bool, w: Vector3, sp: float, eye: float) -> void:
	var to := yaw
	if turn_to != null and not one.is_empty(): to = turn_to
	elif face: to = face_to if face_to != null else eye
	elif not dash.is_empty(): to = yaw if dash.back else atan2(w.x, w.z)
	elif sp > 0.0: to = atan2(w.x, w.z)
	var d := angle_difference(yaw, to) * (1.0 - exp(-(34.0 if is_("blow") else 22.0 if face else 15.0) * dt))
	yaw = wrapf(yaw + d, -PI, PI)
	if dt > 0.0: turned = toward(turned, d / dt, 8.0, dt)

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
	var rest := lv - 1.18
	var deep := lv - g > (0.90 if swim else 1.22) and not deck > lv - 1.1
	var was := swim
	if deep and (was and ground or at.y <= rest + 0.06 and (v.y <= 0.0 or ground)):   # the water carries him: he goes under by the speed he came with, and rides the swell
		if not was:
			if v.y < -2.4:
				Bits.splash(at.x, at.z, minf(1.6, -v.y / 5.0))
				Snd.play("splash", minf(1.0, -v.y / 7.0))
			jumped = false
		v.y += ((rest - at.y) * 44.0 - v.y * 7.5) * dt
		at.y = maxf(g, at.y + v.y * dt)
		ground = true
		swim = true
		return
	swim = false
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
	v.y -= MOVE.g * dt
	at.y += v.y * dt
	air += dt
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

## His feet are heard; a swimmer leaves rings.
func _steps(dt: float, sp: float) -> void:
	if swim:
		_paces += dt
		if sp > 0.0 and _paces > 0.62:
			_paces = 0.0
			_side = -_side
			if _side > 0.0: Snd.play("swim", 0.7)
			Bits.ring(Vector3(at.x + sin(yaw) * 0.5, World.water(at.x, at.z) + 0.02, at.z + cos(yaw) * 0.5), 0.7, 0.6, 1.2)
		return
	if not ground or not dash.is_empty(): return
	var q := Vector2(v.x, v.z).length()
	_paces += q * dt
	if _paces < (1.75 if q > 7.0 else 1.5 if q > 5.0 else 1.15 if q > 2.6 else 0.72): return
	_paces = 0.0
	_side = -_side
	if aloud: Snd.foot("wood" if deck > World.height(at.x, at.z) + 0.05 else World.ground(at.x, at.z), 0.35 if Main.it.hands.sneak else 0.9)

# ---------------------------------------------------------------- how it looks

func _show(dt: float, I: Hands, face: bool, back: bool, fwd: float, side: float, moves: bool, sp: float, was: Vector3, meant: Vector3) -> void:
	# his feet at once, his body turned toward the way he goes
	var o := 0.0
	var l := 0.0
	var rev := back
	if face and moves:
		var a := -atan2(side, fwd)
		if I.aim:      # from the hips up the archer stays as he stands, side on to his mark; his legs go every way from there
			l = wrapf(a + SIDE_ON, -PI, PI)
			rev = absf(l) > PI / 2.0
			if rev: l = wrapf(l + PI, -PI, PI)
			o = -SIDE_ON
		else:
			if face_to != null and sp > 0.0: a = angle_difference(yaw, atan2(meant.x, meant.z))    # he faces his foe, not where the player looks
			rev = absf(a) > 1.6
			if rev: a = wrapf(a + PI, -PI, PI)
			o = clampf(a, -PI / 4.0, PI / 4.0)
			l = a - o
	if ground or not jumped:
		off = toward(off, o, 11.0, dt)
		leg = toward(leg, l, 11.0, dt)
	var archer: bool = I.aim and stance != null and stance.by_q and ground and not swim
	var sidles := archer and moves and sp > 0.0
	_sidles = toward(_sidles, 1.0 if sidles else 0.0, 9.0, dt)
	_tips = _tips.lerp(Vector3(-side, 0, fwd).normalized() * TIPS if sidles else Vector3.ZERO, 1.0 - exp(-7.0 * dt))
	drawn = toward(drawn, at.y, 28.0, dt) if ground and not swim else at.y
	drawn = clampf(drawn, at.y - 0.35, at.y + 0.35)
	land = toward(land, 0.0, 9.0, dt)
	sink = toward(sink, (0.17 if sp > 0.0 else 0.27) if swim else 0.0, 6.0, dt)
	tilt = toward(tilt, (1.34 if sp > 0.0 else 0.10) if swim else 0.0, 6.0, dt)
	lean = toward(lean, clampf(turned * -0.035, -0.20, 0.20) if sp > RUNS and ground and not face else 0.0, 7.0, dt)
	var hopping: bool = not dash.is_empty() and dash.hop
	var a := yaw + off
	var y := drawn - land * 0.05 + tilt * 0.77 - sink
	if hopping: y += sin(PI * minf(1.0, dash.t / DASH_T)) * 0.15
	var turn := Vector3(tilt, a, lean)
	if down:           # fallen: he comes to lie along the ground, whichever way it slopes
		var sx := sin(a)
		var sz := cos(a)
		var u := minf(1.0, one.get("t", 9.0))
		var e := u * u * (3.0 - 2.0 * u)
		var hd := _under(at.x - sx * 1.35, at.z - sz * 1.35)
		var ft := _under(at.x + sx * 0.35, at.z + sz * 0.35)
		var lf := _under(at.x - sx * 0.5 + sz * 0.3, at.z - sz * 0.5 - sx * 0.3)
		var rt := _under(at.x - sx * 0.5 - sz * 0.3, at.z - sz * 0.5 + sx * 0.3)
		turn = Vector3(clampf(atan2(hd - ft, 1.7), -0.5, 0.5) * e, a, clampf(atan2(lf - rt, 0.6), -0.5, 0.5) * e)
		y += clampf(ft + (hd - ft) * 0.35 / 1.7 - at.y - 0.05, -0.5, 0.5) * e
	fig.position = Vector3(at.x - sin(a) * tilt * 0.7, y, at.z - cos(a) * tilt * 0.7)
	fig.rotation = turn
	position = at
	# what his legs do is what he means to do, not what shoves him; and where a wall holds him he stands
	if dt > 0.004: got = toward(got, Vector2(at.x - was.x, at.z - was.z).length() / dt, 14.0, dt)
	if sp <= 0.2: stuck = 0.0
	elif ground and not swim and dash.is_empty(): stuck = stuck + dt if got < sp * 0.25 else 0.0
	speed = 0.0 if stuck > 0.12 else Vector2(v.x, v.z).length() if not ground or swim or not dash.is_empty() else sp if sp > 0.2 else 0.0
	var way := -1.0 if rev else 1.0
	var r := 1.0
	var k := 13.0
	clip = "idle"
	if swim:
		clip = "swim" if sp > 0.0 else "tread"
		r = 1.05 if sp > 0.0 else 0.8
	elif not ground and (jumped or air > 0.12):
		clip = "leap"
		k = 18.0
	elif speed > 0.2:
		if I.sneak:
			clip = "sneak_walk"
			r = speed / 1.43 * way
		elif speed < 2.6:
			clip = "walk"
			r = speed / 1.43 * way * (1.25 if rev or archer else 1.0)
		elif speed < RUNS:
			clip = "jog"
			r = 24.0 / 30.0 * speed / 2.55 * way
		else:
			clip = "run"
			r = 22.0 / 30.0 * speed / 3.77 * way
	elif I.sneak: clip = "sneak"
	stands = speed <= 0.2 and not swim and ground
	fast = speed > SPRINTS and not face
	backing = rev and clip == "walk"
	_bend = 0.0
	if swim or not ground or down: pass
	elif I.sneak: _bend = 0.40 - (0.0 if speed > 0.2 else 0.012 * sin(body.t * 2.1))
	elif not dash.is_empty(): _bend = 0.28 if hopping else 0.0
	elif is_("root"): pass
	elif speed > SPRINTS and not face: _bend = 0.26
	elif speed > RUNS and not face: _bend = 0.06
	_clips(dt, r, k, sp > 0.2, I)

## What his legs do and what his arms do: an act over all, else as the legs go; then his body over the movements (src/body/body.gd).
func _clips(dt: float, r: float, k: float, moving: bool, I: Hands) -> void:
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
		up = h.name
		ru = h.get("rate", 1.0)
		ku = h.get("k", 14.0)
		if h.get("full") and not moving:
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
		if not o.get("did") and u >= o.hit:
			o.did = true
			if o.get("on"): o.on.call()
		if not tracked:
			up = o.get("up", o.name)
			if o.has("up"): ru = 1.0
			ku = o.k
			if o.get("full", true) and not moving and ground and not swim or o.get("root"):
				lo = o.name
				kl = o.k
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
	if acts and not tracked:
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
	L.advance(dt)
	U.advance(dt)
	fig.sample()
	_pose(dt, o, acts, tracked, hopping, rest, I, lo, up)
	body.tick(dt)
	fig.write()
	sling.hang(sling.shield, "arm", "shieldBack", Sling.ROUND.shield)
	sling.hang(sling.quiver, "back", "quiverHip", Sling.ROUND.quiver)
	fig.pale(real)
	hang.swing_hair(dt)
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
func _pose(dt: float, o: Dictionary, acts: bool, tracked: bool, hopping: bool, rest: bool, I: Hands, lo: String, up: String) -> void:
	var B := body
	var F := fixed != null
	_stow(dt)
	var blow: bool = acts and o.get("blow", false)
	var hurts: bool = acts and o.get("hurt", false)
	var on_haft: bool = o.get("kind") == "spear" or stance != null and (stance.haft != 0.0 or stance.track != null and stance.track.two) or reach.L is Dictionary and reach.L.has("haft")
	var two: bool = in_hand.has("R") and not in_hand.has("L") and not bears() and not sling.busy() and (o.track.two if tracked else on_haft)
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
		P.free = o.has("kick") or o.has("leap") and (not ground or o.q < 0.72)      # running too he gets his leg up; and in the air there is no ground to run on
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
		P.has_r = free and (reach.R == null or is_same(reach.R, Stance.LOW) or is_same(reach.R, Stance.HIGH))
		P.has_l = free and reach.L == null and not in_hand.has("L")
		key = "free"
	elif acts and not blow and o.name != "bow_shoot": P = null
	elif stance != null: P = stance
	elif I.sneak and stands and not F: P = Strokes.POSE.crouch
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
	_bow = toward(_bow, 0.0 if F or P != null and P.chest != 0.0 else _bend, 10.0, dt)
	_long = toward(_long, 1.19 if fast else 0.8 if (backing or _sidles > 0.5) and speed > 0.2 else 1.0, 6.0 if fast else 9.0, dt)
	B.real = real
	B.yaw = yaw
	B.off = off
	B.leg = 0.0 if F else leg
	B.stand = stands and not F and not down and dash.is_empty() and not (acts and not tracked and o.get("root", false)) and not (I.sneak and P == null)
	B.rigid2 = not dash.is_empty() and not hopping
	B.rigid = F or down or swim or tilt > 0.05
	if swim: B.nod = -0.62 if speed > 0.2 else -0.16
	elif ground and not stands: B.dy = -0.11 * land      # his knees take it as he runs on
	B.stride = _long
	if lo in ["walk", "jog", "run", "sneak_walk"] and not (F or down or swim) and dash.is_empty() and ground:
		B.step = "sprint" if fast else lo
		B.step_u = fig.low.act(lo).t / fig.span(lo)
	B.step_up = up in ["walk", "jog", "run", "sneak_walk"]
	B.alive = 0.0 if I.aim or P != null and P.by_q else 1.0
	B.felt = dash.is_empty() and shove == null and step == null and not F and not down
	if _sidles > 0.002:
		B.toes = lerpf(1.0, 0.45, _sidles)
		B.apart = 0.085 * _sidles
		B.level = 0.9 * _sidles
		B.dy -= 0.045 * _sidles      # his knees a little bent take up the steps: the bow glides
	if _tips.length() > 0.001: B.tip = _tips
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
	B.puff = 1.8 if fast else 1.0
	B.gait = gait
	B.one_hand = not bears()
	B.empty_l = B.one_hand and not in_hand.has("L") and reach.L == null and not sling.busy() and not F
	B.reach_r = reach.R if reach.R != null else {}
	B.reach_l = reach.L if reach.L != null else {}
	if bears() and not (F or down or swim): B.laden = 0.55 if alert or guarding else 1.15 if fast else 1.0
	_up = _up + dt if guarding and in_hand.has("arm") else 0.0
	if _up > 0.0 and is_same(P, Strokes.POSE.wall):
		B.snap = _up
		if _up >= Body.LOCK and _up - dt < Body.LOCK: Snd.play("shieldup", 1.0, randf_range(0.96, 1.05))      # it locks
		if _up > Body.LOCK and _up < Body.LOCK + Body.RINGS and not F: B.dy -= 0.022 * sin((_up - Body.LOCK) / Body.RINGS * PI)      # his knees feel it
	if sling.busy() and not guarding and not in_hand.has("L"):      # his hand goes up over the shoulder with it, or up to fetch it
		B.busy_l = true
		B.reach_l = Stance.over_shoulder(sling.shield.u, sling.shield.way)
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
	var I: Hands = Main.it.hands
	I.jump = false
	I.dodge = false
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
	_clips(dt, hold.rate, hold.k, false, I)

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
	var m: MeshInstance3D = fig.parts.face
	if m.get_blend_shape_count() > 2:
		m.set_blend_shape_value(0, _lids)
		m.set_blend_shape_value(1, _brow)
		m.set_blend_shape_value(2, _grit)
	var t: Variant = one.get("track")
	var k := "open" if swim or t != null and is_same(t, Strokes.TRACK.pick) else "loose"
	grasp("R", k)
	grasp("L", k)
