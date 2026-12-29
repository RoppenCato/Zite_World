extends RpgBoard
## The warehouse at the left, his bag at the right. What lies here is safe, also when he falls.

const ACROSS := 8
var _c: UiCells
var _rows := []

func make() -> void:
	heading = "Warehouse"
	wide = 530.0
	side = 0.0
	pauses = false
	dark = 0.0
	beside = ["bag"]
	sound = "chest_force"
	_c = put(RpgCells.new(ACROSS, 48, func(i: int) -> Dictionary: return _rows[i] if i < _rows.size() else {}))
	_c.use = func(i: int) -> void: told("" if S.fetch(_rows[i].piece) else "no room in the bag", "", "lay")
	_c.carry = "rpg_store"
	_c.takes = func(_i: int, d: Dictionary) -> bool: return d.from == "rpg_bag"
	_c.take = func(_i: int, d: Dictionary) -> void: told("" if S.store(d.q.piece) else "no room here", "", "lay")
	_c.acts = func(i: int) -> Array: return [["Take it", func() -> void: _c.use.call(i)]]
	note("Right button: into the bag, or out of it", "Small")

func fresh() -> void:
	_rows = S.d.house.map(func(p: Dictionary) -> Dictionary: return RpgThings.piece(S, p, {"foot": "Right button: take it", "dim": S.unfit(p) != "", "up": RpgThings.better_mark(S, p)}))
	_c.count = maxi(48, ceili((_rows.size() + 1) / float(ACROSS)) * ACROSS)
	_c.update_minimum_size()
