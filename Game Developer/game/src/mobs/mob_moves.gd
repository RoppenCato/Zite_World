class_name MobMoves
extends RefCounted
## The kinds of specials; which mob has which, and its numbers, stands in data/minds.json. Owner: Curt. Each is told by a red shape or a cast bar, and each has its answer:
##   rush      runs along a line (boar, spear dash, swoop, roll)            step aside; lured into a stone it is dazed
##   leap      springs to a marked circle                                   leave the circle
##   bomb      throws to a circle, one or several, may leave a pool         leave the circle
##   shot      a missile at him, without a cast bar                         be out of sight as it is loosed
##   cast      a cast bar, then what `then` says: bolt hex wail             break it, or out of sight, out of reach
##   line      strikes along a line; `wave`: it rolls along it; `ball`: a thing rolls     step aside, dodge through
##   volley    several lines in a fan                                       stand between them
##   cone      before it, or behind it; `lasts`: a breath that goes on      go round it
##   circle    round itself or before it; `skin`: first it turns to stone   go away from it
##   ring      a ring with a safe middle                                    go to it
##   blink     is gone and stands behind him                                turn, step away from the mark
##   fade      cannot be seen for a while and strikes from behind           keep going, watch the mark
##   beam      turns over the ground like a hand of a clock                 run with it, or through it by a dodge
##   follow    a mark that goes with him and then stays                     run till it stays, then leave it
##   combo     several swings in a row, each its own shape                  behind it, away from the last
##   drain     holds him and drinks                                         break it, or get far away
##   latch     leaps on him and hangs there                                 dodge, or strike it hard
##   whirl     a whirl that wanders, orbs that follow                       keep away from it
##   heal      heals one of its own, or rains health on them                break it, draw them out of the rain
##   song      draws him near                                               break it, or something between them

static func make(m: Mob, o: Dictionary) -> MobMove:
	match o.get("kind", ""):
		"rush": return Rush.new(m, o)
		"leap": return Leap.new(m, o)
		"bomb": return Bomb.new(m, o)
		"shot": return Shot.new(m, o)
		"cast": return Cast.new(m, o)
		"line": return Line.new(m, o)
		"volley": return Volley.new(m, o)
		"cone": return Cone.new(m, o)
		"circle": return Circle.new(m, o)
		"ring": return Ring.new(m, o)
		"blink": return Blink.new(m, o)
		"fade": return Fade.new(m, o)
		"beam": return Beam.new(m, o)
		"follow": return Follow.new(m, o)
		"combo": return Combo.new(m, o)
		"drain": return Drain.new(m, o)
		"latch": return Latch.new(m, o)
		"whirl": return Whirl.new(m, o)
		"heal": return Heal.new(m, o)
		"song": return Song.new(m, o)
		"own": return Own.new(m, o)
	push_warning("no kind of special '%s' (%s)" % [o.get("kind", ""), m.id])
	return null

# ---------------------------------------------------------------- along a line

class Rush extends MobMove:
	var yaw := 0.0
	var line: Fx.Handle
	var runs := false
	var went := 0.0
	var did := false
	var left := 1
	var from := Vector3.ZERO
	var far := 15.0
	func begin() -> void:
		left = int(o.get("passes", 1))
		_ready(told())
	var _again := 1.2
	func _ready(secs: float) -> void:
		_again = secs
		t = 0.0
		runs = false
		did = false
		went = 0.0
		from = m.at
		yaw = m.yaw_to(him().at)
		far = minf(float(o.get("long", 15.0)), m.room(m.at, yaw))
		line = mark("line", {"at": m.at, "yaw": yaw, "long": long(), "wide": wide(), "t": secs})
		light("_cast", {"t": secs})
		if o.has("strikes"): m.fig.tell(str(o.strikes), secs + clampf((m.d - 1.0) / float(o.get("run", 13.0)), 0.05, 0.5))      # one movement, and its blow falls where he stands
		else: m.fig.one(str(o.get("windup", "windup")), secs, true)
		sound("tell")
		after(secs, _go)
	func long() -> float: return far
	func wide() -> float: return float(o.get("wide", 1.8))
	func _go() -> void:
		runs = true
		if not o.has("strikes"): m.fig.keep(str(o.get("anim", "run")), m.fig.rate_for(str(o.get("anim", "run")), float(o.get("run", 13.0))))
		light("", {"yaw": yaw, "long": long(), "at": m.at})
		sound()
	func tick(dt: float) -> void:
		if not runs:
			if t < _again - locks(wide() * 0.5, _again):
				yaw = lerp_angle(yaw, m.yaw_to(him().at), minf(1.0, dt * 7.0))
				MobMove.turn(line, yaw)
				if o.get("backs", 0.0) > 0.0: m.go = -Vector2(sin(yaw), cos(yaw)) * o.backs
			m.turn = 10.0
			m.face = yaw
			return
		var v := float(o.get("run", 13.0))
		m.face = yaw
		m.yaw = yaw
		var was := m.at
		var on := m.at + Vector3(sin(yaw), 0, cos(yaw)) * v * dt
		var p := m.steps(on, m.at)
		var u := went / long()
		if o.get("dips", false): m.air = m.hover * absf(cos(u * PI))      # what flies comes down to him and goes up again
		if p != Vector3.INF:
			m.at.x = p.x
			m.at.z = p.z
			m.at.y = World.floor_at(p.x, p.z, m.at.y + 0.7) if m.hover <= 0.0 else maxf(World.height(p.x, p.z), World.water(p.x, p.z))
		var got := (m.at.x - was.x) * sin(yaw) + (m.at.z - was.z) * cos(yaw)      # how far on, not how far aside: he does not slide round a stone
		went += v * dt
		if not did and MobMove.in_line(him(), was, yaw, v * dt + m.r + 0.4, wide()):
			did = true
			hit()
			fx("_hit", {"at": him().chest()})
		if got < v * dt * 0.45 and went > 1.0:      # into a stone or a wall
			if o.get("dazes", true) and m.hover <= 0.0 and not m.too_deep(on, m.at):      # at the water's edge it only stops
				_dazed()
				return
			went = long()
		if went >= long():
			left -= 1
			if left > 0 and m.d < 26.0:
				line.stop()
				_ready(float(o.get("again", 0.8)))
			else: done()
	func _dazed() -> void:
		done()
		m.ran_into(m.ahead(m.r))

