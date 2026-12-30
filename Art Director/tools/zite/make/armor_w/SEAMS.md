# Where one piece of armour ends and the next begins

For all armour of the hero, plate and cloth (warrior_XX, magician_XX), so that any piece of any tier can be worn with any other. 2026-12-30.
Heights are metres above the ground in the rest pose; "off" is metres outside the bare skin (`B.field`, `B.shell(out)`), both bodies alike. Arms are measured along x (shoulder joint .192, elbow .474, wrist .728).

## Close layers, from the skin outward
| Piece | off | from where to where | said about it |
| --- | --- | --- | --- |
| legs, cloth | **.010** | z 1.06 (waist) down to z .24 | above z .90 and below z .42 nothing of the legs is thicker than .012 |
| feet, shaft | **.020** | the ground up to z .40 | the upper rim lies at z .38 to .41 (a point in front or at the side up to .44, if it stands .05 off); it may flare out, never in |
| hands, glove | **.020** at the cuff, .007 on the fist | the fingertips back to x .56 | cuff's rim at x .54 to .58, it may flare; the fist follows the body's own fist, grip free |
| chest, sleeve | **.011** | x .20 out to x .40 (short: bare forearms) or to x .62 (long: ends inside the glove) | beyond x .50 nothing of the chest is thicker than .013; between x .30 and .50 up to .035 (elbow plate) |
| chest, trunk | **.020** cloth, up to .045 plate | z 1.49 down to z .88 | shoulders (x over .13, z over 1.37): never thicker than **.026** |
| belt | .030 to .050 | z .99 to 1.05 | belongs to the chest |
| skirt, tassets, robe | .045 and more from z .92 down | z 1.03 down to z .62 to .72 (a robe may go down to z .12) | belongs to the chest; goes with the thighs (weights below) |
| legs, plates | up to .034, the thigh plates .035 to .049 (they sank into the cloth before) | thigh z .78 to .60, knee z .60 to .43 (knee up to .07 in front) | below z .43 only cloth |
| shoulders | under side **.034** and more | from x .125 outward; x .16 and more where z is over 1.52 | a dome over the joint; lames down to x .36 at most (rest pose) |
| collar (chest) | .022 | x up to .11, y -.085 to .10, z up to 1.50 in front, 1.535 behind | the chin is at z 1.545, y -.082: leave it free |
| head | | z over 1.545; behind (y over .05) down to z 1.47 if inside x .12 and outside y .115; a hood's neck: .012 off, down to z 1.49, inside the collar | hair shown: outside `B.HEAD with_hair`; hair hidden: outside `skull` + .012 (say so in heads.json) |

## Capes and backs
- A cape belongs to the **chest** (never to the shoulders or the head). Its top lies under the pauldrons: z 1.47, y .11 to .13. From there it lies outside everything on the back: y about .165 at z 1.30, .20 at z 1.06, .235 at z .79, .255 at z .52.
- What stands on a back (sun disc, wings, spikes, a bundle): z under 1.46, or further than y .19 out, so that hair and the helm's nape have room (hair hangs at y .13 to .15 down to z 1.44).

## Weights
- Close layers: `B.wear`. Hard plates: one bone, whole (breast and back plate Spine2, belly Spine1/Spine, belt Hips, shin and boot shaft Leg, fist Hand, cuff ForeArm, helm Head).
- Skirt and tassets: Hips at the belt, going over to the thigh of its own side from z .99 to .84 (nine tenths there); in the middle, front and back, half left and half right.
- Pauldrons: dome .62 Shoulder + .38 Arm; the lames under it .40/.60, then .20/.80. They are modelled in the hanging pose and brought back to the rest pose (`forge.py`, `st=True`), so that they look right when the arms hang.
- Capes: `B.hang` on capeL, capeM, capeR.

## Triangles (one body, one tier: about 10k)
head 1.4k, shoulders 2.0k, chest 3.4k, hands 1.1k, legs 1.1k, feet 1.0k.
