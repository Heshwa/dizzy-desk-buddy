# Dizzy handover

Start with [project memory](PROJECT_MEMORY.md) for design choices, [status](STATUS.md) for open work and the [current test report](v2/reports/TEST-REPORT.md) for measurements and failures. The active version is **V2 M2**. Preserve the seated V1 and the earlier studies as reference points.

## Repository map

| Area | Editable source | Output and evidence |
| --- | --- | --- |
| Mechanical | [M2 generator and build order](v2/cad/m2/README.md) | [FreeCAD, STEP and STL files](v2/cad/m2/output/) · [Geometry checks](v2/reports/M2/geometry.json) |
| Motion | [World generator](v2/webots/build_world.py) · [M2 controller](v2/webots/controllers/dizzy_m2/) | [Canonical world](v2/webots/worlds/dizzy_m2.wbt) · [Motion data](v2/reports/M2-motion.json) |
| Electronics | [Wiring](v2/hardware/M2-wiring.csv) · [Neck harness](v2/hardware/M2-neck.csv) · [Power models](v2/hardware/power/) | [Wiring audit](v2/reports/M2/wiring.json) · [Supply scenarios](v2/reports/M2/power.json) · [Wokwi](v2/hardware/wokwi/README.md) |
| Software | [Desktop](v2/app/) · [Shared code](v2/shared/) · [Firmware](v2/firmware/) · [Studio](v2/studio/) | [Player, recordings and evidence](v2/reports/M2/) |
| Workshop | [Builder brief](v2/hardware/M2-BUILDER.md) · [Cost sheet](v2/hardware/M2-BOM.csv) · [Quote request](v2/hardware/M2-ORDER.md) | [Guide](v2/reports/M2/Guide.html) · [Verified packet](v2/deliverables/) |

## Run M2 on the configured Mac

- Open **Try Dizzy 3D.command** in `v2/` for the interactive player with desktop controls. The standalone HTML player uses WebGL and can run offline. Manual poses do not demonstrate balance.
- Use **Play M2 Webots.command** for the full sequence or **Walk 30 cm.command** for the walk and hold. The general **Open V2 Webots.command** launcher defaults to the earlier visual study in the full repository. Pass `--m2` for the current world.
- Use **Live Wokwi.command** for the local CLI panel, **Test Wokwi.command** for automated checks or **Wokwi VS Code.command** for the separately licensed editor. See [activation and local configuration](v2/hardware/wokwi/README.md).
- Follow [V2 setup](v2/README.md) and the [M2 reproduction steps](v2/cad/m2/README.md) before regenerating evidence. Retain the failed lightweight comparison from `.venv/bin/python v2/cad/m2/robustness.py --fixed`. Recheck clearances, mass, stability, wiring and supply margins after changing parts. M2 uses separate logic, upper and leg supplies.

## Prepare the workshop packet

Follow the [wiring and assembly guide build steps](v2/tools/assembly/README.md) if a signal, pinout, drawing or fitting step changes. The package includes the four files in `v2/deliverables/assembly/`. The offline viewer embeds its data and drawings.

Run from the repository root after updating the current report and any generated guide content. The archive contains the current engineering review material. The full repository retains earlier work, the project tracker and the complete test history.

```sh
.venv/bin/python -m pytest -q
.venv/bin/python v2/cad/m2/verify.py
.venv/bin/python v2/tools/check-m2-package.py
mkdir -p v2/deliverables
cp v2/.work/Dizzy-M2-Engineering.zip v2/deliverables/
(cd v2/deliverables && shasum -a 256 Dizzy-M2-Engineering.zip > SHA256SUMS.txt)
```

The [packet test](v2/tools/check-m2-package.py) builds the archive from local source, extracts it into a temporary folder and runs the C++ checks, model comparisons, scene and cost checks. Install the [M2 analysis dependencies](v2/cad/m2/README.md) first. The expected BOM subtotal and hold status are pinned to this revision. Review those assertions whenever the quotation changes.

Verify the downloaded packet with `shasum -a 256 -c SHA256SUMS.txt` beside the ZIP. After extraction, repeat the same command inside the extracted directory for individual files and read `START-HERE.md`. Keep the quotation separate from any purchase decision.

## Earlier reference and software results

The [full motion video](v2/reports/original/Dizzy.mp4) shows the November silhouette reconstruction. The default Webots world uses this visual version. Launch with `--cad` for the independent hardware fit study. Use the 18 December Reach results in [the test report](v2/reports/TEST-REPORT.md). The owner needs [outside assembly and verification](v2/hardware/BUILDER.md). The head-height shoulder profile requires SER0046 calibration. Keep drive outputs disabled until hardware gates pass.

- V1 tests: 136 passed in the recorded regression run.
- V2 local panel, 24 face reactions, tools/games, MQTT partner events, simulated music, and alarm/persistence paths have automated checks.
- A generated audio fixture was recorded through the browser's start/stop controls, transcribed by Whisper, routed to an action, and answered by Piper. The live Google Gemini text path and tool calls were also exercised. **A real user microphone recording has not been verified.**
- Webots motion and CAD-derived scenes passed the recorded gait, dance, and joint-limit checks.
- Both ESP-IDF firmware targets build. See [firmware image notes](v2/firmware/images/README.md). Build images locally. No physical flash has been verified.
- FreeCAD exports and sampled mesh checks are available in `v2/cad/reach/output/`; component interference is checked using simplified boxes. This does not verify cable routing, real connector clearance, fastening, or strength.
- The current [Wokwi controls scenario](v2/hardware/wokwi/README.md) passed with split simulated peripherals, two foot switches and eight loopback measurements.

## Highest-priority remaining work

1. Use the current M2 generator. Retain the November preview as a styling reference and the earlier CAD as the interference baseline. Request measured modules, mounting details and a fixture from the integrator before releasing a print.
2. On the selected physical parts, verify AMOLED timing/safe area, microphone and speaker, Android/iPhone Bluetooth playback, servo currents, battery protection, motor shutoff, and thermal behavior. Do not present simulation as physical validation.
3. Measure purchased components and connectors. Revise carriers, harnesses, service paths, and mass estimates in FreeCAD. Slice the print and compare the actual quote with the build budget.
4. Only after the open-frame rig passes current, voltage, fall, and stop checks, test unassisted walking. The simulated gait is tuned to its model; real walking remains disabled in the default head firmware image.
5. Update `v2/reports/TEST-REPORT.md` with every new result, including failures and test conditions.

## Reproducible entry points

Run commands from the project root unless a guide says otherwise:

- Desktop demo: `v2/Start Dizzy V2.command` (macOS), or `v2/tools/start-demo.sh`.
- Webots: `v2/Play M2 Webots.command` (macOS); scene files are under `v2/webots/worlds/`.
- Firmware: `v2/tools/firmware.sh head` and `v2/tools/firmware.sh audio`. The script may fetch ESP-IDF and dependencies on first run and needs network access plus a build directory without spaces.
- CAD: `v2/cad/build.sh` with FreeCAD installed writes review solids and meshes to `v2/cad/m2/output/`.
- Wokwi: follow `v2/hardware/wokwi/README.md`. Keep any token only in the local environment; never commit it.
- Root V1 regression: use the environment and command documented in the root README; do not interpret this as a V2 physical test.

## Secrets and generated files

Never commit `.env`, API keys, Wokwi or MQTT credentials, Wi-Fi credentials, local voice models, Python environments, runtime logs, or downloaded toolchain trees. `.env.example` is safe to copy as a template. Keep hardware provisioning credentials out of firmware source, reports, screenshots, and commits.
