class_name UiPlates
extends Control
## Names over heads: foes with level and health (V: all of them; else only whom he fights, looks at or has hurt), what they cast, and people with what they are and their "!" or "?". Owner: Glenn.

const FAR := 38.0
const PEOPLE := 22.0
const PASSER := 9.0                  ## who only walks by has his name as near as this
const MARK := 78.0                   ## a "!" or "?" is seen as far as Folk.list knows people

var _t := 0.0
var boxes: Array[Rect2] = []         ## where a name or a bar was drawn this time
var _seen := {}                      ## somebody's id -> 0 to 1, how much of his name is there
var _dt := 0.0
var _up := {}                        ## a foe's id -> how far his name stands over its place, so that none lies over another
var of := {}                         ## a foe's id -> his own: the numbers rise beside it

func tick(dt: float) -> void:
	_t += dt
	_dt += dt
	queue_redraw()

func _draw() -> void:
	boxes.clear()
	of.clear()
	if Ui.shown.has("map") or Ui.shown.has("talents") or Ui.pauses(): return
	var eye := Main.it.hero.at
	var L: Array = []
	for u in Mobs.list:
		if u == Combat.hero or u.dead: continue
		var d := u.at.distance_to(eye)
		var great := u.rank in ["boss", "elite", "rare"]
		var far := FAR * (1.6 if great else 1.0)
		if d > far: continue
		L.append([d, u, far])
	if Combat.target and not Combat.target.dead and not Mobs.list.has(Combat.target): L.append([Combat.target.at.distance_to(eye), Combat.target, FAR])
	for q: Array in L:
		var p: Variant = UiHud.on_glass(q[1].head() + Vector3(0, 0.32, 0))
		q.append(p.y if p != null else -9999.0)
	L.sort_custom(func(a: Array, b: Array) -> bool: return a[3] > b[3])      # the lowest first: the others step up over it
	var had := _up
	_up = {}
	for q: Array in L: _foe(q[1], q[0], q[2], had)
	_people(eye)
	for id: String in Ui.plates:
		var o: Dictionary = Ui.plates[id]
		_somebody({"name": o.get("name", ""), "words": o.get("words", ""), "mark": o.get("mark", ""), "at": o.at.call() if o.at is Callable else o.at, "tall": o.get("tall", 1.9)}, eye)

## In a crowd no name lies over another: first whoever has something for him, then whoever has a name of his own, last who only walks by; and the nearer before the farther.
func _people(eye: Vector3) -> void:
	var L: Array = []
	for f in Folk.list:
		if not (f.get("kind", "person") == "person" or f.get("mark", "")) or not f.get("at") is Vector3: continue
		var who: Person = Folk.people.get(f.id)
		var rank := 0 if f.get("mark", "") else 1 if who and UiMap.serves(who) else 3 if who is Passer else 2
		if f.get("line", ""): rank = mini(rank, 1)      # who speaks is heard, and the names round him give way
		var d: float = f.at.distance_to(eye)
		L.append([rank * 100.0 + d - (2.0 if _seen.get(f.id, 0.0) > 0.0 else 0.0), f, d < PASSER or rank < 3])
	L.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var step := _dt * 5.0
	_dt = 0.0
	var was := _seen
	_seen = {}
	var took: Array[Rect2] = []
	for q: Array in L:
		var f: Dictionary = q[1]
		var p: Variant = UiHud.on_glass(f.at + Vector3(0, float(f.get("tall", 1.9)) + 0.25, 0))
		var room := false
		if p != null and q[2]:
			var r := _room(f, p)
			room = not took.any(func(o: Rect2) -> bool: return o.intersects(r))
			if Drops.covers(f.at, r) and f.get("mark", "") == "": room = false      # beside a piece that lies there he lets its name be read
			if room and f.at.distance_to(eye) < PEOPLE: took.append(r)
		var k := clampf(float(was.get(f.id, 0.0)) + (step if room else -step), 0.0, 1.0)
		if k > 0.0: _seen[f.id] = k
		elif f.get("mark", "") == "": continue      # a mark is seen in any throng, the name under it only where there is room
		_somebody(f, eye, k)

