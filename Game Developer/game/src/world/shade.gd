class_name Shade
## Every material of the world is made here, so that one hand switches the picture: Shade.low puts `#define LOW` into each shader (weak cards, phones, the web; WORLD.md says what is lost).
## make("thing", modes, ["LEAF", "SWAY .055"]) puts a material together from shaders/thing.gdshaderinc with those switches; file("res://shaders/ground.gdshader") takes a shader that stands whole.

static var low := false
static var pal := PackedVector3Array()          ## the colours of the land that stands (uPal in shaders/land.gdshaderinc)
static var leaf := Vector4.ZERO                 ## a colour laid over all leaves, and how much of it
static var _shaders := {}
static var _tex := {}

const ORDER := [["grass", 0, 4], ["earth", 4, 3], ["gravel", 7, 2], ["sand", 9, 3], ["stone", 12, 3], ["heath", 15, 3], ["laid", 18, 2], ["litter", 20, 2], ["snow", 22, 2], ["flowers", 24, 4]]

static func make(name: String, modes := "", defines := []) -> ShaderMaterial:
	var code := "shader_type spatial;\nrender_mode ambient_light_disabled, specular_disabled%s;\n" % (", " + modes if modes else "")
	for d: String in defines: code += "#define " + d + "\n"
	return _of(code + "#include \"res://shaders/%s.gdshaderinc\"\n" % name)

static func file(path: String, defines := []) -> ShaderMaterial:
	var code: String = (load(path) as Shader).code
	var i := code.find("shader_type")
	i = code.find(";", i) + 1
	var d := ""
	for q: String in defines: d += "\n#define " + q
	return _of(code.substr(0, i) + d + code.substr(i))

static func _of(code: String) -> ShaderMaterial:
	if not _shaders.has([low, code]):
		var s := Shader.new()
		s.code = _lower(code) if low else code
		_shaders[[low, code]] = s
	var m := ShaderMaterial.new()
	m.shader = _shaders[[low, code]]
	if pal.size(): m.set_shader_parameter("uPal", pal)
	if leaf.w > 0.0: m.set_shader_parameter("uLeafC", leaf)
	return m

## The low picture. The Compatibility renderer reckons in the screen's own colours and draws the land once more for every lamp; so there each shader is rewritten: it lights itself in one go in fragment() (lowLit in
## shaders/common.gdshaderinc: the sun, the sky, three lamps, the air) and turns the finished colour into the screen's (outc). It works for every shader that comes through here and keeps the names vW and NORMAL.
static func _lower(code: String) -> String:
	code = _flat(code).replace("PREMUL_ALPHA_FACTOR=1.;", "")
	var i := code.find(";", code.find("shader_type")) + 1
	code = code.substr(0, i) + "\n#define LOW" + code.substr(i)
	i = code.find("\nrender_mode") + 1
	var modes := code.substr(i, code.find(";", i) - i) if i > 0 else ""
	var lit := not "unshaded" in modes
	var premul := "blend_premul_alpha" in modes
	if i <= 0:
		i = code.find("#define LOW") + 11
		code = code.insert(i, "\nrender_mode unshaded;\n")
	else:
		var to := modes.replace("blend_premul_alpha", "blend_mix")
		code = code.substr(0, i) + (to + ", unshaded" if lit else to) + code.substr(i + modes.length())
	if not "vec3 outc(" in code: code = code.insert(code.find(";", code.find("\nrender_mode")) + 1, "\nvec3 outc(vec3 c){ c=max(c,vec3(0.)); return mix(1.055*pow(c,vec3(1./2.4))-.055,c*12.92,step(c,vec3(.0031308))); }\n")
	var end := " ALBEDO=outc(%s); " % ("mix(ALBEDO,FOG.rgb,FOG.a)" if "FOG=" in code else "ALBEDO")
	if lit: end = " ALBEDO=outc(lowLit(ALBEDO,EMISSION,normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz),vW,%s)); EMISSION=vec3(0.); " % ("FOG" if "FOG=" in code else "vec4(0.)")
	if premul: end = " { float a=clamp(max(ALPHA,max(ALBEDO.r,max(ALBEDO.g,ALBEDO.b))*.7),.001,1.); ALBEDO/=a; ALPHA=a; }" + end
	if "FOG=" in code: end += "FOG=vec4(0.); "
	code = _each(code, "void fragment()", func(body: String) -> String: return body.substr(0, body.length() - 1) + end + "}")
	return _each(code, "void light()", func(_body: String) -> String: return "")

