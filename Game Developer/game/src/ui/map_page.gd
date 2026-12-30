class_name UiMapPage
extends Control
## The great map's picture with everything on it: the world, a land, a town (UiPages), one step into the other. M opens the page of the place he is in. The left button or the wheel forward goes a step
## nearer where the pointer is, the right button or the wheel back a step farther off; in the last step a held button moves it. Owner: Vera.
## Few things at a time: on the world the lands, on a land its towns, lairs, tasks and the names of where he has been, close by who serves in a town.

const NEAR := 2.3                ## how much larger the last step is
const GLIDE := 0.26              ## seconds from one step to the next
const NIGHT := ["evernight"]     ## light letters on dark ground
const INK := Color("3a2416")
const HALO := Color("fff4d2")
## Where the compass rose lies on each page (Percy, AD): its middle, in shares of the page.
const ROSE := {"world": Vector2(0.085, 0.51), "crownlands": Vector2(0.085, 0.41), "goldsands": Vector2(0.085, 0.35), "mistveil": Vector2(0.085, 0.51), "stormcoast": Vector2(0.085, 0.50), "evernight": Vector2(0.085, 0.51),
	"aurenhal": Vector2(0.085, 0.64), "sunblossom": Vector2(0.915, 0.51), "moonwhisper": Vector2(0.915, 0.51), "dragonspine": Vector2(0.915, 0.51), "frostfang": Vector2(0.915, 0.51)}
const RAIL := 26.0               ## the frame lies so wide over the edge of the picture
const SERVICE := {"stable": "Stable", "train": "Trainer", "bounty": "Bounties", "inn": "Inn", "shop": "Shop", "smith": "Smith", "tailor": "Tailor", "scribe": "Scribe", "potions": "Potions", "bread": "Food"}

var page := "world"
var near := false                ## the last step
var travels := false             ## he stands at a waystone
var quest := ""                  ## only this one's places are lit
var mob := ""                    ## whose grounds are ringed
var hint := ""                   ## what stands at the foot
var see := Rect2()               ## the piece of the land on the glass now, in metres
var _homes: Array = []
var _from := Rect2()
var _goal := Rect2()
var _was := ""                   ## the page it comes from, while it goes from one to the other
var _k := 1.0
var _his := ""                   ## the page of the place he is in
var _things: Array = []          ## what can be pointed at: {"kind", "at": Vector2 in metres, "p": on the glass, "r", ...}
var _marks: Array = []           ## what UiMap says there is, and the waystones, read once each time it is gathered
var _stones: Array = []
var _who := {}                   ## a town: who serves there, in words
var _names: Array = []           ## [words, place, size, font, colour]
var _signs: Array = []           ## the lands' names on the world: [land, place of the first row, rows]
var _over := {}
var _lit := ""                   ## the land under the pointer
var _lifts := ""                 ## the land the clouds lift from, and how far they have
var _lift := 0.0
var _at := Vector2(-1, -1)       ## the pointer
var _held := false
var _moved := 0.0
var _t := 0.0
var _again := 0.0
var _runs := 0.0                 ## 1: he runs, and the picture lets the world through

var _glass := Control.new()
var _land := Control.new()
var _veil := ColorRect.new()
var _sheet := Control.new()
var _rim := Control.new()
var _hand: Font                  ## the letters of places

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	_glass.clip_contents = true
	_veil.material = ShaderMaterial.new()
	(_veil.material as ShaderMaterial).shader = load("res://shaders/map_veil.gdshader")
	(_veil.material as ShaderMaterial).set_shader_parameter("cloud", UiLook.smooth("res://ui/map/cloud.png"))
	(_veil.material as ShaderMaterial).set_shader_parameter("wide", UiMap.wide())
	(_veil.material as ShaderMaterial).set_shader_parameter("cells", float(UiPages.CELLS))
	for c: Control in [_land, _sheet, _rim]: c.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(_glass)
	for c: Control in [_land, _veil, _sheet]: _glass.add_child(c)
	add_child(_rim)
	for c: Control in [_glass, _land, _veil, _sheet, _rim]:
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_land.draw.connect(_draw_land)
	_sheet.draw.connect(_draw_sheet)
	_rim.draw.connect(_draw_rim)
	resized.connect(_gather)
	mouse_exited.connect(func() -> void:
		_at = Vector2(-1, -1)
		_over = {}
		_lit = ""
		Ui.it.tip.away(self))
	var v := FontVariation.new()
	v.base_font = load("res://ui/fonts/alegreya-italic-latin.woff2")
	v.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 720}
	_hand = v

## The right button is the map's own (Ui._input asks).
func takes_right(_p: Vector2) -> bool: return true

func show_mob(id: String) -> void:
	mob = id
	_homes = UiBeastLore.homes(id) if id else []
func told() -> String: return "%s: %s" % [UiBeastLore.row(mob).get("name", ""), ", ".join(_homes.map(func(q: Dictionary) -> String: return "%s in %s" % [q.area, UiPages.name_of(q.zone)]))]

# ---- which page ----

