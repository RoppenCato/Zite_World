class_name Snd
extends Node
## Everything heard. The files lie in game/sounds/ with an index.json: {"g": how loud, "f": its takes, "spread": how much the pitch wanders, "far": metres it keeps its loudness, "loop": it goes on}.
## A new sound is a line there. What it is and whose: game/sounds/CREDITS.md. How to make one: craft/sound.md in Baldr.
##
##   Snd.play("take")                    a sound of the hero's own or of the menu: how loud, how high
##   Snd.at("hit", where, 1.0, 1.0)      the same, heard from a place in the world: softer, duller, on its side
##   Snd.foot("grass", 0.9)              a footfall: grass sand wetsand gravel rock wood water snow mud cobble
##   Snd.bed("rain", 0.6)                a sound that goes on until it is asked for at 0; eases there by itself
##   Snd.place("wood")                   what is round him: PLACES below. Birds, wind, leaves, sea, crickets follow from it and from the hour
##   Snd.around({"rain": 0.5})           any one of these by itself, 0 to 1: trees shore wind rain snow fire brook crowd cave night inside; fire_at, brook_at, sea_at, crowd_at: where it is
##   Snd.music("village")                the music of a place; "" gives it back to the hour (day, night). Pieces come, play once and leave a long quiet after them
##   Snd.cut("fall")                     lets one that still sounds die away
##   Snd.volume("music", 0.4)            all effects world music, 0 to 1, kept in Save.settings.sound
##
## Test runs are silent (tools/run.sh), but `Snd.heard` tells what was asked for.

const DIR := "res://sounds/"
const HANDS := 24          ## how many of his own sounds at once
const VOICES := 24         ## how many from places in the world
const SAME := 4            ## how many of one name at once
const LEVELS := {"all": 0.8, "effects": 0.8, "world": 0.7, "music": 0.35}
## So long before the same name is heard again; all others 0.018 s. A pack that starts up together is otherwise one great noise.
const GAP := {"wolf": 0.45, "boar": 0.45, "bear": 0.7, "deer": 1.0, "man": 0.2, "cry": 0.3, "tell": 0.12, "coin": 0.05, "splash": 0.09, "thud": 0.06, "bush": 0.35, "brute_roar": 0.8}
## The sounds round one. A new place is a line here.
const PLACES := {
	"": {}, "meadow": {"trees": 0.3, "wind": 0.4}, "wood": {"trees": 1.0, "wind": 0.3}, "shore": {"shore": 1.0, "wind": 0.5}, "mountain": {"trees": 0.1, "wind": 0.9}, "snow": {"trees": 0.2, "wind": 0.7, "snow": 1.0},
	"desert": {"trees": 0.0, "wind": 0.6, "dry": 1.0}, "village": {"trees": 0.3, "wind": 0.25, "crowd": 0.35}, "town": {"trees": 0.1, "wind": 0.2, "crowd": 0.8}, "inn": {"inside": 1.0, "fire": 0.6, "wind": 0.2, "talk": 1.0},
	"house": {"inside": 0.8, "wind": 0.3}, "cave": {"cave": 1.0, "wind": 0.0}, "ruin": {"trees": 0.1, "wind": 0.6}}
const OPEN := 16000.0      ## above this nothing is dulled (at 20000 the filter ticks as it begins to close)

static var it: Snd
static var heard: Array[String] = []        ## the last two hundred asked for, for the tests
static var muted := false                   ## nothing sounds at all

var index := {"sounds": {}, "music": {}}
var streams := {}                           ## file -> stream, read when first wanted
var bags := {}                              ## name -> the takes not yet played this round
var pool: Array[AudioStreamPlayer] = []
var pool3: Array[AudioStreamPlayer3D] = []
var ear := AudioListener3D.new()            ## he hears from his own head, a little toward the eye: what is beside him is as loud however far back the eye is drawn
var said := {}
var clock := 0.0
var env := {"trees": 0.0, "shore": 0.0, "wind": 0.35, "rain": 0.0, "snow": 0.0, "dry": 0.0, "fire": 0.0, "brook": 0.0, "crowd": 0.0, "talk": 0.0, "cave": 0.0, "inside": 0.0, "night": 0.0, "dusk": 0.0,
	"fire_at": null, "brook_at": null, "sea_at": null, "crowd_at": null}
var _given := {}                            ## what the game itself has told: it is not reckoned again

# ---- what the others call ----

