extends RpgBoard
## The forge at the left, his bag at the right. A piece is laid on the anvil, its chance and its price stand there before anything is struck, and then come three strikes, with a breath before the third: that one tells.
## A miss takes stones and gold, never the piece and never a plus, and leaves it warm for the next. The bold blow is his choice, from +3 on: half the chance, two at once.

const HITS := [0.28, 0.72, 1.55]   ## seconds until each strike; the last says it
const ALL := 2.1

var p: Variant = null
var _t := -1.0
var _bold := false
var _said := {}
var _anvil: Control
var _sparks := []
var _shown := 0.0

func make() -> void:
	heading = "Forge"
	wide = 560.0
	side = 0.0
	pauses = false
	dark = 0.0
	beside = ["bag"]

func gone() -> void:
	p = null
	_t = -1.0
	_said = {}

## A piece is laid on it: from the bag, or from his own body.
func lay(q: Dictionary) -> void:
	if _t >= 0.0: return
	p = q
	_said = {}
	Snd.play("armour_on" if q.slot in ["body", "head", "hands", "feet"] else "draw", 0.5)
	fresh()
	fit()

func fresh() -> void:
	if _t >= 0.0: return
	clear()
	if p != null and RpgSheet._at(S.d.bag, p) < 0 and not (S.d.gear.get(p.slot) != null and is_same(S.d.gear[p.slot], p)): p = null
	begin_page()
	_anvil = Control.new()
	_anvil.custom_minimum_size = Vector2(0, 240)
	_anvil.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_anvil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_anvil.draw.connect(_draw_anvil)
	put(_anvil)
	if p == null: note("Lay a piece on the anvil: the right button, in the bag or on yourself.", "InkSoft")
	else:
		var c := RpgTrade.forge_costs(S, p)
		if c.is_empty(): note("Nothing more can be made of it.", "InkSoft")
		else:
			var enough: bool = S.d.stones >= c.stones and S.d.gold >= c.gold
			var l := [[{"icon": "mace", "name": "Strike", "words": "%d in 100, to +%d%s" % [roundi(c.chance * 100.0), p.plus + 1, ", still warm" if p.warm > 0.0 else ""], "high": 72.0, "dim": not enough, "on": enough}, _strike.bind(false)]]
			if p.plus >= 3 and p.plus <= 8: l.append([{"icon": "power_star", "name": "Bold blow", "words": "%d in 100, to +%d" % [roundi(c.bold * 100.0), p.plus + 2], "high": 72.0, "dim": not enough}, _strike.bind(true)])
			tiles(2, l)
			begin_row(10)
			note("It takes", "InkSoft")
			put(_Cost.new([["ore", c.stones, S.d.stones >= c.stones], ["coin", c.gold, S.d.gold >= c.gold]]))
			end()
	end()
	if p != null: _gems()
	begin_row(10)
	purse([["ore", func() -> float: return S.d.stones]])
	if p != null and RpgTrade.MELTS[p.rarity] > 0 and RpgSheet._at(S.d.bag, p) >= 0:
		button("Melt it: %d stones" % (RpgTrade.MELTS[p.rarity] + int(p.plus / 2.0)), func() -> void: Ui.ask("Melt the %s into stones? It is gone then." % S.title(p), "Melt it", func() -> void:
			var got := RpgTrade.melt(S, p)
			p = null
			told("", "%d forging stones" % got, "spell_fire")))
	end()