func begin() -> void:
	var h := Main.it.hero.at
	_his = UiPages.at(h.x, h.z)
	near = false
	_who.clear()
	_over = {}
	_lit = ""
	_held = false
	page = _his
	if travels: page = "world"
	elif _homes:
		page = str(_homes[0].zone)
		for q: Dictionary in _homes: if q.zone == _his: page = _his
	elif quest:
		var least := INF
		for m: Dictionary in UiMap.marks():
			if m.get("id", "") != quest or not m.kind in ["!", "?", "area"]: continue
			var d := Vector2(m.at.x - h.x, m.at.z - h.z).length() - float(m.get("r", 0.0))
			if d >= least: continue
			least = d
			page = UiPages.at(m.at.x, m.at.z)
	_was = ""
	_k = 1.0
	see = UiPages.box(page)
	_goal = see
	UiPages.ahead("world")
	_gather()

func go(to: String) -> void:
	if to == page or not UiPages.has(to): return
	_was = page if UiPages.over(to) == page or UiPages.over(page) == to else ""
	page = to
	near = false
	_glide(UiPages.box(to))

func _glide(to: Rect2) -> void:
	_from = see
	_goal = to
	_k = 0.0
	_over = {}
	_lit = ""
	Ui.it.tip.away(self)
	_gather()

## A step nearer, at a place on the glass.
func nearer(p: Vector2) -> void:
	var m := land(p)
	if page == "world":
		var l := UiPages.land_at(m)
		if l:
			Ui.sound("map_zone_in")
			go(l)
		return
	var h := Zones.hub_at(m.x, m.y)
	if page == "crownlands" and h.get("id", "") == "aurenhal":
		Ui.sound("map_zone_in")
		return go("aurenhal")
	if near: return
	Ui.sound("map_zone_in")
	near = true
	var b := UiPages.box(page)
	var s := b.size / NEAR
	_glide(_inside(Rect2(m - s * p / size, s)))

func farther() -> void:
	if near:
		Ui.sound("map_zone_out")
		near = false
		_was = ""
		return _glide(UiPages.box(page))
	if UiPages.over(page):
		Ui.sound("map_zone_out")
		go(UiPages.over(page))

func _inside(r: Rect2) -> Rect2:
	var b := UiPages.box(page)
	return Rect2(r.position.clamp(b.position, b.end - r.size), r.size)

func tick(dt: float) -> void:
	_t += dt
	_again -= dt
	var h := Main.it.hero
	var now := UiPages.at(h.at.x, h.at.z)
	if now != _his:      # he walks into the next land, and the map with him
		if page == _his and not near and quest == "" and mob == "" and UiPages.over(now) == UiPages.over(_his): _turn(now)
		_his = now
	if _k < 1.0:
		_k = minf(1.0, _k + dt / GLIDE)
		var e := smoothstep(0.0, 1.0, _k)
		see = Rect2(_from.position.lerp(_goal.position, e), _from.size.lerp(_goal.size, e))
		if _k >= 1.0:
			_was = ""
			UiPages.only([page, UiPages.over(page)])
	if _again <= 0.0: _gather()
	_runs = move_toward(_runs, 1.0 if h.speed > 1.0 and not _held else 0.0, dt * 4.0)
	_land.modulate.a = 1.0 - 0.34 * _runs
	_veil.modulate.a = 1.0 - 0.30 * _runs
	var m: ShaderMaterial = _veil.material
	m.set_shader_parameter("see", Vector4(see.position.x, see.position.y, see.size.x, see.size.y))
	m.set_shader_parameter("hidden", UiPages.veil(page))
	m.set_shader_parameter("world", 1.0 if page == "world" else 0.0)
	m.set_shader_parameter("thin", 0.0 if page == "world" else 1.0 if page == _his or page == UiPages.over(_his) else 0.35)
	_veil.modulate.a *= smoothstep(0.3, 1.0, _k) if _was else 1.0
	if _lit and _lit != _lifts:
		_lifts = _lit
		_lift = 0.0
		m.set_shader_parameter("under", UiPages.shape(_lit))
	_lift = move_toward(_lift, 1.0 if _lit else 0.0, dt * 7.0)
	m.set_shader_parameter("lift", _lift)
	for c: Control in [_land, _sheet, _rim]: c.queue_redraw()

func _turn(to: String) -> void:
	page = to
	see = UiPages.box(to)
	_goal = see
	_k = 1.0
	_was = ""
	_gather()

# ---- where on the glass, and where in the land ----

func on(p: Vector2) -> Vector2: return (p - see.position) / see.size * size
func land(p: Vector2) -> Vector2: return see.position + p / size * see.size
func per() -> float: return size.x / see.size.x      ## units a metre
func _then(p: Vector2) -> Vector2: return (p - _goal.position) / _goal.size * size      ## where it stands when the step is done
func _flat(v: Vector3) -> Vector2: return Vector2(v.x, v.z)

# ---- what is on it ----

func _gather() -> void:
	_again = 0.5
	_things.clear()
	_names.clear()
	if size.x < 10.0 or Main.it == null or Main.it.hero == null: return
	_marks = UiMap.marks()
	_stones = Folk.waystones()
	if page == "world": _world()
	else: _page()
	if _over:      # what is under the pointer stays under it
		var was := _over
		_over = {}
		for o: Dictionary in _things: if _same(o, was): _over = o

static func _same(a: Dictionary, b: Dictionary) -> bool: return not a.is_empty() and not b.is_empty() and a.kind == b.kind and a.at == b.at and a.title == b.title

func _add(kind: String, at: Vector2, r: float, more := {}) -> Dictionary:
	var o := {"kind": kind, "at": at, "r": r, "off": Vector2.ZERO, "title": "", "text": "", "foot": "", "dim": false, "id": ""}
	o.merge(more, true)
	_things.append(o)
	return o

