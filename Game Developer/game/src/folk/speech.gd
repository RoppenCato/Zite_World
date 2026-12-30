class_name Speech
extends RefCounted
## What is said when he speaks with somebody, and what he may choose: quests first, then what that one has to offer. Owner: Dale. The words: data/npcs.json and data/quests.json.
## A quest and a trainer have boards of their own ("quest", "trainer") as soon as the glass has them; until then all of it is a talk.

static var _put_off := {}            ## quests he has said "not now" to this evening: not pressed on him again

static func open(who: String) -> void:
	var said := Quests.spoken(who)
	if said: return show({"text": said, "choices": ([["Something else", _talk.bind(who), ""]] if _menu(who).choices.size() > 1 else []) + [["Farewell", bye, "bye"]]}, who)
	for q: Array in _quests(who): if q[1] == "ready" or q[1] == "open" and not _put_off.has(q[0]): return quest(who, q[0])
	_talk(who)

static func _quests(who: String) -> Array:
	return Quests.of(who)

static func show(t: Dictionary, who: String) -> void:
	var r := Folk.who(who)
	Ui.talk({"who": r.get("name", ""), "words": r.get("words", ""), "npc": who, "text": t.text, "choices": t.choices})

static func bye() -> void: Ui.shut()

## All he has to offer.
static func _talk(who: String) -> void: show(_menu(who), who)

static func _menu(who: String) -> Dictionary:
	var r := Folk.who(who)
	var c := []
	for q: Array in _quests(who):
		if q[1] == "soon": continue
		c.append([Quests.row(q[0]).name, quest.bind(who, q[0]), "quest_" + q[1]])
	for d: String in r.does:
		match d:
			"train": if r.cls == Sheet.cls: c.append(["Teach me something", trainer.bind(who), "train"])
			"sell": if Trade.has_for_him(who): c.append(["Show me what you have", Trade.open.bind(who), "sell"])
			"craft":
				c.append(["Can you make me something?", craft.bind(who), "craft"])
				if r.craft == "scribe" and not _scroll_for().is_empty(): c.append(["Read one of my scrolls for me", _reads.bind(who), "craft"])
			"inn": if Stones.bound != r.hub: c.append(["Let this be my home", _bind.bind(who), "inn"])
			"stable": c.append(["I should like to ride", Trade.stable.bind(who), "stable"])
			"bounty": if Sheet.level >= Bounties.FROM: c.append(["What is on the board today?", _board.bind(who), "bounty"])
	if who == "emrys" and DawnScene.has_it(): c.append(["Another name for %s" % Dawnling.says_name(), Ui.open.bind("pet_name"), ""])
	c.append(["Farewell", bye, "bye"])
	var text: String = Folk.people[who].says()
	if "train" in r.does and r.cls != Sheet.cls and randf() < 0.5: text = "You carry a staff the way I carry a cow. Mine is the other kind of teaching." if r.cls == "warrior" else "All that iron! I would have to begin by taking it off you. Mine is the other kind of teaching."
	return {"text": text, "choices": c}

# ---- quests ----

static func quest(who: String, id: String) -> void:
	var s := Quests.state(id)
	var how: String = {"ready": "reward", "taken": "under_way"}.get(s, "offer")
	if how == "reward" and Quests.ender(id) != who: how = "under_way"
	if Ui.it.boards.has("quest"):
		Ui.open("quest", {"id": id, "how": how, "npc": who, "who": Folk.who(who).get("name", ""), "next": after.bind(who, id)})
		return
	var c := Quests.card(id)
	var text: String = c.name + "\n\n" + c.say
	var l := []
	if how == "offer":
		text += "\n" + "".join(c.tasks.map(func(t: Dictionary) -> String: return "\n%s  0/%d" % [t.words, t.n])) + _gives(c)
		l = [["I'll do it", _taken.bind(who, id), "quest_open"], ["Not now", _not_now.bind(who, id), "bye"]]
	elif how == "reward":
		text += _gives(c)
		if c.pick: for i: int in c.pick.size(): l.append(["%s (%s)" % [c.pick[i].name, c.pick[i].get("rarity", "common")], _told.bind(who, id, i), "quest_ready"])
		else: l.append(["Thank you", _told.bind(who, id, -1), "quest_ready"])
	else:
		text += "\n" + "".join(c.tasks.map(func(t: Dictionary) -> String: return "\n%s  %d/%d" % [t.words, t.have, t.n]))
		l = [["I'm on my way", bye, "bye"]]
		if _menu(who).choices.size() > 2: l.push_front(["Something else", _talk.bind(who), "quest_taken"])
	show({"text": text, "choices": l}, who)

static func _gives(c: Dictionary) -> String:
	var l := ["%d experience" % c.xp]
	if c.coins: l.append("%d coins" % c.coins)
	for g: Array in c.gift: l.append(str(g[0].name) + (" x%d" % g[1] if g[1] > 1 else ""))
	return "\n\nYou will get: " + ", ".join(l) + (", and one of: " + " / ".join(c.pick.map(func(i: Dictionary) -> String: return str(i.name))) if c.pick else "")

static func _taken(who: String, id: String) -> void:
	Quests.take(id)
	after(who, id)
static func _told(who: String, id: String, pick: int) -> void:
	Quests.finish(id, pick)
	if Quests.state(id) == "ready": bye()      # the bag was full
	else: after(who, id)
