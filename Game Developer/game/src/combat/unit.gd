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
var shield := 0.0                    ## harm it still takes in his place

var at := Vector3.ZERO               ## its feet
var yaw := 0.0                       ## it looks along (sin yaw, cos yaw)
var r := 0.5                         ## how thick; reach is measured from edge to edge
var tall := 1.8
var node: Node3D                     ## its figure in the world, or null

var dead := false
var in_fight := false
var target: Unit
var auras: Array[Dictionary] = []    ## {"id", "name", "icon", "left", "of" (seconds; of 0: stays), "stacks", "bad", "school", "text"}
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
