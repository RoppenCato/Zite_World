extends Boss
## King Gloop: leaps to a marked circle, spits slime that lies there and holds the feet; at half he falls apart into three that flow together again, unless they are ended first.

var parts: Array = []

func do_spit(v: MobMove) -> void:
	v.sound("tell")
	v.tell(0.8, "cast")
	v.light("_cast", {"t": 0.8})
	v.after(0.4, func() -> void: v.after(rain(v, 4 if act == 0 else 6, 2.6, 1.4, 0.28, 6.0, -1.0, {"throws": true, "lie": {"for": 9.0, "much": 0.25, "aura": {"id": "sticky", "name": "Sticky", "of": 1.0, "slow": 0.4, "bad": true, "text": "The slime holds your feet."}}}) + 0.2, v.done))

func on_act(_n: int) -> void: now({"id": "split", "rest": 1.0})

## First he is torn, and then there are three.
func do_split(v: MobMove) -> void:
	sealed(true)
	v.sound()
	fig.one("split", fig.long("split") if fig.has("split") else 1.0)
	v.after(1.7 if fig.has("split") else 0.5, _in_three.bind(v))

func _in_three(v: MobMove) -> void:
	var s := v.t
	hides(true, "_split")
	parts = []
	var each_ := hp / 3.0 / hp_max
	for i in 3: parts.append(helper("green_slime", on_floor(yaw + TAU * i / 3.0, 4.5, at), level, {"name": "Piece of the King", "scale": 2.7, "hp": each_, "dmg": 0.33, "run": 3.4, "reach": 2.0, "swing": 2.4,
		"specials": [{"id": "hop", "kind": "leap", "every": 7.0, "first": 3.0 + i * 2.0, "told": 1.2, "from": [0, 14], "r": 2.8, "high": 3.0, "flight": 0.6, "hit": 2.0, "anim": "attack"}]}))
	v.each = func(_dt: float) -> void:
		var l := alive(parts)
		if l.is_empty():
			Combat.fell(self, him(), {"id": "split"})
			return
		var sum := 0.0
		for q: Mob in l: sum += q.hp
		hp = clampf(sum, 1.0, hp_max)
	v.after(s + 26.0, func() -> void:      # they flow together where the middle is
		v.mark("circle", {"at": middle(), "r": 5.0, "t": 2.4})
		for q: Mob in alive(parts):
			q.stop_move(true)
			q.passive = true
			q.shoved(on_floor(q.yaw, 1.5), 2.2, 2.5))
	v.after(s + 28.4, func() -> void:
		at = middle()
		for q: Mob in alive(parts):
			helpers.erase(q)
			Mobs.remove(q)
		parts = []
		hides(false, "_split")
		if fig.has("join"): fig.one("join", fig.long("join"))
		Mobs.heard("%s_join" % id, at, 1.4)
		v.fx("_join", {"at": at, "r": 5.0})
		v.hit_circle(at, 5.0, 3.0)
		v.done())
