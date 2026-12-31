# Zite World: the brief

Robin's decisions on the game, each with his name and the date. The studios read this first every session. What the Game Developer chose while Robin was away stands here too, marked "(mine, date)", until he says
yes or something else. The whole design with every name, id and number: `Game Developer\docs\design.md`. Started 2026-12-30 from Baldr (`C:\dev\Baldr`).

## In one line

"singleplayer classic mmorpg style game" called Zite World. "The goal is to go out in the world to kill different mobs and bosses (no instances, everything is in the world), with droprate, simple style quests." (Robin, 2026-12-30)

## Where it is played

- "It should be a Godot game on PC, not browser." (Robin, 2026-12-30) Keyboard and mouse. Judged at 3440 by 1440 and 1600 by 900 (mine, from his other games).

## The heart of it

- "The goal is to enjoy the grind and for the combat to be fun and engaging. Numbers go up!" (Robin, 2026-12-30)

## How it plays (all Robin, 2026-12-30, unless marked)

- **Levels:** max level 60. One talent point every level. Talents can be unlearned freely.
- **Weapons and armour:** new ones every 5 levels, each with a level requirement. Names are set, so one knows what the level 20 sword is called; armour of a level shares a joint name ("gloves of ...").
- **Rarity:** common, uncommon, rare, epic, legendary, by chance; better stats for each. Weapons of epic and up have a chance of an elemental effect that shows and stands in the name ("Flaming", "Frozen" ...).
- **Two trinket slots.** Raw stats, on use, and some that change abilities or how one plays.
- **Fighting** is World of Warcraft style with the 3D Godot fighting of the template.
- **Warrior:** swords, axes, maces; charges into mobs (short cooldown); a swing timer by weapon speed; instant attacks; rage that builds up.
- **Magician:** Fire burns (dots), Frost slows (aoe), Thunder crits and jumps (build up and release). Fireball, Frostbolt and Thunderbolt are the basic attacks. Mana, tab-target, cast bar.
- **Talent trees:** three specs a class that change how it is played.
- **Trainers** in a city teach skills and new ranks, about every 5 levels but not exactly; the key powerful ones at 10, 20, 30, 40, 50, 60.
- **Spellbook** from which spells are dragged to the bar.
- **The world** is open and all connected, different zones, no instances. Mobs and bosses have fixed levels, races and a place where they make sense. Bosses have lairs that are harder to get to.
- **A big city** in the middle of the world, reached around level 20. One starts in a small lush forest, in a camp with people who live in those woods, among simple easy mobs.
- **Eight zones** after Robin's list, "feel free to make changes on your own or better my ideas": Sunblossom Valley 1-7, Moonwhisper Woods 8-15, Dragonspine Mountains 16-23, Golden Sands 24-31, Mistveil Marshes 32-39,
  Frostfang Peaks 40-47, Stormbreaker Coast 48-54, Evernight Kingdom 55-60.

## His additions (all Robin, 2026-12-30, his words)

- "Weapons and armor should drop from the mobs with a flashy glow thats their rarity. So that you get surprised and happy when it happens. Maybe even add a little sound to it as well."
- "Other drops like "etc", for quests, crafting etc can just be looted like normal"
- "Bosses should always drop a good item (rare+)"
- "There needs to be shops in the cities/villagees so there are things to do/buy": "health/mana potions, elixirs increasing stats/water breathing/other stuff", "Basic common weapons and armor of appropriate level of the city", "Class trainer".
- "Mage should have a magical little dragon pet as a spell, a small dragon that follows her and attacks enemies. This should come from a quest at level 30, requiring you to kill some enemies, hand in some etc ddrops from other enemies and light some crystal at an epic location to spawn and befriend the dragon."
- "Instead of having professions, we will have blacksmith/Tailor etc in the cities. They can craft items for you if you bring the right materials. These items should be uncommon (green) quality and look different from the other gear you find. That way if you havent gotten "those lvl 20 gloves" you can craft a pair."
- "There needs to be some way to tell which mobs/bosses drop what, and where they are in the world/map. Some interface for that. Kinda like AtlasLoot in world of warcraft but more clean "and magical", with pictures of the mobs and bosses. But the pictures should be a dark silluette until you killed at least one of them. Here you can also show how many you have killed."
- "Inventory can be bags like in my survival game. So that better bags can be crafted at the tailor and/or found on mobs/bosses. The "main bag" should be quite big tho."
- "There should be weather effects"
- "There should be scrolls like in Maple story. These should be purchased from vendors in cities. So weapons and armors needs to have slots for scrolling also, maybe like 5 for each."

