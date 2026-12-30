extends Bot
## ALL his arms at a run: neither hangs back, nor are both hands behind him at once, whatever he carries; and in a blow the hand with nothing in it is not dead at his side
##
## Robin, 2026-12-29, of Skargard's hero on the same bones: "His arms are moving a little behind his body when running, it looks a bit weird"; 2026-12-30, of the mended one: "looks nice now".
## Pictures from the side: sh tools/play.sh arms C:/folder

const STEPS := 40

## A hand against his own trunk: x out to its side, y over the hips, z before him (metres), and w how far forward the upper arm leans (degrees).
func _hand(left: bool) -> Vector4:
	var B: Body = hero().body
	var up := Body.L_ARM if left else Body.R_ARM
	var chest := (B.G[Body.SPINE1] * B.back[Body.SPINE1]).normalized()
	var n := (B.P[Body.NECK] - B.P[Body.HIPS]).normalized()
	var f := chest * Vector3(0, 0, 1)
	f = (f - n * f.dot(n)).normalized()
	var l := n.cross(f).normalized()
	var h := B.P[up + 2] + B.G[up + 2] * Vector3(0, 0.07, 0) - B.P[Body.HIPS]
	var u := B.P[up + 1] - B.P[up]
	return Vector4(h.dot(l) * (1.0 if left else -1.0), h.dot(n), h.dot(f), rad_to_deg(atan2(u.dot(f), -u.dot(n))))

func _gait(name_: String) -> void:
	await secs(1.2)
	var lean := Vector2.ZERO
	var both := 0
	for i in STEPS:
		await step()
		var a := _hand(true)
		var b := _hand(false)
		lean += Vector2(a.w, b.w) / STEPS
		if a.z < 0.0 and b.z < 0.0: both += 1
	want(lean.x > -22.0 and lean.y > -22.0, "%s: his upper arms lean %.0f and %.0f degrees in the middle of their swing" % [name_, lean.x, lean.y])
	want(both == 0, "%s: both hands behind him in %d of %d looks" % [name_, both, STEPS])
	await pic(name_)

func play() -> void:
	Save.began = true
	Ui.it.hud.unseen = true
	Mobs.clear()
	Camps.on = false
	var s := World.spot("start")
	for w: Array in [["warrior", true, "greatsword"], ["warrior", false, "sword"], ["magician", true, "staff"], ["magician", false, "wand"], ["warrior", false, "nothing"]]:
		await tp(s.x, s.z)
		_be(w[0], 20, w[1], "rare")
		if w[2] == "nothing": hero().wield({}, {})
		Combat.aim_at(null)
		side = [1.45, 0.05, 3.4, 0.0]
		hold("forward")
		await _gait("run " + w[2])
		let("forward")
		await secs(0.4)
