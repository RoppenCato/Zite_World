class_name Hands
extends RefCounted
## What the player wants this frame, whoever asks for it: keys and mouse, a gamepad, a finger on glass, or a test. The hero, the fight and the eye read these fields and nothing else. Owner: Neil.
##
## The mouse pointer is free. The left button held and drawn turns the eye alone, the right button held and drawn turns the eye and him with it, both held run him forward; while it turns the pointer is
## hidden and comes back where it was. A short press is a click: the left chooses, the right attacks. The wheel brings the eye nearer or farther off.
## **A new key:** a row in KEYS, a field here, and whoever does something with it. Keys are the player's to change (Save.settings.keys, Ui.bind); the bars' keys are the glass's (bar_1 .. bar2_12).
## A deed done once (jump, dodge, use, next, nearest) stays true until it was read; anything may set a field by itself: `Main.it.hands.jump = true`.

## name: [keys, mouse button, gamepad button, gamepad axis (as [axis, way])]
const KEYS := {
	"forward": [[KEY_W, KEY_UP], 0, -1, [JOY_AXIS_LEFT_Y, -1.0]], "back": [[KEY_S, KEY_DOWN], 0, -1, [JOY_AXIS_LEFT_Y, 1.0]],
	"left": [[KEY_A, KEY_LEFT], 0, -1, [JOY_AXIS_LEFT_X, -1.0]], "right": [[KEY_D, KEY_RIGHT], 0, -1, [JOY_AXIS_LEFT_X, 1.0]],
	"look_left": [[], 0, -1, [JOY_AXIS_RIGHT_X, -1.0]], "look_right": [[], 0, -1, [JOY_AXIS_RIGHT_X, 1.0]],
	"look_up": [[], 0, -1, [JOY_AXIS_RIGHT_Y, -1.0]], "look_down": [[], 0, -1, [JOY_AXIS_RIGHT_Y, 1.0]],
	"jump": [[KEY_SPACE], 0, JOY_BUTTON_A, null], "dodge": [[KEY_Q], 0, JOY_BUTTON_B, null], "use": [[KEY_E], 0, JOY_BUTTON_Y, null],
	"next": [[KEY_TAB], 0, JOY_BUTTON_RIGHT_SHOULDER, null], "attack": [[KEY_F], 0, JOY_BUTTON_X, null], "autorun": [[KEY_R], 0, JOY_BUTTON_LEFT_STICK, null],
	"dive": [[KEY_CTRL], 0, JOY_BUTTON_RIGHT_STICK, null],
	"mount": [[KEY_Z], 0, -1, null], "sit": [[KEY_X], 0, -1, null], "home": [[KEY_H], 0, -1, null],
	"nearer": [[], MOUSE_BUTTON_WHEEL_UP, -1, null], "farther": [[], MOUSE_BUTTON_WHEEL_DOWN, -1, null]}
const STICK := 3.4           ## radians a second the right stick turns the eye, pushed all the way
const CLICK := 0.24          ## a button let go sooner than this, and drawn less than SLACK pixels, was a click
const SLACK := 7.0

var run := Vector2.ZERO      ## the way he wants to go: x to the right, y forward, no longer than 1; less than half: he walks
var turn := Vector2.ZERO     ## how far the eye is turned this frame, in radians: x to the right, y down
var steer := false           ## the right button is held: he faces where the eye looks
var look := false            ## the left one: only the eye turns
var autorun := false         ## he runs by himself until told otherwise
var up := false              ## in the water: these two as long as they are held
var down := false
var jump := false            ## these: once, until read
var dodge := false
var use := false
var next := false            ## the next enemy
var nearest := false         ## the nearest, and at him
var click: Variant = null    ## where on the glass (Vector2, pixels) the left button was clicked, or null
var click_right: Variant = null
var mouse := Vector2.ZERO    ## where the pointer is

# ---- for others to read
var pad := false             ## the last thing touched was a gamepad: say its buttons and not the keys

var _down := [0.0, 0.0]      ## how long the left and the right button have been held; 0: up
var _drawn := [0.0, 0.0]     ## and how far drawn since
var _hid := false            ## the pointer is away while it turns the eye
var _was := Vector2.ZERO
var _both := false

func _init() -> void:
	Ui.words_for.dive = "Dive"
	for n: String in KEYS:
		if InputMap.has_action(n): continue
		InputMap.add_action(n, 0.18 if n.begins_with("look") else 0.24)
		var K: Array = KEYS[n]
		for c: int in K[0]:
			var e := InputEventKey.new()
			e.physical_keycode = c as Key
			InputMap.action_add_event(n, e)
		if K[1]:
			var e := InputEventMouseButton.new()
			e.button_index = K[1]
			InputMap.action_add_event(n, e)
		if K[2] >= 0:
			var e := InputEventJoypadButton.new()
			e.button_index = K[2]
			InputMap.action_add_event(n, e)
		if K[3] != null:
			var e := InputEventJoypadMotion.new()
			e.axis = K[3][0]
			e.axis_value = K[3][1]
			InputMap.action_add_event(n, e)

