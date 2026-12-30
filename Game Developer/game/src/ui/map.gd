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

## Everything that stands on the maps: [{"at": Vector3, "kind", "words", "r" (an area), "dim", "id"}]. Kinds: "!" "?" area waystone home, and those of Ui.mark.
static func marks() -> Array:
	var o := []
	for m: Dictionary in Quests.marks(): o.append(m)
	for w: Dictionary in Folk.waystones(): if w.get("known", false): o.append({"at": w.at, "kind": "waystone", "words": w.name, "r": 0.0, "id": w.id})
	for id: String in Ui.marks:
		var m: Dictionary = Ui.marks[id]
		var at: Variant = m.at.call() if m.at is Callable else m.at
		if at is Vector3: o.append({"at": at, "kind": m.kind, "words": m.words, "r": 0.0, "id": id})
	for f: Person in Folk.people.values(): if serves(f): o.append({"at": f.home, "kind": serves(f), "words": "%s\n%s" % [f.row.name, f.row.words], "r": 0.0, "id": ""})
	return o

## In the town he is in: who teaches him, sells, keeps an inn, a stable or the board of bounties has a sign on both maps (Ross: in Aurenhal nobody could find them).
static func serves(f: Person) -> String:
	if f.row.hub == Ui.place.hub: for d: String in ["stable", "train", "bounty", "inn", "sell"]: if d in f.row.does and (d != "train" or f.row.cls == Sheet.cls): return "shop" if d == "sell" else d
	return ""

const SIGN := {"quest": "mark", "done": "ask", "!": "mark", "?": "ask", "waystone": "crystal", "shop": "coin", "train": "book", "inn": "drink", "stable": "horseshoe", "bounty": "scroll", "way": "compass", "home": "home", "boss": "skull", "star": "star"}

static func draw_mark(c: CanvasItem, m: Dictionary, at: Vector2, s := 1.0) -> void:
	var k := str(m.get("kind", "star"))
	var hue := Color("ffd23c")
	if k == "waystone": hue = UiLook.hue("crystal")
	elif k == "boss": hue = UiLook.hue("bad")
	elif not k in ["!", "?", "quest", "done", "star"]: hue = UiLook.hue("hud")
	if m.get("dim", false): hue = Color("b9bfd0")
	if k in ["stable", "train", "bounty", "inn", "shop"]:
		c.draw_circle(at, 12.0 * s, Color("e8c36a"), true, -1.0, true)
		c.draw_circle(at, 10.6 * s, Color("1c2456"), true, -1.0, true)
		return Icons.draw_sign(c, SIGN[k], at, 16.0 * s, hue)
	Icons.draw_sign(c, SIGN.get(k, "star"), at, 21.0 * s, hue)

## He himself: a small golden arrow that points where he looks.
static func draw_him(c: CanvasItem, at: Vector2, yaw: float, s := 1.0) -> void:
	var f := Vector2(sin(yaw), cos(yaw))
	var side := Vector2(-f.y, f.x)
	var P := func(k: float) -> PackedVector2Array: return PackedVector2Array([at + f * 11.0 * k, at - f * 7.0 * k + side * 7.5 * k, at - f * 3.0 * k, at - f * 7.0 * k - side * 7.5 * k])
	c.draw_colored_polygon(P.call(s * 1.3), Color(0.05, 0.04, 0.12, 0.9))
	c.draw_colored_polygon(P.call(s), Color("ffe08a"))
