class_name Sky3
extends Node3D
## The hour, the sun, the moon and the light of it all. 40 minutes a day. The sun rises in the east (+x), goes over the south (+z) and sets in the west; the moon goes the same way by night. What the hour looks like in a zone: Moods and
## data/moods.json; the weather lays its hand on it (Weather); the result goes to every shader at once (shaders/light.gdshaderinc). The dome, stars, aurora: heaven.gd.
## Sky3.now holds what everybody may read: night, dusk, d (the way to the light), sun (its light), rain, snow, sand, mist, wind, wet, lie (snow on the ground), storm, share (how much of each zone it is here).

const RISE := 5.8
const SET := 20.8
const REACH := [70.0, 130.0, 190.0]      ## so far real shadows are drawn; past it the map of shade stands for them (crown.gd)
const DAWN := Vector3(0.9305, 0.21, -0.30)      ## the way to the sun of the scene on the Dawn Stair
const TURNS := 0.38                           ## so far on the way to that morning the sun changes its place, unseen
static var _gold := 0.0                       ## `gold=0.7` on the line tries it without the scene; hush=1 the dark before it
static var _hush := 0.0
static var it: Sky3
static var hour := 9.0
static var day := 1
static var time := 0.0              ## seconds the world has gone on; wind, water and effects go by it
static var pace := 24.0 / 2400.0    ## hours a second
static var season := "summer"
static var now := {"night": 0.0, "dusk": 0.0, "d": Vector3.UP, "sun": Vector3.ONE, "rain": 0.0, "snow": 0.0, "sand": 0.0, "mist": 0.0, "wind": 1.0, "wet": 0.0, "lie": 0.0, "storm": 0.0, "share": {"sunblossom": 1.0}, "F": 0.0}
var sun: DirectionalLight3D
var env: Environment
var him: OmniLight3D
var _blown := 0.0
var _gone := Vector2.ZERO           ## where the wind of all this time has carried what goes with it, in metres: never time times wind, or everything flies about when the wind changes after an hour
var _grain := 1.0
var _reach := 200.0
var _coarse := false
static var thrifty := true         ## off for a comparison (tests/woods.gd)

func start() -> void:
	it = self
	var L := World.level()
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_mode = [DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS, DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS, DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS][L]
	_reach = REACH[L]
	RenderingServer.directional_soft_shadow_filter_set_quality([RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM, RenderingServer.SHADOW_QUALITY_SOFT_HIGH][L])
	sun.light_angular_distance = 0.9 if L == 2 else 0.0      # sharp at the foot, softer the further from what throws it
	sun.directional_shadow_split_1 = 0.07 if L else 0.25
	sun.directional_shadow_split_2 = 0.20
	sun.directional_shadow_split_3 = 0.48
	sun.directional_shadow_blend_splits = L == 2
	sun.directional_shadow_fade_start = 0.82
	sun.shadow_bias = 0.06
	sun.shadow_normal_bias = 1.4
	sun.shadow_blur = 1.4
	add_child(sun)
	him = OmniLight3D.new()      # a faint light that goes with the hero where it is dark, so that he and what is about him read; it stands on the side of the eye
	him.omni_range = 9.0
	him.omni_attenuation = 1.1
	him.shadow_enabled = false
	add_child(him)
	RenderingServer.directional_shadow_atlas_set_size([2048, 3072, 4096][L], true)
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color.BLACK
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 4.2
	env.tonemap_exposure = 1.12
	env.glow_enabled = true
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	env.glow_intensity = 0.55
	env.glow_bloom = 0.03
	env.glow_hdr_threshold = 1.05
	env.glow_hdr_scale = 2.0
	for i in 7: env.set_glow_level(i, [0.0, 0.6, 0.9, 1.0, 0.8, 0.5, 0.2][i])
	env.ssao_enabled = L > 0
	RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_HIGH if L == 2 else RenderingServer.ENV_SSAO_QUALITY_MEDIUM, true, 0.5, 2, 60.0, 260.0)
	env.ssao_radius = 1.9
	env.ssao_intensity = 2.7
	env.ssao_power = 1.4
	env.ssao_light_affect = 0.22      # the corners stay dark in the sun too
	env.adjustment_enabled = true
	env.fog_enabled = true          # only for what has a plain material of its own; our shaders bring their air with them
	env.fog_sky_affect = 0.0
	# air that takes the light: every shaft between trees, every lamp and spell has its glow in it; how thick: Moods, "volume"
	env.volumetric_fog_enabled = L == 2
	env.volumetric_fog_length = 90.0
	env.volumetric_fog_detail_spread = 2.0
	env.volumetric_fog_anisotropy = 0.45
	env.volumetric_fog_ambient_inject = 0.0
	env.volumetric_fog_sky_affect = 0.0
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)

