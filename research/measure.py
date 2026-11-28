"""Measure PSX Doom / PSX Final Doom maps against their PC originals.

    python research/measure.py --psx-doom DIR --psx-final DIR --pc-dir DIR --out research/out

--psx-doom / --psx-final: folders holding the disc's PSXDOOM folder tree (MAPDIRn/MAPxx.WAD|ROM and
ABIN/PSXDOOM.WAD), extracted with tools/psxiso.py.  --pc-dir: folder with DOOM.WAD, DOOM2.WAD,
TNT.WAD, PLUTONIA.WAD and master/*.WAD (Master Levels).

Writes measurements.json (counts, names and per-map statistics only) and texture_pairs.json (PC
texture name -> PSX texture name counts from geometrically aligned sidedefs).
"""
import argparse
import collections
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from psxconv.psxwad import PsxWad          # noqa: E402
from psxconv.psxmap import PsxMap          # noqa: E402
from psxconv.wad import Wad                # noqa: E402
from psxconv.pcmap import PCMap, find_maps  # noqa: E402

MONSTERS = {3004: "zombieman", 9: "shotgunner", 65: "chaingunner", 3001: "imp", 3002: "demon", 58: "spectre",
            3006: "lost soul", 3005: "cacodemon", 69: "hell knight", 3003: "baron", 68: "arachnotron",
            71: "pain elemental", 66: "revenant", 67: "mancubus", 64: "arch-vile", 7: "spider mastermind",
            16: "cyberdemon", 84: "wolfenstein ss", 88: "icon of sin", 89: "boss shooter", 87: "boss target",
            72: "commander keen"}


def psx_names(wadpath):
    w = PsxWad.load(wadpath)
    return ([l.name for l in w.range("T_START", "T_END")], [l.name for l in w.range("F_START", "F_END")],
            w.get("LIGHTS").data if w.get("LIGHTS") else b"")


def line_keys_pc(m):
    keys = {}
    for i, l in enumerate(m.lines):
        keys[(tuple(m.verts[l.v1]), tuple(m.verts[l.v2]))] = i
    return keys


def line_keys_psx(m):
    return {(m.ivert(l[0]), m.ivert(l[1])): i for i, l in enumerate(m.lines)}


def vec_sig(keys):
    """Translation-invariant signature: multiset of linedef vectors."""
    c = collections.Counter()
    for (a, b) in keys:
        dx, dy = b[0] - a[0], b[1] - a[1]
        if (dx, dy) < (0, 0):
            dx, dy = -dx, -dy
        c[(dx, dy)] += 1
    return c


def match_score(psx_sig, pc_sig):
    n = sum(psx_sig.values())
    return sum(min(v, pc_sig.get(k, 0)) for k, v in psx_sig.items()) / n if n else 0.0


def find_offset(psx_keys, pc_keys):
    """Most common translation between lines with the same vector (PSX + offset = PC)."""
    byvec = collections.defaultdict(list)
    for (a, b) in pc_keys:
        byvec[(b[0] - a[0], b[1] - a[1])].append(a)
    off = collections.Counter()
    for (a, b) in psx_keys:
        cands = byvec.get((b[0] - a[0], b[1] - a[1]), [])
        if 0 < len(cands) <= 3:
            for c in cands:
                off[(c[0] - a[0], c[1] - a[1])] += 1
    return off.most_common(1)[0][0] if off else (0, 0)


