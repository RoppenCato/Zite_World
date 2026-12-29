"""Shows what is in a .glb, or writes a smaller one with only the meshes and movements you want.

    python cut_glb.py hero.glb                                  what is in it, with sizes
    python cut_glb.py big.glb small.glb "mesh=tunic,head_*" "clip=walk,run"       keep only these
    python cut_glb.py big.glb small.glb "-clip=attack*,chop"                      keep all but these

Bones are never touched, so every movement and every coat still fits. No other program is needed.
"""
import fnmatch, json, struct, sys

WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
BYTES = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}


def load(path):
    b = open(path, "rb").read()
    n = struct.unpack_from("<I", b, 12)[0]
    return json.loads(b[20:20 + n]), b[20 + n + 8:]


def save(path, j, data):
    head = json.dumps(j, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    data += b"\0" * (-len(data) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(head) + 8 + len(data)))
        f.write(struct.pack("<I4s", len(head), b"JSON") + head)
        f.write(struct.pack("<I4s", len(data), b"BIN\0") + data)


def of_mesh(m):
    for p in m["primitives"]:
        yield from ((p["attributes"], k) for k in p["attributes"])
        if "indices" in p: yield p, "indices"
        for t in p.get("targets", []): yield from ((t, k) for k in t)


def of_clip(a):
    for s in a["samplers"]: yield s, "input"; yield s, "output"


def weight(j, refs):
    ids = {o[k] for o, k in refs}
    return sum(WIDTH[a["type"]] * BYTES[a["componentType"]] * a["count"] for a in (j["accessors"][i] for i in ids))


def wanted(name, rules, kind):
    keep = [r[1] for r in rules if r[0] == kind]
    drop = [r[1] for r in rules if r[0] == "-" + kind]
    hit = lambda pats: any(fnmatch.fnmatch(name, p) for p in pats)
    return (not keep or hit(keep)) and not hit(drop)


def cut(j, data, rules):
    nodes = j["nodes"]
    gone = {i for i, n in enumerate(nodes) if "mesh" in n and not wanted(n["name"], rules, "mesh")}
    left = [i for i in range(len(nodes)) if i not in gone]
    new = {o: i for i, o in enumerate(left)}
    j["nodes"] = [nodes[i] for i in left]
    for n in j["nodes"] + j["scenes"]:
        k = "children" if "children" in n else "nodes"
        if k in n:
            n[k] = [new[i] for i in n[k] if i in new]
            if not n[k] and k == "children": del n[k]
    for s in j.get("skins", []):
        s["joints"] = [new[i] for i in s["joints"]]
        if "skeleton" in s: s["skeleton"] = new[s["skeleton"]]
    used = sorted({n["mesh"] for n in j["nodes"] if "mesh" in n})
    j["meshes"] = [j["meshes"][i] for i in used]
    for n in j["nodes"]:
        if "mesh" in n: n["mesh"] = used.index(n["mesh"])
    j["animations"] = [a for a in j.get("animations", []) if wanted(a["name"], rules, "clip")]
    for a in j["animations"]:
        for c in a["channels"]: c["target"]["node"] = new[c["target"]["node"]]
    if not j["animations"]: del j["animations"]
    # only the numbers still asked for are written, each once
    refs = [r for m in j["meshes"] for r in of_mesh(m)] + [r for a in j.get("animations", []) for r in of_clip(a)]
    refs += [(s, "inverseBindMatrices") for s in j.get("skins", []) if "inverseBindMatrices" in s]
    acc, views, out = {}, {}, bytearray()
    A, V = [], []

    def view(i):
        if i not in views:
            v = dict(j["bufferViews"][i]); o = v.get("byteOffset", 0)
            out.extend(b"\0" * (-len(out) % 4))
            v["byteOffset"] = len(out); out.extend(data[o:o + v["byteLength"]])
            views[i] = len(V); V.append(v)
        return views[i]

    for o, k in refs:
        i = o[k]
        if i not in acc:
            a = json.loads(json.dumps(j["accessors"][i]))
            if "bufferView" in a: a["bufferView"] = view(a["bufferView"])
            for q in ("indices", "values"):
                if "sparse" in a: a["sparse"][q]["bufferView"] = view(a["sparse"][q]["bufferView"])
            acc[i] = len(A); A.append(a)
        o[k] = acc[i]
    j["accessors"], j["bufferViews"], j["buffers"] = A, V, [{"byteLength": len(out)}]
    return bytes(out)


def show(j):
    rows = [(weight(j, of_mesh(j["meshes"][n["mesh"]])), "mesh", n["name"]) for n in j["nodes"] if "mesh" in n]
    rows += [(weight(j, of_clip(a)), "clip", a["name"]) for a in j.get("animations", [])]
    for w, kind, name in sorted(rows, key=lambda r: (r[1], -r[0])): print("%6d KB  %s  %s" % (w // 1024, kind, name))


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    j, data = load(sys.argv[1])
    if len(sys.argv) > 2:
        rules = [(a.split("=")[0], p) for a in sys.argv[3:] for p in a.split("=")[1].split(",")]
        data = cut(j, data, rules)
        save(sys.argv[2], j, data)
    show(j)