func _quest_words(m: Dictionary) -> Dictionary:
	var name_ := str(UiQuestTools.row(str(m.id)).get("name", ""))
	var w := str(m.get("words", ""))
	for q in Quests.log: if q.id == m.id and m.kind == "area":      # how far he is with it
		var T: Array = Quests.row(q.id).tasks
		for i in T.size(): if Quests.keyed(T[i].words) == w and int(T[i].n) > 1: w += "  %d / %d" % [int(q.counts[i]), int(T[i].n)]
	return {"id": m.id, "dim": m.get("dim", false) or quest != "" and m.id != quest or mob != "", "title": name_ if name_ else w, "text": w if w != name_ else "", "mark": m.kind}

## The names of the lands in two rows, where they lie on no town and not on him.
func _world() -> void:
	_signs.clear()
	var taken: Array[Rect2] = [Rect2(_then(_flat(Main.it.hero.at)) - Vector2(20, 20), Vector2(40, 40)), _ribbon().grow(9.0), _rose(page)]
	for h: Dictionary in Zones.hubs(): taken.append(Rect2(_then(Vector2(h.x, h.z)) - Vector2(14, 14), Vector2(28, 28)))
	for z: Dictionary in Zones.zones():
		var rows := UiPages.name_of(z.id).split(" ")
		if rows[0] == "The": rows = PackedStringArray([" ".join(rows)])
		var w := 0.0
		for q in rows: w = maxf(w, UiLook.wide(q, 30, UiLook.title))
		var s := Vector2(w, rows.size() * 28.0 + (24.0 if z.levels[0] != z.levels[1] else 6.0))
		var best := Vector2.ZERO
		var bad := INF
		for t: Vector2 in [Vector2.ZERO, Vector2(0, -22), Vector2(0, 22), Vector2(-26, 0), Vector2(26, 0), Vector2(0, -46), Vector2(0, 46), Vector2(0, -68), Vector2(0, 68), Vector2(-40, 50), Vector2(40, 50), Vector2(-70, 40), Vector2(70, 40), Vector2(-56, 0), Vector2(56, 0), Vector2(0, -90), Vector2(0, 90)]:
			var r := Rect2(_then(UiPages.sign_(z.id)) + t - s * 0.5, s)
			var on_ := t.length() * 0.2
			for q in taken: if q.intersects(r): on_ += q.intersection(r).get_area()
			if on_ < bad:
				bad = on_
				best = r.position
		_signs.append([z, best + Vector2(w * 0.5, 23.0), rows])
		taken.append(Rect2(best, s).grow_individual(6.0, 26.0, 6.0, 26.0))      # two names never read as one
	for m: Dictionary in _marks:
		if m.kind == "area" and (quest == "" or m.id == quest): _add("task", _flat(m.at), 9.0, _quest_words(m))
	for h: Dictionary in Zones.hubs(): _hub(h, 11.0)
	for q: Dictionary in _homes: _add("home", q.at, 20.0, {"title": q.area, "text": UiPages.name_of(q.zone)})

func _hub(h: Dictionary, r: float) -> Dictionary:
	var c := Vector2(h.x, h.z)
	var stone := {}
	for w: Dictionary in _stones: if w.id == h.id: stone = w
	var lit: bool = stone.get("known", false)
	if not _who.has(h.id):
		var who := {}
		for f: Person in Folk.people.values(): if UiMap.serves(f, h.id): who[SERVICE[UiMap.serves(f, h.id)]] = true
		_who[h.id] = ", ".join(who.keys())
	var words: String = _who[h.id]
	var town := _add("hub", c, r, {"id": h.id, "lit": lit, "title": h.name, "text": words + ("\n" if words else "") + ("A waystone you know" if lit else "You have not touched its waystone"),
		"foot": "" if travels and not lit else "Click to travel" if travels else ""})
	var best := {}      # one sign for the whole town
	var rows := []
	var rank := func(m: Dictionary) -> int: return (2 if m.kind == "?" else 1) - (4 if m.get("dim", false) else 0)
	for m: Dictionary in _marks:
		if not m.kind in ["!", "?"] or quest and m.id != quest or _flat(m.at).distance_to(c) > float(h.r) + 30.0: continue
		if page == "world" and m.get("dim", false): continue
		if best.is_empty() or rank.call(m) > rank.call(best): best = m
		if not m.get("dim", false) and rows.size() < 6: rows.append(("Done: " if m.kind == "?" else "New: ") + str(UiQuestTools.row(str(m.id)).get("name", "")))
	if best: _add("news", c, r, {"id": best.id, "mark": best.kind, "dim": best.get("dim", false) or mob != "", "title": h.name, "text": "\n".join(rows) if rows else str(_quest_words(best).title), "off": Vector2(r * 0.95, -r * 0.85)})
	return town

