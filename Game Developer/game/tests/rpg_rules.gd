extends SceneTree
## Holds src/rpg/rules.gd against what genres/rpg/rules.mjs answered (data/rpg/answers.json, written by `node game/data/rpg/numbers.mjs`), needs nothing else of the game:
##     Godot --path game --headless --script res://tests/rpg_rules.gd
var bad := 0
var seen := 0

func same(a: Variant, b: Variant) -> bool:
	if (a is float or a is int) and (b is float or b is int): return absf(float(a) - float(b)) <= 1e-9 * maxf(1.0, maxf(absf(a), absf(b)))
	if a is Dictionary and b is Dictionary:
		if a.size() != b.size(): return false
		for k: Variant in a: if not b.has(k) or not same(a[k], b[k]): return false
		return true
	if a is Array and b is Array:
		if a.size() != b.size(): return false
		for i in a.size(): if not same(a[i], b[i]): return false
		return true
	return typeof(a) == typeof(b) and a == b

func want(what: String, is_: Variant, should: Variant) -> void:
	seen += 1
	if same(is_, should): return
	bad += 1
	if bad <= 12: print("!! %s: %s, rules.mjs says %s" % [what, is_, should])

func _init() -> void:
	var A: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/rpg/answers.json"))
	var D := RpgRules.data()
	for q: Dictionary in A.luck:
		var r := RpgRules.Luck.new(int(q.seed))
		for i in q.gives.size(): want("luck %d, draw %d" % [q.seed, i], r.one(), q.gives[i])
	for q: Dictionary in A.rows:
		var l := int(q.level)
		var w := RpgRules.level_row(l)
		for k: String in w: want("level %d, %s" % [l, k], snappedf(w[k], 0.1) if k in ["beast_hit", "gold_kill", "weapon", "armour"] else w[k], q[k])
		want("par attack %d" % l, RpgRules.par_attack(l), q.par_attack)
		want("par health %d" % l, RpgRules.par_health(l), q.par_health)
		want("blows %d" % l, RpgRules.blows(l), q.blows)
		want("skill points %d" % l, RpgRules.skill_points(D, l), q.points)
		want("tier %d" % l, RpgRules.tier_of(D, l).name, q.tier)
	for q: Dictionary in A.heroes:
		var S := RpgRules.hero_stats(D, q, q.buffs)
		for k: String in q.is: want("%s of level %d in %d pieces, %s" % [q.cls, q.level, q.gear.size(), k], S[k], q.is[k])
	for q: Dictionary in A.pieces:
		var p := RpgRules.roll_piece(D, RpgRules.Luck.new(int(q.seed)), q.ask)
		want("piece %d" % q.seed, p, q.is)
		want("its price", RpgRules.piece_price(D, p), q.price)
	for q: Array in A.xp:
		want("xp %d against %d" % [q[0], q[1]], RpgRules.xp_for(q[0], q[1], 100.0), q[2])
		want("above", RpgRules.above(q[0], q[1]), q[3])
		want("through", RpgRules.through(q[0] * 3.7, q[1]), q[4])
	for q: Array in A.beasts:
		var b := RpgRules.beast_stats(D, D.by.beasts[q[0]], q[1])
		want("%s, %s" % [q[0], q[1]], [b.hp, b.hit, b.xp, b.gold, b.drop], q.slice(2))
	for q: Dictionary in A.forge:
		var r := RpgRules.Luck.new(int(q.seed))
		var piece := {"kind": "sword", "slot": "weapon", "level": 5, "rarity": "fine", "plus": 0, "warm": 0.0, "gives": {}}
		for t: Array in q.tries:
			var f := RpgRules.forge(D, r, piece, q.bold and piece.plus >= 3)
			piece = f.piece
			want("forge %d" % q.seed, [f.ok, f.chance, piece.plus, piece.warm], t)
	print("RPG RULES: %d compared, %d differ%s" % [seen, bad, "" if bad else ": the two are the same"])
	quit(1 if bad else 0)
