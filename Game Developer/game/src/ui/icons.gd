class_name Icons
extends RefCounted
## The picture of anything by its id: `Icons.draw(canvas, "m_fireball", rect)`, `Icons.of("sword_04")` gives the texture or null. They lie in game/ui/icons/<id>.png (Percy, AD delivers them: 128 x 128, to the edge, no frame).
## What is not painted yet gets a made one: a simple sign (game/ui/signs, tools/ui/signs.py) on the colour of its school, its tier or its kind. Owner: Glenn.
## An id may come as it lies on the bar: "item:trk_x", "potion:potion_health_2", "mount:mount_moonstag".

static var _pics := {}
static var _signs := {}
static var _made := {}
static var missing := {}             ## asked for and not painted: for the list of what is still owed

const TIERS := ["b08a5c", "5c9a52", "9a7fe0", "3fae98", "6f8fc4", "e0a63c", "c4a04a", "6aa56a", "9fc8e8", "62c4ee", "3f6fc0", "8a4fd0", "d9a6ff"]
## abilities, talents, trees, auras and things by their id
const SIGNS := {
	"w_attack": "sword", "w_crushing_blow": "greatmace", "w_war_cry": "horn", "w_charge": "run", "w_open_wounds": "wound", "w_hamstring": "slash", "w_cyclone": "whirl", "w_pommel": "fist", "w_earthshaker": "crack", "w_headsman": "greataxe", "w_skyfall": "leap", "w_second_wind": "heart",
	"w_armorbreaker": "broken", "w_steelstorm": "whirl", "w_iron_skin": "shield", "w_titan": "fist", "w_faultline": "crack", "w_ancestors": "ghost", "w_unbroken": "tomb", "w_worldbreaker": "greatsword", "w_mortal_wound": "skull", "w_blood_frenzy": "claw", "w_shield_slam": "shield", "w_aegis": "shield",
	"m_wand": "wand", "m_fireball": "flame", "m_frostbolt": "crystal", "m_thunderbolt": "bolt", "m_kindled_mind": "eye", "m_frost_ring": "snow", "m_blink": "step", "m_chain_lightning": "chain", "m_cinderbrand": "sun", "m_discharge": "burst", "m_frost_ward": "shield", "m_hush": "hush", "m_blizzard": "snow",
	"m_wellspring": "drop", "m_wildfire": "burst", "m_meteor": "meteor", "m_crystal_tomb": "tomb", "m_ball_lightning": "orb", "m_stormcaller": "bolt", "m_glacier_orb": "orb", "m_phoenix": "bird", "m_time_warp": "glass", "m_cataclysm": "meteor", "m_combustion": "flame", "m_ice_lance": "crystal", "m_overload": "bolt",
	"warlord": "greatsword", "berserker": "claw", "guardian": "shield", "pyromancer": "flame", "cryomancer": "snow", "stormweaver": "bolt", "cls_warrior": "sword", "cls_magician": "staff",
	"heavy_hand": "greatmace", "deep_cuts": "wound", "quick_study": "book", "bloodscent": "drop", "long_stride": "run", "tactician": "horn", "rolling_blows": "whirl", "opened_guard": "broken", "mortal_wound": "skull", "weapon_lore": "axe", "ruin": "burst", "merciless": "greataxe", "gorestorm": "whirl", "executioner": "skull", "bladestorm": "whirl", "w_bladestorm": "whirl",
	"fury": "star", "quick_hands": "hands", "thick_blood": "drop", "bloodthirst": "heart", "battle_trance": "eye", "wild_swings": "slash", "frenzy": "claw", "whirl": "whirl", "blood_frenzy": "claw", "pain_is_fuel": "wound", "rampage": "sword", "unstoppable": "run", "steel_tempest": "whirl", "savage": "tooth", "warcrime": "greatsword",
	"toughness": "chest", "shield_mastery": "shield", "taunting_blows": "horn", "thorns": "leaf", "steady": "anvil", "firm_grip": "fist", "shield_slam": "shield", "vitality": "heart", "reprisal": "slash", "living_wall": "tomb", "aftershock": "crack", "second_skin": "chest", "bulwark": "shield", "colossus": "fist", "aegis": "shield",
	"kindling": "flame", "slow_burn": "glass", "quick_spark": "wand", "scorched_earth": "crack", "ember_heart": "heart", "singe": "star", "cinderstorm": "sun", "pyre": "flame", "combustion": "burst", "hot_streak": "meteor", "backdraft": "whirl", "flameskin": "man", "conflagration": "skull", "sunfire": "sun", "heart_of_the_phoenix": "bird",
	"deep_cold": "snow", "bitter_wind": "whirl", "thin_ice": "crack", "shatter": "broken", "hoarfrost": "snow", "cold_blood": "drop", "ice_barrier": "shield", "icicles": "crystal", "ice_lance": "crystal", "permafrost": "anvil", "winters_reach": "hands", "frozen_heart": "heart", "avalanche": "wave", "orbiter": "orb", "absolute_zero": "burst",
	"charged_air": "bolt", "static_field": "web", "quicksilver": "step", "arc": "leap", "conductor": "chain", "grounded": "tree", "surge": "up", "flashover": "step", "overload": "bolt", "high_voltage": "star", "storm_cell": "crystal", "live_wire": "orb", "thunderhead": "burst", "superconductor": "chain", "eye_of_the_storm": "eye", "static_overload": "chain",
	"trk_gloop_crown": "crown", "trk_bristle_tusk": "tooth", "trk_honey_jar": "jar", "trk_silk_spindle": "spindle", "trk_hollow_acorn": "acorn", "trk_stonefist_knuckle": "fist", "trk_prism_core": "crystal", "trk_stormfeather": "feather", "trk_stinger_vial": "potion", "trk_hourglass": "glass", "trk_murk_lantern": "lantern", "trk_hydra_tooth": "tooth",
	"trk_jarls_horn": "horn", "trk_rime_mirror": "mirror", "trk_dread_compass": "compass", "trk_leviathan_pearl": "pearl", "trk_hollow_star": "star", "trk_night_scale": "leaf", "trk_zite_heart": "crystal", "trk_lucky_clover": "clover", "trk_ember_bottle": "potion", "trk_horseshoe": "horseshoe", "trk_thunder_drum": "drum", "trk_frozen_tear": "drop",
	"trk_giants_belt_buckle": "belt", "trk_sprite_dust": "bag", "trk_old_medal": "medal", "trk_scarab_brooch": "trinket",
	"coin": "coin", "bag": "bag", "home": "home", "charm": "home", "sheet": "man", "book": "book", "talents": "tree", "quests": "scroll", "map": "map", "menu": "menu", "dazed": "whirl", "burning": "flame", "chilled": "snow", "frozen": "snow", "poison": "drop", "silenced": "hush", "rested": "moon", "food": "food", "drink": "drink"}
