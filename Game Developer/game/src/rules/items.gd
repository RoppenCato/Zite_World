class_name Items
extends RefCounted
## Things: made by tier, slot, rarity and element out of data/items.json, data/trinkets.json, data/goods.json. Owner: Norm.
## An item is plain data: {"id": "sword_04", "kind": "sword", "slot": "weapon", "tier": 4, "level": 20, "rarity": "epic", "element": "flaming" or "", "name": "Flaming Runesplitter", "icon": "sword_04", "model": "sword_04",
##   "cls": "warrior", "stats": {"strength": 12, ...}, "dmg": [31, 47], "speed": 2.6, "worth": 120, "seed": 1234, "text": "", "bound": false}
## What others may call is written here first, and stays.

const RARITY := ["common", "uncommon", "rare", "epic", "legendary"]
const COLOURS := {"common": Color("e8e6df"), "uncommon": Color("5fd35f"), "rare": Color("4aa3ff"), "epic": Color("b45cff"), "legendary": Color("ff9a2e")}

static func make(_id: String, _rarity := "common", _dice: RandomNumberGenerator = null, _element := "") -> Dictionary: return {"id": _id, "name": _id, "rarity": _rarity}      ## "sword_04", "warrior_chest_04", "magician_head_12", "trk_...", "potion_health_3", "food_2", junk, quest things
static func card(_item: Dictionary) -> Dictionary: return {}      ## what the card shows: {"title", "colour", "lines": [{"l", "r", "colour"}], "text", "compare": [{"stat", "by"}]}
static func colour(item: Dictionary) -> Color: return COLOURS.get(item.get("rarity", "common"), Color.WHITE)