class Leap extends MobMove:
	var to := Vector3.ZERO
	var from := Vector3.ZERO
	var ring: Fx.Handle
	var flies := false
	func r() -> float: return float(o.get("r", 1.8))
	func begin() -> void:
		to = him().at
		ring = mark("circle", {"at": to, "r": r(), "t": told() + air_time()})
		light("_cast", {"t": told()})
		m.fig.one("windup", told(), true)
		sound("tell")
		after(told(), _jump)
	func air_time() -> float: return float(o.get("flight", 0.5))
	func _jump() -> void:
		flies = true
		from = m.at
		m.fig.meets(str(o.get("anim", o.id)), air_time())
		sound()
	func tick(dt: float) -> void:
		if not flies:
			m.turn = 10.0
			m.face = m.yaw_to(to)
			if t < told() + air_time() - locks(r(), told() + air_time()):      # it follows him until just before
				to = MobMove.ground(to.lerp(him().at, minf(1.0, dt * 9.0)))
				MobMove.shift(ring, to)
			return
		var u := clampf((t - told()) / air_time(), 0.0, 1.0)
		var p := from.lerp(to, u)
		var s := m.steps(Vector3(p.x, m.at.y, p.z), m.at) if u > 0.9 or m.too_deep(p, from) else p      # he has gone into the water meanwhile: it comes down at the edge
		if s != Vector3.INF:
			m.at.x = s.x
			m.at.z = s.z
		m.at.y = World.floor_at(m.at.x, m.at.z, maxf(m.at.y, p.y) + 0.7)
		m.air = m.hover + sin(u * PI) * float(o.get("high", 1.8))
		if u >= 1.0:
			m.air = m.hover
			hit_circle(m.at, r())
			fx("", {"at": m.at, "r": r()})
			Mobs.heard(tag() + "_land", m.at, 1.0, 1.0, school())
			done()

class Line extends MobMove:
	var yaw := 0.0
	var line: Fx.Handle
	func long() -> float: return float(o.get("long", 14.0))
	func wide() -> float: return float(o.get("wide", 1.8))
	func begin() -> void:
		yaw = m.yaw_to(him().at)
		line = mark("line", {"at": m.at, "yaw": yaw, "long": long(), "wide": wide(), "t": told()})
		light("_cast", {"t": told()})
		tell(told())
		sound("tell")
		after(told(), _goes)
	func tick(dt: float) -> void:
		if t < told() - locks(wide() * 0.5, told()):
			yaw = lerp_angle(yaw, m.yaw_to(him().at), minf(1.0, dt * 8.0))
			MobMove.turn(line, yaw)
		m.turn = 10.0
		m.face = yaw
	func _goes() -> void:
		sound()
		var from := m.at
		var v := float(o.get("speed", 0.0))
		if v <= 0.0:
			fx("", {"at": from, "yaw": yaw, "long": long(), "wide": wide(), "from": m.spot("weapon"), "to": MobMove.ground(from + Vector3(sin(yaw), 0, cos(yaw)) * long())})
			hit_line(from, yaw, long(), wide())
			after(told() + float(o.get("ends", 0.35)), done)
			return
		var f := Vector3(sin(yaw), 0, cos(yaw))      # it rolls along: a wave, a great ball
		var a := yaw
		var w := wide()
		var deep := float(o.get("deep", 1.2))
		Lies.put({"at": from + f * (m.r + 0.4), "r": w * 0.5, "for": long() / v, "way": Vector2(f.x, f.z) * v, "every": 9.0, "src": m, "id": o.id, "school": school(), "much": much(), "aura": o.get("aura", {}), "shove": o.get("shove", 0.0), "stays": true, "walls": o.get("ball", false),
			"once": o.get("ball", false), "fx": fx_name("_fly"), "test": func(q: Lies.One) -> bool: return MobMove.in_line(Combat.hero, q.at - f * deep * 0.5, a, deep, w), "ends": func(q: Lies.One) -> void: Fx.play(fx_name("_hit"), {"at": q.at, "r": w * 0.6, "school": school()})})
		after(told() + 0.4, done)

