extends UiPanel
## Himself with his ten places round him, the four pegs for bags under him, and what his numbers do. A right click takes a piece off; one is drawn here from the bags to wear it. Owner: Glenn.

const LEFT := ["head", "shoulders", "chest", "hands"]
const RIGHT := ["legs", "feet", "trinket1", "trinket2"]
const LOW_ := ["weapon", "offhand"]
const FAINT := {"head": "head", "shoulders": "shoulders", "chest": "chest", "hands": "hands", "legs": "legs", "feet": "feet", "weapon": "sword", "offhand": "shield", "trinket1": "trinket", "trinket2": "trinket"}

var _hero: UiHero
var _cells: Array[UiCells] = []
var _nums: VBoxContainer
var _sub: Label

func make() -> void:
	heading = "Character"
	wide = 560.0
	place = "left"
	pauses = false
	_sub = note("", "Small")
	_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	begin_row(10)
	_row(LEFT, 1)
	var c := begin_column(1.0, 6)
	_hero = UiHero.new()
	_hero.custom_minimum_size = Vector2(300, 236)
	var g := Control.new()
	g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	g.show_behind_parent = true      # light behind him, not over him: his armour may be as dark as the glass
	g.draw.connect(func() -> void: UiLook.put(g, "glow", _hero.size * Vector2(0.5, 0.52), 400.0, Color(0.42, 0.62, 1.0, 0.75)))
	_hero.add_child(g)
	_hero.mouse_target = true      # a thing from the bags may be let go on himself: it finds its place
	_hero.set_drag_forwarding(Callable(), func(_p: Vector2, d: Variant) -> bool: return d is Dictionary and d.get("from", "") == "bag" and (d.get("item", {}).get("slot", "") != "" or UiBagTools.is_bag(d.get("item", {}))),
		func(_p: Vector2, d: Variant) -> void:
			if UiBagTools.is_bag(d.item): UiBagTools.hang(int(d.i))
			else: UiBagTools.wear(int(d.i)))
	c.add_child(_hero)
	var r := begin_row(0)
	r.alignment = BoxContainer.ALIGNMENT_CENTER
	_row(LOW_, 2)
	end()
	end()
	_row(RIGHT, 1)
	end()
	_pegs()
	begin_page()
	_nums = into
	end()

func _row(slots: Array, columns: int) -> void:
	var c := cells(columns, slots.size(), func(i: int) -> Dictionary: return UiScrolls.shown(UiBagTools.cell_of(Sheet.gear.get(slots[i], {})), Sheet.gear.get(slots[i], {})))
	c.px = 54.0
	c.sep = 8.0
	c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	c.empty = slots.map(func(s: String) -> String: return FAINT[s] if s != "offhand" or Sheet.cls == "warrior" else "orb")
	c.card = func(i: int) -> Dictionary: return UiCard.item(Sheet.gear[slots[i]], "Right click takes it off", 0)
	c.use = func(i: int) -> void: UiBagTools.unwear(slots[i])
	c.carry = "gear"
	c.gives = func(i: int) -> Dictionary: return {"slot": slots[i], "item": Sheet.gear[slots[i]], "icon": UiBagTools.icon(Sheet.gear[slots[i]])}
	c.takes = func(i: int, d: Dictionary) -> bool: return d.from == "gear" and _swaps(d, slots[i]) or d.from == "bag" and (_fits(d.get("item", {}), slots[i]) or slots[i] == "offhand" and UiBagTools.great(d.get("item", {})) or UiScrolls.is_scroll(d.get("item", {})) and Sheet.gear.has(slots[i]))
	c.take = func(i: int, d: Dictionary) -> void:
		if d.from == "gear": UiBagTools.swap()
		elif UiScrolls.is_scroll(d.item): UiScrolls.lay(int(d.i), {"gear": slots[i]}, c.glass_rect(i))
		else: UiBagTools.wear(int(d.i), slots[i])
	_cells.append(c)

## His two great weapons change hands: one is drawn onto the other.
static func _swaps(d: Dictionary, to: String) -> bool: return UiBagTools.pair() and to in LOW_ and d.get("slot", "") in LOW_ and d.slot != to

