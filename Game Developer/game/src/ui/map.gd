class_name UiMap
extends RefCounted
## The land as a picture, for the small map and the great one: Ross's world/land/map.png when it is there, else one painted here from data/zones.json. North is up. And all the marks that belong on it. Owner: Glenn.

const FILE := "res://world/land/map.png"

static var _tex: Texture2D
static var _made := false

static func wide() -> float: return float(Data.table("zones").get("size", 3072.0))
## A place in the world as a share of the picture.
static func uv(x: float, z: float) -> Vector2: return Vector2(x, z) / wide() + Vector2(0.5, 0.5)

static func picture() -> Texture2D:
	if _tex == null:
		_tex = load(FILE) if ResourceLoader.exists(FILE) else null
		_made = _tex == null
		if _made: _tex = _paint()
	return _tex

const LAND := {"sunblossom": "a9c46a", "moonwhisper": "7c74ab", "dragonspine": "b7a9b0", "crownlands": "d8c188", "goldsands": "e6c37a", "mistveil": "8a9a72", "frostfang": "d3dfe9", "stormcoast": "7f9c94", "evernight": "6a5f92"}

static func _paint() -> Texture2D:
	var n := 384
	var im := Image.create(n, n, false, Image.FORMAT_RGB8)
	var wob := FastNoiseLite.new()
	wob.seed = 7
	wob.frequency = 0.012
	wob.fractal_octaves = 4
	var grain := FastNoiseLite.new()
	grain.seed = 3
	grain.frequency = 0.05
	var Z := Zones.zones()
	var sea := Color("7fb2bf")
	var w := wide()
	for j in n:
		for i in n:
			var x := (i / float(n) - 0.5) * w
			var z := (j / float(n) - 0.5) * w
			var dx := wob.get_noise_2d(i, j) * 190.0
			var dz := wob.get_noise_2d(i + 500, j) * 190.0
			var best := {}
			var least := INF
			var next := INF
			for q: Dictionary in Z:
				var d := Vector2((x + dx - q.x) / q.w, (z + dz - q.z) / q.h).length()
				if d < least:
					next = least
					least = d
					best = q
				elif d < next: next = d
			var out := maxf(absf(x + dx), absf(z + dz)) - w * 0.462
			var c := sea.lerp(Color("5a93a8"), clampf(out / 130.0, 0.0, 1.0))
			if out < 0.0:
				c = Color(LAND.get(best.id, "c9b98a")).lerp(Color("e6d6ac"), 0.34)
				c = c.darkened(clampf(0.07 - (next - least), 0.0, 0.07) * 3.0)
				if out > -16.0: c = c.darkened(0.35)
			im.set_pixel(i, j, c.lightened(grain.get_noise_2d(i, j) * 0.09))
	return ImageTexture.create_from_image(im)

static var lands := {}                ## the lands he has set foot in
static func start() -> void:
	lands = {}
	UiPages.anew()
	Save.keep("lands", func() -> Dictionary: return {"in": lands.keys(), "seen": UiPages.give()}, func(d: Dictionary) -> void:
		lands = {}
		for id: String in d.get("in", []): lands[id] = true
		UiPages.take(str(d.get("seen", "")), d.has("in") and not d.has("seen")))

## A game from before this was kept: he has been where he knows a hub.
static func been(land: String) -> bool: return lands.has(land) or Zones.hubs().any(func(h: Dictionary) -> bool: return h.zone == land and (Stones.known.has(h.id) or Stones.been.has(h.id)))

## Everything that stands on the maps: [{"at": Vector3, "kind", "words", "r" (an area), "dim", "id"}]. Kinds: "!" "?" area waystone home, and those of Ui.mark.
## A waystone he has not touched is there too, "unlit": in the lands he has been in; with all, wherever it is (the small map, which shows only what is near).
static func marks(all := false) -> Array:
	var o := []
	for m: Dictionary in Quests.marks(): o.append(m)
	for w: Dictionary in Folk.waystones():
		var lit: bool = w.get("known", false)
		if lit or all or been(str(Zones.one(w.id).get("zone", ""))): o.append({"at": w.at, "kind": "waystone", "words": w.name, "r": 0.0, "id": w.id, "unlit": not lit})
	for id: String in Ui.marks:
		var m: Dictionary = Ui.marks[id]
		var at: Variant = m.at.call() if m.at is Callable else m.at
		if at is Vector3: o.append({"at": at, "kind": m.kind, "words": m.words, "r": 0.0, "id": id})
	for f: Person in Folk.people.values(): if serves(f): o.append({"at": f.home, "kind": serves(f), "words": "%s\n%s" % [f.row.name, f.row.words], "r": 0.0, "id": ""})
	return o

## In the town he is in: who teaches him, sells, keeps an inn, a stable or the board of bounties has a sign on both maps (Ross: in Aurenhal nobody could find them).
static func serves(f: Person, hub := "") -> String:
	if f.row.hub != (hub if hub else Ui.place.hub): return ""
	for d: String in ["stable", "train", "bounty", "inn"]: if d in f.row.does and (d != "train" or f.row.cls == Sheet.cls): return d
	if f.row.get("craft", ""): return f.row.craft
	if not "sell" in f.row.does: return ""
	var s := str(f.row.get("shop", ""))
	return "potions" if s.begins_with("goods") else "bread" if s.get_slice("_", 0) in ["bread", "fruit", "cheese"] else "shop"