def pc_stats(m):
    walls = collections.Counter()
    for s in m.sides:
        for t in (s.top, s.bottom, s.mid):
            if t not in ("", "-"):
                walls[t] += 1
    flats = collections.Counter()
    for s in m.sectors:
        flats[s.floorpic] += 1
        flats[s.ceilpic] += 1
    mons = collections.Counter(MONSTERS[t.type] for t in m.things if t.type in MONSTERS)
    lights = [s.light for s in m.sectors]
    lumpsize = {}
    return {"vertexes": len(m.verts), "linedefs": len(m.lines), "sidedefs": len(m.sides), "sectors": len(m.sectors),
            "things": len(m.things), "monsters": dict(mons), "monster_total": sum(mons.values()),
            "wall_textures": len(walls), "flats": len(flats), "line_specials": sum(1 for l in m.lines if l.special),
            "sector_specials": sum(1 for s in m.sectors if s.special),
            "light_min": min(lights), "light_max": max(lights), "light_median": sorted(lights)[len(lights) // 2],
            "distinct_light_levels": len(set(lights))}


def psx_stats(m):
    walls = collections.Counter()
    for s in m.sides:
        for t in s[2:5]:
            if t not in ("", "-"):
                walls[t] += 1
    flats = collections.Counter()
    for s in m.sectors:
        flats[s["floorpic"]] += 1
        flats[s["ceilpic"]] += 1
    # PSX spectres are demons (3002) drawn with a blend mode (MTF_BLEND_ON 0x20)
    # PSX reuses doomednum 64 for a hanging decoration (MT_MISC_BLOODHOOK): there is no arch-vile
    mons = collections.Counter(("spectre" if t[3] == 3002 and t[4] & 0x20 else MONSTERS[t[3]])
                               for t in m.things if t[3] in MONSTERS and t[3] != 64)
    skies = sorted({s["ceilpic"] for s in m.sectors if s["ceilpic"].startswith("SKY") or "SKY" in s["ceilpic"]})
    lights = [s["light"] for s in m.sectors]
    colors = collections.Counter(s["colorid"] for s in m.sectors)
    return {"vertexes": len(m.verts), "linedefs": len(m.lines), "sidedefs": len(m.sides), "sectors": len(m.sectors),
            "things": len(m.things), "monsters": dict(mons), "monster_total": sum(mons.values()),
            "wall_textures": len(walls), "flats": len(flats),
            "line_specials": sum(1 for l in m.lines if l[3]), "sector_specials": sum(1 for s in m.sectors if s["special"]),
            "light_min": min(lights), "light_max": max(lights), "light_median": sorted(lights)[len(lights) // 2],
            "distinct_light_levels": len(set(lights)), "distinct_colorids": len(colors),
            "colored_sectors": sum(v for k, v in colors.items() if k != 0),
            "psx_line_flags": {"midmasked": sum(1 for l in m.lines if l[2] & 0x200),
                               "midtranslucent": sum(1 for l in m.lines if l[2] & 0x400),
                               "blockprojectile": sum(1 for l in m.lines if l[2] & 0x800),
                               "mid_fixed_height": sum(1 for l in m.lines if l[2] & 0x1000)},
            "lump_bytes": {k: len(v) for k, v in m.lumps.items() if v}, "skies": skies,
            "blend_things": sum(1 for t in m.things if t[4] & 0x20),
            "wall_names": sorted(walls), "flat_names": sorted(flats)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--psx-doom", required=True)
    ap.add_argument("--psx-final", required=True)
    ap.add_argument("--pc-dir", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    pc = {}
    for f in ["DOOM.WAD", "DOOM2.WAD", "TNT.WAD", "PLUTONIA.WAD"] + \
             sorted(os.path.relpath(p, a.pc_dir) for p in glob.glob(os.path.join(a.pc_dir, "master", "*.WAD"))):
        p = os.path.join(a.pc_dir, f)
        if not os.path.exists(p):
            continue
        tag = os.path.splitext(os.path.basename(f))[0].upper()
        for name, lumps in find_maps(Wad.load(p)):
            m = PCMap.from_lumps(name, lumps)
            k = line_keys_pc(m)
            pc["%s/%s" % (tag, name)] = (m, k, vec_sig(k))
    print("PC maps:", len(pc))

    results = []
    pairs = collections.defaultdict(collections.Counter)      # PC tex -> PSX tex
    fpairs = collections.defaultdict(collections.Counter)     # PC flat -> PSX flat
    lightpairs = collections.Counter()                         # (PC light, PSX light)
    colorpairs = collections.defaultdict(collections.Counter)   # PC floor flat -> PSX colorid
    secpairs = set()
    for game, root, ext in (("PSX Doom", a.psx_doom, "WAD"), ("PSX Final Doom", a.psx_final, "ROM")):
        tex, flats, _ = psx_names(os.path.join(root, "PSXDOOM", "ABIN", "PSXDOOM.WAD"))
        for path in sorted(glob.glob(os.path.join(root, "PSXDOOM", "MAPDIR*", "MAP*." + ext))):
            if os.path.getsize(path) < 12:
                print("skipping %s (empty file on the disc)" % path)
                continue
            num = int(os.path.basename(path)[3:5])
            m = PsxMap.load(path, tex, flats)
            keys = line_keys_psx(m)
            sig = vec_sig(keys)
            nps = sum(sig.values())
            coarse = sorted(((match_score(sig, ps) * (nps / max(nps, sum(ps.values()))) ** 0.5, n)
                             for n, (pm, pk, ps) in pc.items()), reverse=True)[:40]
            scored = []
            for _, n in coarse:
                pk = pc[n][1]
                ox, oy = find_offset(keys, pk)
                hit = sum(1 for (a, b) in keys if ((a[0] + ox, a[1] + oy), (b[0] + ox, b[1] + oy)) in pk
                          or ((b[0] + ox, b[1] + oy), (a[0] + ox, a[1] + oy)) in pk)
                scored.append((hit / max(1, len(keys)), n))
            scored.sort(reverse=True)
            score, best = scored[0]
            entry = {"game": game, "psx_map": num, "file": os.path.basename(path), "pc_map": best if score >= 0.1 else None,
                     "match_score": round(score, 3), "runner_up": [scored[1][1], round(scored[1][0], 3)],
                     "psx": psx_stats(m)}
            if score >= 0.1:
                pm, pk, _ = pc[best]
                entry["pc"] = pc_stats(pm)
                ox, oy = find_offset(keys, pk)
                entry["offset_psx_to_pc"] = [ox, oy]
                shifted = {((a[0] + ox, a[1] + oy), (b[0] + ox, b[1] + oy)): i for (a, b), i in keys.items()}
                # aligned sidedefs: same endpoints, same direction -> same sides
                aligned = 0
                for k, i in shifted.items():
                    j = pk.get(k)
                    if j is None:
                        continue
                    aligned += 1
                    l, pl = m.lines[i], pm.lines[j]
                    for ps, cs in ((l[5], pl.side0), (l[6], pl.side1)):
                        if ps < 0 or cs < 0:
                            continue
                        s, c = m.sides[ps], pm.sides[cs]
                        for pt, ct in ((s[2], c.top), (s[3], c.bottom), (s[4], c.mid)):
                            if ct not in ("", "-") and pt not in ("", "-"):
                                pairs[ct][pt] += 1
                        sec, csec = m.sectors[s[5]], pm.sectors[c.sector]
                        fpairs[csec.floorpic][sec["floorpic"]] += 1
                        fpairs[csec.ceilpic][sec["ceilpic"]] += 1
                        if (path, s[5]) not in secpairs:
                            secpairs.add((path, s[5]))
                            lightpairs[(csec.light, sec["light"])] += 1
                            colorpairs[csec.floorpic][sec["colorid"]] += 1
                entry["aligned_lines"] = aligned
            results.append(entry)
            print("%-15s MAP%02d -> %-18s %.2f (next %s %.2f)" % (game, num, best, score, scored[1][1], scored[1][0]))

    json.dump(results, open(os.path.join(a.out, "measurements.json"), "w"), indent=1)
    json.dump({"walls": {k: dict(v.most_common()) for k, v in sorted(pairs.items())},
               "flats": {k: dict(v.most_common()) for k, v in sorted(fpairs.items())},
               "lights": {"%d->%d" % k: v for k, v in sorted(lightpairs.items())},
               "floor_colorid": {k: dict(v.most_common()) for k, v in sorted(colorpairs.items())}},
              open(os.path.join(a.out, "texture_pairs.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
