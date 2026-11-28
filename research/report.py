"""Turn measure.py output into research/PSX_VS_PC.md (tables + aggregate numbers).

    python research/report.py --measurements OUT/measurements.json --pairs OUT/texture_pairs.json \
        --psx-doom-wad .../PSXDOOM.WAD --out research/PSX_VS_PC.md
"""
import argparse
import collections
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))


def pct(a, b):
    return "%+d%%" % round(100.0 * (a - b) / b) if b else "n/a"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--measurements", required=True)
    ap.add_argument("--pairs", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = json.load(open(a.measurements))
    pairs = json.load(open(a.pairs))
    names = json.load(open(os.path.join(HERE, "psx_level_names.json")))
    L = []
    w = L.append
    agg = collections.defaultdict(list)
    mon = {g: (collections.Counter(), collections.Counter()) for g in ("PSX Doom", "PSX Final Doom")}
    for game in ("PSX Doom", "PSX Final Doom"):
        w("\n### %s\n" % game)
        w("| PSX | name | PC original | lines matched | linedefs PC→PSX | sectors PC→PSX | things PC→PSX | "
          "monsters PC→PSX | wall tex PC→PSX | flats PC→PSX | light levels PC→PSX | coloured sectors |")
        w("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for e in res:
            if e["game"] != game:
                continue
            p = e["psx"]
            nm = names[game].get(str(e["psx_map"]), "")
            if not e.get("pc"):
                w("| MAP%02d | %s | *none (PSX-only)* | %d%% best | %d | %d | %d | %d | %d | %d | %d | %d |" % (
                    e["psx_map"], nm, round(100 * e["match_score"]), p["linedefs"], p["sectors"], p["things"],
                    p["monster_total"], p["wall_textures"], p["flats"], p["distinct_light_levels"], p["colored_sectors"]))
                continue
            c = e["pc"]
            src = e["pc_map"].replace("/", " ")
            if e.get("offset_psx_to_pc") and e["offset_psx_to_pc"] != [0, 0]:
                src += " (moved %d,%d)" % tuple(e["offset_psx_to_pc"])
            w("| MAP%02d | %s | %s | %d%% | %d→%d (%s) | %d→%d (%s) | %d→%d | %d→%d | %d→%d | %d→%d | %d→%d | %d of %d |" % (
                e["psx_map"], nm, src, round(100 * e["match_score"]), c["linedefs"], p["linedefs"],
                pct(p["linedefs"], c["linedefs"]), c["sectors"], p["sectors"], pct(p["sectors"], c["sectors"]),
                c["things"], p["things"], c["monster_total"], p["monster_total"], c["wall_textures"],
                p["wall_textures"], c["flats"], p["flats"], c["distinct_light_levels"], p["distinct_light_levels"],
                p["colored_sectors"], p["sectors"]))
            for k in ("linedefs", "sectors", "things", "monster_total", "wall_textures", "flats", "vertexes"):
                agg[k].append(p[k] / c[k] if c[k] else 1.0)
            mon[game][0].update(c["monsters"])
            mon[game][1].update(p["monsters"])
    top = ["# PSX Doom and PSX Final Doom vs the PC originals\n",
           "Measured from the game data with `research/measure.py` (counts and names only). PSX maps are matched to "
           "PC maps by geometry: every PSX linedef is looked for in each PC map, allowing for a whole-map translation "
           "(found from lines with the same vector). *lines matched* is the share of PSX linedefs found unchanged.\n",
           "## Aggregate (matched maps)\n",
           "| measure | PSX / PC, median | range |", "|---|---|---|"]
    for k, v in agg.items():
        top.append("| %s | %.2f | %.2f – %.2f |" % (k, statistics.median(v), min(v), max(v)))
    top.append("\n## Monsters in matched maps (things of all skills)\n")
    top.append("| monster | PC (Doom maps) | PSX Doom | PC (Final Doom maps) | PSX Final Doom |")
    top.append("|---|---|---|---|---|")
    (a1, b1), (a2, b2) = mon["PSX Doom"], mon["PSX Final Doom"]
    for m in sorted(set(a1) | set(b1) | set(a2) | set(b2), key=lambda m: -(a1[m] + a2[m])):
        top.append("| %s | %d | %d | %d | %d |" % (m, a1[m], b1[m], a2[m], b2[m]))
    walls = pairs["walls"]
    dom = [max(v.values()) / sum(v.values()) for v in walls.values()]
    top.append("\n## Texture correspondence\n")
    top.append("%d PC wall texture names appear on sidedefs that survive unchanged in a PSX map; for half of them "
               "at least %d%% of those sides use one single PSX texture (`texture_pairs.json`)." % (
                   len(walls), round(100 * statistics.median(dom))))
    open(a.out, "w", newline="\n", encoding="utf-8").write("\n".join(top + ["\n## Per map"] + L) + "\n")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