func _page() -> void:
	var town := page == "aurenhal"
	var zone := "crownlands" if town else page
	var full := Rect2(Vector2.ZERO, size).grow(-RAIL)
	var taken: Array[Rect2] = []
	if not near: taken.append_array([_ribbon(), _rose(page)])
	if _back().has_area(): taken.append(_back())
	var tasks := {}
	for m: Dictionary in _marks:      # where his tasks lead
		if m.kind != "area" or not full.has_point(_then(_flat(m.at))) or Zones.at(m.at.x, m.at.z) != zone: continue
		var same := _things.filter(func(o: Dictionary) -> bool: return o.kind == "task" and o.at.distance_to(_flat(m.at)) < 5.0)
		if same:      # two tasks in one place: one ring that says both
			var w := _quest_words(m)
			same[0].dim = same[0].dim and w.dim
			if not w.title in str(same[0].title) + str(same[0].text): same[0].text += "\n\n%s\n%s" % [w.title, w.text]
			continue
		_add("task", _flat(m.at), float(m.r), _quest_words(m))
		for a: Dictionary in Zones.areas(): if Vector2(a.x, a.z).distance_to(_flat(m.at)) < 5.0: tasks[a.id] = true
	for q: Dictionary in _homes:
		if q.zone != zone: continue
		tasks[q.id] = true
		_add("home", q.at, float(q.r), {"title": q.area, "text": "Level %d to %d" % [q.levels[0], q.levels[1]] if q.levels[0] != q.levels[1] else "Level %d" % int(q.levels[0])})
	var all := UiPages.places(zone)
	var marked := func(kinds: Array) -> Array: return _marks.filter(func(m: Dictionary) -> bool: return m.kind in kinds and full.has_point(_then(_flat(m.at))) and Zones.at(m.at.x, m.at.z) == zone)      # what is in the next land stands on its page
	for q: Dictionary in all:
		if q.kind != "hub": continue
		if town or near and q.found: continue
		var o := _hub(q.of, 26.0)
		var p := _then(q.at)
		var half := clampf(float(q.r) * size.x / _goal.size.x * 0.6, 20.0, 40.0)      # its houses
		taken.append(Rect2(p - Vector2(40, half), Vector2(80, half * 2.0)))
		var him := Rect2(_then(_flat(Main.it.hero.at)) - Vector2(16, 18), Vector2(32, 36))
		taken.append(him)
		var n := _name(q.name, p, 23, UiLook.title, taken, [Vector2(0, half + 21.0), Vector2(0, -half - 8.0)])
		o.words = n.grow(4.0)
		o.stone = Vector2(n.position.x - 17.0, n.get_center().y)      # its waystone stands before its name
		taken.append(Rect2(o.stone - Vector2(18, 18), Vector2(36, 36)))
		taken.erase(him)
	if town or near: _town(marked, taken, all, town)
	else:      # who has something for him out on the land
		for m: Dictionary in marked.call(["!", "?"]):
			if all.any(func(q: Dictionary) -> bool: return q.kind == "hub" and q.at.distance_to(_flat(m.at)) <= q.r + 30.0): continue
			var o := _add("mark", _flat(m.at), 13.0, _quest_words(m))
			taken.append(Rect2(_then(o.at) - Vector2(13, 13), Vector2(26, 26)))
	for id: String in Ui.marks:
		var m: Dictionary = Ui.marks[id]
		var at: Variant = m.at.call() if m.at is Callable else m.at
		if at is Vector3 and full.has_point(_then(_flat(at))): _add("own", _flat(at), 13.0, {"mark": m.kind, "title": m.words})
	if town: return
	for q: Dictionary in all:
		if q.kind != "lair": continue
		var p := _then(q.at)
		var known: bool = q.found or tasks.has(q.id)
		var boss := UiBeastLore.row(str(q.of.boss))
		var n := UiBeastLore.felled(str(q.of.boss))
		var words := "The lair of %s, level %d" % [str(boss.get("name", "")).get_slice(",", 0), int(q.of.get("level", 1))] + ("\nFelled %s" % ("once" if n == 1 else "%d times" % n) if n else "")
		_add("lair", q.at, 19.0, {"id": q.id, "lit": known, "title": q.name if known else "A lair", "text": words if known else "Level %d. Go there to learn whose it is" % int(q.of.get("level", 1))})
		taken.append(Rect2(p - Vector2(20, 20), Vector2(40, 40)))
	for q: Dictionary in all:
		if q.kind == "lair" and (q.found or tasks.has(q.id)): _name(q.name, _then(q.at), 16, _hand, taken, [Vector2(0, 33), Vector2(0, -28), Vector2(0, 46)], Color("ffc9a8") if page in NIGHT else Color("8c1f14"))
	for q: Dictionary in all:
		if q.kind != "area": continue
		var known: bool = q.found or tasks.has(q.id)
		if known: _name(q.name, _then(q.at), 19, _hand, taken, [Vector2(0, 6), Vector2(0, -20), Vector2(0, 30), Vector2(0, -42), Vector2(0, 52), Vector2(34, 6), Vector2(-34, 6)])
		var lo := 99
		var hi := 0
		var who := []
		for m: Dictionary in q.of.get("mobs", []):
			lo = mini(lo, int(m.levels[0]))
			hi = maxi(hi, int(m.levels[1]))
			who.append(str(UiBeastLore.row(m.id).get("name", "")))
		if hi: _add("area", q.at, float(q.r) * 0.8, {"id": q.id, "lit": known, "title": q.name if known else "Not walked yet", "text": ("Level %d to %d" % [lo, hi] if hi > lo else "Level %d" % hi) + ("\n" + ", ".join(who) if known else "")})

