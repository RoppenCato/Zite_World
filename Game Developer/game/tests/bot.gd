class_name Bot
extends Node
## Plays the game as a player does: his keys, mouse and fingers as real events, time moved by hand and as fast as the computer can. A test is a script beside this one that extends Bot and has `play()`:
##
##     extends Bot
##     ## ALL a word on what it tries          (a second line that begins so: tools/all.sh runs it with the others)
##     func play() -> void:
##         await tp(0, 0)
##         key(KEY_W); await secs(2.0); key(KEY_W, false)
##         want(hero().at.length() > 6.0, "he runs")
##         await pic("here")
##
## Run: sh tools/play.sh walk C:/folder        It prints with the game's own minutes; a line with !! is a fault, a script error anywhere is one too, and the last line is BOT: with how many.
##
##   step(n) secs(s) until(func, most)       the game goes on so many frames of 1/30 s
##   key(KEY_W, down) tap(KEY_E) act("jump") hold("strike") let("strike")       real keys; an act by its name, on whatever key or button it lies
##   mouse(at) click(at) press_on("Settings") drag(from, to)      on the boards, in units;  finger(0, at) finger_to(0, at) finger_up(0)
##   tp(x, z, look_x, look_z)  look_at_(x, z)  go(x, z)           put there, turned, or run there by the keys
##   warrior(60) magician(60)                    he is one, of that level, dressed, with all he can know
##   dummy(metres, level)  fight(secs)           a practice dummy before him;  he goes at whoever is near with all on his bar
##   say want pic("name")                                          pic: out=C:/folder says where

const F := 1.0 / 30.0

## Hears every script error, in the game or in the test itself: each is a fault, once for each place.
class Ear extends Logger:
	var heard := {}
	var lock := Mutex.new()
	func _log_error(_f: String, file: String, line: int, code: String, why: String, _e: bool, kind: int, _b: Array[ScriptBacktrace]) -> void:
		if kind != ERROR_TYPE_SCRIPT and kind != ERROR_TYPE_SHADER: return
		lock.lock()
		heard["%s:%d" % [file, line]] = why if why else code
		lock.unlock()

static var ear: Ear
static var faults := 0           ## static: a test that opens a save begins the scene anew, and goes on in the new one
static var leg := 0              ## how many times that has happened

var main: Main
var out := ""
var played := 0.0
var real := false                ## true: every step is drawn (pictures of something that moves)
var _n := 0
var _over := false
var _board := ""

func _ready() -> void:
	main = get_parent()
	out = Main.args.get("out", "")
	if out: DirAccess.make_dir_recursive_absolute(out)
	Main.by_hand = true
	if DisplayServer.get_name() == "headless":      # its window is a few dots wide, and the mouse would find nothing (Dale)
		var z := str(Main.args.get("size", "1600x900")).split("x")
		get_window().size = Vector2i(int(z[0]), int(z[1]))
	seed(int(Main.args.get("seed", "7")))
	if ear == null:
		ear = Ear.new()
		OS.add_logger(ear)
	for i in 3: await get_tree().process_frame
	_guard()
	await play()
	if not is_inside_tree(): return      # the game was opened anew: the test in the new one goes on
	_end()

func play() -> void: pass

## No run hangs: after most=80 seconds of real time (or with twelve faults) it says where he was and ends.
func _guard() -> void:
	var end := Time.get_ticks_msec() + int(float(Main.args.get("most", "80")) * 1000.0)
	while Time.get_ticks_msec() < end and faults < 12:
		await get_tree().process_frame
		if not is_inside_tree(): return
	if _over: return
	say("!! stopped %s, he stood at %.0f, %.0f with the board '%s'" % ["by its faults" if faults >= 12 else "by the clock", hero().at.x, hero().at.z, Ui.panel])
	_end()

func _end() -> void:
	if _over: return
	_over = true
	for k: String in ear.heard: say("!! script error at %s: %s" % [k, ear.heard[k]])
	print("BOT: %s, %.1f minutes of play" % ["%d faults" % faults if faults else "no faults", played / 60.0])
	Save.clean()
	get_tree().quit(1 if faults else 0)

func say(t: String) -> void:
	if t.begins_with("!!"): faults += 1
	print("[%4.1f] %s" % [played / 60.0, t])

func want(ok: bool, t: String) -> bool:
	say(("   ok: " if ok else "!! not so: ") + t)
	return ok

# ---- time ----

signal _never

func step(n := 1) -> void:
	for i in n:
		if not is_inside_tree(): await _never      # the game was opened anew under it: the next one goes on
		Input.flush_buffered_events()
		main.hands.read(F)
		main.step(F)
		played += F
		_n += 1
		if Ui.panel != _board:      # a board has opened: it is laid before anybody presses on it
			_board = Ui.panel
			for j in 4:
				await get_tree().process_frame
				if not is_inside_tree(): await _never
				Ui.step(0.0)
		if real or _n % 30 == 0: await get_tree().process_frame

func secs(s: float) -> void: await step(roundi(s / F))

## Until something is so; false if it has not come about in that time.
func until(c: Callable, most := 10.0) -> bool:
	for i in int(most / F):
		if c.call(): return true
		await step()
	return c.call()

