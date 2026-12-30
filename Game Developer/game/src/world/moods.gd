class_name Moods
## What light an hour has in a zone: data/moods.json, laid out once as whole rows, then mixed for the place the eye is at. sky.gd asks at(zones, hour) once a frame and gives the result to every shader.

const COLOURS := ["top", "mid", "hor", "far", "cloud", "under"]
const LIGHTS := ["sun", "up", "side", "down"]
const PAIRS := ["glow", "fog"]
const NUMBERS := ["stars", "aurora", "rays"]
const PLAIN := {"wind": 1.0, "clouds": 0.5, "high": 0.5, "moon": 1.0, "galaxy": 0.35, "sun_high": 58.0, "aurora_least": 0.0, "volume": 0.0025, "clear": 5.0}
static var _z := {}
static var _scenes := {}

static func lin(c: Variant) -> Vector3:
	var q := Color(str(c)).srgb_to_linear()
	return Vector3(q.r, q.g, q.b)

static func _row(d: Dictionary) -> Dictionary:
	var o := {}
	for k: String in COLOURS: if d.has(k): o[k] = lin(d[k])
	for k: String in LIGHTS: if d.has(k): o[k] = lin(d[k][0]) * float(d[k][1])
	for k: String in PAIRS: if d.has(k):
		o[k] = lin(d[k][0])
		o[k + "_"] = float(d[k][1])
	for k: String in NUMBERS: if d.has(k): o[k] = float(d[k])
	return o

static func _mix(a: Dictionary, b: Dictionary, t: float) -> Dictionary:
	var o := {}
	for k: String in a: o[k] = lerp(a[k], b[k], t)
	return o

static func _between(rows: Array, hour: float) -> Dictionary:
	for i in rows.size():
		if hour < rows[i][0]:
			var a: Array = rows[i - 1]
			return _mix(a[1], rows[i][1], (hour - a[0]) / (rows[i][0] - a[0]))
	return rows[-1][1].duplicate()

static func zones() -> Dictionary:
	if _z.size(): return _z
	var t := Data.table("moods")
	var base := []
	for k: String in t.hours: base.append([float(k), _row(t.hours[k])])
	base.append([24.0, base[0][1]])
	for id: String in t.zones:
		var d: Dictionary = t.zones[id]
		var rows := []
		for r: Array in base:
			var q: Dictionary = r[1].duplicate()
			var all: Dictionary = d.get("all", {})
			var night := smoothstep(0.5, 1.0, float(q.stars))      # a zone's day colours are for the day: by night they keep only their hue
			for k: String in all:
				if k in LIGHTS:
					var c := lin(all[k][0])
					var bright: float = maxf(q[k].x, maxf(q[k].y, q[k].z))
					var own := c * bright / maxf(0.001, maxf(c.x, maxf(c.y, c.z)))
					q[k] = (q[k] as Vector3).lerp(own, 0.8 if d.has("clock") else lerpf(0.8, 0.35, night)) * float(all[k][1])
				elif k in PAIRS:
					var c := lin(all[k][0])
					var had: Vector3 = q[k]
					if night > 0.0 and not d.has("clock"): c = c * (had.length() / maxf(0.001, c.length()))
					q[k] = had.lerp(c, lerpf(0.75, 0.3, night) if not d.has("clock") else 0.85)
					q[k + "_"] *= float(all[k][1])
				elif k in COLOURS:
					var c := lin(all[k])
					q[k] = (q[k] as Vector3).lerp(c, 0.85 if id == "evernight" else (0.65 if d.has("clock") else 0.8) * (1.0 - night))
				else: q[k] *= float(all[k])
			var own_row: Dictionary = d.get("rows", {})
			for k: String in own_row: if is_equal_approx(float(k), r[0]) or (float(k) == 0.0 and r[0] == 24.0): q.merge(_row(own_row[k]), true)
			q.aurora = maxf(q.aurora * float(d.get("aurora", 1.0)), float(d.get("aurora_least", 0.0)))
			rows.append([r[0], q])
		var o := {"rows": rows, "clock": d.get("clock", [[0, 0], [24, 24]]), "air": d.get("air", {}), "grade": d.get("grade", [1, 1, 1]), "mist": d.get("mist", [0, 0, 3]), "big": d.get("big", [])}
		for k: String in PLAIN: o[k] = float(d.get(k, PLAIN[k]))
		_z[id] = o
	return _z

