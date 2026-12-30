class_name UiTrack
extends Control
## The quests he follows, at the right under the small map: their names, and what is still to do with its counts. A click opens the quest log. Owner: Glenn.

const W := 268.0
const MOST := 6

var _rows: Array = []               ## [{id, name, ready, level, tasks}]
var _at: Array = []                 ## [Rect2, id]
var _all := Rect2()                 ## the ground under all of it; no size: nothing stands there
var _hidden := false                ## a board stands where it stands
var _over := ""
var _wait := 0.0
var _flash := {}                    ## id -> how fresh its last step is

func start() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_exited.connect(func() -> void:
		_over = ""
		queue_redraw())
	Bus.it.quest.connect(func(id: String, state: String) -> void:
		_wait = 0.0
		if state != "taken": _flash[id] = 1.0)

func tick(dt: float) -> void:
	for id: String in _flash.keys():
		_flash[id] -= dt * 0.9
		if _flash[id] <= 0.0: _flash.erase(id)
		queue_redraw()
	var hidden := Ui.shown.any(func(n: String) -> bool: return Ui.get_panel(n).place != "left")
	if hidden != _hidden:      # drawn anew as the board comes and goes: what changed under an open bag had it gone until the next step
		_hidden = hidden
		queue_redraw()
	_wait -= dt
	if _wait > 0.0: return
	_wait = 0.5
	var L := []
	for q in Quests.log:
		if not q.get("tracked", true): continue
		var c := UiQuestTools.card(q.id)
		if c: L.append({"id": q.id, "name": c.name, "ready": q.get("ready", false), "leads": UiQuestTools.leads(q.id) if q.get("ready", false) else "", "level": int(c.level), "tasks": c.tasks})
	L.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.ready and not b.ready)
	if str(L) != str(_rows):
		_rows = L
		queue_redraw()

func area() -> Rect2: return _all

func _has_point(p: Vector2) -> bool: return _at.any(func(q: Array) -> bool: return q[0].has_point(p))

static func _words(t: Dictionary) -> String: return "%s%s" % [t.words, "" if int(t.n) < 2 else "  %d/%d" % [t.have, t.n]]

## How high one of them stands, with the gap under it.
static func _tall(q: Dictionary) -> float:
	var n := 0
	if q.ready: n = UiLook.broken(q.leads, W - 24.0, 15, UiLook.strong).size()
	else: for t: Dictionary in q.tasks: n += UiLook.broken(_words(t), W - 24.0, 15, UiLook.text).size()
	return 29.0 + 18.0 * n

func _draw() -> void:
	_at.clear()
	_all = Rect2()
	if _rows.is_empty() or _hidden: return
	var s := Ui.stage()
	var x := s.end.x - W - 12.0
	var y := UiMini.LOW + 16.0
	var low := s.end.y - 210.0
	var high := 0.0      # a dark soft ground under all of it, or it is lost in bright grass
	for q: Dictionary in _rows.slice(0, MOST):
		var h := _tall(q)
		if y + high + 44.0 > low: break
		high += h
	_all = Rect2(x - 12.0, y - 9.0, W + 16.0, high + 10.0)
	UiLook.lay(self, "plate", _all, 0.80 - 0.30 * World.now.night)
	for i in mini(_rows.size(), MOST):
		var q: Dictionary = _rows[i]
		var top := y
		var f: float = _flash.get(q.id, 0.0)
		if y + 44.0 > low: break
		UiLook.write_in(self, q.name, Vector2(x + 18.0, y + 14.0), W - 20.0, 17, UiHud.danger(q.level).lightened(0.15) if q.id != _over else UiLook.hue("hud"), UiLook.strong, 0.0, 2.8)
		UiLook.put(self, "gem", Vector2(x + 6.0, y + 9.0), 9.0, Color.WHITE if q.ready else Color(0.75, 0.8, 1.0, 0.85))
		y += 20.0
		if q.ready:
			for l in UiLook.broken(q.leads, W - 24.0, 15, UiLook.strong):      # the one he needs most
				UiLook.write(self, l, Vector2(x + 18.0, y + 13.0), 15, UiLook.hue("crit").lightened(0.25), UiLook.strong, 0.0, 2.5)
				y += 18.0
		else:
			for t: Dictionary in q.tasks:
				var c := UiLook.hue("good", 0.85) if t.done else UiLook.hue("hud").lerp(UiLook.hue("crit"), f)
				for l in UiLook.broken(_words(t), W - 24.0, 15, UiLook.text):
					UiLook.write(self, l, Vector2(x + 18.0, y + 13.0), 15, c, UiLook.text, 0.0, 2.5)
					y += 18.0
		_at.append([Rect2(x, top, W, y - top), q.id])
		y += 9.0

func _gui_input(e: InputEvent) -> void:
	if not e is InputEventMouse: return
	var now := ""
	for q: Array in _at: if q[0].has_point(e.position): now = q[1]
	if now != _over:
		_over = now
		queue_redraw()
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and now:
		accept_event()
		Ui.open("quests", now)
