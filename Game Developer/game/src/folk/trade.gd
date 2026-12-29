class_name Trade
extends RefCounted
## The stalls: what is laid out, buying, selling, buying back; and the stables. Owner: Dale. Who has what: data/shops.json. The board shows Trade.now and calls what stands here; each deed gives why not, or "".

const BACK := 8                      ## so many things he sold can be had again
const MOUNTS := {"mount_moonstag": 60.0, "mount_emberlion": 110.0}      ## the price of a mount in kills of its level (mine: half an hour's money)

static var now := {}                 ## the open stall: {"npc", "title", "words", "sells": [{"item", "cost", "why", "mount"?}], "back": [{"item", "n", "cost"}]}
static var back: Array = []

static func start() -> void:
	now = {}
	back = []

static func _t(k: String, other: float) -> float: return float(Data.table("shops").get(k, other))
static func cost(item: Dictionary) -> int: return maxi(1, ceili(float(item.get("worth", 1)) * _t("_times", 4.0)))
static func price(item: Dictionary) -> int: return maxi(0, floori(float(item.get("worth", 0)) * _t("_buys", 1.0)))      ## what he is paid for it

static func open(who: String) -> void:
	var r := Folk.who(who)
	var s: Dictionary = Data.table("shops").get(r.get("shop", ""), {})
	now = {"npc": who, "title": s.get("title", r.get("name", "")), "words": s.get("words", ""), "sells": wares(s), "back": back}
	Ui.shop(now)

## What is laid out for him.
static func wares(s: Dictionary) -> Array:
	var o := []
	for id: String in s.get("sells", []): o.append(_ware(Items.make(id)))
	var tier := best(s.get("tiers", []))
	if tier >= 0:
		var cls: String = s.get("for", Sheet.cls)
		if s.get("arms", false):
			for k: String in ["sword", "axe", "mace", "greatsword", "greataxe", "greatmace", "shield"] if Sheet.cls == "warrior" else ["staff", "wand", "orb"]: o.append(_ware(Items.make("%s_%02d" % [k, tier])))
		if s.get("armour", false):
			for k: String in ["head", "shoulders", "chest", "hands", "legs", "feet"]: o.append(_ware(Items.make("%s_%s_%02d" % [cls, k, tier])))
	return o

## The best tier of these that he can wear, else the least; -1: none.
static func best(tiers: Array) -> int:
	var t := -1
	for q: Variant in tiers: if t < 0 or tier_level(int(q)) <= Sheet.level: t = int(q)
	return t
static func tier_level(t: int) -> int: return maxi(1, t * 5)

static func _ware(i: Dictionary) -> Dictionary:
	var why := ""
	if int(i.get("level", 1)) > Sheet.level: why = "From level %d" % int(i.level)
	elif i.get("cls", "") != "" and i.cls != Sheet.cls: why = "Not for your class"
	return {"item": i, "cost": cost(i), "why": why}

static func buy(i: int, n := 1) -> String:
	if now.is_empty() or i < 0 or i >= now.sells.size(): return "It is gone"
	var w: Dictionary = now.sells[i]
	if w.has("mount"): return Mounts.buy(w)
	if Sheet.coins < int(w.cost) * n: return _no("Not enough coins")
	if not Sheet.give(w.item.duplicate(true), n): return _no("Your bags are full")
	Sheet.gain_coins(-int(w.cost) * n)
	Snd.play("ui_buy")
	return ""

static func sell(bag_place: int, n := -1) -> String:
	var p: Dictionary = Sheet.bag[bag_place] if bag_place >= 0 and bag_place < Sheet.bag.size() and Sheet.bag[bag_place] is Dictionary else {}
	if p.is_empty(): return "There is nothing"
	var m: int = int(p.get("n", 1)) if n < 0 else mini(n, int(p.get("n", 1)))
	var each := price(p.item)
	if each <= 0: return _no("Nobody would pay for that")
	var item: Dictionary = p.item.duplicate(true)
	p.n = int(p.get("n", 1)) - m
	if p.n <= 0: Sheet.bag[bag_place] = {}
	Bus.it.lost.emit(item, m)
	Sheet.gain_coins(each * m)
	back.push_front({"item": item, "n": m, "cost": each * m})
	if back.size() > BACK: back.resize(BACK)
	Snd.play("ui_sell")
	return ""

static func buy_back(i: int) -> String:
	if i < 0 or i >= back.size(): return "It is gone"
	var w: Dictionary = back[i]
	if Sheet.coins < int(w.cost): return _no("Not enough coins")
	if not Sheet.give(w.item, int(w.n)): return _no("Your bags are full")
	Sheet.gain_coins(-int(w.cost))
	back.remove_at(i)
	Snd.play("ui_buy")
	return ""

## All the junk at once; gives the coins.
static func sell_junk() -> int:
	var all := 0
	for i in Sheet.bag.size():
		var p: Variant = Sheet.bag[i]
		if p is Dictionary and p and p.item.get("kind", "") == "junk":
			all += price(p.item) * int(p.get("n", 1))
			sell(i)
	return all

static func stable(who: String) -> void:
	var l := []
	for id: String in MOUNTS:
		var m: Dictionary = Mounts.ALL[id]
		var why := "He is yours already" if Mounts.owned.has(id) else "From level %d" % int(m.level) if Sheet.level < int(m.level) else ""
		l.append({"item": {"id": id, "name": m.name, "icon": id, "rarity": m.rarity, "kind": "mount", "level": m.level, "text": m.text, "worth": 0}, "cost": roundi(MOUNTS[id] * Bounties.kill_coins(int(m.level)) / 10.0) * 10, "why": why, "mount": id})
	now = {"npc": who, "title": "The Stables of Aurenhal", "words": "They choose you as well, you know.", "sells": l, "back": []}
	Ui.shop(now)

static func _no(why: String) -> String:
	Bus.it.refused.emit(why)
	return why