# ---- his hands ----

## What no board has taken comes to the hero, as Main does it when nobody drives.
func _unhandled_input(e: InputEvent) -> void: if not Ui.key(e) and not Ui.pauses(): main.hands.event(e)

func _send(e: InputEvent) -> void:
	if e is InputEventFromWindow: e.window_id = get_window().get_window_id()
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func key(c: int, on := true, shift := false) -> void:
	var e := InputEventKey.new()
	e.shift_pressed = shift
	e.physical_keycode = c as Key
	e.keycode = c as Key
	e.pressed = on
	_send(e)

func tap(c: int) -> void:
	key(c)
	key(c, false)

## The key or button an act lies on.
func hold(name_: String, on := true) -> void:
	for e in InputMap.action_get_events(name_):
		if e is InputEventKey: return key(e.physical_keycode, on, e.shift_pressed)      # the upper bar lies on Shift
		if e is InputEventMouseButton: return button(e.button_index, on)

func let(name_: String) -> void: hold(name_, false)

func act(name_: String) -> void:
	hold(name_)
	hold(name_, false)

func _px(at: Vector2) -> Vector2: return at * Ui.unit

func mouse(at: Vector2, buttons := 0) -> void:
	var e := InputEventMouseMotion.new()
	e.position = _px(at)
	e.global_position = e.position
	e.relative = e.position - _mouse_was
	e.screen_relative = e.relative
	e.button_mask = buttons
	_mouse_was = e.position
	_send(e)

var _mouse_was := Vector2.ZERO

func button(b: int, on := true, at := Vector2(-1, -1)) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = b as MouseButton
	e.pressed = on
	e.position = _px(at) if at.x >= 0.0 else Vector2(get_window().size) * 0.5
	e.global_position = e.position
	_send(e)

func click(at: Vector2, b := MOUSE_BUTTON_LEFT) -> void:
	mouse(at)
	button(b, true, at)
	button(b, false, at)

func drag(from: Vector2, to: Vector2) -> void:
	mouse(from)
	button(MOUSE_BUTTON_LEFT, true, from)
	for i in 6:
		mouse(from.lerp(to, (i + 1) / 6.0), MOUSE_BUTTON_MASK_LEFT)
		await get_tree().process_frame
	button(MOUSE_BUTTON_LEFT, false, to)
	await get_tree().process_frame

## A finger comes down, moves, goes up.
func finger(i: int, at: Vector2, on := true) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i
	e.position = _px(at)
	e.pressed = on
	_finger_was[i] = e.position
	_send(e)

func finger_to(i: int, at: Vector2) -> void:
	var e := InputEventScreenDrag.new()
	e.index = i
	e.position = _px(at)
	e.relative = e.position - _finger_was.get(i, e.position)
	e.screen_relative = e.relative
	_finger_was[i] = e.position
	_send(e)

func finger_up(i: int) -> void: finger(i, _finger_was.get(i, Vector2.ZERO) / Ui.unit, false)

var _finger_was := {}

## Presses what is on a board by what is written on it, with the mouse where it stands (or with a finger).
func press_on(text: String, with_finger := false) -> bool:
	for i in 2: await get_tree().process_frame
	var c := find_words(get_tree().root, text)
	if c == null:
		say("!! nothing on the board '%s' says %s" % [Ui.panel, text])
		return false
	var s := c.get_parent()
	while s and not s is ScrollContainer: s = s.get_parent()
	if s: (s as ScrollContainer).ensure_control_visible(c)
	await get_tree().process_frame
	var at := c.get_global_rect().get_center()
	if with_finger:
		finger(0, at)
		await get_tree().process_frame
		finger(0, at, false)
	else: click(at)
	await get_tree().process_frame
	return true

func find_words(n: Node, text: String) -> Control:
	if n is CanvasItem and not n.is_visible_in_tree(): return null
	if n is Button and str(n.text).begins_with(text) or n is UiKeyRow and n.words == text: return n
	for c in n.get_children():
		var r := find_words(c, text)
		if r: return r
	return null

# ---- where he is and goes ----

func hero() -> Hero: return main.hero

func dist(x: float, z: float) -> float: return Vector2(hero().at.x - x, hero().at.z - z).length()

func look_at_(x: float, z: float) -> void: main.view.yaw = atan2(x - hero().at.x, z - hero().at.z)

func tp(x: float, z: float, fx: Variant = null, fz: Variant = null) -> void:
	var yaw: float = atan2(fx - x, fz - z) if fx != null else hero().yaw
	hero().place(Vector3(x, maxf(World.floor_at(x, z, World.height(x, z) + 1.2), World.water(x, z)), z), yaw)
	main.view.yaw = yaw
	main.view.y = NAN
	await step(6)

