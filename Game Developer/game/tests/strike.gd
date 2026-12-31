extends Bot
## ALL the hand in the fight, as Robin wants it (2026-12-31): a right click on a foe begins his auto-attack, in reach at once, else as soon as he is there; a left click only chooses; it goes on with the next one and
## ends as he lets go, falls or mounts; the wand goes off between spells and never in their way. Then the pointer that turns the eye and comes back on the same pixel, on a large screen too; both buttons, mouse4, open
## boards; the dodge, its wait and its harmless moment; a charge begun in the air. Every press as from the computer.
##     FLAGS=--headless T=900 MOST=880 sh tools/play.sh strike C:/folder [only=pointer,blows,comes,whom,ends,wand,talks,runs,dodge,air]        Owner: Neil.

## Remembers what the computer's pointer would have been told.
class Tried extends Hands.Pointer:
	var hid := 0
	var caught := 0
	var px: Array[Vector2i] = []
	func _init() -> void: tried = true
	func hide() -> void: hid += 1
	func away() -> void: caught += 1
	func back(at: Vector2i) -> void: px.append(at)

var blows := 0                    ## his own plain blows that began
var harms := []                   ## [who, id, n]
var said := []                    ## what he was refused
var _eye := 0.0                   ## where the way is free from the place he starts at
var ptr := Tried.new()

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.clear()
	main.hands.pointer = ptr
	_eye = main.view.yaw
	Bus.it.hit.connect(func(s: Unit, d: Unit, n: float, how: Dictionary) -> void: if s == Combat.hero: harms.append([d, how.id, n]))
	Bus.it.refused.connect(func(w: String) -> void: said.append(w))
	for n: String in ["pointer", "blows", "comes", "whom", "ends", "wand", "talks", "runs", "dodge", "air"]:
		if not Main.args.has("only") or n in str(Main.args.only).split(","): await call("_" + n)

## A frame at a time, counting the plain blows that begin.
func _for(s: float, each := Callable()) -> void:
	for i in roundi(s / F):
		if each.is_valid(): each.call()
		var was := Does.row
		await step()
		if Does.row != was and Does.row > 0: blows += 1

func _mid() -> Vector2: return Vector2(Ui.stage().get_center().x + 60.0, Ui.size().y * 0.30)      # the sky or the far land: nobody there
func _on(u: Unit) -> Vector2: return get_viewport().get_final_transform() * View.cam.unproject_position(u.chest()) / Ui.unit

## One in fifty of the movements a test makes up never comes out of the engine again: nobody sees it, neither the glass nor the hands (Roland, GD, counted: 24 of 1400). Sent again it comes.
var _came := false
func _input(e: InputEvent) -> void: if e is InputEventMouseMotion: _came = true

func _moves(px: Vector2, at: Vector2) -> void:      # as the computer tells it: so many pixels, and where it says the pointer is
	var e := InputEventMouseMotion.new()
	e.position = at
	e.global_position = at
	e.relative = px
	e.screen_relative = px
	_came = false
	_send(e)
	if not _came: _send(e.duplicate())

# ---------------------------------------------------------------- the pointer

