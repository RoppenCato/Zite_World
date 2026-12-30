class_name Weather
## The weather: each zone has its own (data/moods.json, "weather": how often each kind comes), for some minutes at a time, coming and going slowly. It lays its hand on the hour's light before that goes out (tick, from Sky3).
## set_kind("rain") holds one; "" lets them come by themselves. Kinds: KINDS.
## light: how much of the sun is left; grey: how far the sky goes over to grey; fog: times the air's; wind: times; and what falls.

const KINDS := {
	"clear":  {"light": 1.0, "grey": 0.0, "fog": 1.0, "wind": 1.0, "clouds": 0.0},
	"clouds": {"light": 0.72, "grey": 0.25, "fog": 1.15, "wind": 1.15, "clouds": 0.4},
	"rain":   {"light": 0.42, "grey": 0.55, "fog": 2.0, "wind": 1.3, "clouds": 0.6, "rain": 0.7, "wet": 1.0},
	"storm":  {"light": 0.30, "grey": 0.72, "fog": 2.2, "wind": 2.0, "clouds": 0.8, "rain": 1.0, "wet": 1.0, "storm": 1.0},
	"snow":   {"light": 0.62, "grey": 0.40, "fog": 2.6, "wind": 1.0, "clouds": 0.4, "snow": 1.0, "lie": 0.8},
	"sand":   {"light": 0.78, "grey": 0.06, "fog": 6.0, "wind": 2.2, "clouds": 0.0, "sand": 1.0},
	"mist":   {"light": 0.75, "grey": 0.20, "fog": 2.4, "wind": 0.5, "clouds": 0.1, "mist": 1.0}}
## what the dust makes of the sky and the air: how far each goes over, and to what (light, not paint)
const DUST := [["top", 0.08, 0.80, 0.90, 0.95], ["mid", 0.34, 1.30, 1.04, 0.66], ["hor", 0.92, 1.72, 0.76, 0.34], ["far", 0.92, 1.55, 0.50, 0.38], ["fog", 0.88, 1.62, 0.72, 0.36], ["glow", 0.75, 1.80, 0.92, 0.40], ["cloud", 0.70, 1.60, 0.92, 0.60], ["under", 0.70, 1.30, 0.56, 0.46]]
const EACH := 330.0                 ## seconds one kind stays, before the next is drawn by lot
static var kind := ""
static var thunder := 0.0           ## for one frame: how loud a clap is to be heard now
static var flash := 0.0             ## the lightning's light, 0 to 1
static var flash_at := Vector3.ZERO
static var now := {}
static var _next := 9.0
static var _clap := []              ## [seconds until it is heard, how loud]
static var _beat := 0.0

static func set_kind(k: String, at_once := false) -> void:
	if k != "" and not KINDS.has(k):
		push_warning("no weather called '%s'; there are: %s" % [k, ", ".join(KINDS.keys())])
		return
	kind = k
	if at_once: now = {}

## What a zone has just now: by lot from the time, so that it is the same for whoever asks.
static func of(zone: String) -> String:
	if kind != "": return kind
	var t: Dictionary = Data.table("moods").zones.get(zone, {}).get("weather", {})
	if t.is_empty(): return "clear"
	var x := float(hash("%s%d" % [zone, int(Sky3.time / EACH) + Sky3.day * 7]) % 1000) / 1000.0
	for k: String in t:
		x -= float(t[k])
		if x < 0.0: return k
	return "clear"

static func tick(dt: float, M: Dictionary, jump: bool) -> void:
	var to := {"light": 0.0, "grey": 0.0, "fog": 0.0, "wind": 0.0, "clouds": 0.0, "rain": 0.0, "snow": 0.0, "sand": 0.0, "mist": 0.0, "wet": 0.0, "lie": 0.0, "storm": 0.0}
	for z: String in Sky3.now.share:
		var k: Dictionary = KINDS[of(z)]
		for q: String in to: to[q] += float(k.get(q, 0.0)) * Sky3.now.share[z]
	if now.is_empty() or jump: now = to.duplicate()
	else: for q: String in to: now[q] = lerpf(now[q], to[q], 1.0 - exp(-dt / (40.0 if q in ["wet", "lie"] and to[q] < now[q] else 9.0)))
	for q: String in ["rain", "snow", "sand", "mist", "wet", "lie", "storm"]: Sky3.now[q] = now[q]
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
	M.cloud *= 1.0 - 0.52 * now.storm - 0.22 * now.rain * (1.0 - now.storm)
	M.under *= 1.0 - 0.35 * now.storm
	M.fog_ = minf(M.fog_ * now.fog, maxf(M.fog_, 0.0065))
	M.wind *= now.wind
	M.clouds = minf(1.0, M.clouds + now.clouds)
	M.shadow = 0.5 * (1.0 - g)
	M.mist.x += now.mist * 1.2 + now.rain * 0.25
	M.stars_seen = M.stars * (1.0 - minf(1.0, g * 1.3)) * (1.0 - 0.85 * dust)
	M.aurora *= 1.0 - minf(1.0, g)
	for q: Array in [["rain", "rain"], ["snow", "snow"], ["sand", "sand"], ["mist", "mist"]]: if now[q[0]] > 0.01: M.air[q[1]] = maxf(M.air.get(q[1], 0.0), 0.0) + now[q[0]]
	_lightning(dt, M)

## Lightning far out: a flash or two, then its thunder when the sound has come. It lights the clouds and the land for a blink, gently.
static func _lightning(dt: float, M: Dictionary) -> void:
	thunder = 0.0
	flash = maxf(0.0, flash - dt * 3.2)
	if now.storm < 0.35 or dt <= 0.0:
		_clap.clear()
		return
	_next -= dt
	if _next <= 0.0:
		_next = randf_range(7.0, 22.0)
		var a := randf() * TAU
		var far := randf_range(500.0, 1400.0)
		flash_at = World.eye + Vector3(sin(a) * far, 160.0, cos(a) * far)
		flash = randf_range(0.6, 1.0)
		_clap.append([far / 340.0, clampf(1.3 - far / 1400.0, 0.25, 1.0)])
	for q: Array in _clap.duplicate():
		q[0] -= dt
		if q[0] <= 0.0:
			thunder = q[1]
			_clap.erase(q)
	if flash > 0.0:
		var k := flash * flash * 0.35
		M.up += Vector3(0.35, 0.42, 0.62) * k
		M.side += Vector3(0.25, 0.30, 0.45) * k
		M.cloud += Vector3(0.6, 0.7, 0.95) * k
		M.under += Vector3(0.4, 0.5, 0.8) * k
	Sky3.now.F = flash
