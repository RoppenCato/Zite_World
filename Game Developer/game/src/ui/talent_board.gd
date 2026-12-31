extends UiPanel
## The three trees side by side. A click puts a point in, a right click takes one back, whenever he likes. Owner: Glenn. The rules are Norm's (Talents.why_not, why_stays).

const PX := 46.0
const DX := 70.0
const DY := 67.0

var _trees: Array[Tree_] = []
var _free: Control

func make() -> void:
	heading = "Talents"
	wide = 1000.0
	pauses = false
	place = "mid"
	sound = "page"
	var f := foot_row()
	into = f
	_free = drawn(Vector2(280, 40), func(c: Control) -> void:
		var n := Sheet.points_free()
		if n: UiLook.put(c, "glow", Vector2(22, 20), 80.0, Color(0.3, 1.0, 0.95, 0.5))
		UiLook.put(c, "gem", Vector2(20, 20), 22.0, Color.WHITE if n else Color(0.5, 0.55, 0.75))
		UiLook.write(c, str(n), Vector2(42, 31), 32, UiLook.hue("swing" if n else "dim"), UiLook.strong)
		UiLook.write(c, "point free" if n == 1 else "points free", Vector2(52 + UiLook.wide(str(n), 32, UiLook.strong), 28), 17, UiLook.hue("text" if n else "dim")))
	fill()
	note("Left puts a point in, right takes one back", "Small").size_flags_vertical = Control.SIZE_SHRINK_CENTER
	fill()
	button("Take all back", func() -> void:
		if Combat.hero and Combat.hero.in_fight: Bus.it.refused.emit("Not while you fight")
		else: Sheet.reset_talents(), "", "talent_reset")
	into = body

func fresh() -> void:
	if _trees.is_empty() or _trees[0].cls != Sheet.cls:
		clear()
		_trees.clear()
		var r := begin_row(12)
		r.alignment = BoxContainer.ALIGNMENT_CENTER
		for id: String in _ids():
			var t := Tree_.new(id, Data.table("talents")[id])
			r.add_child(t)
			_trees.append(t)
		end()
		if _trees.is_empty(): note("The trees have not grown yet.")
	for t in _trees: t.again()
	_free.queue_redraw()

static func _ids() -> Array:
	return Talents.ids(Sheet.cls)