## What is held, read once a frame from the real keys. A test that sets the fields itself never calls this.
func read(dt: float) -> void:
	if Ui.pauses():
		drop()
		return
	run = Input.get_vector("left", "right", "back", "forward")
	if run.length() > 0.98: run = run.normalized()
	for i in 2: if _down[i] > 0.0: _down[i] += dt
	up = Input.is_action_pressed("jump")
	down = Input.is_action_pressed("dive")
	look = _down[0] > 0.0
	steer = _down[1] > 0.0 and (_down[1] > CLICK or _drawn[1] > SLACK)
	var both: bool = _down[0] > 0.0 and _down[1] > 0.0
	if both: run.y = 1.0
	if both or run.y < -0.1 or run.y > 0.1 and not _both and Input.is_action_just_pressed("forward"): autorun = false
	_both = both
	if autorun: run = Vector2(run.x, 1.0).normalized()
	var s := Input.get_vector("look_left", "look_right", "look_up", "look_down")
	turn += s * s.length() * STICK * dt * Vector2(1.0, 0.7)
	_hide((look and (_drawn[0] > SLACK)) or steer)

func event(e: InputEvent) -> void:
	if e is InputEventJoypadButton or e is InputEventJoypadMotion and absf(e.axis_value) > 0.4: pad = true
	elif e is InputEventKey or e is InputEventMouse: pad = false
	if e is InputEventMouseMotion:
		if not _hid: mouse = e.position
		if _down[0] <= 0.0 and _down[1] <= 0.0: return
		for i in 2: if _down[i] > 0.0: _drawn[i] += e.screen_relative.length()
		if maxf(_drawn[0] if _down[0] > 0.0 else 0.0, _drawn[1] if _down[1] > 0.0 else 0.0) > SLACK: turn += Ui.aimed(e.screen_relative)
		return
	if e is InputEventMouseButton and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		_button(0 if e.button_index == MOUSE_BUTTON_LEFT else 1, e.pressed, e.position)
		return
	if e.is_echo(): return
	for q: Array in [["jump", "jump"], ["dodge", "dodge"], ["use", "use"], ["next", "next"], ["attack", "nearest"]]: if e.is_action_pressed(q[0], false, true): set(q[1], true)
	if e.is_action_pressed("autorun", false, true): autorun = not autorun
	if e.is_action_pressed("sit", false, true): Hero.it.sit(not Hero.it.sits())
	if e.is_action_pressed("mount", false, true): Extras.mount_key()
	if e.is_action_pressed("home", false, true): Combat.use("home")
	if e.is_action_pressed("nearer"): Main.it.view.zoom(0.88)
	if e.is_action_pressed("farther"): Main.it.view.zoom(1.13)

func _button(i: int, on: bool, at: Vector2) -> void:
	if on:
		if not _hid: mouse = at
		_down[i] = 0.001
		_drawn[i] = 0.0
		return
	if _down[i] <= 0.0: return      # it went down on a board
	if _down[i] <= CLICK and _drawn[i] <= SLACK and _down[1 - i] <= 0.0:
		if i == 0: click = mouse
		else: click_right = mouse
	_down[i] = 0.0

## While it turns the eye the pointer is hidden and held; then it stands where it was.
func _hide(on: bool) -> void:
	if on == _hid: return
	_hid = on
	if Main.args.has("quiet") or DisplayServer.get_name() == "headless": return
	if on:
		_was = mouse
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	else:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		Input.warp_mouse(_was)
		mouse = _was

## For fingers on the glass: "strike" goes at the nearest enemy, "use" speaks or takes.
func press(n: String) -> void:
	if n == "strike": nearest = true
	elif n == "use": use = true
func release(_n: String) -> void: pass

## What was asked once has been read (Does._hands).
func once() -> void:
	use = false
	next = false
	nearest = false
	click = null
	click_right = null

## The frame is over: what was turned is turned.
func done() -> void: turn = Vector2.ZERO

## Everything let go: a board is opened, he falls.
func drop() -> void:
	run = Vector2.ZERO
	turn = Vector2.ZERO
	_down = [0.0, 0.0]
	steer = false
	look = false
	autorun = false
	up = false
	down = false
	jump = false
	dodge = false
	once()
	_hide(false)