## Runs to a place by the keys, round what is in the way. True if he got there.
func go(x: float, z: float, r := 1.2, most := 40.0, stop := Callable()) -> bool:
	var was := 1e9
	var stuck := 0.0
	var side := 1.0
	var t := 0.0
	hold("forward")
	while dist(x, z) > r and t < most:
		look_at_(x, z)
		if stuck > 0.0:
			main.view.yaw += side * 1.25
			stuck -= F
		await step()
		t += F
		if roundi(t / F) % 12 == 0:
			var d := dist(x, z)
			if d > was - 0.35 and stuck <= 0.0:
				stuck = 0.5 + randf() * 1.1
				if randf() < 0.45: side = -side
				if randf() < 0.3: act("jump")
			was = d
		if stop.is_valid() and stop.call(): break
	let("forward")
	await step(2)
	return dist(x, z) <= r

# ---- fighting ----

## He is a warrior or a magician of a level, dressed and with every skill of it. two: with both hands.
func warrior(level := 1, two := true, rarity := "rare") -> void: _be("warrior", level, two, rarity)
func magician(level := 1, two := true, rarity := "rare") -> void: _be("magician", level, two, rarity)
func _be(cls: String, level: int, two: bool, rarity: String) -> void:
	Sheet.make("Wanderer", cls, {})
	Sheet.set_level(level)
	Sheet.outfit(level, rarity, two)
	Sheet.learn_all()
	Combat.hero.hp = Combat.hero.hp_max
	if Combat.hero.power_kind == "mana": Combat.hero.power = Combat.hero.power_max

func dummy(metres := 3.0, level := 0, o := {}) -> Unit:
	var f := Vector3(sin(main.view.yaw), 0, cos(main.view.yaw))
	var p := hero().at + f * metres
	return Combat.dummy(Vector3(p.x, World.floor_at(p.x, p.z, hero().at.y + 2.0), p.z), level if level else Sheet.level, o)

## He fights whoever is near for so long, or until one side is down, with what he has: the first of his skills that is ready, the greatest first. What came of it: {t, hp (his share), fell, used}
func fight(s: float) -> Dictionary:
	var t := 0.0
	var fell := [0]
	var used := {}
	var on_fell := func(u: Unit, _by: Unit) -> void: if u != Combat.hero: fell[0] += 1
	var on_used := func(id: String) -> void: used[id] = int(used.get(id, 0)) + 1
	Bus.it.felled.connect(on_fell)
	Bus.it.used.connect(on_used)
	var all: Array = Sheet.known.keys().filter(func(id: String) -> bool: return Rules.ability(id).kind != "passive" and not id in ["w_attack", "m_wand", "m_crystal_tomb", "m_blink", "m_wellspring"])
	all.sort_custom(func(a: String, b: String) -> bool: return float(Does.num(a).cd) > float(Does.num(b).cd))
	while t < s and not hero().down:
		var to := Combat.target if Combat.target else Combat.nearest(60.0)
		if to == null: break
		Combat.aim_at(to)
		main.view.yaw = lerp_angle(main.view.yaw, atan2(to.at.x - hero().at.x, to.at.z - hero().at.z), 0.4)
		var near := 1.6 if Sheet.cls == "warrior" else 22.0
		var runs := to.far(Combat.hero) > near
		if runs != Input.is_action_pressed("forward"): hold("forward", runs)
		if not runs and not Does.attacking: Combat.attack(true)
		if roundi(t / F) % 6 == 0 and Combat.hero.cast.is_empty():
			for id: String in all:
				var N := Does.num(id)
				if N.kind in ["cast", "channel"] and runs or Combat.hero.has(id) or N.aim == "round" and to.far(Combat.hero) > 4.0: continue
				if Does.soon(id) > 0.0 or Does.why_not(N, to): continue
				if Combat.use(id, to.at if N.aim in ["place", "line"] else null): break
		await step()
		t += F
	let("forward")
	Combat.attack(false)      # it was held; else he would strike at whatever stands before him on his way
	Bus.it.felled.disconnect(on_fell)
	Bus.it.used.disconnect(on_used)
	return {"t": snappedf(t, 0.1), "hp": snappedf(Combat.hero.share(), 0.01), "fell": fell[0], "used": used}

# ---- pictures ----

## The eye stands beside him for the pictures, and not where the player's does: how far round him (radians; 0 before his face), how high over his chest, how far off, and so far before him it looks. []: as ever.
var side := []

func _aside() -> void:
	if side.size() < 3: return
	var a: float = hero().yaw + side[0]
	var at: Vector3 = hero().at + Vector3(0, 1.0, 0) + Vector3(sin(hero().yaw), 0, cos(hero().yaw)) * (side[3] if side.size() > 3 else 0.0)
	var from: Vector3 = at + Vector3(sin(a) * side[2], side[1], cos(a) * side[2])
	View.cam.global_transform = Transform3D(Basis.looking_at(at - from), from)
	View.cam.fov = 40.0
	Fig.look_from(View.cam.global_transform)

func pic(name_: String, half := false) -> void:
	if out == "" or DisplayServer.get_name() == "headless": return      # without a screen there is never a picture: it would wait for ever
	for i in 8:
		await get_tree().process_frame
		Ui.step(0.0)      # the boards take their size once they have been laid
	_aside()
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	if im == null: return
	if half: im.resize(im.get_width() / 2, im.get_height() / 2, Image.INTERPOLATE_LANCZOS)
	im.save_png(out.path_join(name_ + ".png"))
