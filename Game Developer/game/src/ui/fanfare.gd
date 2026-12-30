class_name UiFanfare
extends Control
## The great moments, high in the middle and never over the fight: a new level with what it brings, an epic or legendary find. Rays that turn slowly, a name in gold, and gone. Owner: Glenn.
## In a fight it stands at the very top without its small words, for 2.5 s; what it had to say comes as lines when the fight is over. While a boss has his bar it waits: he alone is to be seen. No name over a head lies under it (plates.gd asks area()).

var _now := {}                      ## {kind, title, words: [], icon, colour, t, for}
var _next: Array = []
var _late: Array = []               ## words that wait for the end of the fight
var _calm := 0.0

func start() -> void:
	Bus.it.level_up.connect(_level)

func _level(l: int) -> void:
	var w := []
	if Sheet.points_free() > 0: w.append("A talent point  (%s)" % Ui.key_of("talents"))
	var fresh := []      # an ability of its own before a higher rank of one he has
	var ranks_ := []
	var gifts := []
	for id: String in _skills():
		var a := Rules.ability(id)
		var ranks: Array = a.get("ranks", [])
		if a.has("quest"):      # no trainer has it
			var g := UiQuestTools.gift_line(id, int(ranks[0].level))
			if g: gifts.append(g)
			continue
		for i in ranks.size(): if ranks[i] is Dictionary and int(ranks[i].get("level", 0)) == l and not a.has("talent"): (fresh if i == 0 else ranks_).append(a.name if i == 0 else "%s %d" % [a.name, i + 1])
	var n := fresh + ranks_
	if n: w.append("New at the trainer: %s" % n[0] + (" and %d more" % (n.size() - 1) if n.size() > 1 else ""))
	w.append_array(gifts)
	w.append_array(Mounts.news(l))
	_next.append({"kind": "level", "title": "Level %d" % l, "words": w, "icon": "", "colour": UiLook.hue("head"), "t": 0.0, "for": 4.6})

static func _skills() -> Array: return Data.table("abilities").keys().filter(func(id: String) -> bool:
	var a: Variant = Data.table("abilities")[id]
	return a is Dictionary and a.get("cls", "") == Sheet.cls)

func found(i: Dictionary) -> void:
	var great: bool = i.get("rarity", "") == "legendary"
	var kind := str(i.get("rarity", "epic"))
	_next.append({"kind": kind, "title": i.get("name", ""), "words": ["Legendary" if great else "Epic"], "icon": UiBagTools.icon(i), "colour": Items.COLOURS.get(kind, Color.WHITE), "t": 0.0, "for": 6.0 if great else 3.6})

## Something great of another kind (Dale: a letter, a mount that is his now): its name, some words, a picture, its colour.
func event(title: String, words: Array, icon: String, colour: Color) -> void:
	_next.append({"kind": "event", "title": title, "words": words, "icon": icon, "colour": colour, "t": 0.0, "for": 6.5})

func busy() -> bool: return not _now.is_empty() and not Ui.it.hud.still

func _middle() -> Vector2:
	var f: UiFrames = Ui.it.hud.frames
	return Vector2(Ui.stage().get_center().x, lerpf(145.0, 60.0 if f.room() > 0.0 else 160.0, float(_now.get("up", 0.0))))

func _size() -> int: return 40 if _now.kind == "legendary" else 34
func _most() -> float: return 800.0 if float(_now.get("up", 0.0)) < 0.5 or Ui.it.hud.frames.room() <= 0.0 else Ui.it.hud.frames.room()

## How wide the middle is between the boards that stand open: its words keep to that.
func _free() -> float:
	var c := Ui.stage().get_center().x
	var w := _most()
	for n in Ui.shown:
		var p := Ui.get_panel(n)
		if p.place == "left": w = minf(w, 2.0 * (c - p.get_global_rect().end.x) - 28.0)
		elif p.place == "right": w = minf(w, 2.0 * (p.get_global_rect().position.x - c) - 28.0)
	return maxf(w, 240.0)

## Its small words as they stand, one under the other.
func _lines() -> Array:
	var o := []
	var most := _free()
	for w: String in _now.words: o.append_array(UiLook.broken(w, most, 18, UiLook.soft))
	return o

