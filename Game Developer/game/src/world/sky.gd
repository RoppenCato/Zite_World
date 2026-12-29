class_name Sky3
extends Node3D
## The sun, the moon and the light of every hour. The sun rises in the east (+x), goes over the south (+z) and sets in the west; the moon follows him through the night and waxes and wanes over eight days.
## at(t) gives the looks of an hour out of DAY; the mood of the place (World.mood: the kind of world and the zone he stands in) and the weather lay their hands on it, and the result goes to every shader at once.
## Sky3.now holds what everybody may read: the light (sun, d, night, dusk ...) and the weather (rain, snow, mist, wet, lie, wind ...).

const SHADE := 120.0             ## metres from the eye that there are shadows
const RISE := 5.6
const SET := 21.0
const BOUNCE := Vector3(0.80, 0.86, 0.46)
const GLOBALS := {"d": "uSunD", "sunCol": "uSunC", "sunP": "uSunP", "skyTop": "uTop", "skyHor": "uHor", "fogC": "uFogC", "glow": "uGlow", "belt": "uBelt", "bounce": "uBounce", "sun": "uSunI", "hs": "uHemS", "hg": "uHemG",
	"night": "uNight", "gk": "uGk", "fogD": "uFogD", "autumn": "uAutumn", "winter": "uWinter", "spring": "uSpring", "flash": "uFlash"}
## The looks of the day. s, si: the sun's (or the moon's) light and how strong; u, g, hi: the light from the sky and from the ground, and how strong; ry: shafts; bo: what sunlit ground throws back; top, hor: the sky; fog, f: the air and
## how thick it is; cl: the clouds; n: how much it is night; wh: the light on the water; gl, gk: the glow on the sun's side; be: the sky across from it. Change a row here and that hour is another in every game.
const KEYS := ["s", "si", "u", "g", "hi", "ry", "bo", "top", "hor", "fog", "f", "cl", "n", "wh", "gl", "gk", "be"]
const NIGHT := ["#a6c0ee", 1.45, "#6480b8", "#3a4a5c", 1.28, 0.10, 0.05, "#0a1836", "#2c4a72", "#223a5c", 0.0026, "#7188b4", 1.0, "#b8ccf4", "#2c4a72", 0.0, "#2c4a72"]
const NOON := ["#fff3d8", 2.45, "#a4c6ee", "#93a368", 1.72, 0.22, 0.42, "#3f8fc8", "#cfe6ea", "#c3dde3", 0.0015, "#ffffff", 0.0, "#fff2d6", "#fff4dc", 0.25, "#c6e0ea"]
const DAY := [[0.0, NIGHT], [3.9, NIGHT],
	[4.7, ["#a6c0ee", 0.95, "#7a92bc", "#4e5a62", 1.42, 0.1, 0.05, "#1b2f5c", "#6b7ca6", "#56688e", 0.0026, "#8f93b8", 0.74, "#b8ccf4", "#d8806c", 0.75, "#46568a"]],
	[5.4, ["#ffae7e", 1.7, "#93a8cc", "#70706a", 1.72, 0.5, 0.15, "#3a5c9c", "#ab9bb2", "#918eae", 0.0025, "#ee9f8c", 0.36, "#ff9a6a", "#ff8d58", 1.0, "#6f74ac"]],
	[6.1, ["#ffac70", 2.2, "#9db4e0", "#8d8468", 1.42, 0.85, 0.28, "#5688c2", "#f0c8b0", "#d8beb2", 0.0024, "#ffcaa4", 0.08, "#ffba80", "#ffa65c", 1.0, "#b3a4c4"]],
	[7.9, ["#ffd9a8", 2.38, "#a6c2e4", "#8a8f6c", 1.62, 0.44, 0.36, "#4c97cc", "#e4dfd2", "#d8d6cc", 0.0019, "#fff6ea", 0.0, "#ffe8c8", "#ffe2b4", 0.45, "#c2d6e4"]],
	[10.5, NOON], [15.0, NOON],
	[17.6, ["#ffe4b4", 2.5, "#a2c0ea", "#95a068", 1.66, 0.42, 0.40, "#3f8bc6", "#d6e4e2", "#cadbdb", 0.0017, "#fff7e8", 0.0, "#ffe9c0", "#ffe2ac", 0.38, "#bcd4e2"]],
	[18.5, ["#ffd498", 2.5, "#9db8e6", "#968f64", 1.62, 0.60, 0.38, "#4a8ac4", "#e2ddc8", "#d3d2c4", 0.0019, "#ffefd2", 0.0, "#ffdaa2", "#ffcc80", 0.70, "#b2c4d8"]],
	[19.4, ["#ffb868", 2.5, "#98abdc", "#97805f", 1.55, 0.80, 0.36, "#4f80ba", "#e6ccb0", "#d2bba8", 0.0021, "#ffdcb2", 0.03, "#ffc480", "#ffb256", 0.98, "#a5a9c8"]],
	[20.4, ["#ffa96c", 2.1, "#93a9cc", "#7c7a66", 1.78, 0.70, 0.26, "#3d64a8", "#c4a8ac", "#b09ba6", 0.0023, "#ffa27c", 0.12, "#ff9c5c", "#ff9148", 1.0, "#7f84b4"]],
	[21.1, ["#ffa070", 1.0, "#879ec4", "#66695f", 1.74, 0.5, 0.12, "#2c4886", "#8583a6", "#6d7499", 0.0024, "#dc7a80", 0.36, "#ff8a60", "#f98550", 1.0, "#525c98"]],
	[21.8, ["#a6c0ee", 0.95, "#768ebc", "#4a5860", 1.45, 0.1, 0.05, "#1b2f66", "#56659a", "#475884", 0.0025, "#7a7dac", 0.72, "#b8ccf4", "#b4746a", 0.6, "#38487e"]], [22.7, NIGHT], [24.0, NIGHT]]
