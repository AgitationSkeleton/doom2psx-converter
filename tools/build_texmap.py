"""Build data/texture_map.json (PC texture/flat name -> PSX Doom name) from research/measure.py's
texture_pairs.json, keeping only names that exist in the target PSXDOOM.WAD.

    python tools/build_texmap.py --pairs OUT/texture_pairs.json --psxwad .../PSXDOOM.WAD

Writes names, counts-derived picks and the light fit only; no image or map data.
"""
import argparse
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from psxconv.psxwad import PsxWad    # noqa: E402


def family(name):
    """BROWN1 -> BROWN, STARTAN3 -> STARTAN, SW1BRN2 -> SW1BRN, A-BRICK1 -> A-BRICK."""
    return re.sub(r"[0-9_]+[A-Z]?$", "", name) or name


def pick(counter, allowed):
    for name, n in sorted(counter.items(), key=lambda kv: -kv[1]):
        if name in allowed:
            return name, n
    return None, 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", required=True)
    ap.add_argument("--psxwad", required=True, help="PSX Doom ABIN/PSXDOOM.WAD (target texture set)")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(HERE), "data", "texture_map.json"))
    a = ap.parse_args()
    pairs = json.load(open(a.pairs))
    w = PsxWad.load(a.psxwad)
    walls = {l.name for l in w.range("T_START", "T_END")}
    flats = {l.name for l in w.range("F_START", "F_END")}
    out = {"_comment": "PC texture / flat name -> PSX Doom name. Picked from how often each PC name became "
                       "each PSX name on sidedefs/sectors that PSX Doom and PSX Final Doom kept unchanged from the "
                       "PC maps (research/measure.py), restricted to names in PSX Doom's PSXDOOM.WAD. "
                       "'families' are the fallback for unknown names with the same prefix. Names only.",
           "walls": {}, "flats": {}, "wall_families": {}, "flat_families": {}, "defaults": {}}
    for kind, allowed, key in (("walls", walls, "walls"), ("flats", flats, "flats")):
        fam = collections.defaultdict(collections.Counter)
        total = collections.Counter()
        for pc, c in pairs[key].items():
            name, n = pick(c, allowed)
            if name and n >= 1:
                out[key][pc] = {"psx": name, "votes": n, "of": sum(c.values())}
            for k, v in c.items():
                if k in allowed:
                    fam[family(pc)][k] += v
                    total[k] += v
        out["wall_families" if kind == "walls" else "flat_families"] = {
            f: c.most_common(1)[0][0] for f, c in sorted(fam.items()) if c}
        out["defaults"][kind] = total.most_common(1)[0][0]
    # liquids: the colour the PSX maps give each PC liquid floor, when one colour dominates the
    # non-white ones and appears on at least a quarter of the sectors
    out["floor_colorid"] = {}
    for pc, c in pairs.get("floor_colorid", {}).items():
        tot = sum(c.values())
        nz = [(int(k), v) for k, v in c.items() if k != "0"]
        if tot >= 8 and nz:
            k, v = max(nz, key=lambda kv: kv[1])
            if v / tot >= 0.25:
                out["floor_colorid"][pc] = k
    json.dump(out, open(a.out, "w", newline="\n"), indent=1, sort_keys=False)
    print("walls %d, flats %d, wall families %d, liquid colours %d -> %s" % (
        len(out["walls"]), len(out["flats"]), len(out["wall_families"]), len(out["floor_colorid"]), a.out))


if __name__ == "__main__":
    main()
