class_name UiQuestTools
extends RefCounted
## What the boards ask about a quest: all of it is Dale's (src/folk/quests.gd); here is only what the glass remembers. Owner: Glenn.

static var _seen := {}          ## id -> what its tasks counted, to tell which one moved

static func row(id: String) -> Dictionary: return Quests.row(id)
## {"id", "name", "level", "zone", "say", "tasks": [{"words", "have", "n", "done"}], "xp", "coins", "pick": [items], "gift": [[item, n]], "state"}
static func card(id: String) -> Dictionary: return Quests.card(id)
static func entry(id: String) -> Dictionary: return Quests.entry(id)
static func track(id: String, on: bool) -> void: Quests.track(id, on)

## Where one that is ready leads: what is still to do when it is only a talk, else to whom.
static func leads(id: String) -> String:
	var c := card(id)
	for t: Dictionary in c.get("tasks", []): if not t.done: return t.words
	var who: Dictionary = Data.table("npcs").get(str(c.get("ender", "")), {})
	return "Done: go back to %s" % who.name if who.get("name", "") else "Done: go back"

## "Green Slimes felled 4/8" of the task that has just moved.
static func last_step(id: String) -> String:
	var o := ""
	var now := []
	var was: Array = _seen.get(id, [])
	for t: Dictionary in card(id).get("tasks", []):
		if int(t.have) != (int(was[now.size()]) if now.size() < was.size() else 0) and int(t.have) > 0: o = "%s  %d/%d" % [t.words, t.have, t.n]
		now.append(int(t.have))
	_seen[id] = now
	return o