class Volley extends MobMove:
	var yaw := 0.0
	var lines: Array = []
	func n() -> int: return int(o.get("n", 3))
	func apart() -> float: return float(o.get("apart", 0.35))
	func at_(i: int) -> float: return yaw + (i - (n() - 1) * 0.5) * apart()
	func begin() -> void:
		yaw = m.yaw_to(him().at)
		var gap := float(o.get("gap", 0.0))      # one after the other, from one side to the other
		for i in n(): lines.append(mark("line", {"at": m.at, "yaw": at_(i), "long": o.get("long", 22.0), "wide": o.get("wide", 1.3), "t": told() + i * gap}))
		light("_cast", {"t": told()})
		if gap > 0.0 and o.has("moments") and m.fig.has(str(o.get("anim", o.id))): m.fig.through(str(o.get("anim", o.id)), range(n()).map(func(i: int) -> float: return told() + i * gap), o.moments)
		else: tell(told())
		sound("tell")
		var struck := [false]
		for i in n(): after(told() + i * gap, func() -> void:
			if i == 0 or gap > 0.0: sound()
			var a := at_(i)
			var to := MobMove.ground(m.at + Vector3(sin(a), 0, cos(a)) * float(o.get("long", 22.0)))
			fx("_fly", {"from": m.spot("weapon"), "to": to + Vector3(0, 1.0, 0), "t": 0.35, "yaw": a})
			if gap > 0.0 or not struck[0]: struck[0] = hit_line(m.at, a, o.get("long", 22.0), o.get("wide", 1.3)))
		after(told() + (n() - 1) * gap + 0.35, done)
	func tick(dt: float) -> void:
		if t < told() - 0.4:
			yaw = lerp_angle(yaw, m.yaw_to(him().at), minf(1.0, dt * 6.0))
			for i in lines.size(): MobMove.turn(lines[i], at_(i))
		m.face = yaw
		m.turn = 10.0

# ---------------------------------------------------------------- on the ground

class Cone extends MobMove:
	var yaw := 0.0
	var h: Fx.Handle
	var _breathes := false      ## the whole breath is one movement
	func wide() -> float: return deg_to_rad(float(o.get("wide", 70.0)))
	func r() -> float: return float(o.get("r", 6.0))
	func off() -> float: return PI if o.get("behind", false) else 0.0
	func fits(u: Unit) -> bool:
		if o.get("behind", false): return m.d < r() * 0.8 and absf(angle_difference(m.yaw, m.yaw_to(u.at))) > 1.7
		return super.fits(u)
	func begin() -> void:
		yaw = m.yaw if o.get("behind", false) else m.yaw_to(him().at)
		h = mark("cone", {"at": m.at, "yaw": yaw + off(), "wide": wide(), "r": r(), "t": told()})
		light("_cast", {"t": told()})
		_breathes = float(o.get("lasts", 0.0)) > 0.0 and m.fig.breathes(str(o.get("anim", o.id)), told(), float(o.lasts))
		if not _breathes: tell(told())
		sound("tell")
		after(told(), _strikes)
	func tick(dt: float) -> void:
		if t < told() - locks(minf(m.d * tan(minf(1.2, wide() * 0.5)), 3.0), told()) and not o.get("behind", false):
			yaw = lerp_angle(yaw, m.yaw_to(him().at), minf(1.0, dt * 6.0))
			MobMove.turn(h, yaw + off())
		m.face = yaw
		m.turn = 10.0
	func _strikes() -> void:
		sound()
		var lasts := float(o.get("lasts", 0.0))
		var q := {"at": m.at, "yaw": yaw + off(), "wide": wide(), "r": r(), "from": m.spot("mouth" if lasts > 0.0 else "weapon")}
		if lasts <= 0.0:
			fx("", q)
			hit_cone(m.at, yaw + off(), wide(), r())
			if o.has("then"): _shards()
			after(told() + 0.4, done)
			return
		if not _breathes: m.fig.keep(str(o.get("holds", o.id)), 1.0)
		light("", q.merged({"t": lasts}))
		var n := maxi(1, roundi(lasts / 0.4))
		for i in n: after(told() + i * 0.4, func() -> void: hit_cone(m.at, yaw, wide(), r(), much() / n))
		after(told() + lasts, done)
	## and out of the ground beyond it come three more
	func _shards() -> void:
		var b: Dictionary = o.then
		for i in 3:
			var a := yaw + (i - 1) * 0.5
			var p := MobMove.ground(m.at + Vector3(sin(a), 0, cos(a)) * (r() + 2.6))
			MobMove.red("circle", {"at": p, "r": b.r, "t": b.told, "school": school()})
			Mobs.later(b.told, func() -> void:
				fx("_shards", {"at": p, "r": b.r})
				if not m.dead: hit_circle(p, b.r, b.hit))

