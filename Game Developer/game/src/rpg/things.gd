class_name RpgThings
## A piece, a gem, a flask, a skill as the interface wants it: one row for UiCells and its card (src/ui/card.gd). The words on every board come from here, so that a thing reads the same wherever it lies.

const ICON := {"sword": "sword", "axe": "axe", "spear": "spear", "bow": "bow", "staff": "club", "mace": "mace", "shield": "shield", "quiver": "quiver", "charm": "tooth", "mail": "mail", "jerkin": "padded_coat", "robe": "tunic",
	"helm": "helm", "gloves": "gloves", "boots": "boots", "ring": "ring", "amulet": "necklace"}
const SLOT_ICON := {"weapon": "sword", "off": "shield", "body": "mail", "head": "helm", "hands": "gloves", "feet": "boots", "ring": "ring", "amulet": "necklace"}
const FLASK := {"health": ["Red flask", "potion_red"], "mana": ["Blue flask", "potion_blue"], "recall": ["Recall flask", "potion_green"]}
const STAT := {"might": "Might", "grace": "Grace", "mind": "Mind", "vigour": "Vigour"}

## The colour of a rarity by the theme's own name for it; a named one has its own.
static func rare(k: String) -> String: return {"epic": "great", "named": "crit"}.get(k, k)
static func hue(sheet: RpgSheet, p: Dictionary) -> Color: return Color(str(sheet.D.items.rarities[p.rarity].colour))

## A weapon or a shield is pictured as the very one he carries (data/rpg/pictures.py makes them).
static func icon(_sheet: RpgSheet, p: Dictionary) -> String:
	var own := "arm_" + RpgKit.shape_of(p)
	if UiLook.icon(own): return own
	if p.kind == "helm" and p.level < 10: return "iron_cap"
	if p.kind == "boots" and p.level < 5: return "shoes"
	if p.kind == "shield" and p.level >= 15: return "painted_shield"
	return ICON.get(p.kind, "sack")

## o: price (what it costs or brings), foot (what a press does), dim, plain (no comparing: he wears it)
static func piece(sheet: RpgSheet, p: Dictionary, o := {}) -> Dictionary:
	var lines := []
	var worn: Variant = sheet.d.gear.get(p.slot)
	var compare: bool = not o.get("plain", false) and not is_same(worn, p)
	for q: Array in sheet.plain(p):
		var was := 0.0
		if worn != null: for w: Array in sheet.plain(worn): if w[0] == q[0]: was = w[1]
		var d: float = q[1] - was
		lines.append(["%s %s%s" % [q[0], _n(q[1]), "  (%s%s)" % ["+" if d >= 0.0 else "", _n(d)] if compare and absf(d) >= 0.05 else ""], "ink" if not compare or absf(d) < 0.05 else ("good" if d > 0.0 else "bad")])
	var K: Dictionary = sheet.D.by.kinds[p.kind]
	for k: String in ["attack", "mana"]: if K.has(k): lines.append([RpgSheet.say({k: K[k]})[0], "ink"])
	for t in RpgSheet.say(p.gives): lines.append([t, "fine"])
	var holes := RpgTrade.sockets(sheet, p)
	for i in holes:
		var G: Array = p.get("gems", [])
		lines.append([RpgSheet.say({sheet.D.by.gems[G[i][0]].gives: sheet.D.by.gems[G[i][0]].steps[int(G[i][1])]})[0] + " (stone)", "accent"] if i < G.size() else ["An empty socket", "ink_soft"])
	if p.has("named") and p.named in RpgNamed.WORKS: lines.append([_up(sheet.D.by.named[p.named].power), "crit"])
	if p.warm > 0.0: lines.append(["Still warm: +%d %% at the forge" % roundi(p.warm * 100.0), "accent"])
	var no := sheet.unfit(p)
	if no: lines.append([_up("yours " + no if no.begins_with("at level") else ("asks for " + no if not no.begins_with("not") else no)), "ink_soft"])
	elif compare:
		var b := sheet.better(p)
		lines.append(["%d %% better than what you wear" % roundi(b * 100.0) if b >= 0.005 else ("%d %% worse than what you wear" % roundi(-b * 100.0) if b <= -0.005 else "As good as what you wear"), "good" if b >= 0.005 else ("bad" if b <= -0.005 else "ink_soft")])
	var sort := "%s, %s" % [p.rarity, K.name.to_lower()]
	return {"name": sheet.title(p), "rare": rare(p.rarity), "icon": icon(sheet, p), "level": int(p.level), "sort": _up(sort), "lines": lines, "piece": p}.merged(o, true)

