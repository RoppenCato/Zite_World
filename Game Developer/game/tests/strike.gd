extends Bot
## ALL the hand in the fight, as Robin wants it (2026-12-30): mouse1 strikes, clicked or held, and nobody strikes by himself; the pointer that is hidden with mouse2 comes back on the same pixel, on a large screen
## too, and the eye never leaps; mouse4 runs on by itself; under open boards he runs on; the dodge, its wait and its harmless moment; a charge begun in the air. Every press as from the computer.
##     FLAGS=--headless T=600 MOST=580 sh tools/play.sh strike C:/folder [only=pointer,blows,whom,wand,runs,dodge,air]        Owner: Neil.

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
var _eye := 0.0                   ## where the way is free from the place he starts at
var ptr := Tried.new()

func play() -> void:
	Save.began = true
	Camps.on = false
	Mobs.clear()
	main.hands.pointer = ptr
	_eye = main.view.yaw
	Bus.it.hit.connect(func(s: Unit, d: Unit, n: float, how: Dictionary) -> void: if s == Combat.hero: harms.append([d, how.id, n]))
	for n: String in ["pointer", "blows", "whom", "wand", "runs", "dodge", "air"]:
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
	# clicks one after the other, each somewhere else: each is where it was made
	await step(4)
	var wrong := 0
	var got_ := ptr.caught
	for n in 40:
		var p := Vector2(randf_range(300, 1200), randf_range(200, 600)) / Ui.unit
		main.hands.click_right = null
		click(p, MOUSE_BUTTON_RIGHT)
		if main.hands.click_right == null or (main.hands.click_right as Vector2).distance_to(p) > 0.6: wrong += 1
		await step()
	want(wrong == 0 and ptr.caught == got_, "40 clicks with mouse2, a frame apart: each lies where it was made (%d not), and the arrow is never caught" % wrong)
	# the wheel turns the eye alone, mouse1 does not
	get_window().size = Vector2i(1600, 900)
	for i in 4:
		await get_tree().process_frame
		Ui.step(0.0)
	await step(4)
	var y: float = main.view.yaw
	var him := hero().yaw
	mouse(_mid())
	await step(4)
	button(MOUSE_BUTTON_LEFT, true, _mid())
	for i in 10:
		mouse(_mid() + Vector2(i * 12, 0), MOUSE_BUTTON_MASK_LEFT)
		await step()
	want(is_equal_approx(y, main.view.yaw) and not main.hands._hid, "mouse1 held and drawn leaves the eye and the arrow alone")
	button(MOUSE_BUTTON_LEFT, false, _mid())
	await secs(1.5)
	him = hero().yaw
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

# ---------------------------------------------------------------- one blow a click, as many as the weapon gives when held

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
	blows = 0
	Combat.hero.in_fight = false

func _blows() -> void:
	await _anew()
	var d := dummy(2.0, 20, {"hp_max": 900000.0})
	await _for(0.3)
	var p := _on(d)
	mouse(p)
	await _for(0.2)
	var was := Does.row
	button(MOUSE_BUTTON_LEFT, true, p)
	await step()
	want(Combat.target == d and hero().one.has("deed") and Does.row > was, "a press on him chooses him and strikes in the same frame")
	button(MOUSE_BUTTON_LEFT, false, p)
	blows = 0
	await _for(8.0)
	want(blows == 0 and harms.size() == 1, "a click is one blow: %d harm, and in 8 s after it none more (%d)" % [harms.size(), blows])
	var every := Does.swing_of
	harms.clear()
	blows = 0
	button(MOUSE_BUTTON_LEFT, true, p)
	await _for(every * 4.0 + 0.3)
	want(blows == 5, "held for %.1f s he strikes %d times, one each %.2f s: his weapon's own time" % [every * 4.0 + 0.3, blows, every])
	button(MOUSE_BUTTON_LEFT, false, p)
	blows = 0
	await _for(every * 2.0)
	want(blows == 0, "let go he stops at once")
	# clicked like mad he is no quicker, and a click a little early is not lost
	await _for(every)
	blows = 0
	for i in roundi(every * 3.0 / 0.2):
		click(p)
		await _for(0.2)
	want(blows in [3, 4], "clicked five times a second for %.1f s: %d blows, no more than the weapon gives" % [every * 3.0, blows])
	await _for(every + 1.0)
	click(p)
	await _for(every - 0.35)
	blows = 0
	click(p)
	await _for(0.2)
	var early := blows
	await _for(0.5)
	want(early == 0 and blows == 1, "a click a third of a second too early is kept and struck when the weapon is ready")
	# abilities do not begin it
	await _for(every + 0.5)
	Combat.hero.power = Combat.hero.power_max
	harms.clear()
	blows = 0
	want(Combat.use("w_crushing_blow"), "Crushing Blow")
	await _for(6.0)
	want(blows == 0 and harms.all(func(q: Array) -> bool: return q[1] != "swing"), "   an ability strikes, and no plain blow follows by itself (%d)" % blows)
	# between abilities, held
	button(MOUSE_BUTTON_LEFT, true, p)
	await _for(0.5)
	Combat.hero.power = Combat.hero.power_max
	want(Combat.use("w_crushing_blow"), "held, an ability goes in between")
	blows = 0
	await _for(every * 2.0)
	want(blows >= 1, "   and he strikes on after it (%d)" % blows)
	button(MOUSE_BUTTON_LEFT, false, p)

