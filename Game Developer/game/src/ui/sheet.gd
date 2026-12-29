extends UiPanel
## His own page: himself, what he wears, and what it adds up to. More lines: Ui.lines.append(func(): return [["Strength", "14"]])

const LEFT := ["head", "neck", "body", "cloak", "hands"]
const RIGHT := ["ring", "legs", "feet", "hand", "off"]
var _said: GridContainer
var _told := []

func make() -> void:
	heading = "Hero"
	wide = 430.0
	side = 0.0
	pauses = false
	dark = 0.0
	sound = ""
	begin_page()
	begin_row(10).alignment = BoxContainer.ALIGNMENT_CENTER
	_side(LEFT)
	put(UiHero.new())
	_side(RIGHT)
	end()
	end()
	begin_page()
	_said = GridContainer.new()
	_said.columns = 4
	_said.add_theme_constant_override("h_separation", 14)
	put(_said)
	end()

func _side(l: Array) -> void:
	var c := cells(1, l.size(), func(i: int) -> Dictionary: return Bag.row(Bag.gear[l[i]]).merged({"foot": "Right button: take off"}, true) if Bag.gear.has(l[i]) else {})
	c.px = 52.0
	c.empty = l.map(func(w: String) -> String: return Bag.GEAR[w])
	c.carry = "gear"
	c.gives = func(i: int) -> Dictionary: return {"w": l[i]}
	c.use = func(i: int) -> void: Bag.strip(l[i])
	c.takes = func(i: int, d: Dictionary) -> bool: return d.from == "bag" and Bag.where(d.q) == l[i]
	c.take = func(_i: int, d: Dictionary) -> void: Bag.wear(int(d.i))
	c.acts = func(i: int) -> Array: return [["Take off", func() -> void: Bag.strip(l[i])]]

func fresh() -> void: _told = []

func tick(_dt: float) -> void:
	var h := Main.it.hero
	var l := [["Health", "%d / %d" % [ceili(h.hp), roundi(h.hp_max)]], ["Breath", "%d / %d" % [ceili(h.breath), roundi(h.breath_max)]], ["Blow", UiCard.num(h.more("blow") + float(Fight.row(h.weapon).get("d", 0.0)))], ["Armour", UiCard.num(h.more("armour"))]]
	if Ui.level: l.push_front(["Level", str(Ui.level)])
	for f in Ui.lines: l.append_array(f.call())
	if l == _told: return
	_told = l
	clear(_said)
	for q: Array in l:
		for i in 2:
			var t := Label.new()
			t.text = str(q[i])
			t.theme_type_variation = "InkSoft" if i == 0 else "Ink"
			t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			_said.add_child(t)
