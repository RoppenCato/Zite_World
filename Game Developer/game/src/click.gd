class_name Click
extends RefCounted
## The other way to play, as in the old role-playing games: the mouse is free, a click on the ground sends him there, a click on a foe sends him to strike it until it is dead, and the right button held
## turns the eye. On when the settings say `click_move` (Save.settings). It only fills Hands, as a key does, so that nothing else in the game knows of it.

const NEAR := 0.35            ## so close to the place he has come
var hands: Hands
var to: Variant = null        ## the place he is on his way to
var mark: Foe = null          ## whom he is after
var _turns := false
var _held := false
var _beat := 0.0

func _init(h: Hands) -> void: hands = h

func on() -> bool: return bool(Save.settings.get("click_move", false))

func drop() -> void:
	to = null
	mark = null
	_held = false

## True when the event was meant for this and nobody else should have it.
func event(e: InputEvent) -> bool:
	if not on(): return false
	if e is InputEventMouseMotion:
		if _turns: return false
		if _held and mark == null: to = ground(e.position)
		return true
	if not e is InputEventMouseButton: return false
	if e.button_index == MOUSE_BUTTON_RIGHT:
		_turns = e.pressed
		return true
	if e.button_index != MOUSE_BUTTON_LEFT: return false
	_held = e.pressed
	if e.pressed:
		mark = foe_at(e.position)
		to = null if mark else ground(e.position)
	return true

func read(dt: float) -> void:
	if not on(): return
	if hands.run != Vector2.ZERO:      # the keys go before the mouse
		to = null
		mark = null
		return
	var h: Hero = Main.it.hero
	if is_instance_valid(mark) and not mark.dead and mark.d < 40.0: to = mark.at
	elif mark:
		mark = null
		to = null
	if to == null: return
	var way := Vector2(to.x - h.at.x, to.z - h.at.z)
	var reach: float = Fight.arm().reach * 0.8 + mark.K.r if mark else NEAR
	_beat -= dt
	if way.length() < reach:
		if mark == null: to = null
		elif _beat <= 0.0:
			_beat = 0.12
			hands.press("strike")
			hands.release("strike")
		return
	way = way.normalized()
	var a := Main.it.view.yaw
	hands.run = Vector2(-way.x * cos(a) + way.y * sin(a), way.x * sin(a) + way.y * cos(a))

## Where on the ground the mouse points.
static func ground(mouse: Vector2) -> Variant:
	var c := View.cam
	var o := c.project_ray_origin(mouse)
	var d := c.project_ray_normal(mouse)
	var t := 0.5
	while t < 90.0:
		var p := o + d * t
		if p.y < World.height(p.x, p.z): return p
		t += 0.15 + t * 0.02
	return null

static func foe_at(mouse: Vector2) -> Foe:
	var c := View.cam
	var best: Foe = null
	var m := 0.06
	var d := c.project_ray_normal(mouse)
	for b: Foe in Foes.list:
		if b.dead or b.d > 40.0: continue
		var e := b.at + Vector3(0, b.K.tall * 0.5, 0) - c.project_ray_origin(mouse)
		var a: float = e.angle_to(d) - b.K.tall * 0.5 / maxf(1.0, e.length())
		if a < m:
			m = a
			best = b
	return best
