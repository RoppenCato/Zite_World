extends Boss
## Elderbark the Hollow: roots break up in rings, and between two rings nothing grows. His saplings give him life as long as they stand; the fire in his hollow sweeps before him.

const RINGS := [[[0.0, 4.5], [9.0, 14.0], [19.0, 25.0]], [[4.5, 9.0], [14.0, 19.0]]]
var _beat := 0.0

func do_root_rings(v: MobMove) -> void:
	v.tell(told_(1.7), "roots")
	v.light("_cast", {"t": 1.7})
	v.sound("tell")
	var waves := 2 if act == 0 else 3
	var from := 1 if d < 2.5 else 0
	var secs := told_(1.7)
	for w in waves: v.after(w * 1.9, func() -> void: _wave(v, RINGS[(w + from) % 2], secs))
	v.after((waves - 1) * 1.9 + secs + 0.3, v.done)

func _wave(v: MobMove, L: Array, secs: float) -> void:
	var s := v.t
	for q: Array in L:
		if q[0] <= 0.1: v.mark("circle", {"at": at, "r": q[1], "t": secs})
		else: v.mark("ring", {"at": at, "r0": q[0], "r": q[1], "t": secs})
	v.after(s + secs, func() -> void:
		Mobs.heard("%s_root_rings" % id, at, 1.3)
		for q: Array in L:
			v.fx("", {"at": at, "r0": q[0], "r": q[1]})
			v.hit_ring(at, q[0], q[1]))

func do_saplings(v: MobMove) -> void:
	v.tell(1.2, "saplings" if fig.has("saplings") else "cast")
	v.sound("tell")
	v.after(1.2, func() -> void:
		var a0 := rng.randf() * TAU
		for i in (2 if act == 0 else 3) - alive(helpers).size():
			var q := helper("sapling", on_floor(a0 + TAU * i / 3.0, float(lair.r) * 0.5), level, {"hp": 0.012})
			link(q, "saplings")
		v.after(1.6, v.done))

func while_fighting(dt: float) -> void:
	_beat -= dt
	if _beat > 0.0: return
	_beat = 1.0
	var n := alive(helpers).size()
	if n > 0 and share() < 1.0: Combat.heal(self, self, hp_max * 0.0036 * n, {"id": "elderbark_saplings", "school": "nature"})

func on_act(_n: int) -> void:
	special("blue_fire").lasts = 4.0
	special("blue_fire").arc = 300.0
