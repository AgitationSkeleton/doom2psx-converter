#!/usr/bin/env python3
"""doom2psx - convert Doom / Doom II maps into PlayStation Doom maps (MAPxx.WAD) for PsyDoom.

  python doom2psx.py extract --disc "Doom (USA) (Track 1).bin" --out psxdata
  python doom2psx.py convert --iwad DOOM2.WAD [--pwad my.wad] [--maps MAP01,MAP02] [--first 1]
                             [--psxwad psxdata/PSXDOOM/ABIN/PSXDOOM.WAD] --out moddir
  python doom2psx.py info    --map moddir/MAP01.WAD [--psxwad .../PSXDOOM.WAD]
  python doom2psx.py list    --iwad DOOM2.WAD [--pwad my.wad]

Run the result with PsyDoom:  PsyDoom -datadir moddir   (the maps replace MAP01.. of the game).
No game data is included: you supply your own PC IWAD/PWADs and PSX Doom disc image.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from psxconv.wad import Wad                        # noqa: E402
from psxconv.pcmap import PCMap, find_maps         # noqa: E402
from psxconv.psxwad import PsxWad                  # noqa: E402
from psxconv.psxmap import PsxMap                  # noqa: E402
from psxconv import convert as C                   # noqa: E402


def sort_maps(names):
    def key(n):
        m = re.match(r"E(\d)M(\d)$", n)
        if m:
            return (0, int(m.group(1)), int(m.group(2)))
        m = re.match(r"MAP(\d+)$", n)
        return (1, int(m.group(1)), 0) if m else (2, 0, 0)
    return sorted(names, key=key)


def source_maps(a):
    paths = ([a.iwad] if a.iwad else []) + (a.pwad or [])
    if not paths:
        sys.exit("give --iwad and/or --pwad")
    maps = {}
    for p in paths:
        for n, l in find_maps(Wad.load(p)):
            maps[n] = l
    return maps


def cmd_extract(a):
    from tools.psxiso import Disc
    d = Disc(a.disc)
    n = 0
    for p, lba, size in d.walk():
        up = p.upper()
        if up.endswith("PSXDOOM.WAD") or re.search(r"/MAP\d\d\.(WAD|ROM)$", up):
            dst = os.path.join(a.out, p.strip("/"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "wb").write(d.read(lba, size))
            n += 1
    print("extracted %d file(s) to %s" % (n, a.out))
    return 0


def cmd_convert(a):
    src = source_maps(a)
    maps = [m.strip().upper() for m in a.maps.split(",")] if a.maps else sort_maps(src)
    walls = flats = None
    if a.psxwad:
        w = PsxWad.load(a.psxwad)
        walls = [l.name for l in w.range("T_START", "T_END")]
        flats = [l.name for l in w.range("F_START", "F_END")]
    tm = C.TextureMapper(walls, flats)
    os.makedirs(a.out, exist_ok=True)
    report = []
    for i, name in enumerate(maps):
        if name not in src:
            print("  %s: not found, skipped" % name)
            continue
        num = a.first + i
        pc = PCMap.from_lumps(name, src[name])
        lumps, rep = C.convert(pc, tm, sky=a.sky or C.default_sky(name))
        C.check_limits(lumps, rep)
        data = C.map_wad(lumps, num, compress=not a.no_compress)
        open(os.path.join(a.out, "MAP%02d.WAD" % num), "wb").write(data)
        hows = {}
        for (pcn, psx, how), n in rep.textures.items():
            hows[how] = hows.get(how, 0) + 1
        print("  %-6s -> MAP%02d.WAD  %6d bytes  %4d lines  textures %s  warnings=%d" % (
            name, num, len(data), len(lumps["LINEDEFS"]) // 14, hows, len(rep.warnings)))
        report.append({"source": name, "map": "MAP%02d" % num, "bytes": len(data), "fixes": rep.fixes,
                       "warnings": rep.warnings, "things": dict(rep.things), "specials": dict(rep.specials),
                       "textures": sorted("%s -> %s (%s)" % k for k in rep.textures)})
    json.dump(report, open(os.path.join(a.out, "report.json"), "w"), indent=1)
    return 0


def cmd_info(a):
    walls = flats = None
    if a.psxwad:
        w = PsxWad.load(a.psxwad)
        walls = [l.name for l in w.range("T_START", "T_END")]
        flats = [l.name for l in w.range("F_START", "F_END")]
    m = PsxMap.load(a.map, walls, flats)
    print("%s: %d things, %d lines, %d sides, %d vertices, %d sectors (%s format)" % (
        a.map, len(m.things), len(m.lines), len(m.sides), len(m.verts), len(m.sectors),
        "Final Doom" if m.final else "PSX Doom"))
    print("lump sizes:", {k: len(v) for k, v in m.lumps.items() if v})
    if walls:
        missing = sorted({t for s in m.sides for t in s[2:5] if t != "-" and t not in walls} |
                         {s[k] for s in m.sectors for k in ("floorpic", "ceilpic") if s[k] not in flats})
        print("names not in PSXDOOM.WAD:", missing or "none")
    return 0


def cmd_list(a):
    for n in sort_maps(source_maps(a)):
        print(n)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("extract", help="copy PSXDOOM.WAD and the map files off your PSX Doom disc image")
    e.add_argument("--disc", required=True, help="the data track (.bin, raw 2352-byte sectors) or an .iso")
    e.add_argument("--out", required=True)
    e.set_defaults(fn=cmd_extract)
    c = sub.add_parser("convert", help="write MAPnn.WAD files for PsyDoom's -datadir")
    c.add_argument("--iwad")
    c.add_argument("--pwad", action="append")
    c.add_argument("--maps")
    c.add_argument("--first", type=int, default=1, help="PSX map number of the first map (default 1)")
    c.add_argument("--psxwad", help="your PSXDOOM.WAD: names are checked against it")
    c.add_argument("--sky", type=int, choices=[1, 2, 3, 4, 5, 6, 7, 9], help="PSX sky F_SKYnn for every map")
    c.add_argument("--no-compress", action="store_true", help="store lumps uncompressed (PsyDoom only)")
    c.add_argument("--out", required=True)
    c.set_defaults(fn=cmd_convert)
    i = sub.add_parser("info", help="read back a PSX map WAD (PSX Doom .WAD or Final Doom .ROM)")
    i.add_argument("--map", required=True)
    i.add_argument("--psxwad")
    i.set_defaults(fn=cmd_info)
    li = sub.add_parser("list")
    li.add_argument("--iwad")
    li.add_argument("--pwad", action="append")
    li.set_defaults(fn=cmd_list)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
