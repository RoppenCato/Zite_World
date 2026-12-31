class_name Mob
extends Unit
## One of those who live out there: where it is, what it is about, how it goes, is struck, falls and lies. What its kind is: data/minds.json and data/mobs.json (here K, whole). Owner: Curt.
## What it thinks: src/mobs/minds.gd. What it does that takes a while and is told beforehand (its special): src/mobs/mob_move.gd, mob_moves.gd. How it is drawn: src/mobs/mob_fig.gd. Whoever makes it: Mobs.spawn.

const LIES := 9.0            ## seconds a body with nothing on it lies there,
const LIES_FULL := 150.0     ## and one with something on it
const MELTS := 1.3
const PUSH_G := 18.0
const CHEST := 0.55          ## who neither swims nor flies goes into the water up to here, a share of its height

var K := {}
var st := "calm"             ## calm, warn (it has seen him), fight, move (its special), home (gives up), flee, wait (an ambusher), down (it will rise once more), dead
var t := 0.0                 ## so long already
var d := 99.0                ## how far from him, edge to edge
var dmg := 5.0               ## one plain swing
var swing_time := 2.0
var rng := RandomNumberGenerator.new()

# ---- where it lives
var home := Vector3.ZERO
var home_yaw := 0.0
var roam := 7.0
var spot_ := {}              ## its place in a camp (src/mobs/camps.gd), or {}
var pals: Array = []         ## its pack, itself too: one array for all of them
var owner_: Mob              ## who called it: a boss's helper goes with him

# ---- how it goes
var go := Vector2.ZERO       ## where it wants to go, metres a second (x, z)
var face := 0.0              ## where it wants to look
var turn := 7.0              ## how quickly it turns there, radians a second
var vel := Vector2.ZERO
var apart := Vector2.ZERO    ## out of the others' way
var air := 0.0               ## how high over the ground
var hover := 0.0             ## how high it flies when nothing else is said
var fall_v := 0.0
var carried := {}            ## {from, to, t, of, up}: thrown or pulled
var one := false             ## it lives where one at a time turns on him (Minds)
var stuck := 0.0             ## it wants to go and does not get on
var wades := INF             ## so deep it goes, metres; INF: it swims or flies
var hop_t := 0.0
var held := 0.0              ## a blow has stopped it for a moment
var gait := 1.0              ## its pace now, slows reckoned in

# ---- what it is about
var move: MobMove               ## the special under way
var specials: Array = []     ## rows
var cd := {}                 ## special id: seconds until it may again
var pause := 0.0             ## no special before this is over
var swing_t := 0.0
var blow := {}               ## a plain swing under way: {t, wind, of, did}
var lost := 0.0              ## so long it cannot reach him
var nearest := 99.0          ## so near it has come to him since it last saw him,
var no_nearer := 0.0         ## and for so long it has not come nearer
var looks := {}              ## a wall between them: the places it has looked at for one it sees him from {i, to}
var grudge := 0.0
var fled := false
var lives := 0               ## it may rise so many times
var quiet := false           ## it only stands there (tests, pictures)
var passive := false         ## it thinks nothing by itself: its owner moves it
var out := false:            ## cannot be seen or struck just now
	set(v):
		if v == out: return
		out = v
		if v: auras.append({"id": "out", "name": "", "icon": "", "of": 0.0, "left": 0.0, "stacks": 1, "bad": false, "school": "shadow", "text": "", "gone": true, "sealed": true, "hidden": true})
		else: auras = auras.filter(func(a: Dictionary) -> bool: return a.id != "out")
var gift := {}               ## what lies on it: {items: []}

# ---- how it is seen
var fig: MobFig
var gone := 0.0
var tint := Color.WHITE
var _flash := 0.0
var _flashed := 0.0         ## the time since a big one last lit up
var _fade := 0.0
var _lean := Vector2.ZERO
var _late := 0.0
var _hurt := 0.0
var _cried := 0.0              ## seconds until a plain blow has it cry again; a hard one always does (Melvin, SD: his attack goes on by itself, and it cried at every one)
var _glow: Fx.Handle
var _aura: Fx.Handle
var _mend: Fx.Handle
var _burnt := 0.0
var _born := 0.0             ## it comes into sight softly
var _wit := 0.0
var _way := 0.0              ## the way it goes round something,
var _way_t := 0.0            ## for so long yet
var _way_side := 1.0
var _shade: MeshInstance3D
var _said := 0.0            ## until it wanders on
var _goal := Vector3.ZERO
var _goes_to := false
var _eyes := 0.0             ## until it looks round for him again
var _seen_t := 0.0
var _seen := true
var _back_t := 0.0           ## it steps back for so long yet,
var _backs := 0              ## and has so many times
var _wait_dt := 0.0         ## so much time has gone by since it was last called

