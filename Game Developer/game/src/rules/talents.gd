class_name Talents
extends RefCounted
## The six trees, data/talents.json: {"warlord": {"name", "cls", "icon", "colour", "text", "talents": [{"id", "name", "icon", "row", "col", "max", "needs": "", "text", "each": [...], "gives": "w_mortal_wound"}]}}. Owner: Norm.
static func trees(cls: String) -> Array: return Data.table("talents").values().filter(func(t: Variant) -> bool: return t is Dictionary and t.get("cls") == cls)
## What a talent is worth at the points in it, 0.0 when none: Talents.of("deep_cuts")
static func of(_id: String) -> float: return 0.0