# ---------------------------------------------------------------- whom

func _whom() -> void:
	await _anew()
	# nobody: at the air
	mouse(_mid())
	await _for(0.2)
	button(MOUSE_BUTTON_LEFT, true, _mid())
	await step()
	want(hero().one.has("deed") and Combat.target == null, "nobody near: he strikes at the air, in the same frame")
	blows = 0
	await _for(3.0)
	want(blows >= 2 and harms.is_empty(), "   held, again and again (%d in 3 s), and it harms nobody" % blows)
	# somebody comes: he is struck soon, and is his target
	var m := Trial.mob("goblin_scavenger", 1.8, 20)
	m.hp_max = 90000.0
	m.hp = m.hp_max
	await _for(1.6)
	want(Combat.target == m and harms.any(func(q: Array) -> bool: return q[0] == m), "somebody steps before him: struck within 1.6 s, and chosen")
	button(MOUSE_BUTTON_LEFT, false, _mid())
	# one chosen farther off: the blow waits until he is there
	await _anew()
	var d := dummy(9.0, 20, {"hp_max": 900000.0})
	await _for(0.3)
	Combat.aim_at(d)
	main.view.yaw = atan2(d.at.x - hero().at.x, d.at.z - hero().at.z)
	await _for(0.3)
	var p := _on(d)
	mouse(p)
	await _for(0.1)
	blows = 0
	button(MOUSE_BUTTON_LEFT, true, p)
	await _for(1.0)
	want(blows == 0 and Combat.target == d, "one farther off, clicked and held: chosen, and no blow at the air")
	hold("forward")
	var t := 0.0
	while harms.is_empty() and t < 4.0:
		await _for(F)
		t += F
	let("forward")
	want(not harms.is_empty() and d.far(Combat.hero) < 3.0, "   he runs there, and it is struck as he comes (after %.1f s)" % t)
	button(MOUSE_BUTTON_LEFT, false, p)
	# a chosen one has him face it
	await _anew()
	d = dummy(2.0, 20, {"hp_max": 900000.0})
	hero().yaw = wrapf(hero().yaw + 2.6, -PI, PI)
	Combat.aim_at(d)
	await _for(0.7)
	want(_off(d) < 0.15, "he turns to whom he has chosen (%.2f off)" % _off(d))
	# mouse2 held, the eye looks past him: he strikes him all the same, and turns to him for it
	main.view.yaw = wrapf(atan2(d.at.x - hero().at.x, d.at.z - hero().at.z) + 1.4, -PI, PI)
	mouse(_mid())
	button(MOUSE_BUTTON_RIGHT, true, _mid())
	await _for(0.6)
	want(_off(d) > 1.0, "mouse2 held he looks where the eye looks (%.2f off)" % _off(d))
	var at := hero().at
	harms.clear()
	button(MOUSE_BUTTON_LEFT, true, _mid())
	var least := 9.0
	for i in 20:
		await _for(F)
		least = minf(least, _off(d))
	want(least < 0.4 and not harms.is_empty(), "   and with mouse1 he turns to him and strikes (%.2f off)" % least)
	want(at.distance_to(hero().at) < 1.0 and main.hands.run == Vector2.ZERO, "   both buttons held: he does not run")
	button(MOUSE_BUTTON_LEFT, false, _mid())
	button(MOUSE_BUTTON_RIGHT, false, _mid())
	# a calm one beside a chosen one far off is left alone
	await _anew()
	var calm := dummy(2.0, 20, {"hp_max": 900000.0})
	d = dummy(15.0, 20, {"hp_max": 900000.0})
	Combat.aim_at(d)
	Combat.attack(true)
	await _for(3.0)
	want(harms.is_empty() and Combat.target == d, "one far off is chosen: a calm one before him is not struck in its place")
	calm.in_fight = true
	await _for(0.1, func() -> void: calm.in_fight = true)
	await _for(2.5, func() -> void: calm.in_fight = true)
	want(harms.any(func(q: Array) -> bool: return q[0] == calm) and Combat.target == d, "   but one who fights him is, and his choice stays")
	Combat.attack(false)
	# F
	await _anew()
	d = dummy(2.2, 20, {"hp_max": 900000.0})
	hold("attack")
	await step(2)
	want(Combat.target == d, "F chooses the nearest")
	await _for(Does.swing_of * 2.0 + 0.8)
	want(harms.size() == 3, "   and strikes as long as it is held (%d)" % harms.size())
	let("attack")
	await _for(5.0)
	want(harms.size() == 3, "   and no longer")
	# somebody to speak to
	await _anew()
	await _talks()