func _init(id_: String = "", at_ := Vector3.ZERO, level_ := 1, rank_ := "") -> void:
	if id_ == "": return
	id = id_
	K = Mobs.kind(id_)
	name = K.name
	race = K.race
	level = maxi(1, level_)
	rank = rank_
	rng.seed = hash(id_) + int(at_.x * 13.0) * 7919 + int(at_.z * 7.0)
	var big: float = K.scale * (1.18 if rank == "elite" else 1.25 if rank == "rare" else 1.0)
	if rank == "": big *= rng.randf_range(0.95, 1.06)
	r = K.r * big
	tall = K.tall * big
	K.scale = big
	K.reach = K.reach * lerpf(1.0, big, 0.5)
	numbers()
	at = Vector3(at_.x, World.floor_at(at_.x, at_.z, maxf(at_.y, World.height(at_.x, at_.z)) + 0.5), at_.z)
	home = at
	yaw = rng.randf() * TAU
	face = yaw
	home_yaw = yaw
	roam = K.roam
	hover = K.hover * big
	air = hover
	if not K.swims and hover <= 0.0 and rank != "boss": wades = maxf(tall * CHEST, deep(at) + 0.1)      # where it lives it may always stand
	lives = int(K.lives)
	if lives > 0: auras.append({"id": "unquiet", "name": "Unquiet", "icon": "unquiet", "of": 0.0, "left": 0.0, "stacks": 1, "bad": false, "school": "shadow", "text": "It will rise once more.", "undying": true})
	specials = K.specials
	for s: Dictionary in specials: cd[s.id] = float(s.get("first", float(s.every) * 0.35)) * rng.randf_range(0.7, 1.3)
	if K.way == "ambusher": st = "wait"
	if rank == "elite": name = "%s %s" % [["Great", "Fierce", "Old", "Raging"][rng.randi() % 4], name]

## Its health and its blow, asked of Norm's rules.
func numbers() -> void:
	var n := Rules.mob(id, level, rank)
	hp_max = float(n.hp) * float(K.get("hp_times", 1.0)) * float(K.get("feet_hp", 1.0))
	hp = hp_max
	dmg = float(n.dmg)
	armour = float(n.get("armour", 0.0))
	resist = K.get("resist", {})
	swing_time = float(n.get("swing", K.swing))

func dress() -> void:
	fig = MobFig.make(K, rank)
	fig.edge = rank == "boss" or tall > 3.0
	node = fig
	Mobs.it.add_child(fig)
	fig.scale = Vector3.ONE * K.scale
	if K.tint != "":      # only who borrows another's figure (Mobs.kind)
		tint = Color(K.tint)
		fig.look(0.0, 0.0, tint)
	_place()
	if rank == "elite": _aura = Fx.play("elite_aura", {"unit": self, "r": r * 1.6})
	elif rank == "rare": _aura = Fx.play("rare_aura", {"unit": self, "r": r * 1.6})

func him() -> Unit: return Combat.hero
func spot(what: String) -> Vector3:
	if fig and is_instance_valid(fig):
		var p: Variant = fig.spot(what)
		if p != null: return p
	return super.spot(what)
func chest() -> Vector3: return at + Vector3(0, air + tall * 0.55, 0)
func head() -> Vector3: return at + Vector3(0, air + tall, 0)
func awake() -> bool: return not dead and st != "calm" and st != "wait"
func sound(what: String, loud := 1.0, pitch := 1.0) -> void:
	var n := "%s_%s" % [id, what]
	if K.voice != "" and not Snd.has(n): n = "%s_%s" % [K.voice, what]
	var t1 := Time.get_ticks_usec() if Mobs.weighs else 0
	Snd.at(n, at, loud, pitch * K.pitch * (0.9 if rank != "" else 1.0))
	if Mobs.weighs: Mobs.weigh("(sound)", t1)
