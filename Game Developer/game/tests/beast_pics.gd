extends Bot
## Takes the still pictures of the Book of Beasts, one of each creature: raw ones into out=, which `python tools/ui/beasts.py C:/folder` trims and lays into game/ui/beasts/. After every drop of creatures: `T=600 MOST=580 sh tools/play.sh beast_pics C:/folder`
## (who=green_slime,skarn: only these). lands=1: a view of each land for its page instead. Owner: Vera.

const PX := 1024
var _eye := Transform3D()

func play() -> void:
	Ui.close()
	Save.began = true
	Camps.on = false
	if Main.args.has("lands"):
		await _lands()
		return
	var who: PackedStringArray = Main.args.get("who", "").split(",", false)
	var all := UiBeastLore.all()
	want(all.size() > 60, "there are creatures: %d" % all.size())
	var fig := UiBeastFigure.new(PX)
	fig.msaa_3d = Viewport.MSAA_8X
	add_child(fig)
	var F := {}
	for id: String in all:
		if who and not id in who: continue
		fig.id = ""
		fig.take(id)
		var K := Mobs.kind(id)
		fig.mid = Vector3(0, float(K.tall) * float(K.scale) * 0.5, 0)
		fig.half = maxf(1.0, maxf(float(K.tall), float(K.get("broad", 1.0))) * float(K.scale)) * 1.6
		for s in 8: fig.fig.step(0.1)
		fig.turn = UiBeastFigure.still(id)
		if not want(await _fit(fig), "%s stands whole in its picture" % id): continue
		fig.get_texture().get_image().save_png(out.path_join(id + ".png"))
		var o := {"mid": [0.0, snappedf(fig.mid.y, 0.001), 0.0], "half": snappedf(fig.half, 0.001), "boss": bool(K.get("boss", false))}
		# how much room it needs when it turns and breathes
		var most := fig.half
		fig.half *= 1.8
		for i in 8:
			fig.turn = TAU * i / 8.0
			fig.fig.step(0.17)
			var r := await _at(fig)
			while _cut(r) and fig.half < 60.0:
				fig.half *= 1.4
				r = await _at(fig)
			most = maxf(most, maxf(_aside_of(r), maxf(absf(r.position.y - PX * 0.5), absf(r.end.y - PX * 0.5))) * fig.half * 2.0 / PX)
		o.r = snappedf(most * 1.03, 0.001)
		F[id] = o
	var f := FileAccess.open(out.path_join("frames.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(F, "\t"))
	f.close()

## Nearer and farther until it fills the picture and nothing of it is cut off: whoever comes nearer grows at the front, so one look is not enough.
func _fit(fig: UiBeastFigure) -> bool:
	for i in 24:
		var r := await _at(fig)
		if r.size.x < 60 or r.size.y < 60: return false
		if _cut(r):
			fig.half *= 1.35 if i < 8 else 1.08
			continue
		var off := r.get_center().y - PX * 0.5
		var need := maxf(r.size.y * 0.5, _aside_of(r)) / (PX * 0.5)
		if need < 0.98 and need > (0.92 if i < 12 else 0.86) and absf(off) < (8.0 if i < 12 else 24.0): return true
		var k := 1.0 if i < 4 else 0.6      # whole steps at first; then smaller ones, or a long one swings between too near and too far
		fig.mid.y -= off * fig.half * 2.0 / PX * k
		fig.half *= lerpf(1.0, need / 0.95, k)
	return false

func _cut(r: Rect2i) -> bool: return r.position.x <= 1 or r.position.y <= 1 or r.end.x >= PX - 1 or r.end.y >= PX - 1
## How far it reaches to one side of the middle, about which it turns.
func _aside_of(r: Rect2i) -> float: return maxf(absf(r.position.x - PX * 0.5), absf(r.end.x - PX * 0.5))

func _at(fig: UiBeastFigure) -> Rect2i:
	fig.look()
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	return fig.get_texture().get_image().get_used_rect()

## From each of the places with a view, a little over the ground: lands=all, or the names of the views that were chosen (sunblossom_view_2).
func _lands() -> void:
	Ui.it.hud.unseen = true
	for q: Dictionary in World.spots("view"):
		if Main.args.lands != "all" and not q.name in str(Main.args.lands).split(","): continue
		await tp(q.at.x, q.at.z)
		await secs(2.5)
		var f := Vector3(sin(q.turn), -0.10, cos(q.turn)).normalized()
		var from: Vector3 = q.at + Vector3(0, 7.0, 0) + Vector3(f.x, 0, f.z) * 3.0
		from.y = maxf(from.y, World.height(from.x, from.z) + 5.0)
		_eye = Transform3D(Basis.looking_at(f), from)
		await pic("land_" + str(q.name))

func _aside() -> void:
	if _eye == Transform3D(): return
	View.cam.global_transform = _eye
	View.cam.fov = 50.0
	Fig.look_from(_eye)