## Close by: everybody with something for him, and who serves.
func _town(marked: Callable, taken: Array[Rect2], all: Array, town: bool) -> void:
	var full := Rect2(Vector2.ZERO, size).grow(-RAIL)
	var P := PackedVector2Array()
	var hard := []
	var set_: Array[Dictionary] = []
	for w: Dictionary in _stones:
		if not full.has_point(_then(_flat(w.at))): continue
		if not w.known and not UiMap.been(str(Zones.one(w.id).get("zone", ""))): continue
		set_.append(_add("stone", _flat(w.at), 14.0, {"id": w.id, "lit": w.known, "title": w.name, "text": "A waystone you know" if w.known else "Touch it to travel here", "foot": "Click to travel" if travels and w.known else ""}))
		hard.append(true)
	for m: Dictionary in marked.call(["!", "?"]):
		if quest and m.id != quest: continue
		set_.append(_add("mark", _flat(m.at), 13.0, _quest_words(m)))
		hard.append(true)
	for q: Dictionary in all:
		if q.kind != "hub" or not q.found and not town: continue
		for f: Person in Folk.people.values():
			var d := UiMap.serves(f, q.id)
			if d == "" or not full.has_point(_then(_flat(f.home))): continue
			set_.append(_add("serves", _flat(f.home), 13.0, {"mark": d, "title": f.row.name, "text": f.row.words}))
			hard.append(false)
	for o in set_: P.append(_then(o.at))
	var at := UiMap.apart(P, hard, 27.0)
	for i in set_.size():
		set_[i].off = at[i] - P[i]
		taken.append(Rect2(at[i] - Vector2(14, 14), Vector2(28, 28)))
	if town: return
	for q: Dictionary in all:
		if q.kind == "hub" and q.found: _name(q.name, _then(q.at), 25, UiLook.title, taken, [Vector2(0, -float(q.r) * size.x / _goal.size.x * 0.9), Vector2(0, float(q.r) * size.x / _goal.size.x * 0.95 + 14.0), Vector2(0, 6)])

## A name near its place, where it lies on nothing else; the first of `tries` that is free, else the first.
func _name(w: String, p: Vector2, s: int, f: Font, taken: Array[Rect2], tries: Array, c := INK) -> Rect2:
	if not Rect2(Vector2.ZERO, size).has_point(p): return Rect2(p, Vector2.ZERO)
	if near: s = roundi(s * 1.12)
	var n := UiLook.wide(w, s, f)
	var best := Rect2()
	var bad := INF
	for t: Vector2 in tries:
		var at := p + t
		at.x = clampf(at.x, n * 0.5 + RAIL + 8.0, size.x - n * 0.5 - RAIL - 8.0)
		at.y = clampf(at.y, s + RAIL + 4.0, size.y - RAIL - 8.0)
		var r := Rect2(at.x - n * 0.5 - 3.0, at.y - s * 0.78, n + 6.0, s * 1.02)
		var on_ := 0.0
		for q in taken: if q.intersects(r): on_ += q.intersection(r).get_area()
		if on_ < bad:
			bad = on_
			best = r
		if bad == 0.0: break
	taken.append(best)
	_names.append([w, Vector2(best.get_center().x, best.position.y + s * 0.78), s, f, c])
	return best

# ---- drawing ----

func _draw() -> void: UiBox.nine(get_canvas_item(), "shadow", Rect2(Vector2.ZERO, size).grow(30.0))

func _paint(id: String, a: float) -> void:
	var q := UiPages.picture(id)
	var b := UiPages.box(id)
	_land.draw_texture_rect_region(q[0], Rect2(on(b.position), b.size * per()), q[1], Color(1, 1, 1, a))

func _draw_land() -> void:
	_land.draw_rect(Rect2(Vector2.ZERO, size), Color("cdbf98"))
	if _was == "": return _paint(page, 1.0)
	var into := UiPages.over(page) == _was      # the farther one below, the nearer over it
	_paint(_was if into else page, 1.0)
	_paint(page if into else _was, smoothstep(0.1, 0.85, _k if into else 1.0 - _k))

func _ink(w: String, p: Vector2, s: int, f: Font, c := INK, a := 1.0) -> void:
	var dark: bool = page in NIGHT
	var n := UiLook.wide(w, s, f)
	var at := p - Vector2(n * 0.5, 0)
	if dark and c == INK: c = Color("f4ecff")
	_sheet.draw_string_outline(f, at, w, HORIZONTAL_ALIGNMENT_LEFT, -1, s, maxi(8, roundi(s * 0.42)), Color(Color("1a1236") if dark else HALO, (0.80 if s > 20 else 0.92) * a))
	_sheet.draw_string(f, at, w, HORIZONTAL_ALIGNMENT_LEFT, -1, s, Color(c, a))

func _draw_sheet() -> void:
	var a := smoothstep(0.55, 1.0, _k)      # while it glides only the land is seen
	_sheet.modulate.a = a
	if a <= 0.0: return
	if page == "world": _draw_lands()
	var pulse := sin(_t * 2.6)
	for o: Dictionary in _things:
		if o.kind != "task" or page == "world": continue
		var rr := maxf(13.0, o.r * per()) * (0.8 if o.r > 70.0 else 1.0)
		var c := on(o.at)
		_sheet.draw_circle(c, rr, Color(1.0, 0.76, 0.16, 0.10 if o.dim else 0.24 + 0.05 * pulse), true, -1.0, true)
		_ring(c, rr, 0.4 if o.dim else 1.0)
	for o: Dictionary in _things:
		if o.kind != "home": continue
		var rr: float = 12.0 if page == "world" else maxf(14.0, o.r * per()) + 2.0 * pulse
		_sheet.draw_circle(on(o.at), rr, Color(1.0, 0.66, 0.12, 0.36), true, -1.0, true)
		_ring(on(o.at), rr, 1.0)
	for n: Array in _names: _ink(n[0], n[1], n[2], n[3], n[4])
	for o: Dictionary in _things: _draw_thing(o, on(o.at) + o.off, is_same(o, _over))
	if page != "world":
		for q: Dictionary in _homes: if q.zone == page: _face(on(q.at), clampf(float(q.r) * per() * 0.6, 22.0, 40.0))
	_draw_him()