func flat(p: Vector3) -> float: return Vector2(p.x - at.x, p.z - at.z).length()
func yaw_to(p: Vector3) -> float: return atan2(p.x - at.x, p.z - at.z)
func ahead(m: float, a := yaw) -> Vector3:
	var p := at + Vector3(sin(a), 0, cos(a)) * m
	p.y = World.height(p.x, p.z)
	return p

# ---------------------------------------------------------------- one frame

## dt may be the time of several frames for one that is far off.
func tick(dt: float) -> void:
	if fig == null: return      # taken away in this very frame
	if Mobs.weighs: _t0 = Time.get_ticks_usec()
	var h := him()
	d = far(h)
	t += dt
	if st == "dead":
		_lie(dt)
		return
	if hp <= 0.0 and dead:
		fall(null)
		return
	gait = maxf(0.12, pace())
	swing_t -= dt * (0.5 + 0.5 * gait)
	pause -= dt
	grudge -= dt
	held -= dt
	_hurt -= dt
	_cried -= dt
	for k: String in cd: cd[k] -= dt
	go = Vector2.ZERO
	if st == "down": _rises(dt)
	elif carried: pass
	elif is_("stun") or held > 0.0:
		var dazed := is_("stun")
		if dazed:
			blow = {}
			if move and move.breaks: stop_move(true)
		if move: move.step(dt)
		else: fig.dazed = dazed
	elif is_("frog") or is_("fear"): _beside_itself(dt)
	elif quiet: face = home_yaw
	else:
		fig.dazed = false
		_think += dt
		if move:
			var t1 := Time.get_ticks_usec() if Mobs.weighs else 0
			move.step(dt)
			if Mobs.weighs: Mobs.weigh("(move %s %s)" % [id, move.o.id if move else "over"], t1)
		elif passive: pass
		elif _think >= _every():
			thinks(_think)
			_think = 0.0
			_go = go
		else: go = _go      # as it meant to a moment ago
	if move and move.over: stop_move(false)
	if not blow.is_empty(): _swings(dt)
	if Mobs.weighs:
		var t1 := Mobs.weigh("think", _t0)
		_goes(dt)
		t1 = Mobs.weigh("goes", t1)
		_shows(dt)
		Mobs.weigh("shows", t1)
		return
	_goes(dt)
	_shows(dt)

## How often it thinks: ten to twenty times a second is as quick as anybody can see; what is told and struck goes on in every frame.
func _every() -> float: return 0.0 if rank == "boss" else 0.05 * Mobs.crowd if d < 12.0 else 0.1 * minf(1.6, Mobs.crowd) if d < 35.0 else 0.16

func thinks(dt: float) -> void:
	Minds.think(self, dt)
	if K.mends <= 0.0 or not in_fight: return
	_burnt -= dt      # the bog closes its wounds, unless they are burnt or deep
	var on := _burnt <= 0.0 and hp < hp_max
	if on: hp = minf(hp_max, hp + hp_max * float(K.mends) * dt)
	if on and _mend == null: _mend = Fx.play("%s_regrow" % id, {"unit": self, "r": r, "school": "nature"})
	elif not on and _mend:
		_mend.stop()
		_mend = null

## Frightened it runs from whoever frightened it; as a frog it hops about where it is.
func _beside_itself(dt: float) -> void:
	if move and move.breaks: stop_move(true)
	if move:
		move.step(dt)
		return
	blow = {}
	var h := him()
	var speed: float = K.run * 0.9 if is_("fear") else 1.3
	_said -= dt
	if _said <= 0.0:
		_said = 0.8
		_goal = at + ((at - h.at) * Vector3(1, 0, 1)).normalized().rotated(Vector3.UP, rng.randf_range(-0.7, 0.7) if is_("fear") else rng.randf_range(-PI, PI)) * 7.0
	turn = K.turns
	goto(_goal, speed, dt)

func set_st(s: String) -> void:
	st = s
	t = 0.0

# ---------------------------------------------------------------- the water

## How deep the water is there for one who stands (nought on a bridge).
static func deep(p: Vector3) -> float:
	var w := World.water(p.x, p.z)
	return maxf(0.0, w - World.floor_at(p.x, p.z, p.y + 0.7)) if w > p.y - 60.0 else 0.0
static func he_dives() -> bool: return Hero.it != null and Hero.it.under
## Whether it may not go there: deeper than its chest. Out of the deep, into which somebody has thrown it, it always may; and home, if there is no other way.
func too_deep(p: Vector3, from: Vector3) -> bool:
	if wades == INF or st == "home" and t > 6.0: return false
	var q := deep(p)
	return q > wades and q > deep(from) - 0.001
