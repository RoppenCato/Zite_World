class_name Stance
extends RefCounted
## The shield on his arm: by his side, on the run, struck; and the strokes of the shield and of the foot. Which of them when: Moves.carry.
## A hand led: p where (from his feet, or with "c" from his chest), y the way the thing in it points, x its edge, e the way the elbow points, k how fast.

## The shield by his side, c: from his chest and as it turns: a bent arm that carries it close before the ribs, a little lower and more open as he stands, higher as he runs. swing: it weighs (Body._weigh).
## (Robin, 2026-12-29: the arm is "moving too much when walking/running".)
static var SIDE := _slab(Vector3(0.95, 0.10, 0.28), Vector3(-0.26, -0.34, 0.90), Vector3(0.29, -0.27, 0.17), {"k": 16.0, "sway": 1.0, "swing": 1.0, "c": true})
static var SIDEW := _slab(Vector3(0.92, 0.08, 0.38), Vector3(-0.36, -0.16, 0.92), Vector3(0.285, -0.20, 0.19), {"k": 16.0, "swing": 1.0, "c": true})
static var SIDERUN := _slab(Vector3(0.88, 0.10, 0.46), Vector3(-0.46, 0.06, 0.88), Vector3(0.285, -0.13, 0.25), {"k": 18.0, "swing": 1.0, "c": true})
static var SIDELOW := _slab(Vector3(0.88, 0.14, 0.45), Vector3(-0.44, 0.10, 0.89), Vector3(0.29, -0.16, 0.19), {"k": 14.0, "swing": 0.6, "c": true})      # and as he sneaks
static var SIDEHIP := _slab(Vector3(0.92, 0.06, 0.38), Vector3(-0.34, -0.30, 0.89), Vector3(0.34, 1.02, 0.26), {})      # and in a dash: from the ground
## On a mount his thighs lie wide and high: over them and further out
static var SIDERIDE := _slab(Vector3(0.94, 0.10, 0.33), Vector3(-0.33, 0.04, 0.94), Vector3(0.40, 0.05, 0.20), {"k": 16.0, "swing": 0.4, "c": true})
## While he thrusts with the other hand (Strokes.HELD)
static var SIDEHELD := _slab(Vector3(0.99, 0.0, 0.14), Vector3(-0.14, 0.0, 0.99), Vector3(0.34, -0.13, 0.10), {"k": 22.0, "c": true})
## and as a blow gets through to him: drawn in before his breast
static var SIDEHURT := _slab(Vector3(0.80, 0.0, 0.60), Vector3(-0.60, 0.0, 0.80), Vector3(0.26, -0.15, 0.21), {"k": 20.0, "c": true})
const OUT := {"p": Vector3(0.50, 1.12, 0.22), "k": 34.0, "e": Vector3(0.6, -0.8, -0.2)}

