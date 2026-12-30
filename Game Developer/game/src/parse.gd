extends SceneTree
## Reads every script once and says which does not parse (tools/check.sh).

var n := 0

func _init() -> void:
	_in("res://src/")
	_in("res://tests/")
	print("PARSE: %d scripts read" % n)      # tools/check.sh waits for this line: without it the reading was cut off
	quit()

func _in(d: String) -> void:
	for q in DirAccess.get_directories_at(d): _in(d + q + "/")
	for f in DirAccess.get_files_at(d):
		if not f.ends_with(".gd") or f == "parse.gd": continue
		n += 1
		var s: Variant = load(d + f)
		if s == null or not (s as GDScript).can_instantiate() and not (s as GDScript).is_abstract(): print("does not parse: ", d + f)
