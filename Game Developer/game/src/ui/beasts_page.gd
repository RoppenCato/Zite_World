class_name UiBeastPage
extends RefCounted
## What stands beside a creature that is opened: a line about it, where it lives on a strip of the map, and what it drops: its own things and what it likes to carry first, the rest small, the colours a piece may have, its materials. Owner: Vera.
##   UiBeastPage.lay(board, "green_slime")      onto whatever the board lays on just now

const BIG := 50.0
const LITTLE := 31.0

static func lay(P: UiPanel, id: String) -> void:
	var l := P.note(UiBeastLore.line(id))
	l.add_theme_color_override("font_color", UiLook.hue("swing"))
	l.add_theme_font_size_override("font_size", 18)
	l.custom_minimum_size = Vector2(380.0, 48.0)      # as wide as that from the first, or it would be measured one letter wide
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var m := Where_.new(id)
	m.pressed.connect(func() -> void: P.call("to_map", id))
	P.put(m)
	var on := UiBeastLore.known(id)
	var L := UiBeastLore.loot(id)
	var own: Array = L.get("own", [])
	var p := UiBeastLore.pieces(id)
	var plain := UiBeastLore.plainest(id)
	var asked := str(P.get("thing"))      # what he came for shines
	_head(P, "Drops", _often(id, L))
	var first: Array = own + p[0]
	if first:
		var c := P.cells(8, first.size(), func(i: int) -> Dictionary:
			if i < own.size(): return {"icon": UiBeastLore.thing(first[i]).icon, "rarity": UiBeastLore.thing(first[i]).rarity, "shine": first[i] == asked} if on else {}
			return {"icon": UiBeastLore.thing(first[i]).icon, "rarity": plain, "shine": first[i] == asked})
		c.px = BIG
		c.sep = 5.0
		if not on: for i in own.size(): c.empty.append(Icons.made(own[i])[0])      # its own things are dark shapes as long as it is one
		c.card = func(i: int) -> Dictionary: return _own(own[i], on) if i < own.size() else _piece(first[i], plain)
		c.set_meta("kind", "first")
	if p[1]:
		var rest: Array = p[1]
		var most: bool = p[0].is_empty()      # a boss leaves any of them, so none is made small
		var c := P.cells(10 if most else 13, rest.size(), func(i: int) -> Dictionary: return {"icon": UiBeastLore.thing(rest[i]).icon, "rarity": plain, "tint": Color.WHITE if most else Color(0.80, 0.83, 0.95), "shine": rest[i] == asked})
		c.px = 41.0 if most else LITTLE
		c.sep = 4.0 if most else 3.5
		c.card = func(i: int) -> Dictionary: return _piece(rest[i], plain)
		c.set_meta("kind", "rest")
	if L.get("odds", {}): P.put(Odds_.new(L.odds))
	var things: Array = L.get("things", [])
	if things:
		_head(P, "Materials and more" if things.any(func(t: Dictionary) -> bool: return UiBeastLore.thing(str(t.id)).kind != "material") else "Materials", "")
		var c := P.cells(9, things.size(), func(i: int) -> Dictionary: return {"icon": UiBeastLore.thing(str(things[i].id)).icon, "shine": str(things[i].id) == asked})
		c.px = 44.0
		c.sep = 5.0
		c.card = func(i: int) -> Dictionary: return _stuff(things[i])
		c.set_meta("kind", "things")

static func _head(P: UiPanel, words: String, more: String) -> void:
	var r := P.begin_row(8)
	P.note(words, "Head").add_theme_font_size_override("font_size", 19)
	P.fill()
	if more: P.note(more, "Small").size_flags_vertical = Control.SIZE_SHRINK_END
	r.custom_minimum_size.y = 24.0
	P.end()

## How often one of them leaves a piece, as one says it.
static func _often(id: String, L: Dictionary) -> String:
	if UiBeastLore.is_boss(id): return "Two or three, rare at least"
	if UiBeastLore.is_rare(id): return "Always one, rare at least"
	var c := float(L.get("chance", 0.0))
	return "A piece from one in %d" % maxi(1, roundi(1.0 / c)) if c > 0.0 else ""

static func _piece(id: String, plain: String) -> Dictionary: return UiCard.item(Items.make(id, plain), "The plainest of them")

static func _own(id: String, on: bool) -> Dictionary:
	return UiCard.item(UiBeastLore.thing(id), "Only from this one") if on else {"title": "???", "colour": UiLook.hue("head"), "text": "Only this one has it"}

