extends Boss
## Morvane the Hollow Archmage: fire, frost and thunder in turn, and each has its answer: from fire one runs, to frost one goes near him, from thunder one gets far away. His six hands turn their light round him. At half two of them come together.

const TURNS := ["fire_turn", "frost_turn", "thunder_turn"]
var turn_ := 0

func may(m: String) -> bool: return not m in TURNS or m == TURNS[turn_ % 3]
func _next_move(h: Unit) -> bool:
	for k: String in TURNS: if k == TURNS[turn_ % 3]: cd[k] = minf(cd[k], 3.0)      # they come in their order
	var had := super._next_move(h)
	if had and last in TURNS: turn_ += 1
	return had

func do_fire_turn(v: MobMove) -> void:
	_calls(v, "fire", 1.4)
	var e := rain(v, 7 if act == 0 else 9, 3.0, 1.4, 0.42, 4.5, -1.0, {"lie": {"for": 6.0, "much": 0.5, "every": 0.7, "school": "fire"}})
	v.after(e + 0.3, v.done)

func do_frost_turn(v: MobMove) -> void:
	_calls(v, "frost", 3.0)
	var secs := 3.0
	v.mark("ring", {"at": at, "r0": 5.5, "r": 30.0, "t": secs})
	v.after(secs, func() -> void:
		v.sound("", 1.3)
		v.fx("", {"at": at, "r0": 5.5, "r": 30.0})
		v.hit_ring(at, 5.5, 30.0)
		if act == 0: v.after(secs + 0.5, v.done)
		else:      # and then the thunder is under his own feet
			v.mark("circle", {"at": at, "r": 8.0, "t": 1.7, "school": "thunder"})
			v.after(secs + 1.7, func() -> void:
				v.fx("_after", {"at": at, "r": 8.0, "school": "thunder"})
				v.hit_circle(at, 8.0)
				v.after(secs + 2.2, v.done)))

func do_thunder_turn(v: MobMove) -> void:
	_calls(v, "thunder", 2.6)
	var secs := 2.6
	v.mark("circle", {"at": at, "r": 13.0, "t": secs})
	v.after(secs, func() -> void:
		v.sound("", 1.4)
		v.fx("", {"at": at, "r": 13.0})
		v.hit_circle(at, 13.0))
	if act > 0: v.after(0.6, func() -> void: rain(v, 4, 2.6, 1.5, 0.5, 4.0, 2.0, {"falls": false}))
	v.after(secs + (0.5 if act == 0 else 1.4), v.done)

func _calls(v: MobMove, what: String, secs: float) -> void:
	if fig.has(what + "_turn"): v.tell(secs, what + "_turn")
	else: fig.holds("cast")
	v.light("_cast", {"t": 2.0, "school": what})
	v.sound("tell")

func do_six_hands(v: MobMove) -> void:
	fig.keep("six_hands" if fig.has("six_hands") else "cast")
	v.sound("tell")
	spokes(v, 6, 5.0, (0.42 if rng.randf() < 0.5 else -0.42) * (1.0 if act == 0 else 1.25), 1.6, 0.0, -1.0, 1.9)
	v.after(7.2, v.done)