func _gems() -> void:
	var holes := RpgTrade.sockets(S, p)
	var mine := []
	for id: String in S.d.gems: for step in S.d.gems[id].size(): if S.d.gems[id][step] > 0: mine.append([id, step, int(S.d.gems[id][step])])
	if mine.is_empty(): return
	begin_page()
	if holes: note("A stone into its socket: press it" if p.get("gems", []).size() < holes else "Its sockets are full: a new stone takes the first one's place", "InkSoft")
	else: note("This piece has no socket.", "InkSoft")
	var c := cells(8, maxi(8, mine.size()), func(i: int) -> Dictionary: return RpgThings.gem(S, mine[i][0], mine[i][1], mine[i][2]) if i < mine.size() else {})
	c.press = func(i: int) -> void: if i < mine.size() and holes: told(RpgTrade.set_gem(S, p, mine[i][0], mine[i][1]), "", "spark")
	var mix := []
	for g: Array in mine:
		if g[2] < S.D.items.mix.same or g[1] >= 5: continue
		var row := RpgThings.gem(S, g[0], g[1] + 1)
		mix.append([{"icon": "gem", "name": "Mix three", "rare": row.rare, "words": row.name, "right": n(RpgTrade.mix_price(S)), "coin": true, "card": row, "high": 62.0}, func() -> void:
			var many := RpgTrade.mix(S, g[0], g[1])
			told("" if many else "not enough gold", "Two came of it" if many == 2 else "", "spell_ready")])
	if mix: tiles(2, mix.slice(0, 4))
	end()

# ---- the moment ----

func _strike(bold: bool) -> void:
	if _t >= 0.0 or p == null: return
	var c := RpgTrade.forge_costs(S, p)
	if S.d.stones < c.stones: return told("%d forging stones short" % (c.stones - S.d.stones))
	if S.d.gold < c.gold: return told(RpgTrade.short(S, c.gold))
	_bold = bold
	_said = {}
	_t = 0.0

func tick(dt: float) -> void:
	_shown += dt
	for q: Dictionary in _sparks:
		q.t += dt
		q.v.y += 900.0 * dt
		q.at += q.v * dt
	_sparks = _sparks.filter(func(q: Dictionary) -> bool: return q.t < q.of)
	if _anvil: _anvil.queue_redraw()
	if _t < 0.0: return
	var was := _t
	_t += dt
	for i in 3:
		if was >= HITS[i] or _t < HITS[i]: continue
		if i < 2:
			Snd.play("anvil", 0.75, 1.0 + 0.06 * i)
			_fly(14, "ffb24a")
			continue
		var plus: int = p.plus
		_said = RpgTrade.forge(S, p, _bold)
		if _said.get("ok", false):
			Snd.play("anvil", 1.0, 1.22)
			Snd.play("spell_ready", 0.9, 1.0 + 0.03 * plus)
			_fly(46, "ffe08a")
			_said["words"] = "+%d" % p.plus
		else:
			Snd.play("thud", 0.8)
			_fly(8, "9a9aa8")
			_said["words"] = str(_said.get("why", "It did not take. The steel is warm: +%d in 100 next time" % roundi(p.warm * 100.0)))
		_shown = 0.0
	if _t > ALL:
		_t = -1.0
		K.changed()
		K.dirty()
		fresh()
		fit()

func _fly(many: int, c: String) -> void:
	for i in many:
		var a := randf_range(-PI, 0.0)
		_sparks.append({"at": Vector2(randf_range(-14, 14), 0), "v": Vector2(cos(a) * randf_range(90, 330), sin(a) * randf_range(120, 420)), "t": 0.0, "of": randf_range(0.35, 0.8), "c": Color(c)})

