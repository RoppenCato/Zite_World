class_name Main
extends Node3D
## The one scene. It sets every part up and calls each in turn, once a frame (`step`); no other part has a `_process` of its own, so the order below is the whole order of the game.
##
## Words after `--` on the command line come into `args`: `godot --path game -- world=desert clock=20` gives {"world": "desert", "clock": "20"}.
##   bot=<name>     runs game/tests/<name>.gd, which sets `by_hand` and calls `step(dt)` itself
##   file=<path>    begins from another idea than data/game.json (src/idea.gd)
##   at=x,z  yaw=a  where he begins;  full  fills the screen;  quiet=1  a test: no window in sight, no sound, no saves of the player's touched

static var it: Main
static var args := {}
static var by_hand := false        ## a test drives: `_process` does nothing, the test sets `hands` and calls `step`

var hands := Hands.new()
var hero: Hero
var view: View
var goal: Goal
var aim := Aim.new()
var clock := 0.0                   ## seconds the game has stood, real ones
var rpg: Node                      ## the role-playing kit, if data/game.json asks for it ("kit": "rpg") and src/rpg/kit.gd is there

func _ready() -> void:
	it = self
	by_hand = false
	args = words()
	var idea := Idea.read(args.get("file", ""))
	Save.load_settings()
	World.build(self, args.merged({"world": Idea.world(idea, args), "look": idea.get("look", {})}, true))
	add_child(_add(Bits.new()))
	add_child(_add(Edge.new()))
	hero = Hero.new()
	add_child(hero)
	var at := World.spot("start")
	if args.has("at"):
		var q: PackedStringArray = args.at.split(",")
		at = Vector3(float(q[0]), 0.0, float(q[1]))
	hero.start(at, float(args.get("yaw", 0.0)))
	view = View.new(self)
	Fight.start(self)
	Foes.start(self)
	Idea.lay(idea, hero)
	Ui.build(self)
	add_child(aim)
	_window()
	goal = Goal.new(idea)
	var kit := Idea.kit(idea)
	if kit:
		rpg = kit.new()
		add_child(rpg)
	Idea.people(idea)
	World.on_built.append(_landed)
	Save.keep("hero", func() -> Dictionary: return {"at": hero.at, "yaw": hero.yaw, "hp": hero.hp}, _stand)
	if args.has("bot"):
		var test: GDScript = load("res://tests/%s.gd" % args.bot)
		if test and test.can_instantiate(): add_child(test.new())
		else:      # one that cannot be read would leave the game standing until its time was up
			print("!! tests/%s.gd cannot be read\nBOT: 1 faults, never begun" % args.bot)
			get_tree().quit(1)
	elif (args.has("shot") or args.has("looks") or args.has("play")) and ResourceLoader.exists("res://src/shot.gd"): add_child(load("res://src/shot.gd").new())

## Another land has been built (World.go): nothing of the old one goes with him, and he stands where it begins. Whoever sent him there may set him elsewhere after it: hero.place(...).
func _landed() -> void:
	Fight.let_go()
	Foes.clear()
	Bits.it.clear()
	Idea.landed()
	hero.one = {}
	hero.place(World.spot("start"), World.turn("start"))
	view.yaw = hero.yaw

## From a save, or from the beginning again.
func _stand(d: Dictionary) -> void:
	Fight.let_go()
	Foes.clear()
	Idea.landed()
	hero.rise(d.at)
	hero.yaw = d.yaw
	hero.hp = d.hp if d.hp > 0.0 else hero.hp_max
	view.yaw = hero.yaw

## A game that is played takes the keyboard and fills the screen, as the settings say: an exported one, and one begun with `full` (Play.bat). Run from the Godot program without that word it
## stays in a window. A test (quiet=1) does neither: project.godot opens every window without focus, and src/aside.gd puts it out of sight.
func _window() -> void:
	if args.has("quiet") or DisplayServer.get_name() == "headless" or OS.has_feature("web") or OS.has_feature("mobile"): return
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, false)
	if Save.settings.get("full", true) and (args.has("full") or not OS.has_feature("editor")): DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
	get_window().grab_focus()

func _add(n: Node) -> Node:
	n.call("start")
	return n

static func words() -> Dictionary:
	var o := {}
	for a in OS.get_cmdline_user_args():
		var i := a.find("=")
		o[a.substr(0, i) if i > 0 else a] = a.substr(i + 1) if i > 0 else "1"
	return o

func now() -> float: return clock

func _process(dt: float) -> void:
	if by_hand: return
	_mouse()
	hands.read(dt)
	step(minf(dt, 0.1))

## One frame. real: seconds that went by. The world's own time (dt) may go slower: a blow that lands holds its breath (Fight.flow). The eye and the boards go by the real one.
func step(real: float) -> void:
	clock += real
	var stands := Ui.pauses()
	var dt := 0.0 if stands else Fight.flow(real)
	if not stands:
		view.look(hands.turn)
		Fight.tick(dt, real)
		hero.tick(dt)
		Foes.tick(dt, hero)
		Fight.after(dt, real)
		Bits.it.tick(dt)
		Idea.tick(dt)
		goal.tick(dt)
		if rpg: rpg.step(dt)
	World.walkers = _walkers()
	World.step(dt, view.cam.global_position)
	view.tick(0.0 if stands else real, hero, Fight.near)
	Snd.step(real)
	Ui.step(real)
	aim.tick(real)
	hands.done()

## Whose feet bend the grass: his first, then those near him.
func _walkers() -> Array[Vector3]:
	var l: Array[Vector3] = [hero.at]
	for b: Foe in Foes.list:
		if b.d < 14.0 and l.size() < 8: l.append(b.at)
	return l

func _mouse() -> void:
	if args.has("quiet"): return
	var want := Input.MOUSE_MODE_VISIBLE if Ui.wants_mouse() or hands.free_mouse() else Input.MOUSE_MODE_CAPTURED
	if Input.mouse_mode != want: Input.mouse_mode = want

func _unhandled_input(e: InputEvent) -> void:
	if by_hand or Ui.key(e): return
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_F11:
		var full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if full else DisplayServer.WINDOW_MODE_FULLSCREEN)
	elif e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_F5: Ui.play(0)      # begun again
	elif not Ui.pauses(): hands.event(e)
