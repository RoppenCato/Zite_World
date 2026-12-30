extends Boss
## Old Bristleback: long runs from one side of his den to the other. Whoever stands before one of the great stones and steps aside has him dazed: that is when he is felled. At half he runs twice and calls his young.

const STONE := [["ball", [0, 1.1, 0], [3.0, 2.6, 2.6], "8a8f8a", "body"], ["ball", [0.8, 0.5, 0.6], [1.6, 1.3, 1.5], "767c78", "body"], ["ball", [-0.7, 2.0, -0.1], [1.4, 0.9, 1.3], "5f8a3c", "body"]]
var stones: Array = []

func arena() -> void:
	stones = []
	for i in 5: _stone(i)

func _stone(i: int) -> void:
	var n := prop("ruins/sunblossom/ram_stone", STONE, on_floor(lair.yaw + 0.6 + TAU * i / 5.0, float(lair.r) * 0.72), TAU * i / 5.0)
	n.set_meta("i", i)
	wall(n, 1.7, 2.6)
	stones.append(n)

func ran_into(p: Vector3) -> void:
	for n: Node3D in stones.duplicate():
		if Vector2(n.position.x - p.x, n.position.z - p.z).length() > 4.5: continue
		Fx.play("%s_stone" % id, {"at": n.position + Vector3(0, 1.2, 0), "r": 2.4, "school": "physical"})
		Mobs.heard("%s_stone" % id, n.position, 1.4)
		stones.erase(n)
		breaks_thing(n)
		dazes(5.0, 0.5)
		return
	dazes(2.0)

func on_act(_n: int) -> void:
	special("long_rush").passes = 2
	var there := stones.map(func(n: Node3D) -> int: return n.get_meta("i"))
	for i in 5: if not i in there: _stone(i)      # he tears the ground open: there are stones again
	for i in 2: helper("wild_boar", on_floor(lair.yaw + 2.2 + i * 1.8, float(lair.r) * 0.8), level - 1, {"name": "Bristleback's Young", "hp": 0.03, "dmg": 0.4, "scale": 0.8})