class Tree_ extends Control:
	var id := ""
	var cls := ""
	var T := {}
	var by := {}
	var why := {}
	var _on := ""
	var _cols := 3
	var _rows := 7
	var _pop := {}
	func _init(id_: String, t: Dictionary) -> void:
		id = id_
		T = t
		cls = t.cls
		for q: Dictionary in t.talents:
			by[q.id] = q
			_cols = maxi(_cols, int(q.col) + 1)
			_rows = maxi(_rows, int(q.row) + 1)
		custom_minimum_size = Vector2(312, 66 + _rows * DY)
		mouse_exited.connect(func() -> void:
			_on = ""
			queue_redraw()
			Ui.it.tip.away(self))
	func spent() -> int:
		var s := 0
		for q: String in by: s += Sheet.talent(q)
		return s
	func again() -> void:
		for q: String in by: why[q] = _why(q)
		queue_redraw()
		if _on: _tell()
	func _why(q: String) -> String:
		return Talents.why_not(q)
	## Everything that keeps a talent shut, for its card, with how far he is.
	func missing(q: String) -> Array:
		var t: Dictionary = by[q]
		var o := []
		if Sheet.talent(q) >= int(t.max): return o
		var asks := Talents.asks(int(t.row))
		var has := Talents.spent(id, int(t.row))
		if has < asks: o.append("Needs %d points in the rows above: you have %d" % [asks, has])
		var n: String = t.get("needs", "")
		if by.has(n) and Sheet.talent(n) < int(by[n].max): o.append("Needs %s: %d of %d" % [by[n].name, Sheet.talent(n), int(by[n].max)])
		if o.is_empty() and why.get(q, ""): o.append(why[q])
		return o
	func _rect(q: Dictionary) -> Rect2:
		var x := size.x * 0.5 + (int(q.col) - (_cols - 1) * 0.5) * DX * (1.18 if _cols < 4 else 1.0)
		return Rect2(roundf(x - PX * 0.5), 62.0 + int(q.row) * DY, PX, PX)
	## The arrow to a talent from the one it needs: straight down, or along that one's row and then down; it ends before the picture. Empty: it needs none.
	func way(q: Dictionary) -> PackedVector2Array:
		var n: String = q.get("needs", "")
		if n == "" or not by.has(n): return PackedVector2Array()
		var a := _rect(by[n]).get_center()
		var b := _rect(q).get_center()
		var p := PackedVector2Array([a, b]) if absf(a.x - b.x) < 2.0 or absf(a.y - b.y) < 2.0 else PackedVector2Array([a, Vector2(b.x, a.y), b])
		p[-1] = b - (p[-1] - p[-2]).normalized() * (PX * 0.5 + 9.0)
		return p
	## Where the points stand that a talent has.
	func chip(q: Dictionary) -> Rect2:
		var r := _rect(q)
		return Rect2(r.end.x - 21.0, r.end.y - 11.0, 31.0, 19.0)
	func _draw() -> void:
		var hue := Color(str(T.get("colour", "8fb0ff")))
		UiLook.lay(self, "well", Rect2(Vector2.ZERO, size))
		UiLook.put(self, "glow", Vector2(size.x * 0.5, size.y * 0.42), size.y * 1.0, Color(hue, 0.13))
		Icons.draw_sign(self, Icons.made(str(T.get("icon", "")))[0], Vector2(size.x * 0.5, size.y * 0.52), 210.0, Color(hue, 0.07))
		UiLook.write(self, str(T.name), Vector2(14, 33), 21, hue.lightened(0.25), UiLook.title, 0.0, 1.5)
		UiLook.write(self, str(spent()), Vector2(size.x - 14, 34), 24, UiLook.hue("text"), UiLook.strong, 1.0, 1.5)
		draw_line(Vector2(14, 46), Vector2(size.x - 14, 46), Color(hue, 0.45), 1.5)
		var stands := {}
		for q: String in by: stands[int(by[q].row)] = true
		for row: int in stands:      # at the edge: how many points in the rows above open this one; a row without a talent says nothing
			var asks := Talents.asks(row)
			if asks <= 0: continue
			var opens := Talents.spent(id, row) >= asks
			UiLook.write(self, str(asks), Vector2(20, 62.0 + row * DY + PX * 0.5 + 5.0), 14, Color(hue.lightened(0.3), 0.85) if opens else UiLook.hue("dim", 0.75), UiLook.strong, 0.5)
		for q: String in by:      # what stands on what
			var p := way(by[q])
			if p.is_empty(): continue
			var n: String = by[q].needs
			var c := UiLook.hue("metal") if Sheet.talent(n) >= int(by[n].max) else Color(0.45, 0.5, 0.72, 0.8)
			draw_polyline(p, Color(0.02, 0.03, 0.12), 6.0, true)
			draw_polyline(p, c, 3.0, true)
			var end_ := p[-1]
			var d := (p[-1] - p[-2]).normalized()
			var e := Vector2(-d.y, d.x)
			draw_colored_polygon(PackedVector2Array([end_ + d * 8.0, end_ + e * 7.0 - d * 2.0, end_ - e * 7.0 - d * 2.0]), c)
		for q: String in by:
			var t: Dictionary = by[q]
			var r := _rect(t)
			var has := Sheet.talent(q)
			var most := int(t.max)
			var open: bool = why.get(q, "") == ""
			if open: UiBox.nine(get_canvas_item(), "cell_glow", r.grow(12.0), Color(hue.lightened(0.2), 0.55))
			UiCells.draw_place(self, r, {"icon": t.get("icon", q), "rarity": "", "tint": Color.WHITE if has or open else Color(0.66, 0.68, 0.80)}, q == _on)
			if has == most: UiBox.nine(get_canvas_item(), "cell_rim", r, UiLook.hue("metal"))
			var k := chip(t)
			UiLook.lay(self, "chip", k)
			UiLook.write(self, "%d/%d" % [has, most], k.get_center() + Vector2(0, 5), 13, UiLook.hue("metal") if has == most else UiLook.hue("good") if has or open else UiLook.hue("text", 0.85), UiLook.strong, 0.5)
	func _at(p: Vector2) -> String:
		for q: String in by: if _rect(by[q]).grow(4.0).has_point(p): return q
		return ""
	func _tell() -> void:
		if _on == "": return Ui.it.tip.away(self)
		Ui.it.tip.lay(UiCard.talent(by[_on], T, missing(_on)), self)
	func takes_right(p: Vector2) -> bool: return _at(get_global_transform().affine_inverse() * p) != ""
	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseMotion:
			var q := _at(e.position)
			if q == _on: return
			_on = q
			queue_redraw()
			_tell()
		elif e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
			var q := _at(e.position)
			if q == "": return
			accept_event()
			var no := Sheet.put_talent(q) if e.button_index == MOUSE_BUTTON_LEFT else Sheet.take_talent(q)
			if no: Ui.say(no, "bad")
			Ui.fresh("talents")
