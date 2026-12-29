class_name UiWare
extends Control
## One thing on a stall: its picture, name and price; a press buys it.

var i := 0
var _over := false

func _init(i_: int) -> void:
	i = i_
	custom_minimum_size = Vector2(200, 58)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mouse_exited.connect(func() -> void:
		_over = false
		if not Ui.touching: Ui.it.tip.away())

func _q() -> Dictionary: return Bag.row(UiShopTools.now().sells[i])
func _process(_dt: float) -> void: if is_visible_in_tree(): queue_redraw()

func _draw() -> void:
	if i >= UiShopTools.now().get("sells", []).size(): return
	var q := _q()
	var s: Dictionary = UiShopTools.now().sells[i]
	var gone: bool = s.get("n", 1) == 0
	if _over: draw_rect(Rect2(Vector2.ZERO, size), UiLook.hue("metal", 0.16))
	UiCells.draw_place(self, Rect2(4, 4, 50, 50), q.merged({"n": int(s.get("n", 1)), "dim": gone}, true))
	var kind := str(q.get("rare", "common"))
	var p := UiShopTools.price(q)
	var s_ := UiLook.size + 1
	while s_ > 12 and UiLook.wide(q.name, s_, UiLook.strong) > size.x - 116.0 - UiLook.wide(str(p), UiLook.size + 2, UiLook.strong): s_ -= 1
	UiLook.write(self, q.name, Vector2(66, 26), s_, UiLook.on_page("ink" if kind == "common" else kind), UiLook.strong)
	UiLook.write(self, "Sold out" if gone else Bag.sort_words(q), Vector2(66, 46), UiLook.size - 3, UiLook.hue("ink_soft"), UiLook.soft)
	UiLook.write(self, str(p), Vector2(size.x - 40, 36), UiLook.size + 2, UiLook.on_page("ink" if Bag.coins >= p else "bad"), UiLook.strong, 1.0)
	UiLook.draw_icon(self, "coin", Vector2(size.x - 20, 29), 30.0)

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and not Ui.touching and not _over:
		_over = true
		Ui.card(_q().merged({"foot": "Press to buy"}, true))
	elif e is InputEventMouseButton and not e.pressed and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		if Ui.touching: Ui.it.tip.lay(_q(), [["Buy for %d" % UiShopTools.price(_q()), func() -> void: UiShopTools.buy(i)]], get_global_rect())
		else: UiShopTools.buy(i)
