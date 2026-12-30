class_name UiTrack
extends Control
## The quests he follows, at the right under the small map: their names, and what is still to do with its counts. A click opens the quest log. Owner: Glenn.

const W := 268.0
const MOST := 6

var _rows: Array = []               ## [{id, name, ready, level, tasks}]
var _at: Array = []                 ## [Rect2, id]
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

func _has_point(p: Vector2) -> bool: return _at.any(func(q: Array) -> bool: return q[0].has_point(p))

func _draw() -> void:
	_at.clear()
	if _rows.is_empty() or Ui.shown.any(func(n: String) -> bool: return Ui.get_panel(n).place != "left"): return      # a board stands there
	var s := Ui.stage()
	var x := s.end.x - W - 12.0
	var y := UiMini.LOW + 16.0
	var low := s.end.y - 210.0
	for i in mini(_rows.size(), MOST):
		var q: Dictionary = _rows[i]
		var top := y
		var f: float = _flash.get(q.id, 0.0)
		if y + 44.0 > low: break
		UiLook.write_in(self, q.name, Vector2(x + 18.0, y + 14.0), W - 20.0, 17, UiHud.danger(q.level).lightened(0.15) if q.id != _over else UiLook.hue("hud"), UiLook.strong, 0.0, 2.8)
		UiLook.put(self, "gem", Vector2(x + 6.0, y + 9.0), 9.0, Color.WHITE if q.ready else Color(0.75, 0.8, 1.0, 0.85))
		y += 20.0
		if q.ready:
			for l in UiLook.broken(q.leads, W - 24.0, 15, UiLook.soft):
				UiLook.write(self, l, Vector2(x + 18.0, y + 13.0), 15, UiLook.hue("crit"), UiLook.soft, 0.0, 2.5)
				y += 18.0
		else:
			for t: Dictionary in q.tasks:
				var c := UiLook.hue("good", 0.85) if t.done else UiLook.hue("hud").lerp(UiLook.hue("crit"), f)
				for l in UiLook.broken("%s%s" % [t.words, "" if int(t.n) < 2 else "  %d/%d" % [t.have, t.n]], W - 24.0, 15, UiLook.soft):
					UiLook.write(self, l, Vector2(x + 18.0, y + 13.0), 15, c, UiLook.soft, 0.0, 2.5)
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