func _pointer() -> void:
	warrior(10)
	var s := World.spot("start")
	await tp(s.x, s.z)
	for z: Vector2i in [Vector2i(3440, 1440), Vector2i(1600, 900), Vector2i(2560, 1440), Vector2i(1280, 720)]:
		get_window().size = z
		for i in 4:
			await get_tree().process_frame
			Ui.step(0.0)
		await step(3)
		var off := 0
		var leap := 0.0
		var late := 0
		var lost := 0.0
		var strayed := 0
		for n in 60:
			var px := Vector2i(randi_range(int(z.x * 0.25), int(z.x * 0.75)), randi_range(int(z.y * 0.15), int(z.y * 0.6)))
			mouse(Vector2(px) / Ui.unit)
			await step(4)
			var hid := ptr.hid
			button(MOUSE_BUTTON_RIGHT, true, Vector2(px) / Ui.unit)
			if ptr.hid != hid + 1: late += 1                  # it hides in the press itself, not a frame later
			var yaw: float = main.view.yaw
			_moves(Vector2(3, 0), Vector2(px))      # the first pixels of the hand
			await step()
			lost = maxf(lost, absf(absf(angle_difference(yaw, main.view.yaw)) - absf(Ui.aimed(Vector2(3, 0)).x)))
			var got := ptr.caught
			for i in 3: if ptr.caught == got: _moves(Vector2(9, 0), Vector2(px))      # now it is no click any more, and the computer catches it (after a change of size the engine loses one made-up motion in a hundred before it is at the window; a hand goes on)
			if ptr.caught != got + 1: late += 1
			await step()
			yaw = main.view.yaw
			_moves(Vector2(randf_range(400, 900), 0), Vector2(z) * 0.5)      # what the computer says as it does: it is no hand
			await step()
			leap = maxf(leap, absf(angle_difference(yaw, main.view.yaw)))
			for i in 6:
				_moves(Vector2(randf_range(-60, 60), randf_range(-9, 9)), Vector2(z) * 0.5)
				await step()
			var back := ptr.px.size()
			button(MOUSE_BUTTON_RIGHT, false, Vector2(z) * 0.5 / Ui.unit)      # the computer lets it go in the middle of the glass
			_moves(Vector2(randf_range(-900, 900), 90), Vector2(z) * 0.5)      # and says so once more
			await step()
			if ptr.px.size() != back + 1 or ptr.px[-1] != px: off += 1
			if (main.hands.mouse * Ui.unit).distance_to(Vector2(px)) > 0.6: strayed += 1
		want(off == 0, "%d by %d (a unit is %.3f pixels): 60 times out and in, the arrow comes back on its pixel (%d not%s)" % [z.x, z.y, Ui.unit, off, "" if off == 0 else ", the last at %s" % ptr.px[-1]])
		want(strayed == 0 and late == 0, "   the game too knows it there (%d not), and it is hidden with the press (%d late)" % [strayed, late])
		want(leap < 0.0001 and lost < 0.0001, "   the eye does not leap as it is caught (%.4f), and the first three pixels turn it (%.4f lost)" % [leap, lost])
	# the left one drawn turns the eye alone: it hides only then, and comes back to where it was pressed
	for z: Vector2i in [Vector2i(3440, 1440), Vector2i(1600, 900)]:
		get_window().size = z
		for i in 4:
			await get_tree().process_frame
			Ui.step(0.0)
		await step(3)
		var off := 0
		var early := 0
		var turned := 9.0
		for n in 40:
			var px := Vector2i(randi_range(int(z.x * 0.25), int(z.x * 0.75)), randi_range(int(z.y * 0.15), int(z.y * 0.6)))
			mouse(Vector2(px) / Ui.unit)
			await step(4)
			var hid := ptr.hid
			var back := ptr.px.size()
			var yaw: float = main.view.yaw
			button(MOUSE_BUTTON_LEFT, true, Vector2(px) / Ui.unit)
			_moves(Vector2(4, 0), Vector2(px) + Vector2(4, 0))
			await step()
			if ptr.hid != hid or not is_equal_approx(yaw, main.view.yaw): early += 1
			for i in 8:
				_moves(Vector2(30, 0), Vector2(z) * 0.5)
				await step()
			turned = minf(turned, absf(angle_difference(yaw, main.view.yaw)) / Ui.aimed(Vector2(240, 0)).x)
			button(MOUSE_BUTTON_LEFT, false, Vector2(z) * 0.5 / Ui.unit)
			_moves(Vector2(randf_range(-900, 900), 90), Vector2(z) * 0.5)
			await step()
			if ptr.hid != hid + 1 or ptr.px.size() != back + 1 or ptr.px[-1] != px or main.hands._hid: off += 1
		want(off == 0 and early == 0, "%d by %d: 40 times mouse1 held and drawn: the arrow comes back to where it was pressed (%d not), and is not hidden before it is drawn (%d)" % [z.x, z.y, off, early])
		want(turned > 0.8, "   and the eye turns with it (%.2f of the hand's way at least)" % turned)
	# clicks one after the other, each somewhere else: each is where it was made
	await step(4)
	for b: MouseButton in [MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_LEFT]:
		await step(4)
		var wrong := 0
		var got_ := ptr.caught
		var what := "click_right" if b == MOUSE_BUTTON_RIGHT else "click"
		for n in 40:
			var p := Vector2(randf_range(300, 1200), randf_range(200, 600)) / Ui.unit
			main.hands.once()
			click(p, b)
			var got: Variant = main.hands.get(what)
			if got == null or (got as Vector2).distance_to(p) > 0.6: wrong += 1
			await step()
		want(wrong == 0 and ptr.caught == got_, "40 clicks with %s, a frame apart: each lies where it was made (%d not), and the arrow is never caught" % ["mouse2" if b == MOUSE_BUTTON_RIGHT else "mouse1", wrong])
		# a quick hand draws a little as it clicks; a slow one holds it a while
		var lost_ := 0
		for q: Array in [[11, 0.10], [0, 0.35], [40, 0.10], [0, 0.6]]:
			for n in 10:
				var p := Vector2(randf_range(300, 1200), randf_range(200, 600)) / Ui.unit
				mouse(p)
				await step(4)
				main.hands.once()
				button(b, true, p)
				if q[0]: _moves(Vector2(q[0], 0), p * Ui.unit + Vector2(q[0], 0))
				Combat.choose(null)
				await secs(q[1])
				button(b, false, p)
				var got: Variant = main.hands.get(what)
				if (got != null and (got as Vector2).distance_to(p) < 0.6) != (q[0] < 20 and q[1] < 0.5): lost_ += 1
				await step()
		want(lost_ == 0, "   drawn 11 pixels in a tenth of a second, or held still for a third of one, it is a click; drawn 40, or held for 0.6 s, it is none (%d of 40 wrong)" % lost_)
	# the wheel turns the eye alone, mouse1 does not
	get_window().size = Vector2i(1600, 900)
	for i in 4:
		await get_tree().process_frame
		Ui.step(0.0)
	await step(4)
	var y: float = main.view.yaw
	mouse(_mid())
	await secs(1.0)
	var him := hero().yaw
	button(MOUSE_BUTTON_MIDDLE, true, _mid())
	for i in 10:
		_moves(Vector2(30, 0), _mid())
		await step()
	want(absf(angle_difference(y, main.view.yaw)) > 0.5 and absf(angle_difference(him, hero().yaw)) < 0.02, "the wheel held and drawn turns the eye (%.2f) and not him (%.2f)" % [angle_difference(y, main.view.yaw), angle_difference(him, hero().yaw)])
	button(MOUSE_BUTTON_MIDDLE, false, _mid())
	button(MOUSE_BUTTON_RIGHT, true, _mid())
	await secs(0.5)
	want(absf(angle_difference(main.view.yaw, hero().yaw)) < 0.05 and main.hands.steer, "mouse2 held turns him to where the eye looks")
	# let go where nobody hears it (over a board): he does not go on steering
	main.hands._down[1] = 0.5
	Input.parse_input_event(_up(MOUSE_BUTTON_RIGHT))
	set_process_unhandled_input(false)
	Input.flush_buffered_events()
	set_process_unhandled_input(true)
	await step(2)
	want(not main.hands.steer and not main.hands._hid, "let go where nobody hears it: he steers no longer, and the arrow is there")