static func play(n: String, loud := 1.0, pitch := 1.0) -> void:
	_hear(n)
	if here() and not muted: it._play(n, loud, pitch, null)

static func at(n: String, where: Vector3, loud := 1.0, pitch := 1.0) -> void:
	_hear(n)
	if here() and not muted: it._play(n, loud, pitch, where)

static func foot(ground: String, loud := 1.0, where: Variant = null) -> void:
	var n := "step_" + ground
	if where == null: play(n, loud)
	else: at(n, where, loud)

static func bed(n: String, loud: float, where: Variant = null) -> void:
	if here() and not muted: it._bed(n, loud, where)

static func cut(n: String, secs := 0.2) -> void:
	if not here(): return
	for a: Node in it.pool + it.pool3:
		if a.playing and a.get_meta("n", "") == n:
			var t := it.create_tween()
			t.tween_property(a, "volume_db", -60.0, secs)
			t.tween_callback(a.stop)

static func place(n: String) -> void:
	if not here(): return
	for k: String in ["trees", "shore", "wind", "snow", "dry", "crowd", "talk", "cave", "inside", "fire", "brook"]: it.env[k] = 0.35 if k == "wind" else 0.0
	for k: String in ["fire_at", "brook_at", "sea_at", "crowd_at"]: it.env[k] = null
	it._given = PLACES.get(n, {}).duplicate()
	it.env.merge(it._given, true)

static func around(what: Dictionary) -> void:
	if not here(): return
	it.env.merge(what, true)
	it._given.merge(what, true)

static func music(n: String) -> void:
	if here(): it.wish = n
static func has_music(n: String) -> bool: return here() and (it.index.music.has(n) or it.index.music.has("music_" + n))
static func beds_of(begins: String) -> Array: return it.beds.keys().filter(func(n: String) -> bool: return n.begins_with(begins)) if here() else []
static var fires: Array[Vector3] = []       ## fires that are an effect: whoever lights one adds it here, and takes it out again. Those of the places: Lamps
static var fighting := false                ## he fights: no new piece begins (Score sets it), but a boss's own

static func volume(kind: String, v: float) -> void:
	levels()[kind] = clampf(v, 0.0, 1.0)
	_volumes()
	if here() and kind == "music": it.rest = minf(it.rest, it.clock + 1.0)       # so that there is something to hear while he sets it

static func levels() -> Dictionary:
	if not Save.settings.get("sound") is Dictionary: Save.settings.sound = LEVELS.duplicate()
	for k: String in LEVELS: if not Save.settings.sound.has(k): Save.settings.sound[k] = LEVELS[k]
	return Save.settings.sound

static func has(n: String) -> bool: return here() and it.index.sounds.has(n)

## Once a frame, whatever is open.
static func step(dt: float) -> void:
	if here(): it._step(dt)

static func here() -> bool:
	if it != null and is_instance_valid(it) and it.is_inside_tree(): return true
	if Main.it == null or not Main.it.is_inside_tree(): return false
	it = Snd.new()
	Main.it.add_child(it)
	return true

static func _hear(n: String) -> void:
	heard.append(n)
	if heard.size() > 200: heard = heard.slice(100)

# ---- setting up ----

func _init() -> void: name = "Snd"

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var j: Variant = JSON.parse_string(FileAccess.get_file_as_string(DIR + "index.json"))
	if j is Dictionary: index = j
	_buses()
	_volumes()
	for i in HANDS:
		var a := AudioStreamPlayer.new()
		add_child(a)
		pool.append(a)
	for i in VOICES:
		var a := AudioStreamPlayer3D.new()
		a.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
		a.max_db = 0.0
		a.panning_strength = 0.8
		a.attenuation_filter_cutoff_hz = 6000.0
		a.attenuation_filter_db = -18.0
		add_child(a)
		pool3.append(a)
	add_child(ear)

static func _db(v: float) -> float: return linear_to_db(maxf(0.00001, v))

