# Showcase: PC original vs official PlayStation version vs our conversion

> **These images are derived from copyrighted game content** (Doom and Doom II by id Software, and the
> PlayStation versions by Williams Entertainment / Midway, owned by their current rights holders).
> They are here only to show what the converter does. The repository's code does not include or need
> any of this content.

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

## How the images were made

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
