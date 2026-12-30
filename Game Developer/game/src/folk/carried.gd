class_name Carried
## What a passer-by has with him: a yoke with two baskets over his shoulders, a broom in his fist. Owner: Dale. Plain turned shapes and Percy's basket, hung on a bone.

static func give(figure: Node3D, what: String) -> Node3D:
	var sk := figure.find_child("Skeleton3D", true, false) as Skeleton3D
	if sk == null: return null
	var yoke := what == "yoke"
	var bone := sk.find_bone("Spine2" if yoke else "RightHand")
	if bone < 0: return null
	var a := BoneAttachment3D.new()
	sk.add_child(a)
	a.bone_name = sk.get_bone_name(bone)
	var whole := sk.get_bone_global_rest(bone)
	var n := Node3D.new()
	a.add_child(n)
	if yoke:
		var hand := sk.get_bone_global_rest(sk.find_bone("LeftArm")).origin
		n.transform = whole.affine_inverse() * Transform3D(Basis(), Vector3(0, hand.y + 0.09, hand.z - 0.05))
		var beam := Glow.turned([[0.0, -0.80, "8a5a34"], [0.034, -0.80, "8a5a34"], [0.045, 0.0, "a06a3c"], [0.034, 0.80, "8a5a34"], [0.0, 0.80, "8a5a34"]], 7)
		n.add_child(beam)
		beam.rotation.z = PI / 2
		for s: float in [-1.0, 1.0]:
			var rope := Glow.turned([[0.012, -0.46, "e8d8b0"], [0.012, 0.0, "e8d8b0"]], 5)
			n.add_child(rope)
			rope.position = Vector3(s * 0.72, 0, 0)
			var b := Models.make("props/basket_a", "thing")
			n.add_child(b)
			b.scale = Vector3.ONE * 0.62
			b.position = Vector3(s * 0.72, -0.76, 0)
	else:
		var at := Vector3(-0.820, 1.384, -0.003)
		var y := Vector3(-0.940, 0, -0.340).normalized()
		var x := Vector3(-0.340, 0, 0.940).normalized()
		n.transform = whole.affine_inverse() * Transform3D(Basis(x, y, x.cross(y)), at)      # as he goes: over his shoulder
		n.set_meta("goes", n.transform)
		n.set_meta("sweeps", _between(sk, n.transform.origin))
		n.add_child(Glow.turned([[0.0, -1.30, "e8c060"], [0.15, -1.28, "d8a840"], [0.10, -0.98, "e8c060"], [0.035, -0.90, "c04a3a"], [0.035, -0.84, "c04a3a"], [0.016, -0.82, "a06a3c"], [0.016, 0.45, "a06a3c"], [0.0, 0.46, "a06a3c"]], 8))
	return n

## As he sweeps: the stick through both his fists, the brush below. palm: in the right hand's own space.
static func _between(sk: Skeleton3D, palm: Vector3) -> Transform3D:
	var a: Animation = Lent._all.get("sweep")
	if a == null: return Transform3D(Basis(), palm)
	var up := Vector3.ZERO
	var other := palm * Vector3(-1, 1, 1)      # the left hand is the right one in a mirror
	for i in 12:
		var r := Lent.pose(sk, a, a.length * i / 12.0, "RightHand")
		var l := Lent.pose(sk, a, a.length * i / 12.0, "LeftHand")
		up += r.basis.inverse() * (l * other - r * palm).normalized()
	up = up.normalized()
	var x := up.cross(Vector3.RIGHT if absf(up.x) < 0.8 else Vector3.UP).normalized()
	return Transform3D(Basis(x, up, x.cross(up)), palm)

static func holds(n: Node3D, clip: String) -> void:
	if n.has_meta("sweeps"): n.transform = n.get_meta("sweeps" if clip == "sweep" else "goes")
