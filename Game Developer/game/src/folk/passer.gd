class_name Passer
extends Person
## One who has somewhere to go (`way`: errand): his round of two to four places of the town (Streets finds them, and the ways), at each something to do for 8 to 20 seconds, and on. Owner: Dale. Who they are: data/passers.json.
## `mate`: he walks beside another, and they talk as they go. `stays`: he is about by night too (a guard on his beat); the others go home at dusk, in at a door, and come out of it in the morning.
## `holds`: "yoke" (two baskets over his shoulders), "broom". Nobody speaks with him by the key; he says one of his lines in passing, and what he is stands over his head only when he is near.

const NEAR := 7.5                ## metres: so near one reads what he is
## what he does at a place: [movement, how long at least, at most], by turns
const DOES := {
	"stall": [["idle_look", 3, 5], ["talk", 2, 4], ["idle_look", 3, 5], ["listen", 2, 4]], "well": [["interact", 3, 5], ["drink", 1.6, 1.6], ["idle_look", 4, 8]],
	"bench": [["sit", 14, 24]], "cushions": [["sit_ground", 14, 24]], "warm": [["warm", 6, 10], ["idle_look", 3, 6]], "board": [["idle_look", 5, 9], ["listen", 3, 5]],
	"gaze": [["idle_look", 4, 7], ["listen", 4, 8]], "stone": [["idle_look", 4, 7], ["listen", 4, 6]], "tend": [["tend", 9, 16]], "work": [["work", 8, 14]],
	"person": [["talk", 3, 5], ["listen", 3, 5], ["talk", 3, 5], ["listen", 2, 4]], "door": [["idle", 1, 2]], "guard": [["idle_look", 5, 9], ["idle", 4, 9]], "sweep": [["sweep", 9, 16]]}

var town: Streets.Town
var gone := false                ## he is at home, behind his door
var goes := false                ## he is on his way
var place := -1                  ## where he is, or where he goes to
var _seat := {}                  ## the place he has taken: this one, or the next beside it
var _set := false
var _leg := 0
var _path := PackedVector3Array()
var _pi := 0
var _least := INF                ## so near he has been to where he goes next
var _does: Array = []
var _act := 0
var _act_t := 0.0
var _until := 0.0
var _in := 0.0                   ## going in at a door: 0 to 1, or out again
var _way_in := Vector3.ZERO
var _side := 0.0                 ## so far beside the middle of his way
var _mate: Passer
var _led: Passer                 ## he who walks beside him
var _turn := 0.0                 ## of the two: until when he speaks
var _mine := false
var _held: Node3D
var _bed := 0.0

func _init(r: Dictionary) -> void:
	super(r)
	_bed = (absi(hash(id + "bed")) % 100) / 100.0

func late() -> bool:
	if row.get("stays", false): return false
	var h := World.clock
	return h > 20.0 + _bed * 1.4 or h < 5.6 + _bed * 1.2

# ---- where he is when somebody comes ----

## His town is awake and somebody is near: he is somewhere on his round.
func begin(t: Streets.Town) -> void:
	town = t
	_set = true
	_in = 0.0
	if row.has("mate"):
		_mate = Folk.people[row.mate]
		_mate._led = self
		gone = _mate.gone
		at = _mate.at
		if not gone: _beside(100.0)
		return
	var r: Dictionary = town.rounds.get(id, {})
	goes = false
	if r.is_empty() or (r.at as Array).size() < 2:
		gone = true
		return
	gone = late() and r.door >= 0
	_leg = absi(hash(id)) % (r.at as Array).size()
	place = r.at[_leg]
	at = town.places[place].foot
	if gone:
		at = town.places[r.door].at
		return
	if randf() < 0.55:      # on his way already
		_set_out()
		if goes:
			var far := 0.0
			for i in range(1, _path.size()): far += _path[i].distance_to(_path[i - 1])
			far *= randf() * 0.95
			for i in range(1, _path.size()):
				var l := _path[i].distance_to(_path[i - 1])
				if far <= l:
					at = _path[i - 1].lerp(_path[i], far / maxf(l, 0.01))
					_pi = i
					break
				far -= l
			yaw = atan2(_path[_pi].x - at.x, _path[_pi].z - at.z)
			return
	_come(true)

## Nobody is near any more.
func end() -> void:
	lose()
	_leave()
	_set = false
	goes = false
	place = -1