## What somebody's name takes with all that hangs on it, p the middle of its foot: what he is under it, his words or his mark over it.
func _room(f: Dictionary, p: Vector2, near := true) -> Rect2:
	var l := UiLook.broken(str(f.line), 260.0, 15, UiLook.text) if f.get("line", "") and near else PackedStringArray()
	var w := UiLook.wide(str(f.get("name", "")), 16, UiLook.strong)
	for q in l: w = maxf(w, UiLook.wide(q, 15, UiLook.text) + 24.0)
	if l.is_empty() and f.get("words", ""): w = maxf(w, UiLook.wide(str(f.words), 13, UiLook.soft))
	var up := (74.0 if f.get("mark", "") else 16.0) + (24.0 + 19.0 * l.size() if l else 0.0)
	return Rect2(p.x - w * 0.5, p.y - up, w, up + (20.0 if l.is_empty() and f.get("words", "") else 4.0))

## Where a name may stand while the glass tells of a great moment: in a fight it steps down from under it, else it goes for that while (null).
func _free(p: Vector2, w: float, up: float, down: float) -> Variant:
	for A: Rect2 in [Ui.it.hud.fan.area(), Ui.it.hud.place_area(), Ui.it.hud.lines_area()]:
		if A.size.x > 0.0 and A.intersects(Rect2(p.x - w * 0.5, p.y - up, w, up + down)):
			if not (Combat.hero and Combat.hero.in_fight): return null
			p.y = A.end.y + up + 4.0
	boxes.append(Rect2(p.x - w * 0.5, p.y - up, w, up + down))
	return p