func _up(b: MouseButton) -> InputEventMouseButton:
	var e := InputEventMouseButton.new()
	e.button_index = b
	e.pressed = false
	e.position = Vector2(get_window().size) * 0.5
	e.window_id = get_window().get_window_id()
	return e

# ---------------------------------------------------------------- his auto-attack

func _anew(cls := "warrior", level := 20) -> void:
	for b: int in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]: if Input.is_mouse_button_pressed(b): button(b, false, _mid())
	for n: String in ["forward", "attack", "back", "left", "right"]: if Input.is_action_pressed(n): let(n)
	main.hands.autorun = false
	Mobs.clear()
	for u: Unit in Combat.others.duplicate(): if u is PracticeDummy: (u as PracticeDummy).gone()
	_be(cls, level, true, "rare")
	Does.let_go()
	Combat.aim_at(null)
	var s := World.spot("start")
	await tp(s.x, s.z)
	main.view.yaw = _eye
	hero().yaw = _eye
	await secs(3.0)
	harms.clear()
	said.clear()
	blows = 0
	Combat.hero.in_fight = false

func _blows() -> void:
	await _anew()
	var d := dummy(2.0, 20, {"hp_max": 900000.0})
	await _for(0.3)
	var p := _on(d)
	mouse(p)
	await _for(0.2)
	click(p)
	await _for(4.0)
	want(Combat.target == d and not Does.attacking and blows == 0 and harms.is_empty(), "a left click chooses him, and in 4 s nobody strikes (%d)" % blows)
	button(MOUSE_BUTTON_LEFT, true, p)
	await _for(3.0)
	button(MOUSE_BUTTON_LEFT, false, p)
	want(blows == 0 and Combat.target == d, "   nor held for 3 s")
	Combat.aim_at(null)
	var was := Does.row
	click(p, MOUSE_BUTTON_RIGHT)
	await step()
	want(Combat.target == d and Does.attacking and hero().one.has("deed") and Does.row > was, "a right click chooses him and strikes in the same frame")
	want(Combat.ready("w_attack").on and Combat.ready("w_attack").left == 0.0 and not Combat.ready("w_attack").glow, "   its place on the bar says it is on, and counts nothing")
	var every := Does.swing_of
	blows = 0
	await _for(every * 4.0 + 0.9)
	want(blows == 4 and harms.size() == 5, "   and goes on: %d blows more in %.1f s, one each %.2f s: his weapon's own time" % [blows, every * 4.0 + 0.9, every])
	# clicked like mad he is no quicker
	blows = 0
	for i in roundi(every * 3.0 / 0.2):
		click(p, MOUSE_BUTTON_RIGHT)
		await _for(0.2)
	want(blows in [2, 3, 4] and Does.attacking, "right clicked five times a second for %.1f s: %d blows, no more than the weapon gives" % [every * 3.0, blows])
	# in a fight nothing beside him is let go
	click(_mid())
	await _for(every + 0.3)
	want(Combat.target == d and Does.attacking, "a left click on nothing in a fight: he keeps him, and strikes on")
	# abilities go in between, and it goes on
	Combat.hero.power = Combat.hero.power_max
	want(Combat.use("w_crushing_blow"), "an ability goes in between")
	blows = 0
	await _for(every * 2.0 + 0.8)
	want(blows >= 2, "   and he strikes on after it (%d)" % blows)
	# Esc
	tap(KEY_ESCAPE)
	await _for(0.2)
	harms.clear()
	blows = 0
	await _for(every * 2.0)
	want(Combat.target == null and not Does.attacking and blows == 0 and not "menu" in Ui.shown, "Esc: he lets go of him, and strikes no more")
	# the fight is over: a click on nothing lets go, and one on somebody too far off to speak to is on nothing
	await until(func() -> bool: return not Combat.hero.in_fight, 9.0)
	Combat.aim_at(d)
	var far := _mid()
	for q: Dictionary in Folk.list:
		if not q.get("at") is Vector3 or hero().at.distance_to(q.at) < 8.0 or View.cam.is_position_behind(q.at): continue
		var px := get_viewport().get_final_transform() * View.cam.unproject_position(q.at + Vector3(0, 1.2, 0)) / Ui.unit
		if Rect2(Vector2.ZERO, Ui.size()).has_point(px) and Does._person(px).get("id", "") == q.id and Does.under(px) == null: far = px
	for at: Vector2 in [_mid(), far]:
		Combat.aim_at(d)
		click(at)
		await step(2)
		want(Combat.target == null, "out of a fight a left click on %s lets go of whom he had" % str(Does._person(at).get("id", "nothing")))
	# what begins it
	for q: Array in [["w_crushing_blow", 2.0, true], ["w_war_cry", 2.0, false], ["w_cyclone", 2.0, true], ["w_charge", 15.0, true]]:
		await _anew()
		d = dummy(q[1], 20, {"hp_max": 900000.0})
		Combat.aim_at(d)
		await _for(0.4)
		Combat.hero.power = Combat.hero.power_max
		if not want(Combat.use(q[0]), "%s goes" % q[0]): say("   %s" % str(said))
		await _for(5.0)
		var plain := harms.filter(func(z: Array) -> bool: return z[1] == "swing").size()
		want((plain > 0) == q[2] and Does.attacking == q[2], "   and %s (%d)" % ["his attack begins with it" if q[2] else "begins no attack", plain])
	# the key and the bar
	await _anew()
	d = dummy(2.2, 20, {"hp_max": 900000.0})
	act("attack")
	await step(2)
	want(Combat.target == d and Does.attacking, "F: at the nearest")
	await _for(every * 2.0 + 0.3)
	act("attack")
	await step(2)
	blows = 0
	await _for(every * 2.0)
	want(not Does.attacking and Combat.target == d and blows == 0, "   F again: no more, and he keeps him")
	await _for(1.0)
	want(Combat.use("w_attack") and Does.attacking, "   its place on the bar: on")
	for i in 4:
		await _for(0.3)
		Combat.use("w_attack")
	want(Does.attacking, "   hammered on it stays on")
	await _for(1.0)
	want(Combat.use("w_attack") and not Does.attacking, "   a press by itself: off")