## The look and the sound

- "There should be focus on making the world and effects look beautiful." "Magic spells and skills should look fancy and flashy." "Lighting and color should look beautiful." (Robin, 2026-12-30)
- "It should not look like my 3D survival game. It should be magic and wonderous." (Robin, 2026-12-30) His seven concept pictures lie in the root folder on his computer only: other people's art, never in the public repo, never copied, only for the feeling.
- "You can find concept art in the folder to decide your art direction. You dont have to ask me once you have decided." (Robin, 2026-12-30): so no rounds of three to pick from in this first build; the studios decide and show.
- "You will need to make a lot of new art, music and sounds." (Robin, 2026-12-30)
- The art direction chosen (mine, 2026-12-30): **a painted storybook of light.** Saturated, luminous colour; big soft shapes with clear outlines; warm sun and violet-blue shade; an aurora in every night sky; glowing plants, crystals and runes; floating isles over the
  north and the great Zite crystal over the city, both seen from everywhere. No ink line, no grey-brown realism.

## The work

- "I want you to finish as much as possible", "Keep working til you are done, without asking questions." (Robin, 2026-12-30)
- "Create Game developer, Art Director and Sound Director in the project with their own chats. Use multiple agents if you need." (Robin, 2026-12-30)
- **The studios:** Roland, GD; Percy, AD; Melvin, SD.

## Decisions since the start

- 2026-12-30: the game set up from Baldr; a Godot game on PC, not browser (Robin).
- Fighting (Robin, 2026-12-31, after his second try; this takes the place of the mouse1 attack of 2026-12-30): "I think we actually go with the normal world of warcraft combat. So you autoattack (with hidden swingtimer, based on speed of weapon) if you rightclick a target and are in melee range. If you rightclick and are outside melerange but go inside you should start autoattacking." The swing timer is not to be seen: "I dont want that visually."
- The magician's auto-attack "is instead from wand or staff. Wand is faster but do less damage, staff is slow but does more damage. They both do way less than spells tho." (Robin, 2026-12-31)
- Attacking "should look like from the 3D survival game animation when attacking. (unless this looks better, try what looks best)" (Robin, 2026-12-31): filmed side by side, the survival game's blows are in (Roland, GD).
- "You need to lower damage by like half. Its way too easy to kill things." A rare beast is not to be tanked at level 1, "maybe possible by kiting" (Robin, 2026-12-30).
- Keys: the dodge on Q with 3 seconds between ("Q for dodge instead of ctrl"), Tab the next target ("let target be on Tab, skip the tab opens bboth character panel and bags"), "Mouse4 should toggle autorun", "B should open the bag, shift+B should open all bags"; one moves on while the map or the bags are open (Robin, 2026-12-30). Ctrl dives in water (mine).
- Health and rage stand next to the character as in his Survival game, buffs under them with their words on hovering; the target's frame in the middle right, with a cast bar; the tasks further down at the middle; the quest window nearer the middle (Robin, 2026-12-30).
- A red circle under whoever is targeted; people as easy to see when chosen (Robin, 2026-12-30).
- The map opens at the zone one is in, one zone at a time as in WoW; mouse1 goes nearer, mouse2 farther, or the wheel; "It needs updationg to look a lot better" (Robin, 2026-12-30).
- "There shouldnt drop loot that isnt for your class." What fell can be taken at once (Robin, 2026-12-30).
- "There should be mounts at 20, 40 and 60. Being faster and cooler at 40 and fastest and coolest at 60" (Robin, 2026-12-30).
- Petals in the wind: half at most (Robin, 2026-12-30). Holding Shift over a thing shows what he wears beside it (Robin, 2026-12-30).
- A page to plan talents and skills: the game's own on the left, his copy on the right to change; he saves, we read it "when i ask" (Robin, 2026-12-30).
- The heroine: "a thicker behind and bigger breasts" (Robin, 2026-12-30).

## Open questions for Robin

1. Which of the made things does he want changed after playing: how fast one levels (about 15 hours to 60 is the aim, mine), what falling costs (nothing but the walk, mine), the mouse (free cursor as in WoW, mine).
