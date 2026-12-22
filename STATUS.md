# Dizzy status tracker

**V2 M2 · 22 December 2026 · Ready for a workshop quotation. Purchases, full printing and powered operation are on hold.**

The next action is to obtain a staged quote using the [workshop request](v2/hardware/M2-ORDER.md) and [integration brief](v2/hardware/M2-BUILDER.md). No supplier order or physical test has been recorded.

[Project memory](PROJECT_MEMORY.md) · [Illustrated guide](v2/reports/M2/Guide.html) · [Full evidence and failures](v2/reports/TEST-REPORT.md) · [Runbook](HANDOVER.md)

## Evidence so far

| Workstream | State | Result and evidence |
|---|---|---|
| Mechanical fit | Model checked | [52 shell solids, 34 hardware envelopes, 11 exposed ends](v2/cad/m2/output/Fitted_interfaces.step). [680 replay poses](v2/reports/M2/geometry.json) checked for interference. |
| Display and controls | Model checked | [75 placements](v2/reports/M2/display-fit.json), [30 eye and mouth expressions](v2/reports/M2/Faces.png), [offline controls](v2/reports/M2/studio-offline.json) and [desktop controls](v2/reports/M2/studio-server.json). |
| Walking | Conditional | [300.472 mm settled](v2/reports/M2-motion.json), 307.524 mm peak and 12.723 mm lateral displacement. [Walk alone](v2/reports/M2/stop-only.json) remained still from 23 to 54.4 s. |
| Mass and floor variation | Conditional | [Eight motion trials](v2/reports/M2/sensitivity.json) and [six pack trials](v2/reports/M2/battery-trials.json) stayed upright within ±5 mm with two presets. The [standard preset](v2/reports/M2/fixed-profile.json) stopped at 291.268 mm at 95% mass. |
| Dance and wave | Model checked | [Three dances and three waves](v2/reports/M2/Webots.mp4). Peak shoulder 162.94°. Palm cleared the modelled eye centre by 0.68 mm. |
| Circuit controls | Fixture checked | [33 Wokwi checks](v2/reports/M2/wokwi-live.json) and [interactive inputs](v2/reports/M2/interactive-checks.json). The DevKit surrogate uses ideal supplies. |
| Assembly instructions | Review only | [Printable diagrams](v2/deliverables/assembly/Wiring-Assembly.pdf), [offline lookup](v2/deliverables/assembly/Trace-a-wire.html) and [video](v2/deliverables/assembly/Wiring-Assembly.mp4) cover the proposed harness and unpowered fit. H2 and protection design remain open. |
| Wiring and power | Analysis only | [44 nets and 13 neck conductors](v2/reports/M2/wiring.json). [81 supply cases](v2/reports/M2/power.json) matched expectations, including six deliberate rejects. [448 sensor cases](v2/reports/M2/sense.json) plus an idealised rail ramp. |
| Software | Host checked | [136 tests](v2/reports/v1-regression.txt), [shared face and motion checks](v2/reports/M2/studio-checks.json) and [firmware build evidence](v2/reports/TEST-REPORT.md). No production firmware has been qualified. |
| Purchasing | Hold | [35 line items](v2/hardware/M2-BOM.csv). ₹12,496.71 for 29 priced rows. Six quotes remain. Stock and prices were reviewed on 22 December and may change. |

## Work remaining

Check an item only when its evidence is available. Each role below is a proposed responsibility. No workshop is contracted.

### Before ordering parts

- [ ] **Owner and workshop** · Obtain written pricing for the pack with charger, motor cut-off, mating connectors, harness, prints and integration. Recheck delivery, taxes, lead times and returns. Compare against the [cost sheet](v2/hardware/M2-BOM.csv).
- [ ] **Supplier and integrator** · Match the 31261 rear photo, speaker and dimensions, confirm pin 1 and verify all eight H2 routes against the supplied revision. Record the [neck harness](v2/hardware/M2-neck.csv) sign-off.
- [ ] **Power engineer** · Obtain protection, balancing, charger, connector and DC load data. Confirm the [pack envelope](v2/hardware/M2-RELEASE.md), lead exit, mass and strain relief. Review the sense board and emergency cut schematic.
- [ ] **Mechanical builder** · Check loan samples or drawings for carrier fit, fastener access, ankle spline, shoulder horn, foot switches, pan retention, crown sensitivity and display edge access. Quote fitting samples separately.

### Before enabling movement

- [ ] **Workshop** · Record isolated supply bring-up, rail droop, startup, cutoff and discharge traces, sensor calibration, reset behaviour, emergency-stop response, fusing, heat and connector integrity.
- [ ] **Workshop** · Measure actual mass and centre of gravity. On a restrained rig, calibrate one actuator at a time, including the 164° shoulder travel. Check cable motion, tread contact, fall detection and recovery.
- [ ] **Integrator** · Validate the actual display, touch, speaker, microphone, phone pairing and playback. Test saved settings, alarms and loss of connectivity.

### Before accepting the prototype

- [ ] **Workshop** · After fixture sign-off, demonstrate repeated unsupported starts, 30 cm stops, peak travel, side drift, standing hold, dance and head-height waves on the intended floor across battery states. Document any required calibration.
- [ ] **Owner** · Review measured results, unresolved risks and final landed cost. Record the decision before approving further fabrication.

## Maintaining this tracker

For each change, include date, revision, responsible role, link to new evidence, measured result and remaining risk. Update the [test report](v2/reports/TEST-REPORT.md) first. A screen capture, successful build or simulated pass alone cannot close a hardware item.