const STARS := {"spring": 13.0, "summer": 18.6, "autumn": 0.8, "winter": 6.2}

static var it: Sky3
static var hour := 9.0
static var day := 1
static var season := "summer"    ## spring, summer, autumn, winter
static var pace := 24.0 / 1500.0 ## hours a second by day; by night twice that (World.build sets it from day_minutes)
static var now := {}
static var time := 0.0
static var _rows := []
static var _stars := 0.0         ## which part of the heavens stands in the south: goes with the season, but never while the stars are out
var sun: DirectionalLight3D
var dome: MeshInstance3D
var sky_mat: ShaderMaterial
var clouds: Clouds
var weather: Weather
var _grain := 1.0

static func ss(a: float, b: float, x: float) -> float:
	var t := clampf((x - a) / (b - a), 0.0, 1.0)
	return t * t * (3.0 - 2.0 * t)

static func fresh() -> void:
	time = 0.0
	now = {"rain": 0.0, "snow": 0.0, "mist": 0.0, "dust": 0.0, "wet": 0.0, "lie": 0.0, "wind": 1.0, "moon": 1.0, "dusk": 0.0, "bow": 0.0, "hid": 0.0, "cov": 0.0, "dim": 0.0, "autumn": 0.0, "winter": 0.0, "spring": 0.0, "mistY": 0.5, "F": 0.0, "night": 0.0}