func _set_out(to := -1) -> void:
	var r: Dictionary = town.rounds[id]
	var from := place
	if to < 0:
		_leg = (_leg + 1) % (r.at as Array).size()
		to = r.at[_leg]
	_leave()
	_path = town.ways.get(Vector2i(from, to), PackedVector3Array())
	place = to
	goes = _path.size() > 1
	_pi = 1 if goes and Vector2(at.x - _path[0].x, at.z - _path[0].z).length() < 0.5 else 0
	_stuck = 0.0
	_least = INF
	if goes: return
	if to == r.door and late(): _go_in()
	else: _come(false)

## At home for the night.
func _go_in() -> void:
	goes = false
	_way_in = town.places[place].get("in", Vector3.ZERO)
	_in = -0.001
	if _way_in == Vector3.ZERO: gone = true

func _leave() -> void:
	if _seat: _seat.taken = ""
	_seat = {}

## He has come to his place, or the one beside it if somebody stands there.
func _come(at_once: bool) -> void:
	goes = false
	var p: Dictionary = town.places[place]
	if p.taken not in ["", id]:
		for i in town.places.size():
			var q := town.places[i]
			if q.taken == "" and q.kind == p.kind and (q.at as Vector3).distance_to(p.at) < 3.4 and not town.ways.get(Vector2i(place, i), PackedVector3Array()).is_empty() or q.taken == "" and i != place and q.kind == p.kind and (q.at as Vector3).distance_to(p.at) < 2.2:
				p = q
				break
	if p.taken not in ["", id]:      # no room: a look over the other's shoulder, and on
		home = at
		home_yaw = float(p.yaw)
		_does = [["idle_look", 2, 3]]
		_act = 0      # the list before it may have been longer
		_act_t = 3.0
		_until = 2.5
		return
	_seat = p
	p.taken = id
	home = p.at
	home_yaw = float(p.yaw)
	_does = DOES["guard" if row.get("beat", false) else "sweep" if row.get("holds", "") == "broom" and p.kind in ["door", "stall", "person", "stone", "gaze"] else p.kind]
	if row.get("beat", false): home_yaw += PI      # a guard looks away from it, at the people
	if row.get("holds", "") == "yoke" and p.kind in ["tend", "work", "bench", "cushions"]: _does = DOES.gaze
	_act = 0
	_act_t = randf_range(_does[0][1], _does[0][2])
	_until = randf_range(8.0, 20.0) if p.kind not in ["bench", "cushions"] else _act_t
	if at_once:
		at = home
		yaw = home_yaw

# ---- once a frame ----

func tick(dt: float, h: Vector3, into: Node3D, speaks: bool, may_make: bool) -> bool:
	if not _set:
		d = INF
		return false
	if _mate: gone = _mate.gone
	if gone:
		d = INF
		if node: lose()
		if _mate == null and not late() and (town.rounds.get(id, {}).get("at", []) as Array).size() > 1 and town.rounds[id].door >= 0: _wake()
		return false
	return super(dt, h, into, speaks, may_make)

func _wake() -> void:
	gone = false
	place = town.rounds[id].door
	var p := town.places[place]
	_way_in = p.get("in", Vector3.ZERO)
	_in = 1.0
	at = p.at + _way_in
	yaw = p.yaw + PI
	_leg = 0
	_set_out(town.rounds[id].at[0])

func lose() -> void:
	super()
	_held = null

func _make(into: Node3D) -> void:
	var was := at
	var h := home
	super(into)
	at = was      # he may be on a deck: the ways know how high he is
	home = h
	if row.has("holds") and node: _held = Carried.give(node, row.holds)

