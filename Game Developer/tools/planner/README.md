# The planner: talent trees and skills, planned by Robin in his browser

Double-click `Plan.bat` (beside `Play.bat`). A black window opens and the page with it; closing the window stops it. A second double click only opens the page again. It needs Node, nothing else, and nothing leaves the computer.

Left is the game as it is now, read fresh each time the page opens or comes to the front. Right is his copy, where everything can be written over. The right side is never stored as a copy: what is stored is **his wishes**, laid over the game each time. So what he did not touch follows the game by itself.

| File | What |
| --- | --- |
| `server.mjs` | serves the page on 127.0.0.1:8907, writes only in `docs/plans/`. `--out <folder>` another folder, `--game <folder>` another game's data, `--port`, `--no-open`: for tests |
| `plan.mjs` | the thinking, without a screen: reading the game, wishes over it, what is built, the hints, the words |
| `page.js`, `page.css`, `index.html` | what is seen |
| `numbers.gd` | the game itself writes out what each rank of each skill does (one headless run of about 5 s, by the server, whenever the tables or `src/rules/` have changed). No second sum anywhere |
| `check.mjs` | `node tools/planner/check.mjs` tries `plan.mjs` on the game's own data |

## What he saves

`docs/plans/talents-and-skills.md` is the same in plain words: read that first. `docs/plans/talents-and-skills.json`:

- `changes`: one entry for each thing that differs. `key` (`talent:heavy_hand`, `skill:w_charge`, `tree:warlord`, `class:warrior`), `what`, `id`, `class`, `tree`, `name`, `says` (in words), `built`, and
  - `state: "changed"`: `fields`, each `{"to": his, "was": the game's when he wrote it}`; `base`: the whole thing as it was in the game
  - `state: "new"`: `item`, the whole new thing; its id is a stand-in (`new_1`), and others may name it in `needs` or `gives`
  - `state: "removed"`
- `whole`: his whole right side, by class, trees and skills, for reading.
- `known`: what the game had when he saved. The page needs it to know a new thing again.

**The fields.** Everything is text as he wrote it ("about twice as much"), his spelling kept. Rows and columns count from 0, as in `talents.json`.
Talents: `name tree row col needs[] points words x[] y[] z[] gives icon note`. In `words`, X, Y and Z stand for the numbers that grow with the points, `x[]` is X at 1, 2, 3 ... points. In a talent of the game, X is the first hole in its text (`{v}`, `{w}` or `{dmg}`), Y the second; `base.holes` says which is which. A `{dmg}` is told at level 60 in plain gear.
Skills: `name levels[]` (each rank) `from` (trainer, talent, quest) `cost cast wait range words school great icon note`, and by rank `n_dmg n_dot n_goes n_burst n_extra n_shield n_heal n_v n_gain`: the hole of that name in its text, as a hero of that rank's level reads it in plain gear without talents. The words follow his numbers by themselves; `words` is only there when he wrote in them.
`note` is "What I want": free words, often the most important field.

## When you have built it

    node tools/planner/server.mjs built all                              or some of it:
    node tools/planner/server.mjs built talent:heavy_hand skill:new_1

Then those wishes no longer count when he opens the page, and it tells him that they are in the game. Always do it: a wish that the game now has word for word drops out by itself, but "about half" and a note never can. A new thing is known again by its name; if you gave it another, write `"is": "talent:<id>"` into its entry before marking it, so that arrows from it hold.
What he changed and the game changed too since then stays his, marked "look", with both beside each other.
Each save lays the plan before it into `docs/plans/earlier/`. `.draft.json` (what he has not saved yet) and `.numbers.json` are the planner's own.