func start() -> void:
	it = self
	fresh()
	now[season] = 1.0
	_rows = []
	for r: Array in DAY:
		var o := {"h": r[0]}
		for i in KEYS.size(): o[KEYS[i]] = Shade.lin(r[1][i]) if r[1][i] is String else float(r[1][i])
		_rows.append(o)
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = not Shade.low
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = SHADE
	sun.directional_shadow_split_1 = 0.09
	sun.directional_shadow_split_2 = 0.24
	sun.directional_shadow_split_3 = 0.5
	sun.directional_shadow_blend_splits = true
	sun.shadow_bias = 0.05
	sun.shadow_normal_bias = 1.2
	sun.shadow_blur = 1.0
	add_child(sun)
	dome = MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 2300.0
	s.height = 4600.0
	s.radial_segments = 48
	s.rings = 32
	dome.mesh = s
	sky_mat = Shade.file("res://shaders/sky.gdshader")
	sky_mat.set_shader_parameter("uStr", load("res://world/tex/high.webp"))
	sky_mat.set_shader_parameter("uGal", Vector3(-0.198, -0.122, -0.973).normalized())      # the pole of the Milky Way
	sky_mat.render_priority = -110   # before the clouds: the engine draws what writes no depth among the see-through things
	dome.material_override = sky_mat
	dome.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(dome)
	clouds = Clouds.new()
	add_child(clouds)
	clouds.start()
	weather = Weather.new()
	add_child(weather)
	weather.start()

# ---- where they stand

## Up a little north of east, highest (55 degrees) in the south a little after one, down north of west. The kind of world may let him go higher or lower ("sun_high").
static func sun_at(t: float) -> Vector3:
	var s := sin(PI * (t - RISE) / (SET - RISE))
	return Vector3(cos(PI * (t - RISE) / (SET - RISE)) * 0.95, s * 0.80 * float(World.row.get("sun_high", 1.0)), -0.30 + 0.85 * s).normalized()

## The moon's age goes on by the hour, so that she never leaps when the day is counted on; full at midnight after the first day.
static func phase(n: int, t := 0.0) -> float: return (n - 1 + fposmod(t - 6.1, 24.0) / 24.0 - 0.746) / 8.0 * TAU

## She keeps the hours of her shape: full she rises as the sun sets and is up all night; waning she comes later each night; new she goes with the sun and is not seen.
static func moon_at(t: float, n: int) -> Vector3:
	var ph := fposmod(phase(n, t), TAU)
	var top := 1.2 + 12.1 * ph / PI
	var up := 12.7 - 2.7 * cos(ph)
	var b := (fposmod(t - top + 12.0, 24.0) - 12.0) / up * PI
	var y := cos(b)
	return Vector3(-sin(b) * 0.92, y * 0.62, 0.20 + 0.45 * maxf(-0.4, y)).normalized()

## The light of the night itself when no moon is up: from high in the south, going slowly over.
static func star_at(t: float) -> Vector3:
	var b := PI * fposmod(t - 20.0, 24.0) / 10.0
	return Vector3(cos(b) * 0.60, 0.72, 0.42).normalized()

## What lights the land at that hour: the sun until he is down, then nothing for a little, then the moon, or the stars when she is not up.
static func at(t: float, n := day) -> Dictionary:
	var i := 0
	while i < _rows.size() - 2 and t >= _rows[i + 1].h: i += 1
	var a: Dictionary = _rows[i]
	var b: Dictionary = _rows[i + 1]
	var u: float = (t - a.h) / (b.h - a.h)
	var k := ss(0.0, 1.0, u) * 0.5 + 0.5 * minf(1.0, u)
	var o := {}
	for key: String in KEYS: o[key] = lerp(a[key], b[key], k)
	var s := sun_at(t)
	var m := moon_at(t, n)
	var by_day := s.y > -0.03
	var full := 0.5 + 0.5 * cos(phase(n, t))
	var her := m.y > 0.01
	var d := s if by_day else m if her else star_at(t)
	d.y = maxf(d.y, 0.085)
	o.d = d.normalized()
	var f: float
	if by_day: f = ss(-0.025, 0.07, s.y)
	else: f = ss(0.035, 0.12, -s.y) * (ss(0.01, 0.13, m.y) * (0.62 + 0.38 * full) if her else 0.62 * (1.0 - ss(-0.10, 0.01, m.y)))
	o.si *= f
	o.ry *= f if by_day else f * full * ss(0.056, 0.13, -s.y)
	return o

