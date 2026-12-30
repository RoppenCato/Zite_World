class_name UiSaveTools
extends RefCounted
## Who lies in the saves: a hero for each of the five places, which writes itself. Owner: Glenn. The words of a save are "name|class|level|where" (Ui._about).

## The newest first: [{"slot", "name", "cls", "cls_name", "level", "zone", "when", "played", "newer"}]
static func heroes() -> Array:
	var o := []
	for q: Dictionary in Save.list():
		var w: PackedStringArray = str(q.words).split("|")
		var e := {"slot": q.slot, "when": q.when, "played": q.played, "newer": q.newer, "name": w[0] if w[0] else "A hero", "cls": "warrior", "level": 1, "zone": ""}
		if w.size() >= 4: e.merge({"cls": w[1], "level": int(w[2]), "zone": w[3]}, true)
		e.cls_name = class_of(e.cls).get("name", e.cls.capitalize())
		if not e.newer: o.append(e)
	return o

static func class_of(id: String) -> Dictionary:
	return Data.table("classes").get(id, CLASSES[id]) if FileAccess.file_exists("res://data/classes.json") else CLASSES.get(id, {})

const CLASSES := {
	"warrior": {"name": "Warrior", "icon": "cls_warrior", "colour": "e08a4a", "text": "Runs in and does not come out again until it is quiet. Rage that grows with every blow given and taken."},
	"magician": {"name": "Magician", "icon": "cls_magician", "colour": "6aa8ff", "text": "Fire that burns on, frost that holds them, thunder that leaps. Stands far off."}}

## The first free place, 0 when all five are taken.
static func room() -> int:
	var L := Save.list().map(func(q: Dictionary) -> int: return q.slot)
	for i in range(1, Save.PLACES + 1): if not i in L: return i
	return 0

static func long(s: int) -> String: return "%d h %d min" % [s / 3600, s / 60 % 60] if s >= 3600 else "%d min" % maxi(1, s / 60)
