class_name RpgPet
extends RefCounted
## One he has called: it goes beside him and strikes at whomever he strikes at. Its blows are his (powers.gd strike), by its share of his damage a second.

const EVERY := 1.1

var id := ""
var gone := false
var at := Vector3.ZERO
var yaw := 0.0
var fig: Fig
var K: RpgKit
var _left := 0.0
var _power := 0.0
var _t := 0.6
var _hit := -1.0
var _foe: Foe
var _man := false
var _v := 0.0
var _hue := Color.WHITE

func _init(k: RpgKit, id_: String, L: Dictionary, power: float, secs: float) -> void:
	K = k
	id = id_
	_power = power
	_left = secs
	_hue = Color(str(L.hue))
	_man = L.body == "man"
	var tint := Color(str(L.get("tint", "ffffff")))
	if _man:
		fig = Fig.person({"file": "people", "wear": ["head_m2", "mail", "mail_trim", "mail_under", "arms", "trousers", "boots", "helm"], "arms": {"R": "sword", "arm": "shield"}})
		for n: String in fig.parts: fig.tint(n, tint)
	else:
		fig = Fig.beast(L.body)
		fig.scale = Vector3.ONE * float(L.size)
		for n: String in fig.parts: fig.tint(n, tint)
	K.add_child(fig)
	var h := Hero.it
	at = World.push(h.at + Vector3(cos(h.yaw), 0, -sin(h.yaw)) * 1.4, 0.4)
	yaw = h.yaw

func leave() -> void:
	gone = true
	if is_instance_valid(fig):
		RpgShine.motes(at + Vector3(0, 0.6, 0), _hue, 16, 2.0, 1.0, 0.8)
		fig.queue_free()

func tick(dt: float) -> void:
	_left -= dt
	var h := Hero.it
	if _left <= 0.0 or h.down: return leave()
	if not (is_instance_valid(_foe) and _foe.alive and _foe.at.distance_to(h.at) < 16.0): _foe = _whom(h)
	var to := h.at - Vector3(sin(h.yaw), 0, cos(h.yaw)) * 1.0 + Vector3(cos(h.yaw), 0, -sin(h.yaw)) * 1.6
	var stop := 0.5
	if _foe:
		to = _foe.at
		stop = _foe.K.r + 0.75
	var way := (to - at) * Vector3(1, 0, 1)
	var far := way.length()
	if far > 28.0:      # left behind: it is there again
		at = h.at
		far = 0.0
	var want := clampf((far - stop) * 3.0, 0.0, 7.5) if far > stop + (0.0 if _foe else 0.6) else 0.0
	_v = lerpf(_v, want, 1.0 - exp(-8.0 * dt))
	if far > 0.05: yaw += angle_difference(yaw, atan2(way.x, way.z)) * (1.0 - exp(-9.0 * dt))
	if _v > 0.05: at = World.push(at + way.normalized() * _v * dt, 0.35)
	at.y = World.floor_at(at.x, at.z, at.y + 0.5)
	_t -= dt
	if _foe and far < stop + 0.5 and _t <= 0.0:
		_t = EVERY
		_hit = 0.22
		fig.play("attack1" if _man else ("attack" if fig.S.clips.has("attack") else "alert"), 1.4, 0.06)
	if _hit > 0.0:
		_hit -= dt
		if _hit <= 0.0 and _foe and is_instance_valid(_foe): K.powers.strike(_foe, _power * EVERY, {"hue": _hue, "from": at, "sly": false})
	if _t < EVERY - 0.55 or not _foe:
		var n := "idle" if _v < 0.3 else "walk" if _v < 2.0 and not _man else "run"
		fig.play(n, 1.0 if _v < 0.3 else clampf(_v / 5.0, 0.6, 1.4) if _man else _v / (float(Paws.of(fig).step.get(n, {"v": 5.0}).v) * Paws.of(fig).s))      # a beast's as fast as its feet go back
	fig.position = at
	fig.rotation.y = yaw
	fig.tick(dt)

func _whom(h: Hero) -> Foe:
	var best: Foe = null
	for f in Foes.list: if f.alive and not f.calm() and f.at.distance_to(h.at) < 14.0 and (best == null or f.at.distance_to(at) < best.at.distance_to(at)): best = f
	return best