static func ss(a: float, b: float, x: float) -> float: return smoothstep(a, b, x)

## The way to the sun at an hour; under the ground by night. high: how high it stands at noon, in degrees.
static func sun_at(t: float, high := 58.0) -> Vector3:
	var u := (t - RISE) / (SET - RISE) * PI
	var e := deg_to_rad(high) * sin(clampf(u, -0.7, PI + 0.7))
	return Vector3(cos(u) * cos(e), sin(e), (0.35 + 0.65 * sin(u)) * cos(e)).normalized()

static func moon_at(t: float) -> Vector3:
	var u := fposmod(t - 19.6, 24.0) / 11.0 * PI
	var e := deg_to_rad(44.0) * sin(clampf(u, -0.5, PI + 0.5))
	return Vector3(cos(u) * cos(e), sin(e), (0.3 + 0.7 * sin(u)) * cos(e)).normalized()

static func tick(dt: float, jump := false) -> void:
	time += dt
	var was := hour
	hour = fposmod(hour + dt * pace, 24.0)
	if dt > 0.0 and was < 6.0 and hour >= 6.0: day += 1
	var share := Land.zones_at(World.eye.x, World.eye.z)
	if share.is_empty(): share = {"sunblossom": 1.0}
	if not jump and dt >= 0.0:      # the eye gets used to another zone over a few seconds
		var had: Dictionary = now.share
		var e := 1.0 - exp(-dt / 2.5)
		var to := {}
		for k: String in had: to[k] = had[k] * (1.0 - e)
		for k: String in share: to[k] = to.get(k, 0.0) + share[k] * e
		var sum := 0.0
		for k: String in to.keys():
			if to[k] < 0.004 and not share.has(k): to.erase(k)
			else: sum += to[k]
		for k: String in to: to[k] /= sum
		share = to
	now.share = share
	var M := Moods.at(share, hour)
	var gold := maxf(Fx.gold, _gold)      # the scene on the Dawn Stair (dawn_light, Stan)
	Weather.tick(dt, M, jump, gold)
	if gold > 0.0: Moods.over(M, "dawn_stair", gold)
	Deep.light(dt, M, jump)
	var hush := maxf(Fx.hush, _hush)      # the breath before the first bird, a third of the light is left
	if hush > 0.0:
		for k: String in Moods.COLOURS + Moods.LIGHTS + Moods.PAIRS:      # bluer, and the sun has not come yet
			var c: Vector3 = M[k]
			M[k] = c.lerp(Vector3(0.80, 0.92, 1.45) * c.dot(Vector3(0.27, 0.62, 0.11)), 0.55 * hush) * (1.0 - (0.90 if k == "sun" else 0.64) * hush)
	# the light's way: each zone's own, laid together
	var d := Vector3.ZERO
	var lit := 0.0
	var disc := Vector3.ZERO
	var luna := Vector3.ZERO
	for q: Array in M.seen:
		var s := sun_at(q[1], q[3])
		var m := moon_at(q[1])
		if q[2].size(): m = Vector3(sin(deg_to_rad(180.0 - q[2][0])) * cos(deg_to_rad(q[2][1])), sin(deg_to_rad(q[2][1])), cos(deg_to_rad(180.0 - q[2][0])) * cos(deg_to_rad(q[2][1])))
		var by_sun: bool = q[1] > 5.35 and q[1] < 21.0
		var f := ss(-0.02, 0.05, s.y) if by_sun else ss(0.02, 0.12, m.y)
		var v := s if by_sun else m
		v.y = maxf(v.y, 0.10)
		d += v.normalized() * q[0]
		lit += f * q[0]
		disc += s * q[0]
		luna += m * q[0]
	lit *= clampf(d.length() * 1.3 - 0.2, 0.0, 1.0)
	if d.length() < 0.05: d = Vector3.UP
	now.d = d.normalized()
	now.disc = disc.normalized()
	now.dim = 1.0
	if gold > 0.0:      # low in the east, whatever the hour. The light does not walk there, or every shadow would sweep over the land: it goes out, and comes up again where the morning is
		lit = lerpf(lit, 1.0, gold)
		now.dim = 1.0 - gold / TURNS if gold < TURNS else (gold - TURNS) / (1.0 - TURNS)
		lit *= now.dim
		M.glow_ *= now.dim
		if gold >= TURNS:
			now.d = DAWN
			now.disc = DAWN
	now.dim *= 1.0 - hush
	now.luna = luna.normalized() if luna.length() > 0.01 else Vector3.DOWN
	now.night = M.stars
	now.dusk = clampf(1.0 - absf(M.stars - 0.4) / 0.4, 0.0, 1.0)
	now.sun = M.sun * lit
	now.wind = M.wind
	now.M = M
	it._shine(dt, jump)

