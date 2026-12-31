extends Bot
## The shield on his arm, measured: how deep any of it goes into his trunk, thighs or head in each deed, against standing and running, which Percy, AD has looked at (drop 47). ALL
##     FLAGS=--headless T=200 sh tools/play.sh shield C:/folder [lvl=40]        Owner: Neil.

const PARTS := {"trunk": ["Hips", "Neck", 0.14], "thigh L": ["LeftUpLeg", "LeftLeg", 0.08], "thigh R": ["RightUpLeg", "RightLeg", 0.08], "head": ["Head", "Head", 0.10]}
var pts: PackedVector3Array
var mid_ := Vector3.ZERO

func play() -> void:
	Save.began = true
	Mobs.peace = true
	var eye: float = main.view.yaw      # the way is free from there
	for lvl: int in ([int(Main.args.lvl)] if Main.args.has("lvl") else [1, 20, 40, 60]):
		var s := World.spot("start")
		_be("warrior", lvl, false, "rare")
		for id: String in Rules.abilities("warrior"): Sheet.known[id] = maxi(1, int(Sheet.known.get(id, 0)))      # those a talent gives as well
		Does.waits = {}
		await tp(s.x, s.z)
		await secs(1.0)
		var item: Node3D = hero().fig.held.get("arm")
		if not want(item != null, "level %d has a shield on his arm" % lvl): continue
		pts = PackedVector3Array()
		var ms: Array = item.find_children("*", "MeshInstance3D", true, false)
		if item is MeshInstance3D: ms.append(item)
		for q: MeshInstance3D in ms:
			for i in q.mesh.get_surface_count():
				for v: Vector3 in q.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]: pts.append(item.global_transform.affine_inverse() * q.global_transform * v)
		mid_ = Vector3.ZERO
		for v in pts: mid_ += v / pts.size()
		say("level %d: %s, %d points, %s" % [lvl, hero().fig.held_n.arm, pts.size(), mid_])
		await _tell("stands", 1.0)
		hold("forward")
		await _tell("runs", 1.0)
		let("forward")
		var d := dummy(2.4, lvl, {"hp_max": 400000.0})
		Combat.aim_at(d)
		await secs(0.5)
		await _tell("ready to fight", 0.6)
		Combat.attack(true)
		await _tell("strikes", 3.0)
		Combat.attack(false)
		await secs(1.0)
		for id: String in ["w_shield_slam", "w_crushing_blow", "w_war_cry"]:
			if not Sheet.known.has(id): continue
			Combat.hero.power = Combat.hero.power_max
			want(Combat.use(id), "%s goes" % id)
			await _tell(id, 1.2)
			await secs(1.6)
		d.gone()
		if Sheet.known.has("w_charge"):
			await tp(s.x, s.z)
			main.view.yaw = eye
			hero().yaw = eye
			await secs(0.5)
			d = dummy(16.0, lvl, {"hp_max": 400000.0})
			Combat.aim_at(d)
			await secs(0.5)
			want(Combat.use("w_charge"), "w_charge goes %s" % Combat.ready("w_charge").why)
			await _tell("w_charge", 1.4)
			d.gone()
		await secs(4.0)
		act("dodge")
		await _tell("dodge, back", 0.5)
		await secs(3.2)
		hold("forward")
		await secs(0.4)
		act("dodge")
		await _tell("dodge, on the run", 0.5)
		let("forward")
		if lvl >= 20:
			Mounts.owned["mount_moonstag"] = true
			await secs(6.0)
			Folk.mount("mount_moonstag")
			await secs(2.5)
			if hero().mount:
				await _tell("rides, stands", 0.6)
				hold("forward")
				await _tell("rides", 1.0)
				let("forward")
			Folk.mount("")
			await secs(1.0)

func _tell(what: String, s: float) -> void:
	var most := {}
	var when := {}
	var out := 9.0

	for i in roundi(s / F):
		await step()
		var f: Fig = hero().fig
		if not f.held.has("arm"):
			say("   %-18s no shield on his arm" % what)
			return
		var T: Transform3D = (f.held.arm as Node3D).global_transform
		var chest := f.bone("Spine2").origin
		var mid := T * mid_
		out = minf(out, (T.basis * Vector3(0, 0, -1)).normalized().dot(((mid - chest) * Vector3(1, 0, 1)).normalized()))
		for n: String in PARTS:
			var P: Array = PARTS[n]
			var a := f.bone(P[0]).origin
			var b := f.bone(P[1]).origin
			var k := f.global_transform.basis.get_scale().x
			for v in pts:
				var p := T * v
				var deep: float = float(P[2]) * k - p.distance_to(Geometry3D.get_closest_point_to_segment(p, a, b))
				if deep > float(most.get(n, 0.0)):
					most[n] = deep
					when[n] = i * F
	var l := []
	for n: String in most: l.append("%s %.0f cm at %.2f s" % [n, most[n] * 100.0, when[n]])
	var worst := 0.0
	for n: String in most: worst = maxf(worst, most[n] - (0.02 if n.begins_with("thigh") else 0.0))      # looked at from the front and from behind in his blows (Roland, GD): 8 cm at the thigh is still clear of it
	want(worst < (0.08 if what == "w_war_cry" else 0.07), "%s: the shield stays out of him" % what)      # thighs and trunk are only guessed, as round as posts: running, 4 to 6 cm, looks clear
	say("   %-18s %s; its face looks away from him by %.2f at least" % [what, ", ".join(l) if l else "clear", out])
