extends RpgBoard
## The bag (Tab): what he wears round himself as he stands, his numbers, and under it all he carries. He walks about while it is open.
## The right button (or two presses) does what is meant where he is: puts it on; at a stall it sells, at the warehouse it stores, at the forge it is laid on the anvil.

const LEFT := ["weapon", "off", "head", "body"]
const RIGHT := ["hands", "feet", "ring", "amulet"]
const ACROSS := 10

var _rows := []
var _worn := {}
var _more := []
var _bag: UiCells
var _other: UiCells
var _sums: Control
var _points: Container
var _junk: Button
var _weight: Label

func make() -> void:
	heading = "Bag"
	wide = 660.0
	side = 1.0
	high = 0.0                      # clear of the belt
	pauses = false
	dark = 0.0
	sound = "bag_open"
	begin_page()
	begin_row(14)
	_gear(LEFT)
	var h := UiHero.new()
	h.custom_minimum_size = Vector2(168, 262)
	put(h)
	_gear(RIGHT)
	begin_column(1.3)
	_sums = Control.new()
	_sums.custom_minimum_size = Vector2(214, 262)
	_sums.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sums.draw.connect(_draw_sums)
	put(_sums)
	end()
	end()
	_points = begin_flow(6)
	end()
	end()
	_bag = put(RpgCells.new(ACROSS, 40, func(i: int) -> Dictionary: return _rows[i] if i < _rows.size() else {}))
	_bag.px = 51.0
	_bag.use = func(i: int) -> void: _use(_rows[i].piece)
	_bag.carry = "rpg_bag"
	_bag.takes = func(_i: int, d: Dictionary) -> bool: return d.from in ["rpg_gear", "rpg_store"]
	_bag.take = func(_i: int, d: Dictionary) -> void:
		if d.from == "rpg_gear": told("" if S.take_off(d.q.piece.slot) else "no room in the bag", "", "unlay")
		else: told("" if S.fetch(d.q.piece) else "no room in the bag", "", "lay")
	_bag.acts = func(i: int) -> Array: return [[_verb(), func() -> void: _use(_rows[i].piece)]]
	_other = cells(ACROSS, 10, func(i: int) -> Dictionary: return _more[i] if i < _more.size() else {})
	_other.px = 51.0
	_other.use = _use_other
	_other.acts = func(i: int) -> Array: return [["Drink", func() -> void: _use_other(i)]] if _more[i].has("flask") else []
	begin_row(10)
	purse()
	_weight = note("", "Small")
	_weight.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	fill()
	_junk = button("Sell what is no use", func() -> void: K.sell_junk())
	button("Sort", func() -> void:
		S.sort()
		Snd.play("lay", 0.6)
		fresh())
	end()

func _gear(slots: Array) -> void:
	var c := cells(1, slots.size(), func(i: int) -> Dictionary: return _worn.get(slots[i], {}))
	c.empty = slots.map(func(s: String) -> String: return RpgThings.SLOT_ICON[s])
	c.px = 61.0
	c.carry = "rpg_gear"
	c.takes = func(i: int, d: Dictionary) -> bool: return d.from == "rpg_bag" and d.q.piece.slot == slots[i]
	c.take = func(_i: int, d: Dictionary) -> void: _put_on(d.q.piece)
	c.use = func(i: int) -> void:
		var p: Dictionary = S.d.gear[slots[i]]
		if Ui.panel == "rpg_forge": Ui.get_panel("rpg_forge").lay(p)
		else: told("" if S.take_off(slots[i]) else "no room in the bag", "", "unlay")
	c.acts = func(i: int) -> Array: return [["Take off", func() -> void: c.use.call(i)]]
	c.size_flags_vertical = Control.SIZE_SHRINK_CENTER

func _verb() -> String: return {"rpg_stall": "Sell", "rpg_store": "Store", "rpg_forge": "To the anvil"}.get(Ui.panel, "Wear")