## Whether the water keeps him from it: he stands or swims where it cannot, or has dived. (Roland, GD: who does not live in water goes in no deeper than its chest, stands at the edge and lets him go.)
func kept() -> bool: return wades < INF and (he_dives() or deep(him().at) > wades)

# ---------------------------------------------------------------- how it goes

## As _stands, on its own feet: not into the deep.
func steps(p: Vector3, from: Vector3) -> Vector3:
	var q := _stands(p, from)
	return Vector3.INF if q != Vector3.INF and too_deep(q, from) else q

## Where a body may stand: out of walls and stones; the way there not too steep. Vector3.INF if not.
func _stands(p: Vector3, from: Vector3) -> Vector3:
	if air < 1.6: p = _clear_of(p)
	var step := maxf(0.02, Vector2(p.x - from.x, p.z - from.z).length())
	p.y = World.floor_at(p.x, p.z, from.y + 0.7)
	if air < 1.6 and p.y - from.y > maxf(0.35, step * 1.5): return Vector3.INF
	return p

## Out of what is solid with its whole body. What stands there answers for girths up to 0.8 m; a broader one asks for the ring of his own edge (0.8 of his width: legs and wings may lie over a stone).
func _clear_of(p: Vector3) -> Vector3:
	p = World.push(p, minf(r, 0.8))
	var out_ := r * 0.8 - 0.8
	if out_ < 0.15: return p
	for i in 8:
		var q := p + Vector3(sin(i * PI / 4.0), 0, cos(i * PI / 4.0)) * out_
		var s := World.push(q, 0.8)
		p.x += s.x - q.x
		p.z += s.z - q.z
	return p

func _goes(dt: float) -> void:
	if carried:
		_is_carried(dt)
		return
	var want := go * gait
	if is_("root") or st == "down": want = Vector2.ZERO
	if K.hops > 0.0 and not move: want = _hops(want, dt)
	vel = vel.move_toward(want, dt * (26.0 if want.length() > vel.length() else 34.0))
	var v := vel + (apart if not is_("root") else Vector2.ZERO)
	if v.length_squared() > 0.0004:
		var p := steps(at + Vector3(v.x, 0, v.y) * dt, at)
		if p == Vector3.INF:      # too steep, or too deep: along it
			for side: float in [0.9, -0.9]:
				p = steps(at + Vector3(v.x, 0, v.y).rotated(Vector3.UP, side) * dt * 0.8, at)
				if p != Vector3.INF: break
		var got := 0.0
		if p != Vector3.INF:
			got = Vector2(p.x - at.x, p.z - at.z).length()
			at.x = p.x
			at.z = p.z
		if want.length() > 0.8 and got < want.length() * dt * 0.35: stuck += dt
		else: stuck = maxf(0.0, stuck - dt * 2.0)
	# the ground, and the water, where it swims; whoever stands does not ask in every frame
	if not move and v == Vector2.ZERO and fall_v == 0.0 and K.hops <= 0.0 and air == hover and (Mobs.beat + _n) % 8:
		_turns(dt)
		return
	var y := World.floor_at(at.x, at.z, at.y + 0.7)
	var w := World.water(at.x, at.z)
	if w > y and hover <= 0.0: y = maxf(y, w - tall * (0.25 if K.swims else 0.6))
	elif w > y: y = w
	if at.y > y + 0.05 and at.y - y < 60.0:
		fall_v += PUSH_G * dt
		at.y = maxf(y, at.y - fall_v * dt)
	else: at.y = y
	if at.y <= y + 0.01: fall_v = 0.0
	if not move and K.hops <= 0.0: air = move_toward(air, hover, dt * (4.0 if rank != "boss" else 11.0))
	_turns(dt)

func _turns(dt: float) -> void:
	var e := angle_difference(yaw, face)
	if not is_("stun") and st != "down": yaw = wrapf(yaw + clampf(e * minf(1.0, dt * 14.0), -turn * dt, turn * dt), -PI, PI)