## Four pegs: a bag is laid on one or drawn off it. Each that hangs there has its window at the left of the main bag.
func _pegs() -> void:
	var c := cells(4, 4, func(i: int) -> Dictionary: return UiBagTools.cell_of(UiBagTools.peg(i)))
	c.px = 42.0
	c.sep = 10.0
	c.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	c.empty = ["bag", "bag", "bag", "bag"]
	c.card = func(i: int) -> Dictionary: return UiCard.item(UiBagTools.peg(i), "Right click takes it off", 0)
	c.use = UiBagTools.unhang
	c.carry = "peg"
	c.gives = func(i: int) -> Dictionary: return {"peg": i, "item": UiBagTools.peg(i), "icon": UiBagTools.icon(UiBagTools.peg(i))}
	c.takes = func(_i: int, d: Dictionary) -> bool: return d.from == "peg" or d.from == "bag" and UiBagTools.is_bag(d.get("item", {}))
	c.take = func(i: int, d: Dictionary) -> void:
		if d.from == "peg": Sheet.swap_pegs(int(d.peg), i)
		else: UiBagTools.hang(int(d.i), i)
	_cells.append(c)

static func _fits(it: Dictionary, slot: String) -> bool: return it.get("slot", "") != "" and slot.begins_with(str(it.slot))

func fresh() -> void:
	heading = Sheet.name if Sheet.name else "Character"
	_sub.text = "Level %d %s" % [Sheet.level, UiSaveTools.class_of(Sheet.cls).get("name", "")]
	for c in _cells: c.fresh()
	clear(_nums)
	into = _nums
	var S := Sheet.stats()
	var war := Sheet.cls == "warrior"
	var L := [["Health", UiLook.num(float(S.get("hp", 0))), "How much you can take before you fall. Stamina gives it."],
		["Strength" if war else "Intellect", UiLook.num(float(S.get("strength" if war else "intellect", 0))), "Every blow and every skill grows with it." if war else "Every spell grows with it, and so does your mana."],
		["Mana", UiLook.num(float(S.get("mana", 0))), "What your spells cost. It comes back by itself, faster out of battle."] if not war else ["Rage", "100", "Grows with every blow given and taken, and ebbs away when it is quiet."],
		["Stamina", UiLook.num(float(S.get("stamina", 0))), "Gives you health."],
		["Weapon damage", UiLook.num(Sheet.weapon_damage()), "Your skills take their percent of this. A blow with the weapon in your hand does %s, one every %s s." % [_from_to(S.weapon), UiCard.num(float(S.dps[2]))] if war else "Your spells take their percent of this. Your staff gives it, or your wand and your orb, and your Intellect."],
		["Armour", UiLook.num(float(S.get("armour", 0))), "Holds off %d %% of a plain blow from one of your own level." % roundi(float(S.get("held", 0.0)) * 100.0)],
		["Critical", "%.1f %%" % float(S.get("crit", 0)), "The chance that a blow or a spell strikes for %.1f times as much." % float(S.get("crit_mult", 2.0))],
		["Haste", "%.1f %%" % float(S.get("haste", 0)), "You swing and cast so much faster, and wait so much less between."]]
	if S.get("off"): L.insert(5, ["Off hand", UiLook.num((float(S.off[0]) + float(S.off[1])) * 0.5), "A blow of your second weapon does %s. It swings by itself, every %s s." % [_from_to(S.off), UiCard.num(float(S.off[2]))]])
	for k: Array in [["leech", "Life drawn", "So much of the damage you do heals you."], ["guard", "Guard", "You take so much less of every blow."], ["luck", "Luck", "Better things fall for you so much more often."]]:
		if float(S.get(k[0], 0.0)) > 0.0: L.append([k[1], "%.1f %%" % float(S[k[0]]), k[2]])
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 34)
	g.add_theme_constant_override("v_separation", 3)
	put(g)
	for q: Array in L:
		var r := UiStat.new(q[0], q[1], q[2])
		g.add_child(r)
	into = body

static func _from_to(a: Array) -> String: return UiLook.num(float(a[0])) if roundi(a[0]) == roundi(a[1]) else "%s to %s" % [UiLook.num(float(a[0])), UiLook.num(float(a[1]))]

class UiStat extends Control:
	var words := ""
	var n := ""
	var _on := false
	func _init(w: String, n_: String, what_: String) -> void:
		words = w
		n = n_
		custom_minimum_size = Vector2(100, 24)
		size_flags_horizontal = Control.SIZE_EXPAND_FILL
		mouse_entered.connect(func() -> void:
			_on = true
			queue_redraw()
			Ui.it.tip.lay(UiCard.words(words, what_), self))
		mouse_exited.connect(func() -> void:
			_on = false
			queue_redraw()
			Ui.it.tip.away(self))
	func _draw() -> void:
		if _on: draw_rect(Rect2(-6, 0, size.x + 12, size.y), Color(0.6, 0.7, 1.0, 0.12))
		UiLook.write_in(self, words, Vector2(0, 17), size.x - UiLook.wide(n, 16, UiLook.strong) - 8.0, 16, UiLook.hue("dim"))
		UiLook.write(self, n, Vector2(size.x, 17), 16, UiLook.hue("text"), UiLook.strong, 1.0)