## The mood of the place laid over the hour (World.mood; WORLD.md, "light").
static func _mood(L: Dictionary) -> void:
	var M: Dictionary = World.mood
	L.s *= M.sun
	L.top *= M.top
	for k in ["hor", "be"]: L[k] *= M.hor
	L.fog *= M.fog
	L.gl *= M.glow
	L.u *= M.sky
	L.g *= M.ground
	L.f *= M.air
	L.ry *= M.shafts
	L.bo *= M.back

static func tick(dt: float, jump := false) -> void:
	time += dt
	var was := hour
	hour = fposmod(hour + dt * pace * (2.0 if hour > 21.8 or hour < 4.4 else 1.0), 24.0)
	if dt > 0.0 and was < 6.1 and hour >= 6.1: day += 1
	for q in ["autumn", "winter", "spring"]: now[q] = (1.0 if season == q else 0.0) if jump else move_toward(now[q], 1.0 if season == q else 0.0, dt / 8.0)
	var L := at(hour)
	_mood(L)
	var s := sun_at(hour)
	var m := moon_at(hour, day)
	now.sunP = s
	now.moonP = m
	now.moonF = phase(day, hour)
	now.moon = 0.5 + 0.5 * cos(now.moonF)
	now.dusk = ss(18.6, 20.0, hour) * (1.0 - ss(21.0, 22.2, hour)) + 0.6 * ss(4.6, 5.2, hour) * (1.0 - ss(5.6, 6.4, hour))
	Weather.tick(dt, L, jump)
	now.d = L.d
	now.sunCol = L.wh
	now.skyTop = L.top
	now.skyHor = L.hor
	now.cloud = L.cl
	now.night = L.n
	now.fogC = L.fog
	now.fogD = L.f
	now.glow = L.gl
	now.gk = L.gk
	now.belt = L.be
	now.rays = L.ry
	now.bounce = L.s * BOUNCE * (L.si * L.bo)
	now.sun = L.s * L.si
	now.hs = L.u * L.hi
	now.hg = L.g * L.hi
	var snowy: float = L.n * now.lie   # a night with snow on the ground is a light night: what little there is comes back up from it
	if snowy > 0.0:
		now.hs *= Vector3.ONE + Vector3(0.30, 0.33, 0.24) * snowy
		now.hg = now.hg.lerp(now.hs * 0.80, 0.65 * snowy)
	_darken(L)
	if L.n < 0.2 or jump: _stars = STARS.get(season, 18.6) / 24.0 * TAU
	now.star = hour / 24.0 * TAU + _stars
	it._shine(jump)

## The nights are dark, never black: what the moon and the sky lay on the land is made less here, and bluer, after the weather has had its say. The sky itself, the stars and the water keep more of theirs, so that the trees stand
## dark against them and he finds his way. What burns is untouched. Save.settings.nights, 0 to 1: half as light to twice.
const DARK := {"sky": 0.26, "moon": 0.32, "far": 0.72, "blue": Vector3(0.66, 0.90, 1.28)}
static func _darken(L: Dictionary) -> void:
	if L.n <= 0.0: return
	var n: float = L.n * (1.0 - 0.8 * now.F)      # lightning is as bright as ever
	var full: float = now.moon * ss(0.0, 0.25, now.moonP.y) * (1.0 - now.dim)      # a clear full moon is worth something
	var own := pow(4.0, clampf(float(Save.settings.get("nights", 0.5)), 0.0, 1.0) - 0.5) * float(World.mood.night)
	var blue := Vector3.ONE.lerp(DARK.blue, n * (1.0 - 0.7 * now.lie))
	own *= 1.0 - 0.2 * now.lie      # snow is lighter than grass as it is
	var above := blue * lerpf(1.0, DARK.sky * lerpf(0.86, 1.10, full) * own, n)
	now.hs *= above
	now.hg *= above
	now.sun *= blue * lerpf(1.0, DARK.moon * lerpf(0.82, 1.15, full) * own, n)
	for q in ["skyTop", "skyHor", "cloud", "fogC", "belt"]: now[q] = now[q] * lerpf(1.0, DARK.far * pow(own, 0.4), n)