static func _stuff(t: Dictionary) -> Dictionary:
	var u := UiBeastLore.users(str(t.id))
	var s := float(t.get("share", 0.0))
	var often := "From one in %d" % maxi(1, roundi(1.0 / s)) if s > 0.0 and s < 0.95 else ""
	return UiCard.item(UiBeastLore.thing(str(t.id)), often + ((". " if often else "") + "For the " + " and the ".join(u) if u else ""))

## The five colours, each with how many of a hundred pieces have it.
class Odds_ extends Control:
	var odds := {}
	func _init(o: Dictionary) -> void:
		odds = o
		custom_minimum_size = Vector2(0, 24)
		mouse_filter = Control.MOUSE_FILTER_PASS
	func _draw() -> void:
		var x := 8.0
		for r: String in Items.RARITY:
			var n := float(odds.get(r, 0.0))
			if n <= 0.0: continue
			var c: Color = Items.COLOURS[r]
			var m := Vector2(x, 12.0)
			draw_colored_polygon(PackedVector2Array([m + Vector2(0, -8), m + Vector2(6, 0), m + Vector2(0, 8), m + Vector2(-6, 0)]), c)
			draw_colored_polygon(PackedVector2Array([m + Vector2(0, -8), m + Vector2(0, 8), m + Vector2(-6, 0)]), c.lightened(0.35))
			var w := ("%.1f %%" % n if n < 9.95 and absf(n - roundf(n)) > 0.04 else "%d %%" % roundi(n))
			UiLook.write(self, w, Vector2(x + 11.0, 17.5), 15, c, UiLook.strong)
			x += 11.0 + UiLook.wide(w, 15, UiLook.strong) + 21.0

## A strip of the great map with its grounds ringed; a press opens the map there.
class Where_ extends Button:
	var homes: Array = []
	func _init(id: String) -> void:
		homes = UiBeastLore.homes(id)
		custom_minimum_size = Vector2(0, 142)
		theme_type_variation = "Bare"
		clip_contents = true
		focus_mode = Control.FOCUS_NONE
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mouse_entered.connect(func() -> void: Ui.sound("hover", 0.3))
		pressed.connect(func() -> void: Ui.sound("click"))
	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		var box := Rect2(homes[0].at, Vector2.ZERO)
		var most := 0.0
		for h: Dictionary in homes:
			box = box.expand(h.at)
			most = maxf(most, float(h.r))
		var mid := box.get_center()
		var m := maxf(maxf(box.size.y + most * 2.0 + 90.0, 430.0), (box.size.x + most * 2.0 + 120.0) * size.y / size.x)      # so many metres from the upper to the lower edge
		var k := size.y / m
		var tex := UiMap.picture()
		var s := tex.get_size()
		var view := Vector2(size.x, size.y) / k / UiMap.wide()
		var from := UiMap.uv(mid.x, mid.y) - view * 0.5
		from = from.clamp(Vector2.ZERO, Vector2.ONE - view)
		draw_texture_rect_region(tex, r, Rect2(from * s, view * s))
		var over := is_hovered()
		for h: Dictionary in homes:
			var p := (UiMap.uv(h.at.x, h.at.y) - from) * UiMap.wide() * k
			var rr := maxf(11.0, float(h.r) * k)
			draw_circle(p, rr, Color(1.0, 0.78, 0.18, 0.50 if over else 0.36), true, -1.0, true)
			draw_arc(p, rr, 0.0, TAU, 48, Color(0.42, 0.20, 0.03, 0.9), 2.4, true)
		for h: Dictionary in homes:
			var p := (UiMap.uv(h.at.x, h.at.y) - from) * UiMap.wide() * k
			var w := UiLook.wide(h.area, 16, UiLook.strong)
			var x := clampf(p.x, w * 0.5 + 10.0, size.x - w * 0.5 - 10.0)
			draw_string_outline(UiLook.strong, Vector2(x - w * 0.5, p.y + 5.0), h.area, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 8, Color(0.99, 0.95, 0.82, 0.95))
			draw_string(UiLook.strong, Vector2(x - w * 0.5, p.y + 5.0), h.area, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("3a2c44"))
		var words := "Show on the map"
		var ww := UiLook.wide(words, 14, UiLook.strong) + 34.0
		var c := Rect2(size.x - ww - 7.0, size.y - 31.0, ww, 25.0)
		UiLook.lay(self, "chip_over" if over else "chip", c)
		Icons.draw_sign(self, "map", c.position + Vector2(15.0, 12.5), 17.0, UiLook.hue("hud"))
		UiLook.write(self, words, c.position + Vector2(26.0, 17.5), 14, UiLook.hue("text"), UiLook.strong)
		UiBox.nine(get_canvas_item(), "bar_rim", r)
