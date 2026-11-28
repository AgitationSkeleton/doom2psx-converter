# Showcase: PC original vs official PlayStation version vs our conversion

> **These images are derived from copyrighted game content** (Doom and Doom II by id Software, and the
> PlayStation versions by Williams Entertainment / Midway, owned by their current rights holders).
> They are here only to show what the converter does. The repository's code does not include or need
> any of this content.

## Isometric views

Whole levels and areas seen from above at a 3/4 angle, three panels per image:

- **Left:** the PC map.
- **Middle:** the official PlayStation version of the level, from the PSX Doom (USA) disc.
- **Right:** the PC map converted by `doom2psx`.

All three panels are rendered from the game data with the same camera. The official PSX maps of Doom II
MAP01 and MAP02 are shifted as a whole; the renderer finds the shift from matching vertices and undoes it,
so the panels line up.

How they are rendered:

- A small software renderer reads each format directly: the PC map with its textures, flats and PLAYPAL;
  the PSX `MAPxx.WAD` (LZSS lumps, LEAFS) with the textures, the 15-bit palette and the `LIGHTS` lump of
  `PSXDOOM.WAD`.
- Orthographic camera. Ceilings are left out, walls are cut 96 units above the floor of the room they face,
  and walls that face away from the camera are not drawn, so the rooms can be seen into. Things are not drawn.
- Light comes from the map's own data, without distance fading: PC sectors are darkened by light level as
  Doom's colormaps are at mid range; PSX sectors use `light level x LIGHTS[colorid]`, modulating the texture the way the PlayStation GPU
  does (128 = unchanged), so the PSX's coloured sector lights show. Walls get the same mild directional
  shade in every panel, and all panels get the same display gamma (0.85).

Differences between the middle and right panels are differences between Williams' hand conversion and
ours: areas the PSX removed (E2M2 lost half of its lines), re-lit and coloured sectors, and other texture
choices.

![Doom E1M1 Hangar - the nukage hall](img/iso/doom_e1m1.jpg)

![Doom II MAP01 Entryway - whole level](img/iso/doom2_map01.jpg)

![Doom E1M4 Command Control - the ring room](img/iso/doom_e1m4.jpg)

![Doom E1M7 Computer Station - central halls](img/iso/doom_e1m7.jpg)

![Doom E2M2 Containment Area - whole level (PSX cut half of it)](img/iso/doom_e2m2.jpg)

![Doom E2M4 Deimos Lab - blood pools and the round hall](img/iso/doom_e2m4.jpg)

![Doom E3M5 Unholy Cathedral](img/iso/doom_e3m5.jpg)

![Doom E3M7 Limbo - south-west](img/iso/doom_e3m7.jpg)

![Doom E4M1 Hell Beneath - whole level](img/iso/doom_e4m1.jpg)

![Doom II MAP04 The Focus - whole level](img/iso/doom2_map04.jpg)

![Doom II MAP07 Dead Simple - true isometric](img/iso/doom2_map07.jpg)

![Doom II MAP11 'O' of Destruction! - the ring](img/iso/doom2_map11.jpg)

![Doom II MAP16 Suburbs - town centre](img/iso/doom2_map16.jpg)

![Doom II MAP18 The Courtyard - whole level](img/iso/doom2_map18.jpg)

![Doom II MAP21 Nirvana - whole level](img/iso/doom2_map21.jpg)

![Doom II MAP25 Bloodfalls - whole level](img/iso/doom2_map25.jpg)

## In-engine screenshots (first person)

Each image shows three views from the map's player 1 start, before any input:

- **Left:** the PC map, rendered by Chocolate Doom's vanilla software renderer (320×200).
- **Middle:** the official PlayStation version of the same level from the PSX Doom (USA) disc,
  rendered by PsyDoom's classic renderer, which emulates the PlayStation GPU (256×240).
- **Right:** the PC map converted by `doom2psx`, loaded by PsyDoom from a `-datadir` folder in place of
  the official level and rendered the same way.

Differences between the middle and right views are differences between Williams' hand conversion
and ours. Examples: the sky, re-lit sectors, coloured light, and textures chosen differently.

| level | |
|---|---|
| Doom E1M1 (PSX MAP01) | ![](img/doom_e1m1.png) |
| Doom E1M4 (PSX MAP04) | ![](img/doom_e1m4.png) |
| Doom E1M7 (PSX MAP07) | ![](img/doom_e1m7.png) |
| Doom E2M2 (PSX MAP10) | ![](img/doom_e2m2.png) |
| Doom E3M5 (PSX MAP20) | ![](img/doom_e3m5.png) |
| Doom E4M1 (PSX MAP24) | ![](img/doom_e4m1.png) |
| Doom II MAP01 (PSX MAP31) | ![](img/doom2_map01.png) |
| Doom II MAP04 (PSX MAP34) | ![](img/doom2_map04.png) |
| Doom II MAP07 (PSX MAP37) | ![](img/doom2_map07.png) |
| Doom II MAP11 (PSX MAP41) | ![](img/doom2_map11.png) |
| Doom II MAP18 (PSX MAP46) | ![](img/doom2_map18.png) |
| Doom II MAP21 (PSX MAP48) | ![](img/doom2_map21.png) |

### How the images were made

`tools/make_showcase.py` runs the whole pipeline for the levels in `maps.json`:

1. **PC view:** `pcshot`, a headless harness around Chocolate Doom's renderer (source and build script
   in the doom2doom64 converter repository, `showcase/tools/pcshot`).
2. **Conversion:** `doom2psx.py convert` writes `MAPnn.WAD` into a mod folder, together with PsyDoom's
   redistributable `ALLMAPS.LCD`.
3. **PSX views:** PsyDoom built from source with `tools/psyshot.patch`. The patch adds
   `-shot FILE.ppm -shottic N`. With `-headless -warp N`, PsyDoom plays the level without a window,
   renders one frame at game tic N with its classic renderer into the emulated PlayStation VRAM, saves
   it and exits. Nothing is displayed, and no input is read or sent.

   Building PsyDoom: apply the patch to PsyDoom 1.1.1 sources (`git apply psyshot.patch`), then run
   CMake with `-DPSYDOOM_INCLUDE_VULKAN_RENDERER=FALSE -DPSYDOOM_INCLUDE_LAUNCHER=FALSE`. The patch also
   fixes a compile error in that configuration.

The same headless build was used to play three converted levels (Doom II MAP21 and MAP11, Doom E2M2)
for 1500 game tics on skill 3, with monsters active, as a smoke test.
