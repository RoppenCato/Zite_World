class_name Weather
## The weather: each zone has its own (data/moods.json, "weather": of twelve pieces of time, about an hour, how many each kind has), for 200 to 400 seconds at a time, coming and going over half a minute. It lays its hand on the hour's
## light before that goes out (tick, from Sky3). Every land has one kind that is only its own; where it has rained there stands a rainbow for a while.
## set_kind("rain") holds one; "" lets them come by themselves. Kinds: KINDS. What falls and floats is motes.gd, what stands in the sky heaven.gd, what it does to ground, water, grass and figures lies in their shaders (w_wet, w_own).
## Each kind has its sound (Snd.bed, BEDS), as loud as it is strong; the rainbow, the beams and the heat have none, for they are light.
## light: how much of the sun is left; grey: how far the sky goes over to grey; fog: times the air's; wind: times; clouds: so many more; then what falls, what it leaves (wet, lie: snow lying), and the kind's own name for what is its own.

const KINDS := {
	"clear":  {"light": 1.0, "fog": 1.0, "wind": 1.0},
	"clouds": {"light": 0.72, "grey": 0.25, "fog": 1.15, "wind": 1.15, "clouds": 0.4},
	"rain":   {"light": 0.34, "grey": 0.66, "fog": 2.0, "wind": 1.3, "clouds": 0.6, "rain": 0.7, "wet": 1.0},
	"storm":  {"light": 0.30, "grey": 0.72, "fog": 2.2, "wind": 2.0, "clouds": 0.8, "rain": 1.0, "wet": 1.0, "storm": 1.0},
	"snow":   {"light": 0.62, "grey": 0.40, "fog": 2.6, "wind": 1.0, "clouds": 0.4, "snow": 1.0, "lie": 0.8},
	"sand":   {"light": 0.78, "grey": 0.06, "fog": 6.0, "wind": 2.2, "sand": 1.0},
	"mist":   {"light": 0.75, "grey": 0.20, "fog": 2.4, "wind": 0.5, "clouds": 0.1, "mist": 1.0},
	"rainbow":    {"light": 1.0, "fog": 1.15, "wind": 0.9, "clouds": 0.3, "rain": 0.08, "wet": 0.8, "rainbow": 1.0},      # after rain and storm by itself (of)
	"petalwind":  {"light": 1.0, "fog": 1.1, "wind": 2.1, "clouds": 0.1, "petalwind": 1.0},      # Sunblossom
	"sporelight": {"light": 1.0, "fog": 1.2, "wind": 0.45, "sporelight": 1.0},                    # Moonwhisper
	"cloudsea":   {"light": 1.05, "fog": 1.0, "wind": 0.8, "clouds": -0.1, "cloudsea": 1.0},      # Dragonspine: clouds hang on the mountains' sides and lie in the valleys
	"crownlight": {"light": 0.92, "fog": 1.4, "wind": 0.8, "clouds": 0.3, "crownlight": 1.0},     # the Crownlands: beams of the sun go over the land
	"heat":       {"light": 1.08, "fog": 1.2, "wind": 0.4, "clouds": -0.4, "heat": 1.0},          # Golden Sands
	"witchlight": {"light": 0.8, "fog": 1.2, "wind": 0.3, "mist": 0.6, "witchlight": 1.0},       # Mistveil: the mist glows from within
	"diamonds":   {"light": 1.08, "fog": 1.0, "wind": 0.4, "clouds": -0.4, "diamonds": 1.0},      # Frostfang: ice dust in the sun, and a ring round him
	"starfall":   {"light": 1.0, "fog": 0.9, "wind": 0.5, "clouds": -0.3, "starfall": 1.0}}       # Evernight
const PLAIN := ["light", "grey", "fog", "wind", "clouds", "rain", "snow", "sand", "mist", "wet", "lie", "storm"]
## Its sound and how much of it (Melvin, SD).
const BEDS := {"rain": ["weather_rain", 1.0], "storm": ["weather_storm", 1.0], "snow": ["weather_snow", 1.0], "sand": ["weather_sand", 1.0], "mist": ["weather_mist", 1.0], "rainbow": ["weather_rain", 0.35], "petalwind": ["weather_petals", 1.0],
	"sporelight": ["weather_spores", 1.0], "starfall": ["weather_stars", 1.0], "diamonds": ["weather_diamond", 1.0], "witchlight": ["weather_mist", 0.8], "cloudsea": ["weather_mist", 0.5]}
