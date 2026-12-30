"""Writes the stand-ins and kit.json: read standins.py. Owner: Chuck."""
import json, math, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from wilds import KIT, OUT, M
import small, trades, dawn      # what is small, the stalls and the Dawn Stair join KIT by themselves


GLOWS = {      # what shines or burns and is no lantern: [x, y, z, kind, colour, reach, strength, size]
    "props/campfire_a": [0, .15, 0, "fire", "", 11, 1, .8], "town/hearthglade/fireplace": [0, .2, 0, "fire", "", 16, 1.3, 1.7], "props/brazier_a": [0, 1.1, 0, "fire", "", 9, .8, .5], "props/torch_a": [0, 1.8, 0, "fire", "", 7.5, .7, .32], "props/cauldron_a": [0, .1, 0, "fire", "", 8, .7, .5],
    "town/anvilrest/brazier": [0, 1.8, 0, "fire", "", 12, 1, .9], "town/emberhall/brazier": [0, 1.4, 0, "fire", "", 12, 1, .9], "town/tombs/brazier": [0, 1.4, 0, "fire", "", 12, 1, .8], "town/lastlight/brazier": [0, 1.7, 0, "glow", "7ff0f0", 11, 1, 0], "town/evernight/brazier": [0, 2.0, 0, "glow", "b06af8", 11, 1, 0],
    "props/forge": [0, 1.3, .5, "glow", "ff7a2a", 9, 1.2, 0], "town/aurenhal/smithy": [-3.2, 1.7, -1.6, "glow", "ff7a2a", 11, 1.4, 0], "town/anvilrest/great_forge": [-1, 2.2, -.6, "glow", "ff7a2a", 14, 1.6, 0], "town/emberhall/great_hall": [0, 1.0, 0, "fire", "", 18, 1.3, 1.6],
    "town/aurenhal/lamp": [0, 3.2, .55, "lamp", "a8f4ec", 10, 1, 0], "town/rime/lamp": [0, 3.0, .5, "lamp", "8fe8ff", 9, 1, 0], "town/lastlight/lamp": [0, 2.6, .5, "lamp", "7ff0f0", 9, 1, 0], "town/aurenhal/zite_anchor": [0, 2.2, 0, "glow", "7ff8ee", 22, 1.6, 0], "town/aurenhal/bridge": [4.35, 3.6, 6.67, "lamp", "a8f4ec", 12, 1, 0],
    "town/lanternroot/mushroom_lamp_a": [0, .9, 0, "lamp", "5ff0e0", 6, .9, 0], "town/lanternroot/mushroom_lamp_b": [0, 1.5, 0, "lamp", "ff9ad8", 8, 1, 0], "town/lanternroot/mushroom_lamp_c": [0, 2.2, 0, "lamp", "ffc868", 10, 1, 0], "town/lastlight/shard": [0, 2.4, 0, "glow", "6fe8f8", 16, 1.5, 0], "props/shrine": [0, 1.2, .4, "glow", "7ff0e6", 5, .8, 0],
    "ruins/moonwhisper/moon_well": [0, 1.6, 0, "glow", "9fe8ff", 11, 1, 0], "ruins/moonwhisper/eggs": [0, 1.4, 1, "glow", "d8a8ff", 7, .8, 0], "ruins/moonwhisper/heart_root": [0, 2.8, 0, "glow", "6fb8ff", 20, 2, 0], "ruins/sunblossom/gloop_throne": [0, 2, 2, "glow", "7fe84a", 12, 1.1, 0], "ruins/sunblossom/grotto_mouth": [0, 4, 3, "glow", "7fe84a", 12, .9, 0],
    "ruins/sunblossom/comb_throne": [0, 4, 2, "glow", "ffb52e", 14, 1, 0], "ruins/dragonspine/vault_pillar": [0, 6, 0, "glow", "f06ad0", 14, 1.1, 0], "ruins/dragonspine/vault_gate": [0, 9, 4, "glow", "ff9af0", 16, 1, 0], "ruins/mistveil/cauldron_great": [0, 3.4, 0, "glow", "9aff4a", 14, 1.4, 0], "ruins/goldsands/sun_throne": [0, 7, 1, "glow", "ffd04a", 18, 1.2, 0],
    "ruins/stormcoast/siren_shell": [0, 1.6, 1.4, "glow", "c8d8ff", 9, 1, 0], "ruins/stormcoast/maw_gate": [0, 9, 4, "glow", "5ff8d8", 16, 1, 0], "ruins/evernight/safe_light": [0, 3.2, 0, "glow", "7ff0f0", 12, 1, 0], "ruins/evernight/dragon_skull": [0, 3, 1.6, "glow", "b86aff", 9, .9, 0], "town/evernight/throne": [0, 5.6, 1, "glow", "c87aff", 16, 1.3, 0], "town/evernight/throne_dais": [0, 1.4, 0, "glow", "b86aff", 14, .8, 0],
    "town/rime/throne": [0, 3, 1, "glow", "8fe0ff", 14, 1, 0], "town/stiltmere/shrine": [0, 3, .6, "glow", "7ff0c8", 11, 1, 0], "props/orb": [0, 1.4, 0, "lamp", "a8d8f8", 7, .8, 0], "town/copperdig/candles_a": [0, .9, 0, "lamp", "ffc04a", 5, .7, 0], "ruins/evernight/armillary": [0, 0, 0, "glow", "e8c8ff", 20, 1.4, 0], "nature/dragonspine/crystal_giant_a": [1.4, 3, 1.4, "lamp", "f06ad0", 14, 1, 0], "nature/dragonspine/crystal_giant_b": [1.8, 4, 1.8, "lamp", "6ab8f8", 16, 1, 0],
    "nature/moonwhisper/glowcap_b": [0, 2.8, 0, "lamp", "6fe8f0", 9, .9, 0], "nature/moonwhisper/glowcap_c": [0, 4, 0, "lamp", "b8a0ff", 12, 1, 0]}