func _buses() -> void:
	for n: String in ["Effects", "World", "Music", "Outside"]:       # Outside: what the walls dull when he is within them
		if AudioServer.get_bus_index(n) >= 0: continue
		AudioServer.add_bus()
		var b := AudioServer.bus_count - 1
		AudioServer.set_bus_name(b, n)
		AudioServer.set_bus_send(b, "World" if n == "Outside" else "Master")
		if n == "Outside":       # always there, open: a filter switched on in the middle of a sound ticks
			var walls := AudioEffectLowPassFilter.new()
			walls.cutoff_hz = OPEN
			AudioServer.add_bus_effect(b, walls)
		elif n != "Music":
			var hall := AudioEffectReverb.new()       # the rock answers in a cave
			hall.room_size = 0.62
			hall.damping = 0.55
			hall.wet = 0.0
			hall.dry = 1.0
			hall.hipass = 0.12
			hall.predelay_msec = 45.0
			hall.predelay_feedback = 0.15
			AudioServer.add_bus_effect(b, hall)
			AudioServer.set_bus_effect_enabled(b, 0, false)
	if AudioServer.get_bus_effect_count(0) == 0:
		var top := AudioEffectHardLimiter.new()       # many blows at once never crackle
		top.ceiling_db = -0.5
		AudioServer.add_bus_effect(0, top)

static func _volumes() -> void:
	var L := levels()
	for q: Array in [["Master", "all"], ["Effects", "effects"], ["World", "world"], ["Music", "music"]]:
		var b := AudioServer.get_bus_index(q[0])
		if b < 0: continue
		AudioServer.set_bus_volume_db(b, _db(float(L[q[1]]) / (0.8 if q[1] == "all" else 1.0)))
		AudioServer.set_bus_mute(b, float(L[q[1]]) <= 0.001)

func _stream(f: String, loops := false) -> AudioStream:
	if streams.has(f): return streams[f]
	var s: AudioStream
	if ResourceLoader.exists(DIR + f): s = load(DIR + f)
	else:       # not imported yet
		var b := FileAccess.get_file_as_bytes(DIR + f)
		if b.is_empty(): push_warning("no sound file " + f)
		elif f.ends_with(".mp3"):
			s = AudioStreamMP3.new()
			s.data = b
		else: s = AudioStreamOggVorbis.load_from_buffer(b)
	if s and loops: s.set("loop", true)
	streams[f] = s
	return s

## One of its takes, never the same twice running: a bag that is emptied before it is filled again.
func _take(n: String, e: Dictionary) -> AudioStream:
	var k: int = e.f.size()
	if k == 1: return _stream(e.f[0], e.has("loop"))
	var bag: Array = bags.get(n, [])
	if bag.is_empty():
		bag = range(k)
		bag.shuffle()
		if bag[-1] == e.get("last", -1): bag.push_front(bag.pop_back())
		bags[n] = bag
	e.last = bag.pop_back()
	return _stream(e.f[e.last])

# ---- one sound ----

func _play(n: String, loud: float, pitch: float, where: Variant, bus := "") -> void:
	if n == "": return
	var e: Dictionary = index.sounds.get(n, {})
	if e.is_empty():
		if OS.is_debug_build(): _missing(n)
		return
	if loud <= 0.0 or clock - float(said.get(n, -9.0)) < float(e.get("gap", GAP.get(n, 0.018))): return
	var far := float(e.get("far", 7.0))
	if where != null and ear.position.distance_to(where) > far * 14.0: return
	var of: Array = pool if where == null else pool3
	var same := 0
	var a: Node = null
	for q: Node in of:
		if not q.playing: a = q if a == null else a
		elif q.get_meta("n", "") == n: same += 1
	if same >= SAME: return
	if a == null:       # all of them sound: the one that has sounded longest gives way
		a = of[0]
		for q: Node in of: if q.get_playback_position() > a.get_playback_position(): a = q
	said[n] = clock
	var wide := float(e.get("spread", 0.05))
	a.stream = _take(n, e)
	a.bus = bus if bus else str(e.get("bus", "Effects"))
	a.pitch_scale = maxf(0.05, pitch * randf_range(1.0 - wide, 1.0 + wide))
	a.volume_db = _db(minf(1.4, loud * float(e.g))) + randf_range(-1.0, 0.6)
	a.set_meta("n", n)
	if where != null:
		a.unit_size = far
		a.position = where
	# a take whose beginning is slow starts nearer its loud part: a foot in snow was heard a quarter of a second after it stood (library/tools/late.mjs writes the numbers)
	var skip: Array = e.get("skip", [])
	a.play(float(skip[int(e.get("last", 0))]) if skip else 0.0)

var _told := {}
func _missing(n: String) -> void:
	if _told.has(n): return
	_told[n] = 1
	push_warning("no sound is called %s (game/sounds/index.json)" % n)

# ---- sounds that go on ----

