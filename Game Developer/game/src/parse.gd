extends SceneTree
## Reads every script and every shader once and says which does not parse (tools/check.sh).

var n := 0
var shaders := 0

func _init() -> void:
	_in("res://src/")
	_in("res://tests/")
	for d: String in ["res://shaders/", "res://ui/beasts/", "res://world/places/"]: _in(d)
	print("PARSE: %d scripts, %d shaders read" % [n, shaders])      # tools/check.sh waits for this line: without it the reading was cut off
	quit()

func _in(d: String) -> void:
	for q in DirAccess.get_directories_at(d): _in(d + q + "/")
	for f in DirAccess.get_files_at(d):
		if f.ends_with(".gdshader"):      # asked for what one can set in it, Godot reads it even without a card, and says SHADER ERROR (found by Stan)
			shaders += 1
			var h: Variant = load(d + f)
			if h is Shader: (h as Shader).get_shader_uniform_list()
			else: print("does not parse: ", d + f)
		if not f.ends_with(".gd") or f == "parse.gd": continue
		n += 1
		var s: Variant = load(d + f)
		if s == null or not (s as GDScript).can_instantiate() and not (s as GDScript).is_abstract(): print("does not parse: ", d + f)
