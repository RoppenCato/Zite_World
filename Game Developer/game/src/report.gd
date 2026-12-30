class_name Report
extends RefCounted
## What the player finds, told to the game itself: N begins, N ends. His voice, pictures from before and meanwhile, where he stands, what he did, the faults the game has had and the save go into a folder of their own
## (reports/ beside game/, never in git); Whisper writes the voice out on this computer. Nothing of it leaves the computer, and the microphone is open between the two presses and never else.
## `python tools/reports.py` reads them, marks them mended and takes them away: its first lines say how. The same files as modules/report makes from a page.
##
##   Report.more = func(): return {"quest": "the old mine"}      what a kit wants written of the moment; "place" and "doing" go first in the list
##   Report.names = "Edda, Skarvik, karve"                       names and rare words of the game, so that they are heard right (or "names" in data/game.json)
##
## A test never touches the microphone: with quiet=1 it hears only `Report.feed` (a made voice), or nothing.

const SMALL := 540                ## how high the pictures from before and meanwhile are
const BEFORE := 8                 ## so many of them are kept, one a second
const MEANWHILE := 2.5            ## seconds between two while he speaks
const TRAIL := 60                 ## so many moments of what he did, four a second
const LONG := 180.0               ## and nobody speaks longer than this
const DEAF := 0.006               ## as loud as the noise of a microphone nobody speaks into

static var more := Callable()
static var names := ""
static var now := {}              ## the one being spoken: {at: its folder, t, loud, n: pictures, f: the voice's file, frames, d: what is written of it}
static var level := 0.0           ## how loud it is just now, 0 to 1
static var told := {}             ## what the glass says of it: {x, t: seconds left}
static var feed := PackedVector2Array()      ## a voice for the tests, 22050 a second
static var feeds := false
static var _open := false
static var _trail: Array = []
static var _keys: Array = []
static var _pics: Array = []      ## {w, h, b}
static var _since := 0.0
static var _next := 0.0
static var _worst := 0.0
static var _clock := 0.0
static var _glass: SubViewport
static var _ear: Ear
static var _line: Array = []      ## folders whose voice waits to be written out
static var _writes := {}          ## {at, pid, t}
static var _asked := false

