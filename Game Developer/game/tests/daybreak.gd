extends Bot
## The light of the Dawn Stair from the player's own eye, on the stair itself: each small crystal answers, then the great one's 46 seconds; and what becomes of it when he goes away in the middle. The quest has a test of its own (dawn, Dale). Owner: Stan.
##   sh tools/play.sh daybreak C:/folder [only=answers,scene,left] [clock=7.5] [back=1: he looks to the west, where the Zite answers]
## ARGS W=1600 H=900 hud=0 most=900

const M := "ruins/goldsands/dawn_"
const SEEN := [0.6, 3.2, 5.6, 6.9, 7.6, 8.6, 9.8, 11.4, 12.7, 13.2, 13.6, 14.1, 16.0, 18.4, 19.8, 21.5, 23.75, 25.0, 26.4, 26.9, 28.0, 30.6, 33.6, 35.0, 37.5, 41.0, 44.0, 45.8, 48.0]
var _said: Array[String] = []

func play() -> void:
	Save.began = true
	Camps.on = false
	Ui.it.hud.unseen = true
	magician(30)
	var only := str(Main.args.get("only", "answers,scene,left"))
	World.at_hour(float(Main.args.get("clock", "15")))
	await tp(814, -382)
	Mobs.clear()
	await step(30)
	var at := Places.where(M + "great")
	want(at != Vector3.INF, "the great crystal stands there")
	if at == Vector3.INF: return
	var small: Array[Vector3] = []
	for s: String in FxDawn.SCHOOLS: small.append(Places.where(M + s))
	say("he at %s, the great one at %s, the small ones at %s" % [hero().at, at, small])
	_look(at)
	await step(40)
	if "answers" in only: for i in 3:
		var s: String = FxDawn.SCHOOLS[i]
		_look(small[i])
		await step(20)
		Places.wake(M + s)
		Fx.play("dawn_answer", {"at": small[i], "school": s, "to": at + Vector3(0, FxDawn.HEART, 0)})
		await _shots("answer_%s" % s, [0.12, 0.5, 1.1, 1.8, 2.8])
		await step(60)
	for s: String in FxDawn.SCHOOLS: Places.wake(M + s)
	_look(at)
	if Main.args.has("back"): main.view.yaw += PI
	Places.wake(M + "great", false)
	await step(30)
	if "scene" in only:
		_scene(at, small)
		await _shots("dawn", SEEN)
		say("told: %s; gold %.2f hush %.2f; effects still alive: %d" % [", ".join(_said), Fx.gold, Fx.hush, Fx.it.ones.size()])
		want(",".join(_said) == "opens,falls", "it told %s" % str(_said))
	if "left" in only:
		_said.clear()
		_scene(at, small)
		await step(int(14.0 / F))
		await tp(at.x + 200.0, at.z)
		await step(int(4.0 / F))
		want(",".join(_said) == "opens,left", "he went away, and it told %s" % str(_said))
		want(Fx.gold < 0.01 and not Fx.it.ones.any(func(e: FxOne) -> bool: return e.id == "dawn_light"), "he went away, and nothing of it goes on: gold %.2f" % Fx.gold)

func _look(p: Vector3) -> void:
	main.view.yaw = atan2(p.x - hero().at.x, p.z - hero().at.z)
	hero().yaw = main.view.yaw

func _scene(at: Vector3, small: Array[Vector3]) -> void:
	var from: Array = small.map(func(p: Vector3) -> Vector3: return p + Vector3(0, 1.3, 0))
	Fx.play("dawn_light", {"at": at, "from": from, "opens": _opens, "falls": func() -> void: _said.append("falls"), "left": func() -> void: _said.append("left")})

func _opens() -> void:
	_said.append("opens")
	var n := Places.wake(M + "great")
	if n == null: return
	for a: AnimationPlayer in n.find_children("*", "AnimationPlayer", true, false):
		if a.has_animation("open"): a.play("open")
		if a.has_animation("opened"): a.queue("opened")

func _shots(n: String, at: Array) -> void:
	var t := 0.0
	for s: float in at:
		while t < s:
			await step()
			t += F
		await pic("%s_%05.2f" % [n, s])
