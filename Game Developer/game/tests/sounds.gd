extends Bot
## ALL every sound is there and opens, every name the scripts ask for has one, and the right ones are heard where he goes

func play() -> void:
	await unread()
	Snd.play("tap")
	var I: Dictionary = Snd.it.index
	var mem := OS.get_static_memory_usage()
	var had: int = Snd.it.streams.size()
	for n: String in I.sounds:
		for f: String in I.sounds[n].f:
			var s := Snd.it._stream(f)
			if s == null or s.get_length() < 0.01: say("!! %s of '%s' does not open" % [f, n])
	for n: String in I.music: for f: String in I.music[n].f: if Snd.it._stream(f) == null: say("!! %s does not open" % f)
	say("%d sounds, %d kinds of music; the last %d files need %.1f MB" % [I.sounds.size(), I.music.size(), Snd.it.streams.size() - had, (OS.get_static_memory_usage() - mem) / 1048576.0])
	var r := RegEx.create_from_string("Snd\\.(?:play|at|cut|bed)\\(\"([a-z_0-9]+)\"( \\+)?")
	for f in _scripts("res://src"):
		for m in r.search_all(FileAccess.get_file_as_string(f)): want_quiet(I.sounds.has(m.get_string(1)) if m.get_string(2) == "" else I.sounds.keys().any(func(n: String) -> bool: return n.begins_with(m.get_string(1))), "%s asks for '%s', and there is none" % [f, m.get_string(1)])
	var by := RegEx.create_from_string("(?:Feel\\.sound|Heard\\.play|Heard\\.on)\\(\"([a-z_0-9]+)\"[,)]")      # asked for through the table in heard.gd: a stand-in is heard there and nobody notices
	for f in _scripts("res://src"):
		for m in by.search_all(FileAccess.get_file_as_string(f)): want_quiet(I.sounds.has(Heard.name_of(m.get_string(1))), "%s asks for '%s', and only its stand-in is heard" % [f.get_file(), m.get_string(1)])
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

## No file is read in the middle of a frame (Snd._asked): what nobody has asked for yet is read beside the game. A bed and a song sound within a second all the same, what warns is late but never left out, small life may be,
## and the song in a long fight comes when it always did.
func unread() -> void:
	Snd.here()
	var I: Dictionary = Snd.it.index
	var had: int = Snd.it.streams.size()
	var mem := OS.get_static_memory_usage()
	var from_ := Time.get_ticks_msec()
	var most := 0
	while Time.get_ticks_msec() - from_ < 60000:
		var t := Time.get_ticks_usec()
		Snd.step(0.016)
		most = maxi(most, Time.get_ticks_usec() - t)
		if Snd.it._line.is_empty() and Snd.it.coming.is_empty(): break
		await get_tree().process_frame
	say("read beside the game at its start: %d files, %.1f MB, in %.1f s, the longest frame of it %.1f ms" % [Snd.it.streams.size() - had, (OS.get_static_memory_usage() - mem) / 1048576.0, (Time.get_ticks_msec() - from_) / 1000.0, most / 1000.0])
	var bed := "air_goldsands"
	var song := "frostfang"
	var warns: String = I.sounds.keys().filter(func(n: String) -> bool: return n.ends_with("_tell") and I.sounds[n].f.all(func(f: String) -> bool: return not Snd.it.streams.has(f) and not Snd.it.coming.has(f)))[-1]
	var small := "air_frostfang_one"
	want(not Snd.it.streams.has(I.sounds[bed].f[0]) and not Snd.it.streams.has(I.music[song].f[0]), "a bed and a song that nobody has read yet")
	Snd.it.rest = Snd.it.clock
	Snd.music(song)
	Snd.bed(bed, 0.5)
	var t0 := Time.get_ticks_msec()
	var came := {}
	while came.size() < 2 and Time.get_ticks_msec() - t0 < 3000:
		Snd.step(0.016)
		if Snd.it.beds[bed].a.playing and not came.has("bed"): came.bed = Time.get_ticks_msec() - t0
		if Snd.it.now and Snd.it.now.a.playing and Snd.it.now.of == song and not came.has("song"): came.song = Time.get_ticks_msec() - t0
		await get_tree().process_frame
	want(came.get("bed", 9999) < 1000 and came.get("song", 9999) < 1000, "both sound within a second: %s ms" % came)
	Snd.play(warns)
	Snd.play(small)
	var waits: int = Snd.it._late.size()
	for o: Dictionary in Snd.it._late: o.t -= 1000      # as if the disk had needed a second
	for i in 40:
		Snd.step(0.016)
		await get_tree().process_frame
	want(waits == 2 and Snd.waited.get(warns, 0) >= 1000 and not Snd.left_out.has(warns), "a warning that comes a second late (%s) is heard all the same" % warns)
	want(Snd.left_out.has(small), "a bird that late is left out")
	Snd.fighting = true
	Snd.music("saffra")
	var from: float = Snd.it.clock
	for i in 1600:
		Snd.step(0.025)
		if Snd.it.now and Snd.it.now.of == "saffra": break
		if i % 20 == 0: await get_tree().process_frame
	want(Snd.it.now and Snd.it.now.of == "saffra" and Snd.it.clock - from > 25.0 and Snd.it.clock - from < 31.0, "the song in a long fight comes after %.1f s" % (Snd.it.clock - from))
	Snd.fighting = false
	Snd.music("")
	Snd.bed(bed, 0.0)

func want_quiet(ok: bool, t: String) -> void: if not ok: say("!! " + t)

func _once(l: Array) -> Array:
	var o := []
	for n: String in l: if not n in o: o.append(n)
	return o

func _scripts(at: String) -> Array:
	var l := []
	for f in DirAccess.get_files_at(at): if f.ends_with(".gd"): l.append(at.path_join(f))
	for d in DirAccess.get_directories_at(at): l.append_array(_scripts(at.path_join(d)))
	return l