## Out of reach: it waits, says nothing, and begins as he comes there.
func _comes() -> void:
	for cls: String in ["warrior", "magician"]:
		await _anew(cls)
		var far := 15.0 if cls == "warrior" else 38.0
		for i in 48:      # where nothing stands between
			var y := _eye + i * TAU / 48.0
			var free := range(4, int(far) + 4, 2).all(func(m: int) -> bool:
				var q := hero().at + Vector3(sin(y), 0, cos(y)) * m
				return absf(World.height(q.x, q.z) - hero().at.y) < 2.5 and World.clear(hero().at + Vector3(0, 0.7, 0), Vector3(q.x, World.height(q.x, q.z) + 0.7, q.z)) >= 1.0)
			if not free: continue
			main.view.yaw = y
			hero().yaw = y
			break
		await _for(0.2)
		var d := dummy(far, 20, {"hp_max": 900000.0})
		main.view.yaw = atan2(d.at.x - hero().at.x, d.at.z - hero().at.z)
		await _for(0.4)
		var p := _on(d)
		mouse(p)
		await _for(0.2)
		var a := hero().at
		click(p, MOUSE_BUTTON_RIGHT)
		await _for(3.0)
		if Combat.target != d:      # so far off something may stand between
			Combat.aim_at(d)
			Combat.attack(true)
			await _for(1.0)
		want(Combat.target == d and Does.attacking and blows == 0 and said.is_empty(), "%s, right clicked at %.0f m: it is on, nobody strikes, nobody says a word (%s)" % [cls, far, str(said)])
		want(a.distance_to(hero().at) < 0.3, "   and he does not go there by himself (%.1f m)" % a.distance_to(hero().at))
		var r := float(Does.num("w_attack" if cls == "warrior" else "m_wand").range)
		var there := -1.0
		var struck := -1.0
		var t := 0.0
		hold("forward")
		while t < 6.0 and struck < 0.0:
			main.view.yaw = atan2(d.at.x - hero().at.x, d.at.z - hero().at.z)
			await _for(F)
			t += F
			if there < 0.0 and d.far(Combat.hero) <= r: there = t
			if blows > 0: struck = t
		let("forward")
		want(there > 0.0 and struck >= 0.0 and struck - there < 0.3, "   in reach (%.1f m) after %.2f s, the first blow %.2f s later" % [r, there, struck - there])
		await _for(2.5)
		want(harms.any(func(q: Array) -> bool: return q[0] == d), "   and it lands")

# ---------------------------------------------------------------- whom

func _beside(metres: float, side: float, o := {}) -> Unit:
	var y: float = main.view.yaw + side
	var q := hero().at + Vector3(sin(y), 0, cos(y)) * metres
	return Combat.dummy(Vector3(q.x, World.floor_at(q.x, q.z, hero().at.y + 2.0), q.z), 20, {"hp_max": 900000.0}.merged(o, true))

