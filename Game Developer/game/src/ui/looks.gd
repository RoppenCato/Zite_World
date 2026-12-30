class_name UiLooks
extends RefCounted
## What a hero may look like, and one made of it to look at: skin, hair, eyes as numbers in Sheet.look, their colours here. Owner: Glenn. Neil dyes the hero in the world with the same: UiLooks.SKIN[look.skin].

const SKIN := [Color("f7d9c4"), Color("eebf9b"), Color("d99f74"), Color("b87a4f"), Color("8a5636"), Color("5d3925"), Color("c9d6b4"), Color("b9c4e6")]
const HAIR := [Color("2a2326"), Color("5a3a26"), Color("8e5a30"), Color("c4833c"), Color("eac46a"), Color("f2ead2"), Color("b0402c"), Color("8a8f9c"), Color("4f8fd0"), Color("9a62c8"), Color("e07aa8"), Color("4fae8a")]
const EYES := [Color("6b4a2e"), Color("4d8a4a"), Color("4a86d0"), Color("8a6ad0"), Color("e0a83a"), Color("2fc4c4")]
const FACES := 4

## The colours to choose among: {"SKIN", "HAIR", "EYES"}. The hero is dyed by Hero.dyes() (Percy's, models/hero/colours.json, else the ones above), so the board asks the same: what one picks is what one gets.
static func dyes() -> Dictionary: return Ui.maybe(Hero, "dyes", [], {"SKIN": SKIN, "HAIR": HAIR, "EYES": EYES})
static func dye(kind: String, i: Variant) -> Color:
	var L: Array = dyes()[kind]
	return L[int(i) % L.size()]

const HAIRS := 6
const BEARDS := 5            ## the first is none

static func fresh(sex := "m") -> Dictionary: return {"sex": sex, "hair": 1, "hair_colour": 1, "beard": 0, "skin": 1, "face": 0, "eyes": 2}
static func any() -> Dictionary: return {"sex": ["m", "f"].pick_random(), "hair": randi() % HAIRS, "hair_colour": randi() % 8, "beard": [0, 0, 1, 2, 3, 4].pick_random(), "skin": randi() % 6, "face": randi() % FACES, "eyes": randi() % EYES.size()}

static func ours() -> bool: return Fig.has("hero/hero_m")

## A figure of him in the first things of his class, standing by himself (his world is whoever's he is laid in). gear: slot -> item, else the first.
static func figure(cls: String, look: Dictionary) -> Fig:
	var skin := dye("SKIN", look.get("skin", 0))
	var hair := dye("HAIR", look.get("hair_colour", 0))
	var man: bool = look.get("sex", "m") == "m"
	if ours():
		var file := "hero/hero_m" if man else "hero/hero_f"
		var M: Dictionary = Fig.src(file).meshes
		var w := ["body", "hair_%d" % (int(look.get("hair", 0)) + 1)]
		for n: String in ["face", "eyes", "iris", "brows"]: w.append("%s_%d" % [n, int(look.get("face", 0)) + 1])
		if man and int(look.get("beard", 0)) > 0: w.append("beard_%d" % int(look.beard))
		var f := Fig.person({"file": file, "wear": w.filter(func(n: String) -> bool: return M.has(n)), "tint": {}})
		var c := "armor/%s_00" % cls
		var end_ := "_m" if man else "_f"
		if Fig.has(c):
			for m: String in Fig.src(c).meshes: if m.ends_with(end_): f.put_on(m, Fig.src(c))
		else:
			for m: String in M: if m.begins_with("under"): f.put_on(m)
		_dye(f, skin, hair, dye("EYES", look.get("eyes", 2)))
		return f
	# the starter's people, until Percy's heroes are there
	var head := ("head_m%d" if man else "head_f%d") % (1 + int(look.get("face", 0)) % 3)
	var wear := [head, head + "_hair"] + (["tunicA", "tunicA_trim", "trousers", "boots", "arms" if man else "armsF", "fists"] if cls == "warrior" else ["dress", "dress_trim", "cloak", "cloak_trim", "arms" if man else "armsF", "fists"])
	var f := Fig.person({"file": "people", "wear": wear, "tint": {"tunicA": Color("7d5a45"), "dress": Color("4c64c0"), "cloak": Color("38478f")}, "arms": {"R": "sword"} if cls == "warrior" else {}})
	f.tint(head + "_hair", hair)
	f.tint(head, skin.lightened(0.15))
	return f

static func _dye(f: Fig, skin: Color, hair: Color, eyes: Color) -> void:
	for n: String in f.parts:
		if n.begins_with("hair") or n.begins_with("beard"): f.tint(n, hair)
		elif n == "body" or n.begins_with("face"): f.tint(n, skin)
		elif n.begins_with("brows"): f.tint(n, hair.darkened(0.15))
		elif n.begins_with("iris"): f.tint(n, eyes)
