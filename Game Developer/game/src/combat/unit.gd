class_name Unit
extends RefCounted
## Anything that has health: the hero, a mob, a boss, a called ghost, a practice dummy. The boards, the effects, the quests and the fight all speak of Units and never of what is behind one.
## Owner: Neil. The names below are a promise to the others; adding is free.

var id := ""                         ## "hero", or the id in data/mobs.json / data/bosses.json
var name := ""
var level := 1
var rank := ""                       ## "" ordinary, "elite", "rare", "boss"
var race := ""
var foe := true                      ## means the hero harm, or may be struck by him
var hp := 100.0
var hp_max := 100.0
var power := 0.0
var power_max := 0.0
var power_kind := ""                 ## "rage", "mana" or ""
var shield := 0.0                    ## harm it still takes in its place (Combat.lay with {"shield": n} raises it)
var armour := 0.0
var resist := {}                     ## school -> the share taken off (0.25); under nought: it takes more

var at := Vector3.ZERO               ## its feet
var yaw := 0.0                       ## it looks along (sin yaw, cos yaw)
var r := 0.5                         ## how thick; reach is measured from edge to edge
var tall := 1.8
var node: Node3D                     ## its figure in the world, or null

var dead := false
var in_fight := false
var target: Unit
var auras: Array[Dictionary] = []    ## {"id", "name", "icon", "left", "of" (seconds; of 0: stays), "stacks", "bad", "school", "text"}; what else one may hold: Combat.lay
var cast := {}                       ## {} or {"id", "name", "icon", "t" (gone by), "of", "channel": bool, "can_break": bool, "school"}

func has(aura: String) -> bool: return auras.any(func(a: Dictionary) -> bool: return a.id == aura)
func aura(aura_: String) -> Dictionary:
	for a in auras: if a.id == aura_: return a
	return {}
func chest() -> Vector3: return at + Vector3(0, tall * 0.62, 0)
func head() -> Vector3: return at + Vector3(0, tall, 0)
## Where a spell leaves it: "hand_r", "hand_l", "weapon" (its tip), "mouth", "chest". Whoever has a figure answers better than this.
func spot(_what: String) -> Vector3: return chest() + Vector3(sin(yaw), 0, cos(yaw)) * r
func far(o: Unit) -> float: return maxf(0.0, Vector2(at.x - o.at.x, at.z - o.at.z).length() - r - o.r)
func share() -> float: return clampf(hp / maxf(1.0, hp_max), 0.0, 1.0)

# ---- what its auras do to it, for whoever moves it and lets it strike
func is_(what: String) -> bool:                ## any aura with this mark: "stun", "root", "silence", "fear", "frog", "frozen", "bleed", "burn" ...
	for a in auras: if a.get(what): return true
	return false
func sum(what: String) -> float:               ## what its auras give of a number together, each times its stacks: "more", "less", "haste", "armour_down" ...
	var n := 0.0
	for a in auras: if a.has(what): n += float(a[what]) * int(a.get("stacks", 1))
	return n
func times(what: String) -> float:             ## what its auras make of something, all multiplied: "size", "falls" (how fast it falls), "seen" (from how far it is seen)
	var n := 1.0
	for a in auras: n *= float(a.get(what, 1.0))
	return n
func can_move() -> bool:                       ## its feet are its own (one who fears runs, but not where it likes)
	for a in auras: if a.get("root") or a.get("stun"): return false
	return not dead
func can_act() -> bool:                        ## it may strike and cast
	for a in auras: if a.get("stun") or a.get("fear") or a.get("frog"): return false
	return not dead
func can_cast() -> bool: return can_act() and not is_("silence")
func pace() -> float:                          ## its speed is multiplied by this: the worst slow counts, all hastes of the feet do ("run": 0.2)
	var worst := 0.0
	var quick := 0.0
	for a in auras:
		worst = maxf(worst, float(a.get("slow", 0.0)))
		quick += float(a.get("run", 0.0))
	return (1.0 - minf(0.9, worst)) * (1.0 + quick)
func boss() -> bool: return rank == "boss"
## It is carried over the ground to a place in so many seconds, thrown up at `up` metres a second on the way. Whoever moves it writes this one anew; Combat.shove calls it.
func shoved(_to: Vector3, _secs: float, _up := 0.0) -> void: pass
