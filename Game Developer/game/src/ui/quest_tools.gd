class_name UiQuestTools
extends RefCounted
## What the boards ask about a quest: Quests.card(id) as Dale gives it, or the same made from data/quests.json until he does. Owner: Glenn.

static var _seen := {}          ## id -> what its tasks counted, to tell which one moved

static func row(id: String) -> Dictionary:
	var r: Variant = Ui.maybe(Quests, "row", [id])
	if r is Dictionary: return r
	var t := Data.table("quests")
	return t.get("quests", t).get(id, {})

## {"id", "name", "level", "zone", "say", "tasks": [{"words", "have", "n", "done"}], "xp", "coins", "pick": [items], "gift": [[item, n]], "state"}
static func card(id: String) -> Dictionary:
	var c: Variant = Ui.maybe(Quests, "card", [id])
	if c is Dictionary: return c
	var r := row(id)
	if r.is_empty(): return {}
	var s := Quests.state(id)
	var q := entry(id)
	var tasks := []
	for i: int in (r.get("tasks", []) as Array).size():
		var t: Dictionary = r.tasks[i]
		var have := int(q.counts[i]) if q and i < q.counts.size() else 0
		tasks.append({"words": t.get("words", ""), "have": have, "n": int(t.get("n", 1)), "done": have >= int(t.get("n", 1))})
	return {"id": id, "name": r.get("name", id), "level": int(r.get("level", 1)), "zone": r.get("zone", ""), "say": r.get("done" if s in ["ready", "done"] else "say", ""), "tasks": tasks, "xp": int(r.get("xp", 0)), "coins": int(r.get("coins", 0)),
		"pick": (r.get("pick", []) as Array).map(func(i: Variant) -> Dictionary: return i if i is Dictionary and i.has("name") else Items.make(str(i))), "gift": [], "state": s}

static func entry(id: String) -> Dictionary:
	for q in Quests.log: if q.id == id: return q
	return {}

static func track(id: String, on: bool) -> void:
	if Ui.can(Quests, "track"): Ui.maybe(Quests, "track", [id, on])
	elif entry(id): entry(id).tracked = on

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