func _ring(p: Vector2, r: float, a: float) -> void:
	var t := piece("ring")
	if t and r > 34.0:      # smaller, its line would be thinner than can be seen
		r *= 1.15
		return _sheet.draw_texture_rect(t, Rect2(p - Vector2(r, r), Vector2(r, r) * 2.0), false, Color(1, 1, 1, a))
	_sheet.draw_arc(p, r, 0.0, TAU, 72, Color(0.36, 0.16, 0.02, 0.75 * a), 5.0, true)
	_sheet.draw_arc(p, r, 0.0, TAU, 72, Color(1.0, 0.83, 0.30, a), 2.6, true)

func _draw_lands() -> void:
	if _lit:
		var P := PackedVector2Array()
		for p in UiPages.outline(_lit): P.append(on(p))
		_sheet.draw_colored_polygon(P, Color(1.0, 0.98, 0.80, 0.13 * _lift))
		P.append(P[0])
		_sheet.draw_polyline(P, Color(0.30, 0.14, 0.03, 0.75), 6.5, true)
		_sheet.draw_polyline(P, Color("ffd76a"), 3.2, true)
	for q: Array in _signs:
		var z: Dictionary = q[0]
		var p: Vector2 = q[1]
		var s: int = 33 if z.id == _lit else 30
		var rows: PackedStringArray = q[2]
		for i in rows.size(): _ink(rows[i], p + Vector2(0, i * 28.0), s, UiLook.title)
		p.y += rows.size() * 28.0 - 6.0
		var lo := int(z.levels[0])
		var hi := int(z.levels[1])
		if lo != hi: _ink("Level %d to %d" % [lo, hi], p, 16, UiLook.strong, Color("1f5c19") if Sheet.level >= lo - 1 and Sheet.level <= hi + 1 else Color("9c2418") if lo > Sheet.level else Color("4a3c38"))
		if z.id == _lit: _ink("%d of %d places found" % UiPages.share(z.id), p + Vector2(0, 19 if lo != hi else 0), 15, UiLook.strong, Color("4a3c38"))

func _draw_thing(o: Dictionary, p: Vector2, over_: bool) -> void:
	var k := 1.14 if over_ else 1.0
	match o.kind:
		"task": if page == "world": UiMap.draw_mark(_sheet, {"kind": "star", "dim": o.dim}, p, 0.72 * k)
		"hub":
			var small: bool = page == "world"
			if travels and o.lit: UiLook.put(_sheet, "glow", p, (54.0 if small else 104.0) + 8.0 * sin(_t * 4.0), Color(0.2, 1.0, 0.95, 0.85 if over_ else 0.55))
			if small: return _stone(p, o.lit, 0.62 * k)
			if not UiPages.painted(page):      # else its houses stand in the picture
				var a := clampf(on(_flat(Main.it.hero.at)).distance_to(p) / 40.0, 0.35, 1.0)      # he is in it: his arrow is what is read
				UiLook.put(_sheet, "badge", p, 46.0 * k, Color(1, 1, 1, a))
				Icons.draw_sign(_sheet, "home", p, 26.0 * k, Color(UiLook.hue("head"), a))
			if o.has("stone"): _stone(o.stone, o.lit, 0.95 * k)
		"stone":
			if travels and o.lit: UiLook.put(_sheet, "glow", p, 70.0 + 8.0 * sin(_t * 4.0), Color(0.2, 1.0, 0.95, 0.8 if over_ else 0.5))
			_stone(p, o.lit, 1.15 * k)
		"news", "mark": UiMap.draw_mark(_sheet, {"kind": o.mark, "dim": o.dim}, p, (0.9 if page == "world" else 1.3) * k)
		"serves", "own": UiMap.draw_mark(_sheet, {"kind": o.mark}, p, k)
		"lair":
			var t := piece("lair" if o.lit else "lair_dark")
			if t: return _sheet.draw_texture_rect(t, Rect2(p - Vector2(22, 22) * k, Vector2(44, 44) * k), false)
			_sheet.draw_circle(p, 15.5 * k, Color("2a1010") if o.lit else Color("20203a"), true, -1.0, true)
			_sheet.draw_circle(p, 13.5 * k, Color("8c2a1c") if o.lit else Color("3a3c5c"), true, -1.0, true)
			Icons.draw_sign(_sheet, "skull", p, 21.0 * k, Color("ffe9c8") if o.lit else Color("171830"))

func _stone(p: Vector2, lit: bool, s: float) -> void:
	var t := piece("stone" if lit else "stone_dark")
	if t: return _sheet.draw_texture_rect(t, Rect2(p - Vector2(18, 18) * s, Vector2(36, 36) * s), false)
	if not lit: return UiMap.hollow(_sheet, p, s)
	UiLook.put(_sheet, "glow", p, 44.0 * s, Color(0.2, 1.0, 0.95, 0.65))
	UiLook.put(_sheet, "gem", p, 17.0 * s)

