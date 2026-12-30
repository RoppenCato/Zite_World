# Robin's additions of 2026-12-30: what is made, by whom, and what the parts promise each other

His words stand in `..\..\Zite World-brief.md`, "His additions". What is marked (Robin) is his; all else here is mine (Roland, GD) and he may turn it round after playing. Beside this page hold `contracts.md` and `design.md`.
Everybody: build against the promises below, with a stand-in where the other's part is not there yet. Whoever owns a promise lands its empty shape first, within the first half hour, and fills it afterwards.

## 1. What falls

- **Weapons, armour, trinkets and bags fly out of the body** in an arc, turn in the air, land beside it and lie there with a light in the colour of their rarity (Robin). The rarer, the higher the arc, the taller the light, the longer the sound. A piece shows itself: the weapon's own model, the armour's own piece; its name stands over it in its colour.
- **Everything else** (materials, quest things, potions, coins) is taken from the body as now (Robin).
- He takes a piece by walking onto it, by F, or by a click. Bag full: it stays, and says so. Rare and better never get lost: when he goes 80 m away they go into his bag if there is room, else they lie on.
- **A boss gives rare or better, always** (Robin): each piece of a boss is rare at least; they burst out in a ring, one after the other.
- **Each kind leans** to two or three things (boars: hands and feet; goblins: weapons and head): six of ten pieces it drops are of those. So one can go out for gloves, and the Book has something to say. What he lacks (`Loot.instead`) still comes first.

`Loot.roll` as before. New: `Loot.of(mob_id) -> {"level": [a, b], "leans": ["warrior_hands", ...], "gear": [ids of what may fall], "odds": {"common": 58.0, ...}, "chance": 0.11, "things": [{"id", "share"}], "own": [ids only this one has: trinket, bag, mount]}` (Norm).
`Drops.lay(at: Vector3, items: Array, boss := false)`, `Drops.tick(dt)`, `Drops.near() -> Dictionary` (Neil, `src/combat/drops.gd`). Curt's `mob.gift` keeps only what stays on the body.
Effects `drop_fly {from, to, t, rarity}`, `loot_glow {at, rarity}` as it is, now on the piece, `drop_taken {at, rarity}` (Stan). Sounds `drop_common ... drop_legendary` as it leaves the body, `drop_land`, `loot_<rarity>` as it is taken (Melvin, SD).

## 2. Materials, the smith, the tailor, the scribe

- No professions (Robin). **Smith**: plate, sword, greatsword, shield. **Tailor**: robes and bags. **Scribe**: scrolls to buy; staff, wand and orb to have made. In every town from Millbrook on; the smith is the one who sells arms there.
- What was "junk" is now a **material**: the card says who wants it ("For the tailor") and what it sells for. Quest things stay as they are.
- **Made pieces are green, always, and look like nothing one finds** (Robin): work of hands. Tiers 1 to 12, all six pieces for both classes, and the six weapons above. Ids `made_<id of the found one>`: `made_warrior_hands_04`, `made_sword_04`, `made_staff_04`. Joint names below; as strong as an uncommon one of its tier, no luck in it, the same each time.
- **A recipe** is two or three materials of those who live at its level, and coins: hands or feet about 10 fells' worth, a chest or a two-hander about 20. He sees what he has of each, who drops it (a click opens the Book there) and the finished piece on himself beside it.

| Tier | Level | Smith: "... of the" | Tailor: "... of the" |
| --- | --- | --- | --- |
| 1 | 5 | Millwright | Wheatsheaf |
| 2 | 10 | Lantern Watch | Lantern Silk |
| 3 | 15 | Old Bark | Mushroom Felt |
| 4 | 20 | Dwarf Forge | Mountain Wool |
| 5 | 25 | Caravan | Palm Silk |
| 6 | 30 | Oasis Guard | Carpet Weaver |
| 7 | 35 | Stilt Walker | Reed Thread |
| 8 | 40 | Hearthfire | Reindeer Down |
| 9 | 45 | Long Winter | Glacier Wool |
| 10 | 50 | Shipwright | Sailcloth |
| 11 | 55 | Last Lamp | Star Thread |
| 12 | 60 | Zite Hammer | Zite Loom |

`Craft.list(who: "smith"|"tailor"|"scribe", cls) -> [{"id", "item", "needs": [{"id", "n", "have"}], "coins", "why": ""}]`, `Craft.make(id) -> String` (why not, or ""), data in `data/recipes.json` (Norm, `src/rules/craft.gd`). The person's deed `"craft": "smith"` in `npcs.json` (Dale) opens `Ui.open("craft", {"who", "npc"})` (Glenn). `Bus.crafted(item)`. Sounds `ui_craft_smith ui_craft_tailor ui_craft_scribe` (Melvin, SD).

## 3. Bags

As in his survival game (Robin): **one main bag, large (48 places), and four pegs on the character board** where more bags are hung. Each hung bag is a window of its own at the left of the main one, in line with its rows, no name on it. Hung on with the right button or laid on a peg; taken off when what is in it has room elsewhere ("Empty it first"); changed for a larger one in one move.