class Circle extends MobMove:
	var at := Vector3.ZERO
	var waves := 1
	func r() -> float: return float(o.get("r", 5.0))
	func begin() -> void:
		var skin := float(o.get("skin", 0.0))
		if skin > 0.0:      # it turns to stone first, and little goes through
			Combat.lay(m, {"id": "stone_skin", "name": "Stone Skin", "icon": "stone_skin", "of": skin + 0.2, "less": 1.0 - float(o.get("lets", 0.2)), "bad": false, "text": "Little goes through. Wait, or get ready to run."})
			light("_skin", {"t": skin + told()})
			m.fig.one("skin", skin, true)
			sound("skin")
			after(skin, _marks)
		else: _marks()
	func _marks() -> void:
		var s := t
		at = m.ahead(float(o.get("ahead", 0.0)))
		mark("circle", {"at": at, "r": r(), "t": told()})
		light("_cast", {"t": told()})
		tell(told())
		sound("tell")
		after(s + told(), func() -> void:
			sound()
			fx("", {"at": at, "r": r()})
			hit_circle(at, r())
			if o.has("lie"): _leaves(at)
			after(s + told() + 0.45, done))
	func tick(_dt: float) -> void:
		if o.get("skin", 0.0) > 0.0 and t < float(o.skin): m.face = m.yaw_to(him().at)
		else: m.face = m.yaw
	func _leaves(p: Vector3) -> void:
		var l: Dictionary = o.lie
		Lies.put({"at": p, "r": r(), "src": m, "id": o.id, "school": school()}.merged(l, true))

class Ring extends MobMove:
	func begin() -> void:
		m.fig.tell(str(o.get("anim", "cast")), told())
		var r0 := float(o.get("r0", 3.0))
		var r := float(o.get("r", 8.0))
		mark("ring", {"at": m.at, "r0": r0, "r": r, "t": told()})
		light("_cast", {"t": told()})
		sound("tell")
		after(told(), func() -> void:
			sound()
			fx("", {"at": m.at, "r": r, "r0": r0})
			hit_ring(m.at, r0, r)
			after(told() + 0.4, done))

class Bomb extends MobMove:
	var hand := 0.0      ## the second at which it leaves the hand
	func begin() -> void:
		var n := int(o.get("n", 1))
		var gap := float(o.get("gap", 0.35))
		hand = clampf(m.fig.blow_at(str(o.get("anim", o.id))), 0.3, told() * 0.6) if not o.get("rains", false) else 0.0
		tell(maxf(hand, 0.4))
		light("_cast", {"t": 0.6})
		for i in n: after(i * gap, _one.bind(i, n))
		after((n - 1) * gap + maxf(minf(told(), 0.9), hand + 0.3), done)
	func tick(_dt: float) -> void: m.face = m.yaw_to(him().at)
	func _one(i: int, n: int) -> void:
		var p := him().at if o.get("rains", false) or i == 0 else MobMove.where_he_goes(told())
		var wide := float(o.get("spread", 0.0))
		if i > 0 and wide > 0.0: p += Vector3(m.rng.randf_range(-1, 1), 0, m.rng.randf_range(-1, 1)) * wide
		p = MobMove.ground(p)
		var r := float(o.get("r", 2.6))
		var secs := told()
		var red := MobMove.red("circle", {"at": p, "r": r, "t": secs, "school": school()})
		if o.get("rains", false): sound()
		else: Mobs.later(hand, func() -> void:
			if m.dead: red.stop()      # it was never thrown
			else:
				sound()
				Fx.play(fx_name("_fly"), {"from": m.spot("hand_r"), "to": p, "t": secs - hand, "arc": 3.0, "school": school()}))
		var alive := [true]
		Mobs.later(hand + 0.01, func() -> void: alive[0] = not m.dead)
		# once thrown it falls, though he who threw it be dead by then
		Mobs.later(secs, func() -> void:
			if not alive[0]: return
			fx("", {"at": p, "r": r})
			Mobs.heard(tag() + "_land", p, 1.0, 1.0, school())
			lays = i == n - 1 or not o.get("aura_last", false)
			hit_circle(p, r)
			if o.has("lie"): Lies.put({"at": p, "r": r, "src": m, "id": o.id, "school": school(), "stays": true}.merged(o.lie, true)))

