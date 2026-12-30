class_name UiBeastTile
extends Control
## One creature on a page of the Book of Beasts: its picture on a pool of light, its name, how many he has felled and the ribbons for it. Until he has felled one: a shape cut out of the night, and "???" with the place where it lives.
## fill goes from 0 to 1 when it is looked at for the first time after that. Owner: Vera.

signal pressed(id: String)

const FILL := 1.05                ## seconds in which it fills with colour
const WORDS := 46.0               ## so high are the words under it

var id := ""
var hue := Color("8fb0ff")        ## the light of its land
var great := false                ## a boss: larger letters
var things: Array = []            ## in the search: what it leaves of what he looks for
var place := false                ## all here leave the same one thing: where each lives is told instead
var fill := 0.0
var waits := -1.0                 ## seconds until it begins to fill; under nought: it does not
var _pic: Control
var _mat: ShaderMaterial
var _tex: Texture2D
var _over := false
var _up := 0.0
var _here := 0.0                  ## it comes in softly when its picture has been read
var _t := 0.0
var _name: Array = []
var _stale := true                ## only what has changed is drawn anew

func _init(id_: String, hue_: Color, great_ := false) -> void:
	id = id_
	hue = hue_
	great = great_
	_name = UiBeastLore.named(id)
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	_t = float(absi(hash(id)) % 100)
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://ui/beasts/night.gdshader")
	_mat.set_shader_parameter("light", hue)
	_mat.set_shader_parameter("seed", float(absi(hash(id)) % 97))
	_pic = Control.new()
	_pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pic.material = _mat
	_pic.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_pic.draw.connect(func() -> void: if _tex: _pic.draw_texture_rect(_tex, Rect2(Vector2.ZERO, _pic.size), false, Color(1, 1, 1, _here)))
	add_child(_pic)
	resized.connect(func() -> void: _stale = true)
	mouse_entered.connect(func() -> void:
		_over = true
		Ui.sound("hover", 0.3)
		Ui.it.tip.lay(card(), self))
	mouse_exited.connect(func() -> void:
		_over = false
		Ui.it.tip.away(self))
	again()

## What he has felled may have changed.
func again() -> void:
	var on := UiBeastLore.known(id)
	if on and not UiBeastLore.seen.has(id):
		if waits < 0.0 and fill <= 0.0: waits = 0.45
	else: fill = 1.0 if on else 0.0
	_stale = true

func card() -> Dictionary:
	var on := UiBeastLore.known(id) and fill > 0.5
	var n := UiBeastLore.felled(id)
	var L := []
	for h: Dictionary in UiBeastLore.homes(id): L.append({"l": h.area, "r": str(Zones.one(h.zone).get("name", "")) if things else ""})
	if on: L.append({"l": "%s felled" % UiLook.num(n), "colour": "accent"})
	return {"title": str(UiBeastLore.row(id).get("name", id)) if on else "???", "colour": UiLook.hue("head"), "sub": UiBeastLore.level_words(id), "right": "Rare" if UiBeastLore.is_rare(id) else "Boss" if UiBeastLore.is_boss(id) else UiBeastLore.race(id), "lines": L, "foot": "" if on else "Fell one to see it"}

## Where the picture stands: on the ground over the words, as large as there is room for; the small ones a little smaller than the tall ones.
func _room() -> Rect2: return Rect2(6.0, 4.0, size.x - 12.0, size.y - _low() - 14.0)
func _low() -> float: return WORDS + (18.0 if place else 0.0)

func tick(dt: float) -> void:
	_t += dt
	if _tex == null:
		_tex = UiBeastLore.pic(id)
		if _tex == null and ResourceLoader.exists("res://ui/beasts/%s.webp" % id): return
	var was := Vector3(_here, _up, fill)
	if _tex: _here = minf(1.0, _here + dt * 8.0)
	_up = move_toward(_up, 1.0 if _over else 0.0, dt * 7.0)
	if waits >= 0.0 and _here >= 1.0:
		waits -= dt
		if waits < 0.0:
			UiBeastLore.see(id)
			fill = 0.001
			Ui.sound("ready", 0.7)
	elif fill > 0.0 and fill < 1.0:
		fill = minf(1.0, fill + dt / FILL)
		if fill >= 1.0 and _over: Ui.it.tip.lay(card(), self)
	if was != Vector3(_here, _up, fill) or _stale:
		_stale = false
		_mat.set_shader_parameter("fill", smoothstep(0.0, 1.0, fill) if fill < 1.0 else 1.0)
		_place()
		queue_redraw()
	elif UiBeastLore.is_rare(id): queue_redraw()

func _place() -> void:
	if _tex == null: return
	var r := _room()
	var s := _tex.get_size()
	var tall := float(UiBeastLore.row(id).get("tall", 1.5))
	var k := minf(r.size.x / s.x, r.size.y / s.y) * (1.0 if great else clampf(0.62 + 0.14 * tall, 0.72, 0.90)) * (0.965 + 0.035 * smoothstep(0.0, 1.0, _up))
	var w := (s * k).round()
	_pic.size = w
	_pic.position = Vector2(r.get_center().x - w.x * 0.5, r.end.y - w.y)
	_mat.set_shader_parameter("much", w)
	_pic.queue_redraw()