static func hour_in(id: String, hour: float) -> float:
	var c: Array = zones()[id].clock
	for i in range(1, c.size()):
		if hour <= c[i][0]: return lerpf(c[i - 1][1], c[i][1], (hour - c[i - 1][0]) / (c[i][0] - c[i - 1][0]))
	return c[-1][1]

## share: {"sunblossom": 0.7, ...}. Everything of the hour, mixed; and for the sun's way: "hours" [[share, the hour it looks like there]]
static func at(share: Dictionary, hour: float) -> Dictionary:
	var o := {}
	var air := {}
	var seen := []
	var grade := Vector3.ZERO
	var mist := Vector3.ZERO
	var plain := {}
	for id: String in share:
		var k: float = share[id]
		var z: Dictionary = zones()[id]
		var t := hour_in(id, hour)
		var r := _between(z.rows, t)
		for q: String in r: o[q] = r[q] * k if not o.has(q) else o[q] + r[q] * k
		for q: String in PLAIN: plain[q] = plain.get(q, 0.0) + z[q] * k
		for q: String in z.air: air[q] = air.get(q, 0.0) + lerpf(z.air[q][0], z.air[q][1], r.stars) * k
		grade += Vector3(z.grade[0], z.grade[1], z.grade[2]) * k
		mist += Vector3(z.mist[0], z.mist[1], z.mist[2]) * k
		seen.append([k, t, z.big, z.sun_high])
	o.merge(plain)
	o.air = air
	o.grade = grade
	o.mist = mist
	o.seen = seen
	return o

## The hour's light goes over to a scene's own (moods.json, "scenes"), so far as `much` says.
static func over(M: Dictionary, scene: String, much: float) -> void:
	if not _scenes.has(scene): _scenes[scene] = _row(Data.table("moods").scenes[scene])
	var r: Dictionary = _scenes[scene]
	for k: String in r: M[k] = lerp(M[k], r[k], much)
	if r.has("stars"): for k: String in ["stars_seen", "galaxy"]: M[k] = lerpf(M[k], minf(M[k], r.stars), much)

## For the ground's shader: nine colours a zone.
static func palette() -> PackedVector3Array:
	var o := PackedVector3Array()
	var t := Data.table("moods")
	for id: String in Zones.zones().map(func(q: Dictionary) -> String: return q.id):
		var g: Array = t.zones[id].ground
		for i in 8: o.append(lin(g[i]))
		o.append(Vector3(float(g[8]), 0, 0))
	return o

## For grass and flowers: a zone's [tip of the blade, (root, how much of the tip, how high)] and its four flowers.
static func grass() -> Array:
	var tip := PackedVector3Array()
	var form := PackedVector4Array()
	var fl := PackedVector3Array()
	var t := Data.table("moods")
	for id: String in Zones.zones().map(func(q: Dictionary) -> String: return q.id):
		var g: Dictionary = t.zones[id].grass
		tip.append(lin(g.tip))
		form.append(Vector4(g.root, g.much, g.high, g.glow))
		for i in 4: fl.append(lin(t.zones[id].flowers[i]))
	return [tip, form, fl]

## For the water's shader: three a zone: shallow, deep, (how fast one stops seeing into it, glow, ice).
static func water() -> PackedVector3Array:
	var o := PackedVector3Array()
	var t := Data.table("moods")
	for id: String in Zones.zones().map(func(q: Dictionary) -> String: return q.id):
		var w: Array = t.zones[id].water
		o.append_array([lin(w[0]), lin(w[1]), Vector3(w[2], w[3], w[4])])
	return o