func _whom() -> void:
	await _anew()
	var d := _beside(2.0, 0.5)
	var e := _beside(2.0, -0.5)
	await _for(0.3)
	click(_on(d), MOUSE_BUTTON_RIGHT)
	await _for(1.0)
	want(Combat.target == d and harms.size() == 1 and harms[0][0] == d, "one of two is struck")
	harms.clear()
	act("next")
	await _for(Does.swing_of * 2.0 + 0.4)
	want(Combat.target == e and harms.size() >= 2 and harms.all(func(q: Array) -> bool: return q[0] == e), "Tab: it goes on with the next (%d)" % harms.size())
	harms.clear()
	click(_on(d))
	await _for(Does.swing_of * 2.0 + 0.4)
	want(Combat.target == d and harms.size() >= 2 and harms.all(func(q: Array) -> bool: return q[0] == d), "a left click on the other: with him (%d)" % harms.size())
	# a chosen one has him face it
	await _anew()
	d = dummy(2.0, 20, {"hp_max": 900000.0})
	hero().yaw = wrapf(hero().yaw + 2.6, -PI, PI)
	Combat.aim_at(d)
	await _for(0.7)
	want(_off(d) < 0.15, "he turns to whom he has chosen (%.2f off)" % _off(d))
	# mouse2 held, the eye looks past him
	main.view.yaw = wrapf(atan2(d.at.x - hero().at.x, d.at.z - hero().at.z) + 1.4, -PI, PI)
	mouse(_mid())
	button(MOUSE_BUTTON_RIGHT, true, _mid())
	await _for(0.6)
	want(_off(d) > 1.0, "mouse2 held he looks where the eye looks (%.2f off)" % _off(d))
	harms.clear()
	Combat.attack(true)
	await _for(0.5)
	var most := 0.0
	for i in roundi(Does.swing_of * 2.0 / F):
		await _for(F)
		most = maxf(most, _off(d))
	want(most < 0.4 and harms.size() >= 2, "   but at it, he faces whom he strikes, all the time (%.2f off, %d blows)" % [most, harms.size()])
	button(MOUSE_BUTTON_RIGHT, false, _mid())
	# a calm one beside a chosen one far off is left alone, and so is one who fights him: he strikes whom he chose
	await _anew()
	var near := dummy(2.0, 20, {"hp_max": 900000.0})
	d = _beside(15.0, 0.4)
	Combat.aim_at(d)
	Combat.attack(true)
	await _for(3.0, func() -> void: near.in_fight = true)
	want(harms.is_empty() and Combat.target == d and Does.attacking, "one far off is chosen: who stands before him is not struck in its place")
	# stunned it only waits
	await _anew()
	d = dummy(2.0, 20, {"hp_max": 900000.0})
	Combat.aim_at(d)
	Combat.attack(true)
	await _for(0.6)
	Combat.lay(Combat.hero, {"id": "test_stun", "of": 4.0, "bad": true, "stun": true, "src": d})
	blows = 0
	await _for(3.8)
	want(blows == 0 and Does.attacking, "stunned he does not strike, and it stays on")
	await _for(0.6)
	want(blows == 1, "   and he strikes as soon as he may")

# ---------------------------------------------------------------- what ends it

func _ends() -> void:
	await _anew()
	var one := _beside(2.0, 0.4, {"mortal": true})      # straw: beasts give up so near the town
	var two := _beside(2.0, -0.4, {"mortal": true})
	await _for(0.2)
	Combat.aim_at(one)
	Combat.attack(true)
	two.in_fight = true
	Combat.fell(one, Combat.hero, {"id": "swing"})
	await step(2)
	want(Combat.target == two and Does.attacking, "his foe falls: it goes on with the next that fights him")
	harms.clear()
	await _for(3.0)
	want(harms.any(func(q: Array) -> bool: return q[0] == two) or two.dead, "   and he is struck")
	if not two.dead: Combat.fell(two, Combat.hero, {"id": "swing"})
	await step(2)
	want(Combat.target == null and not Does.attacking, "the last one falls: it ends")
	# one who does not fight him is left alone
	await _anew()
	one = Trial.mob("goblin_scavenger", 1.8, 14)
	var calm := dummy(3.0, 20, {"hp_max": 900000.0})
	Combat.aim_at(one)
	Combat.attack(true)
	Combat.fell(one, Combat.hero, {"id": "swing"})
	await _for(4.0)
	want(not Does.attacking and Combat.target == null and harms.all(func(q: Array) -> bool: return q[0] != calm), "   and nobody is taken who did not fight him")
	# a frog
	await _anew("magician")
	var d := dummy(14.0, 20, {"hp_max": 900000.0})
	Combat.aim_at(d)
	Combat.attack(true)
	await _for(1.5)
	Combat.lay(d, {"id": "test_frog", "of": 6.0, "bad": true, "frog": true, "src": Combat.hero})
	await _for(1.5)      # what was in the air has come down
	harms.clear()
	await _for(3.0)
	want(not Does.attacking and Combat.target == d and harms.is_empty(), "turned into a frog: her wand rests, and he stays chosen")
	click(_on(d), MOUSE_BUTTON_RIGHT)
	await _for(2.0)
	want(not harms.is_empty(), "   until she right clicks it herself")
	# he mounts; and strikes from the saddle only as he is there
	await _anew()
	d = _beside(16.0, 0.0)
	Mounts.owned["mount_moonstag"] = true
	Combat.aim_at(d)
	Combat.attack(true)
	await _for(0.3)
	Folk.mount("mount_moonstag")
	await until(func() -> bool: return Folk.riding() != "", 6.0)
	await step(2)
	want(Folk.riding() != "" and not Does.attacking, "he mounts: it ends")
	click(_on(d), MOUSE_BUTTON_RIGHT)
	await _for(1.0)
	if Combat.target != d or not Does.attacking: say("   (the click from the saddle found %s)" % (Combat.target.name if Combat.target else "nobody"))
	Combat.aim_at(d)
	Combat.attack(true)
	await _for(0.5)
	want(Does.attacking and Folk.riding() != "", "   from the saddle it can be turned on, and he rides on")
	hold("forward")
	var t := 0.0
	while harms.is_empty() and t < 5.0:
		main.view.yaw = atan2(d.at.x - hero().at.x, d.at.z - hero().at.z)
		await _for(F)
		t += F
	let("forward")
	want(not harms.is_empty() and Folk.riding() == "", "   and as he is there he is down and strikes (%.1f s)" % t)
	# he falls
	await _anew()
	d = dummy(2.0, 20, {"hp_max": 900000.0})
	Combat.aim_at(d)
	Combat.attack(true)
	await _for(0.5)
	Combat.fell(Combat.hero, d)
	await step(2)
	want(not Does.attacking, "he falls: it ends")
	Combat.rise(hero().at)
	await secs(3.0)

func _off(u: Unit) -> float: return absf(angle_difference(hero().yaw, atan2(u.at.x - hero().at.x, u.at.z - hero().at.z)))