func _draw() -> void:
	var r := _room()
	var on := smoothstep(0.60, 0.95, fill)      # the old words are gone before the new ones come
	var off := 1.0 - smoothstep(0.15, 0.50, fill)
	var foot := Vector2(size.x * 0.5, r.end.y - 3.0)
	var w := clampf(_pic.size.x * 1.12, 70.0, size.x)
	draw_set_transform(foot, 0.0, Vector2(1.0, 0.26))
	UiLook.put(self, "glow", Vector2.ZERO, w * 1.55, Color(hue.lightened(0.55), 0.62 + 0.30 * _up))
	UiLook.put(self, "glow", Vector2.ZERO, w * 0.90, Color(0.01, 0.015, 0.07, 0.62))
	draw_set_transform(Vector2.ZERO)
	if _up > 0.01 or fill > 0.0 and fill < 1.0: UiLook.put(self, "glow", r.get_center(), maxf(r.size.x, r.size.y) * 1.25, Color(hue.lightened(0.45), 0.34 * maxf(_up, sin(fill * PI) if fill < 1.0 else 0.0)))
	if UiBeastLore.is_rare(id):      # a rare one has a few sparks about it, whoever it is
		for i in 5:
			var a := _t * 0.32 + i * TAU / 5.0
			UiLook.put(self, "glow", r.get_center() + Vector2(cos(a) * r.size.x * 0.44, sin(a * 1.7 + i) * r.size.y * 0.36), 9.0 + 3.0 * sin(_t * 2.1 + i * 2.0), Color(1.0, 0.86, 0.45, 0.75))
	var y := size.y - _low() + 16.0
	var big := 22 if great else 17
	var mid := size.x * 0.5
	if off > 0.0: UiLook.write(self, "???", Vector2(mid, y), big, Color(UiLook.hue("text"), 0.85 * off), UiLook.title, 0.5, 2.6)
	if on > 0.0: UiLook.write_in(self, _name[0], Vector2(mid, y), size.x - 4.0, big, Color(UiLook.hue("head"), on), UiLook.title, 0.5, 2.6)
	if UiBeastLore.is_boss(id): Icons.draw_sign(self, "skull", Vector2(mid - minf(size.x * 0.5, UiLook.wide(_name[0] if on > 0.0 else "???", big, UiLook.title) * 0.5) - 15.0, y - 7.0), 19.0, UiLook.hue("hud"))      # a boss
	if place:
		UiLook.write_in(self, str(UiBeastLore.homes(id)[0].area), Vector2(mid, y + 19.0), size.x - 4.0, 15, Color(UiLook.hue("hud"), 0.92), UiLook.strong, 0.5, 3.0)
		y += 18.0
	if things: return _finds(y + 19.0)
	if off > 0.0: UiLook.write_in(self, str(UiBeastLore.homes(id)[0].area), Vector2(mid, y + 19.0), size.x - 4.0, 15, Color(UiLook.hue("hud"), 0.92 * off), UiLook.strong, 0.5, 3.0)
	if on > 0.0:
		var n := UiLook.num(UiBeastLore.felled(id))
		var many := UiBeastLore.ribbons(id)
		var w1 := UiLook.wide(n, 16, UiLook.strong) + 4.0
		var long := w1 + UiLook.wide("felled", 13, UiLook.strong) + (7.0 + many * 13.0 if many else 0.0)
		UiLook.write(self, n, Vector2(mid - long * 0.5, y + 20.0), 16, Color(UiLook.hue("hud"), on), UiLook.strong, 0.0, 3.0)
		UiLook.write(self, "felled", Vector2(mid - long * 0.5 + w1, y + 20.0), 13, Color(UiLook.hue("text"), on), UiLook.strong, 0.0, 2.8)
		for i in many: ribbon(self, Vector2(mid + long * 0.5 - (many - i) * 13.0 + 6.5, y + 6.0), 10.0, 18.0, UiLook.hue(UiBeastLore.CLOTH[i]), on)

## What it leaves of what he looks for, and how far it is from his own level.
func _finds(y: float) -> void:
	var l: Array = UiBeastLore.levels(id)
	var words := "Level %d - %d" % l if l[0] != l[1] else "Level %d" % l[0]      # a bare number beside a thing reads as how many of it
	var n := 0 if place else mini(3, things.size())
	var long := UiLook.wide(words, 16, UiLook.strong) + (8.0 + n * 29.0 if n else 0.0)
	var x := size.x * 0.5 - long * 0.5
	UiLook.write(self, words, Vector2(x, y + 2.0), 16, UiHud.danger(int(l[0])), UiLook.strong, 0.0, 3.0)
	x += long - n * 29.0
	for i in n:
		var q := Rect2(x + i * 29.0, y - 16.0, 26.0, 26.0)
		UiCells.draw_place(self, q, {"icon": UiBeastLore.thing(things[i]).icon} if UiBeastLore.known(id) or not things[i] in UiBeastLore.loot(id).get("own", []) else {}, false, Icons.made(things[i])[0])

## A small ribbon that hangs: its cloth, a fold of light, the cut end.
static func ribbon(c: CanvasItem, at: Vector2, w: float, h: float, cloth: Color, a := 1.0, hollow := false) -> void:
	var x := w * 0.5
	var p := PackedVector2Array([at + Vector2(-x, 0), at + Vector2(x, 0), at + Vector2(x, h), at + Vector2(0, h - x * 0.9), at + Vector2(-x, h)])
	if hollow:
		c.draw_polyline(p + PackedVector2Array([p[0]]), Color(UiLook.hue("dim"), 0.55 * a), 1.4, true)
		return
	c.draw_polyline(p + PackedVector2Array([p[0]]), Color(UiLook.hue("edge"), 0.85 * a), 3.0, true)
	c.draw_colored_polygon(p, Color(cloth.darkened(0.12), a))
	c.draw_colored_polygon(PackedVector2Array([p[0], at + Vector2(-x * 0.25, 0), at + Vector2(-x * 0.25, h - x * 0.75), p[4]]), Color(cloth.lightened(0.30), a))
	c.draw_line(p[0] + Vector2(0, 1), p[1] + Vector2(0, 1), Color(UiLook.hue("metal"), a), 2.4)

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		if not e.pressed and _over: pressed.emit(id)
