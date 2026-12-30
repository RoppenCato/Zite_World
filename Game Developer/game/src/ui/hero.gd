class_name UiHero
extends SubViewportContainer
## A hero in 3D on the glass; draw him to turn him. Owner: Glenn.
##   UiHero.new()              himself as he stands in the world now: a second eye that sees nothing but him
##   UiHero.new("magician", look)      one that is being made, in a small world of his own;  show_look(cls, look) dresses him anew

const LAYER := 1 << 17

var turn := 0.35
var far := 4.7
var mid := 0.98
var _cam: Camera3D
var _port: SubViewport
var _held := false
var _whole := [4.7, 0.98]          ## how he stands whole in the frame: as far as one goes back
var _own: Fig
var _stand: Node3D
var _lamps: Array[OmniLight3D] = []

func _init(cls := "", look := {}) -> void:
	stretch = true
	custom_minimum_size = Vector2(170, 300)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mouse_default_cursor_shape = Control.CURSOR_MOVE
	_port = SubViewport.new()
	_port.transparent_bg = true
	_port.msaa_3d = Viewport.MSAA_4X
	_port.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	add_child(_port)
	_cam = Camera3D.new()
	_cam.fov = 26.0
	_cam.near = 0.3
	_cam.far = 14.0
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.72, 0.76, 0.95)
	e.ambient_light_energy = 0.75
	_cam.environment = e
	_cam.compositor = Compositor.new()      # an empty one: the world's drawn line is laid over the whole picture and would fill what is clear
	_port.add_child(_cam)
	if cls:
		_port.own_world_3d = true
		_light(Vector3(1.6, 2.9, 3.2), Color("fff0dc"), 0.66)      # from before him and a little over him: no half of a face lies in the dark
		_light(Vector3(-2.6, 1.7, 2.4), Color("ffdccb"), 0.26)
		_light(Vector3(-1.4, 2.8, -2.8), Color("8fb4ff"), 0.7)
		_light(Vector3(2.2, 1.6, -2.2), Color("7fe8e0"), 0.4)
		_stand = Node3D.new()
		_port.add_child(_stand)
		show_look(cls, look)
	else:
		_cam.cull_mask = LAYER
		e.ambient_light_energy = 1.35      # whatever the hour and the shade he stands in
		far = 5.5                          # room for a staff over his head
		mid = 1.14
		for q: Array in [[Color("fff0dc"), 0.8], [Color("ffdccb"), 0.3], [Color("8fb4ff"), 0.6]]: _lamps.append(_light(Vector3.ZERO, q[0], q[1]))      # three lamps that go with this eye and fall on nobody but him, while the page is open
		for l in _lamps:
			l.light_cull_mask = LAYER
			l.layers = LAYER      # this eye sees one layer only, and that goes for lamps too: the sun does not shine here
	_whole = [far, mid]

func _light(at: Vector3, c: Color, much: float) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.position = at
	l.omni_range = 40.0
	l.omni_attenuation = 0.0
	l.light_color = c
	l.light_energy = much
	_port.add_child(l)
	return l

## items: what he wears and holds; none: the first things of his class.
func show_look(cls: String, look: Dictionary, items := []) -> void:
	if _own: _own.queue_free()
	_own = UiLooks.figure(cls, look, items)
	_stand.add_child(_own)
	_own.play("ready_staff" if cls == "magician" and _own.has_clip("ready_staff") else "idle", 1.0, 0.0)

func shows(on: bool) -> void: if _stand: _stand.visible = on

func _process(dt: float) -> void:
	for l in _lamps: l.visible = is_visible_in_tree()
	if not is_visible_in_tree(): return
	var at := Vector3.ZERO
	var yaw := 0.0
	if _own:
		_own.tick(dt)
	else:
		if Main.it == null or Main.it.hero == null: return
		var h := Main.it.hero
		_port.world_3d = get_viewport().find_world_3d()
		for m in h.find_children("*", "VisualInstance3D", true, false): if not m is Light3D: (m as VisualInstance3D).layers |= LAYER
		at = h.at
		yaw = h.yaw
	var a := yaw + turn
	for i in _lamps.size(): _lamps[i].global_position = at + Vector3(sin(a + [0.5, -0.8, 2.7][i]) * 3.4, [2.9, 1.7, 2.8][i], cos(a + [0.5, -0.8, 2.7][i]) * 3.4)
	_cam.look_at_from_position(at + Vector3(sin(a) * far, mid + 0.22, cos(a) * far), at + Vector3(0, mid, 0))

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT: _held = e.pressed
		elif e.button_index == MOUSE_BUTTON_WHEEL_UP: _zoom(-1.0)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN: _zoom(1.0)
		accept_event()
	elif e is InputEventMouseMotion and _held: turn -= e.relative.x * 0.012

## Nearer: his face.
func _zoom(by: float) -> void:
	far = clampf(far + by * 0.45, 1.9, _whole[0])
	mid = lerpf(1.52, _whole[1], (far - 1.9) / (_whole[0] - 1.9))