## What it covers now; no size: nothing.
func area() -> Rect2:
	if _now.is_empty(): return Rect2()
	var w := minf(_free(), UiLook.wide(_now.title, _size(), UiLook.title))
	var lines := _lines()
	for l: String in lines: w = maxf(w, UiLook.wide(l, 18, UiLook.soft))
	var c := _middle()
	return Rect2(c.x - w * 0.5 - 8.0, c.y - 48.0, w + 16.0, 134.0 + (23.0 * lines.size() + 4.0 if lines else 0.0))

## A new hero steps into the world: nothing of the one before.
func hush() -> void:
	_now = {}
	_next.clear()
	_late.clear()
	queue_redraw()

func tick(dt: float) -> void:
	if Ui.it.hud.still: return queue_redraw()      # a scene has the picture: it goes from the glass, waits, and goes on after it
	if _now:
		_now.t += dt
		if _fights() and not _now.has("fight"):      # out of the way of it
			_now.fight = true
			_now.for = minf(_now.for, maxf(2.5, _now.t + 0.5))
			if _now.kind == "level" and _now.t < 2.0: _late.append_array(_now.words)
			_now.words = []
			if _now.t < 0.1: _now.up = 1.0
		if Ui.it.hud.frames.boss(): _now.for = minf(_now.for, _now.t + 0.3)
		if _now.has("fight"): _now.up = move_toward(float(_now.get("up", 0.0)), 1.0, dt * 5.0)
		if _now.t > _now.for: _now = {}
		queue_redraw()
	elif _next and not Ui.it.hud.frames.boss():
		_now = _next.pop_front()
		queue_redraw()
	_calm = 0.0 if _fights() else _calm + dt
	if _late and _calm > 1.0 and _now.is_empty():
		for w: String in _late: Ui.say(w, "good")
		_late.clear()

func _fights() -> bool: return Combat.hero != null and Combat.hero.in_fight or Ui.it.hud.frames.boss()

func _draw() -> void:
	if _now.is_empty() or Ui.pauses() or Ui.it.hud.still: return
	var t: float = _now.t
	var a := clampf(t * 6.0, 0.0, 1.0) * clampf((_now.for - t) * 1.8, 0.0, 1.0)
	var great: bool = _now.kind == "legendary"
	var c := _middle()
	var hue: Color = _now.colour
	var pop := 1.0 + 0.35 * maxf(0.0, 1.0 - t * 7.0)
	draw_texture_rect(UiLook.pic("strip"), Rect2(c.x - 460.0, c.y - 44.0, 920.0, 170.0), false, Color(1, 1, 1, 0.75 * a))
	for q: Array in [[0.22, 1.0, 0.75], [-0.15, 1.25, 0.45]] if great or _now.kind == "level" else [[0.16, 0.8, 0.5]]:
		draw_set_transform(c, t * float(q[0]), Vector2.ONE)
		var w := (380.0 if great else 300.0) * float(q[1])
		draw_texture_rect(UiLook.pic("rays"), Rect2(-w * 0.5, -w * 0.5, w, w), false, Color(hue, float(q[2]) * a))
	draw_set_transform(Vector2.ZERO)
	UiLook.put(self, "glow", c, 230.0, Color(hue, 0.5 * a))
	if _now.icon:
		var w := (76.0 if great else 60.0) * pop
		var r := Rect2(c - Vector2(w, w) * 0.5, Vector2(w, w))
		UiBox.nine(get_canvas_item(), "shadow", r.grow(14.0), Color(1, 1, 1, a))
		Icons.draw(self, _now.icon, r.grow(-2.0), Color(1, 1, 1, a))
		UiBox.nine(get_canvas_item(), "cell_rim", r, Color(hue, a))
	else:
		UiLook.put(self, "portrait", c, 92.0 * pop, Color(1, 1, 1, a))
		draw_circle(c, 37.0 * pop, Color(0.07, 0.10, 0.30, a), true, -1.0, true)
		UiLook.write(self, _now.title.trim_prefix("Level "), c + Vector2(0, 14.0), roundi(40 * pop), Color(hue, a), UiLook.title, 0.5, 2.0)
	var y := c.y + 78.0
	UiLook.write_in(self, _now.title, Vector2(c.x, y), _free(), _size(), Color(UiLook.legible(hue, false), a), UiLook.title, 0.5, 3.5)
	y += 27.0
	for w: String in _lines():
		UiLook.write(self, w, Vector2(c.x, y), 18, UiLook.hue("hud", a), UiLook.soft, 0.5, 2.5)
		y += 23.0