static func better_mark(sheet: RpgSheet, p: Dictionary) -> int:
	if sheet.unfit(p): return 0
	var b := sheet.better(p)
	return 1 if b > 0.005 else (-1 if b < -0.005 else 0)

static func gem(sheet: RpgSheet, id: String, step: int, n := 1) -> Dictionary:
	var G: Dictionary = sheet.D.by.gems[id]
	return {"name": "%s, step %d" % [G.name, step + 1], "icon": "gem", "rare": ["fine", "fine", "rare", "rare", "great", "crit"][mini(step, 5)], "n": n, "sort": "For a socket", "lines": [[RpgSheet.say({G.gives: G.steps[step]})[0], "fine"]], "gem": id, "step": step}
static func flask(sheet: RpgSheet, of: String, n: int) -> Dictionary:
	var P: Dictionary = sheet.D.items.potions[of]
	var w := "Takes you to the last town, in %d s" % sheet.D.zones.rules.recall_seconds if of == "recall" else "%d %% of your %s in %d s" % [roundi(P.get("heals", P.get("fills", 0.0)) * 100.0), of, P.over]
	return {"name": FLASK[of][0], "icon": FLASK[of][1], "n": n, "sort": "Flask", "lines": [[w, "good"]], "flask": of}
static func stones(n: int) -> Dictionary: return {"name": "Forging stone", "icon": "ore", "n": n, "sort": "For the forge", "words": "The smith strikes them into a piece."}

static func skill(sheet: RpgSheet, id: String, look: Dictionary) -> Dictionary:
	var s: Dictionary = sheet.D.by.skills[id]
	var r := sheet.rank(id)
	var up := RpgRules.rank_up(sheet.D, maxi(1, r))
	var lines := []
	for t in skill_does(s, up): lines.append([t, "ink"])
	var row := []
	if s.has("mana"): row.append("%d mana" % s.mana)
	if s.get("wait", 0.0) > 0.0: row.append("again after %s s" % _n(s.wait))
	if row: lines.append([", ".join(PackedStringArray(row)), "ink_soft"])
	if r > 0 and r < sheet.D.skills.ranks: lines.append(["Next rank: " + ", ".join(PackedStringArray(skill_does(s, RpgRules.rank_up(sheet.D, r + 1)))), "fine"])
	var no := sheet.lacks(id)
	if no and r == 0: lines.append([_up(no), "bad" if no.begins_with("no point") else "ink_soft"])
	return {"name": s.name, "icon": look.icon, "hue": "", "sort": "%s, %s" % [_up(s.branch), "always on" if s.kind == "passive" else s.kind], "lines": lines, "words": s.text, "skill": id, "dim": r == 0}

## What it does, in few words: ["176 % of your damage", "to 4 foes", "dazes 1.2 s"]
static func skill_does(s: Dictionary, up: float) -> Array:
	var o := []
	if s.has("power"): o.append("%d %% of your damage%s" % [roundi(s.power * up * 100.0), " a second for %d s" % s.secs if s.kind == "dot" else (" a second, for %s" % _time(s.secs) if s.kind == "call" else "")])
	if s.get("targets", 1) > 1: o.append("up to %d foes%s" % [s.targets, " within %s m" % _n(s.radius) if s.has("radius") else ""])
	if s.has("share"): o.append("heals %d %% of your health" % roundi(s.share * up * 100.0))
	if s.has("stun"): o.append("dazes for %s s" % _n(s.stun))
	if s.has("slow"): o.append("slows by %d %%" % roundi(s.slow * 100.0))
	if s.has("gives"):
		var l := RpgSheet.say(s.gives, up)
		if s.kind in ["buff", "sweep"]: l[-1] += " for %s" % _time(s.secs)
		o.append_array(l)
	return o

static func _time(s: float) -> String: return "%d s" % s if s < 100.0 else "%d min" % roundi(s / 60.0)
static func _n(v: float) -> String: return str(roundi(v)) if absf(v) >= 20.0 or absf(v - roundf(v)) < 0.05 else "%.1f" % v
static func _up(s: String) -> String: return s.left(1).to_upper() + s.substr(1)
