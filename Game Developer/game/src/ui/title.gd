extends UiPanel
## The start screen: the game's name, and the world itself behind it with the hero standing in it.

var _t := 0.0
var _eye := {}
var _song := ""

func make() -> void:
	bare = true
	stays = true
	dark = 0.0
	sound = ""
	side = 0.09
	high = 0.62
	wide = 430.0

func fresh() -> void:
	clear()
	if Ui.narrow(): side = 0.5
	put(UiTitleWords.new(minf(wide, Ui.size().x - 16.0)))
	gap(18)
	var L := Save.list().filter(func(q: Dictionary) -> bool: return not q.newer)
	if L: button("Go on", func() -> void: Ui.go_on(L[0].slot))
	button("New game", func() -> void:
		if L: Ui.open("saves", "new", "title")
		else: Ui.play(0))
	if L: button("Open a game", func() -> void: Ui.open("saves", "read", "title"))
	button("Settings", func() -> void: Ui.open("settings", null, "title"))
	if not OS.has_feature("web") and not OS.has_feature("mobile"): button("Quit", Ui.leave)

func come() -> void:
	super()
	if Snd.here() and Snd.it.wish != "title": _song = Snd.it.wish
	Snd.music("title")
	var v := Main.it.view
	if v and _eye.is_empty(): _eye = {"yaw": v.yaw, "pitch": v.pitch, "want": v.want}

## The eye stands before him and goes a little round; the world lives though the game stands still.
func tick(dt: float) -> void:
	_t += dt
	var v := Main.it.view
	var h := Main.it.hero
	if h == null or v == null: return
	v.yaw = h.yaw + PI - 0.5 + sin(_t * 0.07) * 0.22
	v.pitch = 0.05
	v.want = 4.2
	v.far = 4.2
	World.step(minf(dt, 0.05), View.cam.global_position)
	h.tick(minf(dt, 0.05))

func leave() -> void:
	Snd.music(_song)
	if _eye.is_empty(): return
	var v := Main.it.view
	v.yaw = _eye.yaw
	v.pitch = _eye.pitch
	v.want = _eye.want
	v.far = _eye.want
	_eye = {}