func _off(u: Unit) -> float: return absf(angle_difference(hero().yaw, atan2(u.at.x - hero().at.x, u.at.z - hero().at.z)))

func _talks() -> void:
	var who := {}
	for q: Dictionary in Folk.list: if q.get("at") is Vector3 and str(q.get("kind", "")) == "person" and (who.is_empty() or hero().at.distance_to(q.at) < hero().at.distance_to(who.at)): who = q
	if not want(not who.is_empty(), "somebody stands about"): return
	var a: Vector3 = who.at
	await tp(a.x + 2.0, a.z + 2.0, a.x, a.z)
	await secs(1.0)
	var p := get_viewport().get_final_transform() * View.cam.unproject_position(who.at + Vector3(0, 1.2, 0)) / Ui.unit
	want(not Does._person(p).is_empty(), "the arrow is on %s" % who.id)
	mouse(p)
	await step(4)
	var was := Does.row
	button(MOUSE_BUTTON_LEFT, true, p)
	await _for(1.5)
	want(Ui.panel != "" and Does.row == was, "mouse1 on somebody speaks to them ('%s') and strikes nobody, however long it is held" % Ui.panel)
	button(MOUSE_BUTTON_LEFT, false, p)
	Ui.close()
	await secs(0.3)

# ---------------------------------------------------------------- the magician's

func _wand() -> void:
	await _anew("magician")
	var d := dummy(16.0, 20, {"hp_max": 900000.0})
	main.view.yaw = atan2(d.at.x - hero().at.x, d.at.z - hero().at.z)
	await _for(0.4)
	mouse(_mid())
	button(MOUSE_BUTTON_LEFT, true, _mid())
	await _for(Does.num("m_wand").every * 3.0 + 1.2)
	want(Combat.target == d and harms.size() in [3, 4], "the magician's mouse1 is her wand: held, %d bolts at who stands where she looks" % harms.size())
	button(MOUSE_BUTTON_LEFT, false, _mid())
	await _for(3.0)
	harms.clear()
	await _for(4.0)
	want(harms.is_empty(), "   let go it stops")
	want(Combat.use("m_fireball"), "   a Fireball")
	await _for(7.0)
	want(harms.all(func(q: Array) -> bool: return q[1] != "m_wand"), "   and no bolt of the wand after it by itself")
	button(MOUSE_BUTTON_LEFT, true, _mid())
	await _for(0.6)
	harms.clear()
	want(Combat.use("m_fireball") or not Combat.hero.cast.is_empty() or not Does._next.is_empty(), "   held, she casts in between")
	await _for(5.0)
	want(harms.any(func(q: Array) -> bool: return q[1] == "m_fireball") and harms.any(func(q: Array) -> bool: return q[1] == "m_wand"), "   and both come (%s)" % str(harms.map(func(q: Array) -> String: return q[1])))
	button(MOUSE_BUTTON_LEFT, false, _mid())
	await _anew("magician")
	button(MOUSE_BUTTON_LEFT, true, _mid())
	await step(2)
	want(hero().one.has("deed") and Combat.target == null, "   nobody there: a spark into the air")
	await _for(3.0)
	want(harms.is_empty(), "   that harms nobody")
	button(MOUSE_BUTTON_LEFT, false, _mid())

# ---------------------------------------------------------------- he runs

func _runs() -> void:
	await _anew()
	var a := hero().at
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
	# held, he strikes on after it
	await _anew()
	d = dummy(2.0, 20, {"hp_max": 900000.0})
	Combat.aim_at(d)
	hold("attack")
	await _for(1.0)
	act("dodge")
	await _for(0.4)
	harms.clear()
	hold("forward")
	main.view.yaw = atan2(d.at.x - hero().at.x, d.at.z - hero().at.z)
	await _for(0.8)
	let("forward")
	await _for(Does.swing_of)
	let("attack")
	want(not harms.is_empty(), "mouse1 held through a dodge: he strikes on as he is back")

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
