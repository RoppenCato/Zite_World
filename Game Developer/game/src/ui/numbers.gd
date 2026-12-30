class_name UiNumbers
extends Control
## What a blow did, rising from whom it struck: its school's colour, a great one larger with a pop, burns small. What he takes himself stands red at his side. Many at once keep apart: each target has three lanes, and a new one takes the lane
## that has been free the longest; small ones of the same burn in the same moment are added up. Told by Bus.hit and Bus.healed; others put theirs with Ui.number. Owner: Glenn.

const LIFE := 1.15
const CRIT := 1.5
const MOST := 60
## how large, how strong it springs, how far up
const KINDS := {"hit": [23, 0.5, 74.0], "crit": [36, 1.5, 84.0], "dot": [17, 0.2, 52.0], "hurt": [23, 0.6, -64.0], "hurt_crit": [32, 1.2, -70.0], "heal": [21, 0.4, 66.0], "heal_big": [29, 1.0, 70.0], "xp": [19, 0.3, 58.0], "coin": [20, 0.4, 58.0], "miss": [17, 0.2, 56.0]}

var _all: Array = []                ## {at: Callable or Vector3, text, n, kind, hue, t, life, lane, key, who}
var _lanes := {}                    ## who -> when each of its lanes was last used
var _t := 0.0
var _dt := 0.0
var _mid := {}                      ## who -> [how wide the widest in its middle lane is, until when]: the others keep off it
var boxes: Array[Rect2] = []        ## where they stand now, for the tests

func start() -> void:
	Bus.it.hit.connect(_hit)
	Bus.it.healed.connect(_healed)

func put(at: Vector3, text: String, kind := "hit") -> void: _add({"at": at, "text": text, "kind": kind, "hue": UiLook.on_glass(kind if UiLook.T.colours.has(kind) else "hit"), "who": 0 if kind in ["xp", "coin"] else hash(Vector3i(at)), "key": ""})

func _hit(src: Unit, dst: Unit, amount: float, how: Dictionary) -> void:
	if dst == null or not Save.settings.numbers: return
	var mine := dst == Combat.hero
	if not mine and src != Combat.hero and dst.at.distance_to(Main.it.hero.at) > 30.0: return
	var miss := bool(how.get("miss", false))
	var soaked := float(how.get("absorbed", 0.0)) + float(how.get("blocked", 0.0))
	var text := UiLook.num(maxf(1.0, amount))
	var kind := "hit"
	var hue := UiLook.legible(Rules.SCHOOLS.get(how.get("school", "physical"), Color.WHITE), false)
	if how.get("school", "physical") == "physical": hue = UiLook.hue("hit")
	if miss:
		text = "Miss"
		kind = "miss"
		hue = UiLook.hue("miss")
	elif amount < 0.5:
		if soaked <= 0.0: return
		text = "Blocked" if float(how.get("blocked", 0.0)) > 0.0 else "Held off"
		kind = "miss"
		hue = UiLook.hue("shield")
	elif how.get("dot", false): kind = "dot"
	elif how.get("crit", false): kind = "crit"
	if mine:
		if kind in ["hit", "dot", "crit"]: hue = UiLook.hue("hurt")
		kind = {"crit": "hurt_crit", "dot": "hurt", "hit": "hurt"}.get(kind, kind)
		if text.is_valid_int() or "," in text: text = "-" + text
	_add({"unit": dst, "text": text, "n": amount, "kind": kind, "hue": hue, "who": dst.get_instance_id(), "key": str(how.get("id", "")) if how.get("dot", false) else "", "mine": mine})

func _healed(_src: Unit, dst: Unit, amount: float, how: Dictionary) -> void:
	if dst == null or not Save.settings.numbers or amount < 1.0: return
	if dst != Combat.hero and dst.at.distance_to(Main.it.hero.at) > 30.0: return
	_add({"unit": dst, "text": "+" + UiLook.num(amount), "n": amount, "kind": "heal_big" if how.get("crit", false) else "heal", "hue": UiLook.hue("heal"), "who": dst.get_instance_id(), "key": "heal" + str(how.get("id", "")), "mine": false})