## A small picture of Percy's, or null while there is none.
static var _pieces := {}
static func piece(n: String) -> Texture2D:
	if not _pieces.has(n): _pieces[n] = UiLook.smooth("res://ui/map/%s.png" % n) if ResourceLoader.exists("res://ui/map/%s.png" % n) else null
	return _pieces[n]

## Himself: a ring goes out from him, so that the eye finds him at once.
func _draw_him() -> void:
	var h := Main.it.hero
	var me := on(_flat(h.at))
	if not Rect2(Vector2.ZERO, size).grow(-4.0).has_point(me) or page != "world" and Zones.at(h.at.x, h.at.z) != ("crownlands" if page == "aurenhal" else page): return
	var u := fposmod(_t, 2.2) / 2.2
	_sheet.draw_arc(me, 12.0 + 26.0 * u, 0.0, TAU, 48, Color(1.0, 0.93, 0.6, (1.0 - u) * 0.95), 3.0, true)
	UiLook.put(_sheet, "glow", me, 74.0, Color(1.0, 0.92, 0.5, 0.75))
	var t := piece("me")
	if t == null: return UiMap.draw_him(_sheet, me, h.yaw, 1.25 if page == "world" else 1.6)
	var r := 16.0 if page == "world" else 19.0
	_sheet.draw_set_transform(me, PI - h.yaw)
	_sheet.draw_texture_rect(t, Rect2(-r, -r, r * 2.0, r * 2.0), false)
	_sheet.draw_set_transform(Vector2.ZERO)

## Its picture in a golden ring; a dark shape until he has felled one.
func _face(p: Vector2, r: float) -> void:
	_sheet.draw_circle(p, r + 3.5, Color("3a2413"), true, -1.0, true)
	_sheet.draw_circle(p, r + 2.0, UiLook.hue("metal"), true, -1.0, true)
	_sheet.draw_circle(p, r, Color("8fa6dc") if UiBeastLore.known(mob) else Color("7d8cc4"), true, -1.0, true)
	var t := UiBeastLore.pic(mob)
	if t == null: return
	var k := maxf(t.get_width(), t.get_height()) * 1.06
	var uv := PackedVector2Array()
	var at := PackedVector2Array()
	for i in 40:      # what of the ring lies beyond the picture is left out
		var u: Vector2 = (Vector2.from_angle(TAU * i / 40.0) * 0.5 * k + t.get_size() * 0.5).clamp(Vector2.ZERO, t.get_size())
		uv.append(u / t.get_size())
		at.append(p + (u - t.get_size() * 0.5) / k * 2.0 * r)
	_sheet.draw_colored_polygon(at, Color.WHITE if UiBeastLore.known(mob) else Color(0.07, 0.08, 0.22), uv, t)

func _cross() -> Rect2: return Rect2(size.x - 42.0, 10.0, 32.0, 32.0)
func _corner() -> float: return clampf(size.y * 0.25, 130.0, 200.0)      ## how large the corners' pictures are
func _back() -> Rect2: return Rect2(_corner() * 0.92, size.y - RAIL - 42.0, 44.0 + UiLook.wide(_back_words(), 16, UiLook.strong), 34.0) if near or UiPages.over(page) else Rect2()
func _back_words() -> String: return UiPages.name_of(page) if near else "The world" if UiPages.over(page) == "world" else UiPages.name_of(UiPages.over(page))

## The two lines on the ribbon, and where it hangs.
func _title() -> Array:
	var sub := ""
	if page != "world":
		var z := Zones.one("crownlands" if page == "aurenhal" else page)
		var n := UiPages.share(z.id)
		sub = "Level %d to %d,  %d of %d places found" % [z.levels[0], z.levels[1], n[0], n[1]] if n[1] > 1 else "The city in the middle of the world"
	return [UiPages.name_of(page), sub]
func _ribbon() -> Rect2:
	var t := _title()
	var w := maxf(UiLook.wide(t[0], 30, UiLook.title), UiLook.wide(t[1], 15, UiLook.strong)) + 136.0
	return Rect2(size.x * 0.5 - w * 0.5, 2.0, w, 88.0)

func _rose(id: String) -> Rect2: return Rect2(ROSE[id] * size - Vector2(60.0, 66.5), Vector2(120.0, 120.0)) if ROSE.has(id) else Rect2()

## The ribbon and the rose go while he is close by: a town may lie under them, and the way back says the land's name.
func _hangs() -> float: return 1.0 - _k if near else _k if _was == "" else 1.0

## Percy's frame of a page, its corners (the right ones are the left ones, mirrored) and its ribbon. His pictures are drawn at half their size.
func _wear(id: String, a: float) -> void:
	var c := Color(1, 1, 1, a)
	var t := UiPages.dress(id, "frame")
	if t == null: return
	_rim.draw_set_transform(Vector2.ZERO, 0.0, Vector2(0.5, 0.5))
	RenderingServer.canvas_item_add_nine_patch(_rim.get_canvas_item(), Rect2(Vector2.ZERO, size * 2.0), Rect2(0, 0, 512, 512), t.get_rid(), Vector2(64, 64), Vector2(64, 64),
		RenderingServer.NINE_PATCH_TILE_FIT, RenderingServer.NINE_PATCH_TILE_FIT, false, c)
	_rim.draw_set_transform(Vector2.ZERO)
	var k := _corner()
	for q: String in ["top", "foot"]:
		var y := 0.0 if q == "top" else size.y - k
		_rim.draw_texture_rect(UiPages.dress(id, q), Rect2(0.0, y, k, k), false, c)
		_rim.draw_texture_rect(UiPages.dress(id, q), Rect2(size.x - k, y, -k, k), false, c)
	c.a *= _hangs()
	if piece("compass") and _rose(id).has_area(): _rim.draw_texture_rect(piece("compass"), _rose(id), false, c)
	t = UiPages.dress(id, "ribbon")
	var r := _ribbon()
	for q: Array in [[r.position.x, 56.0, 0, 112], [r.position.x + 56.0, r.size.x - 112.0, 112, 416], [r.end.x - 56.0, 56.0, 528, 112]]:
		_rim.draw_texture_rect_region(t, Rect2(q[0], r.position.y, q[1], r.size.y), Rect2(q[2], 0, q[3], 176), c)