| Bag | Places | From |
| --- | --- | --- |
| Flour Sack `bag_1` | 6 | tailor, level 5 |
| Mooncloth Satchel `bag_2` | 8 | tailor, 12 |
| Saddlebag `bag_3` | 10 | tailor, 22 |
| Carpet Bag `bag_4` | 12 | tailor, 32 |
| Sailor's Chest `bag_5` | 14 | tailor, 44 |
| Bag of Stars `bag_6` | 16 | tailor, 56 |
| Gloop's Spare Stomach `bag_gloop` 8, Weaver's Purse `bag_vexweave` 10, Pharaoh's Pocket `bag_ankhamet` 14, Drowned Sea Chest `bag_dreadmoor` 16, Pocket of Night `bag_zithrael` 20 | | those bosses, one in four, by promise the third time |
| `bag_1` to `bag_6` | | now and then from whoever carries bags (goblins, kobolds, humans), one in 250 |

`Sheet.bags: Array` of four: `{}` or the bag's item. `Sheet.bag` stays one row of places: the main 48 first, then each peg's in order; nobody may count on 48 any more, only on `Sheet.bag.size()`. `Sheet.hang(place, peg := -1) -> String`, `Sheet.unhang(peg) -> String`, `Sheet.windows() -> [{"peg": -1, "from": 0, "n": 48}, ...]` (Norm). Old saves open as they were.

A bag is kind "bag", slot "", "places": 8. `hang` with peg -1 takes the first free peg, else changes the smallest bag if the new one is larger; what cannot be done is said and nothing changes. After it `Bus.got.emit({}, 0)` and `Bus.bags_changed`; `Sheet.move` works over all windows (Glenn).

## 4. Scrolls

- **Every weapon and every piece of armour has five places for scrolls** (Robin); shield, wand and orb too, trinkets none. A scroll is laid on a piece (drag, or right click and then the piece): a moment of light, and it takes or it does not.
- **It fails? The place is used up, the piece is never hurt.** Three strengths of each: **sure** (100 %, +1), **bold** (60 %, +2), **mad** (10 %, +6).
- For weapons: Might (harm), Fortune (critical). For armour: Prowess (Strength or Intellect; its ids say `heart`), Vigour (Stamina), Stone (armour), Wind (haste).
- What takes shows in the name, "+4", on the card as five round sockets (gold: took, grey and cracked: failed, open: free), and from +5 on the weapon a faint light of its own.
- A **Clean Page** gives back one place that failed: only from bosses and rare ones.
- All five on a whole suit, bold ones all through, make him 7 to 14 % stronger from level 30 on, 28 % at 10 (the first one shall be felt); mobs are not made harder for it. The price goes with the level of the piece: the scribe sells the size for his town, a scroll serves pieces up to that level.

Ids `scroll_<might|fortune|heart|vigour|stone|wind>_<sure|bold|mad>_<size 1..6>` made by rule, sizes as the potions'; `scroll_clean`. `item.scrolls = {"left": 5, "took": ["heart_bold_3", ...], "lost": 1}`, kept by `Items.thin`. `Sheet.scroll(place_of_scroll, where: {"bag": i} or {"gear": slot}) -> {"why": "", "took": bool}`; `Bus.scrolled(item, took)` (Norm). Effects `scroll_took`, `scroll_lost` (Stan); sounds `scroll_read scroll_took scroll_lost` (Melvin, SD).

A scroll is kind "scroll". `Sheet.scroll_fits(scroll, piece) -> String` (why not, or ""), `Items.scroll_said(scroll_id, piece) -> "+3 Strength"`; no `item.scrolls` means five free. `item.name` stays plain, `Items.title(item)` says "Runesplitter +4" (Glenn).

## 5. Elixirs, and under the water

- **One strong elixir at a time**, half an hour, stays through a save: Strength or Intellect, Stamina, Critical, Haste (`elixir_might elixir_vigour elixir_fortune elixir_wind`, three sizes each: 10, 30, 50), about a twentieth stronger.
- **The odd ones, beside it**, ten minutes: **Gillwater** (breathes under water), **Lightfoot** (runs a fifth faster out of a fight), **Bigly** (a third larger, a deeper step, +5 % health), **Tiny Tea** (half his size, seen from half as far), **Firefly Syrup** (he shines, and fireflies come after him), **Feather Fizz** (falls slowly).
- **He can dive.** In deep water he goes under with Ctrl and up with Space, looks where he swims, and has 12 seconds of breath (a ring of bubbles; no number). Out of breath he rises by himself; nobody drowns. With Gillwater he stays as long as it lasts.
- **Sixteen sunken chests** in lakes and the sea, all within a good dive from straight above, each with a rusty lock of 2.5 s; Gillwater is for looking about at leisure and going along the bottom, with materials, coins and a chance of a rare piece.