# ---------------------------------------------------------------- from afar

class Shot extends MobMove:
	func begin() -> void:
		var w := float(o.get("wind", 0.5))
		tell(w, str(o.get("anim", "attack")))
		m.face = m.yaw_to(him().at)
		after(w, func() -> void:
			if him().dead or not m.sees_him():
				done()
				return
			sound()
			var secs := clampf(m.at.distance_to(him().at) / float(o.get("speed", 24.0)), 0.08, 1.4)
			Lies.fly(m.spot("weapon"), him(), secs, fx_name("_fly"), {"school": school(), "arc": o.get("arc", 0.0)}, func() -> void:
				if not him().dead: hit()
				fx("_hit", {"at": him().chest()}))
			after(w + 0.25, done))
	func tick(_dt: float) -> void: m.face = m.yaw_to(him().at)

class Cast extends MobMove:
	func begin() -> void:
		var secs := float(o.get("cast", 2.0))
		casts(secs)
		light("_cast", {"t": secs, "at": m.spot("hand_r")})
		sound("cast")
		cast(secs, str(o.get("name", o.id.capitalize())), _then, true)
		if o.get("then", "bolt") == "wail": mark("circle", {"at": m.at, "r": o.get("r", 9.0), "t": secs})
	func tick(_dt: float) -> void: m.face = m.yaw_to(him().at)
	func _then() -> void:
		m.fig.let_go()
		sound()
		match o.get("then", "bolt"):
			"bolt":
				if m.d < 40.0 and m.sees_him():
					var secs := clampf(m.at.distance_to(him().at) / float(o.get("speed", 17.0)), 0.1, 1.8)
					Lies.fly(m.spot("hand_r"), him(), secs, fx_name("_fly"), {"school": school()}, func() -> void:
						if not him().dead: hit()
						fx("_hit", {"at": him().chest(), "r": 1.2})
						if o.has("lie"): Lies.put({"at": him().at, "r": 2.4, "src": m, "id": o.id, "school": school(), "stays": true, "wait": 0.8}.merged(o.lie, true)))
			"hex":
				if m.d < 24.0 and m.sees_him():
					fx("_hit", {"at": him().chest()})
					hit()
			"wail":
				fx("", {"at": m.at, "r": o.get("r", 9.0)})
				if m.sees_him(): hit_circle(m.at, o.get("r", 9.0))
		done()

class Follow extends MobMove:
	var n := 0
	func fits(h: Unit) -> bool: return super.fits(h)
	func begin() -> void:
		var r := float(o.get("r", 2.6))
		var chase := float(o.get("chase", 1.8))
		m.fig.tell(str(o.get("anim", "cast")), minf(0.9, chase))
		light("_cast", {"t": chase})
		sound("tell")
		var h := MobMove.red("circle", {"at": him().at, "r": r, "t": chase + told(), "school": school()})
		var p := [him().at]
		var one := Lies.put({"at": him().at, "r": r, "for": chase + told(), "src": m, "id": o.id, "fx": "", "every": 99.0, "wait": 0.0, "test": func(_q: Lies.One) -> bool: return false,
			"each": func(q: Lies.One, dt: float) -> void:
				if q.left > told():
					p[0] = MobMove.ground((p[0] as Vector3).lerp(him().at, minf(1.0, dt * 6.0)))
					MobMove.shift(h, p[0])})
		one.ends = func(_q: Lies.One) -> void:
			if one.left > 0.05:      # whoever called it is dead: it does not come
				h.stop()
				return
			fx("", {"at": p[0], "r": r})
			Mobs.heard(tag(), p[0], 1.0, 1.0, school())
			hit_circle(p[0], r)
		after(0.9, done)

class Whirl extends MobMove:
	func begin() -> void:
		var secs := float(o.get("cast", 1.4))
		casts(secs)
		light("_cast", {"t": secs})
		sound("cast")
		cast(secs, str(o.get("name", o.id.capitalize())), func() -> void:
			sound()
			m.fig.let_go()
			var n := int(o.get("n", 1))
			for i in n:
				var a := m.yaw + (i - (n - 1) * 0.5) * 0.9
				Lies.put({"at": m.ahead(1.2, a), "r": o.get("r", 1.8), "for": o.get("lasts", 7.0), "src": m, "id": o.id, "school": school(), "much": much(), "every": o.get("bites", 0.7), "aura": o.get("aura", {}), "once": o.get("once", false), "stays": o.get("stays", false),
					"way": Vector2(sin(a), cos(a)) * float(o.get("speed", 3.4)), "follows": o.get("follows", 0.9), "wanders": o.get("wanders", 0.0), "wait": 0.3, "fx": fx_name("_lie"),
					"ends": func(q: Lies.One) -> void: Fx.play(fx_name("_hit"), {"at": q.at + Vector3(0, 0.8, 0), "r": q.r, "school": school()})})
			done(), true)
	func tick(_dt: float) -> void: m.face = m.yaw_to(him().at)

