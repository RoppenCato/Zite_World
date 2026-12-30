# Drop 53: the map's compass rose, and the lair and waystone signs larger (Percy, AD, 2026-12-30)

Vera's list of this evening. The nine corners, the ribbons, the lair and the waystone came with drop 51 and hang in the page already; this is what was left. The towns and the tiling cloud were taken off the list.

| File in `out/game/ui/map/` | Size | |
| --- | --- | --- |
| `compass` | 384 x 384 | new. North is a blue crystal with an N over it, the rest gold. A dark line round it, for any ground. Its middle, where the points meet, lies at (192, 213). Laid 120 units large |
| `lair` `lair_dark` `stone` `stone_dark` | 128 x 128, were 96 | same names, same place in the picture. The skull has more shape, the unlit crystal is lighter |

**Where the rose lies** (mine: the quietest spot at the page's edge, clear of the corners; its middle, in shares of the page's width and height):
left, x 0.085: `world` 0.51, `crownlands` 0.41, `goldsands` 0.35, `mistveil` 0.51, `stormcoast` 0.50, `evernight` 0.51, `aurenhal` 0.64; right, x 0.915: `sunblossom` `moonwhisper` `dragonspine` `frostfang` 0.51.

```gdscript
## Where the rose lies on each page: its middle, in shares of the page
const ROSE := {"world": Vector2(0.085, 0.51), "crownlands": Vector2(0.085, 0.41), "goldsands": Vector2(0.085, 0.35), "mistveil": Vector2(0.085, 0.51), "stormcoast": Vector2(0.085, 0.50),
	"evernight": Vector2(0.085, 0.51), "aurenhal": Vector2(0.085, 0.64), "sunblossom": Vector2(0.915, 0.51), "moonwhisper": Vector2(0.915, 0.51), "dragonspine": Vector2(0.915, 0.51), "frostfang": Vector2(0.915, 0.51)}
# in _wear, after the corners:
	if ROSE.has(id) and piece("compass"): _rim.draw_texture_rect(piece("compass"), Rect2(ROSE[id] * size - Vector2(60.0, 66.5), Vector2(120, 120)), false, c)
```

**Corners stay at 400 points**, not 512: at 3440 x 1440 the largest is drawn about 320 points wide.
**Looked at:** laid over all eleven of Ross's grounds at the page's size, signs at 44 and 34 units and the waystone at 22.
**Not tested:** in the running game (somebody was playing), so the lines above have not been run.
Made by `tools/zite/make/ui/mapart.py` (`rose`, `sign`). Nothing from outside.
