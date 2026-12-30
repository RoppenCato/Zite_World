extends Bot
## ALL every sound is there and opens, every name the scripts ask for has one, and the right ones are heard where he goes

func play() -> void:
	Snd.play("tap")
	var I: Dictionary = Snd.it.index
	for n: String in I.sounds:
		for f: String in I.sounds[n].f:
			var s := Snd.it._stream(f)
			if s == null or s.get_length() < 0.01: say("!! %s of '%s' does not open" % [f, n])
	for n: String in I.music: for f: String in I.music[n].f: if Snd.it._stream(f) == null: say("!! %s does not open" % f)
	say("%d sounds, %d kinds of music" % [I.sounds.size(), I.music.size()])
	var r := RegEx.create_from_string("Snd\\.(?:play|at|cut|bed)\\(\"([a-z_0-9]+)\"")
	for f in _scripts("res://src"):
		for m in r.search_all(FileAccess.get_file_as_string(f)): want_quiet(_is(I.sounds, m.get_string(1)), "%s asks for '%s', and there is none" % [f, m.get_string(1)])
	Snd.heard.clear()
	var s := World.spot("start")
	await tp(s.x, s.z)
	hold("forward")
	await secs(3.0)
	let("forward")
	want(Snd.heard.any(func(n: String) -> bool: return n.begins_with("step_")), "his feet are heard: %s" % ", ".join(_once(Snd.heard)))
	World.set_weather("rain", true)
	await until(func() -> bool: return Snd.it.env.rain > 0.2, 60.0)
	want(Snd.it.env.rain > 0.2, "rain is heard (%.2f)" % Snd.it.env.rain)
	World.at_hour(23.5)
	await secs(3.0)
	want(Snd.it.env.night > 0.9, "and the night")
	var fire: Array = World.spots("").filter(func(q: Dictionary) -> bool: return Lamps.fire_near(q.at, 10.0) != null)
	if fire:
		await tp(fire[0].at.x, fire[0].at.z)
		await secs(2.0)
		want(Snd.it.env.fire > 0.1, "a fire beside him (%.2f)" % Snd.it.env.fire)
	say("round him: %s" % str(Snd.it.env))

func want_quiet(ok: bool, t: String) -> void: if not ok: say("!! " + t)

## "loot_" + rarity: a name put together is right when any sound begins so
func _is(sounds: Dictionary, n: String) -> bool:
	return sounds.has(n) or (n.ends_with("_") and sounds.keys().any(func(k: String) -> bool: return k.begins_with(n)))

func _once(l: Array) -> Array:
	var o := []
	for n: String in l: if not n in o: o.append(n)
	return o

func _scripts(at: String) -> Array:
	var l := []
	for f in DirAccess.get_files_at(at): if f.ends_with(".gd"): l.append(at.path_join(f))
	for d in DirAccess.get_directories_at(at): l.append_array(_scripts(at.path_join(d)))
	return l