const OWN := ["rainbow", "petalwind", "sporelight", "cloudsea", "crownlight", "heat", "witchlight", "diamonds", "starfall"]
## how slowly each comes, and goes, in seconds (after three times so many it is there); whoever is not named: 9
const SLOW := {"wet": [12.0, 45.0], "lie": [40.0, 60.0], "rainbow": [14.0, 14.0]}
## what the dust makes of the sky and the air: how far each goes over, and to what (light, not paint)
const DUST := [["top", 0.08, 0.80, 0.90, 0.95], ["mid", 0.34, 1.30, 1.04, 0.66], ["hor", 0.92, 1.72, 0.76, 0.34], ["far", 0.92, 1.55, 0.50, 0.38], ["fog", 0.88, 1.62, 0.72, 0.36], ["glow", 0.75, 1.80, 0.92, 0.40], ["cloud", 0.70, 1.60, 0.92, 0.60], ["under", 0.70, 1.30, 0.56, 0.46]]
const EACH := 300.0                 ## seconds a piece of time lasts, give or take 50 at either end
const DECK := 12                    ## so many pieces are dealt out at once: an hour
const BOW := 150.0                  ## seconds the rainbow stays after rain
## the first hour of a new game is laid by hand (it begins at nine on the first day, where piece 8 ends and 9 begins): a clear morning, the petal wind, a shower with its rainbow
const FIRST := {"sunblossom": {8: "clear", 9: "clear", 10: "petalwind", 11: "clear", 12: "rain", 13: "clear", 14: "clear", 15: "petalwind"}}
static var kind := ""
static var thunder := 0.0           ## for one frame: how loud a clap is to be heard now
static var flash := 0.0             ## the lightning's light, 0 to 1
static var flash_at := Vector3.ZERO
static var now := {}
static var strong := {}             ## how strong each kind is here, 0 to 1: its sound goes by it
static var _next := 9.0
static var _clap := []              ## [seconds until it is heard, how loud]
static var _beats := []             ## [seconds until it lights up again, how bright]
static var _decks := {}

static func set_kind(k: String, at_once := false) -> void:
	if k != "" and not KINDS.has(k):
		push_warning("no weather called '%s'; there are: %s" % [k, ", ".join(KINDS.keys())])
		return
	kind = k
	if at_once: now = {}

static func _end(n: int) -> float: return (n + 1) * EACH + hash(n * 7919) % 101 - 50.0

## Which piece of time it is, and for how many seconds it has been: by the day and the hour, so that a game opened again has the weather it had.
static func piece() -> Array:
	var t := (Sky3.day * 24.0 + fposmod(Sky3.hour - 6.0, 24.0)) * 100.0
	var n := floori(t / EACH)
	if t < _end(n - 1): n -= 1
	elif t >= _end(n): n += 1
	return [n, t - _end(n - 1)]

## What a zone was dealt for a piece of time: twelve at once, shuffled, so that an hour has some of everything and nothing but clear weather comes twice running.
static func card(zone: String, n: int) -> String:
	if FIRST.has(zone) and FIRST[zone].has(n): return FIRST[zone][n]
	var key := "%s%d" % [zone, floori(float(n) / DECK)]
	if not _decks.has(key):
		var l: Array[String] = []
		var t: Dictionary = Data.table("moods").zones.get(zone, {}).get("weather", {})
		for k: String in t: for i in int(t[k]): l.append(k)
		while l.size() < DECK: l.append("clear")
		var R := RandomNumberGenerator.new()
		R.seed = hash(key)
		for go in 60:
			for i in range(DECK - 1, 0, -1):
				var j := R.randi_range(0, i)
				var was := l[i]
				l[i] = l[j]
				l[j] = was
			if range(1, DECK).all(func(i: int) -> bool: return l[i] == "clear" or l[i] != l[i - 1]): break
		_decks[key] = l
	return _decks[key][posmod(n, DECK)]

