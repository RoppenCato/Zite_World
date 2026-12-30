extends SceneTree
## The game itself writes out what a skill does in numbers, for the planner's page (tools/planner): every rank of every skill as a hero of the rank's level reads it, in plain gear of that level, without talents.
## It asks Rules and Talents, so there is no second sum anywhere. Started by tools/planner/server.mjs when the game's data is newer than the last list; one line of JSON after "NUMBERS:".  Owner: Hugo.
##   godot --headless --path game --script <this file> -- quiet=1

const TREE_LEVEL := 60      ## a talent that says harm says it at this level

func _init() -> void:
	var out := {"skills": {}, "talents": {}, "talent_level": TREE_LEVEL}
	for cls: String in ["warrior", "magician"]:
		Sheet.make("Planner", cls, {})
		for id: String in Rules.abilities(cls):
			var rows := []
			for i in Rules.ability(id).ranks.size(): rows.append(_rank(id, i + 1))
			out.skills[id] = rows
		Sheet.set_level(TREE_LEVEL)
		Sheet.outfit(TREE_LEVEL)
		for tree: Dictionary in Talents.trees(cls):
			for t: Dictionary in tree.talents:
				if not "{dmg}" in str(t.text): continue
				var was: String = t.text
				t.text = "{dmg}"
				out.talents[t.id] = range(int(t.max)).map(func(p: int) -> String: return Talents.words(t.id, p + 1))
				t.text = was
	print("NUMBERS:", JSON.stringify(out))
	quit()

## What stands in each {hole} of its text at that rank, and its cost and times.
func _rank(id: String, rank: int) -> Dictionary:
	var row := Rules.ability(id)
	var level := int(row.ranks[rank - 1].level)
	Sheet.set_level(level)
	Sheet.outfit(level)
	var n := Rules.numbers(id, rank)
	var holes := {}
	var was: String = row.text
	var find := RegEx.create_from_string("\\{(\\w+)\\}")
	for m in find.search_all(was): holes[m.get_string(1)] = ""
	if float(n.get("max", 0.0)) > 0.0: holes["dmg"] = ""
	for k: String in holes:
		row.text = "{%s}" % k
		holes[k] = Rules.words(id, rank)
	row.text = was
	return {"level": level, "holes": holes, "cost": n.cost, "gain": n.gain, "cast": n.cast, "wait": n.cd, "range": n.range, "power": n.power}
