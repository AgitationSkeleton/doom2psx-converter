"""PC Doom / Doom II map (vanilla binary format) -> PSX Doom map WAD (MAPxx.WAD, original PSX Doom
format, as loaded by the PlayStation game and by PsyDoom).

What changes (see README, "How the PSX maps differ"):
  * geometry: BSP, SEGS, SSECTORS, NODES, LEAFS, BLOCKMAP, REJECT rebuilt; vertices in 16.16 fixed;
  * textures/flats: renamed to the PSX set (data/texture_map.json, then name families, then defaults);
  * light: PSX level = 0.61 * PC + 18 (fit over 11 691 matched sectors); liquid floors get the
    colour the PSX maps use for them (sector colorid);
  * things: spectres -> demons with the PSX blend flags, arch-vile / SS / Keen / Icon of Sin replaced or
    dropped, everything else checked against the PSX thing list;
  * every lump LZSS-compressed, as on the disc.
"""
import collections
import json
import math
import os
import re
import struct

from .nodebuild import NodeBuilder, build_blockmap, build_reject
from .psxwad import PsxWad, Lump

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# PSX Doom thing types (PsyDoom game/Doom/Game/info.cpp, without its PsyDoom-only additions)
PSX_THINGS = {1, 2, 11, 3004, 9, 66, 67, 65, 3001, 3002, 3005, 3003, 69, 3006, 7, 68, 16, 71, 2035, 14,
              2018, 2019, 2014, 2015, 5, 13, 6, 39, 38, 40, 2011, 2012, 2013, 2022, 2023, 2024, 2025, 2026, 2045,
              83, 2007, 2048, 2010, 2046, 2047, 17, 2008, 2049, 8, 2006, 2002, 2005, 2003, 2004, 2001, 82, 85, 86,
              2028, 30, 31, 32, 33, 37, 36, 41, 42, 43, 44, 45, 46, 55, 56, 57, 47, 48, 34, 35, 49, 50, 51, 52,
              59, 60, 61, 53, 62, 63, 22, 18, 21, 20, 19, 10, 12, 28, 29, 24, 27, 25, 26, 54, 70, 73, 74, 75, 76,
              77, 78, 79, 80, 81}
# PC things that do not exist on PSX: (replacement or None, note)
THING_SWAPS = {
    58: (3002, "spectre -> demon with the PSX blend flags (how PSX Doom draws spectres)"),
    64: (69, "arch-vile -> hell knight (no arch-vile on PSX; doomednum 64 is a decoration there)"),
    84: (3004, "Wolfenstein SS -> zombieman"),
    72: (None, "Commander Keen dropped"),
    3: (None, "player 3 start dropped (PSX Doom has 2 players)"),
    15: (10, "dead player -> bloody mess (no dead-player thing on PSX)"),
    23: (None, "dead lost soul dropped (invisible; not on PSX)"),
    4: (None, "player 4 start dropped (PSX Doom has 2 players)"),
    88: (None, "Icon of Sin brain dropped"),
    89: (None, "Icon of Sin shooter dropped"),
    87: (None, "Icon of Sin target dropped"),
}
SPECTRE_FLAGS = 0xE0          # MTF_BLEND_ON + blend mode bits, the value PSX Doom uses on its spectres
LIQUIDS = re.compile(r"^(NUKAGE|FWATER|LAVA|BLOOD|SLIME|GATE)")
ML_MIDMASKED = 0x200
# PC Doom II line specials the original PSX engine lacks; PsyDoom added them back (p_spec.cpp, p_switch.cpp)
PSYDOOM_ONLY_SPECIALS = {128, 129, 130, 131, 132, 138, 139, 140, 141}


def default_sky(mapname):
    """The PSX sky PSX Doom uses for maps with this PC sky (measured: E1 -> F_SKY01, E2 -> 02, E3 -> 09,
    E4 -> 07; Doom II MAP01-11 -> 04, MAP12-20 -> 05, MAP21+ -> 06)."""
    m = re.match(r"E(\d)M\d", mapname)
    if m:
        return {1: 1, 2: 2, 3: 9, 4: 7}.get(int(m.group(1)), 1)
    m = re.match(r"MAP(\d+)", mapname)
    n = int(m.group(1)) if m else 1
    return 4 if n < 12 else 5 if n < 21 else 6


def psx_light(level):
    """PC light level -> PSX light level (least-squares fit over the maps PSX Doom kept from the PC)."""
    return max(0, min(255, int(round(0.61 * level + 18))))