func _add(q: Dictionary) -> void:
	if q.key != "":      # the same burn ticking on the same one in the same moment
		for o: Dictionary in _all:
			if o.t < 0.12 and o.who == q.who and o.key == q.key:
				o.n += q.n
				o.text = ("+" if q.text.begins_with("+") else "-" if q.text.begins_with("-") else "") + UiLook.num(o.n)
				return
	q.t = 0.0
	q.life = CRIT if q.kind in ["crit", "hurt_crit", "heal_big"] else LIFE
	var L: Array = _lanes.get(q.who, [-9.0, -9.0, -9.0])
	var best := 0
	for i in 3: if L[i] < L[best] - 0.001: best = i
	if q.kind in ["crit", "hurt_crit"] and _t - L[0] > 0.45: best = 0
	q.lane = best
	q.wide = UiLook.wide(q.text, KINDS.get(q.kind, KINDS.hit)[0], UiLook.strong)
	if best == 0:
		var m: Array = _mid.get(q.who, [0.0, 0.0])
		_mid[q.who] = [maxf(q.wide, m[0] if m[1] > _t else 0.0), maxf(m[1], _t + q.life * 0.85)]
	q.low = clampf(0.36 - (_t - L[best]), 0.0, 0.36) / 0.36 * (float(KINDS.get(q.kind, KINDS.hit)[0]) + 6.0)      # the last one in this lane has not gone far: begin under it
	L[best] = _t
	_lanes[q.who] = L
	if _all.size() >= MOST: _all.pop_front()
	_all.append(q)

func tick(dt: float) -> void:
	_t += dt
	_dt = dt
	for q: Dictionary in _all: q.t += dt
	_all = _all.filter(func(q: Dictionary) -> bool: return q.t < q.life)
	if _lanes.size() > 80:
		_lanes.clear()
		_mid.clear()
	queue_redraw()

## Under what stands high in the picture, the words that are told and a boss's bar: they begin so low that they do not rise into it. 0: nothing is there.
func _top(from: float, to: float) -> float:
	var H: UiHud = Ui.it.hud
	var r := H.lines_area()
	if r.size.y > 0.0 and to > r.position.x - 10.0 and from < r.end.x + 10.0: return r.end.y
	return H.frames.boss_end() if H.frames.boss() else 0.0

func _draw() -> void:
	boxes.clear()
	var shown := []
	var fast: Dictionary = Ui.it.hud.fast() if _all else {}
	if fast.has("quests") and fast.has("bars") and fast.bars.position.y - fast.quests.end.y < 40.0: fast.quests.end.y = fast.bars.position.y + 1.0      # no number fits between them
	for q: Dictionary in _all:
		var p: Variant
		if q.has("unit"):
			var u: Unit = q.unit
			p = UiHud.on_glass((Main.it.hero.at + Vector3(0, u.tall * 0.62, 0)) if q.mine else u.head() + Vector3(0, 0.1, 0))
			q.at = p if p != null else q.get("at", null)
			if q.at is Vector2: p = q.at
		else: p = UiHud.on_glass(q.at)
		if p == null: continue
		var K: Array = KINDS.get(q.kind, KINDS.hit)
		var k: float = q.t / q.life
		var up := 1.0 - pow(1.0 - k, 1.7)      # not slower at its end: the next one in its lane would catch it
		var a := clampf((1.0 - k) * 3.2, 0.0, 1.0)
		var pop := 1.0 + float(K[1]) * maxf(0.0, 1.0 - q.t * 8.5) * 0.55
		var x: float = [0.0, -46.0, 46.0][q.lane]
		var y: float = -float(K[2]) * up + q.low - 12.0
		var mine: bool = q.get("mine", false)
		if mine:
			x = -92.0 - absf(x) * 0.7
			y = -float(K[2]) * up - 20.0
			if Ui.it.hud.vitals.here > 0.5:      # what he loses falls from his bow, at its outer side
				p = Ui.it.hud.vitals.edge()
				x = -absf(x + 92.0) * 1.3
				y = -float(K[2]) * up
		else:
			x = signf(x) * maxf(absf(x) * (0.7 + 0.5 * up), (float(q.wide) + float(_mid.get(q.who, [0.0])[0])) * 0.5 + 10.0)
		var from := 1.0 if mine and Ui.it.hud.vitals.here > 0.5 else 0.5
		var box: Variant = Ui.it.hud.plates.of.get(q.who)
		if box and not mine:      # his name stands there: beside it, at the right, the left, and farther right
			var more := maxf(0.0, (176.0 - box.size.x) * 0.5)      # whom he has chosen has no name there: as far out all the same, others' names lie round it
			box = (box as Rect2).grow_individual(more, 0.0, more, 0.0)
			p = Vector2(box.end.x + 12.0 if q.lane != 1 else box.position.x - 12.0, box.get_center().y + 30.0)
			x = (maxf(54.0, float(_mid.get(q.who, [0.0])[0]) + 10.0) if q.lane == 2 else 0.0) + 10.0 * up * (1.0 if q.lane != 1 else -1.0)
			from = 0.0 if q.lane != 1 else 1.0
		var left: float = p.x + x - q.wide * from
		var top := _top(left - 6.0, left + q.wide + 6.0)
		var low := maxf(0.0, top + 26.0 + float(K[0]) + maxf(0.0, float(K[2])) - p.y) if top > 0.0 else 0.0
		q.down = maxf(low, move_toward(q.get("down", 0.0), low, 500.0 * _dt))      # down at once, up softly
		y += q.down
		var r := Rect2(left, p.y + y - float(K[0]) * 0.8, q.wide, float(K[0]) * 0.8)
		var off := _keeps_off(q, r, fast)
		var was: Vector2 = q.get("off", Vector2.ZERO)
		q.off = Vector2(off.x if off.x != 0.0 else move_toward(was.x, 0.0, 500.0 * _dt), off.y if off.y != 0.0 else move_toward(was.y, 0.0, 500.0 * _dt))
		if q.off != off and fast.values().any(func(z: Rect2) -> bool: return z.intersects(Rect2(r.position + q.off, r.size))): q.off = was      # its way back leads over one of them: it stays out there
		r.position += q.off
		p = (p as Vector2) + q.off
		var way := -1.0 if mine or off.y < 0.0 else 1.0      # what he takes himself falls: there the newer one stays over the older; so does one that is held over something
		var by := _gives_way(r, boxes, way)      # the newer gives way to the older, whoever's it is, so nothing that is being read jumps
		q.by = maxf(by, move_toward(q.get("by", 0.0), by, 120.0 * _dt))
		y += q.by * way
		r.position.y += q.by * way
		if a > 0.3:
			boxes.append(r)
		shown.append([q, p + Vector2(x, y), roundi(float(K[0]) * pop), a, from])
	for great: bool in [false, true]:      # the great ones over the small
		for z: Array in shown:
			var q: Dictionary = z[0]
			if (q.kind in ["crit", "hurt_crit", "heal_big"]) == great: UiLook.write(self, q.text, z[1], z[2], Color(q.hue, z[3]), UiLook.strong, z[4], 3.0 if z[2] < 28 else 4.0)