func _draw_anvil() -> void:
	var w := _anvil.size.x
	var mid := Vector2(w * 0.5, 140.0)
	# the anvil: a horn, a face, a waist, a foot
	var iron := Color("3c3e48")
	var light := Color("6a6e7c")
	var a := PackedVector2Array([Vector2(-118, 0), Vector2(74, 0), Vector2(74, 20), Vector2(40, 34), Vector2(28, 52), Vector2(34, 68), Vector2(58, 80), Vector2(58, 90), Vector2(-58, 90), Vector2(-58, 80), Vector2(-34, 68), Vector2(-28, 52), Vector2(-42, 32), Vector2(-84, 20)])
	for i in a.size(): a[i] += mid
	_anvil.draw_colored_polygon(a, iron)
	_anvil.draw_rect(Rect2(mid + Vector2(-112, 0), Vector2(186, 6)), light)
	_anvil.draw_polyline(a + PackedVector2Array([a[0]]), Color("1d1a18"), 2.5, true)
	if p != null:
		var hot := 0.0
		if _t >= 0.0: hot = clampf(_t / 1.2, 0.0, 1.0)
		elif p.warm > 0.0: hot = 0.35
		var hop := 0.0
		if _t >= 0.0: for h: float in HITS: if _t > h and _t < h + 0.12: hop = (1.0 - (_t - h) / 0.12) * 6.0
		var row := RpgThings.piece(S, p, {"plain": true})
		if row.rare != "common": _anvil.draw_circle(mid - Vector2(0, 46), 58.0, Color(UiLook.hue(row.rare), 0.16))
		UiLook.draw_icon(_anvil, row.icon, mid - Vector2(0, 44.0 - hop), 104.0, Color.WHITE.lerp(Color(1.5, 0.95, 0.55), hot * 0.7))
		# the hammer: up between the blows, and held a breath before the third
		if _t >= 0.0:
			var up := 1.0
			for i in 3:
				var from: float = HITS[i - 1] if i else 0.0
				if _t < HITS[i]:
					var k: float = (_t - from) / (HITS[i] - from)
					up = sin(clampf(k * 1.25, 0.0, 1.0) * PI * 0.5) if k < 0.86 else 1.0 - pow((k - 0.86) / 0.14, 2.0)
					break
				up = clampf((_t - HITS[2]) * 3.0, 0.0, 1.0)
			_anvil.draw_set_transform(mid + Vector2(96, -52), lerpf(-0.95, 0.42, up), Vector2(0.86, 0.86))
			_anvil.draw_rect(Rect2(-104, -5, 110, 10), Color("7a5232"))
			_anvil.draw_rect(Rect2(-126, -24, 36, 48), Color("565a68"))
			_anvil.draw_rect(Rect2(-126, -24, 36, 9), Color("8a90a2"))
			_anvil.draw_rect(Rect2(-126, -24, 36, 48), Color("1d1a18"), false, 2.0)
			_anvil.draw_set_transform(Vector2.ZERO)
	if p != null: UiLook.write(_anvil, S.title(p), Vector2(w * 0.5, 20), UiLook.size + 3, UiLook.hue("ink" if p.rarity == "common" else RpgThings.rare(p.rarity)), UiLook.strong, 0.5)
	for q: Dictionary in _sparks:
		var k: float = 1.0 - q.t / q.of
		_anvil.draw_line(mid + q.at - Vector2(0, 14), mid + q.at - Vector2(0, 14) - q.v * 0.022, Color(q.c, k), 2.6 * k + 0.6, true)
	if _said.has("words"):
		var ok: bool = _said.get("ok", false)
		var k := clampf(_shown / 0.14, 0.0, 1.0)
		if ok: UiLook.write(_anvil, _said.words, Vector2(w * 0.5 + 92.0, 74.0), roundi(lerpf(78.0, 50.0, k)), UiLook.hue("good"), UiLook.strong, 0.5, 5.0)
		else: UiLook.write(_anvil, _said.words, Vector2(w * 0.5, _anvil.size.y - 2.0), UiLook.size, UiLook.hue("bad"), UiLook.strong, 0.5)

class _Cost extends Control:
	var l: Array
	func _init(l_: Array) -> void:
		l = l_
		custom_minimum_size = Vector2(200, 30)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _draw() -> void:
		var x := 0.0
		for q: Array in l:
			UiLook.draw_icon(self, q[0], Vector2(x + 14, 15), 28.0)
			var s := RpgBoard.n(q[1])
			UiLook.write(self, s, Vector2(x + 32, 21), UiLook.size, UiLook.hue("ink" if q[2] else "bad"), UiLook.strong)
			x += 32.0 + UiLook.wide(s, UiLook.size, UiLook.strong) + 18.0
