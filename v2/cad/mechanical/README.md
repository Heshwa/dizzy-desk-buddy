# Dizzy V2 M1 · engineering review

**Hold purchases and full prints.** This is the from-scratch candidate based on the [November views](../../reports/design-preview/standing.png). The original feature tree and dimensions were unavailable. The body and limbs follow a nominal 0.7 mm per drawing unit with changes for component space, fasteners, separate hands and access doors. The helmet is 140 mm wide. Height is 329 mm on the bare soles and 336 mm with trial treads.

[Full recorded sequence](../../reports/M1/Dizzy-M1.mp4) · [Standing](../../reports/M1/Standing.png) · [Wave](../../reports/M1/Wave.png) · [Service view](../../reports/M1/Service.png) · [Results](../../reports/TEST-REPORT.md) · [Builder request](../../hardware/BUILDER.md)

## Files to use

- [FreeCAD assembly](output/Dizzy_M1.FCStd) contains individual Part solids with the purchased volumes grouped separately. Use [build.py](build.py) to change the dimensions and regenerate. The document contains generated solids without a sketch history. Dimensional edits made only in the document will be lost on rebuild.
- [STEP](output/Dizzy_M1.step) has the 38 intended printed parts. [Combined STEP](output/M1_with_envelopes.step) adds the 32 purchased items and reserved spaces. [Separate tread STEP](output/Tread_pair.step) contains two purchased pad blanks in the same coordinate system. Import at the shared origin. Exclude all electronic envelopes from fabrication.
- [Part meshes](output/STL/) use mm in the standing pose, X forward, Y left, Z up. The STL coordinates preserve assembly locations. Choose print orientation, supports, perimeters and inserts after coupon review. [Fasteners](output/Fasteners.csv) are provisional. [Envelope schedule](output/Envelopes.csv) gives centre, size and mass allowances. [Parts and quotes](../../hardware/M1-BOM.csv) supersede the Reach list for this study.

## Integrator sequence and unresolved fits

1. Match actual supplier drawings and samples to the schedule. In particular, inspect tabs, horn stack and spline, output shaft offsets, wire exits and access for the spline screw. The drive axes are nominal. Verify screw access before drilling. Trial-fit the wrist keys, ankle, servo mounts and display seat on small samples. Heat-set inserts need different holes from thread-forming screws.
2. Use the split helmet, yaw cradle and pitch saddle with an opposing trunnion. Finish the pivot pin, thrust support, bonding lands, internal seam fastener access and crown backing on the sample. The [bare Waveshare drawing](https://docs.waveshare.com/assets/images/ESP32-S3-Touch-AMOLED-1.75-details-size-75dc998071807f62c5915afad69d7e80.webp) gives a 48.96 mm face, 10.4 mm stack and three M2 points. Check display, speaker, microphone, USB service access, cable orientation and standoff depth before bonding the bezel. The face is drawn electronically in the video.
3. Fit the four leg motors with clamps or retaining ties before doors, horns, shrouds and outer covers. Hip insertion is from below. Ankle insertion is from the front. Set the neutral horn angle under support. Verify the two 42 × 38 × 7 mm trial treads centred at X −3, Y ±66 on bare sole Z 0. Final contact material, adhesion and wear are unknown. The toe switches need a measured actuator reaching the new ground plane at Z −7. Test both contacts under the real load. Do not bridge the contacts to enable motion.
4. Fit insulated boards to the forward rack, separate power shelf and rear carrier. Provide real restraints, insulation and wire saddles. Audit heat, antenna clearance, key return spring, switch ratings, fastener lengths and service loops. The [rear view](../../reports/M1/Service.png) removes the cover, rear controls and driver assembly, with the pack in orange. Release straps and disconnect before pulling the pack rearwards. The 46 × 78 × 26 mm box excludes loose leads and assumes a suitable protected pack can be sourced.
5. Use the [wiring table](../../hardware/wiring.csv) and [neck schedule](../../hardware/M1-neck.csv). Label H2 by pin number against the [manufacturer schematic](https://files.waveshare.com/wiki/ESP32-S3-Touch-AMOLED-1.75/ESP32-S3-Touch-AMOLED-1.75.pdf). Both crown modules take local 3V3 and ground in the helmet. The pitch servo has a dedicated motor supply and return. The nominal 5 mm neck route runs behind the fork. The 13 wire trial assumes four 1.05 mm and nine 0.75 mm insulated diameters. Require actual current rating, insulation, strain relief, slack, connector access, bend radius and cycling evidence. Route ankle leads and foot signals through the calf openings with separate service loops. Full-length cable routing remains unverified.
6. Use a supported, instrumented fixture per [assembly checks](../../hardware/ASSEMBLY.md). The owner cannot carry out bench work. Keep motor and floor firmware options off until the integrator demonstrates the relevant checks. Reweigh each link and repeat motion studies with actual mass, drive curves, tread behaviour and battery sag. No unsupported walking release.

## Reproduce from the project root

Tested on macOS with FreeCAD 1.1.4, NumPy, trimesh 5.2.5, manifold3d 4.0.0, NetworkX 3.7, Webots R2025a, ngspice, clang++, Metal and FFmpeg. Use a Python environment at .venv with the listed packages. Local dependencies under v2/.work are optional if installed into that environment.

```sh
m=v2/cad/mechanical
fc=/Applications/FreeCAD.app/Contents/Resources
PYTHONPATH="$fc/lib" "$fc/bin/python" "$m/build.py"
PYTHONPATH="$fc/lib" "$fc/bin/python" "$m/pads.py"
PYTHONPATH="$fc/lib" "$fc/bin/python" "$m/reopen.py"
export PYTHONPATH="v2/.work/mesh-tools:${PYTHONPATH:-}"
.venv/bin/python "$m/dynamics.py"
.venv/bin/python "$m/audit.py" --playback
.venv/bin/python "$m/replay.py"
.venv/bin/python v2/hardware/check_m1.py
.venv/bin/python v2/hardware/power/m1.py
bash "$m/film.sh"
```

The supplied motion.json.gz is trial 9 of the sole study. Rendering uses that recording. For a new run after geometry edits, build the shared motion library with v2/tools/build-shared.sh, then run record.py once after dynamics.py and before audit or replay. This opens a finite, minimized Webots process. The optional treads.py runs all twelve cases in a single process and saves trial recordings in the ignored work area. The handoff archive contains the M1 files and relevant source code. Older studies linked from project documentation live in the full workspace.
