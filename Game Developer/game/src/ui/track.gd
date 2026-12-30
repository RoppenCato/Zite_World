class_name UiTrack
extends Control
## The quests he follows, right of the middle and a little under it, below the frame of whom he has chosen (Robin, 2026-12-30: "further down in the middle so its easy to see"): their names, and what is still to do with its counts. What moved lights up. A click opens the quest log. Owner: Glenn.

const W := 268.0
const MOST := 3                     ## so many at once: it stands where he fights
const ASIDE := 250.0                ## so far right of the middle

var _rows: Array = []               ## [{id, name, ready, level, tasks}]
var _at: Array = []                 ## [Rect2, id]
var _all := Rect2()                 ## the ground under all of it; no size: nothing stands there
var _hidden := false                ## a board stands where it stands
var _over := ""
var _wait := 0.0
var _flash := {}                    ## id, or "id number of the task" -> how fresh its last step is
var _calm := 0.0                     ## so long nothing has moved: then hardly any ground is left behind the words
var _have := {}                     ## the same -> how many he had

func start() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_exited.connect(func() -> void:
		_over = ""
		queue_redraw())
	Bus.it.quest.connect(func(id: String, state: String) -> void:
		_wait = 0.0
		if state != "taken": _flash[id] = 1.0)

func tick(dt: float) -> void:
	_calm = 0.0 if _flash or _over else _calm + dt
	if _calm > 5.0 and _calm < 8.0: queue_redraw()
	for id: String in _flash.keys():
		_flash[id] -= dt * 0.55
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
		var now := {}
		for q: Dictionary in L: for i in q.tasks.size():
			var k := "%s %d" % [q.id, i]
			now[k] = int(q.tasks[i].have)
			if now[k] > int(_have.get(k, now[k])): _flash[k] = 1.0
		_have = now
		queue_redraw()

func area() -> Rect2: return _all

func _has_point(p: Vector2) -> bool: return _at.any(func(q: Array) -> bool: return q[0].has_point(p))

static func _words(t: Dictionary) -> String: return "%s%s" % [t.words, "" if int(t.n) < 2 else "  %d/%d" % [t.have, t.n]]

## How high one of them stands, with the gap under it.
func _tall(q: Dictionary) -> float:
	var n := 0
	if q.ready: n = UiLook.broken(q.leads, W - 24.0, 15, UiLook.strong).size()
	else: for t: Dictionary in _open(q): n += UiLook.broken(_words(t), W - 24.0, 15, UiLook.strong).size()
	return 27.0 + 18.0 * n
## What is still to do of it, and what was done this moment.
func _open(q: Dictionary) -> Array: return range(q.tasks.size()).filter(func(i: int) -> bool: return not q.tasks[i].done or _flash.has("%s %d" % [q.id, i])).map(func(i: int) -> Dictionary: return q.tasks[i].merged({"key": "%s %d" % [q.id, i]}))

func _draw() -> void:
	_at.clear()
	_all = Rect2()
	if _rows.is_empty() or _hidden: return
	var s := Ui.stage()
	var x := s.get_center().x + ASIDE
	var y := roundf(s.size.y * 0.61)
	var low := s.end.y - 142.0
	var high := 0.0
	var wide := 0.0
	var many := 0
	for q: Dictionary in _rows.slice(0, MOST):
		var h := _tall(q)
		if many and y + high + h > low: break
		high += h
		many += 1
		wide = maxf(wide, minf(W, 18.0 + UiLook.wide(q.name, 17, UiLook.strong)))
		for l in ([q.leads] if q.ready else _open(q).map(_words)): for z in UiLook.broken(l, W - 24.0, 15, UiLook.strong): wide = maxf(wide, 18.0 + UiLook.wide(z, 15, UiLook.strong))
	_all = Rect2(x - 12.0, y - 9.0, wide + 22.0, high + 8.0 + (16.0 if _rows.size() > many else 0.0))
	UiBox.nine(get_canvas_item(), "shadow", _all.grow_individual(22, 20, 26, 20), Color(1, 1, 1, lerpf(0.68, 0.38, clampf((_calm - 5.0) / 3.0, 0.0, 1.0)) * (1.0 - 0.4 * World.now.night)))      # soft, with no edge: or the words are lost in bright grass
	for i in many:
		var q: Dictionary = _rows[i]
		var top := y
		var f: float = _flash.get(q.id, 0.0)
		UiLook.write_in(self, q.name, Vector2(x + 18.0, y + 14.0), W - 20.0, 17, UiHud.danger(q.level).lightened(0.3) if q.id != _over else UiLook.hue("hud"), UiLook.strong, 0.0, 2.8)
		UiLook.put(self, "gem", Vector2(x + 6.0, y + 9.0), 9.0, Color.WHITE if q.ready else Color(0.75, 0.8, 1.0, 0.85))
		y += 20.0
		if q.ready:
			for l in UiLook.broken(q.leads, W - 24.0, 15, UiLook.strong):      # the one he needs most
				UiLook.write(self, l, Vector2(x + 18.0, y + 13.0), 15, UiLook.hue("crit").lightened(0.25), UiLook.strong, 0.0, 2.5)
				y += 18.0
		else:
			for t: Dictionary in _open(q):
				var new: float = maxf(f, _flash.get(t.key, 0.0))
				var c := UiLook.hue("good") if t.done else UiLook.hue("hud").lerp(UiLook.hue("crit"), minf(1.0, new * 2.0))
				var lines := UiLook.broken(_words(t), W - 24.0, 15, UiLook.strong)
				if new > 0.0: UiBox.nine(get_canvas_item(), "cell_glow", Rect2(x + 6.0, y - 4.0, W - 10.0, 18.0 * lines.size() + 9.0), Color(1.0, 0.86, 0.45, minf(1.0, new * 1.6) * 0.8))
				for l in lines:
					UiLook.write(self, l, Vector2(x + 18.0, y + 13.0), 15, c, UiLook.strong, 0.0, 2.5)
					y += 18.0
		_at.append([Rect2(x, top, W, y - top), q.id])
		y += 7.0
	if _rows.size() > many: UiLook.write(self, "and %d more" % (_rows.size() - many), Vector2(x + 18.0, y + 9.0), 13, UiLook.hue("dim"), UiLook.soft, 0.0, 2.0)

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
