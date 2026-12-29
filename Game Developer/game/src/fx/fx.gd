class_name Fx
extends Node3D
## Every light, spark, bolt, ring, burst and ghost in the world. Owner: Stan. What there is: data/fx.json. A name that is not there yet draws a plain small burst in the school's colour and says so once.
##   var f := Fx.play("m_fireball_cast", {"unit": hero})                    stays with a unit until f.stop()
##   Fx.play("m_fireball_fly", {"from": a, "to": unit, "t": 0.4})           flies; the one who sent it says when it lands
##   Fx.play("m_fireball_hit", {"at": p, "crit": true})
##   Fx.mark("circle", {"at": p, "r": 5.0, "t": 1.8})                       a red shape on the ground that fills until t: circle, ring ("r0"), cone ("yaw", "wide" in radians, "r"), line ("yaw", "long", "wide"); follows {"unit": u}
## In `o`: at, from, to (Vector3 or Unit), unit, r, t, yaw, school, level (1 to 60: greater ranks look greater), crit, scale, tint.

static var it: Fx

class Handle:
	var node: Node3D
	func stop() -> void:
		if is_instance_valid(node): node.queue_free()
	func move(to: Vector3) -> void:
		if is_instance_valid(node): node.global_position = to

static func play(_id: String, _o := {}) -> Handle: return Handle.new()
static func mark(_shape: String, _o := {}) -> Handle: return Handle.new()
static func light(_at: Vector3, _colour: Color, _energy := 2.0, _r := 8.0, _t := 0.3) -> void: pass      ## a lamp for a moment
func start() -> void: it = self
func tick(_dt: float) -> void: pass