## Every include laid out in its place.
static func _flat(code: String) -> String:
	var o := PackedStringArray()
	for l in code.split("\n"):
		if l.strip_edges().begins_with("#include"): o.append(_flat((load(l.get_slice("\"", 1)) as ShaderInclude).code))
		else: o.append(l)
	return "\n".join(o)

## A function of the shader, from its head to its last brace, made anew by `how`.
static func _each(code: String, head: String, how: Callable) -> String:
	var i := code.find(head)
	while i >= 0:
		var j := code.find("{", i)
		var deep := 0
		while j < code.length():
			var c := code[j]
			if c == "{": deep += 1
			elif c == "}":
				deep -= 1
				if deep == 0: break
			j += 1
		var to: String = how.call(code.substr(i, j + 1 - i))
		code = code.substr(0, i) + to + code.substr(j + 1)
		i = code.find(head, i + maxi(1, to.length()))
	return code

## A colour as the light reckons with it.
static func lin(c: Variant) -> Vector3:
	if c is Vector3: return c
	if c is Array: return Vector3(c[0], c[1], c[2])
	var q := Color(str(c)).srgb_to_linear()
	return Vector3(q.r, q.g, q.b)

## The colours of a kind of world, from its row.
static func palette(row: Dictionary) -> void:
	pal = PackedVector3Array()
	pal.resize(32)
	var c: Dictionary = row.colours
	for o: Array in ORDER:
		for i: int in o[2]: pal[o[1] + i] = lin(c[o[0]][mini(i, c[o[0]].size() - 1)])
	var g: Dictionary = row.get("grass", {})
	pal[28] = Vector3(g.get("flowers", 0.4), g.get("high", 1.0), 0.0)
	var s: Dictionary = row.get("stone", {})
	pal[31] = Vector3(s.get("own", 0.0), 1.0 if row.get("beach", true) else 0.0, s.get("sandy", 0.6))
	pal[30] = Vector3(s.get("moss", 1.0), 0.0, 0.0)

# ---- pictures

## The painted sheets, one under the other in one picture: a layer each.
static func sheets() -> Texture2DArray:
	if not _tex.has("sheets"):
		var im: Image = (load("res://world/tex/sheets.webp") as Texture2D).get_image()
		if im.is_compressed(): im.decompress()
		im.convert(Image.FORMAT_RGBA8)
		im.clear_mipmaps()
		var n := im.get_width()
		var L: Array[Image] = []
		for i in im.get_height() / n:
			var q := im.get_region(Rect2i(0, i * n, n, n))
			if low: q.resize(n / 2, n / 2, Image.INTERPOLATE_LANCZOS)
			q.generate_mipmaps()
			L.append(q)
		var t := Texture2DArray.new()
		t.create_from_images(L)
		_tex.sheets = t
	return _tex.sheets

static func noise() -> Texture2D: return load("res://world/tex/noise.png")

## The shaders' shared values that project.godot should declare; what is missing there is added, so that a game never stands black for one forgotten line.
static func globals() -> void:
	var f := FileAccess.open("res://world/shader_globals.txt", FileAccess.READ)
	if f == null: return
	var types := {"float": RenderingServer.GLOBAL_VAR_TYPE_FLOAT, "vec2": RenderingServer.GLOBAL_VAR_TYPE_VEC2, "vec3": RenderingServer.GLOBAL_VAR_TYPE_VEC3, "vec4": RenderingServer.GLOBAL_VAR_TYPE_VEC4,
		"sampler2D": RenderingServer.GLOBAL_VAR_TYPE_SAMPLER2D, "sampler2DArray": RenderingServer.GLOBAL_VAR_TYPE_SAMPLER2DARRAY}
	var none := {"float": 0.0, "vec2": Vector2.ZERO, "vec3": Vector3.ZERO, "vec4": Vector4.ZERO}
	var name := ""
	for l in f.get_as_text().split("\n"):
		if l.ends_with("={"): name = l.trim_suffix("={")
		elif l.begins_with("\"type\"") and name and not ProjectSettings.has_setting("shader_globals/" + name):
			var t := l.get_slice("\"", 3)
			RenderingServer.global_shader_parameter_add(name, types[t], none.get(t))

static func put(name: String, v: Variant) -> void: RenderingServer.global_shader_parameter_set(name, v)
