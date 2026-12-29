class_name Quests
extends RefCounted
## Quests, data/quests.json: {"id": {"name", "zone", "level", "giver", "ender", "after": [ids], "say", "done", "tasks": [{"kind": "kill|gather|reach|talk|boss", "of", "n", "words", "at": [x, z]}], "xp", "coins", "pick": [item specs]}}. Owner: Dale.
static var log: Array[Dictionary] = []                       ## taken ones: {"id", "counts": [], "ready": bool, "tracked": bool}
static func state(_id: String) -> String: return ""          ## "", "open" (can be taken), "taken", "ready", "done"
static func take(_id: String) -> void: pass
static func finish(_id: String, _pick := -1) -> void: pass
static func drop(_id: String) -> void: pass
static func marks() -> Array: return []                      ## for the maps: [{"at", "r", "kind": "!"/"?"/"area", "id"}]
