class_name UiBeastFigure
extends SubViewport
## One creature of the Book of Beasts, alive, in a small world of its own and in the book's own light (ui/beasts/body.gdshader). The same hand takes the still pictures (tests/beast_pics.gd), so that the still one passes into the
## living one without a jump. Owner: Vera.
##   take(id)  tick(dt)  turn  there()        frame(id): what is known of its picture: {"mid": [x, y, z], "half": metres from its middle to the edge, "r": the same when it turns round, "w", "h": pixels, "foot": where it stands, a share of the height}

const FILE := "res://ui/beasts/frames.json"
const FOV := 22.0
const STILL := 0.52            ## how far it is turned in its picture, radians: a little to the left, so that one sees its side
const TURNED := {}             ## whoever shows better from another side

static var _frames := {}
static var _stuff: ShaderMaterial

var id := ""
var fig: MobFig
var turn := 0.0
var half := 1.0                ## metres from the middle to the edge of the picture
var mid := Vector3(0, 1, 0)
var _cam := Camera3D.new()
var _stand := Node3D.new()
var _wait := 0

static func frame(who: String) -> Dictionary:
	if _frames.is_empty() and FileAccess.file_exists(FILE): _frames = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return _frames.get(who, {})

static func still(who: String) -> float: return float(TURNED.get(who, STILL))

static func stuff() -> ShaderMaterial:
	if _stuff == null:
		_stuff = ShaderMaterial.new()
		_stuff.shader = load("res://ui/beasts/body.gdshader")
	return _stuff

func _init(px := 900) -> void:
	size = Vector2i(px, px)
	own_world_3d = true
	transparent_bg = true
	msaa_3d = Viewport.MSAA_4X
	render_target_update_mode = SubViewport.UPDATE_DISABLED
	_cam.fov = FOV
	_cam.near = 0.05
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_cam.environment = e
	_cam.compositor = Compositor.new()      # an empty one: the world's drawn line would fill what is clear
	add_child(_cam)
	add_child(_stand)

## The model is read beside the game; until it is here the still picture stands on the page.
static func ahead(who: String) -> void: Models.ahead(_file(who))
static func ready_(who: String) -> bool: return Models.ready(_file(who))
static func _file(who: String) -> String:
	var K := Mobs.kind(who)
	return str(K.get("folder", "bosses/" if K.get("boss", false) else "mobs/")) + str(K.model)

func take(who: String) -> void:
	if who == id: return
	if fig:
		fig.queue_free()
		fig = null
	id = who
	if who == "": return
	var K := Mobs.kind(who)
	fig = MobFig.make(K, "")
	_stand.add_child(fig)
	fig.scale = Vector3.ONE * float(K.scale)
	fig.look(0.0, float(K.get("ghost", 0.0)), Color(K.tint) if K.tint != "" else Color.WHITE)
	for m: Node in fig.find_children("*", "MeshInstance3D", true, false): (m as MeshInstance3D).material_override = stuff()
	fig.step(0.01)
	fig.step(0.01)
	turn = still(who)
	var f := frame(who)
	if f:
		mid = Vector3(f.mid[0], f.mid[1], f.mid[2])
		half = float(f.r)
	else:
		mid = Vector3(0, float(K.tall) * float(K.scale) * 0.5, 0)
		half = maxf(1.0, float(K.tall) * float(K.scale)) * 1.4
	_wait = 2

func there() -> bool: return fig != null and _wait <= 0

func tick(dt: float) -> void:
	if fig == null: return
	fig.step(dt)
	look()
	if _wait > 0: _wait -= 1

func look() -> void:
	_stand.rotation.y = turn
	var far := half / tan(deg_to_rad(FOV * 0.5))
	_cam.far = far * 3.0 + 20.0
	var m := Vector3(0, mid.y, 0)
	_cam.look_at_from_position(m + Vector3(0, half * 0.30, far), m)
	render_target_update_mode = SubViewport.UPDATE_ONCE