func _draw_rim() -> void:
	if _was: _wear(_was, 1.0)
	_wear(page, _k if _was else 1.0)
	var t := _title()
	if _hangs() > 0.5: UiLook.write(_rim, t[0], Vector2(size.x * 0.5, 45.0 if t[1] else 55.0), 30, UiLook.hue("head"), UiLook.title, 0.5, 2.0)
	if t[1] and _hangs() > 0.5: UiLook.write(_rim, t[1], Vector2(size.x * 0.5, 65.0), 15, UiLook.hue("text"), UiLook.strong, 0.5, 2.0)
	var x := _cross()
	UiLook.lay(_rim, "chip_over" if x.has_point(_at) else "chip", x)
	for k: float in [-1.0, 1.0]: _rim.draw_line(x.get_center() + Vector2(-5, -5 * k), x.get_center() + Vector2(5, 5 * k), UiLook.hue("head"), 2.2, true)
	var b := _back()
	if b.has_area():
		UiLook.lay(_rim, "chip_over" if b.has_point(_at) else "chip", b)
		var q := Vector2(b.position.x + 18.0, b.get_center().y)
		_rim.draw_polyline(PackedVector2Array([q + Vector2(4, -6), q + Vector2(-3, 0), q + Vector2(4, 6)]), UiLook.hue("head"), 2.4, true)
		UiLook.write(_rim, _back_words(), Vector2(b.position.x + 31.0, b.get_center().y + 5.5), 16, UiLook.hue("head"), UiLook.strong)
	if hint:
		var hw := minf(UiLook.wide(hint, 15, UiLook.strong) + 36.0, size.x - 2.0 * (b.end.x + 10.0))
		UiLook.lay(_rim, "plate", Rect2(size.x * 0.5 - hw * 0.5, size.y - RAIL - 38.0, hw, 28.0))
		UiLook.write_in(_rim, hint, Vector2(size.x * 0.5, size.y - RAIL - 18.5), hw - 24.0, 15, UiLook.hue("hud"), UiLook.strong, 0.5, 2.0)

# ---- the pointer ----

func _under(p: Vector2) -> Dictionary:
	var best := {}
	var least := INF
	for o: Dictionary in _things:
		var wide_: bool = o.kind in ["area", "task", "home"]
		var r: float = maxf(12.0, o.r * per()) if wide_ and page != "world" else maxf(12.0, o.r)
		var d: float = (on(o.at) + Vector2(o.off)).distance_to(p)
		if o.has("words") and Rect2(o.words).has_point(p): d = r * 0.5
		if d > r: continue
		var w: float = d / r + (3.0 if o.kind == "area" else 2.0 if wide_ and page != "world" else 0.0)      # what is small before what is large
		if w < least:
			least = w
			best = o
	return best

func _point(p: Vector2) -> void:
	_at = p
	if _k < 1.0: return
	var was := _over
	var lit := _lit
	_over = {} if _cross().has_point(p) or _back().has_point(p) else _under(p)
	_lit = UiPages.land_at(land(p)) if page == "world" and not _cross().has_point(p) else ""
	if _lit and _lit != lit:
		UiPages.only([page, _lit])
		UiPages.ahead(_lit)
	if _over.is_empty(): return Ui.it.tip.away(self)
	if not _same(was, _over): Ui.it.tip.lay(UiCard.words(_over.title, _over.text, _over.foot), self)

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		if _held and near:
			_moved += e.relative.length()
			if _moved > 6.0:
				see = _inside(Rect2(see.position - e.relative / per(), see.size))
				_goal = see
				_gather()
				_at = e.position
				return
		_point(e.position)
	elif e is InputEventMouseButton:
		accept_event()
		if _k < 1.0: return      # one step at a time, however fast the wheel turns
		match e.button_index:
			MOUSE_BUTTON_WHEEL_UP: if e.pressed: nearer(e.position)
			MOUSE_BUTTON_WHEEL_DOWN: if e.pressed: farther()
			MOUSE_BUTTON_RIGHT: if e.pressed: farther()
			MOUSE_BUTTON_LEFT:
				if e.pressed:
					_held = true
					_moved = 0.0
				elif _held:
					_held = false
					if _moved <= 6.0: _click(e.position)

func _click(p: Vector2) -> void:
	if _cross().has_point(p): return Ui.shut("map")
	if _back().has_point(p): return farther()
	var o := _under(p)
	if travels and o.get("kind", "") in ["hub", "stone"]:
		if not o.lit: return Ui.say("Touch its waystone first")
		Ui.shut("map")
		return Folk.travel(o.id)
	nearer(p)