static func _v4(v: Vector3, a: float) -> Vector4: return Vector4(v.x, v.y, v.z, a)
## A colour made fuller: air that is only pale makes a picture weak.
static func _full(c: Vector3, k: float) -> Vector3:
	var l := c.dot(Vector3(0.27, 0.62, 0.11))
	return (Vector3(l, l, l) + (c - Vector3(l, l, l)) * k).max(Vector3.ZERO)
static func colour(v: Vector3) -> Color: return Color(v.x, v.y, v.z).linear_to_srgb()

func _shine(dt: float, jump: bool) -> void:
	var M: Dictionary = now.M
	var S: Vector3 = now.sun
	Shade.put("w_time", time)
	Shade.put("w_eye", World.eye)
	if World.walkers.size(): Shade.put("w_hero", World.walkers[0])
	var a := 0.6 + 0.35 * sin(time * 0.011)
	_blown += dt * (3.0 + 5.0 * M.wind)
	_gone += Vector2(cos(a), sin(a)) * M.wind * dt
	Shade.put("w_wind", Vector4(cos(a), sin(a), M.wind, _blown))
	Shade.put("w_own", Vector4(now.get("heat", 0.0), now.get("witchlight", 0.0), _gone.x, _gone.y))
	Shade.put("w_sun_dir", now.d)
	Shade.put("w_sun", _v4(S, now.night))
	Shade.put("w_up", M.up)
	Shade.put("w_side", M.side)
	Shade.put("w_down", M.down)
	var fog := _full(M.fog, 1.35) * 0.92
	Shade.put("w_fog", _v4(fog, M.fog_))
	Shade.put("w_fog_sun", _v4(_full(M.glow, 1.3) * 0.94, M.glow_ * 0.7))
	Shade.put("w_fog_far", fog.lerp(M.far, 0.55))
	Shade.put("w_mist", Vector4(M.mist.x, World.low + M.mist.y, M.mist.z, M.get("shadow", 0.45) * (1.0 - 0.6 * now.night)))
	Shade.put("w_clear", M.clear)
	Shade.put("w_wet", Vector4(now.wet, now.lie, now.rain, now.dusk))
	var most := maxf(0.0001, maxf(S.x, maxf(S.y, S.z)))
	sun.light_color = colour(S / most)
	sun.light_energy = most
	sun.visible = most > 0.004
	_edges(S.dot(GREY) / maxf(0.01, (M.up as Vector3).dot(GREY)))
	_turn(jump)
	var dark := 1.0 - smoothstep(0.22, 0.95, (M.up as Vector3).dot(Vector3(0.27, 0.62, 0.11)) + S.dot(Vector3(0.27, 0.62, 0.11)) * 0.8)
	him.visible = dark > 0.02 and World.walkers.size() > 0
	if him.visible:
		var at := World.walkers[0] + Vector3(0, 2.1, 0)
		var back := World.eye - at
		him.position = at + back.normalized() * minf(back.length() * 0.6, 2.6) + Vector3(0, 0.9, 0)
		him.light_energy = 0.75 * dark
		him.light_color = colour(((M.up as Vector3).normalized() + Vector3(0.45, 0.5, 0.6)) * 0.62)
	env.ambient_light_color = colour(((M.up + M.side) * 0.5).clamp(Vector3.ZERO, Vector3.ONE))
	env.ambient_light_energy = 1.0
	# what shines through a hole one pixel wide between two slivers, or past the sea's far edge for a diver: the air as it is that way (air_colour in light.gdshaderinc), not a black dot
	var ahead := -View.cam.global_basis.z if is_instance_valid(View.cam) else Vector3.FORWARD
	var to_sun := Vector2(ahead.x, ahead.z).normalized().dot(Vector2(now.d.x, now.d.z).normalized()) * 0.5 + 0.5
	var air := fog.lerp(fog.lerp(M.far, 0.55), (1.0 - to_sun) * (1.0 - to_sun) * 0.8).lerp(_full(M.glow, 1.3) * 0.94, clampf(pow(to_sun, 4.0) * M.glow_ * 0.7, 0.0, 1.0))
	env.background_color = colour(air.clamp(Vector3.ZERO, Vector3.ONE))
	env.fog_light_color = colour((M.fog as Vector3).clamp(Vector3.ZERO, Vector3.ONE))
	env.fog_density = M.fog_ * 1.1
	if env.volumetric_fog_enabled:
		env.volumetric_fog_density = M.volume * (0.6 + 0.8 * M.rays)
		env.volumetric_fog_albedo = colour(((M.glow as Vector3) * 0.6 + (M.fog as Vector3) * 0.4).clamp(Vector3.ZERO, Vector3.ONE))
	env.adjustment_saturation = M.grade.x
	env.adjustment_contrast = M.grade.y * 1.06
	env.adjustment_brightness = M.grade.z

