extends Bot
## a report told by a made voice, never by the microphone: voice=C:/voice.wav (16 bit, any rate). Looks at what lies in its folder afterwards, and takes it away again (keep=1 leaves it)

func play() -> void:
	Save.began = true
	if out: Main.args.reports = out + "/reports"      # not in AppData: Python out of the Windows shop does not see what a program started from here writes there
	if Main.args.has("voice"): Report.feed = _wav(Main.args.voice)
	else:
		for i in 22050 * 4: Report.feed.append(Vector2.ONE * sin(i * 0.06) * 0.2 * sin(i * 0.0004))
	Report.feeds = true
	var long := Report.feed.size() / 22050.0
	var before := Report.all().size()
	real = true
	await secs(1.0)
	act("report")
	await secs(0.5)
	want(not Report.now.is_empty(), "N begins a report")
	hold("forward")
	await secs(minf(1.5, long * 0.5))
	let("forward")
	await pic("speaks")
	await secs(maxf(0.5, long - 1.5))
	act("report")
	await secs(1.0)
	want(Report.now.is_empty(), "N again ends it")
	for i in 90: await get_tree().process_frame
	var L := Report.all()
	if not want(L.size() == before + 1, "one report more lies in %s" % Report.folder()): return
	var d: Dictionary = L[0]
	var at: String = Report.folder().path_join(str(d.get("id", d.get("at", ""))))
	if not DirAccess.dir_exists_absolute(at): at = str(d.at)
	var files := DirAccess.get_files_at(at)
	say("in it: %s" % ", ".join(files))
	want(Array(files).any(func(f: String) -> bool: return f.ends_with(".wav")), "the voice is there")
	want(Array(files).filter(func(f: String) -> bool: return f.ends_with(".jpg") or f.ends_with(".png")).size() >= 2, "and pictures")
	want(Array(files).any(func(f: String) -> bool: return f.ends_with(".save")), "and the save")
	var t := Time.get_ticks_msec()
	if Main.args.has("voice"):
		while Time.get_ticks_msec() - t < 60000 and _words(at) == "":
			Report.step(0.1)
			await get_tree().create_timer(0.1).timeout
		want(_words(at) != "", "written out in %.0f s: %s" % [(Time.get_ticks_msec() - t) / 1000.0, _words(at)])
	Ui.open("reports")
	await secs(0.3)
	await pic("list")
	Ui.close()
	if not Main.args.has("keep"):
		for f in DirAccess.get_files_at(at): DirAccess.remove_absolute(at.path_join(f))
		DirAccess.remove_absolute(at)

func _wav(f: String) -> PackedVector2Array:
	var w := AudioStreamWAV.load_from_file(f)
	var o := PackedVector2Array()
	var step_ := w.mix_rate / 22050.0
	var wide := 4 if w.stereo else 2
	for i in int(w.data.size() / wide / step_):
		o.append(Vector2.ONE * w.data.decode_s16(int(i * step_) * wide) / 32768.0)
	return o

func _words(at: String) -> String:
	var w: Variant = Report.read(at).get("words")
	return w if w is String else ""