## Marks that would lie in a heap, pushed apart until each can be read. P: where they would stand; hard: these stay. Gives where each stands.
static func apart(P: PackedVector2Array, hard: Array, gap: float) -> PackedVector2Array:
	var o := P.duplicate()
	for turn in 14:
		var still := true
		for i in o.size():
			for j in i:
				var d := o[i] - o[j]
				var l := d.length()
				if l >= gap or hard[i] and hard[j]: continue
				var n := d / l if l > 0.5 else Vector2.from_angle(i * 2.4)
				var by := (gap - l) * n
				still = false
				if hard[i]: o[j] -= by
				elif hard[j]: o[i] += by
				else:
					o[i] += by * 0.5
					o[j] -= by * 0.5
		if still: break
	for i in o.size():      # who was pushed far by the crowd takes the nearest place that is free
		var far := o[i].distance_to(P[i])
		if hard[i] or far < gap * 1.2: continue
		for r in range(0, int(far), 2):
			var found := false
			for a in 24:
				var at := P[i] + Vector2.from_angle(a * TAU / 24.0) * r
				found = true
				for j in o.size():
					if j != i and at.distance_to(o[j]) < gap:
						found = false
						break
				if found:
					o[i] = at
					break
			if found: break
	return o

const SIGN := {"quest": "mark", "done": "ask", "!": "mark", "?": "ask", "waystone": "crystal", "shop": "coin", "smith": "hammer", "tailor": "needle", "scribe": "quill", "potions": "potion", "bread": "food", "train": "book", "inn": "drink", "stable": "horseshoe", "bounty": "scroll", "way": "compass", "home": "home", "boss": "skull", "star": "star"}

const SERVES := ["stable", "train", "bounty", "inn", "shop", "smith", "tailor", "scribe", "potions", "bread"]
## A waystone he has not touched: the crystal's edge, and nothing in it.
static func hollow(c: CanvasItem, at: Vector2, s := 1.0) -> void:
	var p := PackedVector2Array()
	for q: Vector2 in [Vector2(0, -11), Vector2(6.5, -4), Vector2(6.5, 4), Vector2(0, 11), Vector2(-6.5, 4), Vector2(-6.5, -4)]: p.append(at + q * s)
	c.draw_colored_polygon(p, Color(0.07, 0.09, 0.22, 0.6))
	p.append(p[0])
	p.append(p[1])      # the corner closes
	c.draw_polyline(p, Color(0.05, 0.05, 0.14, 0.95), 5.0 * s, true)
	c.draw_polyline(p, Color("d5def2"), 2.2 * s, true)

static func draw_mark(c: CanvasItem, m: Dictionary, at: Vector2, s := 1.0) -> void:
	var k := str(m.get("kind", "star"))
	if m.get("unlit", false): return hollow(c, at, s)
	if k == "waystone": UiLook.put(c, "glow", at, 40.0 * s, Color(0.3, 1.0, 0.95, 0.6))
	var hue := Color("ffd23c")
	if k == "waystone": hue = UiLook.hue("crystal")
	elif k == "boss": hue = UiLook.hue("bad")
	elif not k in ["!", "?", "quest", "done", "star"]: hue = UiLook.hue("hud")
	if m.get("dim", false): hue = Color("b9bfd0")
	if k in SERVES:
		c.draw_circle(at, 12.0 * s, Color("e8c36a"), true, -1.0, true)
		c.draw_circle(at, 10.6 * s, Color("1c2456"), true, -1.0, true)
		return Icons.draw_sign(c, SIGN[k], at, 18.0 * s, hue)
	var own := flat(SIGN.get(k, "star") + ("_grey" if m.get("dim", false) else ""))
	if own: return c.draw_texture_rect(own, Rect2(at - Vector2(13.0, 13.0) * s, Vector2(26.0, 26.0) * s), false)
	Icons.draw_sign(c, SIGN.get(k, "star"), at, 21.0 * s, hue)

## Percy, AD's ! and ? for the maps, flat and with a dark edge, in their own colours; null for the others.
static var _flats := {}
static func flat(n: String) -> Texture2D:
	if not _flats.has(n): _flats[n] = UiLook.smooth("res://ui/marks/%s_small.png" % n) if ResourceLoader.exists("res://ui/marks/%s_small.png" % n) else null
	return _flats[n]

## He himself: a small golden arrow that points where he looks.
static func draw_him(c: CanvasItem, at: Vector2, yaw: float, s := 1.0) -> void:
	var f := Vector2(sin(yaw), cos(yaw))
	var side := Vector2(-f.y, f.x)
	var P := func(k: float) -> PackedVector2Array: return PackedVector2Array([at + f * 11.0 * k, at - f * 7.0 * k + side * 7.5 * k, at - f * 3.0 * k, at - f * 7.0 * k - side * 7.5 * k])
	c.draw_colored_polygon(P.call(s * 1.3), Color(0.05, 0.04, 0.12, 0.9))
	c.draw_colored_polygon(P.call(s), Color("ffe08a"))
