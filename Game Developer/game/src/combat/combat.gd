class_name Combat
extends RefCounted
## The fight: whom he has as target, his swing timer, his casts, the shared wait, every blow, every burn. Owner: Neil. What it costs and how hard it hits is asked of Rules and Sheet (Norm); how it looks is asked of Fx (Stan).
## What others may call is written here first, and stays.

static var hero: Unit                                        ## the hero as a Unit (its `node` is Hero.it)
static var target: Unit                                      ## whom he has chosen, or null

static func start(_main: Node3D) -> void: hero = Unit.new()
static func tick(_dt: float) -> void: pass

## The hero's side
static func aim_at(u: Unit) -> void:
	target = u
	Bus.it.target_changed.emit(u)
static func next_target() -> void: pass                      ## Tab
static func use(_id: String, _where: Variant = null) -> bool: return false      ## an ability, "item:<trinket id>", "potion:<id>". Refuses with Bus.refused
## How a thing on the bar stands: {"left", "of" (seconds of its wait), "can": bool, "why": "", "near": bool (in reach), "charges": 0, "glow": bool (it is his moment)}
static func ready(_id: String) -> Dictionary: return {"left": 0.0, "of": 0.0, "can": true, "why": "", "near": true, "charges": 0, "glow": false}
static func swing() -> Dictionary: return {"t": 0.0, "of": 0.0, "on": false}      ## his swing timer
static func charges() -> int: return 0                       ## Static Charges (magician)

## Everybody's
static func near(_at: Vector3, _r: float, _foes := true) -> Array[Unit]: return []
static func harm(_src: Unit, _dst: Unit, _amount: float, _how := {}) -> float: return 0.0      ## armour, shields and talents are reckoned here; gives what went through. how: as in Bus.hit
static func heal(_src: Unit, _dst: Unit, _amount: float, _how := {}) -> void: pass
static func lay(_dst: Unit, _aura: Dictionary) -> void: pass  ## an aura: {"id", "of", "stacks", "most", "bad", "school", "tick": every so many seconds, "dot": harm each, "slow": 0.4, "root": true, "stun": true, "src": Unit, ...}
static func lift(_dst: Unit, _id: String) -> void: pass
static func break_cast(_dst: Unit, _silence := 0.0) -> bool: return false