## colours of what has no school
const HUES := {"warlord": "e2603a", "berserker": "d6334a", "guardian": "e0b04a", "pyromancer": "ff8a3c", "cryomancer": "7fd8ff", "stormweaver": "a98cff", "cls_warrior": "e08a4a", "cls_magician": "6aa8ff", "coin": "e8b040", "poison": "7ac04a", "food": "c98a4a", "drink": "5aa0e0"}
const WORDS := {"health": "potion", "mana": "potion", "potion": "potion", "food": "food", "drink": "drink", "bread": "food", "meat": "food", "mount": "mount", "bone": "bone", "skull": "skull", "tooth": "tooth", "fang": "tooth", "claw": "claw", "tusk": "tooth", "feather": "feather", "scale": "leaf", "shell": "shield", "eye": "eye", "letter": "scroll", "scroll": "scroll", "note": "scroll",
	"book": "book", "crystal": "crystal", "shard": "crystal", "gem": "crystal", "pearl": "pearl", "ring": "trinket", "coin": "coin", "sword": "sword", "axe": "axe", "mace": "mace", "shield": "shield", "horn": "horn", "honey": "jar", "jar": "jar", "slime": "drop", "goo": "drop", "gel": "drop", "blood": "drop", "venom": "drop", "silk": "web", "web": "web", "wing": "bird", "herb": "leaf", "leaf": "leaf", "flower": "leaf",
	"moss": "leaf", "root": "tree", "bark": "tree", "seed": "acorn", "stone": "crystal", "ore": "crystal", "ice": "snow", "frost": "snow", "fire": "flame", "ember": "flame", "candle": "flame", "lantern": "lantern", "sail": "wave", "sand": "glass", "cloth": "chest", "rag": "chest", "hood": "head", "mask": "head", "medal": "medal", "badge": "medal", "crown": "crown", "drum": "drum", "compass": "compass", "map": "map", "key": "home", "charm": "clover", "ghost": "ghost", "heart": "heart", "star": "star", "sting": "claw"}

