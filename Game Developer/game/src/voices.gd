class_name Voices
extends AudioStreamPlayer
## A song of several voices that come in one by one: the Dawn Stair (by Melvin, SD, 2026-12-30; yours to change, Roland, GD).
##   Voices.begin(["dawn_stair", "dawn_fire", "dawn_frost", "dawn_thunder"])     the first is heard, the others run along unheard, all in one stream, so that they can never fall apart
##   Voices.more("dawn_fire")                                                    one voice more, in 2 s; more(n, 0.0) takes it away again
##   Voices.once("dawn_opens")                                                   all of them go in 0.6 s and this one begins at once; when it is over there is silence
##   Voices.end()                                                                he goes away: gone in 4 s, and the zone may have its own song again
## The names are rows of sounds/index.json under "music". While it sounds, Voices.on is true: Score._wish() then answers "none".

static var it: Voices
static var on := false
var names: Array = []
var want: Array[float] = []
var have: Array[float] = []
var gain: Array[float] = []
var all_ := 1.0
var goes := 0.0        ## so many seconds until it is gone; 0 it stays

static func _row(n: String) -> Dictionary: return Snd.it.index.music.get(n, {})

static func begin(list: Array) -> void:
	if not Snd.here() or Snd.muted: return
	if it and on and it.names == list and it.goes == 0.0: return
	var v := _new()
	var s := AudioStreamSynchronized.new()
	s.stream_count = list.size()
	for i: int in list.size():
		var e := _row(list[i])
		s.set_sync_stream(i, Snd.it._stream(e.f[0], true))
		v.names.append(list[i])
		v.gain.append(float(e.g))
		v.want.append(1.0 if i == 0 else 0.0)
		v.have.append(0.0)
		s.set_sync_stream_volume(i, -80.0)
	v.stream = s
	v.play()

static func more(n: String, loud := 1.0) -> void:
	if it and n in it.names: it.want[it.names.find(n)] = loud

static func once(n: String) -> void:
	if not Snd.here() or Snd.muted: return
	var e := _row(n)
	if e.is_empty(): return
	var v := _new(0.6)
	v.stream = Snd.it._stream(e.f[0])
	v.gain.append(float(e.g))
	v.volume_db = Snd.it._db(float(e.g))
	v.finished.connect(func() -> void:
		if it == v: on = false
		Snd.it.hush_ = Snd.it.clock + 25.0      # after the great one only the wind for a while: the land's own song came four seconds after its last note
		v.queue_free())
	v.play()

static func end(secs := 4.0) -> void:
	if it and is_instance_valid(it): it.goes = secs
	it = null
	on = false

static func _new(secs := 4.0) -> Voices:
	end(secs)
	it = new()
	it.bus = "Music"
	Snd.it.add_child(it)
	on = true
	return it

func _process(dt: float) -> void:
	if goes > 0.0:
		all_ -= dt / goes
		if all_ <= 0.0:
			queue_free()
			return
	var s := stream as AudioStreamSynchronized
	if s == null:
		volume_db = Snd.it._db(all_ * gain[0])
		return
	for i: int in names.size():
		have[i] = move_toward(have[i], want[i], dt / 2.0)
		s.set_sync_stream_volume(i, Snd.it._db(sin(have[i] * PI / 2.0) * gain[i] * all_))