func _talks() -> void:
	await _anew()
	var who := {}
	for q: Dictionary in Folk.list: if q.get("at") is Vector3 and str(q.get("kind", "")) == "person" and not Folk.people.get(q.id) is Passer and (who.is_empty() or hero().at.distance_to(q.at) < hero().at.distance_to(who.at)): who = q
	if not want(not who.is_empty(), "somebody stands about"): return
	var a: Vector3 = who.at
	await tp(a.x + 2.0, a.z + 2.0, a.x, a.z)
	await secs(1.0)
	for b: MouseButton in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		var p := get_viewport().get_final_transform() * View.cam.unproject_position(who.at + Vector3(0, 1.2, 0)) / Ui.unit
		if not want(not Does._person(p).is_empty(), "the arrow is on %s" % who.id): continue
		mouse(p)
		await step(4)
		click(p, b)
		await _for(1.0)
		want(Ui.panel != "" and not Does.attacking, "%s on somebody speaks to them ('%s')" % ["mouse1" if b == MOUSE_BUTTON_LEFT else "mouse2", Ui.panel])
		Ui.close()
		await secs(0.4)

# ---------------------------------------------------------------- the magician's

## Presses a spell again and again, as one does, for so many seconds; gives how many went off.
	# one who only passes by says a word over his head, and opens nothing
	Ui.close()
	for id: String in Folk.people:
		if not Folk.people[id] is Passer: continue
		var z: Passer = Folk.people[id]
		if z.gone or z.d > 60.0: continue
		await tp(z.at.x + 2.0, z.at.z + 2.0, z.at.x, z.at.z)
		await step(3)
		z.line = ""
		Folk.speak(id)
		want(z.line != "" and Ui.panel == "", "one who passes by says a word: '%s'" % z.line)
		break

func _spells(d: Unit, secs_: float) -> int:
	var n := [0]
	var on := func(_u: Unit, id: String) -> void: if id == "m_fireball": n[0] += 1
	Bus.it.cast_done.connect(on)
	for i in roundi(secs_ / F):
		if i % 4 == 0 and Does.soon("m_fireball") <= Does.KEPT: Combat.use("m_fireball")
		Combat.hero.power = Combat.hero.power_max
		await _for(F)
	Bus.it.cast_done.disconnect(on)
	if d.dead: say("   it fell meanwhile")
	return n[0]

func _wand() -> void:
	var paces := {}
	for two: bool in [true, false]:
		var what := "staff" if two else "wand"
		await _anew("magician")
		_be("magician", 20, two, "rare")
		var d := dummy(16.0, 20, {"hp_max": 900000.0})
		await _for(0.4)
		click(_on(d), MOUSE_BUTTON_RIGHT)
		var every := float(Does.num("m_wand").every)
		await _for(every * 4.0 + 1.0)
		paces[what] = [every, float(Does.num("m_wand").min)]
		want(Combat.target == d and harms.size() in [4, 5] and harms.all(func(q: Array) -> bool: return q[1] == "m_wand"), "%s: right clicked at 16 m, %d bolts, one each %.2f s, %.0f harm at least" % [what, harms.size(), every, Does.num("m_wand").min])
		# a spell pressed as it is due goes first
		var late := 0
		for n in 6:
			await _for(randf_range(0.2, 1.5))
			Does.swing_t = 99.0
			Does.shared = [0.0, 1.3]
			Combat.hero.power = Combat.hero.power_max
			if not Combat.use("m_fireball") or Combat.hero.cast.get("id", "") != "m_fireball": late += 1
			harms.clear()
			var row := Does.row
			while not Combat.hero.cast.is_empty(): await step()
			if Does.row > row: late += 10
			await _for(1.2)
		want(late == 0, "   a spell pressed as the bolt is due begins in the same frame, and no bolt goes while she casts (%d)" % late)
		harms.clear()
		await _for(every + 1.5)
		want(harms.any(func(q: Array) -> bool: return q[1] == "m_wand"), "   and between spells it goes on by itself")
		# spell after spell: none lost to the wand
		var with := await _spells(d, 14.0)
		Combat.attack(false)
		await _for(2.0)
		var without := await _spells(d, 14.0)
		want(with >= without, "   spell after spell for 14 s: %d with it on, %d without" % [with, without])
	want(paces.staff[0] > paces.wand[0] and paces.staff[1] > paces.wand[1], "the wand is quick and weak, the staff slow and strong (%s)" % str(paces))
	# a spell begins none
	await _anew("magician")
	var d := dummy(16.0, 20, {"hp_max": 900000.0})
	Combat.aim_at(d)
	await _for(0.4)
	want(Combat.use("m_fireball"), "a Fireball")
	await _for(7.0)
	want(not Does.attacking and harms.all(func(q: Array) -> bool: return q[1] != "m_wand"), "   and no bolt of the staff after it by itself")
	# a place for a spell is set down with the press
	Sheet.set_level(40)
	Sheet.learn_all()
	Combat.hero.power = Combat.hero.power_max
	Combat.aim_at(null)
	if want(Combat.use("m_blizzard") and Combat.aiming() == "m_blizzard", "she aims a Blizzard"):
		var p := _on(d) + Vector2(0, 20)
		mouse(p)
		await step(2)
		button(MOUSE_BUTTON_LEFT, true, p)
		await step()
		want(Combat.aiming() == "" and Combat.hero.cast.get("id", "") == "m_blizzard" and Combat.target == null, "   the press sets it down, and chooses nobody")
		button(MOUSE_BUTTON_LEFT, false, p)
		await step(2)
		want(not Combat.hero.cast.is_empty() and Combat.target == null, "   nor does the letting go")

