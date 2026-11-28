"""List / extract files from a PlayStation CD image (.bin, raw 2352-byte sectors, or .iso).

    python psxiso.py list    "Doom (USA) (Track 1).bin"
    python psxiso.py extract "Doom (USA) (Track 1).bin" OUTDIR [--match MAP]
"""
import os
import struct
import sys


class Disc:
    def __init__(self, path):
        self.f = open(path, "rb")
        size = os.path.getsize(path)
        self.raw = size % 2352 == 0 and size % 2048 != 0 or self._looks_raw()

    def _looks_raw(self):
        self.f.seek(0)
        return self.f.read(12) == b"\x00" + b"\xff" * 10 + b"\x00"

    def sector(self, lba):
        if self.raw:
            self.f.seek(lba * 2352)
            s = self.f.read(2352)
            mode = s[15]
            return s[24:24 + 2048] if mode == 2 else s[16:16 + 2048]
        self.f.seek(lba * 2048)
        return self.f.read(2048)

    def read(self, lba, n):
        out = bytearray()
        while len(out) < n:
            out += self.sector(lba)
            lba += 1
        return bytes(out[:n])

    def walk(self):
        pvd = self.sector(16)
        assert pvd[1:6] == b"CD001", "no ISO9660 volume descriptor"
        root = pvd[156:156 + 34]
        yield from self._dir(root, "")

    def _dir(self, rec, path):
        lba, size = struct.unpack_from("<I", rec, 2)[0], struct.unpack_from("<I", rec, 10)[0]
        data = self.read(lba, size)
        i = 0
        while i < len(data):
            n = data[i]
            if n == 0:
                i = (i // 2048 + 1) * 2048
                continue
            r = data[i:i + n]
            name = r[33:33 + r[32]].decode("latin1").split(";")[0]
            if name not in ("\x00", "\x01"):
                full = path + "/" + name
                if r[25] & 2:
                    yield from self._dir(r, full)
                else:
                    yield full, struct.unpack_from("<I", r, 2)[0], struct.unpack_from("<I", r, 10)[0]
            i += n


def main():
    cmd, img = sys.argv[1], sys.argv[2]
    d = Disc(img)
    if cmd == "list":
        for p, lba, size in d.walk():
            print("%8d %s" % (size, p))
    else:
        out = sys.argv[3]
        match = sys.argv[sys.argv.index("--match") + 1].upper() if "--match" in sys.argv else ""
        for p, lba, size in d.walk():
            if match and match not in p.upper():
                continue
            dst = os.path.join(out, p.strip("/"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "wb").write(d.read(lba, size))
            print("extracted", p)


if __name__ == "__main__":
    main()