## A slime goes by leaps: it stands while it gathers itself and flies while it goes.
func _hops(want: Vector2, dt: float) -> Vector2:
	var T: float = K.hops
	if want.length() < 0.2 and hop_t <= 0.0:
		air = move_toward(air, 0.0, dt * 6.0)
		fig.hop = -1.0
		return Vector2.ZERO
	hop_t += dt
	var own: bool = K.has("feet")      # its own walk leaps: it is over the ground from .28 to .71 of it, and goes on only then
	if own: T *= lerpf(1.15, 0.85, clampf(want.length() / 3.5, 0.0, 1.0))
	var u := hop_t / T
	if u >= 1.0:
		hop_t = 0.0 if want.length() < 0.2 else fmod(hop_t, T)
		if d < 30.0: Snd.at("slime_hop", at, 0.5)
		u = hop_t / T
	if own:
		fig.hop = u
		var w := (u - 0.28) / 0.43
		if w <= 0.0 or w >= 1.0:
			air = 0.0
			return Vector2.ZERO
		air = sin(w * PI) * minf(0.35, 0.07 * want.length()) * K.scale
		return want / 0.43
	if u < 0.35:
		air = 0.0
		return Vector2.ZERO
	var k := (u - 0.35) / 0.65
	air = sin(k * PI) * minf(0.7, 0.18 + 0.12 * want.length()) * K.scale
	return want / 0.65

## Thrown or pulled somewhere: `Combat.shove` calls it for the hero's skills, bosses for their helpers.
func shoved(to: Vector3, secs := 0.3, up := 0.0) -> void:
	if rank == "boss" or st == "dead" or st == "down" or K.firm: return
	carried = {"from": at, "to": to, "t": 0.0, "of": maxf(0.05, secs), "up": up}
	blow = {}

func _is_carried(dt: float) -> void:
	var c := carried
	c.t += dt
	var u := clampf(c.t / c.of, 0.0, 1.0)
	var k := 1.0 - (1.0 - u) * (1.0 - u)
	var p: Vector3 = (c.from as Vector3).lerp(c.to, k)
	var q := _stands(Vector3(p.x, at.y, p.z), at)
	if q != Vector3.INF:
		at.x = q.x
		at.z = q.z
		at.y = World.floor_at(at.x, at.z, at.y + 0.7)
	air = hover + sin(u * PI) * float(c.up)
	if u >= 1.0:
		carried = {}
		air = hover
		vel = Vector2.ZERO

## The way to a place, round what stands between: a direction of length 1.
func way(to: Vector3, dt: float) -> Vector2:
	var straight := atan2(to.x - at.x, to.z - at.z)
	_wit -= dt
	_way_t -= dt
	if _wit <= 0.0 and Mobs.may_ask(-_wit):
		_wit = 0.16 + rng.randf() * 0.08
		var far_ := minf(flat(to), 2.6 + r)
		if stuck > 0.5:
			_way_side = -_way_side if rng.randf() < 0.5 else _way_side
			_way = straight + _way_side * rng.randf_range(1.0, 1.9)
			_way_t = rng.randf_range(0.6, 1.2)
			stuck = 0.0
		elif _open(straight, far_):
			if _way_t <= 0.25: _way_t = 0.0
		elif _way_t <= 0.0:
			for a: float in [0.55, 1.0, 1.5, 2.0]:
				var found := false
				for s: float in [_way_side, -_way_side]:
					if _open(straight + a * s, 2.0 + r):
						_way = straight + a * s
						_way_side = s
						_way_t = 0.45
						found = true
						break
				if found: break
	var a := _way if _way_t > 0.0 else straight
	return Vector2(sin(a), cos(a))

## Whether so many metres that way are free of walls, not too steep and not too deep.
func _open(a: float, m: float) -> bool:
	Mobs.asks += 1
	var from := at
	var f := Vector3(sin(a), 0, cos(a))
	var n := maxi(1, ceili(m / 1.1))
	for i in n:
		var p := from + f * (m / n)
		if air < 1.6:
			var q := _clear_of(Vector3(p.x, from.y, p.z))
			if Vector2(q.x - p.x, q.z - p.z).length() > 0.25: return false
		p.y = World.floor_at(p.x, p.z, from.y + 0.7)
		if air < 1.6 and p.y - from.y > (m / n) * 1.3: return false
		if too_deep(p, from): return false
		from = p
	return true

## It goes there at this pace and looks where it goes, unless told otherwise.
func goto(to: Vector3, speed: float, dt: float, look := true) -> void:
	var w := way(to, dt)
	go = w * speed
	if look: face = atan2(w.x, w.y)

# ---------------------------------------------------------------- the plain swing

