class_name RpgField
extends RefCounted
## Who stands in a field and who is back when. It knows places and times and nothing of figures, so a whole evening of it is tested in a second. src/rpg/herds.gd asks it once in a while whom to raise.
##
## A fallen beast is back after the zone's `back` seconds, but never within 30 m of the hero, nor where he can see it happen: until then it waits. A camp is back as one: the last to fall starts its clock (mine: a camp half back is no camp).

const NEAR := 30.0
const ROUND := "round"

var D := RpgRules.data()
var Z: Dictionary
var lay: Dictionary
var r: RpgRules.Luck
var sheet: RpgSheet
var places := []                   ## {camp, at: Vector2, kind, rank, up: bool, back: float} : one for each beast there can be; camp -1: the rare one
var _rare_kinds := []

func _init(zone: String, s: RpgSheet, seed_ := 1, free := Callable(), size := Vector2.ZERO) -> void:
	sheet = s
	Z = D.by.zones[zone]
	lay = RpgZones.lay(D, zone, seed_, free, size)
	r = RpgRules.Luck.new(RpgRules.seed_of([zone, seed_, "field"]))
	for i in lay.camps.size():
		var c: Dictionary = lay.camps[i]
		for at: Vector2 in c.spots: places.append({"camp": i, "at": at, "kind": c.kind, "rank": "boss" if c.boss else "common", "up": false, "back": float(sheet.d.again.get(c.kind, 0.0)) if c.boss else 0.0})
	if lay.round.size():
		for c: Dictionary in lay.camps: if not c.boss and not c.kind in _rare_kinds: _rare_kinds.append(c.kind)
		places.append({"camp": -1, "at": lay.round[0], "kind": r.pick(_rare_kinds), "rank": "rare", "up": false, "back": maxf(sheet.d.again.get("rare " + zone, 0.0), now() + r.between(60.0, 300.0))})

func now() -> float: return sheet.d.played
func last() -> bool: return Z.id == "last_stair"

## Those who come back now: {kind, rank, at, camp} with `up` set. eye: where the hero is. sees: func(at: Vector2) -> bool, whether he can see the place. first: the field is just laid, all stand at once.
func back(eye: Vector2, sees := Callable(), first := false) -> Array:
	var o := []
	var done := {}
	for q: Dictionary in places:
		if q.up or q.back > now() or done.has(q.camp): continue
		done[q.camp] = true
		var camp := places.filter(func(p: Dictionary) -> bool: return p.camp == q.camp)
		if camp.any(func(p: Dictionary) -> bool: return not p.up and p.back > now()): continue
		if not first and (eye.distance_to(q.at) < NEAR or sees.is_valid() and sees.call(q.at)): continue
		for p: Dictionary in camp:
			if p.up: continue
			p.up = true
			if p.camp >= 0 and p.rank != "boss": p.rank = "champion" if r.one() < D.beasts.ranks.champion.chance else "common"
			if p.camp < 0:
				p.kind = r.pick(_rare_kinds)
				p.at = lay.round[r.below(lay.round.size())]
			o.append(p)
	return o

## It has fallen. Bosses and the rare one are remembered on the sheet: they are not back sooner for his going away.
func fell(p: Dictionary) -> void:
	p.up = false
	if p.rank == "boss" or p.rank == "rare":
		var m: Array = D.beasts.ranks[p.rank].back_minutes
		p.back = now() + 60.0 * r.between(m[0], m[1])
		sheet.d.again[p.kind if p.rank == "boss" else "rare " + str(Z.id)] = p.back
	else:
		# the whole camp waits for its last one
		for q: Dictionary in places: if q.camp == p.camp and (not q.up or is_same(q, p)): q.back = now() + Z.back

## The beast at a place, in the field's own numbers.
func beast(p: Dictionary) -> Dictionary: return RpgRules.beast_stats(D, D.by.beasts[p.kind], "last" if p.rank == "boss" and last() else p.rank)