var beds := {}
const OFF := 4.0          ## the player of a bed stands so many metres from his ear, always: the place only tells which side it is heard on, how near is said by its loudness
const OPEN_AIR := ["wind", "leaves", "wash", "brook"]

func _bed(n: String, loud: float, where: Variant = null, secs := 0.5) -> void:
	if not beds.has(n):
		if loud < 0.002 or not index.sounds.has(n): return
		var e: Dictionary = index.sounds[n]
		var a := AudioStreamPlayer3D.new()
		a.attenuation_filter_cutoff_hz = 20500.0
		a.unit_size = OFF
		a.stream = _stream(e.f[0], true)
		a.bus = "Outside" if n in OPEN_AIR else "World"
		a.volume_db = -80.0
		add_child(a)
		beds[n] = {"a": a, "g": float(e.g), "v": 0.0, "side": Vector3.ZERO}
	var b: Dictionary = beds[n]
	b.want = loud
	b.secs = secs
	if loud > 0.0 or where != null: b.at = where

func _beds(dt: float) -> void:
	for n: String in beds:
		var b: Dictionary = beds[n]
		var a: AudioStreamPlayer3D = b.a
		var to: Vector3 = (b.at - ear.position).limit_length(1.0) if b.at != null else Vector3.ZERO
		b.side = b.side.lerp(to, 1.0 - exp(-dt / 0.25)) if a.playing else to
		a.panning_strength = 0.7 * b.side.length()
		a.position = ear.position + (b.side.normalized() if b.side.length() > 0.001 else -ear.basis.z) * OFF
		b.v += (b.want - b.v) * (1.0 - exp(-dt / b.secs))
		if b.v < 0.0008 and b.want < 0.0008:
			if a.playing: a.stop()
			continue
		if not a.playing: a.play(randf() * a.stream.get_length() * 0.98)
		a.volume_db = _db(b.v * b.g)
		a.max_db = minf(3.0, a.volume_db)

# ---- the place ----

var next := {"gust": 2.0, "wave": 1.5, "bird": 2.0, "owl": 14.0, "cricket": 1.0, "crackle": 0.3, "drop": 2.0, "thunder": 20.0, "look": 0.0}
var gust := 0.0
var gust_to := 0.0

func _due(k: String, least: float, most: float) -> bool:
	if next[k] > 0.0: return false
	next[k] = randf_range(least, most)
	return true

func _round(least: float, most: float, high: float) -> Vector3:
	var a := randf() * TAU
	return ear.position + Vector3(sin(a), 0, cos(a)) * randf_range(least, most) + Vector3.UP * high

## What nobody has told (place, around) is seen from the world itself: the hour, the weather, trees, water, a fire, houses, people.
var _town := false

func _look() -> void:
	var h := float(World.clock)
	if not _given.has("night"): env.night = clampf(maxf(1.0 - (h - 4.0) / 2.0, (h - 20.5) / 2.0), 0.0, 1.0)
	env.dusk = 1.0 - absf(env.night - 0.4) / 0.4 if env.night < 0.8 else 0.0
	if Main.it.hero == null: return
	var p := Main.it.hero.at
	var N := World.now
	for k: String in ["rain", "snow"]: if not _given.has(k): env[k] = clampf(float(N.get(k, 0.0)), 0.0, 1.0)
	if not _given.has("wind"): env.wind = clampf(0.42 * float(N.get("wind", 1.0)), 0.0, 1.0)      # 1 is an ordinary day, 2.4 a snowstorm
	if not _given.has("fire"):
		var f: Variant = Lamps.fire_near(p, 14.0)      # campfires, hearths, braziers: whatever the places have lit
		for q in fires: if p.distance_to(q) < 14.0 and (f == null or p.distance_to(q) < p.distance_to(f)): f = q
		env.fire = clampf(1.15 - p.distance_to(f) / 12.0, 0.0, 1.0) if f is Vector3 else 0.0
		env.fire_at = f if f is Vector3 else null
	_town = not Zones.hub_at(p.x, p.z).is_empty()
	if not _given.has("crowd"):      # as many voices as there are people about
		var folk := 0
		for id: String in Ui.plates:
			var at: Variant = Ui.plates[id].get("at")
			if at is Callable: at = at.call()
			if at is Vector3 and p.distance_to(at) < 28.0: folk += 1
		env.crowd = clampf((folk - 2) / 10.0, 0.0, 0.7)
	if _given.has("shore"): return
	var most := 0.0
	var where := Vector3.ZERO
	for r: float in [8.0, 20.0, 40.0]:
		for i in 8:
			var q := p + Vector3(sin(i * TAU / 8.0), 0, cos(i * TAU / 8.0)) * r
			if World.water(q.x, q.z) > World.height(q.x, q.z) + 0.1:
				var v := (1.0 - r / 50.0) * 0.4
				most += v
				where += q * v
	env.shore = clampf(most, 0.0, 1.0)
	env.sea_at = where / most if most > 0.0 else null