class Report:
    def __init__(self):
        self.fixes, self.warnings = [], []
        self.textures = collections.Counter()      # (pc, psx, how)
        self.things = collections.Counter()
        self.specials = collections.Counter()


class TextureMapper:
    def __init__(self, psx_walls=None, psx_flats=None, table=None):
        self.t = json.load(open(table or os.path.join(DATA_DIR, "texture_map.json")))
        self.walls = set(psx_walls) if psx_walls else None
        self.flats = set(psx_flats) if psx_flats else None

    def _ok(self, name, kind):
        s = self.walls if kind == "wall" else self.flats
        return s is None or name in s

    def resolve(self, name, kind):
        """-> (psx name, how)"""
        if not name or name == "-":
            return "-", "empty"
        if kind == "flat" and name.startswith("F_SKY"):
            return None, "sky"
        table = self.t["walls" if kind == "wall" else "flats"]
        fam = self.t["wall_families" if kind == "wall" else "flat_families"]
        pick, how = None, None
        if name in table and self._ok(table[name]["psx"], kind):
            pick, how = table[name]["psx"], "table"
        else:
            f = re.sub(r"[0-9_]+[A-Z]?$", "", name) or name
            while f and pick is None:
                if f in fam and self._ok(fam[f], kind):
                    pick, how = fam[f], "family"
                f = f[:-1] if len(f) > 3 else ""
        if pick is None:
            pick, how = self.t["defaults"]["walls" if kind == "wall" else "flats"], "default"
        if kind == "wall":
            # keep switch state: PC SW2xxx (on) must stay SW2 on PSX, SW1xxx (off) SW1
            if name.startswith("SW2") and pick.startswith("SW1") and self._ok("SW2" + pick[3:], kind):
                pick = "SW2" + pick[3:]
            elif name.startswith("SW1") and pick.startswith("SW2") and self._ok("SW1" + pick[3:], kind):
                pick = "SW1" + pick[3:]
        return pick, how