func _live(dt: float, h: Vector3) -> void:
	var clip := ""
	var go := 0.0
	var want := yaw
	if _in > 0.0:      # out at his door
		_in = maxf(0.0, _in - dt / 1.6)
		at = town.places[town.rounds[id].door].at + _way_in * _in
		_v = 0.9
		_finish(dt, "", yaw)
		return
	if _mate:
		_beside(dt)
		return
	var r: Dictionary = town.rounds[id]
	if _in < 0.0:      # in at it
		_in -= dt / 1.6
		at += _way_in * dt / 1.6
		_v = 0.9
		if _in < -1.0:
			gone = true
			_in = 0.0
			_leave()
			return
		_finish(dt, "", atan2(_way_in.x, _way_in.z))
		return
	if goes:
		go = float(row.get("walk", WALK)) * lerpf(1.0, _legs, 0.6)
		var to := _path[_pi]
		var way := Vector2(to.x - at.x, to.z - at.z)
		var on := way.normalized()
		# he keeps a little to the right, and steps aside for whoever comes towards him
		var off := 0.3
		var him := Vector2(h.x - at.x, h.z - at.z)
		var ahead := him.dot(on)
		if ahead > -0.4 and ahead < 2.6:
			var beside := him.dot(Vector2(-on.y, on.x))      # more than 0: the hero is to his right
			if absf(beside) < 0.95: off = -0.85 if beside > 0.0 else 0.95
		_side = lerpf(_side, off if way.length() > 1.2 else 0.0, 1.0 - exp(-3.0 * dt))
		var aim := Vector2(to.x, to.z) + Vector2(-on.y, on.x) * _side
		way = aim - Vector2(at.x, at.z)
		want = atan2(way.x, way.y)
		if way.length() < _least - 0.15:
			_least = way.length()
			_stuck = 0.0
		else: _stuck += dt      # he comes no nearer: past it, then
		if _pi == _path.size() - 1 and way.length() < 1.8 and place != r.door and town.places[place].taken not in ["", id]:      # somebody stands there
			_come(false)
			_finish(dt, "", want)
			return
		if way.length() < 0.35 or way.dot(on) < 0.0 or _stuck > 2.5:
			_pi += 1
			_stuck = 0.0
			_least = INF
			if _pi >= _path.size():
				if place == r.door and late(): _go_in()
				else: _come(false)
				return
	else:
		var left := Vector2(home.x - at.x, home.z - at.z)
		if left.length() > 0.12:      # the last step, to the counter or onto the bench
			at += Vector3(left.x, 0, left.y).limit_length(1.0 * dt)
			go = 0.7 if left.length() > 0.4 else 0.0
			if left.length() > 0.7: want = atan2(left.x, left.y)
			else: want = home_yaw
		else:
			want = home_yaw
			_until -= dt
			_act_t -= dt
			if _act_t <= 0.0:
				_act = (_act + 1) % _does.size()
				_act_t = randf_range(_does[_act][1], _does[_act][2])
			clip = _does[_act][0]
			var p := _seat if _seat else town.places[place]
			if p.get("who", "") and Folk.people.has(p.who): Folk.people[p.who].hears(0.6, clip != "talk")
			if _until <= 0.0 and not (_line_t > 0.0): _set_out(r.door if late() and r.door >= 0 else -1)
	_v = lerpf(_v, go, 1.0 - exp(-6.0 * dt))
	if goes and _v > 0.05: _on(dt)
	if _led and not goes and _v < 0.2 and not row.get("beat", false) and town.places[place].kind not in ["bench", "cushions"]:
		clip = "talk" if _speaks_now() else "listen"
		want = lerp_angle(home_yaw, atan2(_led.at.x - at.x, _led.at.z - at.z), 0.65)
	if d < SAYS and _next_line <= 0.0 and line == "" and Ui.panel == "" and Main.it.clock > _hush: _speak_up()
	if goes and _led and not row.get("beat", false): clip = "walk_talk_r" if _speaks_now() else "walk_hear_r"
	_finish(dt, clip, want)

func _finish(dt: float, clip: String, want: float) -> void:
	yaw = wrapf(yaw + angle_difference(yaw, want) * (1.0 - exp(-5.0 * dt)), -PI, PI)
	if row.has("holds") and row.holds == "yoke" and not clip.begins_with("walk") and clip not in ["talk"]: clip = "walk_carry" if _v > 0.1 else "hold"
	elif _v > 0.1 and not clip.begins_with("walk"): clip = "walk"
	var was := _now
	_show(dt, {"far": d > FULL}, clip, clip.begins_with("sit"))
	if _held and was != _now: Carried.holds(_held, _now)

func _on(dt: float) -> void:
	var to := at + Vector3(sin(yaw), 0, cos(yaw)) * _v * dt
	var free := World.push(to, 0.28)      # a little off his way he may meet a post
	var on := _ground(free, at.y)
	if at.y - on.y > 0.8 or World.water(on.x, on.z) > on.y + 0.25:      # over the edge of a plank: back to the middle of his way
		_side = 0.0
		var to_it := (_path[_pi] - at) * Vector3(1, 0, 1)
		on = at + to_it.limit_length(_v * dt)
		on.y = move_toward(at.y, _path[_pi].y, 0.4 * dt)
	at = on

## Of two who walk together one speaks, then the other.
func _speaks_now() -> bool:
	var a := self if _led else _mate
	if Main.it.clock > a._turn:
		a._turn = Main.it.clock + 2.5 + randf() * 4.0
		a._mine = not a._mine
	return a._mine if a == self else not a._mine

