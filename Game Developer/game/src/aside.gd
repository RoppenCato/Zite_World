extends Node
## A test's window (`quiet=1`) goes beyond the edge of the screen and gets its size there (`size=1600x900`), so that it never stands in anybody's way. Minimized it would not be drawn, and the pictures empty.
const AWAY := Vector2i(-12000, -12000)

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	if not "quiet=1" in args or DisplayServer.get_name() == "headless": return
	if OS.get_environment("SEE") == "": DisplayServer.window_set_position(AWAY)
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)
	for a in args:
		if a.begins_with("size="):
			var s := a.substr(5).split("x")
			DisplayServer.window_set_size(Vector2i(int(s[0]), int(s[1])))
