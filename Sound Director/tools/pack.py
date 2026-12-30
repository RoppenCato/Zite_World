"""Puts the delivery together: out/game/sounds/index.json (the game's own as it stands, with ours laid over it) and CREDITS.md, from what every set wrote about itself in work/meta. Then says what the game's lists still lack.
    python tools/pack.py            index, credits, and the check
    python tools/pack.py lacks      only what is missing
Nothing here plays anything. (Melvin, SD, 2026-12-30)"""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); STUDIO = os.path.dirname(HERE); ROOT = os.path.dirname(STUDIO); GD = os.path.join(ROOT, "Game Developer"); OUT = os.path.join(STUDIO, "out", "game", "sounds"); META = os.path.join(STUDIO, "work", "meta")
WHO = {"B": "Joseph Sardin, BigSoundBank (bigsoundbank.com), CC0", "R": "rubberduck, OpenGameArt (\"100 CC0 SFX\", \"80 CC0 creature SFX\" and the like), CC0", "K": "Kenney (kenney.nl), CC0", "H": "HaelDB, OpenGameArt, male grunts, CC0", "I": "independent.nu, OpenGameArt, wood cracks and squishes, CC0", "P": "qubodup, OpenGameArt, punches, CC0",
       "A": "OpenGameArt, a creaking tree, CC0", "J": "jasinski, OpenGameArt, waves on a beach, CC0", "N": "Ben Jaszczak and Brian Nelson, Still North Media, by MedicineStorm on OpenGameArt, medieval weapons, CC0", "U": "USC Hugh M. Hefner Moving Image Archive, by Craig Smith, CC0", "Q": "remaxim and qubodup, OpenGameArt, melee swings, free for any use (public domain, CC0 or WTFPL)", "W": "Mo'ad, Wood Chopping Sound Pack (yuralria.itch.io/wood-gathering-sound-pack): any project, may be shared, no credit needed; not to be sold again unaltered (here every piece is cut, filtered and laid with others)",
       "M": "ours: made on this computer with the free effects model of soundbox (MiDashengLM-Gen, Apache 2.0)", "S": "Versilian Studios, VSCO 2 Community Edition and the Versilian Community Sample Library (instruments), CC0", "T": "ours: reckoned by the studio's own programs, no recording"}


def meta(): return {os.path.basename(p)[:-5]: json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(META + "/*.json"))}


def main():
    M = meta(); game = json.load(open(os.path.join(GD, "game", "sounds", "index.json"), encoding="utf-8")); S, U = dict(game["sounds"]), dict(game["music"])
    for n, m in M.items(): (U if m.get("music") else S)[m.get("key", n)] = m["index"]
    for k in ("snow", "dark_forest", "coast", "cave"): U.pop(k, None)      # the starter's: every zone has its own song now, and nobody asks for these
    mix(S, U, M)
    kin(S, table("minds"), M)
    miss = [f for d in (S, U) for e in d.values() for f in e["f"] if not os.path.exists(os.path.join(OUT, f)) and not os.path.exists(os.path.join(GD, "game", "sounds", f))]
    if miss: print("FILES MISSING", miss[:10], len(miss))
    q = lambda d: ",\n".join("  %s: %s" % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in d.items())
    open(os.path.join(OUT, "index.json"), "w", encoding="utf-8", newline="\n").write('{"sounds": {\n%s\n },\n "music": {\n%s\n }}\n' % (q(S), q(U)))
    old = open(os.path.join(GD, "game", "sounds", "CREDITS.md"), encoding="utf-8").read().split("\n## Zite World's own")[0].rstrip(); rows = []; sets = {}
    for n, m in M.items(): sets.setdefault(m["set"], []).append((m.get("key", n) if not m.get("music") else "music_" + m["key"], m))
    for s, L in sets.items():
        rows.append("\n**%s**: " % s + "; ".join("`%s` %s" % (n, "".join(m["marks"]) or "T") for n, m in L))
    used = sorted({q for m in M.values() for q in (m["marks"] or ["T"])})
    dark = {q: [n for n, m in M.items() if q in m["marks"]] for q in used if q not in WHO}
    if dark: sys.exit("NOBODY KNOWS WHERE THESE COME FROM, nothing written to CREDITS.md: %s" % dark)
    open(os.path.join(OUT, "CREDITS.md"), "w", encoding="utf-8", newline="\n").write(old + "\n\n## Zite World's own (Melvin, SD, 2026-12-30)\n\nBuilt in this studio by the scripts in `Sound Director/sfx/zw/` and `Sound Director/music/hall/`, from free recordings and instruments, from sounds of our own model, and from tones reckoned by the studio's programs. Nothing is from any game or known song. The tunes are ours.\n\n"
        + "\n".join("- **%s** %s" % (k, WHO.get(k, "?")) for k in used) + "\n\nName by name, with the letters of what is in it (T, our own reckoning, may be in all of them):\n" + "\n".join(rows) + "\n")
    size = sum(os.path.getsize(p) for p in glob.glob(OUT + "/*")); both = {os.path.basename(p): os.path.getsize(p) for d in (os.path.join(GD, "game", "sounds"), OUT) for p in glob.glob(d + "/*") if p.endswith((".ogg", ".mp3"))}
    print("%d sounds, %d pieces of music; ours %.1f MB, all together %.1f MB" % (len(S), len(U), size / 2**20, sum(both.values()) / 2**20)); lacks(S, U)