func begin_swing() -> void:
	var L: Array = (K.get("strikes", ["attack", "attack", "attack2"]) as Array).filter(func(q: String) -> bool: return fig.has(q))
	var n: String = L[rng.randi() % L.size()] if not L.is_empty() else "attack"
	var of := clampf(fig.long(n), 0.55, maxf(0.8, swing_time * 0.55))      # at its own pace, if it has the time
	blow = {"t": 0.0, "of": of, "at": of * fig.blow_at(n) / fig.long(n), "did": false}
	swing_t = swing_time * rng.randf_range(0.95, 1.08)
	fig.one(n, of)
	sound("attack", 0.8, rng.randf_range(0.94, 1.06))

func _swings(dt: float) -> void:
	var b := blow
	b.t += dt
	if not b.did and b.t >= b.at:
		b.did = true
		var h := him()
		if d <= K.reach + 0.7 and absf(angle_difference(yaw, yaw_to(h.at))) < 1.35 and level_with(h): hurt_him(float(K.get("feet_swing", 1.0)), "swing", K.school)
	if b.t >= b.of: blow = {}

## Whether nothing stands between it and him; asked anew five times a second.
func sees_him() -> bool:
	if Mobs.clock > _seen_t and Mobs.may_ask(Mobs.clock - _seen_t):
		Mobs.asks += 1
		_seen_t = Mobs.clock + 0.2 + rng.randf() * 0.05
		var h := him()
		_seen = World.clear(at + Vector3(0, minf(2.2, tall * 0.7) + minf(air, 2.0), 0), h.at + Vector3(0, 1.2, 0)) > 0.97
	return _seen

func level_with(h: Unit) -> bool: return h.at.y - at.y < tall * 0.6 + 2.2 + air and at.y + air - h.at.y < 3.4

## He is struck: `much` plain swings.
func hurt_him(much: float, what: String, school := "physical", o := {}) -> float:
	var h := him()
	if h == null or h.dead: return 0.0
	if what in ["bolt", "stone"]: much *= float(K.get("feet_swing", 1.0))
	elif what != "swing": much *= float(K.get("feet_told", 1.0))
	var how := {"id": what if what == "swing" else "%s_%s" % [id, what], "school": school}
	how.merge(o, true)
	var t1 := Time.get_ticks_usec() if Mobs.weighs else 0
	var went := Combat.harm(self, h, dmg * much * rng.randf_range(0.92, 1.08), how)
	if Mobs.weighs: Mobs.weigh("(harm)", t1)
	return went

# ---------------------------------------------------------------- struck, and falling

## Told by Mobs when Bus.hit names it.
func struck(src: Unit, amount: float, how: Dictionary) -> void:
	if st == "dead" or st == "down" or fig == null: return
	var hard := amount / maxf(1.0, hp_max)
	if lives > 0 and hp <= 1.5:
		goes_down()
		return
	if K.mends > 0.0 and (how.get("school") == "fire" or how.get("crit", false) or hard > 0.12): _burnt = 5.0
	var lit := 0.28 if how.get("dot", false) else 0.85 if how.get("crit", false) else 0.6
	if not fig.edge: _flash = maxf(_flash, lit)
	elif _flashed > 0.25:      # one who fills the picture is only lit round his edge, and not at every blow
		_flash = lit
		_flashed = 0.0
	if how.get("dot", false):
		if st in ["calm", "wait"]: Minds.roused(self, src)      # nobody goes on sleeping while he burns (Cinderbrand leaps to the next one)
		return
	if d < 40.0 and _hurt <= 0.0 and (_cried <= 0.0 or how.get("crit", false) or hard > 0.16):
		sound("hurt", 0.6, rng.randf_range(0.95, 1.08))
		_cried = rng.randf_range(4.0, 7.0)
	if src and (how.get("crit", false) or hard > 0.16) and not K.firm and move == null and _hurt <= 0.0:
		var u := (at - src.at) * Vector3(1, 0, 1)
		if u.length() > 0.05: vel += Vector2(u.normalized().x, u.normalized().z) * (4.0 if how.get("crit", false) else 2.5) / maxf(0.6, K.scale)
		held = 0.12
		if blow.is_empty(): fig.one("hit", 0.4)
		_hurt = 0.9
	elif _hurt <= 0.0 and blow.is_empty() and move == null:
		fig.nudge()
		_hurt = 0.35
	grudge = 8.0
	Minds.roused(self, src)

