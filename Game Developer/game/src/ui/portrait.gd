class_name UiPortrait
extends SubViewport
## A face for a frame: whoever stands behind a Unit, looked at from before its head by an eye that sees nothing but it. Taken once when it changes, not every frame. Owner: Glenn.

var layer := 1 << 16
var unit_: Unit
var _node: Node3D
var _cam := Camera3D.new()
var _wait := 0
var _again := 0.0

func _init(layer_: int) -> void:
	layer = layer_
	size = Vector2i(192, 192)
	transparent_bg = true
	msaa_3d = Viewport.MSAA_4X
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	_cam.fov = 24.0
	_cam.near = 0.05
	_cam.far = 60.0
	_cam.cull_mask = layer
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.86, 0.88, 1.0)
	e.ambient_light_energy = 1.7
	_cam.environment = e
	_cam.compositor = Compositor.new()
	add_child(_cam)

## of: whose face. anew: taken again though it is the same one (he has put on another helmet).
func take(of: Unit, anew := false) -> void:
	var n: Node3D = of.node if of and is_instance_valid(of.node) else null
	if n == _node and not anew: return
	if is_instance_valid(_node): for m: VisualInstance3D in _node.find_children("*", "VisualInstance3D", true, false): m.layers &= ~layer
	_node = n
	unit_ = of
	_wait = 2 if n else 0

func there() -> bool: return is_instance_valid(_node)

func tick(dt: float) -> void:
	if not is_instance_valid(_node): return
	if _wait == 0:
		_again += dt
		if _again > 2.0:      # it moves: a new look now and then
			_again = 0.0
			_wait = 1
		return
	_wait -= 1
	if _wait > 0: return
	world_3d = get_parent().get_viewport().find_world_3d()
	for m: VisualInstance3D in _node.find_children("*", "VisualInstance3D", true, false): if not m is Light3D: m.layers |= layer
	var tall := maxf(0.4, unit_.tall)
	var man := tall > 1.4 and unit_.r < 0.75
	var wide := tall * 0.155 if man else maxf(tall, unit_.r * 2.0) * 0.62
	var mid := unit_.at + Vector3(0, tall * (0.905 if man else 0.55), 0)
	var far := wide / tan(deg_to_rad(_cam.fov * 0.5))
	var a := unit_.yaw + (0.38 if layer == 1 << 16 else -0.38)
	_cam.look_at_from_position(mid + Vector3(sin(a) * far, wide * 0.18, cos(a) * far), mid)
	render_target_update_mode = SubViewport.UPDATE_ONCE