def table(name):
    best = {}
    for p in [os.path.join(GD, "game", "data", name + ".json")] + glob.glob(os.path.join(ROOT, ".claude", "worktrees", "*", "Game Developer", "game", "data", name + ".json")):
        if os.path.exists(p): d = json.load(open(p, encoding="utf-8")); best = d if len(json.dumps(d)) > len(json.dumps(best)) else best
    return best


def mix(S, U, M):
    """The levels as the running game wants them (tools/mix/mix.json), laid over what each render wrote down."""
    X = json.load(open(os.path.join(HERE, "mix", "mix.json"), encoding="utf-8")); ours = {(m.get("key", n), bool(m.get("music"))) for n, m in M.items()}
    boss = "|".join(n[:-5] for n in S if n.endswith("_rage"))
    for d, music, rules in ((S, False, X["sounds"]), (U, True, X["music"])):
        for n in d:
            if (n, music) not in ours: continue
            for r, by, _ in rules:
                if re.fullmatch(r.replace("@boss", boss), n): d[n] = dict(d[n], g=round(min(1.4 if not music else 1.2, d[n]["g"] * 10 ** (by / 20)), 4)); break
    for n, v in X["fixed"].items(): S[n] = {**S[n], **v}
    for n in S:
        for r, secs, _ in X["gap"]:
            if re.fullmatch(r.replace("@boss", boss), n): S[n] = dict(S[n], gap=secs); break


def kin(S, minds, M):
    """Who is like another (the rare ones, the witch's false images) has the other's voice: a row of his own on the same files."""
    for m, v in minds.items():
        if m[0] == "_" or not isinstance(v, dict) or "like" not in v: continue
        for e in ("_call", "_attack", "_hurt", "_death", "_idle"):
            if m + e not in M and v["like"] + e in S: r = dict(S[v["like"] + e]); r["g"] = round(r["g"] * (.55 if m.endswith("_image") else 1.0), 4); S[m + e] = r
    for a, b in (("sapling_hurt", "treant_hurt"), ("sapling_call", "treant_idle")):
        if a not in M and b in S: S[a] = dict(S[b], g=round(S[b]["g"] * .7, 4))


def lacks(S, U):
    """Every id of the design, the minds and the lists of effects against what there is."""
    design = open(os.path.join(GD, "docs", "design.md"), encoding="utf-8").read(); minds, ab = table("minds"), table("abilities"); L = []
    mob_part, boss_part = design.split("### Bosses")[0].split("## 3. Mobs")[1], design.split("### Bosses")[1].split("## 4.")[0]
    mobs = re.findall(r"^\| `([a-z_]+)` \|", mob_part, re.M); bosses = re.findall(r"^\| `([a-z_]+)` \|", boss_part, re.M)
    for m in mobs + bosses: L += [m + e for e in ("_call", "_attack", "_hurt", "_death")]
    for m, v in minds.items():
        if m[0] == "_" or not isinstance(v, dict): continue
        for s in v.get("specials", []): L.append(m + "_" + s["id"])
        if "like" in v: L += [m + e for e in ("_call", "_attack", "_hurt", "_death")]
    for a in re.findall(r"`((?:w|m)_[a-z_]+)`", design.split("## 4.")[1].split("## 5.")[0]): L.append(a)
    Z = re.findall(r"^\| `([a-z]+)` \|", design.split("## 2.")[1].split("### Hubs")[0], re.M); have = lambda n: n in S or any(n + e in S for e in ("_hit", "_cast", "_go", "_loop", "_tell"))
    L += [("air_" + z) for z in Z]; no = [n for n in dict.fromkeys(L) if not have(n)]; print("asked %d, without a sound: %d %s" % (len(set(L)), len(no), " ".join(no)))
    print("without music:", " ".join(z for z in Z + ["title", "hub", "hearthglade", "aurenhal", "boss_1", "boss_2", "boss_3", "boss_zithrael", "boss_zithrael_2", "boss_zithrael_3"] if z not in U))


if __name__ == "__main__":
    if sys.argv[1:] == ["lacks"]: d = json.load(open(os.path.join(OUT, "index.json"), encoding="utf-8")); lacks(d["sounds"], d["music"])
    else: main()
