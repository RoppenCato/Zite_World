class_name Sheet
extends RefCounted
## Who the hero is: name, class, look, level, talents, what he knows, wears and carries. This is what is saved. Owner: Norm. Whatever changes here is told through Bus.
## What others may call is written here first, and stays.

const SLOTS := ["head", "shoulders", "chest", "hands", "legs", "feet", "weapon", "offhand", "trinket1", "trinket2"]
const BAG := 48

static var made := false                     ## there is a hero
static var name := "Wanderer"
static var cls := "warrior"                  ## "warrior" or "magician"
static var look := {}                        ## {"sex": "m"/"f", "hair": 0, "hair_colour": 0, "beard": 0, "skin": 0, "face": 0, "eyes": 0}
static var level := 1
static var xp := 0
static var coins := 0
static var gear := {}                        ## slot -> item
static var bag: Array = []                   ## BAG places: {} or {"item": item, "n": 1}
static var known := {}                       ## ability id -> rank
static var points := {}                      ## talent id -> points
static var bar: Array = []                   ## 24 places: "" or an ability id, "item:<id>", "potion:<id>", "mount:<id>"

static func make(_name: String, _cls: String, _look: Dictionary) -> void: pass       ## a new hero of level 1 with his first things
static func stats() -> Dictionary: return {"hp": 100.0, "mana": 0.0, "strength": 0, "intellect": 0, "stamina": 0, "crit": 5.0, "haste": 0.0, "armour": 0, "dps": [1.0, 2.0, 2.6], "run": 1.0}
static func gain_xp(_n: int, _why := "") -> void: pass
static func gain_coins(_n: int) -> void: pass                                        ## under nought: he pays
static func give(_item: Dictionary, _n := 1) -> bool: return false                   ## into the bag; false: it is full
static func take(_id: String, _n := 1) -> bool: return false
static func count(_id: String) -> int: return 0
static func wear(_place: int, _slot := "") -> String: return ""                      ## from a place in the bag; gives why not, or ""
static func unwear(_slot: String) -> String: return ""
static func can_learn(_trainer_level: int) -> Array: return []                       ## [{"id", "rank", "level", "cost", "ok": bool, "why"}]
static func learn(_id: String, _rank: int) -> String: return ""
static func put_talent(_id: String) -> String: return ""
static func take_talent(_id: String) -> String: return ""
static func reset_talents() -> void: pass
static func points_free() -> int: return 0
static func talent(_id: String) -> int: return int(points.get(_id, 0))
static func wears(_id: String) -> bool: return gear.values().any(func(i: Dictionary) -> bool: return i.get("id", "") == _id)
