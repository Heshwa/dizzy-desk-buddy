# Dizzy V2 M2 · mechanical and simulation review

[Interactive player](../../reports/M2/Dizzy-Studio.html) · [Complete film](../../reports/M2/Complete.mp4) · [Webots recording](../../reports/M2/Webots.mp4) · [Studio replay](../../reports/M2/Dizzy-M2.mp4) · [Neutral](../../reports/M2/Standing.png) · [Close-up](../../reports/M2/Head.png) · [Wave](../../reports/M2/Wave.png) · [Service](../../reports/M2/Service.png) · [Evidence and limitations](../../reports/TEST-REPORT.md)

The filmed prototype is reconstructed from the [November appearance reference](../../reports/design-preview/standing.png). The integrated hip fairings, filled waist, longer arms, neck shield, lens trim, ankle doors and closed heels conceal several earlier openings. Moving joints still require gaps. The unverified retention, switch, harness and actual component fits keep this design on hold.

The lower torso now follows one continuous contour with a 0.25 mm nominal split at the service pan. Four shaped covers sit over the breastplate screws. Four rounded returns cover the fixed edges of the hip recesses. The seams, neck, shoulder and calf travel spaces are intentional. Verify cap adhesion, screw seating, tolerance and pan retention before release.

## Face and controls

