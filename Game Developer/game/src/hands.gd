class_name Hands
extends RefCounted
## What the player wants this frame, whoever asks for it: keys and mouse, a gamepad, a finger on glass, or a test. The hero, the fight and the eye read these fields and nothing else. Owner: Neil.
##
## The mouse pointer is free. A click of the left button chooses, one of the right button on a foe begins his attack on it as well (Robin, 2026-12-31); on people and things both do the same. Held and drawn the right one
## turns the eye and him with it, the left one or the wheel the eye alone, and he keeps his way. Both held: he runs where the eye looks. While it turns the eye the pointer is hidden, and it comes back on the same pixel.
## **A new key:** a row in KEYS, a field here, and whoever does something with it. Keys are the player's to change (Save.settings.keys, Ui.bind); the bars' keys are the glass's (bar_1 .. bar2_12).
## A deed done once (jump, dodge, use, next, nearest) stays true until it was read; anything may set a field by itself: `Main.it.hands.jump = true`.

## name: [keys, mouse button, gamepad button, gamepad axis (as [axis, way])]
const KEYS := {
	"forward": [[KEY_W, KEY_UP], 0, -1, [JOY_AXIS_LEFT_Y, -1.0]], "back": [[KEY_S, KEY_DOWN], 0, -1, [JOY_AXIS_LEFT_Y, 1.0]],
	"left": [[KEY_A, KEY_LEFT], 0, -1, [JOY_AXIS_LEFT_X, -1.0]], "right": [[KEY_D, KEY_RIGHT], 0, -1, [JOY_AXIS_LEFT_X, 1.0]],
	"look_left": [[], 0, -1, [JOY_AXIS_RIGHT_X, -1.0]], "look_right": [[], 0, -1, [JOY_AXIS_RIGHT_X, 1.0]],
	"look_up": [[], 0, -1, [JOY_AXIS_RIGHT_Y, -1.0]], "look_down": [[], 0, -1, [JOY_AXIS_RIGHT_Y, 1.0]],
	"jump": [[KEY_SPACE], 0, JOY_BUTTON_A, null], "dodge": [[KEY_Q], 0, JOY_BUTTON_B, null], "use": [[KEY_E], 0, JOY_BUTTON_Y, null],
	"next": [[KEY_TAB], 0, JOY_BUTTON_RIGHT_SHOULDER, null], "attack": [[KEY_F], 0, JOY_BUTTON_X, null], "autorun": [[KEY_R], MOUSE_BUTTON_XBUTTON1, JOY_BUTTON_LEFT_STICK, null],
	"dive": [[KEY_CTRL], 0, JOY_BUTTON_RIGHT_STICK, null],
	"mount": [[KEY_Z], 0, -1, null], "sit": [[KEY_X], 0, -1, null], "home": [[KEY_H], 0, -1, null],
	"nearer": [[], MOUSE_BUTTON_WHEEL_UP, -1, null], "farther": [[], MOUSE_BUTTON_WHEEL_DOWN, -1, null]}
const STICK := 3.4           ## radians a second the right stick turns the eye, pushed all the way
const CLICK := 0.24          ## held longer than this the right button steers
const SLACK := 7.0           ## drawn farther than so many pixels a button turns the eye
const STILL := 0.4           ## let go sooner than this, and not drawn, it was a click
const QUICK := 14.0          ## and one let go within CLICK may have been drawn so far: a quick hand never quite rests
const JUMP := 300.0          ## so many pixels in the first frames after a press nobody draws: it is the pointer being caught, not a hand

var run := Vector2.ZERO      ## the way he wants to go: x to the right, y forward, no longer than 1; less than half: he walks
var turn := Vector2.ZERO     ## how far the eye is turned this frame, in radians: x to the right, y down
var steer := false           ## the right button is held: he faces where the eye looks
var look := false            ## the wheel is held, or the left button and drawn: only the eye turns
var autorun := false         ## he runs by himself until told otherwise
var up := false              ## in the water: these two as long as they are held
var down := false
var jump := false            ## these: once, until read
var dodge := false
var use := false
var next := false            ## the next enemy
var nearest := false         ## his attack on or off; nobody chosen: at the nearest
var click: Variant = null    ## where on the glass (Vector2, as the glass counts) the left button was clicked, or null
var click_right: Variant = null
var mouse := Vector2.ZERO    ## where the pointer is, or was as it was hidden

# ---- for others to read
var pad := false             ## the last thing touched was a gamepad: say its buttons and not the keys

var pointer := Pointer.new() ## the computer's own; a test puts another here
var _down := [0.0, 0.0, 0.0]      ## how long the left button, the right one and the wheel have been held; 0: up
var _drawn := [0.0, 0.0, 0.0]     ## and how far drawn since
var _hid := false            ## the pointer is away while it turns the eye
var _caught := false         ## and held by the computer: as soon as the press is no mere click any more
var _new := 3                ## frames since it was caught or let go again, up to 3: what the computer still says of its place then is not so
var _from := Vector2.ZERO    ## where the left button went down
var _looks := false          ## and it turns the eye now
var _laid := false            ## or it has set down what he was aiming, and does nothing more
var _tied := false

