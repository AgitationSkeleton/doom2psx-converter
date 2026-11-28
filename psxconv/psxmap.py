"""PSX Doom map data (MAPxx.WAD, original PSX Doom format; MAPxx.ROM, PSX Final Doom format).

Lumps (PsyDoom game/Doom/Game/doomdata.h):
  THINGS    10 bytes  x, y, angle, type, options                         (as PC)
  LINEDEFS  14 bytes  v1, v2, flags, special, tag, side0, side1          (as PC; PSX flag bits 0x200-0x1000)
  SIDEDEFS  30 bytes  xoff, yoff, top[8], bottom[8], mid[8], sector      (Doom: texture names)
            12 bytes  xoff, yoff, top, bottom, mid, sector               (Final Doom: texture indexes)
  VERTEXES   8 bytes  x, y as 16.16 fixed point
  SEGS      12 bytes  v1, v2, angle, linedef, side, offset
  SSECTORS   4 bytes  numsegs, firstseg
  NODES     28 bytes  x, y, dx, dy, bbox[2][4], children[2]
  SECTORS   28 bytes  floorh, ceilh, floorpic[8], ceilpic[8], light(u8), colorid(u8), special, tag, flags(u16)
            16 bytes  floorh, ceilh, floorpic, ceilpic, light(u8), colorid(u8), special, tag, flags(u16)  (Final)
  REJECT, BLOCKMAP  as PC
  LEAFS     per subsector: u16 numedges, then numedges x (int16 vertex, int16 seg)
"""
import struct

from .psxwad import PsxWad, Lump


def _name(b):
    return b.split(b"\0")[0].decode("latin1").upper()


class PsxMap:
    def __init__(self):
        self.things = []      # (x, y, angle, type, options)
        self.lines = []       # [v1, v2, flags, special, tag, s0, s1]
        self.sides = []       # [xoff, yoff, top, bottom, mid, sector]  (names)
        self.verts = []       # (x, y) 16.16 fixed
        self.sectors = []     # dict
        self.final = False
        self.lumps = {}

    @classmethod
    def load(cls, path, textures=None, flats=None):
        """textures/flats: name lists (T_START..T_END / F_START..F_END of PSXDOOM.WAD), needed to
        turn Final Doom indexes into names."""
        w = PsxWad.load(path)
        m = cls()
        m.lumps = {l.name: l.data for l in w.lumps}
        m.final = path.upper().endswith(".ROM")
        d = m.lumps["THINGS"]
        m.things = [struct.unpack_from("<5h", d, i) for i in range(0, len(d) - 9, 10)]
        d = m.lumps["LINEDEFS"]
        m.lines = [list(struct.unpack_from("<5hHH", d, i)) for i in range(0, len(d) - 13, 14)]
        for l in m.lines:
            l[5] = -1 if l[5] == 0xFFFF else l[5]
            l[6] = -1 if l[6] == 0xFFFF else l[6]
        d = m.lumps["VERTEXES"]
        m.verts = [struct.unpack_from("<ii", d, i) for i in range(0, len(d) - 7, 8)]
        d = m.lumps["SIDEDEFS"]
        tn = lambda i: (textures[i] if textures and 0 <= i < len(textures) else ("-" if i < 0 else "#%d" % i))
        fn = lambda i: (flats[i] if flats and 0 <= i < len(flats) else "#%d" % i)
        if m.final:
            for i in range(0, len(d) - 11, 12):
                xo, yo, t, b, mi, s = struct.unpack_from("<6h", d, i)
                m.sides.append([xo, yo, tn(t), tn(b), tn(mi), s])
        else:
            for i in range(0, len(d) - 29, 30):
                xo, yo, t, b, mi, s = struct.unpack_from("<hh8s8s8sh", d, i)
                m.sides.append([xo, yo, _name(t), _name(b), _name(mi), s])
        d = m.lumps["SECTORS"]
        if m.final:
            for i in range(0, len(d) - 15, 16):
                fh, ch, fp, cp, li, ci, sp, tg, fl = struct.unpack_from("<4hBBhhH", d, i)
                m.sectors.append({"floorh": fh, "ceilh": ch, "floorpic": fn(fp), "ceilpic": fn(cp), "light": li,
                                  "colorid": ci, "special": sp, "tag": tg, "flags": fl})
        else:
            for i in range(0, len(d) - 27, 28):
                fh, ch, fp, cp, li, ci, sp, tg, fl = struct.unpack_from("<hh8s8sBBhhH", d, i)
                m.sectors.append({"floorh": fh, "ceilh": ch, "floorpic": _name(fp), "ceilpic": _name(cp),
                                  "light": li, "colorid": ci, "special": sp, "tag": tg, "flags": fl})
        return m

    def ivert(self, i):
        x, y = self.verts[i]
        return (x >> 16, y >> 16)