## The shadows glide. The engine lays the squares of its shadow picture out from the middle of the world: when the light turns, all of them slide past what stands here, the further from that middle the faster, and every edge crawls.
## So with each turn the light is also rolled about its own way a hair, and the squares made a hair larger or smaller, just so much that the square he stands in stays the same one.
func _turn_sun(jump: bool) -> void:
	var z: Vector3 = now.d
	var b := sun.basis
	if jump or b.z.dot(z) < 0.9995:      # another light altogether, or slept
		sun.basis = Basis.looking_at(-z, Vector3.UP if absf(z.y) < 0.99 else Vector3.RIGHT)
		_grain = 1.0
	else:
		var x := (b.x - z * b.x.dot(z)).normalized()
		var y := z.cross(x)
		if World.walkers.size():
			var him := World.walkers[0]
			var was := Vector2(b.x.dot(him), b.y.dot(him))      # where he is on the shadow picture, before the turn and after
			var is_ := Vector2(x.dot(him), y.dot(him))
			if was.length() > 12.0 and is_.length() > 12.0:
				var most := 4.0 * b.z.angle_to(z)      # the light nearly along the way to him from the middle of the world: then the shadows are long and sweep, and nobody sees them crawl
				var a := clampf(was.angle_to(is_), -most, most)
				var x2 := x * cos(a) + y * sin(a)
				y = y * cos(a) - x * sin(a)
				x = x2
				_grain *= clampf(is_.length() / was.length(), 1.0 - most, 1.0 + most)
		sun.basis = Basis(x, y, z)
	if absf(_grain - 1.0) > (0.02 if World.moves else 0.22): _grain = 1.0      # they go back to their size while he walks, when nobody can see it; if he stands quite still, after a minute or more
	sun.directional_shadow_max_distance = SHADE * _grain
	sun.shadow_blur = 0.25 if now.F > 0.12 else 1.0      # lightning throws them sharp

func _shine(jump: bool) -> void:
	for k: String in GLOBALS: Shade.put(GLOBALS[k], now[k])
	Shade.put("uTime", time)
	Shade.put("uShade", now.wx.z)
	Shade.put("uWx", now.wx)
	Shade.put("uMist", now.mist_)
	Shade.put("uSea", now.sea)
	Shade.put("uWind", now.blow)
	Shade.put("uCs", now.drift)
	var S: Vector3 = now.sun / PI
	var U: Vector3 = now.hs / PI
	var G: Vector3 = (now.hg + now.bounce) / PI
	Shade.put("w_time", time)
	Shade.put("w_eye", World.eye)
	if World.walkers.size(): Shade.put("w_hero", World.walkers[0])
	Shade.put("w_sun_dir", now.d)
	Shade.put("w_sun", Vector4(S.x, S.y, S.z, now.night))
	Shade.put("w_up", U)
	Shade.put("w_side", U.lerp(G, 0.4))
	Shade.put("w_down", G)
	Shade.put("w_fog", Vector4(now.fogC.x, now.fogC.y, now.fogC.z, now.fogD * 0.7))
	Shade.put("w_fog_sun", Vector4(now.glow.x, now.glow.y, now.glow.z, now.gk))
	Shade.put("w_fog_far", now.belt)
	var most := maxf(0.001, maxf(S.x, maxf(S.y, S.z)))
	sun.light_color = Color(S.x / most, S.y / most, S.z / most).linear_to_srgb()
	sun.light_energy = most
	_turn_sun(jump)
	for p in [["uMoonP", "moonP"], ["uMoonF", "moonF"], ["uStar", "star"]]: sky_mat.set_shader_parameter(p[0], now[p[1]])
	Clouds.give("uGlint", now.glint)   # the sky, the sea, the lakes
	Clouds.give("uSeaK", now.seaK)