## The drowned do not lie still: with an aura that keeps it from dying it goes down, and rises once more.
func goes_down() -> void:
	lives -= 1
	stop_move(true)
	blow = {}
	auras.clear()
	auras.append({"id": "sealed", "name": "", "icon": "", "of": 0.0, "left": 0.0, "stacks": 1, "bad": false, "school": "shadow", "text": "", "sealed": true, "hidden": true})
	hp = 1.0
	set_st("down")
	fig.one("death", 1.0, true)
	sound("death", 0.7)
	Fx.play("%s_rise_again_cast" % id, {"unit": self, "at": at, "r": r * 2.0, "t": 2.6, "school": "shadow"})

func _rises(dt: float) -> void:
	var own := fig.has("rise")
	if own and t > 1.0 and t - dt <= 1.0: fig.one("rise", fig.long("rise"))
	if t > (3.0 if own else 2.6):
		auras.clear()
		hp = hp_max * float(K.get("rises_with", 0.4))
		if not own:
			fig.free_one()
			fig.one("cast", 0.7)
		Fx.play("%s_rise_again" % id, {"unit": self, "at": at, "r": r * 2.0, "school": "shadow"})
		sound("call", 1.0, 0.85)
		set_st("fight")
		swing_t = 0.8

func stop_move(broken: bool, opens := true) -> void:
	if move == null: return
	var m := move
	move = null
	m.end(broken)
	cast = {}
	if rank != "boss": air = hover
	out = false
	pause = maxf(pause, float(m.o.get("rest", 0.7)))
	if st == "move": set_st("fight")
	if broken: held = maxf(held, 0.25)
	elif opens and not dead and m.o.has("open"): out_of_breath(float(m.o.open))

## So many metres there are that way before it (a boss: to the edge of its lair).
func room(_from: Vector3, _yaw: float) -> float: return 99.0
## Its run has ended at a stone or a wall.
func ran_into(_p: Vector3) -> void:
	dazes(2.0)
	if fig.has("crash"): fig.one("crash", fig.long("crash"))
## It stands dazed for a while, and every blow tells. (Laid straight on it: a boss's own fault holds a boss too.)
func dazes(secs: float, takes := 0.25) -> void:
	stop_move(false, false)
	_opens(secs, takes, {"id": "dazed", "name": "Dazed", "text": "It ran into something. Strike!"})
	Snd.at("thud", at, 1.2, 0.8)
## After its great blow (`open` in minds.json, seconds): whoever stepped out of it has this long to strike.
func out_of_breath(secs: float, takes := 0.25) -> void: _opens(secs, takes, {"id": "breathless", "name": "Out of Breath", "text": "Its great blow is spent. Strike!"})
func _opens(secs: float, takes: float, what: Dictionary) -> void:
	blow = {}
	var a := {"icon": "dazed", "of": secs, "left": secs, "stacks": 1, "stun": true, "takes": {"all": takes}, "bad": true, "school": "physical"}.merged(what)
	auras.append(a)
	Bus.it.aura_on.emit(self, a)
	Fx.play("mob_dazed", {"unit": self, "t": secs})

func fall(by: Unit) -> void:
	if st == "dead": return
	stop_move(true)
	dead = true
	hp = 0.0
	blow = {}
	in_fight = false
	auras.clear()
	set_st("dead")
	carried = {}
	fig.dazed = false
	fig.free_one()
	fig.die(by.at if by else ahead(1.0))
	sound("death", 1.0, rng.randf_range(0.95, 1.05))
	for q: Fx.Handle in [_aura, _mend]: if q: q.stop()
	Lies.end_of(self)
	Mobs.fallen(self, by)

func _lie(dt: float) -> void:
	# what flies comes down
	if air > 0.0:
		fall_v += PUSH_G * dt
		air = maxf(0.0, air - fall_v * dt)
	else: fall_v = 0.0
	vel = vel.move_toward(Vector2.ZERO, dt * 9.0)
	if vel.length() > 0.05:
		var p := _stands(at + Vector3(vel.x, 0, vel.y) * dt, at)
		if p != Vector3.INF: at = p
		if _glow: _glow.move(at + Vector3(0, 0.1, 0))
	var full := has_gift()
	if gone <= 0.0 and (t > (LIES_FULL if full else maxf(float(K.get("lies", LIES)), fig.long("death") + 2.0 if fig and fig.has("death") else 0.0)) or d > 90.0 and t > 3.0):
		gone = 0.001
		if _glow: _glow.stop()
		Fx.play("mob_die", {"at": at, "r": r, "tint": Color(K.colour), "school": K.school})
	if gone > 0.0:
		gone += dt / MELTS
		_fade = clampf(gone, 0.0, 1.0)
	_shows(dt)