# ---------------------------------------------------------------- he runs

func _runs() -> void:
	await _anew()
	var a := hero().at
	# both buttons: where the eye looks, whichever went down first
	for L: Array in [[MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT], [MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_LEFT]]:
		await _anew()
		var d := _beside(14.0, 0.8)
		Combat.aim_at(d)
		await step(2)
		mouse(_mid())
		await step(4)
		a = hero().at
		button(L[0], true, _mid())
		await step(3)
		button(L[1], true, _mid())
		await step()
		want(main.hands.run.y > 0.9, "both buttons: he runs in the same frame")
		await secs(0.5)
		_moves(Vector2(120, 0), _mid() * Ui.unit)
		await secs(0.5)
		var gone := hero().at - a
		want(gone.length() > 3.5 and absf(angle_difference(hero().yaw, main.view.yaw)) < 0.1, "   %.1f m in a second, and he goes where the eye looks (%.2f off)" % [gone.length(), angle_difference(hero().yaw, main.view.yaw)])
		button(L[0], false, _mid())
		await secs(0.4)
		var b := hero().at
		await secs(0.4)
		want(b.distance_to(hero().at) < 0.1, "   one let go he stands")
		button(L[1], false, _mid())
		await step(3)
		want(Combat.target == d and not Does.attacking and not main.hands._hid, "   and it was no click on anybody")
	# the left one alone drawn while he runs: the eye turns, and he keeps his way
	for q: Array in [["forward", MOUSE_BUTTON_LEFT], ["autorun", MOUSE_BUTTON_LEFT], ["forward", MOUSE_BUTTON_MIDDLE]]:
		await _anew()
		mouse(_mid())
		if q[0] == "autorun": act("autorun")
		else: hold(q[0])
		await secs(0.6)
		var way := hero().way()
		var eye: float = main.view.yaw
		button(q[1], true, _mid())
		var most := 0.0
		for i in 14:
			_moves(Vector2(28, 0), _mid() * Ui.unit)
			await step()
			most = maxf(most, absf(angle_difference(way, hero().way())))
		button(q[1], false, _mid())
		await secs(0.4)
		most = maxf(most, absf(angle_difference(way, hero().way())))
		want(absf(angle_difference(eye, main.view.yaw)) > 0.6 and most < 0.03, "%s, and %s drawn: the eye turns %.2f, his way %.3f" % [q[0], "mouse1" if q[1] == MOUSE_BUTTON_LEFT else "the wheel", absf(angle_difference(eye, main.view.yaw)), most])
		button(MOUSE_BUTTON_RIGHT, true, _mid())
		await secs(0.4)
		want(absf(angle_difference(main.view.yaw, hero().way())) < 0.1, "   and with mouse2 he goes where the eye looks again")
		button(MOUSE_BUTTON_RIGHT, false, _mid())
		main.hands.autorun = false
		if q[0] != "autorun": let(q[0])
	await _anew()
	a = hero().at
	button(MOUSE_BUTTON_XBUTTON1, true, _mid())
	button(MOUSE_BUTTON_XBUTTON1, false, _mid())
	await secs(1.0)
	want(main.hands.autorun and a.distance_to(hero().at) > 3.5, "mouse4: he runs by himself (%.1f m in a second)" % a.distance_to(hero().at))
	for n: String in ["bag", "map"]:
		a = hero().at
		Ui.open(n)
		await secs(1.0)
		want(Ui.panel == n and a.distance_to(hero().at) > 3.5, "   and runs on with '%s' open (%.1f m)" % [n, a.distance_to(hero().at)])
		Ui.close()
		await step(2)
	button(MOUSE_BUTTON_XBUTTON1, true, _mid())
	button(MOUSE_BUTTON_XBUTTON1, false, _mid())
	await secs(0.5)
	want(not main.hands.autorun and hero().speed < 0.2, "mouse4 again: he stands")
	await _anew()
	act("autorun")
	await secs(0.4)
	want(main.hands.autorun, "R does the same")
	hold("back")
	await step(2)
	let("back")
	want(not main.hands.autorun, "   and the key back ends it")
	await _anew()
	hold("forward")
	await secs(0.4)
	Ui.open("bag")
	a = hero().at
	await secs(1.0)
	want(a.distance_to(hero().at) > 3.5, "W held as the bags open: he runs on (%.1f m)" % a.distance_to(hero().at))
	# only a field one writes in takes the keys
	var f := LineEdit.new()
	Ui.it.add_child(f)
	f.grab_focus()
	await secs(0.5)
	a = hero().at
	await secs(0.5)
	want(a.distance_to(hero().at) < 0.1, "   but while he writes in a field he stands")
	f.queue_free()
	await get_tree().process_frame
	a = hero().at
	await secs(0.6)
	want(a.distance_to(hero().at) > 1.8, "   and then runs on (%.1f m; the keys say %s, the focus is %s)" % [a.distance_to(hero().at), main.hands.run, get_viewport().gui_get_focus_owner()])
	let("forward")
	Ui.close()

# ---------------------------------------------------------------- the dodge