## had: how far each stood over its place a moment ago.
func _foe(u: Unit, d: float, far: float, had: Dictionary) -> void:
	if Ui.it.hud.frames.has_bar(u): return      # his name and his health stand at the top already, and he is to be seen
	var aimed := u == Combat.target
	var p: Variant = UiHud.on_glass(u.head() + Vector3(0, 0.32, 0))
	if p == null: return
	var hurt := u.hp < u.hp_max - 0.5 or u.in_fight
	var thing := UiHud.thing(u)
	var bar: bool = u.foe and not thing and (aimed or hurt or Save.settings.get("plates", false))
	if not aimed and not hurt and d > 20.0 and u.rank == "" and not Save.settings.get("plates", false): return
	var a := clampf((far - d) / 5.0, 0.0, 1.0)
	if not aimed: a *= 0.92
	p = (p as Vector2).round()
	var name_ := u.name if u.name else u.id.capitalize()
	var great := u.rank in ["boss", "elite", "rare"]
	var s := 17 if aimed else 15
	var c := UiHud.danger(u.level) if u.foe else UiLook.hue("good")
	var w := (112.0 if aimed else 88.0) * (1.25 if great else 1.0)
	var lw := UiLook.wide(str(u.level), s - 1, UiLook.strong) if not thing else -6.0
	var nw := UiLook.wide(name_, s, UiLook.strong)
	var bare := aimed and bar      # whom he has chosen is named in the frame at the right: here only his bars, over his own bows
	if bare: nw = 0.0
	var casts: bool = bar and not u.cast.is_empty() and float(u.cast.get("of", 0)) > 0.0
	var me := u.get_instance_id()
	var wide_ := maxf(w, nw + lw + 6.0)
	var up := 8.0 if bare else 28.0 if bar else 16.0
	var down := (24.0 if casts and not bare else 17.0 if casts else 5.0) if bar else 4.0
	var y0: float = p.y
	p = _free(p, wide_, up, down)
	if p == null: return
	var full: Rect2 = boxes[-1]
	if p.y == y0:
		var r_ := full
		for i in 6:      # in a throng: over whoever stands there, and no higher than a hand
			var on := of.values().filter(func(o: Rect2) -> bool: return o.intersects(r_))
			if on.is_empty(): break
			r_.position.y = on.map(func(o: Rect2) -> float: return o.position.y).min() - r_.size.y
		var to := full.position.y - r_.position.y
		if to > 130.0: to = 0.0
		var now: float = lerpf(float(had.get(me, to)), to, 1.0 - exp(-14.0 * minf(_dt, 0.1)))
		if absf(now - to) < 0.6: now = to
		_up[me] = now
		p.y = roundf(p.y - now)
		full.position.y -= to
		boxes[-1] = full
	of[me] = full
	var x: float = p.x - (nw + lw + 6.0) * 0.5
	var y: float = p.y - (12.0 if bar else 2.0)
	if aimed: UiLook.put(self, "glow", Vector2(p.x, y + 2.0), w * 1.9, Color(1.0, 0.85, 0.4, 0.20 * a))
	if not thing and not bare: UiLook.write(self, str(u.level), Vector2(x, y), s - 1, Color(c, a), UiLook.strong, 0.0, 2.5)
	if not bare: UiLook.write(self, name_, Vector2(x + lw + 6.0, y), s, Color(1, 1, 1, a) if u.rank == "" else UiLook.hue("legendary" if u.rank == "boss" else "crit" if u.rank == "elite" else "rare", a).lightened(0.3), UiLook.strong, 0.0, 2.5)
	if great and not bare: Icons.draw_sign(self, "crown" if u.rank != "rare" else "star", Vector2(x - 12.0, y - 5.0), 16.0, Color(UiLook.hue("metal"), a))
	if not bar: return
	var r := Rect2(p.x - w * 0.5, p.y - 6.0, w, 10.0 if aimed else 8.0)
	UiLook.bar(self, r, u.share(), UiLook.hue("foe" if u.foe else "health"), 0.0, aimed, a)
	if u.shield > 0.0: UiBox.nine(get_canvas_item(), "fill", Rect2(r.position + Vector2(1, 1), Vector2((r.size.x - 2.0) * clampf(u.shield / u.hp_max, 0.05, 1.0), 3.0)), Color(UiLook.hue("shield"), a))
	if casts:
		var can: bool = u.cast.get("can_break", true)
		var q := Rect2(r.position.x, r.end.y + 3.0, w, 9.0)
		var k := clampf(float(u.cast.t) / float(u.cast.of), 0.0, 1.0)
		UiLook.bar(self, q, 1.0 - k if u.cast.get("channel", false) else k, UiLook.hue("cast" if can else "locked"), 0.0, false, a)
		if not bare: UiLook.write(self, str(u.cast.get("name", "")), Vector2(p.x, q.end.y + 12.0), 13, Color(UiLook.hue("cast" if can else "locked").lightened(0.3), a), UiLook.strong, 0.5, 2.0)

