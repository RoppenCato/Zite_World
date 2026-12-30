class_name UiVitals
extends Control
## His health and his rage or mana beside him: two slim bows at his left that go with him over the glass (Robin, 2026-12-30: "You should have the health and rage bars like i have it in my Survival game, next to the
## character"), their numbers at the foot, with the wait of his dodge; his next strike is a bow at his right. What is laid on him stands under them (UiFrames draws it, at `foot()`). Owner: Glenn.
##
## Faint while he is whole and nobody is after him, full in a fight and for a while after something changed (mine). While a board covers him they are gone, and two thin bars over his bars say it (UiBars).

const ROUND := 1.0             ## metres from the middle of him to the bow of health: clear of a shield on his arm
const NEAR := 104.0            ## and never nearer or farther than so on the glass
const FAR := 190.0
const HIGH := 1.42             ## the middle of the bow over his feet
const FAINT := 0.5
const LINGER := 3.0

var here := 0.0                ## how much of them is there: 0 under a board
var _bows := ColorRect.new()
var _m := ShaderMaterial.new()
var _a := 0.0                  ## how strongly they are seen
var _strike := 0.0
var _ready := 0.0              ## a flash as the next strike is ready
var _calm := 9.0               ## how long nothing changed
var _was := Vector2(-1, -1)
var _lost := 0.0               ## what his health was before the blow
var _beat := 0.0
var _at := Vector2.ZERO        ## his middle on the glass, and how long a metre is there
var _one := 0.0
var _r := 110.0
var _reach := 70.0
var _t := 0.0

func start() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_m.shader = load("res://ui/vitals.gdshader")
	_bows.material = _m
	_bows.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bows.show_behind_parent = true
	add_child(_bows)
	Bus.it.made.connect(func() -> void: _was = Vector2(-1, -1))

## A board stands where he stands.
func covered() -> bool: return Ui.shown.any(func(n: String) -> bool: return Ui.get_panel(n).get_global_rect().has_point(_at)) or Ui.pauses()

func tick(dt: float) -> void:
	var u := Combat.hero
	var h := Main.it.hero
	if u == null or h == null: return
	_t += dt
	_go(dt, h)
	here = move_toward(here, 0.0 if covered() or Ui.it.hud.still else 1.0, dt * 9.0)
	var now := Vector2(u.hp, u.power)
	if _was.x < 0.0:
		_was = now
		_lost = u.share()
	if absf(now.x - _was.x) > 0.5 and (now.x < _was.x or u.share() < 0.995) or absf(now.y - _was.y) > 0.5 and u.power_kind == "rage": _calm = 0.0
	_was = now
	_calm += dt
	var k := u.share()
	_lost = maxf(k, _lost - dt * maxf(0.16, (_lost - k) * 1.8)) if _lost > k else k
	var up := u.in_fight or k < 0.995 or _calm < LINGER or u.power_kind == "mana" and u.power < u.power_max * 0.98 or h.dash_wait > 0.0
	_a = move_toward(_a, 1.0 if up else FAINT, dt * (6.0 if up else 0.8))
	var low := k < 0.28 and not u.dead
	_beat = 0.5 + 0.5 * sin(_t * 6.0) if low else 0.0
	var s := Combat.swing()
	var on: bool = s.get("on", false) and float(s.get("of", 0.0)) > 0.0
	var next := clampf(float(s.t) / float(s.of), 0.0, 1.0) if on else 0.0
	if next >= 1.0: _ready = minf(1.0, _ready + dt * 9.0)
	else: _ready = maxf(0.0, _ready - dt * 5.0)
	_strike = move_toward(_strike, 1.0 if on else 0.0, dt * (9.0 if on else 3.0))
	visible = here > 0.0
	if not visible: return
	_m.set_shader_parameter("now", Vector4(k, _lost, clampf(u.power / maxf(1.0, u.power_max), 0.0, 1.0), next))
	_m.set_shader_parameter("seen", Vector4(_a * here, (_a * here) if u.power_max > 0.0 else 0.0, _strike * here, _beat * 0.6))
	_m.set_shader_parameter("more", Vector4(clampf(u.shield / maxf(1.0, u.hp_max), 0.0, 1.0) if u.shield > 0.5 else 0.0, _ready, 1.0 if low else 0.0, fmod(_t, 600.0)))
	_m.set_shader_parameter("health", UiLook.hue("health"))
	_m.set_shader_parameter("power", UiLook.hue(u.power_kind if u.power_kind else "mana"))
	_m.set_shader_parameter("strike", UiLook.hue("swing"))
	queue_redraw()