## How far r must go to lie on nothing that stands fast (UiHud.fast): the shortest way out that leads onto nothing else, and from then on the same way, so one that rises under his quests stays at their foot.
func _keeps_off(q: Dictionary, r: Rect2, fast: Dictionary) -> Vector2:
	var by := Vector2.ZERO
	var glass := Rect2(Vector2.ZERO, Ui.size())
	for turn in 2:
		for n: String in fast:
			var o: Rect2 = fast[n]
			var m := Rect2(r.position + by, r.size).grow(4.0)
			var w: int = q.get("ways", {}).get(n, -1)
			var under := w >= 0 and w < 2 and m.end.x > o.position.x and m.position.x < o.end.x and (m.position.y < o.end.y if w == 0 else m.end.y > o.position.y)      # held at its foot: it does not come out over its head
			if not under and not m.intersects(o): continue
			var L := [Vector2(0.0, o.end.y - m.position.y), Vector2(0.0, o.position.y - m.end.y), Vector2(o.position.x - m.end.x, 0.0), Vector2(o.end.x - m.position.x, 0.0)]
			if w < 0:
				if not q.has("ways"): q.ways = {}
				var best := -1
				var least := INF
				for i in 4:
					var to := Rect2(m.position + L[i], m.size)
					if i < 2 and (to.position.y < 0.0 or to.end.y > glass.end.y) or i > 1 and (to.position.x < 0.0 or to.end.x > glass.end.x): continue
					var l: float = L[i].length() + (2000.0 if fast.values().any(func(z: Rect2) -> bool: return z.intersects(to.grow(-0.1))) else 0.0)
					if l < least:
						least = l
						best = i
				if best < 0: continue
				q.ways[n] = best
			by += L[q.ways[n]]
	return by

## How far r must go, down (way 1) or up (-1), until it lies on none of these.
func _gives_way(r: Rect2, them: Array, way: float) -> float:
	var by := 0.0
	for turn in them.size():
		var hit := false
		for o: Rect2 in them:
			var m := Rect2(r.position + Vector2(-3.0, by * way), r.size + Vector2(6.0, 0.0))
			if not m.intersects(o): continue
			by += (o.end.y - m.position.y if way > 0.0 else m.end.y - o.position.y) + 3.0
			hit = true
		if not hit: break
	return by
