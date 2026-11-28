"""Make the PC vs official PSX vs converted comparison images listed in showcase/maps.json.

    python showcase/tools/make_showcase.py --pcshot pcshot.exe --psydoom PsyDoom.exe (with the psyshot patch)
        --pc-dir DIR_WITH_IWADS --cue "Doom.cue" --psxwad PSXDOOM.WAD --allmaps-lcd ALLMAPS.LCD --work WORKDIR

pcshot:  headless Chocolate Doom renderer (doom2doom64-converter/showcase/tools/pcshot).
psyshot: PsyDoom built with tools/psyshot.patch: `-headless -warp N -shot file.ppm -shottic T` renders one
         frame with PsyDoom's classic (PSX) renderer into the emulated PSX VRAM and saves it; no window.
"""
import argparse
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError("%s failed: %s %s" % (cmd[0], r.stdout[-400:], r.stderr[-400:]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pcshot", required=True)
    ap.add_argument("--psydoom", required=True)
    ap.add_argument("--pc-dir", required=True)
    ap.add_argument("--cue", required=True)
    ap.add_argument("--psxwad", required=True)
    ap.add_argument("--allmaps-lcd", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", default=os.path.join(ROOT, "showcase", "img"))
    a = ap.parse_args()
    spec = json.load(open(os.path.join(ROOT, "showcase", "maps.json")))
    os.makedirs(a.out, exist_ok=True)
    for m in spec["maps"]:
        work = os.path.join(a.work, m["id"])
        mod = os.path.join(work, "mod")
        os.makedirs(mod, exist_ok=True)
        iwad = os.path.join(a.pc_dir, m["iwad"])
        pc = os.path.join(work, "pc.ppm")
        run([a.pcshot, "-iwad", iwad, "-map", m["pc"], "-out", pc])
        run([sys.executable, os.path.join(ROOT, "doom2psx.py"), "convert", "--iwad", iwad, "--maps", m["pc"],
             "--first", str(m["psx"]), "--psxwad", a.psxwad, "--out", mod])
        with open(a.allmaps_lcd, "rb") as f, open(os.path.join(mod, "ALLMAPS.LCD"), "wb") as g:
            g.write(f.read())
        off = os.path.join(work, "official.ppm")
        ours = os.path.join(work, "converted.ppm")
        run([a.psydoom, "-headless", "-cue", a.cue, "-warp", str(m["psx"]), "-skill", "2", "-shot", off,
             "-shottic", "10"])
        run([a.psydoom, "-headless", "-cue", a.cue, "-datadir", mod, "-warp", str(m["psx"]), "-skill", "2",
             "-shot", ours, "-shottic", "10"])
        ims = [Image.open(pc).convert("RGB").resize((426, 320), Image.NEAREST)]
        for p in (off, ours):        # PSX frame is 256x240 shown at 4:3
            ims.append(Image.open(p).convert("RGB").resize((426, 320), Image.NEAREST))
        im = Image.new("RGB", (426 * 3 + 16, 320 + 28), (16, 16, 16))
        d = ImageDraw.Draw(im)
        for i, (x, lab) in enumerate(zip(ims, ("PC original", "official PSX (MAP%02d)" % m["psx"],
                                                 "converted from PC by doom2psx"))):
            im.paste(x, (i * 434, 28))
            d.text((i * 434 + 6, 8), "%s - %s" % (m["title"], lab), fill=(255, 220, 120))
        dst = os.path.join(a.out, m["id"] + ".png")
        im.save(dst, optimize=True)
        print("wrote", dst)


if __name__ == "__main__":
    main()
