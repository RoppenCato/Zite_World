extends Bot
## Her soft bones (Percy, AD's drop 52): they follow a change of pace, stay within their small bounds, are still again within a second, and plate holds them firmer than cloth.
##
## Robin, 2026-12-30, of the woman's figure. How it looks in motion only a person can judge: running down a hill, and coming down from a leap.

## How far the furthest of them stands from its place now, in degrees.
func _off() -> float:
	var far := 0.0
	for l: Hang.Link in hero().hang.soft:
		far = maxf(far, rad_to_deg(l.rest.angle_to(hero().fig.sk.get_bone_pose_rotation(l.bone))))
	return far

func _most(seconds: float) -> float:
	var m := 0.0
	var t := 0.0
	while t < seconds:
		await step()
		t += 1.0 / 60.0
		m = maxf(m, _off())
	return m

func play() -> void:
	Save.began = true
	Mobs.clear()
	Camps.on = false
	var s := World.spot("start")
	var runs := {}
	for w: Array in [["magician", 20], ["warrior", 40]]:
		await tp(s.x, s.z)
		_be(w[0], w[1], true, "rare")
		Sheet.look = {"sex": "f"}
		hero().dress_sheet()
		await secs(1.0)
		want(hero().hang.soft.size() == 4, "%s: %d soft bones, not 4" % [w[0], hero().hang.soft.size()])
		var still := await _most(0.5)
		hold("forward")
		var run := await _most(1.6)
		act("jump")
		var leap := await _most(1.6)
		let("forward")
		await secs(1.2)
		var after := await _most(0.5)
		runs[w[0]] = run
		print("SOFT: %s, standing %.2f, running %.2f, a leap %.2f, after %.2f degrees" % [w[0], still, run, leap, after])
		want(run > 0.2, "%s: nothing moves as she runs (%.2f degrees)" % [w[0], run])
		want(maxf(run, leap) < 8.6, "%s: %.1f degrees, more than its bound" % [w[0], maxf(run, leap)])
		want(after < 1.2, "%s: still %.1f degrees a second after she stood" % [w[0], after])
	want(runs.warrior < runs.magician, "plate holds no firmer than cloth: %.2f and %.2f" % [runs.warrior, runs.magician])
	_be("warrior", 20, false, "rare")
	Sheet.look = {"sex": "m"}
	hero().dress_sheet()
	await secs(0.3)
	want(hero().hang.soft.is_empty(), "he has her soft bones")
