class_name Mobs
extends RefCounted
## Everybody who lives out there: who stands where (data/zones.json), who wakes, who comes back, and the bosses in their lairs. Owner: Curt.
## What others may call is written here first, and stays.

static var list: Array[Unit] = []                            ## all that stand near the hero, dead ones until they are gone

static func start(_main: Node3D) -> void: pass
static func tick(_dt: float) -> void: pass
static func spawn(_id: String, _at: Vector3, _level := 0) -> Unit: return null      ## one more, for a boss's help or a test
static func clear() -> void: list.clear()
static func boss(_id: String) -> Unit: return null           ## the boss if it stands