## What a zone has just now: the same for whoever asks.
static func of(zone: String) -> String:
	if kind != "": return kind
	var p := piece()
	var n: int = p[0]
	var k := card(zone, n)
	return "rainbow" if p[1] < BOW and not k in ["rain", "storm"] and card(zone, n - 1) in ["rain", "storm"] else k

## calm: so far a scene holds it back (0 to 1): it goes on behind it, and is there again afterwards.
static func tick(dt: float, M: Dictionary, jump: bool, calm := 0.0) -> void:
	var to := {}
	var here := {}
	for q: String in PLAIN + OWN: to[q] = 0.0
	for z: String in Sky3.now.share:
		var w: float = Sky3.now.share[z]
		var its := of(z)
		here[its] = here.get(its, 0.0) + w
		var k: Dictionary = KINDS[its]
		for q: String in k: to[q] += float(k[q]) * w
	if now.is_empty() or jump:
		now = to.duplicate()
		for k: String in KINDS: strong[k] = here.get(k, 0.0)
	else:
		for q: String in to:
			var slow: Array = SLOW.get(q, [9.0, 9.0])
			now[q] = lerpf(now[q], to[q], 1.0 - exp(-dt / float(slow[0 if to[q] > now[q] else 1])))
		for k: String in KINDS: strong[k] = lerpf(strong.get(k, 0.0), here.get(k, 0.0), 1.0 - exp(-dt / 9.0))
	var kept := now
	if calm > 0.0:
		now = now.duplicate()
		for q: String in now: now[q] = lerpf(now[q], float(KINDS.clear.get(q, 0.0)), calm)
	if dt > 0.0:
		var loud := {}
		for k: String in BEDS: loud[BEDS[k][0]] = maxf(loud.get(BEDS[k][0], 0.0), strong.get(k, 0.0) * float(BEDS[k][1]) * (1.0 - calm))
		for n: String in loud: Snd.bed(n, loud[n] if loud[n] > 0.004 else 0.0)
	for q: String in to: if not q in ["light", "grey", "fog", "wind", "clouds"]: Sky3.now[q] = now[q]
	M.sun *= now.light
	var g: float = now.grey
	if g > 0.004:
		for q: String in ["top", "mid", "hor", "far", "fog", "glow", "cloud", "under", "up", "side"]:
			var c: Vector3 = M[q]
			var l := c.dot(Vector3(0.27, 0.62, 0.11))
			var grey := Vector3(l * 0.86, l * 0.98, l * 1.14) * (0.72 if q in ["top", "mid", "cloud", "glow"] else 0.92)
			M[q] = c.lerp(grey, g)
		M.glow_ *= 1.0 - g * 0.7
		M.rays *= 1.0 - g * 0.6
	var dust: float = now.sand      # a sandstorm takes the sky too
	if dust > 0.004:
		var l := maxf(0.02, (M.glow as Vector3).lerp(M.fog, 0.6).dot(Vector3(0.27, 0.62, 0.11)))      # as bright as the air was; apricot on the sun's side and low, coral across from it, and overhead the blue is left
		for q: Array in DUST: M[q[0]] = (M[q[0]] as Vector3).lerp(Vector3(q[2], q[3], q[4]) * l, dust * q[1])
		M.aurora *= 1.0 - 0.9 * dust
		M.galaxy *= 1.0 - 0.9 * dust
	var heavy: float = clampf(now.rain * 1.4, 0.0, 1.0) * (1.0 - now.storm) * (1.0 - now.rainbow)      # rain falls from grey clouds, not from white ones
	M.cloud *= 1.0 - 0.52 * now.storm - 0.40 * heavy
	M.under *= 1.0 - 0.35 * now.storm - 0.22 * heavy
	M.high = lerpf(M.high, 0.95, maxf(heavy, now.storm))
	M.fog_ = minf(M.fog_ * now.fog, maxf(M.fog_, 0.0065))
	M.wind *= now.wind
	M.clouds = minf(1.0, M.clouds + now.clouds)
	M.shadow = 0.5 * (1.0 - g)
	M.mist.x += now.mist * 1.2 + now.rain * 0.25
	_own(M)
	M.stars_seen = M.stars * (1.0 - minf(1.0, g * 1.3)) * (1.0 - 0.85 * dust)
	M.aurora *= 1.0 - minf(1.0, g)
	for q: String in ["rain", "snow", "sand", "mist"] + OWN: if now[q] > 0.01: M.air[q] = maxf(M.air.get(q, 0.0), 0.0) + now[q]
	_lightning(dt, M)
	now = kept

