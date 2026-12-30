# People: the models they need, and what the parts agree on

By Dale, 2026-12-30. Who stands where and says what: `game/data/npcs.json`. Every person has a stand-in already (the starter's people, dyed), so nothing waits.

## 1. Models for Percy, AD: `game/models/folk/<id>.glb`

On the hero's bones, laid out as `hero.glb` (it goes through `models/import.gd`), about 10k triangles. Movements `idle talk work sit walk`; whatever is left out is taken from the starter's `people.glb` (it has 37), so **meshes on the hero's bones alone will do**.
One mesh named `dye`: the cloth that may be dyed, painted nearly white; `tint` in `npcs.json` colours it, so that two of one model are not brothers. Dwarves, children and the old may be the same bodies made smaller (`tall`), with a head of their own.

| In order | Ids | Used by |
| --- | --- | --- |
| 1. The first valley | `forester_m forester_f herb_woman innkeeper_f merchant_m merchant_f warrior_m mage_f child_m child_f smith_f miller beekeeper elder_m villager_m_1 villager_f_1` | Hearthglade, Millbrook; seven of them stand in every hub |
| 2. The city | `regent archmage city_guard city_guard_f warrior_f mage_m smith_m innkeeper_m villager_m_2 villager_m_3 villager_f_2 villager_f_3 noble_m noble_f scholar gardener stable_f bard` | Aurenhal (44 people) |
| 3. The woods and the mountains | `lantern_m lantern_f tree_speaker`, `dwarf_m dwarf_f dwarf_smith dwarf_lady` | Lanternroot, Anvilrest |
| 4. The sand and the marsh | `desert_f desert_trader desert_guard`, `marsh_m marsh_f marsh_elder` | Saffra, Stiltmere |
| 5. The ice, the coast, the night | `north_m north_f north_chief elder_f`, `sailor_m sailor_f lightkeeper`, `lastlight_m lastlight_f ghost` (pale, one sees through him) | Emberhall, Gull's Rest, Last Light |

One trait each that is seen at thirty metres: `herb_woman` flowers in her apron, `miller` white with flour, `beekeeper` a hat with a veil, `tree_speaker` moss on his shoulders and a bird's nest in his hat, `archmage` a hat with a slow star, `regent` white and turquoise without a crown, `lightkeeper` a yellow coat, `north_chief` a cloak of white fur, `mage_f/m` a staff, `warrior_f/m` a sword at the hip.

**Things** (`props/`): `waystone` (a standing crystal over a ring of rune stones, 3.2 high, its middle hovers: a mesh `core`), `chest` (0.9 x 0.6 x 0.7, the lid a mesh `lid` with its hinge at its origin), `herb_1 herb_2 herb_3` (a plant that shines a little, 0.5 high), `notice_board`, and what quests let one pick up, 0.3 to 0.6 high: `quest/dewcup quest/ringcap quest/singing_shard quest/spice_box quest/clay_tablet quest/green_wisp quest/song_page quest/false_light quest/powder_keg`.
**Mounts** (`mounts/`): `mount_moonstag mount_emberlion mount_starwyrm`, movements `idle walk run jump`, a node `seat` where he sits.
**Icons**: `quest_<id>` for all 51 things in `game/data/quests.json` under `things` (all there, Percy, AD); `mount_moonstag mount_emberlion mount_starwyrm`, `homeward_charm`.

## 2. Who draws and places what (Chuck, Ross)

- **Chuck** moves people by `x z yaw` in `npcs.json`, or better names their places in `world/places/<hub>.json`: `"spots": {"inn": {"x", "z", "yaw", "y"}, "trainer_warrior": {...}}`. `y` is the height over the sea, only where one stands on a deck or a floor. A person whose `spot` is named there stands there; two with one spot stand side by side. The waystone's spot is `waystone`.
- The game draws waystones, chests, herbs and quest things by itself: leave a level round of 4 m for the waystone, near the road.
- **Ross**, `spots.json`: kind `waystone` (id = the hub), `sunken` (`y` the bottom, `depth`, `face` the water's height, `yaw`; ids `sunken_<zone>_1` ...), `chest` (6 a zone, ids `chest_<zone>_1` ...: found by looking, one near each lair), `herb` (14 a zone, ids `herb_<zone>_1` ...). Until then they are strewn by rule under the same ids.

## 3. For the boards (Glenn)

Nothing below needs a board to exist: without `quest` or `trainer` in `Ui.it.boards` all of it goes through `Ui.talk`.

| Board | What it is handed | What it calls |
| --- | --- | --- |
| `Ui.talk` | `{"who", "words", "text", "npc", "choices": [[words, Callable, kind]]}`; kind: `quest_open quest_ready quest_taken train sell inn stable bounty bye`; a choice may give back the next talk | the choice |
| `Ui.open("quest", ...)` | `{"id", "how": "offer" / "under_way" / "reward", "npc", "who", "next": Callable}`; `Quests.card(id)` -> `{"id", "name", "level", "zone", "say" (the words for how it stands), "tasks": [{"words", "have", "n", "done"}], "xp", "coins", "pick": [items], "gift": [[item, n]], "with": [items], "state", "bounty"}` | `Quests.take(id)`, `Quests.finish(id, pick)`, then `what.next.call()`, which opens what comes next or shuts |
| `Ui.shop` | `{"npc", "title", "words", "sells": [{"item", "cost", "mount"?, "why" (he may not yet)}], "back": [{"item", "n", "cost"}]}` = `Trade.now` | `Trade.buy(i, n)`, `Trade.sell(bag place, n)`, `Trade.buy_back(i)` give why not, or ""; `Trade.price(item)` what is paid |
| `Ui.open("craft", ...)` | `{"who": "smith" "tailor" "scribe", "npc"}` | `Craft.list(who, Sheet.cls)`, `Craft.make(id)` |
| `Ui.open("trainer", ...)` | `{"npc", "title", "words", "cls", "level"}` | `Sheet.can_learn(level)`, `Sheet.learn(id, rank)` |
| the map, travelling | `Ui.open("map", {"travel": true})`; `Folk.waystones()` | `Folk.travel(id)` |
| fallen | `Folk.rises()` -> `{"id", "name", "in": seconds}` | `Folk.rise()`; he rises by himself after 8 s |

- **Over heads**: `Folk.list`: `{"id", "name", "words", "at", "tall", "yaw", "node", "mark": "!" / "?" / "", "dim": bool (grey: its level is to come, or it is not done yet), "line": what he says in passing, or ""}`. Until there is a `src/ui/plates.gd` I set `Ui.plate` myself; from then on I stop by myself.
- **E**: `Folk.near()` -> `{"id", "kind": "person waystone chest thing herb mount", "name", "do": "Talk to Maela Fern"}`; `Folk.speak(id)`. Folk sets `Ui.prompt` and reads `hands.use` itself when nobody else took it.
- **Maps**: `Quests.marks()`; **the tracker**: `Quests.log` with `Quests.card(id).tasks`; `Quests.track(id, on)`.
- **The bar**: `"mount:<id>"` calls `Folk.mount(id)`, H `Folk.home()`; `Folk.charm()` -> `{"left", "of", "hub"}`.
- Pointing at people: `Folk.under(from, dir)` -> an entry of `Folk.list`, or {}.

## 4. For the hero and the fight (Neil)

- **Riding**: until there is something better I set `hero.fixed` each frame and move him myself (`src/folk/mounts.gd`); clips `ride_idle ride_run`, else `sit`. Whoever uses an ability calls `Folk.mount()` when `Folk.riding()` is not "".
- **Falling**: `Bus.felled` of the hero; I raise him with `hero.rise(at)` at the nearest waystone he knows and tell `Bus.rose`. Nothing else should.
- **Casts that are no ability** (Homeward Charm 5 s, mounting 1.2 s, opening): I set `Combat.hero.cast` and tell `Bus.cast_began/_done/_broken` myself (`src/folk/casting.gd`); a `Combat.cast_free(id, secs, done) -> bool` would replace it.

## 5. For the rules (Norm)

- Quest xp is a share of `Rules.xp_to(quest level)`, together some 42 % of each level. Quest things never go into the bag; they are in `quests.json`.
- Rewards by `Items.make`: `sword_04`, `warrior_chest_04`, `trk_...`; stalls ask for `food_1 .. food_6`, `drink_1 .. drink_6`, `potion_health_1 .. _6`, `potion_mana_1 .. _6`. A stall asks four times `worth`, and pays `worth`.
- These trinkets come from quests: `trk_lucky_clover trk_sprite_dust trk_horseshoe trk_scarab_brooch trk_thunder_drum trk_giants_belt_buckle trk_ember_bottle trk_frozen_tear trk_old_medal`.

## 6. Effects the people ask for (for Stan)

Asked for already, so a recipe of that name in `book_world.gd` is seen at once; until then the plain ones stand in, and my own soft light (`src/folk/glow.gd`).
`waystone_touch` {at}: the stone wakes and knows him. `waystone_go` {at, unit}, `waystone_come` {at, unit}: light takes him, light gives him back (0.75 s each; the curtain is dark in between). `homeward_cast` {unit, t 5 s}: the charm warms in his hands.
`mount_up` {at, unit, tint}: the mount steps out of light. `chest_open` {at}. `herb_heal` {at, unit}.
