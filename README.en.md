# Rubik CFOP

**[Tiếng Việt](README.md)** · Download the installer from [Releases](https://github.com/25521751/rubik-cfop/releases/latest).

A Windows program to solve, learn and practise the 3×3×3 Rubik's cube with the **CFOP** method
(and a beginner layer-by-layer method). The interface is available in Vietnamese and English
(language box at the bottom of the left sidebar, or run with `--en`).

## Features

| Tab | What it does |
|---|---|
| Solve | 3D virtual cube: turn layers with the keyboard (R L U D F B, Shift = counter-clockwise, or a csTimer layout) or by dragging stickers. WCA-style random-state scrambles, 15 s inspection with 8 s / 12 s sounds, automatic timing, hints (next CFOP step), practice mode with undo, replay with TPS. After each solve, an **analysis** splits it into Cross / F2L 1–4 / OLL / PLL with moves, time and TPS per stage, the OLL/PLL cases you met, and tips. Optional **Bluetooth smart cube** support (GAN Gen2/Gen3/Gen4, MoYu AI 2023) |
| Timer | WCA timer for a real cube (hold Space, release to start, any key to stop), +2 / DNF, best / mean / ao5 / ao12 / ao100, progress chart, multiple sessions, CSV export |
| Enter colors | Paint the 54 stickers of your real cube (mouse or keyboard), auto-fill deducible stickers, validity check with clear error messages and highlighted stickers |
| Tutorial | Step-by-step solution with animation: **Beginner (layer by layer)**, CFOP 2-look, full CFOP or Kociemba. Choose the cross color (or let the program pick the shortest), F2L with or without cube rotations, cross split edge by edge, OLL/PLL diagrams |
| Alg trainer | Recognize OLL/PLL cases (2-look or full sets), review algorithms with Leitner-style levels, optional execution timing |

Other: color-blind mode (letters on stickers), all settings remembered, Windows installer.

## Install

Download `RubikCFOP-Setup-x.y.z.exe` from [Releases](https://github.com/25521751/rubik-cfop/releases/latest).
Windows SmartScreen may warn because the file is not code-signed: click **More info → Run anyway**.

## Run from source

```
pip install PySide6 kociemba bleak cryptography pytest
python -m pytest -q
python run_gui.py
```

`kociemba` (fast solver, short scrambles) and `bleak` + `cryptography` (Bluetooth cubes) are optional.

Command line (core only):

```
python -m rubik_cfop scramble -n 5
python -m rubik_cfop solve "R U F' D2 L B' R2 U' F L2 D B" --level full
python -m rubik_cfop validate WWWWWWWWWRRRRRRRRRGGGGGGGGGYYYYYYYYYOOOOOOOOOBBBBBBBBB
```

## Build

On Windows run `build.bat` (needs Python 3.10+; Inno Setup 6 optional for the installer).
Every push to GitHub builds the `.exe` and installer with GitHub Actions; pushing a tag `v*` also publishes a Release.

## How it works (short)

* **Cube model**: the 9 layer "rings" (3 per axis) intersect in exactly 54 points — the 54 stickers.
  All moves are generated from these rings.
* **CFOP solver**: optimal cross from a 190 080-state lookup table; F2L from a 149-case table (144 well-known
  human algorithms, verified automatically; left/back slots use mirrored algorithms so no rotations are needed);
  OLL/PLL recognized by simulation (2-look: 16 algorithms, full: 57 + 21, coverage tested on all 216 / 288 states).
  OLL numbering verified against a reference sheet.
* **Bluetooth**: GAN protocol ported from [gan-web-bluetooth](https://github.com/afedotov/gan-web-bluetooth) (MIT).
  Tested with simulated packets and a simulated cube, **not yet with a real cube**.

## License

MIT — see [LICENSE](LICENSE). Third-party notices in [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt).
