extends UiPanel
## The whole map. The wheel goes nearer, a held button moves it. What lies on it comes from Ui.mark and Ui.zone.

var _m: UiBigMap

func make() -> void:
	heading = "Map"
	pauses = false
	dark = 0.25
	sound = "page"
	wide = 1000.0
	_m = put(UiBigMap.new())

func come() -> void:
	super()
	_m.near = 1.0
	_m.off = Vector2.ZERO

func tick(_dt: float) -> void:
	var g := Ui.size()
	_m.custom_minimum_size.y = clampf(g.y - 170.0, 200.0, (g.x - 16.0) * 1.4 if g.x < g.y else 1000.0)
	if g.x > g.y: wide = minf(g.x - 16.0, _m.custom_minimum_size.y + 62.0)