def convert(pc, tm, sky=1, rep=None):
    """pc: PCMap (vanilla format).  Returns (dict of lump name -> bytes, Report)."""
    rep = rep or Report()
    if pc.format != "doom":
        rep.warnings.append("Hexen-format map: specials and thing args are not converted (vanilla format expected)")
    skyname = "F_SKY%02d" % sky
    # ---- vertices / lines (drop zero-length lines)
    verts = [tuple(v) for v in pc.verts]
    lines = []
    for l in pc.lines:
        if verts[l.v1] == verts[l.v2]:
            rep.fixes.append("removed zero-length linedef at %s" % (verts[l.v1],))
            continue
        lines.append(l)

    class _L:
        __slots__ = ("v1", "v2", "flags", "special", "tag", "side0", "side1")

    class _S:
        __slots__ = ("sector",)

    nl, ns = [], []
    for l in lines:
        x = _L()
        x.v1, x.v2, x.flags, x.special, x.tag, x.side0, x.side1 = l.v1, l.v2, l.flags & 0x1FF, l.special, l.tag, \
            l.side0, l.side1
        if x.side0 >= 0 and x.side1 >= 0:
            x.flags |= 4
        if x.special >= 0x2F80 or x.special > 141:
            rep.specials["line %d (Boom generalized / unknown) dropped" % x.special] += 1
            x.special = 0
        if x.special in PSYDOOM_ONLY_SPECIALS:
            rep.specials["line %d kept: only PsyDoom implements it (the original PSX game lacks it)" % x.special] += 1
        nl.append(x)
    for s in pc.sides:
        y = _S()
        y.sector = s.sector
        ns.append(y)
    nb = NodeBuilder([(float(a), float(b)) for a, b in verts], nl, ns, rep.warnings)
    nb.run()
    if nb.unmatched:
        rep.warnings.append("%d segs could not be placed on their leaf polygon" % nb.unmatched)
    vx, vy = nb.vxf, nb.vyf

    # ---- sidedefs
    def tex(name, kind):
        p, how = tm.resolve(name, kind)
        if p not in (None, "-"):
            rep.textures[(("F:" if kind == "flat" else "") + name, p, how)] += 1
        return p

    sides = bytearray()
    for li, l in enumerate(nl):
        two = l.side0 >= 0 and l.side1 >= 0
        for sn in (l.side0, l.side1):
            if sn < 0:
                continue
            s = pc.sides[sn]
            if two and s.mid not in ("", "-"):
                l.flags |= ML_MIDMASKED          # 2-sided middle: drawn masked on PSX
    for s in pc.sides:
        sides += struct.pack("<hh8s8s8sh", s.xoff, s.yoff, tex(s.top, "wall").encode()[:8],
                             tex(s.bottom, "wall").encode()[:8], tex(s.mid, "wall").encode()[:8], s.sector)
    # ---- sectors
    colors = tm.t.get("floor_colorid", {})
    secs = bytearray()
    for s in pc.sectors:
        fp = tex(s.floorpic, "flat") or skyname
        cp = tex(s.ceilpic, "flat") or skyname
        cid = colors.get(s.floorpic, 0) if LIQUIDS.match(s.floorpic) else 0
        special = s.special if s.special <= 17 else 0
        if special != s.special:
            rep.specials["sector %d (Boom generalized) dropped" % s.special] += 1
        secs += struct.pack("<hh8s8sBBhhH", s.floorh, s.ceilh, fp.encode()[:8], cp.encode()[:8],
                            psx_light(s.light), cid, special, s.tag, 0)
    # ---- things
    things = bytearray()
    for t in pc.things:
        ty, opt = t.type, t.flags & 0x1F
        if ty in THING_SWAPS:
            new, note = THING_SWAPS[ty]
            rep.things[note] += 1
            if new is None:
                continue
            if ty == 58:
                opt |= SPECTRE_FLAGS
            ty = new
        if ty not in PSX_THINGS:
            rep.things["type %d dropped (not in PSX Doom)" % ty] += 1
            continue
        things += struct.pack("<5h", t.x, t.y, t.angle, ty, opt)
    # ---- lines
    lumpl = bytearray()
    for l in nl:
        lumpl += struct.pack("<hhhhhHH", l.v1, l.v2, l.flags, l.special, l.tag,
                             l.side0 & 0xFFFF, l.side1 & 0xFFFF)
    lumpv = b"".join(struct.pack("<ii", int(round(x * 65536)), int(round(y * 65536))) for x, y in zip(vx, vy))
    segs = b"".join(struct.pack("<HHhHhh", *s) for s in nb.out_segs)
    ss = b"".join(struct.pack("<hh", n, f) for n, f in nb.out_ss)
    nodes = bytearray()
    for (px, py, dx, dy, bbf, bbb, cf, cb) in nb.out_nodes:
        nodes += struct.pack("<4h", px, py, dx, dy) + struct.pack("<8h", *(list(bbf) + list(bbb))) + \
            struct.pack("<HH", cf & 0xFFFF, cb & 0xFFFF)
    leafs = bytearray()
    for leaf in nb.out_leafs:
        leafs += struct.pack("<H", len(leaf))
        for v, sg in leaf:
            leafs += struct.pack("<hh", v, sg)
    bm, _ = build_blockmap(vx, vy, nl)
    blockmap = b"".join(struct.pack("<h", w) for w in bm)
    reject = build_reject(len(pc.sectors))
    lumps = collections.OrderedDict([("THINGS", bytes(things)), ("LINEDEFS", bytes(lumpl)),
                                     ("SIDEDEFS", bytes(sides)), ("VERTEXES", lumpv), ("SEGS", segs),
                                     ("SSECTORS", ss), ("NODES", bytes(nodes)), ("SECTORS", bytes(secs)),
                                     ("REJECT", bytes(reject)), ("BLOCKMAP", blockmap), ("LEAFS", bytes(leafs))])
    return lumps, rep


def map_wad(lumps, mapnum, compress=True):
    w = PsxWad([Lump("MAP%02d" % mapnum, b"")] + [Lump(k, v) for k, v in lumps.items()] + [Lump("ENDOFWAD", b"")])
    return w.to_bytes(compress=set(lumps) if compress else ())


def check_limits(lumps, rep):
    """Limits of the original PlayStation engine (PsyDoom lifts them)."""
    for k, v in lumps.items():
        if len(v) > 65536:
            rep.warnings.append("PSX limit: %s is %d bytes (> 64 KiB per map lump on the original hardware; "
                                "fine in PsyDoom)" % (k, len(v)))
    walls = {t[1] for t in rep.textures if not t[0].startswith("F:")}
    flats = {t[1] for t in rep.textures if t[0].startswith("F:")}
    if len(walls) > 23 or len(flats) > 17:
        rep.warnings.append("PSX VRAM: %d wall textures and %d flats (PSX Doom's own maps use at most 23 and 17; "
                            "may overflow the 1 MiB texture cache on original hardware; fine in PsyDoom)"
                            % (len(walls), len(flats)))
