extends Bot
## The faces in the rings: every creature, every boss, and the hero in every hat, laid on sheets to be looked at (faces_mobs.png, faces_heroes.png); and that his own stands still while he fights. only=mobs,heroes,still. Owner: Glenn.

const EACH := 224
const ROW := 10

func play() -> void:
	var only: PackedStringArray = Main.args.get("only", "still,mobs,heroes").split(",", false)
	Ui.close()
	Save.began = true
	Camps.on = false
	Mobs.lawless = true
	if Main.args.has("clock"): World.at_hour(float(Main.args.clock))
	if "still" in only: await _still()
	if "mobs" in only: await _mobs()
	if "heroes" in only: await _heroes()

## A few steps in which the glass is really drawn. Gives how many until the face was there.
func _drawn(p: UiPortrait) -> int:
	for i in 40:
		await step()
		await get_tree().process_frame
		if p.there() and p._wait == 0: return i
	return -1

func _sheet(n: int) -> Image:
	var o := Image.create(EACH * ROW, EACH * ceili(n / float(ROW)), false, Image.FORMAT_RGBA8)
	o.fill(Color("2a3570"))
	return o

func _lay(on: Image, i: int, p: UiPortrait) -> Image:
	var im := p.get_texture().get_image()
	if im == null: return null
	im.convert(Image.FORMAT_RGBA8)
	on.blend_rect(im, Rect2i(0, 0, EACH, EACH), Vector2i(i % ROW * EACH, i / ROW * EACH))
	return im

## How much of the ring the face fills, 0 to 1.
func _full(im: Image) -> float:
	var n := 0
	var all := 0
	for x in range(0, EACH, 8): for y in range(0, EACH, 8):
		if Vector2(x, y).distance_to(Vector2(EACH, EACH) * 0.5) > EACH * 0.46: continue
		all += 1
		if im.get_pixel(x, y).a > 0.5: n += 1
	return n / float(all)

func _light(im: Image) -> float:
	var s := 0.0
	var n := 0
	for x in range(0, EACH, 8): for y in range(0, EACH, 8):
		var c := im.get_pixel(x, y)
		if c.a > 0.5:
			s += c.get_luminance()
			n += 1
	return s / maxf(1.0, n)

func _still() -> void:
	Sheet.make("Elowen", "magician", {"sex": "f"})
	Sheet.set_level(20)
	Sheet.outfit(20, "rare", true)
	Sheet.learn_all()
	var me: UiPortrait = Ui.it.hud.frames._me
	var it: UiPortrait = Ui.it.hud.frames._it
	me.take(Combat.hero)      # his own stands nowhere on the glass now, the test alone asks for it
	await _drawn(me)
	var was := me.get_texture().get_image()
	var n := me.taken
	for id: String in ["kobold_digger", "mountain_troll"]:
		Mobs.clear()
		var m := Trial.mob(id, 9.0, 20)
		main.view.yaw = atan2(m.at.x - hero().at.x, m.at.z - hero().at.z)
		Combat.aim_at(m)
		await step()
		want(not it.there() and it.mark() != "skull", "%s: at first the sign of his kind stands in the ring (%s)" % [id, it.mark()])
		await pic("face_%s_0" % id)
		var i := await _drawn(it)
		want(i >= 0 and i <= 8, "%s: his face is there after %d steps more" % [id, i])
		await pic("face_%s_1" % id)
		for key_: int in [KEY_2, KEY_3, KEY_4]:
			tap(key_)
			await secs(0.5)
			await pic("face_%s_key%s" % [id, char(key_)])
			await secs(1.4)
	want(me.taken == n and was.get_data() == me.get_texture().get_image().get_data(), "his own face has not stirred while he cast (taken %d times)" % (me.taken - n))
	_put("feet", "magician_feet_05")
	await _drawn(me)
	want(me.taken == n, "other shoes: the picture stays")
	_put("head", "magician_head_09")
	await _drawn(me)
	await secs(0.1)
	want(me.taken == n + 1 and was.get_data() != me.get_texture().get_image().get_data(), "another hat: it is taken anew, once")
	await pic("face_hat")
	Mobs.clear()

func _put(slot: String, id: String) -> void:
	Sheet.gear[slot] = Items.make(id)
	Bus.it.worn.emit(slot, Sheet.gear[slot])

func _mobs() -> void:
	var ids := Data.table("mobs").keys().filter(func(k: String) -> bool: return k != "_") + Data.table("bosses").keys().filter(func(k: String) -> bool: return k != "_" and Data.table("bosses")[k] is Dictionary)
	var on := _sheet(ids.size())
	var p: UiPortrait = Ui.it.hud.frames._it
	var slow := 0.0
	var slowest := ""
	for i in ids.size():
		Mobs.clear()
		var m := Trial.mob(ids[i], 12.0, 20)
		if not want(m != null, "%s is there" % ids[i]): continue
		Combat.hero.hp = Combat.hero.hp_max
		Combat.aim_at(m)
		p.take(m)
		p._wait = 0
		var t := Time.get_ticks_usec()
		p._stand(UiPortrait._who(m))
		t = Time.get_ticks_usec() - t
		if t > slow:
			slow = t
			slowest = ids[i]
		await _drawn(p)
		var im := _lay(on, i, p)
		if im == null: return
		var f := _full(im)
		var l := _light(im)
		if f < 0.3 or l < 0.12 or l > 0.8: say("%s (%d): fills %.2f, light %.2f" % [ids[i], i, f, l])
		if f < 0.08: want(false, "%s has hardly a face in the ring" % ids[i])
	say("the slowest was %s, %.1f ms" % [slowest, slow / 1000.0])
	Mobs.clear()
	on.save_png(out.path_join("faces_mobs.png"))
	say("the order: %s" % ", ".join(ids))

func _heroes() -> void:
	var on := _sheet(60)
	var p: UiPortrait = Ui.it.hud.frames._me
	var i := 0
	for cls: String in ["warrior", "magician"]:
		for tier in range(0, 13):
			for sex: String in ["m", "f"]:
				Sheet.make("Somebody", cls, {"sex": sex, "hair": tier % 6, "hair_colour": tier, "beard": tier % 5 if sex == "m" else 0, "skin": tier % 8, "face": tier % 4, "eyes": tier % 6})
				Sheet.set_level(60)
				if tier > 0: for slot: String in ["head", "shoulders", "chest"]: Sheet.gear[slot] = Items.make("%s_%s_%02d" % [cls, slot, tier])
				else: Sheet.gear.erase("head")
				Bus.it.worn.emit("head", Sheet.gear.get("head", {}))
				await _drawn(p)
				await _drawn(p)
				var im := _lay(on, i, p)
				if im and _full(im) < 0.25: want(false, "%s %d %s: hardly a face in the ring" % [cls, tier, sex])
				i += 1
	on.save_png(out.path_join("faces_heroes.png"))