func _dodge() -> void:
	await _anew()
	var a := hero().at
	var y := hero().yaw
	act("dodge")
	await step()
	want(not hero().dash.is_empty() and Hero.dodge_left() > 2.9, "Q: he dodges in the same frame, and must wait %.2f s" % Hero.dodge_left())
	await secs(0.6)
	var way := hero().at - a
	want(way.length() > 2.0 and way.length() < 3.5 and absf(angle_difference(atan2(way.x, way.z), y + PI)) < 0.2, "   standing, straight back: %.1f m" % way.length())
	act("dodge")
	await step()
	want(hero().dash.is_empty(), "   not again so soon")
	var t := 0.6 + F * 2.0
	while Hero.dodge_left() > 0.0 and t < 9.0:
		await step()
		t += F
	want(absf(t - 3.0) < 0.1, "   but after %.2f s (Robin: 3)" % t)
	hold("left")
	await secs(0.3)
	a = hero().at
	act("dodge")
	await secs(0.34)
	let("left")
	way = hero().at - a
	var left := Vector3(cos(main.view.yaw), 0, -sin(main.view.yaw))
	want(way.length() > 2.0 and way.normalized().dot(left) > 0.95, "running, the way he runs (%.1f m)" % way.length())
	# a press a little too early is kept
	await until(func() -> bool: return Hero.dodge_left() <= 0.2, 5.0)
	act("dodge")
	await secs(0.3)
	want(Hero.dodge_left() > 2.7, "a press a fifth of a second too early is kept")
	# the harmless moment
	await _anew()
	var m := Trial.mob("goblin_scavenger", 4.0, 20)
	var h := Combat.hero
	Mobs.peace = true
	var gone := []
	act("dodge")
	for i in 20:
		await step()
		var at := i * F
		h.hp = h.hp_max
		h.shield = 0.0
		Combat.harm(m, h, 40.0, {"sure": true})
		var met := h.hp < h.hp_max
		h.hp = h.hp_max
		Combat.lay(h, {"id": "test_slow", "of": 5.0, "bad": true, "slow": 0.3, "src": m})
		var laid := h.has("test_slow")
		Combat.lift(h, "test_slow")
		h.hp = h.hp_max
		Combat.harm(m, h, 40.0, {"sure": true, "dot": true})
		gone.append([at, met, laid, h.hp < h.hp_max])
	want(gone.all(func(q: Array) -> bool: return (q[1] == (q[0] > 0.34)) and q[1] == q[2]), "for a third of a second no blow and no curse meets him, and then they do again (%s)" % str(gone.filter(func(q: Array) -> bool: return q[1]).map(func(q: Array) -> String: return "%.2f" % q[0]).slice(0, 1)))
	want(gone.all(func(q: Array) -> bool: return q[3]), "   what burns already goes on")
	Mobs.peace = false
	# it breaks a cast, and no charge
	await _anew("magician")
	var d := dummy(16.0, 20, {"hp_max": 900000.0})
	Combat.aim_at(d)
	Combat.use("m_fireball")
	await secs(0.5)
	want(not h.cast.is_empty(), "she casts")
	act("dodge")
	await step(2)
	want(Combat.hero.cast.is_empty() and not hero().dash.is_empty(), "   and a dodge breaks it off")
	await _anew()
	d = dummy(16.0, 20, {"hp_max": 900000.0})
	Combat.aim_at(d)
	await _for(0.3)
	want(Combat.use("w_charge"), "he charges")
	await step(3)
	act("dodge")
	await step(2)
	want(hero().dash.is_empty() and not hero().rush.is_empty(), "   and no dodge breaks that")
	await _for(1.5)
	want(harms.any(func(q: Array) -> bool: return q[1] == "w_charge"), "   it lands")
	# he strikes on after it
	await _anew()
	d = dummy(2.0, 20, {"hp_max": 900000.0})
	Combat.aim_at(d)
	Combat.attack(true)
	await _for(1.0)
	act("dodge")
	await _for(0.4)
	harms.clear()
	hold("forward")
	main.view.yaw = atan2(d.at.x - hero().at.x, d.at.z - hero().at.z)
	await _for(0.8)
	let("forward")
	await _for(Does.swing_of)
	want(not harms.is_empty() and Does.attacking, "through a dodge it stays on: he strikes as he is back")

# ---------------------------------------------------------------- a charge from the air

func _air() -> void:
	for when: float in [0.05, 0.2, 0.4, 0.6]:
		await _anew()
		var d := dummy(15.0, 20, {"hp_max": 900000.0})
		Combat.aim_at(d)
		await _for(0.3)
		act("jump")
		await _for(when)
		var high := hero().at.y - World.height(hero().at.x, hero().at.z)
		var flew := not hero().ground
		Combat.use("w_charge")
		var t := 0.0
		while harms.is_empty() and t < 3.0:
			await _for(F)
			t += F
		want(flew and not harms.is_empty() and d.far(Combat.hero) < 2.0 and t < 1.6, "a charge %.2f s into a jump, %.1f m up: there after %.2f s" % [when, high, t])
		await _for(0.6)
		want(hero().ground and hero().rush.is_empty(), "   and he stands")
	await _anew()
	var d := dummy(15.0, 20, {"hp_max": 900000.0})
	Combat.aim_at(d)
	await _for(0.3)
	hero().at.y += 7.0
	hero().ground = false
	await _for(0.1)
	Combat.use("w_charge")
	var t := 0.0
	while harms.is_empty() and t < 4.0:
		await _for(F)
		t += F
	want(not harms.is_empty() and hero().at.y - d.at.y < 1.8, "from 7 m up: there after %.2f s, and he strikes as he is down (%.1f m over him)" % [t, hero().at.y - d.at.y])
