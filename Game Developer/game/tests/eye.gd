extends Bot
## how far off the eye can be at many places of each zone, looking eight ways, and what draws it nearer (n=60 places a zone)

func play() -> void:
	var V := main.view
	V.pitch = float(Main.args.get("pitch", 0.30))
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	for z: Dictionary in World.zones:
		var sum := 0.0
		var close := 0
		var why := {}
		var n := 0
		for i in int(Main.args.get("n", "60")):
			var x: float = z.x + dice.randf_range(-0.8, 0.8) * z.r
			var y: float = z.z + dice.randf_range(-0.8, 0.8) * z.r
			var h := World.height(x, y)
			if World.water(x, y) > h + 0.5 or World.normal(x, y).y < 0.8: continue
			var p := World.push(Vector3(x, h, y), 0.4)
			await tp(p.x, p.z)
			for k in 8:
				var way := k * TAU / 8.0
				V.yaw = way
				V._ring_at = Vector3.INF
				V.tick(0.0, hero())
				n += 1
				sum += V.got
				if V.got < 4.0:
					close += 1
					var from := Vector3(p.x, p.y + V.EYE, p.z)
					var out := Vector3(-sin(way) * cos(V.pitch), sin(V.pitch), -cos(way) * cos(V.pitch))
					var o := _who(from, out * 8.3)
					why[o] = int(why.get(o, 0)) + 1
		say("%s: %.1f m on the mean, nearer than 4 m in %.0f of a hundred: %s" % [z.name, sum / maxi(1, n), 100.0 * close / maxi(1, n), why])

## Which thing is met first within half a metre of that way, or the ground.
func _who(a: Vector3, d: Vector3) -> String:
	var best := 1.0
	var name_ := "ground"
	for L: Array in Solid.cells.values():
		for o: Solid.One in L:
			if not o.eye or absf(o.x - a.x) > 12.0 or absf(o.z - a.z) > 12.0: continue
			var t := Solid._hit(o, a, d)
			if t < best:
				best = t
				name_ = "%s%s %.1f wide" % [o.name if o.name else "stone" if o.dome else "tree", "" if not o.box else " (box)", o.r]
	return name_
