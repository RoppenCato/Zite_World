class_name RpgWorn
extends UiCard
## Beside the card of a piece the card of what he wears in that place, so that the two are read together. It comes and goes by itself with the other (src/ui/card.gd).

func _process(_dt: float) -> void:
	var tip := Ui.it.tip
	var p: Variant = tip._q.get("piece") if tip.visible else null
	var worn: Variant = RpgKit.it.sheet.d.gear.get(p.slot) if p != null else null
	if worn == null or is_same(worn, p):
		visible = false
		_q = {}
		return
	if not visible or _q.get("piece") != worn:
		var q := RpgThings.piece(RpgKit.it.sheet, worn, {"plain": true})
		q["sort"] = "You wear this"
		q.erase("level")
		lay(q)
	size = get_combined_minimum_size()
	var x := tip.position.x - size.x - 8.0
	if x < 6.0: x = tip.position.x + tip.size.x + 8.0
	position = Vector2(x, clampf(tip.position.y, 6.0, Ui.size().y - size.y - 6.0)).round()

func tick() -> void: pass
func away() -> void: pass
