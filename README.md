# Stereo Mixer

An 18HP Eurorack stereo mixer: four channels with volume and pan, and a main section with one volume for the stereo
output. Every channel is its own small PCB. One 6-wire ribbon connects them all to the main board.

**[See it in 3D](https://not-a-robot-lab.github.io/ModuleViewer/?module=StereoMixer)**: turn it around, tap the parts and play the assembly.

![The panel, and both boards from the side](images/panel.png)

- **Channel**: two inputs, volume and pan. With a cable in L / mono only, the channel is mono and pan moves it between left
  and right. With both inputs in use, pan works as a balance.
- **AC coupled**: the inputs pass everything above about 2 Hz, so offsets stay out of the mix and audio-rate gates work too.
- **Soft clipping**: the mix is clean up to about ±4.5 V and then gets rounded off. Full level is at about two thirds of
  the gain of a channel volume; above that you drive the mix into the clipper. All channels clip together.
- **Main**: the main volume comes after the clipper, so it only sets how loud the result is.

**Status:** the hardware hasn't been built yet. The levels above are calculated, not measured.

## Hardware

| | |
|---|---|
| Panel | 18HP, 91.1 x 128.5 mm, 2 mm wood, 7 mm pot holes, 6.2 mm jack holes |
| Knobs | 12 mm for volume and pan, 15 mm for main |
| PCBs | 4 x channel and 1 x main, each 100 x 14 mm, 1.6 mm thick, 2 layers, upright behind the panel |
| Power | +12 V and -12 V, one 2x5 header on the main board |
| Depth | about 19 mm behind the panel with the ribbon plugged in, 24 mm at the loops of the ribbon |

- `hardware/mix-channel_interactive_bom.html` and `hardware/mix-main_interactive_bom.html`: download and open them to see
  where every part goes and tick them off.
- `hardware/gerbers/`: Gerber and drill files. `hardware/kicad/` has the boards themselves (KiCad 7).
- `hardware/mix-panel-laser.svg`: the front panel (red = cut, black = engrave).
- `hardware/3d.json`: the module in 3D, with the assembly step by step. [Open it in the ModuleViewer](https://not-a-robot-lab.github.io/ModuleViewer/?module=StereoMixer), which is
  shared by all the modules.
- `hardware/mix-schematic.svg`: the schematic of both boards. The parts are in `hardware/mix-channel_parts.csv` and
  `hardware/mix-main_parts.csv`.

[![The module in 3D, from the front and the back](images/3d.png)](https://not-a-robot-lab.github.io/ModuleViewer/?module=StereoMixer)

### Check before ordering

These things were taken from drawings and not measured on real parts:

- **Jack**: pin 3 of the PJ-316M (furthest from the panel) has to be the switch: connected to pin 2 only when no plug is in.
- **Ribbon plugs**: the notches are 14 mm (2x3) and 19 mm (2x5) high, so the plugs can be about 13 and 18 mm long.
- **Pots**: the middle of the shaft has to be 6.5 mm above the board. If it isn't, only the panel holes have to move.

### Schematic

![Schematic](hardware/mix-schematic.svg)

### The ribbon

One ribbon with five 2x3 connectors, all crimped the same way round, about 25 mm apart.

| Pin | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| | +12 V | -12 V | GND | GND | R | L |

The red wire goes at the white bar (pin 1). In this order +12 V meets L and -12 V meets R when a plug is the wrong way
round, so that shouldn't damage anything. The protection diodes against a reversed power cable are on the main board.

The channels only add current to the L and R wires, so there can be more or fewer of them: each channel takes 3.5HP.

### The boards

| Channel | Main |
|---|---|
| ![Both sides of the channel PCB](images/channel-pcb.png) | ![Both sides of the main PCB](images/main-pcb.png) |

### Parts

| Channel (4x) | Main | Total | Part | Package |
|---|---|---|---|---|
| 1 | 2 | 6 | TL072 | SOIC-8 |
| 2 | | 8 | 6k8 | 0805 |
| 2 | | 8 | 39k | 0805 |
| | 2 | 2 | 680 | 0805 |
| | 2 | 2 | 1k | 0805 |
| | 2 | 2 | 10k | 0805 |
| | 6 | 6 | 100k | 0805 |
| | 2 | 2 | 47 pF C0G | 0805 |
| 2 | 2 | 10 | 100 nF | 0805 |
| 2 | 2 | 10 | 1 uF 25 V | 1206 |
| | 2 | 2 | 10 uF 25 V | 1206 |
| | 2 | 2 | BAV99 | SOT-23 |
| | 2 | 2 | 1N4007W | SOD-123 |
| 1 | 1 | 5 | RK097 dual pot, 100k log | horizontal |
| 1 | | 4 | RK097 dual pot, 10k linear | horizontal |
| 2 | 2 | 10 | PJ-316M jack with thread and nut | |
| 1 | 1 | 5 | 2x3 pin header, straight | 2.54 mm |
| | 1 | 1 | 2x5 pin header, straight | 2.54 mm |

The jacks need a thread: their nuts hold the PCBs, together with the nuts of the pots.

### Building

Build one channel and the main board first, and test those before you solder the other three.

1. Solder the SMD parts. On the main board, D103 and D104 are on the jack side.
2. Slide the board edge between the two rows of pins of a header until the plastic rests in the notch. Solder the pins flat
   on the pads, on both sides of the board.
3. Put the pots and jacks in the boards, slide the panel on and tighten the nuts. Only then solder them. The two kinds of
   pots look the same; the values are printed on the board.
4. Plug in the ribbon from the back. Hold the header when you unplug it: it only sits on surface pads.

### Tools

Everything needs Python, and KiCad 7 for the boards.

- `tools/panel/`: draws the schematic and the panel.
- `tools/pcb/` (channel) and `tools/pcb_main/`: `design.py` is the netlist with the places of the parts and `route.txt` the
  routed tracks. Run `build.py`, `finish.py` and `export.sh`; `check.py` compares the board with the schematic and the panel.
- `tools/router/`: a small autorouter for narrow boards. Compile it in `tools/router/` with `g++ -O3 -std=c++17 -o route route.cpp`.
- `tools/sweep.py` tries many orientations of the parts with that router and keeps the shortest result.
- `tools/bom/` makes the interactive BOMs.
- `tools/3d/ribbon.py` draws the ribbon and writes `module.json`. Run it first, then make `hardware/3d.json` from that file with
  the script in the [ModuleViewer](https://github.com/not-a-robot-lab/ModuleViewer) repo.

## Credits

- Title: [Fascinate](https://fonts.google.com/specimen/Fascinate) by Astigmatic, SIL Open Font License; its license is in
  `tools/pcb/font/`. Other letters: [Inter](https://github.com/rsms/inter), SIL Open Font License; its license is in
  `tools/panel/font/`.
- PCB footprints, except the jack and the edge headers: [KiCad libraries](https://www.kicad.org/libraries/license/),
  CC-BY-SA 4.0 with the KiCad exception. The SMD parts in the 3D model come from there too.
- 3D models of the jack, pot and headers: from ModuleViewer (MIT).

## License

MIT, see [LICENSE](LICENSE).