func _somebody(f: Dictionary, eye: Vector3, much := 1.0) -> void:
	if not f.get("at") is Vector3: return
	var at: Vector3 = f.at
	var d := at.distance_to(eye)
	var mark := str(f.get("mark", ""))
	if d > (MARK if mark else PEOPLE): return
	var p: Variant = UiHud.on_glass(at + Vector3(0, float(f.get("tall", 1.9)) + 0.25, 0))
	if p == null: return
	p = (p as Vector2).round()
	var a := clampf((PEOPLE - d) / 4.0, 0.0, 1.0) * much
	var R := _room(f, p, a > 0.0)
	var foot: Vector2 = p
	p = _free(p, R.size.x, p.y - R.position.y, R.end.y - p.y)
	var sizes := clampf(1.2 - d / 75.0, 0.66, 1.0)
	var bob := sin(_t * 2.6 + at.x) * 2.5
	var there := clampf((MARK - d) / 8.0, 0.0, 1.0)
	if mark and f.get("dim", false): mark += "-"
	if p == null:      # a land's name or what is told stands there: the name goes for that while, the mark steps out from under it
		if mark: draw_mark(self, mark, _out(foot - Vector2(0, 22.0), 32.0 * sizes) + Vector2(0, bob), sizes, there)
		return
	if a <= 0.0: boxes.pop_back()      # a mark alone is no name
	if a > 0.0 and f.get("name", ""):
		UiLook.write(self, f.name, p, 16, Color(UiLook.hue("good").lightened(0.25), a), UiLook.strong, 0.5, 2.5)
		var by := Folk.near()      # who hears him now: the key stands beside his name, and a ring of gold under him (Stan)
		if by and by.id == f.get("id", "") and Ui.key_of("use") and not Ui.shown:
			var kw := UiLook.key(self, Ui.key_of("use"), Vector2.ZERO, 1.0, true)
			UiLook.key(self, Ui.key_of("use"), p + Vector2(-UiLook.wide(f.name, 16, UiLook.strong) * 0.5 - kw * 0.5 - 7.0, -5.0), a)
		if f.get("line", ""): _speech(p, str(f.line), a)
		elif f.get("words", ""): UiLook.write(self, f.words, p + Vector2(0, 16), 13, UiLook.hue("hud", a * 0.9), UiLook.soft, 0.5, 2.0)
	if mark: draw_mark(self, mark, p - Vector2(0, (44.0 if a > 0.3 else 22.0) + (0.0 if not f.get("line", "") else 24.0 + 19.0 * UiLook.broken(str(f.line), 260.0, 15, UiLook.text).size()) - bob), sizes, there)

## Where a mark stands that would lie on the great words or on what is told: right under them. r: half as large as it is.
static func _out(p: Vector2, r: float) -> Vector2:
	for turn in 2:
		for A: Rect2 in [Ui.it.hud.fan.area(), Ui.it.hud.place_area(), Ui.it.hud.lines_area()]:
			if A.size.x > 0.0 and A.intersects(Rect2(p - Vector2(r, r), Vector2(r, r) * 2.0)): p.y = A.end.y + r + 4.0
	return p

## What somebody says in passing, in a small bubble over the name.
func _speech(p: Vector2, line: String, a: float) -> void:
	var l := UiLook.broken(line, 260.0, 15, UiLook.text)
	var w := 0.0
	for q in l: w = maxf(w, UiLook.wide(q, 15, UiLook.text))
	var r := Rect2(p.x - w * 0.5 - 12.0, p.y - 26.0 - l.size() * 19.0 - 10.0, w + 24.0, l.size() * 19.0 + 14.0)
	UiLook.lay(self, "plate", r, a)
	for i in l.size(): UiLook.write(self, l[i], Vector2(p.x, r.position.y + 21.0 + i * 19.0), 15, UiLook.hue("hud", a), UiLook.text, 0.5)

static var _marks := {}
## The golden "!" and "?" (grey: not yet: "!-" "?-"), Percy, AD's (ui/marks), in their own colours. small: the flat ones for a map.
static func mark_pic(mark: String, small := false) -> Texture2D:
	var n := ("mark" if mark.begins_with("!") else "ask") + ("_grey" if mark.ends_with("-") else "") + ("_small" if small else "")
	if not _marks.has(n): _marks[n] = UiLook.smooth("res://ui/marks/%s.png" % n)
	return _marks[n]
static func draw_mark(c: CanvasItem, mark: String, at: Vector2, k := 1.0, a := 1.0) -> void:
	var grey := mark.ends_with("-")
	UiLook.put(c, "glow", at, 76.0 * k, Color(1.0, 0.75, 0.2, (0.0 if grey else 0.42) * a))
	var w := (56.0 if grey else 64.0) * k
	c.draw_texture_rect(mark_pic(mark), Rect2(at - Vector2(w, w) * 0.5, Vector2(w, w)), false, Color(1, 1, 1, a))
