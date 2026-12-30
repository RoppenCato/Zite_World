class_name Shade
## Two hands for materials: file(path) a material of its own on a shader (the shader itself is loaded once), put(name, value) one of the world's shared shader values (w_..., declared in project.godot).
static var low: bool:                      ## the picture for weak cards (World.level())
	get: return World.level() == 0

static func file(path: String, _defines := []) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(path)
	return m

static func put(name: String, v: Variant) -> void: RenderingServer.global_shader_parameter_set(name, v)

static func lin(c: Variant) -> Vector3:
	if c is Vector3: return c
	if c is Array: return Vector3(c[0], c[1], c[2])
	var q := Color(str(c)).srgb_to_linear()
	return Vector3(q.r, q.g, q.b)
