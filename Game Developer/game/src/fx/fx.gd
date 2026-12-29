class_name Fx
extends Node3D
## Every light, spark, bolt, ring, burst and ghost in the world. Owner: Stan. What there is: data/fx.json. A name that is not there yet draws a plain small burst in the school's colour and says so once.
##   var f := Fx.play("m_fireball_cast", {"unit": hero})                    stays with a unit until f.stop()
##   Fx.play("m_fireball_fly", {"from": a, "to": unit, "t": 0.4})           flies; the one who sent it says when it lands
##   Fx.play("m_fireball_hit", {"at": p, "crit": true})
##   Fx.mark("circle", {"at": p, "r": 5.0, "t": 1.8})                       a red shape on the ground that fills until t; follows {"unit": u}
##       circle  r          ring  r, r0 (its hole)          cone  r, yaw, wide (its whole angle, radians)          line  begins at `at`, `long` along yaw, `wide` broad
## In `o`: at, from, to (Vector3 or Unit), unit, r, t, yaw, school, level (1 to 60: greater ranks look greater), crit, scale, tint.
## Ids of the mobs (Curt): <mob>_<special> as it lands, _cast {unit} while it is told, _fly {from, to, t}, _lie {at, r, t} what stays on the ground, _beam {from, to}.
## For all of them: mob_spawn mob_die loot_glow {at, colour} elite_aura rare_aura boss_enter boss_act enrage mob_heal mob_shield

static var it: Fx

class Handle:
	var node: Node3D
	func stop() -> void:
		if is_instance_valid(node): node.queue_free()
	func move(to: Vector3) -> void:
		if is_instance_valid(node): node.global_position = to
	## Turns a mark, a cone of breath, a beam that sweeps: it looks along (sin yaw, cos yaw).
	func turn(yaw: float) -> void:
		if is_instance_valid(node): node.rotation.y = yaw
	## A beam from here to there, each frame anew.
	func reach(from: Vector3, _to: Vector3) -> void: move(from)

static func play(_id: String, _o := {}) -> Handle: return Handle.new()
static func mark(_shape: String, _o := {}) -> Handle: return Handle.new()
static func light(_at: Vector3, _colour: Color, _energy := 2.0, _r := 8.0, _t := 0.3) -> void: pass      ## a lamp for a moment
func start() -> void: it = self
func tick(_dt: float) -> void: pass