static func _not_now(who: String, id: String) -> void: after(who, id)

## What follows when a quest was taken, told or put off: the next one there is, what else he has, or the end of the talk.
static func after(who: String, id := "") -> void:
	if id and Quests.state(id) == "open": _put_off[id] = true
	for q: Array in _quests(who):
		if q[1] == "ready" or q[0] != id and q[1] == "open" and not _put_off.has(q[0]): return quest(who, q[0])      # also the one just taken, if he had done it already
	if Quests.state(id) == "open" and _menu(who).choices.size() > 2: _talk(who)
	else: bye()

# ---- the others ----

const PIECES := {"smith": "Plate, swords and shields. Bring me what it's made of, and it'll be yours before the iron is cold.", "tailor": "Robes and bags. You bring the stuff, I bring the needle.", "scribe": "Staves, wands and orbs. It's only writing, on something harder than paper."}

## What a smith, a tailor or a scribe makes for him: the board "craft" once the glass has it, until then a talk.
static func craft(who: String) -> void:
	var r := Folk.who(who)
	if Ui.it.boards.has("craft"):
		Ui.open("craft", {"who": r.craft, "npc": who})
		return
	var l := []
	var L := Craft.list(r.craft, Sheet.cls).filter(func(q: Dictionary) -> bool: return Craft.at_level(q.id) <= maxi(Sheet.level, 5))
	L.reverse()      # what is of his level first
	L.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.why == "" and b.why != "")
	for q: Dictionary in L.slice(0, 7):
		l.append(["%s  (%s, %d coins)" % [q.item.name, ", ".join(q.needs.map(func(n: Dictionary) -> String: return "%s %d/%d" % [Items.make(n.id).name, mini(n.have, n.n), n.n])), q.coins], _makes.bind(who, q.id), "craft"])
	l.append(["Farewell", bye, "bye"])
	show({"text": PIECES[r.craft] if L else "Nothing of mine is any use to you, I'm sorry to say. Come in out of the wind all the same.", "choices": l}, who)

static func _makes(who: String, id: String) -> void:
	var why := Craft.make(id)
	if why: Bus.it.refused.emit(why)
	craft(who)

## The first scroll in his bag that goes on something he wears, and on what: [place, slot], or []. Gloves first: that is how one learns it.
static func _scroll_for() -> Array:
	for i in Sheet.bag.size():
		var p: Dictionary = Sheet.bag[i]
		if p.is_empty() or p.item.kind != "scroll": continue
		for s: String in ["hands", "weapon", "chest", "legs", "head", "shoulders", "feet", "offhand"]:
			if Sheet.gear.get(s, {}) and Sheet.scroll_fits(p.item, Sheet.gear[s]) == "": return [i, s]
	return []

static func _reads(who: String) -> void:
	var w := _scroll_for()
	if w.is_empty(): return _talk(who)
	var what: String = Sheet.bag[w[0]].item.name
	var on: String = Sheet.gear[w[1]].name
	var o := Sheet.scroll(w[0], {"gear": w[1]})
	if o.why: Bus.it.refused.emit(o.why)
	show({"text": ("Hold still.\nThere! %s, and it stayed. Look at your %s." if o.took else "Hold still.\nOh. Pff. %s didn't stay. Your %s took no harm, only the place for it is gone.") % [what, on],
		"choices": ([["Another one", _reads.bind(who), "craft"]] if _scroll_for() else []) + [["Something else", _talk.bind(who), ""], ["Thank you", bye, "bye"]]}, who)

static func _board(who: String) -> void:
	var l := []
	for id: String in Bounties.list(Folk.who(who).hub): l.append(["%s  (%d)" % [Quests.row(id).name, int(Quests.row(id).level)], quest.bind(who, id), "quest_open"])
	var t: String = "Names on the left, coins on the right. Pick one. When it's crossed out I put up another." if l else "Nothing today! Enjoy it. It never lasts."
	l.append(["Something else", _talk.bind(who), "bye"])
	show({"text": t, "choices": l}, who)

static func _bind(who: String) -> void:
	Stones.bind(Folk.who(who).hub)
	show({"text": "Then it's settled. Your bed is that one, and your charm will know the way.", "choices": [["Thank you", bye, "bye"], ["Something else", _talk.bind(who), ""]]}, who)

static func trainer(who: String) -> void:
	var r := Folk.who(who)
	if Ui.it.boards.has("trainer"):
		Ui.open("trainer", {"npc": who, "title": r.name, "words": r.words, "cls": r.cls, "level": int(r.upto)})
		return
	var l := []
	for q: Dictionary in Sheet.can_learn(int(r.upto)):
		if q.get("ok", false) and l.size() < 8: l.append(["%s, rank %d  (%d coins)" % [Rules.ability(q.id).get("name", q.id), q.rank, q.cost], _learn.bind(who, q.id, int(q.rank)), "train"])
	var t: String = "This is what I can teach you today." if l else "You know all that I can teach you, as you are now. Come back when you've grown."
	l.append(["Farewell", bye, "bye"])
	show({"text": t, "choices": l}, who)

static func _learn(who: String, id: String, rank: int) -> void:
	var why := Sheet.learn(id, rank)
	if why: Bus.it.refused.emit(why)
	trainer(who)
