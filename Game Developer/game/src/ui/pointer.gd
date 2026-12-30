class_name UiPointer
## The mouse's own pointers: dark, with a light rim, larger than the computer's. The pictures are Percy, AD's (ui/pointers, with the place of each one's point in pointers.json).
## They are given to the computer itself, so the pointer is never a frame behind the hand. What lies under it on the ground decides which: it says what a click there does. Owner: Chuck.
## The hands (Neil) hide it while he steers and put it back; nothing here moves it.

const DIR := "res://ui/pointers/"
const TALL := 1200.0             ## a higher window gets the large ones
const SHAPES := {"plain": Input.CURSOR_ARROW, "attack": Input.CURSOR_CROSS, "speak": Input.CURSOR_HELP, "take": Input.CURSOR_DRAG, "no": Input.CURSOR_FORBIDDEN}
const ALSO := {Input.CURSOR_POINTING_HAND: "plain", Input.CURSOR_CAN_DROP: "take", Input.CURSOR_MOVE: "take"}

static var now := ""
static var _size := 0
static var _t := 0.0
static var _on: Object = null              ## the piece on the ground whose card lies there

## Again whenever the window has another size.
static func fit(high: float) -> void:
	var z := 64 if high > TALL else 48
	if z == _size: return
	_size = z
	var at: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + "pointers.json"))
	for k: String in SHAPES: _give(k, SHAPES[k], at)
	for s: int in ALSO: _give(ALSO[s], s, at)

static func _give(k: String, shape: int, at: Dictionary) -> void:
	var p: Array = at[k][str(_size)]
	Input.set_custom_mouse_cursor(load(DIR + "%s_%d.png" % [k, _size]), shape as Input.CursorShape, Vector2(p[0], p[1]))

static func tick(dt: float) -> void:
	_t -= dt
	if _t > 0.0: return
	_t = 0.05
	var free := _free()
	var k := kind(Ui.mouse_at) if free else "plain"
	if k != now:
		now = k
		Input.set_default_cursor_shape(SHAPES[k])
	_ground(Drops.under(Ui.mouse_at) if free else null)

## The pointer is out, and over the world.
static func _free() -> bool:
	var m := Main.it
	if m == null or m.hero == null or Combat.hero == null or View.cam == null or m.hands._hid or Ui.pauses() or "title" in Ui.shown or "make" in Ui.shown: return false
	var c := m.get_viewport().gui_get_hovered_control()
	return not Ui.over_glass(Ui.mouse_at) and (c == null or c.mouse_filter == Control.MOUSE_FILTER_IGNORE)

## What a click there would do (Neil's Does._click, in the same order).
static func kind(p: Vector2) -> String:
	if Combat.hero.dead: return "plain"
	var u := Does.under(p)
	if u and u.foe: return "attack"
	if u == null:
		var q := Drops.under(p)
		if q: return "take" if Vector2(q.to.x - Hero.it.at.x, q.to.z - Hero.it.at.z).length() <= Drops.CLICK else "no"
		var who := Does._person(p)
		if who: return _of(who) if Combat.hero.at.distance_to(who.at) < 5.0 else "no"
		var near := Folk.near()
		var corpse := Mobs.corpse(Combat.hero.at, 8.2) != null
		if corpse or near and near.get("at") is Vector3:
			var g: Variant = Does.ground(p)
			if g != null:
				if corpse and Combat.hero.at.distance_to(g) < 6.0 and Mobs.corpse(g, 2.2): return "take"
				if near and near.get("at") is Vector3 and Vector2(g.x - near.at.x, g.z - near.at.z).length() < 2.6: return _of(near)
	return "plain"

static func _of(q: Dictionary) -> String: return "speak" if q.get("kind", "person") == "person" else "take"

## A piece that lies there shows its card, before he takes it.
static func _ground(q: Object) -> void:
	if q == _on: return
	if _on: Ui.it.tip.away(_on)
	_on = q
	if q: Ui.it.tip.lay(UiCard.item(q.item, "", 0), q)
