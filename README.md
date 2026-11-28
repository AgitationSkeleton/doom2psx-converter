# doom2psx

Converts Doom and Doom II maps into **PlayStation Doom maps** (`MAPxx.WAD`, the original PSX Doom
format) for [PsyDoom](https://github.com/BodbDearg/PsyDoom), the PC port of PlayStation Doom.

The converter follows what the PlayStation versions actually did to the PC levels. That was measured
by comparing every PSX Doom and PSX Final Doom map with its PC original ([research](#research-how-the-psx-maps-differ)):

- textures are renamed to the PSX set;
- light is rescaled, and liquid floors get coloured light;
- spectres become the PSX's blended demons, and monsters the PSX lacks are replaced;
- the BSP and LEAFS are rebuilt, and every lump is compressed as on the disc.

- Pure Python 3 (standard library only).
- Input: vanilla Doom / Doom II binary maps (Boom generalized specials are dropped).
- Output: one `MAPnn.WAD` per map, plus `report.json`.

**No game data is included.** You supply your own PC IWAD/PWADs and your own PSX Doom disc image.
The texture table in `data/` holds texture *names* only.

![Doom E1M1, isometric: PC original, official PSX version, converted](showcase/img/iso/doom_e1m1.jpg)

More comparisons (isometric renders of 16 levels, and in-engine screenshots):
[showcase/README.md](showcase/README.md).

## Quick start

```sh
# 1. Copy PSXDOOM.WAD (and the original maps, for comparison) off your PSX Doom disc image
python doom2psx.py extract --disc "Doom (USA) (Track 1).bin" --out psxdata

# 2. Convert Doom II MAP01-MAP03 into PSX MAP01-MAP03
python doom2psx.py convert --iwad DOOM2.WAD --maps MAP01,MAP02,MAP03 --first 1 \
    --psxwad psxdata/PSXDOOM/ABIN/PSXDOOM.WAD --out mymod

# 3. Play them (they replace MAP01-MAP03 of the game).
#    Copy ALLMAPS.LCD from PsyDoom's extras/psydoom_mapping into mymod first.
PsyDoom -datadir mymod -warp 1
```

| command | what it does |
|---|---|
| `extract --disc D --out DIR` | Copies `PSXDOOM.WAD` and the `MAPxx.WAD/.ROM` files off a PSX Doom or Final Doom disc image (.bin with raw 2352-byte sectors, or .iso). |
| `convert --iwad I [--pwad P] --out DIR` | Writes `MAPnn.WAD` and `report.json`. Options: `--maps`, `--first N`, `--psxwad` (check every name against your PSXDOOM.WAD), `--sky 1-7,9`, `--no-compress`. |
| `info --map F [--psxwad W]` | Reads a PSX map back (PSX Doom `.WAD` or Final Doom `.ROM`): counts, lump sizes, and names missing from the WAD. |
| `list --iwad I [--pwad P]` | Lists the maps in the source WADs. |

## What the converter does

| | PC map | PSX map written | why |
|---|---|---|---|
| Geometry | BSP from the PC map | BSP, SEGS, SSECTORS, NODES, **LEAFS**, BLOCKMAP and REJECT rebuilt; vertices in 16.16 fixed point | PSX maps carry a convex polygon per subsector (LEAFS), which the renderer draws from |
| Compression | none | every lump LZSS-compressed (`--no-compress` for PsyDoom only) | as on the disc |
| Wall textures and flats | PC names | PSX names from `data/texture_map.json`, then by name family, then a default | the PSX renamed every texture and has fewer |
| Switches | SW1/SW2 | the PSX switch pair, keeping the on/off state; offsets and pegging as on PC | PSX switches are ordinary wall textures (no separate overlay as in Doom 64) |
| 2-sided middles | drawn see-through | `ML_MIDMASKED` (0x200) set | PSX flag for masked middles |
| Light | 0-255 | `0.61 × PC + 18` | least-squares fit over 11 691 sectors the PSX kept from the PC |
| Coloured light | none | liquid and teleporter floors get the colour (`colorid`) PSX maps use on them (water: blue) | |
| Sky | SKY1-4 | F_SKYnn chosen the way PSX Doom does: E1 → 01, E2 → 02, E3 → 09, E4 → 07, Doom II MAP01-11 → 04, MAP12-20 → 05, MAP21+ → 06 | |
| Spectre (58) | own type | demon 3002 with the blend flags 0xE0 | that is how PSX Doom stores its spectres |
| Arch-vile (64) | | hell knight | no arch-vile on PSX; 64 is a decoration there |
| Wolfenstein SS (84) | | zombieman | |
| Keen, Icon of Sin, dead lost soul | | dropped | not on PSX |
| Dead player (15) | | bloody mess (10) | |
| Player 3/4 starts | | dropped | PSX Doom has 2 players |
| Line / sector specials | vanilla | kept; Boom generalized types dropped | PSX Doom uses the vanilla specials, except Doom II's 128-132 and 138-141, which only PsyDoom implements (logged) |

`report.json` lists, per map, every texture choice and how it was made (`table`, `family`,
`default`), the things replaced or dropped, the specials dropped, and limit warnings.

### Limits checked

- **64 KiB per map lump** on the original hardware (no official map lump is bigger than 64 020 bytes).
- **Texture variety:** the official maps use at most 23 wall textures and 17 flats each, which had to
  fit the PlayStation's 1 MiB of VRAM. Converted maps usually use more and get a warning.

PsyDoom removes both limits, so the warnings matter only for real hardware or emulators running the
original game. Maps for original hardware also need `MAPTEXnn.IMG` / `MAPSPRnn.IMG` texture archives,
which this tool does not build.

## Research: how the PSX maps differ

`research/measure.py` reads the PSX maps and the PC IWADs (including the Master Levels) and matches
every PSX map to its PC original by geometry: PSX linedefs are looked up in each PC map, allowing for
a whole-map translation. `research/report.py` writes [research/PSX_VS_PC.md](research/PSX_VS_PC.md),
the per-map table of measured counts (lines, sectors, things, monsters, wall textures, flats, light
levels, coloured sectors). Level names come from PsyDoom's map info.

### Matching

- **PSX Doom: 47 of 59 maps** come from a PC map. Most keep 60-100 % of their lines unchanged; some
  were moved as a whole (Doom II MAP01 and MAP02 by about 1700 × 2000 units).
- **12 maps are PlayStation-only:** MAP16 Hell Gate, MAP17 Hell Keep (E3M1's name, not its layout),
  MAP29 Twilight Descends, MAP30 Threshold of Pain, MAP54 Redemption Denied, MAP57 The Marshes,
  MAP58 The Mansion and MAP59 Club Doom. Each shares no more than 3 % of its lines with any PC map,
  even allowing rotation and mirroring.
- **PSX Final Doom: 27 of 30 maps match.** MAP01-13 come from the Master Levels, MAP14-24 from TNT and
  MAP25-30 from Plutonia.
  - MAP14 System Control and MAP15 Human Barbeque keep only 28 % and 11 % of TNT MAP01 and MAP02.
  - MAP10 Paradox does not match the Master Levels' `PARADOX.WAD` (under 1 % of lines).

### Findings

- **Geometry:** linedefs median −6 %, sectors −5 %, vertices +5 % (more BSP splits). Large maps were
  cut hard: E2M7 −57 % of its lines, E2M5 −49 %.
- **Textures:**
  - Every texture was renamed. PSX Doom has 413 walls and 124 flats; Final Doom has 481 and 125.
  - 386 of the 413 walls are 64×128; the others are 16, 128 or 256 wide, all 128 tall.
  - A map uses a median 45 % as many distinct wall textures as its PC original, and 59 % as many flats.
  - On sidedefs that survive unchanged, a PC texture maps to one dominant PSX texture (for half of
    the 422 PC names seen, at least 72 % of their sides use the same PSX name). For example,
    BROWN1 → BRICK20, ASHWALL3 → ROCK15, CEIL3_5 → GRATE.
- **Light:**
  - `PSX ≈ 0.61 × PC + 18` over 11 691 matched sectors, with a wide spread from hand re-lighting.
  - 42 % of PSX sectors use a coloured light (`colorid` into the 256-entry `LIGHTS` lump). Water is
    mostly blue (colorid 235).
- **Things:**
  - Thing counts are about the same (median −3 %).
  - No arch-vile on either disc, and no spider mastermind in matched maps (one appears in the
    PSX-only MAP54).
  - Barons, mancubi and pain elementals were thinned out. In Final Doom, 54 barons became 3, 57
    mancubi became 3, and hell knights went from 118 to 146. There are 22 cyberdemons in the
    matched PC maps and 4 on PSX.
  - Spectres are demons with blend flags (484 blended things in total).
- **Wall pegging and switches:** PsyDoom's wall renderer (`r_segs.cpp`) pegs walls as PC Doom does:
  a middle texture ignores `ML_DONTPEGTOP` (unlike Doom 64, which anchors it to height 0), and a
  switch is drawn from its wall texture. The converter therefore keeps PC offsets and pegging. On the
  PSX Doom sides that match a Doom / Doom II side, 88 % of upper-unpegged middles keep the flag and
  91 % their row offset; 85 % of switch sides keep their row offset (96 % their column offset). The
  others were re-aligned by hand where the PSX switch art puts its button elsewhere. The converter
  does not do this, so such a button can sit off-centre (Doom II MAP01's lift switch shows split
  across the edges of its 64-unit wall).
- **PSX-only line flags:** masked middle (431 lines), translucent middle (109), fixed-height middle
  (108, Final Doom fences) and block projectiles (45).
- **Map format:** PSX Doom stores texture names (30-byte sidedefs, 28-byte sectors). PSX Final Doom
  (`.ROM`) stores texture indexes instead (12- and 16-byte records). Every lump is LZSS-compressed.
  No map lump exceeds 64 020 bytes.

`tools/build_texmap.py` turns the measured correspondences into `data/texture_map.json`, keeping
only names that exist in PSX Doom's PSXDOOM.WAD.

## Files

```
doom2psx.py                 CLI
psxconv/                    library: convert.py, psxmap.py (reader), psxwad.py (WAD + LZSS),
                            nodebuild.py (BSP + LEAFS), pcmap.py, wad.py
data/texture_map.json       PC -> PSX texture/flat names (names and vote counts only)
research/                   measure.py, report.py, PSX_VS_PC.md, psx_level_names.json
tools/psxiso.py             ISO9660 reader for PlayStation disc images
tools/build_texmap.py       builds data/texture_map.json from research/measure.py output
showcase/                   comparison images (isometric renders, screenshots) and the screenshot tools (incl. psyshot.patch)
```

## Licence and credits

GPL-3.0-or-later (see `LICENSE`).

- The map formats, thing list, sky and switch names and the LZSS scheme follow **PsyDoom** by
  Darragh Coy (BodbDearg), GPL-3.0. `showcase/tools/psyshot.patch` is a patch to PsyDoom.
  `research/psx_level_names.json` was extracted from PsyDoom's map info.
- The node builder (`psxconv/nodebuild.py`) comes from the doom2doom64 converter, which is GPL-3
  because of its DOOM64-RE-derived code.
- The PC screenshots were made with a harness built on **Chocolate Doom** (GPL-2.0-or-later).
- Doom, Doom II and the PlayStation versions are trademarks of their owners. This project contains
  no game data.