const GREY := Vector3(0.27, 0.62, 0.11)
## The soft edge of the sun's shadows is reckoned for every point of the picture, and twice where one shadow map is laid over the next: more than 3 ms at 3440x1440, whether the sun comes through or not. Where it is hardly brighter than
## the shade (Moonwhisper always, 0.6 to 1.3 times; in the sun 3.5 to 6; elsewhere for a while at dusk) nobody sees the difference: there half the samples do, and one map. In the sun one does see it: a line across the steps of Aurenhal.
func _edges(keen: float) -> void:
	if World.level() != 2: return
	var c := thrifty and keen < (2.0 if _coarse else 1.6)
	if c == _coarse: return
	_coarse = c
	sun.directional_shadow_blend_splits = not c
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM if c else RenderingServer.SHADOW_QUALITY_SOFT_HIGH)

## The shadows glide. The engine lays the squares of its shadow picture out from the middle of the world: when the light turns, all of them slide past what stands here, and every edge crawls. So with each turn the light is also
## rolled about its own way a hair, and the squares made a hair larger or smaller, just so much that the square he stands in stays the same one. (From Skargard, where it was measured.)
func _turn(jump: bool) -> void:
	var z: Vector3 = now.d
	var b := sun.basis
	if jump or b.z.dot(z) < 0.9995:
		sun.basis = Basis.looking_at(-z, Vector3.UP if absf(z.y) < 0.99 else Vector3.RIGHT)
		_grain = 1.0
	else:
		var x := (b.x - z * b.x.dot(z)).normalized()
		var y := z.cross(x)
		if World.walkers.size():
			var him := World.walkers[0]
			var was := Vector2(b.x.dot(him), b.y.dot(him))
			var is_ := Vector2(x.dot(him), y.dot(him))
			if was.length() > 12.0 and is_.length() > 12.0:
				var most := 4.0 * b.z.angle_to(z)
				var a := clampf(was.angle_to(is_), -most, most)
				var x2 := x * cos(a) + y * sin(a)
				y = y * cos(a) - x * sin(a)
				x = x2
				_grain *= clampf(is_.length() / was.length(), 1.0 - most, 1.0 + most)
		sun.basis = Basis(x, y, z)
	if absf(_grain - 1.0) > (0.02 if World.moves else 0.22): _grain = 1.0
	sun.directional_shadow_max_distance = _reach * _grain
