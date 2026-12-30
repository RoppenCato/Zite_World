extends UiPanel
## The whole land on parchment: zones with their levels, hubs, the waystones he knows, where his quests lead, himself. The wheel goes nearer, a held button moves it. what: {"travel": true} at a waystone: a click on another one he knows
## brings him there. {"quest": id} shows where one leads. {"mob": id} rings the grounds of a creature, with its picture on them (Vera, from the Book of Beasts). Owner: Glenn.

var _pic: Map_
var _words: Label

func make() -> void:
	heading = "The land"
	wide = 1120.0
	place = "mid"
	pauses = false
	sound = "map_open"
	shuts = "map_close"
	_pic = Map_.new()
	put(_pic)
	_words = note("", "Small")
	_words.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER

func travels() -> bool: return what is Dictionary and what.get("travel", false)

func fresh() -> void:
	_pic.custom_minimum_size.y = clampf(Ui.stage().size.y - 34.0 - LOW - 130.0, 380.0, 760.0)
	_pic.travels = travels()
	_pic.quest = str(what.quest) if what is Dictionary and what.has("quest") else ""
	_pic.show_mob(str(what.mob) if what is Dictionary and what.has("mob") else "")
	_words.text = _pic.told() if _pic.mob else "Click a waystone you know to travel there" if travels() else "The wheel goes nearer or farther, a held button moves the map"
	_pic.begin()

func tick(_dt: float) -> void: _pic.queue_redraw()