## The computer's pointer; `tried`: a test's, that only remembers what it was told. Hidden first and caught then, let go first and shown then: so it is never seen in the middle of the glass, where the computer keeps it meanwhile (Robin: "like it teleports").
class Pointer:
	var tried := false
	func hide() -> void: Input.mouse_mode = Input.MOUSE_MODE_HIDDEN
	func away() -> void: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	func back(px: Vector2i) -> void:      # in the window's own pixels, not as the glass counts
		Input.mouse_mode = Input.MOUSE_MODE_HIDDEN
		Input.warp_mouse(Vector2(px))
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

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
	if not _tied:
		_tied = true
		Main.it.get_window().focus_exited.connect(_let_go)
	if Ui.pauses():
		drop()
		return
	_new = mini(3, _new + 1)
	for i in 3:
		if _down[i] <= 0.0: continue
		_down[i] += dt
		if not Input.is_mouse_button_pressed(BUTTONS[i]): _button(i, false, mouse)      # it was let go over a board, and nobody said so
		elif i > 0 and _down[i] > CLICK: _catch()
	# a board may lie open: he runs on (Robin). Only a field one writes in takes the keys
	var writes := _writes()
	run = Vector2.ZERO if writes else Input.get_vector("left", "right", "back", "forward")
	if run.length() > 0.98: run = run.normalized()
	up = not writes and Input.is_action_pressed("jump")
	down = not writes and Input.is_action_pressed("dive")
	look = _down[2] > 0.0 or _looks
	if run.y < -0.1 or run.y > 0.1 and Input.is_action_just_pressed("forward"): autorun = false
	if autorun or _both() and run.y > -0.1: run = Vector2(run.x, 1.0).normalized()
	steer = _down[1] > 0.0 and (_down[1] > CLICK or _drawn[1] > SLACK or run != Vector2.ZERO)
	var s := Input.get_vector("look_left", "look_right", "look_up", "look_down")
	turn += s * s.length() * STICK * dt * Vector2(1.0, 0.7)

const BUTTONS: Array[MouseButton] = [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]

func _both() -> bool: return _down[0] > 0.0 and _down[1] > 0.0 and not _laid

## A button that went down in the world is still held: what it does belongs to him, whatever board lies under the hidden pointer.
func holds() -> bool: return _down[0] > 0.0 or _down[1] > 0.0 or _down[2] > 0.0

static func _writes() -> bool:
	var c := Main.it.get_viewport().gui_get_focus_owner()
	return (c is LineEdit or c is TextEdit) and c.is_visible_in_tree()

func event(e: InputEvent) -> void:
	if e is InputEventJoypadButton or e is InputEventJoypadMotion and absf(e.axis_value) > 0.4: pad = true
	elif e is InputEventKey or e is InputEventMouse: pad = false
	if e is InputEventMouseMotion:
		if _hid and _new < 3 and e.screen_relative.length() > JUMP: return
		for i in 3: if _down[i] > 0.0: _drawn[i] += e.screen_relative.length()
		if not _hid:
			if _laid or _drawn[0] <= SLACK or _down[0] <= 0.0:
				if _new >= 3: mouse = e.position
				return
			mouse = _from      # it comes back to where it was pressed
			_looks = true
			_hide(true)
		turn += Ui.aimed(e.screen_relative)
		if _looks or maxf(_drawn[1], _drawn[2]) > SLACK: _catch()
		return
	if e is InputEventMouseButton and e.button_index in BUTTONS:
		_button(BUTTONS.find(e.button_index), e.pressed, e.position)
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
		if not _hid and _new >= 3: mouse = at
		_down[i] = 0.001
		_drawn[i] = 0.0
		if i == 0:
			_from = mouse
			_laid = Combat.aiming() != ""      # a spell's place is set down with the press
			if _laid: click = mouse
		if _both():      # together they are no click any more: he runs
			_drawn[0] = INF
			_drawn[1] = INF
			_looks = true
			autorun = false
		_hide(_turns())
		return
	if _down[i] <= 0.0: return      # it went down on a board
	if _down[i] <= CLICK and _drawn[i] <= QUICK or _down[i] <= STILL and _drawn[i] <= SLACK:
		if i == 1: click_right = mouse
		elif i == 0 and not _laid: click = _from
	_down[i] = 0.0
	if i == 0:
		_looks = false
		_laid = false
	_hide(_turns())

func _turns() -> bool: return _down[1] > 0.0 or _down[2] > 0.0 or _looks

## While a button turns the eye the pointer is hidden, from the press of the right one or the wheel on, and held; then it stands on the same pixel. `mouse` is as the glass counts, which on a large screen is not in pixels: 1.6 of them to one at 3440 by 1440.
## A mere click never has it caught: its place stays true, and the next click may follow in the next frame.
func _hide(on: bool) -> void:
	if on == _hid: return
	_hid = on
	if _caught: _new = 0
	_caught = false
	if not _real(): return
	if on: pointer.hide()
	else: pointer.back(Vector2i((Main.it.get_viewport().get_final_transform() * mouse).round()))

func _catch() -> void:
	if _caught or not _hid: return
	_caught = true
	_new = 0
	if _real(): pointer.away()

func _real() -> bool: return pointer.tried or not Main.args.has("quiet") and DisplayServer.get_name() != "headless"

## The window went from under him: nothing is held any more.
func _let_go() -> void:
	_down = [0.0, 0.0, 0.0]
	_looks = false
	_laid = false
	steer = false
	look = false
	_hide(false)

## For fingers on the glass: "strike" turns his attack on or off, "use" speaks or takes.
func press(n: String) -> void:
	if n == "strike": nearest = true
	elif n == "use": use = true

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
	autorun = false
	up = false
	down = false
	jump = false
	dodge = false
	once()
	_let_go()