# ---------------------------------------------------------------- not where one thought

class Blink extends MobMove:
	var to := Vector3.ZERO
	var goes := 0.0
	func begin() -> void:
		var h := him()
		var back := bool(o.get("away", false))
		var a := h.yaw + PI if not back else m.yaw_to(h.at) + PI + m.rng.randf_range(-0.7, 0.7)
		var l := h.r + m.r + 0.7 if not back else 11.0
		to = MobMove.ground((h.at if not back else m.at) + Vector3(sin(a), 0, cos(a)) * l)
		if m._stands(to, to) == Vector3.INF or m.too_deep(to, m.at): to = m.at
		var clip := str(o.get("anim", "blink"))
		if m.fig.has(clip):
			goes = m.fig.blow_at(clip) if clip == "blink" else 0.45
			m.fig.meets(clip, goes)
			sound("tell")
		after(goes, func() -> void:
			fx("_out", {"at": m.at + Vector3(0, 0.6, 0), "r": m.r * 1.5})
			sound("out")
			m.out = true)
		if not back: mark("circle", {"at": to, "r": m.r + 0.3, "t": goes + 0.45})      # only where it will stand, not under his feet: this red does not hurt, and who dodged it had no dodge left for the bite
		goes += 0.45
		after(goes, _comes.bind(back))
	func _comes(back: bool) -> void:
		m.out = false
		m.at = to
		m.yaw = m.yaw_to(him().at)
		m.face = m.yaw
		m.vel = Vector2.ZERO
		fx("_in", {"at": to + Vector3(0, 0.6, 0), "r": m.r * 1.5})
		sound("in")
		if back:
			done()
			return
		var r := float(o.get("r", 3.2))
		var a := m.yaw
		mark("cone", {"at": to, "yaw": a, "wide": 1.7, "r": r, "t": told()})
		tell(told(), "attack2")
		after(goes + told(), func() -> void:
			fx("", {"at": m.at, "yaw": a, "r": r})
			hit_cone(m.at, a, 1.7, r)
			after(goes + 0.3 + told(), done))

class Fade extends MobMove:
	func begin() -> void:
		var own := m.fig.has("fade")      # sinks into the ground, and comes up with the blow: one movement
		var down: float = m.fig.moment("fade")[0] if own else 0.0
		if own: m.fig.one("fade", m.fig.long("fade"))
		sound("out")
		after(down, func() -> void:
			fx("_out", {"at": m.at + Vector3(0, 0.6, 0), "r": m.r * 1.6})
			m.out = true)
		var hides := float(o.get("hides", 1.6)) + down
		after(hides, func() -> void:
			var h := him()
			var a := h.yaw + PI + m.rng.randf_range(-0.5, 0.5)
			var p := MobMove.ground(h.at + Vector3(sin(a), 0, cos(a)) * (m.r + 1.6))
			if not m.too_deep(p, m.at): m.at = p
			m.yaw = m.yaw_to(h.at)
			m.face = m.yaw
			mark("circle", {"at": m.ahead(1.4), "r": o.get("r", 2.6), "t": told()})
			light("_in", {"at": m.at, "r": m.r})
			sound("tell")
			after(hides + 0.15, func() -> void: m.out = false)
			if own: m.fig.comes_up("fade", told(), float(m.fig.moment("fade")[1]), float(o.get("blow", 1.22)))
			else: tell(told(), "attack2")
			after(hides + told(), func() -> void:
				fx("", {"at": m.ahead(1.4), "r": o.get("r", 2.6), "yaw": m.yaw})
				hit_circle(m.ahead(1.4), o.get("r", 2.6))
				after(hides + told() + 0.4, done)))