## A colour of the hour goes over to another, as bright as it was.
static func _tint(M: Dictionary, keys: Array, to: Vector3, much: float) -> void:
	if much < 0.004: return
	for k: String in keys: M[k] = (M[k] as Vector3).lerp(to * (M[k] as Vector3).dot(Vector3(0.27, 0.62, 0.11)), much)

## What each land's own weather does to the light and the air.
static func _own(M: Dictionary) -> void:
	_tint(M, ["fog", "far", "hor"], Vector3(1.30, 0.84, 1.02), 0.30 * now.petalwind)
	_tint(M, ["fog", "side"], Vector3(0.62, 1.10, 1.45), 0.30 * now.sporelight)
	_tint(M, ["fog", "far", "hor"], Vector3(1.32, 0.96, 0.62), 0.55 * now.heat)
	_tint(M, ["mid"], Vector3(1.05, 1.02, 0.82), 0.35 * now.heat)
	_tint(M, ["fog", "far"], Vector3(0.70, 1.15, 0.72), 0.35 * now.witchlight)
	_tint(M, ["fog", "far"], Vector3(1.22, 1.0, 0.66), 0.35 * now.crownlight)
	M.shadow = lerpf(M.shadow, 0.86, now.crownlight)
	for k: String in ["up", "side", "mid", "top"]: M[k] = (M[k] as Vector3) * (1.0 - 0.34 * now.crownlight)      # what is not in the beams stands back a little
	M.galaxy *= 1.0 + 0.5 * now.starfall
	M.clear = maxf(M.clear, 24.0 + 2.7 * M.mist.z - 17.0 / maxf(M.mist.x, 0.01))      # the thicker and deeper the mist, the further from the eye it begins: a foe at 25 m is always seen
	M.air.wisps = M.air.get("wisps", 0.0) + 0.6 * now.witchlight
	M.air.pollen = M.air.get("pollen", 0.0) + 0.6 * now.crownlight * (1.0 - M.stars)
	if now.cloudsea > 0.004:      # the valleys fill: its face lies some way under the land he stands on, however high that is, and never comes near him
		M.mist = (M.mist as Vector3).lerp(Vector3(2.6, -15.0, 5.0), now.cloudsea)
		M.clear = lerpf(M.clear, 45.0, now.cloudsea)

## Lightning far out, within the clouds: two or three beats, then its thunder when the sound has come. The clouds take it; the land has only a breath of it, never the whole picture.
static func _lightning(dt: float, M: Dictionary) -> void:
	thunder = 0.0
	flash = maxf(0.0, flash - dt * (2.0 + 3.0 * flash))
	Sky3.now.F = flash
	if now.storm < 0.35 or dt <= 0.0:
		_clap.clear()
		_beats.clear()
		return
	_next -= dt
	if _next <= 0.0:
		_next = randf_range(7.0, 20.0)
		var a := randf() * TAU
		var near := randf() < 0.2
		var far := randf_range(260.0, 400.0) if near else randf_range(500.0, 1400.0)
		flash_at = World.eye + Vector3(sin(a) * far, 160.0, cos(a) * far)
		_beats = [[0.0, randf_range(0.45, 0.7)], [randf_range(0.10, 0.18), 1.0]]
		if randf() < 0.6: _beats.append([randf_range(0.32, 0.55), randf_range(0.4, 0.8)])
		_clap.append([far / 340.0, 1.0 if near else clampf(1.05 - far / 1800.0, 0.35, 0.74)])      # over 0.75 it is the near one (snd.gd)
	for q: Array in _beats.duplicate():
		q[0] -= dt
		if q[0] <= 0.0:
			flash = maxf(flash, q[1])
			_beats.erase(q)
	for q: Array in _clap.duplicate():
		q[0] -= dt
		if q[0] <= 0.0:
			thunder = q[1]
			_clap.erase(q)
	if flash > 0.0:
		var k := flash * flash * 0.12
		M.up += Vector3(0.35, 0.42, 0.62) * k
		M.side += Vector3(0.25, 0.30, 0.45) * k