`Rules.use_of(id)` as for potions, with `aura` and `lasts` (Norm); the aura has `icon`, `of` and `left` in seconds; swimming under water `src/hero.gd` (Neil); how it looks down there: teal light, rays, bubbles, fish (Keith); where the chests lie (Ross finds the places, Dale's `finds.gd` opens them).

## 6. The little dragon

- **A spell of the magician's, from a quest at 30** (Robin): `m_dragon`, "Call Dawnling". It comes, stays, follows and fights until it is sent off by the same spell or he steps from the game; it is there again when he comes back. No mob goes for it, nothing kills it. The player gives it its name.
- **It takes after him**: its breath is of the school he last cast. Fire burns, frost slows, thunder leaps to a second one. A tenth of his harm at 30, an eighth at 60; ranks at 30, 40, 50, 60 come by themselves.
- **It lives**: flies loops round him on the road, looks at what he looks at, chases a butterfly, sits on his shoulder when he stands for long, sleeps when he sits, turns a somersault at a new level, hides behind him from bosses for a moment.
- **The quest, three steps** (Robin: kill, hand in, light a crystal at an epic place): from Emrys in Saffra, only for magicians.
  1. *Sparks in the Sand*: Sand Spirits have swallowed the sparks of an old light: fell twelve.
  2. *What Dragons Are Made Of*: eight Copper Scales, eight Singing Sand, four Lapis Shells, brought to him.
  3. *The Dawn Stair*: up a long stair round a mesa to its top over the sea of sand, where three small crystals want fire, frost and thunder, each from its own spell, and the great one then lights by itself. The sky goes gold wherever the sun stands, the crystal opens like a flower, and out of it falls something small that has never flown before.
- The Dawn Stair is a real place for everybody, with a view, a waystone's worth of quiet, and a chest.

Model `models/pets/dawnling.glb`, `hatch idle fly breath happy sit sleep somersault` and a node `mouth` (Percy, AD); its mind `src/combat/dawnling.gd` (Curt); `m_dragon` in `abilities.json` with its numbers (Norm); the quest (Dale); the place (Ross the ground, Chuck the rest, Percy, AD the crystals); the scene `dawn_light`, its breath in three schools (Stan); sounds `dawnling_call _breath _happy _hatch _sleep`, music for the scene (Melvin, SD).

## 7. The Book of Beasts

- **Which mob drops what, and where it lives** (Robin), key **J** and a button by the bars. By zone, one spread each: its creatures, its rare one, its bosses, as pictures.
- **A dark shape until he has felled one** (Robin): the same picture as a silhouette of night with a few stars in it, the name told in white (gold once he has felled one; a stranger looked for "skarn" and found nothing while it said "???": Vera), and so is the place, so that he knows where to look.
- **How many he has felled** (Robin) under each; small ribbons at 10, 50, 100 and 500 (nothing but the ribbon).
- One opened: the creature large and turning, level, race, a line about it, **where** (its area; "Show on the map" opens the map there with its places marked), **what it drops**: its pieces for his class with the odds of each colour, its materials with who can use them, its own things. A thing's card opens on it.
- **The other way round:** a search. Type "gloves" or "20", or open it from a recipe or a card, and it shows who drops that.

`Sheet.felled: {mob_id: n}` counted out of `Bus.felled`, saved (Norm). `Zones.homes(mob_id) -> [{"area", "zone", "at": Vector2, "r"}]` (Roland, GD). Board `src/ui/beasts.gd`, `Ui.open("beasts", {"mob": id} or {"item": id})` (Vera).

## 8. Weather

There already: rain, storm, snow, sand, mist, by lot in each zone. Now (Robin: "There should be weather effects"): every kind seen, heard and felt from where the player stands, rings on water, wet stone, footprints of splashes, gusts through grass and trees; and one of its own for each land (mine): **petal wind** (Sunblossom), **spore light** (Moonwhisper), **ash of stars** (Evernight: slow falling stars), **heat** that shimmers (Golden Sands), **diamond dust** (Frostfang), **a rainbow** after rain. Clear weather stays the most common. Never hides a foe, never costs a tick of health.

`Weather.KINDS`, `data/moods.json` (Keith); beds `weather_<kind>` (Melvin, SD).

## 9. Who, and in which order

| Who | First | Then |
| --- | --- | --- |
| **Norm** | the empty shapes of 1, 2, 3, 4, 5, 6, 7 on trunk | their numbers and tests; the trees after that |
| **Neil** | drops on the ground | diving |
| **Glenn** | bags and pegs | scrolls on a piece, the craft board, what elixirs he has on |
| **Vera** | the Book of Beasts | |
| **Dale** | elixirs, scribes, tailors and smiths in the towns | the dragon's quest, sunken chests |
| **Curt** | the dragon's mind | leans of each kind together with Norm |
| **Stan** | drops and scrolls | the dawn scene, the breath |
| **Keith** | weather | under the water |
| **Ross**, **Chuck** | the Dawn Stair | places for the sellers' stalls (Chuck), for the sunken chests (Ross) |
| **Percy, AD** | the dawnling and the crystals | made gear: looks by hand, by tier; icons of bags, scrolls, elixirs, made pieces |
| **Melvin, SD** | the drops' five sounds | the rest of the ids above |
| **Roland, GD** | `Zones.homes`, the test handles, putting together | the whole test round again |

**Done when:** each of Robin's ten lines can be tried from `Try.bat` within a minute, and has a test.
