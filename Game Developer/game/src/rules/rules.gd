class_name Rules
extends RefCounted
## The rules as pure sums: no figure, no screen, no time but what is given. Owner: Norm. Numbers in data/classes.json, abilities.json, curves.json; words of a skill are filled from the same numbers it strikes with.
## What others may call is written here first, and stays.

const MAX_LEVEL := 60
const SCHOOLS := {"physical": Color("e9d8b8"), "fire": Color("ff8a3c"), "frost": Color("7fd8ff"), "thunder": Color("b9a2ff"), "nature": Color("86e07a"), "shadow": Color("a56bff"), "holy": Color("ffe58a")}

static func ability(id: String) -> Dictionary: return Data.table("abilities").get(id, {})
## The numbers of an ability at a rank for the hero as he is now, talents and trinkets reckoned in:
## {"cost", "power" ("rage"/"mana"), "cast", "cd", "range", "min", "max", "school", "crit", "crit_mult", "dot": {"each", "every", "for"}, "aoe": {"r", "most"}, "slow", "for", ...}
static func numbers(_id: String, _rank := 0) -> Dictionary: return {}
static func words(_id: String, _rank := 0) -> String: return ""                     ## its text with the numbers in it
static func xp_to(_level: int) -> int: return 100                                    ## from this level to the next
static func xp_for(_mob_level: int, _hero_level: int, _rank := "") -> int: return 10
static func mob(_id: String, _level: int, _rank := "") -> Dictionary: return {"hp": 50.0, "dmg": 5.0, "armour": 0.0, "swing": 2.0, "xp": 10}      ## what a mob of that level has
static func wait_shared() -> float: return 1.3