func has_gift() -> bool: return not (gift.get("items", []) as Array).is_empty()

func glow(on: bool) -> void:
	if _glow:
		_glow.stop()
		_glow = null
	if on:
		var best := 0
		for q: Dictionary in gift.items: best = maxi(best, Items.RARITY.find(q.get("rarity", "common")))
		_glow = Fx.play("loot_glow", {"at": at + Vector3(0, 0.1, 0), "r": r, "colour": Items.COLOURS[Items.RARITY[maxi(0, best)]], "scale": 1.0 + best * 0.2})

func free_all() -> void:
	if move: stop_move(true)
	if _glow: _glow.stop()
	for q: Fx.Handle in [_aura, _mend]: if q: q.stop()
	if fig and is_instance_valid(fig): fig.queue_free()
	fig = null
	if not dead:      # nobody felled it, but it is not there any more: a bolt still on its way and what burns on it find nobody
		dead = true
		auras.clear()
		cast = {}
	node = null

# ---------------------------------------------------------------- how it is seen

func _place() -> void:
	fig.position = at + Vector3(0, air, 0)
	fig.rotation = Vector3(_lean.x, yaw, _lean.y)

func _shows(dt: float) -> void:
	if fig == null: return
	_flash = maxf(0.0, _flash - dt * 4.0)
	_flashed += dt
	_born = minf(1.0, _born + dt * 2.0)
	var hide := 1.0 if out else maxf(_fade, 1.0 - _born)
	fig.look(_flash, hide if K.get("ghost", 0.0) <= 0.0 else maxf(hide, float(K.ghost)), tint)
	fig.visible = d < 190.0 and hide < 1.0
	if not fig.visible: return
	var up := Vector2.ZERO
	if K.lies_on_slopes > 0.0 and air < 0.4 and d < 40.0:
		if (Mobs.beat + _n) % 4 == 0: _slope = World.normal(at.x, at.z)
		var n := _slope
		up = Vector2(n.dot(Vector3(sin(yaw), 0, cos(yaw))), -n.dot(Vector3(cos(yaw), 0, -sin(yaw)))) * float(K.lies_on_slopes)
	_lean = _lean.lerp(up, minf(1.0, dt * 8.0))
	_place()
	fig.flees = st == "flee"
	fig.goes(Vector2(vel.length(), angle_difference(yaw, atan2(vel.x, vel.y)) if vel.length() > 0.3 else 0.0), air - hover)
	# far off its movements are drawn less often
	_late += dt
	var near := Mobs.drawn < DRAWN and (d < 16.0 or not blow.is_empty() and d < 30.0) or rank == "boss"
	if near or (Mobs.beat + _n) % (2 if d < 30.0 and Mobs.crowd < 2.0 else 3 if d < 60.0 else 6) == 0:
		Mobs.drawn += 1
		fig.step(_late)
		_late = 0.0

const DRAWN := 10            ## so many of the nearest move in every picture, the others in every second one
var _slope := Vector3.UP
var _think := randf() * 0.1
var _go := Vector2.ZERO
var _t0 := 0

## Between two calls, when it is far off and at peace: its figure goes on as it went.
func glides(dt: float) -> void: if fig and fig.visible: fig.position += Vector3(vel.x, 0, vel.y) * dt

## So far away that nobody sees whether it moves: it stands, and only knows how far he is.
func stands_far() -> void:
	d = far(him())
	if st == "home":      # on its way back it is there at once, and whole
		at = Vector3(home.x, World.floor_at(home.x, home.z, home.y + 0.7), home.z)
		air = hover
		vel = Vector2.ZERO
		Minds._goes_home(self, 0.0)
		if fig: _place()
		return
	if vel == Vector2.ZERO and air == hover: return
	vel = Vector2.ZERO
	air = hover
	hop_t = 0.0
	fig.goes(Vector2.ZERO, 0.0)
	fig.step(0.1)
	_place()

static var _count := 0
var _n := _tally()
static func _tally() -> int:
	_count += 1
	return _count
