class_name RpgNamed
extends RefCounted
## What the pieces that bear a name do (data/rpg/items.json, named: the words of their `power`). One place, asked at each turn of a fight. A piece whose power is not in WORKS shows no words of it on its card: a promise that is not kept is worse than none.

const WORKS := ["grubsnouts_tusk", "briar_crown", "foremans_gloves", "kings_puddle", "grave_lantern", "megs_button", "the_clapper", "second_opinion", "winters_hide", "cinder_heart", "her_reflection", "what_was_below"]
const RUN := 4.2                   ## metres a second that count as running
const HEAVY := 1.15                ## so large a beast is heavier than he

var K: RpgKit
var _n := {}                       ## piece -> blows counted
var _still := 0.0
var _ran := 0.0
var _row := 0.0                    ## seconds until the blows are no longer in a row
var _parried := 0
var _pools := []                   ## {at, left}
var _was := Vector3.ZERO

func _init(k: RpgKit) -> void: K = k

func wears(id: String) -> bool:
	for p: Dictionary in K.sheet.d.gear.values(): if p.get("named", "") == id: return true
	return false

func tick(dt: float) -> void:
	var h := Hero.it
	var v := Vector2(h.at.x - _was.x, h.at.z - _was.z).length() / maxf(dt, 0.001)
	_was = h.at
	_still = _still + dt if v < 0.2 else 0.0
	_ran = _ran + dt if v > RUN else maxf(0.0, _ran - dt * 4.0)      # the last step before the blow does not end the run
	_row -= dt
	if _row <= 0.0: _n.erase("what_was_below")
	for q: Dictionary in _pools:
		q.left -= dt
		for f in Foes.list: if f.alive and f.at.distance_to(q.at) < 3.0: f.slow(0.5, 0.4)
	_pools = _pools.filter(func(q: Dictionary) -> bool: return q.left > 0.0)
	var p: int = Fight.tally.get("parry", 0)
	if p > _parried and wears("her_reflection"):
		var near := Foes.list.filter(func(f: Foe) -> bool: return f.awake() and f.d < 4.5)
		near.sort_custom(func(a: Foe, b: Foe) -> bool: return a.d < b.d)
		if near.size():
			RpgShine.motes(near[0].at + Vector3(0, 1.0, 0), Color("dff2ff"), 18, 4.0)
			near[0].hurt(near[0].K.blow, h.at, 1.0, {"him": true, "how": "skill", "reckoned": true})
			K.powers.took(near[0], near[0].K.blow, true)
	_parried = p

## How much harder the blow that is reckoned now lands; what was gathered for it is spent.
func hits(f: Foe) -> float:
	var m := 1.0
	if wears("foremans_gloves") and (f.K.boss or f.K.size > HEAVY): K.powers.sure = true
	if wears("megs_button") and _still >= 2.0: m *= 2.0
	if wears("winters_hide") and _ran >= 2.0:
		m *= 1.6
		f.shove(f.at - Hero.it.at, 2.5)
		RpgShine.ring(f.at, 2.4, Color("cfe6ff"), 0.4)
	if wears("what_was_below"): m *= 1.0 + 0.03 * mini(30, _n.get("what_was_below", 0))
	_still = 0.0
	_ran = 0.0
	return m

## One of his blows went in.
func landed(f: Foe) -> void:
	_row = 4.0
	for id: String in ["grubsnouts_tusk", "the_clapper", "what_was_below"]:
		if not wears(id): continue
		_n[id] = _n.get(id, 0) + 1
		if id == "grubsnouts_tusk" and _n[id] % 5 == 0 and f.alive:
			f.stun(0.6 if f.K.boss else 1.3)
			f.shove(f.at - Hero.it.at, 1.0)
			RpgShine.motes(f.at + Vector3(0, 0.3, 0), Color("ffe0a0"), 12, 3.0)
		elif id == "the_clapper" and _n[id] % 10 == 0:
			Snd.at("church_bell", Hero.it.at, 0.7)
			RpgShine.ring(Hero.it.at, 6.0, Color("ffe8b0"), 0.7)
			for q in Foes.list: if q.alive and q.d < 6.0: q.stun(1.0)

## A beast's blow went through to him: how much, and whose.
func struck(f: Foe, n: float) -> void:
	if not wears("briar_crown") or f == null or not f.alive: return
	var back := maxf(1.0, n * 0.1)
	if back < f.hp: f.hp -= back      # a prick neither throws nor fells
	RpgShine.motes(f.at + Vector3(0, f.K.tall * 0.6, 0), Color("a8d070"), 6, 2.5)

func felled(f: Foe) -> void:
	if wears("kings_puddle"):
		_pools.append({"at": f.at, "left": 4.0})
		RpgShine.pool(f.at, 3.0, Color("8a7350"), 4.0, 0.8)
	if wears("grave_lantern") and K.sheet.r.one() < 0.1:
		var p := RpgPet.new(K, "lantern", {"body": "man", "hue": "#a8ffd0", "tint": "9fc8b8"}, 0.5, 8.0)
		K.powers.pets.append(p)
		RpgShine.pillar(p.at, Color("a8ffd0"), 0.7, 2.2, 0.9)
	if wears("cinder_heart"):
		K.sheet.buff("cinder_heart", {"haste": 0.25}, 1.0, 3.0)
		K.changed()

## Whether this skill costs nothing.
func spares() -> bool: return wears("second_opinion") and K.sheet.r.one() < 0.2