class Beam extends MobMove:
	var a0 := 0.0
	var way := 1.0
	var ray: Fx.Handle
	var bites := 0.0
	var line: Fx.Handle
	func long() -> float: return float(o.get("long", 16.0))
	func arc() -> float: return deg_to_rad(float(o.get("arc", 150.0)))
	func secs() -> float: return float(o.get("lasts", 2.2))
	func begin() -> void:
		way = 1.0 if m.rng.randf() < 0.5 else -1.0
		a0 = m.yaw_to(him().at) - way * arc() * 0.45
		line = mark("line", {"at": m.at, "yaw": a0, "long": long(), "wide": o.get("wide", 1.6), "t": told()})
		Trial.sweep("line", {"at": m.at, "yaw": a0, "long": long(), "wide": o.get("wide", 1.6)}, way * arc() / secs(), told(), secs())
		light("_cast", {"t": told()})
		var clip := str(o.get("anim", "cast"))
		var whole: bool = o.get("holds", clip) == clip and m.fig.breathes(clip, told(), secs())
		if not whole: m.fig.tell(clip, told())
		sound("tell")
		after(told(), func() -> void:
			if not whole: m.fig.keep(str(o.get("holds", "cast")), 1.0)
			ray = light("_beam", {"from": m.spot("mouth"), "to": _to(a0), "t": secs(), "unit": null})
			sound())
		after(told() + secs(), done)
	func _to(a: float) -> Vector3: return MobMove.ground(m.at + Vector3(sin(a), 0, cos(a)) * long()) + Vector3(0, 0.6, 0)
	func tick(dt: float) -> void:
		m.turn = 12.0
		m.face = a0
		if t < told(): return
		var a := a0 + way * arc() * clampf((t - told()) / secs(), 0.0, 1.0)
		m.face = a
		m.yaw = a
		MobMove.reach(ray, m.spot("mouth"), _to(a))
		bites -= dt
		if bites <= 0.0 and MobMove.in_line(him(), m.at, a, long(), o.get("wide", 1.6)) and m.sees_him():
			bites = 0.8
			hit()

class Combo extends MobMove:
	var n := 0
	var whole := false
	func begin() -> void:
		whole = o.has("moments") and m.fig.has(str(o.id))
		if whole:
			var secs := []
			var s := 0.0
			for q: Dictionary in o.swings:
				secs.append(s + float(q.told))
				s += float(q.told) + float(q.get("rest", 0.12))
			m.fig.through(str(o.id), secs, o.moments)
		_next()
	func _next() -> void:
		var L: Array = o.swings
		if n >= L.size() or him().dead:
			done()
			return
		var q: Dictionary = L[n]
		n += 1
		var a := m.yaw_to(him().at)
		m.yaw = lerp_angle(m.yaw, a, 0.7)
		m.face = m.yaw
		var s := t
		var secs := float(q.told)
		var wide := deg_to_rad(float(q.get("wide", 90.0)))
		var yaw := m.yaw
		var step_ := float(q.get("step", 0.8))
		if m.d > 1.0: m.vel = Vector2(sin(yaw), cos(yaw)) * step_ * 3.0
		var at := m.at + Vector3(sin(yaw), 0, cos(yaw)) * step_ * 0.4
		if wide > 6.0: mark("circle", {"at": at, "r": q.r, "t": secs})
		else: mark("cone", {"at": at, "yaw": yaw, "wide": wide, "r": q.r, "t": secs})
		if not whole: tell(secs, str(q.get("anim", "attack2" if n % 2 == 0 else "attack")))
		after(s + secs, func() -> void:
			fx("", {"at": at, "yaw": yaw, "wide": wide, "r": q.r, "n": n})
			sound()
			if wide > 6.0: hit_circle(at, q.r, q.hit)
			else: hit_cone(at, yaw, wide, q.r, q.hit)
			after(s + secs + float(q.get("rest", 0.12)), _next))

# ---------------------------------------------------------------- hold, drink, heal, sing

class Drain extends MobMove:
	var ray: Fx.Handle
	var bites := 0.5
	var on := false
	func begin() -> void:
		m.fig.holds(own("cast"))
		light("_cast", {"t": told()})
		sound("tell")
		cast(told(), str(o.get("name", "Grip")), func() -> void:
			if m.d > float(o.get("r", 9.0)) or not m.sees_him():
				done()
				return
			on = true
			sound()
			ray = light("_beam", {"from": m.spot("hand_r"), "to": him(), "unit": null, "t": o.get("lasts", 4.0)})
			cast(float(o.get("lasts", 4.0)), str(o.get("name", "Grip")), done, true, true)
			Mobs.lay(m, {"id": "gripped", "name": "Gripped", "of": o.get("lasts", 4.0), "slow": 0.45, "bad": true, "school": school(), "text": "Something drinks from you. Run, or break it."}, "%s_%s" % [m.id, o.id]))
	func tick(dt: float) -> void:
		m.face = m.yaw_to(him().at)
		if not on: return
		MobMove.reach(ray, m.spot("hand_r"), him().chest())
		if m.d > float(o.get("r", 9.0)) + 2.5 or him().dead or not m.sees_him():
			done()
			return
		bites -= dt
		if bites <= 0.0:
			bites = 0.5
			var went := m.hurt_him(much() * 0.5 / float(o.get("lasts", 4.0)), o.id, school())
			if went > 0.0: Combat.heal(m, m, went * float(o.get("drinks", 3.0)), {"id": "%s_%s" % [m.id, o.id], "school": school()})
	func leaves(_broken: bool) -> void: if on: Mobs.lift("gripped")

