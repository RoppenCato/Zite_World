extends UiPanel
## The great map: a painted page for each land, and the world to choose them from (UiMapPage). It opens on the land he is in, and he runs on while it stands there.
## what: {"travel": true} at a waystone: a click on a town he knows brings him there. {"quest": id} opens where one leads. {"mob": id} rings the grounds of a creature, with its picture on them
## (from the Book of Beasts). Owner: Vera.

const OVER := 26.0              ## room over it, for the plate with its name

var _pic: UiMapPage

func make() -> void:
	place = "mid"
	pauses = false
	bare = true
	sound = "map_open"
	shuts = "map_close"
	_pic = UiMapPage.new()
	put(_pic)

func travels() -> bool: return what is Dictionary and what.get("travel", false)

func fresh() -> void:
	fit()
	_pic.travels = travels()
	_pic.quest = str(what.quest) if what is Dictionary and what.has("quest") else ""
	_pic.show_mob(str(what.mob) if what is Dictionary and what.has("mob") else "")
	_pic.hint = _pic.told() if _pic.mob else "Click a town whose waystone you know" if travels() else ""
	_pic.begin()
	_pic.tick(0.0)

## Three wide and two high, as large as there is room for over his bars.
func fit() -> void:
	if _scroll == null: return
	var g := Ui.stage()
	var h := g.size.y - OVER - LOW
	var w := minf(h * 1.5, g.size.x - 40.0)
	var s := Vector2(w, w / 1.5).round()
	_head.visible = false
	_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.clip_contents = false
	_scroll.custom_minimum_size = s
	body.custom_minimum_size = s
	if _pic.custom_minimum_size != s:
		_pic.custom_minimum_size = s
		_pic.size = s
	if size != s: size = s
	position = Vector2(g.position.x + (g.size.x - s.x) * 0.5, OVER + maxf(0.0, (h - s.y) * 0.45)).round()

func tick(dt: float) -> void: _pic.tick(dt)
func gone() -> void: UiPages.only([UiPages.at(Main.it.hero.at.x, Main.it.hero.at.z)])