const _WIDE := [0.15, 0.30, 4, 0]
const _BACK := [-0.17, -0.26, -42, 0]
static var TRACK := {
	## The shield gathered to his chest and thrust out with the whole left side behind it
	"bash": Body.track([
		[0.00, {"h": [0, -0.09, -0.04], "hr": [-24, 6, 0], "c": [-30, 12, 0], "fL": _WIDE, "fR": _BACK, "R": {"p": [-0.36, 1.10, 0.02], "y": [0.06, 0.70, 0.60], "x": [0.1, -0.6, 0.7], "e": [-0.7, -0.5, -0.5]}, "L": Strokes.board(0.06, 1.16, 0.28, 6, -8)}],
		[0.30, {"h": [0.02, -0.08, 0.13], "hr": [-34, 10, 0], "c": [-52, 18, -4], "fL": [0.13, 0.46, 2, 0], "fR": [-0.17, -0.24, -40, 28], "R": {"p": [-0.44, 1.02, -0.12], "y": [-0.10, 0.60, 0.70]}, "L": Strokes.board(0.00, 1.24, 0.70, 2, 6)}],
		[0.52, {"h": [0.02, -0.08, 0.12], "hr": [-32, 9, 0], "c": [-48, 16, -4], "L": Strokes.board(0.01, 1.22, 0.64, 4, 2)}],
		[1.00, {"h": [0, -0.08, 0.04], "hr": [-22, 5, 0], "c": [-22, 10, 0], "fL": _WIDE, "fR": _BACK, "R": {"p": [-0.33, 1.12, 0.16], "y": [0.10, 0.88, 0.46], "x": [0.1, -0.46, 0.88]}, "L": Strokes.board(0.03, 1.15, 0.42, 10)}]]),
	## No shield: the knee up and the sole into him (Robin, 2026-12-28), at the height of a man's belt or of a wolf's chest
	"kick": Body.track([
		[0.00, {"h": [0, -0.06, -0.02], "hr": [-20, 4, 0], "c": [-20, 8, 0], "fL": [0.13, 0.20, 6, 0, 0], "fR": [-0.16, -0.22, -34, 24, 0.02], "R": {"p": [-0.38, 1.04, -0.02], "y": [-0.10, 0.55, 0.75], "x": [0.1, -0.7, 0.6], "e": [-0.8, -0.5, -0.4]}, "L": {"p": [0.20, 1.18, 0.34], "e": [0.50, -0.9, -0.1]}}],
		[0.16, {"h": [0.03, -0.05, 0.05], "hr": [-6, -4, 3], "c": [-8, 10, 0], "fL": [0.10, 0.12, 12, 0, 0], "fR": [-0.12, 0.22, -4, -10, 0.50], "R": {"p": [-0.42, 1.02, -0.06]}, "L": {"p": [0.24, 1.16, 0.30]}}],
		[0.34, {"h": [0.04, -0.05, 0.16], "hr": [14, -14, 4], "c": [10, -24, 5], "fL": [0.10, 0.02, 22, 10, 0], "fR": [-0.02, 0.99, 4, -62, 0.82], "R": {"p": [-0.50, 0.96, -0.18], "y": [-0.30, 0.30, 0.90]}, "L": {"p": [0.42, 1.12, 0.10]}}],
		[0.47, {"h": [0.04, -0.05, 0.16], "hr": [14, -13, 4], "c": [9, -21, 4], "fL": [0.10, 0.02, 22, 8, 0], "fR": [-0.02, 0.97, 4, -60, 0.82]}],
		[0.70, {"h": [0.02, -0.06, 0.08], "hr": [0, 2, 1], "c": [-6, 8, 0], "fL": [0.12, 0.10, 12, 0, 0], "fR": [-0.12, 0.30, -6, -12, 0.34], "R": {"p": [-0.38, 1.04, 0.04], "y": [0.05, 0.70, 0.60]}, "L": {"p": [0.22, 1.14, 0.32]}}],
		[1.00, {"h": [0, -0.08, 0.03], "hr": [-20, 5, 0], "c": [-22, 10, 0], "fL": _WIDE, "fR": [-0.17, -0.20, -40, 0, 0], "R": {"p": [-0.24, 1.08, 0.34], "y": [0.40, 0.84, 0.32]}, "L": {"p": [0.17, 1.12, 0.34], "e": [0.40, -0.9, -0.1]}}]]),
	"kick_low": Body.track([
		[0.00, {"h": [0, -0.06, -0.02], "hr": [-20, 4, 0], "c": [-20, 8, 0], "fL": [0.13, 0.20, 6, 0, 0], "fR": [-0.16, -0.22, -34, 24, 0.02], "R": {"p": [-0.38, 1.04, -0.02], "y": [-0.10, 0.55, 0.75], "x": [0.1, -0.7, 0.6], "e": [-0.8, -0.5, -0.4]}, "L": {"p": [0.20, 1.18, 0.34], "e": [0.50, -0.9, -0.1]}}],
		[0.16, {"h": [0.03, -0.05, 0.05], "hr": [-6, -4, 3], "c": [-8, 10, 0], "fL": [0.10, 0.12, 12, 0, 0], "fR": [-0.12, 0.22, -4, -10, 0.26], "R": {"p": [-0.42, 1.02, -0.06]}, "L": {"p": [0.24, 1.16, 0.30]}}],
		[0.34, {"h": [0.04, -0.05, 0.16], "hr": [14, -4, 4], "c": [10, -6, 5], "fL": [0.10, 0.02, 22, 10, 0], "fR": [-0.02, 0.9, 4, -62, 0.42], "R": {"p": [-0.50, 0.96, -0.18], "y": [-0.30, 0.30, 0.90]}, "L": {"p": [0.42, 1.12, 0.10]}}],
		[0.47, {"h": [0.04, -0.05, 0.16], "hr": [14, -4, 4], "c": [9, -6, 4], "fL": [0.10, 0.02, 22, 8, 0], "fR": [-0.02, 0.88, 4, -60, 0.42]}],
		[0.70, {"h": [0.02, -0.06, 0.08], "hr": [0, 2, 1], "c": [-6, 8, 0], "fL": [0.12, 0.10, 12, 0, 0], "fR": [-0.12, 0.30, -6, -12, 0.18], "R": {"p": [-0.38, 1.04, 0.04], "y": [0.05, 0.70, 0.60]}, "L": {"p": [0.22, 1.14, 0.32]}}],
		[1.00, {"h": [0, -0.08, 0.03], "hr": [-20, 5, 0], "c": [-22, 10, 0], "fL": _WIDE, "fR": [-0.17, -0.20, -40, 0, 0], "R": {"p": [-0.24, 1.08, 0.34], "y": [0.40, 0.84, 0.32]}, "L": {"p": [0.17, 1.12, 0.34], "e": [0.40, -0.9, -0.1]}}]]),
}

static func _slab(n: Vector3, f: Vector3, at: Vector3, more: Dictionary) -> Dictionary:
	var d := {"p": at, "x": f, "y": f.cross(n), "e": Vector3(0.22, -0.65, -0.75)}
	d.merge(more)
	return d

## In a dash the shield goes down with his hips.
static func by_hip(h: Hero) -> Dictionary:
	var d := SIDEHIP.duplicate()
	d.p = Vector3(0.44, 1.10 - 0.85 * maxf(0.0, 0.96 - (h.fig.bone("Hips").origin.y - h.drawn)), 0.30)
	d.k = 30.0
	return d