## Where he is on the glass. It goes with him softly; how near he is seen makes the bows larger or smaller, within reason; and they never go down into what stands over his bars.
func _go(dt: float, h: Hero) -> void:
	var c := View.cam
	var g := Ui.size()
	var to := g * Vector2(0.5, 0.55)
	var one := 110.0
	if c and h.fig and h.fig.visible:
		var p := h.at + Vector3(0, HIGH * h.build + (0.8 if h.mount else 0.0), 0)
		var deep := -(c.global_transform.affine_inverse() * p).z
		if deep > 0.8:
			one = g.y * 0.5 / tan(deg_to_rad(c.fov * 0.5)) / deep
			to = c.unproject_position(p)
	var k := 1.0 if _one == 0.0 else 1.0 - exp(-18.0 * dt)
	_one = lerpf(_one, one, k)
	_r = clampf(ROUND * _one * (1.3 if h.mount else 1.0), NEAR, FAR)
	_reach = clampf(_r * 0.66, 70.0, 104.0)
	to.x = clampf(to.x, Ui.stage().position.x + 150.0 + _r, Ui.stage().end.x - _r - 20.0)
	to.y = clampf(to.y, 120.0 + _reach, Ui.it.hud.bars.rect(12).position.y - 176.0 - _drop())
	_at = to if _at == Vector2.ZERO else _at.lerp(to, k)
	var box := Vector2(_r * 2.0 + 60.0, 2.0 * _r * sin(minf(1.4, _reach / _r)) + 50.0)
	_bows.size = box
	_bows.position = _at - box * 0.5
	_m.set_shader_parameter("box", box)
	_m.set_shader_parameter("r", _r)
	_m.set_shader_parameter("reach", _reach)

func _drop() -> float: return _r * sin(minf(1.4, _reach / _r))
## The foot of the bows: the numbers stand under it.
func foot() -> Vector2: return (_at + Vector2(-_r * cos(minf(1.4, _reach / _r)), _drop())).round()
func strong() -> float: return _a * here
## His own side of it: what he loses falls beside it.
func edge() -> Vector2: return _at + Vector2(-_r - 16.0, -10.0)

## What the bows cover at his left, and their numbers under them; none: a board covers him.
func areas() -> Array[Rect2]:
	if here <= 0.0: return []
	var f := foot()
	return [Rect2(_at.x - _r - 14.0, _at.y - _drop() - 6.0, f.x - _at.x + _r + 26.0, _drop() * 2.0 + 10.0), Rect2(f.x + 8.0 - _wide(), f.y + 5.0, _wide() + 40.0, 20.0)]
func _wide() -> float: return UiLook.wide(UiLook.num(ceilf(Combat.hero.hp)), 18, UiLook.strong)
## Where the row of what is laid on him begins, at its right end.
func row() -> Vector2: return foot() + Vector2(-_wide() - 2.0, 5.0)

func _draw() -> void:
	var u := Combat.hero
	if u == null or here <= 0.0: return
	var a := maxf(_a, 0.55) * here
	var f := foot()
	UiLook.write(self, UiLook.num(ceilf(u.hp)), f + Vector2(8, 21), 18, Color(UiLook.hue("hud").lerp(UiLook.hue("bad"), _beat), a), UiLook.strong, 1.0, 3.0)
	if u.power_max > 0.0: UiLook.write(self, UiLook.num(floorf(u.power)), f + Vector2(16, 20), 14, Color(UiLook.hue(u.power_kind if u.power_kind else "mana").lightened(0.45), a), UiLook.strong, 0.0, 3.0)
	if u.dead: UiLook.write(self, "Fallen", _at + Vector2(-_r - 12.0, 0), 16, UiLook.hue("bad"), UiLook.strong, 1.0, 3.0)
	var h := Main.it.hero
	if h.dash_wait > 0.05:      # his dodge is not ready: a small mark that fills, and is gone
		var at := f + Vector2(33.0 + UiLook.wide(UiLook.num(floorf(u.power)), 14, UiLook.strong) + (0.0 if u.power_max > 0.0 else -20.0), 15.0)
		var of := maxf(0.1, Hero.DASH_WAIT * Extras.dodge_wait())
		draw_circle(at, 11.0, Color(0.05, 0.07, 0.24, 0.85), true, -1.0, true)
		draw_arc(at, 10.5, -PI * 0.5, -PI * 0.5 + TAU * clampf(1.0 - h.dash_wait / of, 0.0, 1.0), 28, UiLook.hue("crystal"), 2.4, true)
		for x: float in [-3.6, 1.4]: draw_polyline(PackedVector2Array([at + Vector2(x, -4.2), at + Vector2(x + 3.6, 0), at + Vector2(x, 4.2)]), UiLook.hue("hud", 0.9), 2.0, true)
