extends Boss
## Gorrok Stonefist: throws rocks from his hoard, one after the other, to where one is going; his slam shakes the ground a second time further out. At half he is angry: three slams, faster and faster.

## Until somebody comes he sits on his throne; then he leaps down from it, fists first.
const THRONE := Vector3(-1427.5, 0.0, 138.05)      ## as world/places/gorroks_throne.json puts it, 1.3 times its size,
const SEAT := 0.95                                 ## and so its seat is so much higher than the one he was made for (2.90)
var _sat := false
var _leaps := -1.0
var _from := Vector3.ZERO

func waiting() -> void:
	if hover > 0.0 or _sat and d < 45.0 or not fig.has("sit") or Vector2(THRONE.x - lair.at.x, THRONE.z - lair.at.z).length() > 45.0: return
	_sat = true
	var p := THRONE + Vector3(sin(home_yaw), 0, cos(home_yaw)) * 0.4
	at = Vector3(p.x, World.height(p.x, p.z), p.z)
	hover = SEAT
	air = SEAT
	yaw = home_yaw
	face = yaw
	fig.keep("sit")

func _enters() -> void:
	var sits := hover > 0.0 and not began
	super._enters()
	if not sits: return
	_leaps = 0.0
	_from = at
	fig.keep("")
	fig.tell("king_slam", 1.15)

func tick(dt: float) -> void:
	super.tick(dt)
	if _leaps < 0.0 or dead: return
	_leaps += dt
	var u := clampf((_leaps - 0.4) / 0.75, 0.0, 1.0)
	var p := _from + Vector3(sin(home_yaw), 0, cos(home_yaw)) * 10.0 * u
	at = Vector3(p.x, World.height(p.x, p.z), p.z)
	hover = SEAT * (1.0 - u)
	air = hover + sin(u * PI) * 2.6
	if u < 1.0: return
	_leaps = -1.0
	hover = 0.0
	air = 0.0
	Fx.play("gorrok_king_slam", {"at": ahead(2.6), "r": 4.0, "school": K.school})
	Mobs.heard("gorrok_king_slam", at, 1.4)

func do_throw_rock(v: MobMove) -> void:
	v.sound("tell")
	var n := 3 if act == 0 else 4
	for i in n:
		v.after(i * 1.0, func() -> void:
			v.tell(0.5, v.own("attack"))
			var s := v.t
			v.after(s + 0.45, func() -> void:
				var p := MobMove.where_he_goes(1.2) if i % 2 == 0 else MobMove.ground(him().at)
				v.mark("circle", {"at": p, "r": 3.0, "t": 1.3})
				v.fx("_fly", {"from": spot("hand_r") + Vector3(0, 1, 0), "to": p, "t": 1.3, "arc": 5.0, "scale": 2.0})
				v.sound()
				v.after(s + 1.75, func() -> void:
					v.fx("", {"at": p, "r": 3.0})
					Mobs.heard("%s_throw_rock_land" % id, p, 1.2)
					v.hit_circle(p, 3.0))))
	v.after(n * 1.0 + 1.0, v.done)

func do_king_slam(v: MobMove) -> void:
	var secs := [1.5] if act == 0 else [1.3, 1.0, 0.8]
	var s := 0.0
	for i in secs.size():
		var w: float = secs[i]
		var first := s
		v.after(first, func() -> void:
			v.tell(w, v.own("attack2"))
			v.sound("tell")
			yaw = lerp_angle(yaw, yaw_to(him().at), 0.8)
			face = yaw
			var p := ahead(3.4)
			v.mark("circle", {"at": p, "r": 5.0, "t": w})
			v.after(first + w, func() -> void:
				v.fx("", {"at": p, "r": 5.0})
				v.sound("", 1.4)
				v.hit_circle(p, 5.0)
				v.mark("ring", {"at": p, "r0": 6.2, "r": 11.0, "t": 0.9})
				v.after(first + w + 0.9, func() -> void:
					v.fx("_out", {"at": p, "r0": 6.2, "r": 11.0})
					v.hit_ring(p, 6.2, 11.0, 1.8))))
		s += w + 0.45
	v.after(s + 0.7, v.done)

func on_act(_n: int) -> void: cd.king_slam = 0.0
