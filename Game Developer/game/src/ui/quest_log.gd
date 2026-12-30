extends UiPanel
## The quests he has taken: at the left all of them by zone, at the right the one he looks at. Owner: Glenn.

var chosen := ""
var _list: VBoxContainer
var _page: VBoxContainer

func make() -> void:
	heading = "Quests"
	wide = 720.0
	tall = 460.0
	place = "left"
	near = true
	pauses = false
	sound = "book_open"
	shuts = "book_close"

func fresh() -> void:
	clear()
	if what is String and what:
		chosen = what
		what = null
	var L := []
	for q in Quests.log:
		var c := UiQuestTools.card(q.id)
		if c: L.append([c, q])
	if L.is_empty():
		gap(30)
		note("You have taken no quests. Look for the golden sign over people's heads.").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		return
	if not L.any(func(q: Array) -> bool: return q[0].id == chosen): chosen = L[0][0].id
	L.sort_custom(func(a: Array, b: Array) -> bool: return str(a[0].zone) + "%03d" % int(a[0].level) < str(b[0].zone) + "%03d" % int(b[0].level))
	begin_row(12)
	var c := begin_column(0.72, 3)
	c.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	var zone := ""
	for q: Array in L:
		if str(q[0].zone) != zone:
			zone = str(q[0].zone)
			note(str(Zones.one(zone).get("name", zone.capitalize())), "Small")
		var id: String = q[0].id
		var b := button("", func() -> void:
			chosen = id
			fresh.call_deferred(), "Row", "page")
		b.custom_minimum_size = Vector2(0, 32)
		var on := id == chosen
		b.draw.connect(func() -> void:
			if on: UiLook.lay(b, "line_on", Rect2(Vector2.ZERO, b.size))
			UiLook.write(b, str(int(q[0].level)), Vector2(24, 21), 14, UiHud.danger(int(q[0].level)), UiLook.strong, 0.5)
			UiLook.write_in(b, q[0].name, Vector2(42, 21), b.size.x - (74 if q[1].get("ready", false) else 50), 16, UiLook.hue("text"), UiLook.strong if on else UiLook.text, 0.0)
			if q[1].get("ready", false): b.draw_texture_rect(UiPlates.mark_pic("?", true), Rect2(b.size.x - 28, 4, 24, 24), false))
	end()
	var p := begin_page("Parch")
	p.size_flags_stretch_ratio = 1.0
	var card := UiQuestTools.card(chosen)
	UiQuestPage.lay(self, card, "log")
	gap(4)
	var r := begin_row(8)
	r.alignment = BoxContainer.ALIGNMENT_CENTER
	var e := UiQuestTools.entry(chosen)
	button("Do not follow" if e.get("tracked", true) else "Follow", func() -> void:
		UiQuestTools.track(chosen, not UiQuestTools.entry(chosen).get("tracked", true))
		fresh.call_deferred(), "Chip")
	button("Show on the map", func() -> void:
		var id := chosen
		Ui.open("map", {"quest": id}), "Chip")
	button("Drop", func() -> void: Ui.ask("Drop \"%s\"? What you have done for it is lost." % card.name, "Drop it", func() -> void: Quests.drop(card.id)), "Chip")
	end()
	end()
	end()