func fresh() -> void:
	var stall := Ui.panel == "rpg_stall"
	var foot: String = "Right button: " + {"rpg_stall": "sell it", "rpg_store": "leave it here", "rpg_forge": "lay it on the anvil"}.get(Ui.panel, "put it on")
	_rows = S.d.bag.map(func(p: Dictionary) -> Dictionary:
		var o := {"foot": foot, "dim": S.unfit(p) != "", "up": RpgThings.better_mark(S, p)}
		if stall: o["price"] = roundi(RpgTrade.worth(S, p))
		return RpgThings.piece(S, p, o))
	_worn = {}
	for s: String in S.d.gear: _worn[s] = RpgThings.piece(S, S.d.gear[s], {"plain": true, "foot": "Right button: " + ("lay it on the anvil" if Ui.panel == "rpg_forge" else "take it off")})
	_more = []
	for of: String in ["health", "mana", "recall"]:
		if S.d.flasks[of] > 0: _more.append(RpgThings.flask(S, of, S.d.flasks[of]).merged({"foot": "Right button: drink"}))
	if S.d.stones > 0: _more.append(RpgThings.stones(int(S.d.stones)))
	for id: String in S.d.gems: for step in S.d.gems[id].size(): if S.d.gems[id][step] > 0: _more.append(RpgThings.gem(S, id, step, int(S.d.gems[id][step])))
	_bag.count = maxi(40, ceili(_rows.size() / float(ACROSS)) * ACROSS)
	_other.count = maxi(ACROSS, ceili(_more.size() / float(ACROSS)) * ACROSS)
	for c: UiCells in [_bag, _other]: c.update_minimum_size()
	_weight.text = "%d of %d" % [roundi(S.weighs()), roundi(S.carries())]
	_junk.visible = stall
	_sums.queue_redraw()
	_lay_points()

# ---- his numbers ----

func _draw_sums() -> void:
	var T := S.stats()
	var w := _sums.size.x
	var y := 18.0
	UiLook.write(_sums, "%s, level %d" % [S.row().name, S.d.level], Vector2(0, y), UiLook.size + 2, UiLook.hue("ink"), UiLook.strong)
	y += 26.0
	for q: Array in [["Damage", n(T.attack)], ["Critical", "%.1f %%" % (T.crit * 100.0)], ["Speed", "%d %%" % roundi(T.haste * 100.0)], ["Health", n(T.hp)], ["Mana", n(T.mana)], ["Armour", "%s  (-%d %%)" % [n(T.armour), roundi((1.0 - RpgRules.through(T.armour, S.d.level)) * 100.0)]], ["Dodge", "%.1f %%" % (T.sum.dodge * 100.0)]]:
		UiLook.write(_sums, q[0], Vector2(0, y), UiLook.size - 1, UiLook.hue("ink_soft"), UiLook.soft)
		UiLook.write(_sums, q[1], Vector2(w, y), UiLook.size - 1, UiLook.hue("ink"), UiLook.strong, 1.0)
		y += 21.0
	y += 8.0
	for s: String in RpgThings.STAT:
		UiLook.write(_sums, RpgThings.STAT[s], Vector2(0, y), UiLook.size - 1, UiLook.hue("ink_soft"), UiLook.soft)
		UiLook.write(_sums, n(T.stat[s]), Vector2(w, y), UiLook.size - 1, UiLook.hue("ink"), UiLook.strong, 1.0)
		y += 21.0

## Points for his four strengths: by themselves as his class suggests, or by his own hand.
func _lay_points() -> void:
	clear(_points)
	_points.visible = S.d.level > 1
	if S.d.level < 2: return
	var was := into
	var page := _on_page
	into = _points
	_on_page = 1
	var own: bool = S.d.by_hand
	if own:
		note("Points: %d" % S.points_left(), "Ink")
		if S.points_left() > 0: for s: String in RpgThings.STAT: button("+ " + RpgThings.STAT[s], func() -> void: if S.spend(s): told("", "", "tap"), "Chip")
		else: button("As the %s does" % S.row().name.to_lower(), _own.bind(false), "Chip")
	else: button("Set the points myself", _own.bind(true), "Chip")
	into = was
	_on_page = page

func _own(yes: bool) -> void:
	S.own_points(yes)
	told("", "", "tap")

# ---- using ----

func _use(p: Dictionary) -> void:
	match Ui.panel:
		"rpg_stall":
			var got := RpgTrade.sell(S, p)
			told("", "%s sold for %d" % [S.title(p), roundi(got)])
		"rpg_store": told("" if S.store(p) else "no room here", "", "lay")
		"rpg_forge": Ui.get_panel("rpg_forge").lay(p)
		_: _put_on(p)

func _put_on(p: Dictionary) -> void:
	var no := S.unfit(p)
	told(("it is yours " + no if no.begins_with("at level") else no) if no else ("" if S.wear(p) else "no room in the bag"), "", "armour_on")

func _use_other(i: int) -> void:
	var q: Dictionary = _more[i]
	if not q.has("flask"): return
	if q.flask != "recall": return K.powers.drink(q.flask)
	Ui.close()
	K.recall()