SMOKES = {"props/forge": [0, 3.4, -.5, .6], "town/aurenhal/smithy": [-3.6, 10.4, -2.9, .9], "town/anvilrest/great_forge": [-2, 12, -2, 1.1], "town/anvilrest/dwarf_house_a": [2.2, 7.2, -1.4, .6], "town/anvilrest/dwarf_house_b": [2, 8.6, -1.4, .6], "town/emberhall/great_hall": [0, 14, 0, 1.0], "town/lanternroot/mushroom_house_a": [1.2, 7.2, -.8, .4], "town/lanternroot/mushroom_house_b": [1.2, 7.2, -.8, .4]}


def one(i):
    fn, far = KIT[i]; m = M()
    try: fn(m, i)
    except Exception as e: import traceback; return i, None, traceback.format_exc(limit=-2)
    m.paint(); lo, hi = m.bounds(); m.save(os.path.join(OUT, "standin", i + ".glb")); w = max(hi[0] - lo[0], hi[1], hi[2] - lo[2])
    r = lambda v: [round(float(x), 2) if not isinstance(x, str) else x for x in v]
    return i, {"box": [r(lo), r(hi)], "far": far or int(min(6000, max(70, 45 * w))), "tris": int(m.tris()), "solids": [r(s) for s in m.solids], **({"lights": [r(s) for s in m.lights + ([GLOWS[i]] if i in GLOWS else [])]} if m.lights or i in GLOWS else {}), **({"smokes": [r(s) for s in m.smokes + ([SMOKES[i]] if i in SMOKES else [])]} if m.smokes or i in SMOKES else {}), **({"doors": [r(d) for d in m.doors]} if m.doors else {})}, ""


if __name__ == "__main__":
    t = time.time(); words = sys.argv[1:]; ids = [i for i in KIT if not words or any(w in i for w in words)]; f = os.path.join(OUT, "kit.json"); kit = {}
    if words and os.path.exists(f): kit = json.load(open(f))
    bad = 0; tris = 0
    with ProcessPoolExecutor(8) as ex:
        for i, d, err in ex.map(one, ids, chunksize=4):
            if err: print("FAULT", i, err); bad += 1
            else: kit[i] = d; tris += d["tris"]
    os.makedirs(OUT, exist_ok=True)
    with open(f, "w", newline="\n") as o: o.write("{\n" + ",\n".join('"%s": %s' % (i, json.dumps(kit[i], separators=(",", ":"))) for i in sorted(kit)) + "\n}\n")
    print("%d stand-ins, %d faults, %d triangles together, %.1f s" % (len(ids) - bad, bad, tris, time.time() - t))
