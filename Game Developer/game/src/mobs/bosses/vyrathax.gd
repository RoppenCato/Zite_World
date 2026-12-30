extends Boss
## Vyrathax the Stormwing: rises and comes down along lines through his nest, three times, from another side each time; lightning in circles where one stands; at half the storm itself follows one.

var _bolt := 0.0

func do_dive(v: MobMove) -> void:
	sealed(true)
	v.sound("tell")
	fig.keep("dive" if fig.has("dive") else "fly")
	v.each = func(dt: float) -> void: aloft(dt, 11.0)
	var n := 3 if act == 0 else 4
	var a := rng.randf() * TAU
	for i in n: swoops(v, 0.9 + i * 2.1, MobMove.ground(him().at), a, 5.0, 1.5, 0.6)
	v.after(0.9 + n * 2.1 + 0.4, func() -> void:
		at = MobMove.ground(middle())
		air = 9.0
		sealed(false)
		v.each = func(dt: float) -> void: air = maxf(0.0, air - dt * 14.0)
		v.after(0.9 + n * 2.1 + 1.2, v.done))

## In place of the common one: through where he stands as it is told, and each time from another side.
func swoops(v: MobMove, s: float, _c: Vector3, yaw_: float, wide: float, before: float, high: float, secs := 0.7, much := -1.0, then := Callable()) -> void:
	v.after(s, func() -> void: super_swoops(v, v.t, MobMove.ground(him().at), yaw_ + s * 1.15, wide, before, high, secs, much, then))
func super_swoops(v: MobMove, s: float, c: Vector3, yaw_: float, wide: float, before: float, high: float, secs: float, much: float, then: Callable) -> void:
	super.swoops(v, s, c, yaw_, wide, before, high, secs, much, then)

func do_lightning_rings(v: MobMove) -> void:
	v.tell(1.2, v.own("cast"))
	v.light("_cast", {"t": 1.2})
	v.sound("tell")
	v.after(rain(v, 5 if act == 0 else 8, 3.2, told_(1.4), 0.55, 6.0, -1.0, {"falls": false}) + 0.2, v.done)

func while_fighting(dt: float) -> void:
	if act < 1: return
	_bolt -= dt
	if _bolt > 0.0: return
	_bolt = 7.0
	var h := MobMove.red("circle", {"at": him().at, "r": 2.8, "t": 2.9, "school": "thunder"})
	var p := [him().at]
	Lies.put({"at": him().at, "r": 2.8, "for": 2.9, "src": self, "id": "storm", "fx": "", "every": 99.0, "test": func(_q: Lies.One) -> bool: return false,
		"each": func(q: Lies.One, dt_: float) -> void:
			if q.left > 1.1:
				p[0] = MobMove.ground((p[0] as Vector3).lerp(him().at, minf(1.0, dt_ * 5.0)))
				MobMove.shift(h, p[0]),
		"ends": func(q: Lies.One) -> void:
			if q.left > 0.05 or dead:
				h.stop()
				return
			Fx.play("%s_storm" % id, {"at": p[0], "r": 2.8, "school": "thunder"})
			Mobs.heard("%s_storm" % id, p[0])
			if MobMove.in_circle(him(), p[0], 2.8): hurt_him(2.0, "storm", "thunder")})
