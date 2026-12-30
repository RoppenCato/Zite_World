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
		_light(Vector3(-42, -38, 0), Color("fff0d8"), 1.25)
		_light(Vector3(-20, 150, 0), Color("7fa8ff"), 0.9)
		_light(Vector3(18, 60, 0), Color("4fe0d8"), 0.35)
		_stand = Node3D.new()
		_port.add_child(_stand)
		show_look(cls, look)
	else:
		_cam.cull_mask = LAYER
		e.ambient_light_energy = 1.35      # whatever the hour and the shade he stands in
		far = 5.5                          # room for a staff over his head
		mid = 1.14
	_whole = [far, mid]

func _light(deg: Vector3, c: Color, much: float) -> void:
	var l := DirectionalLight3D.new()
	l.rotation_degrees = deg
	l.light_color = c
	l.light_energy = much
	_port.add_child(l)

func show_look(cls: String, look: Dictionary) -> void:
	if _own: _own.queue_free()
	_own = UiLooks.figure(cls, look)
	_stand.add_child(_own)
	_own.play("ready_staff" if cls == "magician" and _own.has_clip("ready_staff") else "idle", 1.0, 0.0)

func _process(dt: float) -> void:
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
