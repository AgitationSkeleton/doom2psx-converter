"""PlayStation Doom WAD files: PSXDOOM.WAD and the per-map MAPxx.WAD (Doom) / MAPxx.ROM (Final Doom).

Same IWAD layout as the PC, but a lump whose name has the high bit set in its first byte is
compressed with the Jaguar/PSX LZSS scheme, and its directory size is the uncompressed size.
"""
import struct


def decode_lzss(data):
    """Jaguar / PSX Doom LZSS (as in PsyDoom's w_wad.cpp decode)."""
    out = bytearray()
    i = 0
    getid = 0
    idbyte = 0
    while True:
        if not getid:
            idbyte = data[i]
            i += 1
        getid = (getid + 1) & 7
        if idbyte & 1:
            pos = (data[i] << 4) | (data[i + 1] >> 4)
            ln = (data[i + 1] & 0xF) + 1
            i += 2
            if ln == 1:
                break
            src = len(out) - pos - 1
            for k in range(ln):
                out.append(out[src + k])
        else:
            out.append(data[i])
            i += 1
        idbyte >>= 1
    return bytes(out)


def encode_lzss(data):
    """Greedy LZSS encoder producing the stream decode_lzss reads (window 4096, length 3..16)."""
    out = bytearray()
    i = 0
    n = len(data)
    heads = {}
    while True:
        flagpos = len(out)
        out.append(0)
        flags = 0
        for bit in range(8):
            if i >= n:
                # terminator: a copy with length 1
                flags |= 1 << bit
                out += bytes((0, 0))
                out[flagpos] = flags
                return bytes(out)
            best_len, best_pos = 0, 0
            if i + 2 < n:
                key = data[i:i + 3]
                for p in reversed(heads.get(key, [])[-48:]):
                    if i - p > 4096:
                        break
                    ln = 3
                    while ln < 16 and i + ln < n and data[p + ln] == data[i + ln]:
                        ln += 1
                    if ln > best_len:
                        best_len, best_pos = ln, p
                        if ln == 16:
                            break
            if best_len >= 3:
                dist = i - best_pos - 1
                flags |= 1 << bit
                out.append(dist >> 4)
                out.append(((dist & 0xF) << 4) | (best_len - 1))
                step = best_len
            else:
                out.append(data[i])
                step = 1
            for k in range(step):
                if i + k + 2 < n:
                    heads.setdefault(data[i + k:i + k + 3], []).append(i + k)
            i += step
        out[flagpos] = flags


class Lump:
    def __init__(self, name, data):
        self.name, self.data = name, data


class PsxWad:
    def __init__(self, lumps=None, ident=b"IWAD"):
        self.lumps = lumps or []
        self.ident = ident

    @classmethod
    def load(cls, path):
        buf = open(path, "rb").read()
        ident, n, off = struct.unpack_from("<4sii", buf)
        ents = [struct.unpack_from("<ii8s", buf, off + 16 * i) for i in range(n)]
        lumps = []
        for k, (fp, size, raw) in enumerate(ents):
            comp = raw[0] & 0x80
            name = (bytes([raw[0] & 0x7F]) + raw[1:]).split(b"\0")[0].decode("latin1").upper()
            if size == 0:
                data = b""
            elif comp:
                data = decode_lzss(buf[fp:])[:size]
            else:
                data = buf[fp:fp + size]
            lumps.append(Lump(name, data))
        return cls(lumps, ident)

    def names(self):
        return [l.name for l in self.lumps]

    def get(self, name):
        for l in self.lumps:
            if l.name == name:
                return l
        return None

    def range(self, start, end):
        n = self.names()
        if start not in n or end not in n:
            return []
        return self.lumps[n.index(start) + 1:n.index(end)]

    def to_bytes(self, compress=()):
        """compress: lump names to store LZSS-compressed (the original maps compress every lump)."""
        data = bytearray(12)
        dirents = []
        for l in self.lumps:
            pos = len(data)
            raw = l.name.encode("latin1")[:8].ljust(8, b"\0")
            body = l.data
            if l.name in compress and l.data:
                body = encode_lzss(l.data)
                raw = bytes([raw[0] | 0x80]) + raw[1:]
            data += body
            while len(data) % 4:
                data.append(0)
            dirents.append((pos if l.data else pos, len(l.data), raw))
        diroff = len(data)
        for fp, size, raw in dirents:
            data += struct.pack("<ii8s", fp, size, raw)
        struct.pack_into("<4sii", data, 0, self.ident, len(self.lumps), diroff)
        return bytes(data)
