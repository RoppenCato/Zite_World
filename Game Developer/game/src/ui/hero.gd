class_name UiHero
extends SubViewportContainer
## Himself, as he stands now, cut out of the world: a second eye that sees nothing but him. Draw it to turn him.

const LAYER := 1 << 17
var _cam: Camera3D
var _port: SubViewport
var _turn := 0.35
var _held := false

func _init() -> void:
	stretch = true
	custom_minimum_size = Vector2(170, 300)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var soft := GradientTexture2D.new()      # soft light on the board behind him, and what he stands on
	soft.fill = GradientTexture2D.FILL_RADIAL
	soft.fill_from = Vector2(0.5, 0.5)
	soft.fill_to = Vector2(0.5, 0.0)
	soft.gradient = Gradient.new()
	soft.gradient.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CUBIC
	soft.gradient.set_color(0, Color.WHITE)
	soft.gradient.set_color(1, Color(1, 1, 1, 0))
	var glow := Control.new()
	glow.show_behind_parent = true
	glow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	glow.set_anchors_preset(Control.PRESET_FULL_RECT)
	glow.draw.connect(func() -> void:
		var r := Rect2(Vector2.ZERO, glow.size)
		glow.draw_texture_rect(soft, Rect2(r.position + r.size * Vector2(-0.35, -0.12), r.size * Vector2(1.7, 1.15)), false, UiLook.hue("hud", 0.24))
		glow.draw_texture_rect(soft, Rect2(r.size * Vector2(0.12, 0.86), r.size * Vector2(0.76, 0.14)), false, Color(0, 0, 0, 0.55)))
	add_child(glow)
	_port = SubViewport.new()
	_port.transparent_bg = true
	_port.msaa_3d = Viewport.MSAA_4X
	_port.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	add_child(_port)
	_cam = Camera3D.new()
	_cam.fov = 26.0
	_cam.near = 0.3
	_cam.far = 12.0
	_cam.cull_mask = LAYER
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.75, 0.78, 0.85)
	e.ambient_light_energy = 0.8
	_cam.environment = e
	_cam.compositor = Compositor.new()      # an empty one: the world's drawn line is laid over the whole picture and would fill what is clear
	_port.add_child(_cam)

func _process(_dt: float) -> void:
	if not is_visible_in_tree() or Main.it == null or Main.it.hero == null: return
	var h := Main.it.hero
	_port.world_3d = get_viewport().find_world_3d()
	for m in h.find_children("*", "VisualInstance3D", true, false): (m as VisualInstance3D).layers |= LAYER
	var a := h.yaw + _turn
	_cam.look_at_from_position(Vector3(h.at.x + sin(a) * 4.7, h.at.y + 1.15, h.at.z + cos(a) * 4.7), h.at + Vector3(0, 0.95, 0))

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT: _held = e.pressed
	elif e is InputEventMouseMotion and _held: _turn -= e.relative.x * 0.012