class Latch extends MobMove:
	var on := false
	var bites := 0.4
	var was := Vector3.ZERO
	var had := 0.0
	var side := 0.0
	func begin() -> void:
		mark("circle", {"at": him().at, "r": 1.5, "t": told()})
		m.fig.one("windup", told(), true)
		sound("tell")
		var p := him().at
		after(told(), func() -> void:
			if not MobMove.in_circle(him(), p, 1.5) or m.d > 9.0:
				m.fig.one("attack", 0.7)
				m.vel = Vector2(sin(m.yaw), cos(m.yaw)) * 7.0
				after(told() + 0.6, done)
				return
			on = true
			had = m.hp
			was = him().at
			side = him().yaw + PI
			sound()
			if not m.fig.hangs(str(o.id)): m.fig.keep(str(o.id), 1.0)
			hit(0.4)
			after(told() + float(o.get("lasts", 5.0)), done))
	func tick(dt: float) -> void:
		m.face = m.yaw_to(him().at)
		if not on: return
		var h := him()
		# a dodge, a blink or a hard blow throws it off
		if h.at.distance_to(was) > 11.5 * dt + 0.25 and h.at.distance_to(was) > 0.3 or had - m.hp > m.hp_max * 0.14 or h.dead:
			m.air = 0.0
			m.held = 0.6
			var a := m.rng.randf() * TAU
			m.shoved(h.at + Vector3(sin(a), 0, cos(a)) * 2.6, 0.35, 0.8)
			done()
			return
		was = h.at
		m.at = h.at + Vector3(sin(side), 0, cos(side)) * (h.r * 0.5 + float(m.K.get("broad", 0.5)) * 0.4 * float(m.K.scale))      # its mouth at his back
		m.air = 0.55
		m.yaw = side + PI
		bites -= dt
		if bites <= 0.0:
			bites = 0.8
			var went := m.hurt_him(much() * 0.8 / float(o.get("lasts", 5.0)), o.id, school())
			if went > 0.0: Combat.heal(m, m, went * float(o.get("drinks", 1.5)), {"id": "%s_%s" % [m.id, o.id], "school": school()})

class Heal extends MobMove:
	var who: Mob
	func fits(_h: Unit) -> bool:
		if (m.is_("silence") or not m.can_act()): return false
		var worst := 0.78
		for u in Mobs.list:
			var q := u as Mob
			if q and not q.dead and q.in_fight and q.share() < worst and q.flat(m.at) < 20.0:
				worst = q.share()
				who = q
		return who != null
	func begin() -> void:
		if m.fig.noted(own("cast")): m.fig.holds(own("cast"))      # held as long as the bar runs
		else: casts(float(o.get("cast", 2.2)))
		light("_cast", {"t": o.get("cast", 2.2)})
		sound("cast")
		cast(float(o.get("cast", 2.2)), str(o.get("name", "Mend")), func() -> void:
			sound()
			m.fig.let_go()
			if who == null or who.dead: who = m
			if o.get("rains", false):
				Lies.put({"at": who.at, "r": o.get("r", 5.0), "for": o.get("lasts", 6.0), "src": m, "id": o.id, "school": school(), "heals": o.get("each", 0.035), "every": 1.0, "fx": fx_name("_lie")})
			else:
				fx("", {"unit": who, "at": who.chest()})
				Combat.heal(m, who, who.hp_max * float(o.get("share", 0.3)), {"id": "%s_%s" % [m.id, o.id], "school": school()})
			done())
	func tick(_dt: float) -> void: if who and who != m: m.face = m.yaw_to(who.at)

class Song extends MobMove:
	var on := false
	func begin() -> void:
		m.fig.holds("cast")
		light("_cast", {"t": o.get("cast", 1.8)})
		sound("cast")
		cast(float(o.get("cast", 1.8)), str(o.get("name", "Song")), func() -> void:
			if not m.sees_him() or m.d > 24.0:
				done()
				return
			on = true
			sound()
			light("", {"from": m.spot("mouth"), "to": him(), "t": o.get("lasts", 2.0)})
			cast(float(o.get("lasts", 2.0)), str(o.get("name", "Song")), _near, true, true))
	func tick(dt: float) -> void:
		m.face = m.yaw_to(him().at)
		if on and m.sees_him() and m.d > 1.0: Mobs.drag_him((m.at - him().at).normalized() * float(o.get("pull", 5.5)) * dt)
	func _near() -> void:
		var s := t
		mark("circle", {"at": m.at, "r": o.get("r", 4.5), "t": told()})
		m.fig.tell("attack2", told())
		after(s + told(), func() -> void:
			fx("_hit", {"at": m.at, "r": o.get("r", 4.5)})
			hit_circle(m.at, o.get("r", 4.5))
			done())

## A boss's own: his script has a function do_<id>(move).
class Own extends MobMove:
	func begin() -> void:
		if m.has_method("do_" + str(o.id)): m.call("do_" + str(o.id), self)
		else:
			push_warning("%s has no do_%s" % [m.id, o.id])
			done()