var _steps: Array[Vector3] = []      ## where the other of the pair has just gone
var _barred := false                 ## something stood in his way, and he goes in those

## He who walks beside another: at his right hand, or before him when he stands.
func _beside(dt: float) -> void:
	var m := _mate
	var right := Vector3(-cos(m.yaw), 0, sin(m.yaw))
	var to := m.at + right * 0.95
	if absf(_ground(to, m.at.y).y - m.at.y) > 0.8 or World.water(to.x, to.z) > m.at.y: to = m.at - Vector3(sin(m.yaw), 0, cos(m.yaw)) * 0.9      # the plank is too narrow for two
	var want := m.yaw
	var clip := "walk_talk_l" if _speaks_now() else "walk_hear_l"
	if row.get("beat", false): clip = "walk"
	if not m.goes and m._in == 0.0:
		var p := town.places[m.place]
		to = m.home + (right * 0.9 if p.kind in ["bench", "cushions"] or row.get("beat", false) else (Vector3(sin(m.home_yaw), 0, cos(m.home_yaw)) * 0.25 + Vector3(-cos(m.home_yaw), 0, sin(m.home_yaw))) * 1.0)
		if p.kind == "bench" and m._seat: to = m.home + Vector3(-cos(m.home_yaw), 0, sin(m.home_yaw)) * 0.9 * (1.0 if _free_seat(m._seat, 1.0) else -1.0)
		want = m.home_yaw if p.kind in ["bench", "cushions"] or row.get("beat", false) else atan2(m.at.x - to.x, m.at.z - to.z)
		clip = "talk" if _speaks_now() else "listen"
		if p.kind in ["bench", "cushions"]: clip = "sit" if p.kind == "bench" else "sit_ground"
		if row.get("beat", false): clip = "idle_look"
	var left := Vector2(to.x - at.x, to.z - at.z)
	if dt > 50.0:
		at = _ground(to, m.at.y)
		yaw = want
		_steps.clear()
		return
	if m.goes and (_steps.is_empty() or _steps[-1].distance_to(m.at) > 0.5):
		_steps.append(m.at)
		if _steps.size() > 16: _steps.remove_at(0)
	_barred = m.goes and left.length() > (0.7 if _barred else 1.6)      # a bench or a tub stands in his way: he goes in the other's steps, which are free, until he is beside him again
	var go := 0.0
	if _barred:
		var k := 0
		for i in _steps.size(): if at.distance_squared_to(_steps[i]) < at.distance_squared_to(_steps[k]): k = i
		var s := _steps[mini(k + 1, _steps.size() - 1)]
		left = Vector2(s.x - at.x, s.z - at.z)
		want = atan2(left.x, left.y)
		go = 1.9
	elif m.goes or m._in != 0.0: go = clampf(m._v + (left.dot(Vector2(sin(m.yaw), cos(m.yaw)))) * 1.2, 0.0, 2.0)
	elif left.length() > 0.15: go = clampf(left.length() * 1.6, 0.3, 1.3)
	_v = lerpf(_v, go, 1.0 - exp(-6.0 * dt))
	if left.length() > 0.02:
		var step := left.normalized() * minf(left.length(), maxf(_v, 0.35) * dt)
		var n := Vector3(at.x + step.x, at.y, at.z + step.y)
		if m.goes and not _barred: n = World.push(n, 0.28)
		n = _ground(n, at.y)
		at = n if at.y - n.y < 0.8 else Vector3(at.x, at.y, at.z).move_toward(m.at, _v * dt)
	if absf(at.y - m.at.y) > 2.0 or left.length() > 6.0: at = m.at      # he was left behind
	if _v > 0.25 and not m.goes and left.length() > 0.5: want = atan2(left.x, left.y)
	if d < SAYS and _next_line <= 0.0 and line == "" and Ui.panel == "" and Main.it.clock > _hush: _speak_up()
	if _v <= 0.1 and clip.begins_with("walk"): clip = "idle"
	elif _v > 0.25 and not clip.begins_with("walk"): clip = "walk"
	_finish(dt, clip, want)

func _free_seat(p: Dictionary, k: float) -> bool:
	var to: Vector3 = p.at + Vector3(-cos(float(p.yaw)), 0, sin(float(p.yaw))) * 0.9 * k
	return town.places.any(func(q: Dictionary) -> bool: return q.kind == "bench" and (q.at as Vector3).distance_to(to) < 0.3)

func told() -> Dictionary:
	var o := super()
	o.name = "" if d > NEAR or line == "" and _in != 0.0 else row.name
	return o