class Map_ extends Control:
	var travels := false
	var quest := ""
	var mob := ""                   ## whose grounds are ringed
	var _homes: Array = []
	var _near := 1.0                ## 1: all of the land
	var _mid := Vector2(0.5, 0.5)   ## the share of the picture in the middle
	var _aim: Variant = null        ## what it was opened on, until he moves it
	var _held := false
	var _moved := 0.0
	var _over := {}
	var _t := 0.0
	func _init() -> void:
		clip_contents = true
		resized.connect(func() -> void:      # it knows its own size only when it is laid out: then what it was opened on is in the middle again
			if _aim != null:
				_mid = _aim
				if quest == "" and mob == "": _near = _first()
			_keep())
		mouse_exited.connect(func() -> void:
			_over = {}
			Ui.it.tip.away(self))
	func begin() -> void:
		_near = 1.0
		var h := Main.it.hero.at
		_mid = UiMap.uv(h.x, h.z)
		if quest:
			var least := INF
			for m: Dictionary in UiMap.marks(): if m.get("id", "") == quest:      # the nearest of what is still to be done
				var d := Vector2(m.at.x - h.x, m.at.z - h.z).length() - float(m.get("r", 0.0))
				if d >= least: continue
				least = d
				_near = 2.6
				_mid = UiMap.uv(m.at.x, m.at.z)
		if quest == "": _near = _first()
		if _homes:
			var box := Rect2(UiMap.uv(_homes[0].at.x, _homes[0].at.y), Vector2.ZERO)
			for q: Dictionary in _homes: box = box.expand(UiMap.uv(q.at.x, q.at.y))
			_near = clampf(0.42 / maxf(box.size.x, box.size.y), 1.3, 2.2) if box.size.length() > 0.0 else 2.2
			_mid = box.get_center()
		_aim = _mid
		_keep()
	func _least() -> float: return size.y / maxf(size.x * 0.80, size.y)      ## so far off that all of the land is seen
	func _first() -> float: return _least() if travels else size.x / maxf(size.x * 0.80, size.y)      ## it fills the board, no sea at its sides, and he drags it; to travel he sees the whole land
	func _side() -> float: return maxf(size.x * 0.80, size.y) * _near
	func _on(at: Vector2) -> Vector2: return size * 0.5 + (at - _mid) * _side()
	func _keep() -> void:
		var h := size * 0.5 / maxf(1.0, _side())
		_mid.x = clampf(_mid.x, h.x, 1.0 - h.x) if h.x < 0.5 else 0.5
		_mid.y = clampf(_mid.y, h.y, 1.0 - h.y) if h.y < 0.5 else 0.5
	func _draw() -> void:
		_t += get_process_delta_time()
		var r := Rect2(Vector2.ZERO, size)
		draw_rect(r, Color("5a93a8"))
		var s := _side()
		draw_texture_rect(UiMap.picture(), Rect2(_on(Vector2.ZERO), Vector2(s, s)), false)
		var k := clampf(0.62 + 0.38 * _near, 0.8, 1.7)
		for m: Dictionary in UiMap.marks():
			if m.kind != "area": continue
			var p := _on(UiMap.uv(m.at.x, m.at.z))
			var rr := maxf(9.0, float(m.r) / UiMap.wide() * s)
			var on: bool = (quest == "" or m.get("id", "") == quest) and mob == ""
			draw_circle(p, rr, Color(1.0, 0.78, 0.18, 0.46 if on else 0.16), true, -1.0, true)      # gold, as on the small map: blue looked like a lake
			draw_arc(p, rr, 0.0, TAU, 48, Color(0.42, 0.20, 0.03, 0.9 if on else 0.35), 2.5, true)
		for h: Dictionary in _homes:
			var p := _on(UiMap.uv(h.at.x, h.at.y))
			var rr := maxf(12.0, float(h.r) / UiMap.wide() * s)
			draw_circle(p, rr + 3.0 * sin(_t * 2.6), Color(1.0, 0.72, 0.14, 0.42), true, -1.0, true)
			draw_arc(p, rr + 3.0 * sin(_t * 2.6), 0.0, TAU, 64, Color(0.42, 0.20, 0.03, 0.95), 3.0, true)
		if _near < 2.3:
			for z: Dictionary in Zones.zones():
				var p := _on(UiMap.uv(z.x, z.z)) - Vector2(0, 24)
				for q: Dictionary in Zones.hubs():      # over its hub's mark, never across it
					var hp := _on(UiMap.uv(q.x, q.z))
					if absf(hp.x - p.x) < 130.0 and hp.y - p.y > -64.0 and hp.y - p.y < 64.0: p.y = hp.y - 46.0
				if p.y > -40.0 and p.y < 26.0: p.y = 26.0      # not cut by the board's upper edge
				var size_ := roundi(23 * minf(k, 1.25))
				while size_ > 13 and UiLook.wide(z.name, size_, UiLook.title) > s / 3.0 - 14.0: size_ -= 1      # never into the next zone
				_ink(z.name, p, size_, UiLook.title)
				var lv := "%d - %d" % [z.levels[0], z.levels[1]] if int(z.levels[0]) != int(z.levels[1]) else "%d" % int(z.levels[0])
				var here := Sheet.level >= int(z.levels[0]) - 1 and Sheet.level <= int(z.levels[1]) + 1
				_ink("Level " + lv, p + Vector2(0, 19), 15, UiLook.strong, Color("2d7a2a") if here else Color("9c2f22") if int(z.levels[0]) > Sheet.level else Color("4b4256"))
		else:
			for a: Dictionary in Zones.areas(): _ink(a.name, _on(UiMap.uv(a.x, a.z)), 15, UiLook.strong)
		var he := _on(UiMap.uv(Main.it.hero.at.x, Main.it.hero.at.z))
		for h: Dictionary in Zones.hubs():
			var p := _on(UiMap.uv(h.x, h.z))
			draw_circle(p, 5.0 * minf(k, 1.3), Color("3a2a30"), true, -1.0, true)
			draw_circle(p, 3.2 * minf(k, 1.3), Color("f6e3ae"), true, -1.0, true)
			_ink(h.name, p + Vector2(0, 38 if p.distance_to(he) < 30.0 else 20), 14, UiLook.strong, Color("51343a"))
		for m: Dictionary in _few():
			var p := _on(UiMap.uv(m.at.x, m.at.z))
			if m.kind == "waystone":
				if m.unlit:
					UiMap.hollow(self, p - Vector2(0, 3), 1.05 * minf(k, 1.25))
					continue
				var on: bool = not _over.is_empty() and _over.get("id", "") == m.get("id", "") and _over.kind == "waystone"
				if travels: UiLook.put(self, "glow", p, 66.0 + 8.0 * sin(_t * 4.0), Color(0.2, 1.0, 0.95, 0.75 if on else 0.5))
				else: UiLook.put(self, "glow", p - Vector2(0, 3), 46.0, Color(0.2, 1.0, 0.95, 0.6))
				UiLook.put(self, "gem", p - Vector2(0, 3), 18.0 if not on else 23.0)
				continue
			UiMap.draw_mark(self, m, p - Vector2(0, 6), k * 0.95)
		for q: Dictionary in _homes:
			var p := _on(UiMap.uv(q.at.x, q.at.y))
			_face(p, clampf(float(q.r) / UiMap.wide() * s * 0.74, 24.0, 40.0))
			_ink(q.area, p + Vector2(0, clampf(float(q.r) / UiMap.wide() * s * 0.74, 24.0, 40.0) + 21.0), 17, UiLook.strong, Color("51240a"))
		var h := Main.it.hero
		var me := _on(UiMap.uv(h.at.x, h.at.z))
		UiLook.put(self, "glow", me, 60.0 + 6.0 * sin(_t * 3.0), Color(1.0, 0.9, 0.5, 0.65))
		UiMap.draw_him(self, me, h.yaw, 1.25)
		UiBox.nine(get_canvas_item(), "bar_rim", r)
	func show_mob(id: String) -> void:
		mob = id
		_homes = UiBeastLore.homes(id) if id else []
	func told() -> String:
		return "%s: %s" % [UiBeastLore.row(mob).get("name", ""), ", ".join(_homes.map(func(q: Dictionary) -> String: return "%s in %s" % [q.area, Zones.one(q.zone).get("name", "")]))]
	## Its picture in a golden ring; a dark shape until he has felled one.
	func _face(p: Vector2, r: float) -> void:
		var round_ := PackedVector2Array()
		for i in 40: round_.append(Vector2.from_angle(TAU * i / 40.0))
		draw_circle(p, r + 3.5, Color("3a2413"), true, -1.0, true)
		draw_circle(p, r + 2.0, UiLook.hue("metal"), true, -1.0, true)
		draw_circle(p, r, Color("8fa6dc") if UiBeastLore.known(mob) else Color("7d8cc4"), true, -1.0, true)
		var t := UiBeastLore.pic(mob)
		if t == null: return
		var k := maxf(t.get_width(), t.get_height()) * 1.06
		var uv := PackedVector2Array()
		var at_ := PackedVector2Array()
		for q in round_:      # what of the ring lies beyond the picture is left out
			var u: Vector2 = (q * 0.5 * k + t.get_size() * 0.5).clamp(Vector2.ZERO, t.get_size())
			uv.append(u / t.get_size())
			at_.append(p + (u - t.get_size() * 0.5) / k * 2.0 * r)
		draw_colored_polygon(at_, Color.WHITE if UiBeastLore.known(mob) else Color(0.07, 0.08, 0.22), uv, t)
	## Marks that would lie upon each other are one: what can be handed in before what is new.
	func _few() -> Array:
		var o := []
		var rank := func(m: Dictionary) -> int: return 0 if m.kind == "waystone" else (3 if m.kind == "?" else 2 if m.kind == "!" else 1) - (2 if m.get("dim", false) else 0)
		for m: Dictionary in UiMap.marks():
			if m.kind == "area": continue
			var p := _on(UiMap.uv(m.at.x, m.at.z))
			var with := -1
			for i in o.size(): if (o[i].kind == "waystone") == (m.kind == "waystone") and _on(UiMap.uv(o[i].at.x, o[i].at.z)).distance_to(p) < 17.0: with = i
			if with < 0: o.append(m)
			elif rank.call(m) > rank.call(o[with]): o[with] = m
		return o
	func _ink(w: String, p: Vector2, s: int, f: Font, c := Color("3a2c44")) -> void:
		var n := UiLook.wide(w, s, f)
		draw_string_outline(f, p - Vector2(n * 0.5, 0), w, HORIZONTAL_ALIGNMENT_LEFT, -1, s, 8, Color(0.99, 0.95, 0.82, 0.92))
		draw_string(f, p - Vector2(n * 0.5, 0), w, HORIZONTAL_ALIGNMENT_LEFT, -1, s, c)
	func _under(p: Vector2) -> Dictionary:
		var best := {}
		var least := 20.0
		for m: Dictionary in UiMap.marks():
			if m.kind == "area": continue
			var d := _on(UiMap.uv(m.at.x, m.at.z)).distance_to(p)
			if d < least:
				least = d
				best = m
		if best: return best
		for m: Dictionary in UiMap.marks():
			if m.kind == "area" and _on(UiMap.uv(m.at.x, m.at.z)).distance_to(p) < maxf(9.0, float(m.r) / UiMap.wide() * _side()): return m
		return {}
	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseMotion:
			if _held:
				_moved += e.relative.length()
				_aim = null
				_mid -= e.relative / _side()
				_keep()
				return
			_over = _under(e.position)
			if _over.is_empty(): return Ui.it.tip.away(self)
			var name_ := ""
			if _over.get("id", "") and _over.kind in ["!", "?", "area"]: name_ = str(UiQuestTools.row(str(_over.id)).get("name", ""))
			var w := str(_over.get("words", ""))
			if _over.get("unlit", false): Ui.it.tip.lay(UiCard.words(w, "Touch it to travel here."), self)
			elif _over.kind == "waystone": Ui.it.tip.lay(UiCard.words(w, "A waystone you know." + ("" if travels else "\nTouch any waystone to travel here."), "Click to travel" if travels else ""), self)
			else: Ui.it.tip.lay(UiCard.words(name_ if name_ else w, w if w != name_ else ""), self)
		elif e is InputEventMouseButton:
			accept_event()
			match e.button_index:
				MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN:
					if not e.pressed: return
					_aim = null
					var at: Vector2 = _mid + (e.position - size * 0.5) / _side()
					_near = clampf(_near * (1.22 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0 / 1.22), _least(), 6.0)
					_mid = at - (e.position - size * 0.5) / _side()
					_keep()
				MOUSE_BUTTON_LEFT:
					_held = e.pressed
					if e.pressed: _moved = 0.0
					elif _moved < 6.0:
						var m := _under(e.position)
						if travels and m and m.kind == "waystone" and not m.unlit:
							Ui.shut("map")
							Folk.travel(m.id)