The 59.6 mm mask is a separate optical finish around the [Waveshare 1.75 inch AMOLED](https://docs.waveshare.com/ESP32-S3-Touch-AMOLED-1.75). The renderer uses the 43.76 mm inner drawing dimension and checks the 44.16 mm alternative in the [side clearance study](../../reports/M2/display-fit.json). See [views](../../reports/M2/Display-views.png) and [fit conditions](../../hardware/M2-RELEASE.md). The 46.6 mm clear aperture sits in a white contoured collar. Measure the panel and protect the touch surface. Use a thin, matte black die-cut ring over the screw recesses and an inset white trim. Verify the actual fastener heads sit below the insert. The two motion films import the open-eye idle shapes directly from the shared renderer, excluding the clock, menu, status text and blink animation. Test icon contrast and touch response in hardware.

The two head controls are capacitive. The curved insert surfaces sit approximately 0.3 mm below the shell and have internal flanges. The board boxes represent electronics only. Thin conformal electrodes, their leads, adhesive and board supports need fixture validation. Avoid filling service holes or joint gaps with rigid material.

## Review files

- The [fitted STEP](output/Fitted_interfaces.step) adds the exposed ends of three rear controls and both ankle drives to the 86 solids. These eleven solids are targets for purchased parts. The mass budget already includes the switch assemblies and servos. Check spline, shaft, horn, screw, snap and stem travel against samples. The rear holes are 12.6, 17.2 and 6.8 mm for master, stop and arm. The [separate pad pair](output/Tread_pair.step) is required under the shoes. With the pack isolated, disconnect and remove the rear cover with the switch assemblies before extracting it.

- [FreeCAD assembly](output/Dizzy_M2.FCStd) contains generated Part solids. Edit [the Python dimensions](build.py) and regenerate to retain changes. Coordinates are mm, +X forward, +Y left, +Z up, with the shoe base at Z 0.
- [52-part STEP](output/Dizzy_M2.step) and [individual meshes](output/STL/) are in assembly coordinates. [Combined STEP](output/M2_with_envelopes.step) includes 34 nominal hardware envelopes. Do not print the hardware. Load [the two tread solids](output/Tread_pair.step) with the same origin, Z −7 to 0 with a 0.5 mm actuator boss above the contact surface.
- [Assembly data](output/assembly.json), [fasteners](output/Fasteners.csv), [component spaces](output/Envelopes.csv), [wiring](../../hardware/M2-wiring.csv) and [integration brief](../../hardware/M2-BUILDER.md) form the review set. The service image hides the rear cover, switches, fuse and driver assembly for visibility. Check access with actual connectors before approving installation.
- Insert hip motors through the underside with the pan and straps removed. Fit the ankle motors through the access doors before mounting the shoes. Check horn centring, bearing alignment and all eight channels before closing covers. The seat accepts the side-by-side protected GEB pack using the worst-case published dimensions. The battery liner, guide rails and paired slots leave the rear insertion path open. The pack path assumes the rear panel, switches and fuse have been removed. The insertion tests cover named pairs only. The pan needs a retained, removable mounting solution.

## Motion settings

The standard 21-cycle profile adjusts hip and ankle movement during the final steps. The second preset uses 24% hip correction for the 5% lighter test assembly. Select before starting, based on commissioning measurements. The harness chooses this preset explicitly for that one condition. It is not inferred by a sensor. The [single-preset comparison](../../reports/M2/fixed-profile.json) fails the lighter case at 291.268 mm. To reproduce that failure independently use the same environment and run `.venv/bin/python v2/cad/m2/robustness.py --fixed`. The standard firmware has motor outputs disabled.

## Reproduce from the project root

For offline inspection, open Dizzy-Studio.html in Chrome, drag to orbit, scroll to zoom and use Face or Play all 30. Select a clip to resume the recorded motion after manual poses. The 3D player uses a 6,800-sample log. Free posing does not simulate gravity. The complete film adds a 48-second animated expression reel from the compiled draw commands. On this Mac **Walk 30 cm.command** runs the 21-cycle stop and stays at rest. For all gestures double-click **Play M2 Webots.command** in v2 for one interactive run. After the sequence the robot rests and the window stays open. The batch suite below runs eight worlds within one minimized session and exits. The old Webots launcher without arguments still shows the earlier concept.

Use FreeCAD 1.1.4, Webots R2025a, Python with NumPy, trimesh, manifold3d and NetworkX, clang++, FFmpeg, ngspice and macOS Metal for the studio pass. Run in a working copy. Regeneration replaces the current evidence. Inspect the results of each step before proceeding.

```bash
set -e
fc=/Applications/FreeCAD.app/Contents/Resources
bash v2/cad/build.sh
PYTHONPATH="$fc/lib" "$fc/bin/python" v2/cad/m2/pads.py
PYTHONPATH="$fc/lib" "$fc/bin/python" v2/cad/m2/interfaces.py
PYTHONPATH="$fc/lib" "$fc/bin/python" v2/cad/m2/reopen.py
export PYTHONPATH="v2/.work/mesh-tools:${PYTHONPATH:-}"
bash v2/tools/build-shared.sh
.venv/bin/python v2/cad/m2/expression.py > v2/reports/M2/display.json
.venv/bin/python v2/cad/m2/dynamics.py
.venv/bin/python v2/cad/m2/robustness.py
.venv/bin/python v2/cad/m2/robustness.py --battery
.venv/bin/python v2/cad/m2/stop_only.py
.venv/bin/python v2/cad/m2/panel_fit.py > v2/reports/M2/display-fit.json
.venv/bin/python v2/cad/m2/audit.py --playback > v2/reports/M2/geometry.json
bash v2/cad/m2/film.sh
.venv/bin/python v2/hardware/check_m2.py > v2/reports/M2/wiring.json
.venv/bin/python v2/hardware/power/m2.py > v2/reports/M2/power.json
.venv/bin/python v2/hardware/power/sense.py > v2/reports/M2/sense.json
.venv/bin/python v2/hardware/offline_controls.py > v2/reports/M2/controls.json
c++ -std=c++17 -Iv2/firmware/head/main v2/firmware/head/test/safety_test.cpp -o v2/.work/safety-m2
v2/.work/safety-m2
npm install --prefix v2/.work/m4/npm three@0.160.1
npm install --prefix v2/.work/npm playwright-core@1.65.1
.venv/bin/python v2/studio/build.py
bash v2/studio/film.sh
node v2/studio/test.cjs
.venv/bin/python v2/tools/guide.py
.venv/bin/python v2/cad/m2/verify.py
```

Build the shared library first to import the idle display geometry. To re-evaluate saved measurements without launching Webots, run `.venv/bin/python v2/cad/m2/replay.py` with the same Python environment. The compressed log contains time, phase, base XYZ in metres, row-major orientation and eight joint angles in degrees. The trial archives use BPM, hip amplitude, phase, outer and inner ankle amplitudes, offset, bias, second harmonic, arm amplitude and cycle count. Each result records forward and side travel in mm, peak tilt and yaw in degrees and starting X and Z in mm.

The [fixture instructions](../../hardware/wokwi/README.md) cover the independent Wokwi runtime check. Use local credentials only. Build the head with `bash v2/tools/firmware.sh head build` in a clean ESP-IDF 5.5.5 staging directory. The standard build leaves all motion options off. Compile-only test builds use a separate sdkconfig and build directory. Never flash the experimental floor profile on an unqualified assembly.