func _ambience(dt: float) -> void:
	for k: String in next: next[k] -= dt
	if _due("look", 0.5, 0.7): _look()
	var out: float = 1.0 - env.cave
	var calm: float = 1.0 - minf(1.0, env.rain * 1.2)
	var day: float = 1.0 - env.night
	for q: String in ["Effects", "World"]:       # the rock answers
		var b := AudioServer.get_bus_index(q)
		var hall: AudioEffectReverb = AudioServer.get_bus_effect(b, 0)
		hall.wet = move_toward(hall.wet, 0.16 * env.cave, dt * 0.5)
		AudioServer.set_bus_effect_enabled(b, 0, hall.wet > 0.0)
	var walls: AudioEffectLowPassFilter = AudioServer.get_bus_effect(AudioServer.get_bus_index("Outside"), 0)
	walls.cutoff_hz = lerpf(walls.cutoff_hz, OPEN * pow(800.0 / OPEN, env.inside), 1.0 - exp(-dt * 4.0))
	# the wind: gusts come and go; leaves with it where trees are
	if _due("gust", 2.5, 8.5): gust_to = randf_range(0.5, 1.0) if randf() < 0.6 else randf() * 0.25
	gust += (gust_to - gust) * minf(1.0, dt * 0.55)
	_bed("wind", (0.014 + 0.05 * env.wind + 0.07 * maxf(0.0, env.wind - 0.6)) * (1.0 + 1.3 * gust) * (1.0 - 0.25 * env.night) * out)
	_bed("leaves", 0.03 * env.trees * (0.2 + gust) * (0.7 + env.wind) * (1.0 - 0.5 * env.snow) * out)
	_bed("wash", 0.012 * env.shore * out, env.sea_at, 0.8)
	if env.shore > 0.1 and out > 0.0 and _due("wave", 1.6 if randf() < 0.18 else 4.6, 10.0): _play("wave", env.shore * env.shore * randf_range(0.75, 1.25), 1.0, env.sea_at, "Outside")
	_bed("brook", 0.055 * env.brook * out, env.brook_at)
	_bed("crowd", 0.5 * env.crowd * day * calm * out, env.crowd_at, 1.0)
	_bed("inn", 0.8 * env.talk, null, 1.0)
	_bed("cave", 0.045 * env.cave, null, 0.8)
	_bed("rain_light", clampf(env.rain * 3.0, 0.0, 1.0) * clampf(1.6 - env.rain * 2.0, 0.0, 1.0) * out)
	_bed("rain", clampf(env.rain * 2.0 - 0.5, 0.0, 1.0) * out)
	_bed("rain_hard", clampf(env.rain * 2.5 - 1.5, 0.0, 1.0) * out)
	if Weather.thunder > 0.0: _play("thunder", Weather.thunder, 1.0, _round(120.0, 500.0, 60.0))      # after its flash, as the weather reckons it
	# birds by day, an owl at night, crickets from dusk: they hold their peace in the rain
	var many: float = out * day * (0.12 + env.trees + 0.3 * env.shore) * calm * (1.0 - 0.6 * env.snow) * (1.0 - 0.8 * env.dry) * (1.0 - env.inside)
	if many > 0.02 and _due("bird", 1.6 + 0.5 / maxf(0.15, many), 1.6 + 3.9 / maxf(0.15, many)):
		var k := randf()
		var who: String = "gull" if k < 0.5 * env.shore else "crow" if k > 0.94 else ["tit", "warbler", "blackbird", "finch", "robin", "skylark"].pick_random()
		_play(who, 1.0 if randf() < 0.35 else randf_range(0.45, 0.75), 1.0, _round(14.0, 40.0, 14.0) if who in ["gull", "crow", "skylark"] else _round(10.0, 28.0, 7.0), "Outside")
	if env.night > 0.7 and env.trees > 0.2 and calm * out > 0.7 and _due("owl", 16.0, 50.0): _play("owl", 1.0, 1.0, _round(16.0, 40.0, 8.0), "Outside")
	var chirps: float = maxf(env.dusk, env.night * 0.8) * (1.0 - 0.6 * env.shore) * out * calm * (1.0 - env.snow) * (1.0 - env.inside)
	if chirps > 0.15 and _due("cricket", 0.9 / minf(1.0, chirps + 0.2), 2.4 / minf(1.0, chirps + 0.2)): _play("cricket", 1.0, 1.0, _round(5.0, 14.0, -1.4), "Outside")
	_bed("fire", 0.035 * env.fire, env.fire_at, 0.4)
	if env.fire > 0.03 and _due("crackle", 0.04, 0.4): _play("pop" if randf() < 0.07 else "crackle", env.fire, 1.0, env.fire_at)
	if env.cave > 0.5 and _due("drop", 1.0, 5.0): _play("drop", randf_range(0.6, 1.5), 1.0, _round(3.0, 14.0, 0.0))

