class_name Folk
extends RefCounted
## The people of the hubs: givers of quests, trainers, sellers, innkeepers, the stable, waystones, mounts, falling and rising. Owner: Dale. Who they are: data/npcs.json.
## What others may call is written here first, and stays.

static var list: Array[Dictionary] = []                      ## those near: {"id", "name", "words", "at", "yaw", "node", "mark" ("!" "?" "")}
static func start(_main: Node3D) -> void: pass
static func tick(_dt: float) -> void: pass
static func near() -> Dictionary: return {}                  ## whom E would speak to, or {}: also a waystone, a thing to gather, a chest
static func speak(_id: String) -> void: pass
static func waystones() -> Array: return []                  ## [{"id", "name", "at", "known": bool}]
static func travel(_id: String) -> void: pass
static func home() -> void: pass                             ## the Homeward Charm
static func mount(_id := "") -> void: pass                   ## on, or off
static func riding() -> String: return ""