## Until Percy, AD's own is there another painted one stands in for it; his takes its place by lying there.
const STANDS := {"bladestorm": "red_harvest", "w_bladestorm": "red_harvest", "warcrime": "endless_rage", "static_overload": "m_chain_lightning"}

static func bare(id: String) -> String: return id.get_slice(":", 1) if ":" in id else id

## The painted picture, or null.
static func of(id: String) -> Texture2D:
	id = bare(id)
	if not _pics.has(id):
		var t: Texture2D = null
		var f := "res://ui/icons/%s.png" % id
		if id and ResourceLoader.exists(f): t = UiLook.smooth(f)
		elif id:
			missing[id] = true
			if STANDS.has(id): t = UiLook.smooth("res://ui/icons/%s.png" % STANDS[id])
		_pics[id] = t
	return _pics[id]

const ROUND := 0.15               ## its corners, as a share of its width: the places are round, the pictures square
static var _round: PackedVector2Array
static func draw(c: CanvasItem, id: String, r: Rect2, tint := Color.WHITE) -> void:
	var t := of(id)
	if _round.is_empty():
		for i in 4: for k in 5: _round.append(Vector2(0.5, 0.5) + Vector2(0.5 - ROUND, 0.5 - ROUND) * Vector2([1, -1, -1, 1][i], [1, 1, -1, -1][i]) + Vector2.from_angle((i + k / 4.0) * PI * 0.5) * ROUND)
	var p := Transform2D(0.0, r.size, 0.0, r.position) * _round
	if t: return c.draw_colored_polygon(p, tint, _round, t)
	var m := made(bare(id))
	var hue: Color = m[1]
	c.draw_colored_polygon(p, hue.darkened(0.70) * tint)
	c.draw_texture_rect(UiLook.pic("glow"), Rect2(r.position - r.size * 0.25, r.size * 1.25), false, Color(hue.darkened(0.15), 0.95) * tint)
	c.draw_texture_rect(_sign(m[0]), r.grow(-r.size.x * 0.10), false, hue.lightened(0.72) * tint)

## A sign alone, in one colour: for small buttons and marks.
static func draw_sign(c: CanvasItem, n: String, at: Vector2, w: float, tint := Color.WHITE) -> void: c.draw_texture_rect(_sign(n), Rect2(at - Vector2(w, w) * 0.5, Vector2(w, w)), false, tint)

static func _sign(n: String) -> Texture2D:
	if not _signs.has(n):
		var f := "res://ui/signs/%s.png" % n
		_signs[n] = UiLook.smooth(f if ResourceLoader.exists(f) else "res://ui/signs/star.png")
	return _signs[n]

## [sign, colour] for an id nobody has painted.
static func made(id: String) -> Array:
	if not _made.has(id): _made[id] = _think(id)
	return _made[id]

static func _think(id: String) -> Array:
	var hue := ""
	var a := Rules.ability(id) if FileAccess.file_exists("res://data/abilities.json") else {}
	if a: hue = (Rules.SCHOOLS[str(a.get("school", "physical"))] as Color).to_html(false)
	if HUES.has(id): hue = HUES[id]
	var words := id.split("_")
	var tier := int(words[-1]) if words[-1].is_valid_int() else -1
	if SIGNS.has(id): return [SIGNS[id], Color(hue if hue else _any(id))]
	if words[0] == "potion": return ["potion", Color("e0405a" if "health" in id else "3f7ff0" if "mana" in id else "8fc04a")]
	if words[0] in ["food", "drink"]: return [words[0], Color(HUES[words[0]])]
	if words[0] == "mount": return ["mount", Color("9fb8e8" if "moon" in id else "f08a3c" if "ember" in id else "9a6cf0")]
	if tier >= 0 and words.size() >= 2:
		var kind := words[-2]
		return [kind if ResourceLoader.exists("res://ui/signs/%s.png" % kind) else "star", Color(TIERS[clampi(tier, 0, 12)])]
	for w in words: if WORDS.has(w): return [WORDS[w], Color(hue if hue else _any(id))]
	return ["star" if a or hue else "bag", Color(hue if hue else _any(id))]

static func _any(id: String) -> String: return Color.from_ok_hsl(absf(hash(id) % 997) / 997.0, 0.55, 0.62).to_html(false)