# ---- music: a piece comes, plays once and lets itself out; then there is only the wind and the birds for a good while ----

var wish := ""            ## what the game asks for; "" the hour's own
const LONG := 25.0        ## so many seconds a piece whose turn it is waits for a fight to end
var rest := 6.0           ## until then no piece begins
var due := 6.0            ## when its turn came
var now := {}             ## the one that sounds: {a, of, v, g}
var _leaving: Array = []
var _of := ""

func _music(dt: float) -> void:
	var p := wish if wish else "night" if env.night > 0.6 else "village" if _town else "day"
	if index.music.has("music_" + p): p = "music_" + p
	var great := p.contains("boss") or p.ends_with("title")      # these begin at once and go round
	if fighting and not great and clock < due + LONG: rest = minf(maxf(rest, clock + randf_range(6.0, 14.0)), due + LONG)      # what plays goes on; a new one waits for the end of the fight, but not for ever: he who goes from fight to fight has music too
	if p != "" and not index.music.has(p): p = "day" if wish != "none" else ""
	if p != _of:       # he has come to another place: soon there may be a piece, and at the start screen at once
		_of = p
		rest = minf(rest, clock + (0.2 if great else randf_range(1.5, 5.0)))
		due = rest
		if now and (great or now.great or p == "" or wish): _let_go()
	if now:
		if not now.a.playing:
			now.a.queue_free()
			now = {}
			var r: Array = index.music.get(p, {}).get("rest", [25, 70])
			rest = clock + (0.0 if great else randf_range(r[0], r[1]))
			due = rest
		else:
			now.v = move_toward(now.v, 1.0, dt / 0.6)
			now.a.volume_db = _db(now.v * now.g)
	elif p and clock >= rest:
		var e: Dictionary = index.music[p]
		var s := _take("music " + p, e)
		if s:
			var a := AudioStreamPlayer.new()
			a.bus = "Music"
			a.stream = s
			a.volume_db = -80.0
			add_child(a)
			a.play()
			now = {"a": a, "of": p, "v": 0.7, "g": float(e.g), "great": great}
	for q: Dictionary in _leaving.duplicate():
		q.v -= dt / (1.6 if now and now.great else 4.0)
		q.a.volume_db = _db(maxf(0.0, q.v) * q.g)
		if q.v <= 0.0:
			q.a.queue_free()
			_leaving.erase(q)

func _let_go() -> void:
	_leaving.append(now)
	now = {}

# ---- once a frame ----

var _hush := 1.0

func _step(dt: float) -> void:
	clock += dt
	if muted: return
	var cam := get_viewport().get_camera_3d()
	if cam:
		var p := cam.global_position
		if Main.it.hero and cam == View.cam: p = (Main.it.hero.at + Vector3(0, 1.6, 0)).lerp(p, 0.25)
		ear.transform = Transform3D(cam.global_basis.orthonormalized(), p)
		if not ear.is_current(): ear.make_current()
	var to := 1.0 if get_window().has_focus() or Main.args.has("quiet") or not Save.settings.get("hush", true) else 0.0       # everything hushes while another window is in front
	if _hush != to:
		_hush = move_toward(_hush, to, dt * 4.0)
		AudioServer.set_bus_volume_db(0, _db(float(levels().all) / 0.8 * _hush))
	dt = minf(dt, 0.05)
	_ambience(dt)
	_beds(dt)
	_music(dt)
