# Dizzy V2 sample fit kit • 17 December 2026

Use these parts to measure the first samples. Keep the servos unpowered while fitting them. The four STLs use millimetres, rest at Z=0 and print separately, flat at 100% scale. Ask for PETG, a 0.4 mm nozzle, 0.2 mm layers and compensation for first-layer spread. Measure the actual openings before deciding whether to change the CAD. The editable FreeCAD document contains the four separate solids. Change dimensions in [bench.py](../bench.py) to regenerate them.

1. **Servo_bridge** — Start here. Support the four 3.4 mm corner holes on standoffs with room underneath. Pass the cable through the open edge, then insert the body through the 24.4 × 13.6 mm slot. Check the tabs sit flat and mark the real ear holes. Record shaft offset, screw spacing and horn radius. Bench clamps or fasteners must hold the servo before any powered trials. Leave the horn off for the initial neutral test.
2. **Face_and_speaker_gauge** — The 49.8 and 29 mm openings check the nominal outside diameters only. Measure the board outline, glass overhang, active area and rear connector depths separately. Never force the glass into the gauge.
3. **Electronics_plate** — A 100 × 80 mm usable area for an insulated mock layout with tie slots and corner mounts. Use more than one plate as needed. Measure the actual PCA9685, headers and terminal block. Keep the Bluetooth antenna clear. Separate power wiring from logic.
4. **Pack_mockup_plate** — Use an inert 80 × 46 mm maximum footprint mockup to test retention and wire exits. Include wrapping, protection board, connector and bend space. This is a sizing tool only.

| Measurement in mm unless noted | SG90 | MG90S | Other |
|---|---|---|---|
| Case length × width × height | | | |
| Tab span, hole centres and thickness | | | |
| Shaft centre from case edges | | | |
| Horn radius, depth and retention screw | | | |
| Plug depth and cable exit | | | |
| Weight including lead in grams | | | |
| Neutral pulse in µs and usable angular limits | | | |
| Supply voltage and peak current under intended load | | | |

Record the print material, slicer settings, measured hole dimensions, module model and date with each test. The full enclosure remains on hold. See [clearance results](../../reports/clearance.json) and [bench wiring](../../hardware/ASSEMBLY.md).