## Every fault the engine or a script tells of, whoever makes it and on whatever thread.
class Ear extends Logger:
	var lock := Mutex.new()
	var list: Array = []
	var known := {}
	func _log_error(function: String, file: String, line: int, code: String, rationale: String, _notify: bool, type: int, back: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_WARNING: return
		var where := "%s:%d %s" % [file, line, function]
		for b in back:
			if b.get_frame_count() > 0:
				where = "%s:%d %s" % [b.get_frame_file(0), b.get_frame_line(0), b.get_frame_function(0)]
				break
		var what := rationale if rationale else code
		lock.lock()
		if known.has(where + what): known[where + what].n += 1
		elif known.size() < 200:
			known[where + what] = {"what": what, "where": where, "n": 1}
			list.append(known[where + what])
		lock.unlock()

# ---------------------------------------------------------------- where it all lies

static func _home() -> String: return ProjectSettings.globalize_path("res://").path_join("..").simplify_path()

## Beside the game while it is being made, in the player's own folder when it is a game by itself.
static func folder() -> String:
	if Main.args.has("reports"): return str(Main.args.reports)
	if Main.args.has("quiet"): return "user://trial_reports"
	return _home().path_join("reports") if OS.has_feature("editor") and DirAccess.dir_exists_absolute(_home().path_join("tools")) else "user://reports"

## What is written of each, the newest first.
static func all() -> Array:
	var L := []
	if not DirAccess.dir_exists_absolute(folder()): return L
	var n := Array(DirAccess.get_directories_at(folder()))
	n.sort()
	n.reverse()
	for q: String in n:
		var d := read(folder().path_join(q))
		if d: L.append(d)
	return L

static func read(at: String) -> Dictionary:
	var f := at.path_join("report.json")
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else null
	return d if d is Dictionary else {}

static func write(at: String, d: Dictionary) -> void:
	var f := FileAccess.open(at.path_join("report.json.new"), FileAccess.WRITE)
	if f == null: return
	f.store_string(JSON.stringify(d, "\t", false))
	f.close()
	DirAccess.rename_absolute(at.path_join("report.json.new"), at.path_join("report.json"))

## What the player says of a mended one: "good", or "again" (not yet).
static func mark(id: String, state: String) -> void:
	var d := read(folder().path_join(id))
	if d.is_empty(): return
	d.state = state
	write(folder().path_join(id), d)

# ---------------------------------------------------------------- the microphone

static func microphones() -> Array:
	var l := [["Default", "The computer's own choice"]]
	if Main.args.has("quiet"): return l
	for m in AudioServer.get_input_device_list(): if m != "Default": l.append(m)
	return l

static func _listen() -> void:
	if _open: return
	_open = true
	if Main.args.has("quiet"): return
	var mic := str(Save.settings.mic)
	AudioServer.input_device = mic if mic in AudioServer.get_input_device_list() else "Default"
	if AudioServer.set_input_device_active(true) != OK: told = {"x": "That microphone cannot be opened: Settings, Reports", "t": 6.0}

static func _shut() -> void:
	if _open and not Main.args.has("quiet"): AudioServer.set_input_device_active(false)
	_open = false
	level = 0.0

static func _rate() -> int: return 22050 if Main.args.has("quiet") else int(AudioServer.get_input_mix_rate()) if AudioServer.get_input_mix_rate() > 0.0 else int(AudioServer.get_mix_rate())

static func _heard(dt: float) -> PackedVector2Array:
	if not Main.args.has("quiet"):
		var n := AudioServer.get_input_frames_available()
		return AudioServer.get_input_frames(n) if n > 0 else PackedVector2Array()
	var n := mini(feed.size(), int(dt * 22050.0))
	var L := feed.slice(0, n)
	feed = feed.slice(n)
	return L

## What has come in since the last frame: how loud it is, and into the file.
static func _hear(dt: float) -> void:
	var L := _heard(dt)
	var top := 0.0
	var b := PackedByteArray()
	b.resize(L.size() * 2)
	for i in L.size():
		var x := (L[i].x + L[i].y) * 0.5
		top = maxf(top, absf(x))
		b.encode_s16(i * 2, int(clampf(x, -1.0, 1.0) * 32767.0))
	level = maxf(top, level - dt * 1.6)
	if now.is_empty() or now.get("f") == null: return
	now.loud = maxf(now.loud, top)
	if L.is_empty(): return
	var f: FileAccess = now.f
	f.seek_end()
	f.store_buffer(b)
	now.frames += L.size()
	if now.t >= now.kept + 1.0:      # so that what he has said is there even if the game falls over
		now.kept = now.t
		_head(f, now.frames)
		f.flush()

static func _head(f: FileAccess, frames: int) -> void:
	f.seek(0)
	f.store_string("RIFF")
	f.store_32(36 + frames * 2)
	f.store_string("WAVEfmt ")
	f.store_32(16)
	f.store_16(1)
	f.store_16(1)
	f.store_32(_rate())
	f.store_32(_rate() * 2)
	f.store_16(2)
	f.store_16(16)
	f.store_string("data")
	f.store_32(frames * 2)

# ---------------------------------------------------------------- begun and ended

static func toggle() -> void:
	if now: _end()
	else: _begin()

static func _begin() -> void:
	var name_ := Time.get_datetime_string_from_system().replace(":", "-").replace("T", "_")
	var at := folder().path_join(name_)
	if DirAccess.make_dir_recursive_absolute(at) != OK:
		told = {"x": "There is no place to keep it: %s" % folder(), "t": 6.0}
		return
	var f := FileAccess.open(at.path_join("voice.wav"), FileAccess.WRITE_READ)
	now = {"at": at, "t": 0.0, "loud": 0.0, "n": 0, "f": f, "frames": 0, "kept": 0.0, "pic": 0.0, "d": _state()}
	now.d.merge({"id": name_, "state": "new", "words": null, "names": names if names else str(Ui.idea.get("names", ""))})
	_listen()
	if f: _head(f, 0)
	told = {}
	for i in _pics.size(): _keep(_pics[i], "before_%d" % (_pics.size() - i))      # what he saw before he pressed, the oldest first
	_pics = []
	_whole("at")
	if Save.began:
		Save.write_to(at.path_join("now.save"))
	write(at, now.d)

static func _end() -> void:
	var q := now
	_whole("end", q)
	q.d.seconds = snappedf(q.t, 0.1)
	q.d.loud = snappedf(q.loud, 0.001)
	q.d.after = _state(true)
	if q.f:
		_head(q.f, q.frames)
		q.f.close()
	q.f = null
	now = {}
	_shut()
	var deaf: bool = q.loud < DEAF
	if deaf: q.d.words = ""
	write(q.at, q.d)
	told = {"x": "Kept, but the microphone heard nothing: Settings, Reports", "t": 8.0} if deaf else {"x": "Kept. It is being written out", "t": 3.0}
	if not deaf: _line.append(q.at)

# ---------------------------------------------------------------- how it stands

static func _p(v: Vector3) -> Array: return [snappedf(v.x, 0.01), snappedf(v.y, 0.01), snappedf(v.z, 0.01)]

## The whole of it at one moment, in plain data: enough to stand there again (sh tools/run.sh at=x,z yaw=a).
static func _state(short := false) -> Dictionary:
	var h: Hero = Main.it.hero
	var v: View = Main.it.view
	var near := []
	for b in Mobs.list: if b.far(Combat.hero) < 40.0: near.append([snappedf(b.far(Combat.hero), 0.1), b.name + (" (dead)" if b.dead else ""), _p(b.at), roundi(b.hp)])
	near.sort_custom(func(a: Array, c: Array) -> bool: return a[0] < c[0])
	var d := {"p": _p(h.at), "yaw": snappedf(h.yaw, 0.001), "eye": [snappedf(v.yaw, 0.001), snappedf(v.pitch, 0.001), snappedf(v.want, 0.01)], "doing": str(h.one.get("name", "")), "board": Ui.panel, "place": Ui.where(), "near": near.slice(0, 14)}
	if more.is_valid(): d.merge(more.call(), true)
	if short: return d
	d.merge({"when": Time.get_datetime_string_from_system(false, true), "game": Ui.called(), "hour": snappedf(World.clock, 0.01), "who": Sheet.about(), "weapon": str(Sheet.gear.get("weapon", {}).get("id", "")), "hp": roundi(h.hp), "power": roundi(Combat.hero.power), "fps": roundi(Engine.get_frames_per_second()),
		"worst": roundi(_worst), "size": [Main.it.get_window().size.x, Main.it.get_window().size.y], "version": _version(), "trail": _trail.duplicate(), "keys": _keys.duplicate(), "faults": _ear.list.slice(-20) if _ear else []})
	return d

## Which version of the game it is: the commit the folder stands on, or what the export calls itself.
static func _version() -> String:
	var git := _home().path_join(".git")
	var head := FileAccess.get_file_as_string(git.path_join("HEAD")).strip_edges() if FileAccess.file_exists(git.path_join("HEAD")) else ""
	if head == "": return str(ProjectSettings.get_setting("application/config/version", ""))
	if not head.begins_with("ref: "): return head.left(8)
	var loose := git.path_join(head.substr(5))
	return FileAccess.get_file_as_string(loose).left(8) if FileAccess.file_exists(loose) else ""

# ---------------------------------------------------------------- pictures

static func _card() -> RenderingDevice: return RenderingServer.get_rendering_device()

static func _stage() -> void:
	if _glass != null and is_instance_valid(_glass): return
	_glass = SubViewport.new()
	_glass.disable_3d = true
	_glass.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var t := TextureRect.new()
	t.texture = Main.it.get_viewport().get_texture()
	t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_glass.add_child(t)
	Main.it.add_child(_glass)

## A small one: drawn over by the card, and fetched when it is ready, so that no frame waits for it.
static func _little(then: Callable) -> void:
	if _card() == null: return
	_stage()
	var win := Vector2(Main.it.get_window().size)
	if win.y < 1.0: return
	_glass.size = Vector2i(roundi(SMALL * win.x / win.y / 4.0) * 4, SMALL)
	_glass.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	if is_instance_valid(_glass): _fetch(_glass.get_texture(), then)

static func _fetch(t: Texture2D, then: Callable) -> void:
	var rid := RenderingServer.texture_get_rd_texture(t.get_rid())
	if not rid.is_valid(): return
	var f := _card().texture_get_format(rid)
	if f.format != RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM and f.format != RenderingDevice.DATA_FORMAT_R8G8B8A8_SRGB: return
	var q := {"w": int(f.width), "h": int(f.height)}
	_card().texture_get_data_async(rid, 0, func(b: PackedByteArray) -> void:
		q.b = b
		then.call(q))

## The whole picture, as large as the screen.
static func _whole(name_: String, q := now) -> void:
	if _card() == null: return
	_fetch(Main.it.get_viewport().get_texture(), func(p: Dictionary) -> void: _keep(p, name_, q))

static func _keep(p: Dictionary, name_: String, q := now) -> void:
	if q.is_empty() or not p.has("b"): return
	var to: String = q.at.path_join(name_ + ".jpg")
	WorkerThreadPool.add_task(func() -> void:
		var i := Image.create_from_data(p.w, p.h, false, Image.FORMAT_RGBA8, p.b)
		i.convert(Image.FORMAT_RGB8)
		i.save_jpg(to, 0.88))

# ---------------------------------------------------------------- the voice as words

## tools/reports.py writes it out, in a program of its own that gives way to the game. Where there is no Python or no Whisper the voice waits until somebody runs it by hand.
static func _write_out(dt: float) -> void:
	if _writes:
		_writes.t += dt
		if _writes.t < 0.5: return
		_writes.t = 0.0
		if OS.is_process_running(_writes.pid): return
		var d := read(_writes.at)
		_writes = {}
		if d.get("words") == null: return
		var x := str(d.words)
		told = {"x": "Heard: \"%s\"" % (x if x.length() < 170 else x.left(168) + " ...") if x else "Kept, but no words could be made out", "t": 7.0}
		Ui.fresh("reports")
		return
	if _line.is_empty() or now: return
	var by := _home().path_join("tools/reports.py")
	if not FileAccess.file_exists(by) or Main.args.has("nowords"):
		_line.clear()
		return
	var at := ProjectSettings.globalize_path(_line.pop_front())
	for py: String in ["python", "python3"]:
		var pid := OS.create_process(py, [by, "words", at])
		if pid > 0:
			_writes = {"at": at, "pid": pid, "t": 0.0}
			return

# ---------------------------------------------------------------- once a frame

static func start(_main: Main) -> void:
	_glass = null
	_pics.clear()
	_trail.clear()
	if _ear == null:
		_ear = Ear.new()
		OS.add_logger(_ear)
	if not _asked and not Main.args.has("quiet"):      # those of an earlier evening whose voice nobody has written out yet
		for d: Dictionary in all(): if d.get("words") == null and FileAccess.file_exists(folder().path_join(str(d.id)).path_join("voice.wav")): _line.append(folder().path_join(str(d.id)))
	_asked = true

## What he presses is remembered for half a minute or so: often it says what he was about.
static func heard_key(e: InputEvent) -> void:
	if not e.is_pressed() or e.is_echo(): return
	var n := ""
	if e is InputEventKey: n = OS.get_keycode_string(e.physical_keycode)
	elif e is InputEventMouseButton: n = {1: "left", 2: "right", 3: "middle"}.get(e.button_index, "")
	if n == "": return
	_keys.append([snappedf(_clock, 0.01), n])
	if _keys.size() > 40: _keys.pop_front()

static func step(dt: float) -> void:
	_clock += dt
	_worst = maxf(dt * 1000.0, _worst * (1.0 - minf(1.0, dt * 0.2)))
	_since += dt
	var h: Hero = Main.it.hero
	if _since >= 0.25 and h:
		_since = 0.0
		_trail.append([snappedf(_clock, 0.01), snappedf(h.at.x, 0.01), snappedf(h.at.y, 0.01), snappedf(h.at.z, 0.01), snappedf(h.yaw, 0.01), snappedf(Main.it.view.yaw, 0.01), roundi(h.hp), roundi(dt * 1000.0)])
		if _trail.size() > TRAIL: _trail.pop_front()
	if told:
		told.t -= dt
		if told.t <= 0.0: told = {}
	if _open: _hear(dt)
	if now:
		now.t += dt
		now.pic += dt
		if now.pic >= MEANWHILE:
			now.pic = 0.0
			now.n += 1
			var q := now
			var n: int = now.n
			_little(func(p: Dictionary) -> void: _keep(p, "while_%02d" % n, q))
		if now.t > LONG: _end()
	elif not Main.args.has("quiet") or feeds:
		_next -= dt
		if _next <= 0.0:
			_next = 1.0
			_little(func(p: Dictionary) -> void:
				if now: return
				_pics.append(p)
				if _pics.size() > BEFORE: _pics.pop_front())
	_write_out(dt)

## What the glass shows of it, high in the middle: that he is heard, and how loud; afterwards what was heard. hud.gd draws it over everything.
static func draw(c: CanvasItem, wide: float) -> void:
	if now:
		var deaf: bool = now.t > 3.0 and now.loud < DEAF
		var say := "It hears nothing: Settings, Reports" if deaf else "Press it again to end" if Ui.touching else "%s ends it" % Ui.key_of("report")
		var w := 112.0 + UiLook.wide(say, 17)
		var r := Rect2((wide - w) * 0.5, 12.0, w, 38.0)
		UiLook.lay(c, "plate", r)
		var at := r.position + Vector2(22.0, 19.0)
		c.draw_circle(at, 6.0 + 9.0 * clampf(sqrt(level) * 1.25, 0.0, 1.0), Color(0.86, 0.23, 0.16, 0.30), true, -1.0, true)      # as the ear takes it
		c.draw_circle(at, 6.0, Color(0.90, 0.26, 0.18), true, -1.0, true)
		UiLook.write(c, "%d:%02d" % [int(now.t) / 60, int(now.t) % 60], at + Vector2(18.0, 6.0), 17, UiLook.hue("hud"), UiLook.strong)
		UiLook.write(c, say, at + Vector2(64.0, 6.0), 17, UiLook.hue("bad" if deaf else "hud"))
	elif told:
		var a := clampf(float(told.t) * 2.0, 0.0, 1.0)
		var l := UiLook.broken(told.x, minf(660.0, wide - 60.0), 17)
		var w := 0.0
		for q in l: w = maxf(w, UiLook.wide(q, 17))
		var r := Rect2((wide - w - 36.0) * 0.5, 12.0, w + 36.0, l.size() * 23.0 + 14.0)
		UiLook.lay(c, "plate", r, a)
		for i in l.size(): UiLook.write(c, l[i], Vector2(wide * 0.5, r.position.y + 23.0 + i * 23.0), 17, UiLook.hue("hud", a), null, 0.5)
