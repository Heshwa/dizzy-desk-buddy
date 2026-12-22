# Dizzy V2 prototype test report

## 22 December 2026 · revised M2, fitted interfaces and power isolation

**Workshop quotation only. Hold the parts order.** One fixed gait still misses a sensitivity case. The prototype has no physical distance feedback. The protected battery, matched charger, interlock assembly, physical horn and switch fits, retention, power delivery and wiring require workshop qualification. No real hardware was tested. This is a reconstruction from the appearance reference.

[Illustrated guide](M2/Guide.html) · [Complete video](M2/Complete.mp4) · [Webots camera](M2/Webots.mp4) · [Walk only](M2/Walk-30cm.mp4) · [3D player](M2/Dizzy-Studio.html) · [Fitted STEP](../cad/m2/output/Fitted_interfaces.step) · [BOM](../hardware/M2-BOM.csv)

### Wiring diagrams and assembly walkthrough · 22 December 2026

[System map](../deliverables/assembly/Wiring-map.png) · [Printable guide](../deliverables/assembly/Wiring-Assembly.pdf) · [Offline route finder](../deliverables/assembly/Trace-a-wire.html) · [Narrated video](../deliverables/assembly/Wiring-Assembly.mp4)

The macOS Python harness audit matched the prior wiring JSON byte for byte. The print check found all 44 route labels on the designated log pages and all 13 neck entries on page 4. Poppler previews exposed bus labels crossing the lines. The revised page separates wire crossings and clears the text behind the terminal labels. The first CAD preview fell back to slower normal calculation without SciPy. The final six views use explicit angle-weighted normals with NumPy, exported M2 meshes, component envelopes and the Metal renderer.

The offline HTML passed all 44 route selections in headless Chrome at 1280 and 375 pixels wide, including no horizontal overflow, filters, forward and back, H2 warnings, empty results, an ankle lookup, CH6 and decoding the 17 selectable drawings. FFmpeg decoded the 1920 x 1080 film and narration. The file contains 9,130 frames at 24 fps, 16 chapters, selectable English captions and about 380.42 seconds of video. Sampled frames include exploded and closed views. The narration uses the local Piper model.

The 236-file engineering ZIP includes the four assembly resources above. The extracted archive passed the SHA-256 manifest, launcher syntax, shared library, C++ safety, controls, wiring, power, sense, replay, loads, scene and BOM checks on the configured Mac.

These checks verify documentation and recorded data. No new Wokwi or Webots trial, hardware continuity measurement or physical assembly occurred. The comparison of [Waveshare H2 on sheet 1](https://files.waveshare.com/wiki/ESP32-S3-Touch-AMOLED-1.75/ESP32-S3-Touch-AMOLED-1.75.pdf) with the [hardware reference](https://github.com/waveshareteam/ESP32-S3-Touch-AMOLED-1.75/blob/main/HARDWARE_REFERENCE.md) still conflicts at positions 4-8. Do not fabricate this cable from the candidate diagram. Motion in the exploded views is illustrative. Wire gauge, bend paths, power protection, board fit, retention and fastener lengths remain subject to engineering review.

### Walk and hold

Webots R2025a, 8 ms, 21 cycles, 20 ms command scheduler and independent joint dynamics. Nominal model mass 1.1071 kg. No repositioning or supports. The [nominal run](M2-motion.json) crossed 300 mm at 19.016 s, peaked at 307.524 mm and settled at **300.472 mm** forward and **12.723 mm** lateral. Peak tilt 13.084°. [Walk alone](M2/stop-only.json) reproduced this and held from 23–54.4 s with no measurable XYZ travel. The ten-cycle displacement was 140.398 mm. The robot can pass the target during settling. Do not use a 300 mm course next to a drop.

A fall is tilt above 38° or base height below 55 mm. Stop limits remain ±0.5 mm nominal, ±5 mm across trials and at most 0.1 mm forward range during 23–33.6 s. The [fixed-preset comparison](M2/fixed-profile.json) **failed** one of eight runs. At 95% assembled mass, the standard controller stopped at 291.268 mm. A separately configured light build with 24% hip correction stopped at 300.820 mm. There is no online mass sensing. Standard uses 13% tapered hip correction, 1% ankle reduction and a 4% landing adjustment. The harness selects the light profile before the lighter trial. Do not infer robustness to new surfaces from calibration on these cases.

[Eight configured trials](M2/sensitivity.json) and [six battery trials](M2/battery-trials.json) including two nominal repeats ended within 295.061–303.266 mm. All stayed upright. Five finished short of 300 mm. Maximum hold range was 0.00683 mm. All three waves reached 162.94°, fingertip 296.64 mm, palm 276.65 mm and eye centre 275.97 mm. The palm margin is under 1 mm. Sway, heel tap and bounce produced motion. Consult the guide for every run.

The [pre-tuning trial](M2/before-retune.json) settled at 297.203 mm and missed tolerance at lower grip and lower mass. Hip-only variants included stops above 320 mm. An [early landing trial](M2/before-landing.json) looked close at 23.2 s but drifted 3.202 mm, ending at 298.591 mm. Later trials used the entire hold window. Use the [reproduction instructions](../cad/m2/README.md), including the separate fixed-preset failure.

### Physical design and expression library

FreeCAD 1.1.4 rejected the first rounded bezel because the mesh was open. The revised white elliptical shoulder follows the helmet and the mask is recessed. The shoe upper and sole share a toe profile. [Reopened](M2-reopen.json) 52 single-solid parts and 34 purchase envelopes. The additional STEP reopened with 97 valid solids including eleven nominal exposed switch and ankle features. First pass found a shaft and horn overlap and the switch ends obstructed pack withdrawal. Split the interface into abutting axle, horn and spline portions and modelled the rear controls lifting out with their cover before sliding the pack. The [geometry audit](M2/geometry.json) found no interference above 0.01 mm³ among checked pairs, including static checks, joint sweeps, 21 cover positions, 41 pack positions, 112 motor insertion samples and 680 playback poses. It does not model all fasteners, cable movement, horn teeth, assembly force, adhesive, real module shapes or print tolerances.

[Display fit](M2/display-fit.json) checked 75 placements. The 46.6 mm clear opening fits the 43.76 and 44.16 mm active diameters through 45° under ±0.10 mm axial and 0.12 mm radial error. The larger panel has only 0.020 mm margin at 45° and clips at 60°. The computed face-only bound is 66.2°. [Profile](M2/Display-views.png) · [Eight views](M2/Assembly.png) · [Expressions](M2/Faces.png). Removed all backdrop rings, cheeks, status dots and decorative stars from the shared 466 px face renderer. Initial location assertions incorrectly excluded an idle eye and the wider grin. Corrected bounds. [7,950 sampled frames](M2/studio-checks.json), LVGL rendering and all 30 face selections passed. A duplicate LVGL library linker warning remains. [Offline](M2/studio-offline.json) and [local server](M2/studio-server.json) Chrome runs checked six clips, four sliders, tour, control buttons and mobile width. Hardware touch, display timing and audio are unverified.

### Live simulation and electrical checks

The graphical Wokwi VS Code launch returned a missing-license error. The initial CLI integration needed quiet mode for clean JSON. Removed unsupported servo label attributes. Rebuilt the DevKit sketch and three WASM chips. [CLI 0.29.1](M2/wokwi-live.json) with controls.yaml and 65 s timeout matched all 33 ordered serial expectations before and after the startup guard. [Offline control tests](M2/controls.json) agree. [Manual-input API and browser tests](M2/interactive-checks.json) exercised button events, blocked starts, eight PWM probes, stop, battery and tilt. Session expiry was observed after long inactivity. Restart circuit creates a new simulation. A restart click could be lost during status polling. Queued those inputs and retested. Chrome checked the guide tables and local URLs, a live crown event and three OE connections. The local panel controls Wokwi through its CLI. The graphical extension still needs its own license. The fixture models registers, switches and ideal power. It cannot validate the physical header, rated wiring, charger, current, travel or motion. Webots launched paused on the M2 world and the local browser service reported connected.

The [44-net schedule](../hardware/M2-wiring.csv) and [13 neck leads](../hardware/M2-neck.csv) passed [cross-checks](M2/wiring.json) against the firmware assignments. [Pin order and pack request](../hardware/M2-RELEASE.md) record the 31261 schematic and rear photograph agreement and the conflicting manufacturer GitHub reference. Require revision and continuity confirmation. Cable OD calculation excludes bending, wrap and plugs. The previous direct ADC connection could energise an unpowered input. Added a proposed supervised switch and bleed with an approximately 4-to-1 divider. [448 analytical cases and ngspice rail ramp](M2/sense.json) gave a worst absolute divider error under 21 mV and a 0.100 V off-state bound. This depends on the assumed leakage, load and rail timing. No PCB layout or brownout certification.

[ngspice](M2/power.json) reproduced 81 expected outcomes, comprising 68 acceptable enabled cases, seven inhibited starts and six deliberately unacceptable cases. Minima on the enabled set were 6.857 V pack, 4.955 V logic and 4.856 V motor rails. Peak input 8.66 A. The ideal interlocks discharged motor outputs to at most 0.206 V after 150 ms. The 0.2 V sensor bias case fails the model. The firmware cannot identify every biased reading. Three consecutive healthy readings are now required at start. A bad measurement still trips immediately. Host C++ battery and stop tests, ESP-IDF 5.5.5 motor-disabled and guarded builds, and 136 pytest tests passed. Compiling a build does not validate hardware. No cloud account, Bluetooth phone, microphone or real cell was exercised.

### Procurement and handoff

DNA Technology listed SKU 31261 at ₹4,672.80 including tax with 15 in stock. Hubtronics showed zero at ₹3,439. Search summaries conflicted with direct pages. Verify order fulfilment, lead exit, PCB revision, speaker, GST and delivery with sellers. The priced allowance is ₹12,496.71 including two new sense components. Six rows require quotes. The [workshop request](../hardware/M2-ORDER.md) separates fit trials from integrated hardware. No purchases or supplier messages sent.

The five movie duration and frame-count checks passed. Sampled direct Webots footage, the motion reel, face artwork and the hold overlay. The publication baseline was GitHub main at 7b56823. The initial 224-file package passed extraction, SHA-256, source rebuild, price and scene consistency checks. The open Webots window showed a nonfatal rear helmet shadow warning at 22,664 triangles. Disabled shadow casting for that one visual mesh in the generator. The world otherwise matches the tested simulation byte for byte. The recordings predate this display-only change. Preserved the user-saved inspection view separately in the worlds folder. The shopping guide and engineering package are scoped to V2. Earlier tests follow for history. Current filenames point to regenerated outputs.

### Repository and handover checks · 22 December 2026

A clean export of the Git index on macOS, using the project Python 3.13 environment, passed 136 tests with `python -m pytest -q`. The M2 verifier read the saved evidence and counted the frames using ffprobe. It confirmed the 14 configured trials, walk-only hold, 33 fixture expectations, 81 power outcomes, geometry, 30 expressions and five movies. The standard profile still missed on the lighter model at 291.268 mm. These are regression and recorded-data checks. No live Webots or Wokwi rerun or physical test was performed for publication.

The earlier 232-file workshop packet included license texts and third-party notices. A clean export reproduced the ZIP byte for byte. The extracted archive passed SHA-256 verification, launcher syntax, shared C++ build, safety tests, wiring, controls, power and sense comparisons. Replaying the saved motion and regenerating the loads preserved the recorded outputs and scene. The mesh paths resolved and the 35-row BOM remained on hold at ₹12,496.71 for its priced rows. The repeatable check is `v2/tools/check-m2-package.py` in the full repository.

The full repository keeps the project memory, tracker, archived evidence and historical models. Only the current section of this report is bundled with the workshop files.

## Archived 22 December 2026 · pre-refinement M2

### Earlier stop, power guard and Indian display options

**Hold the full order.** The revised shared controller stops at 300.037 mm nominally in Webots. A physical release still needs the header revision, pack and charger, powered stop circuit, enclosure fit, servo calibration and restrained walking verified by a workshop. The intact retail case does not fit the standard board mount. No parts ordered or device flashed.

[Complete film](M2/Complete.mp4) · [Walk and hold](M2/Walk-30cm.mp4) · [Full Webots recording](M2/Webots.mp4) · [Interactive replay](M2/Dizzy-Studio.html) · [Circuit guide](../hardware/wokwi/README.md) · [Display alternatives and battery request](../hardware/M2-RELEASE.md) · [BOM](../hardware/M2-BOM.csv)

### Live simulation on the configured Mac

- Open **Walk 30 cm.command** for a new standstill test. **Play M2 Webots.command** adds three dances and the head-height wave. Use Webots Reset to restart. Both launchers select the M2 world. The walk-only path was also run separately using Webots capture. Full runs use an 8 ms step with 20 ms motor scheduling, 1.8° slew limit and 130 BPM. No external force, position reset or scripted base translation during the sequence.
- **Live Wokwi.command** opens the prepared project with Wokwi for VS Code 5.0.1 installed in an isolated profile. Press Shift-Command-P and choose **Wokwi: Start Simulator**. First use may require a personal license. **Test Wokwi.command** runs the automated scenario with a configured CLI token. The CLI ran successfully. The VS Code GUI and account activation were not exercised. Launcher shell syntax checked. No credentials in the archive.
- **Try Dizzy 3D.command** links the desktop pet to the studio. The self-contained HTML is also usable offline. Manual poses and panel follow have no simulated ground reactions. The full desktop service requires the original workspace.

### Stopping distance

Webots R2025a on the existing 1.11039 kg CAD-derived flat-floor rig, including the nominal 92 g pack. Measured forward X relative to the torso base at 0.400 s, separate from lateral displacement and toe position. The old 35-cycle routine went 506.202 mm. [20.5 cycles](M2/stop-first.json) stopped short at 289.584 mm. [21.25](M2/stop-long.json) went to 320.690 mm. [20.85](M2/stop-variable.json) gave inconsistent results including [pack variation](M2/stop-variable-pack.json). [Unadjusted 21 cycles](M2/stop-21.json) gave 297.308 mm and [other pack cases](M2/stop-21-pack.json) also fell short. Duration and small-stride searches exposed contact sensitivity. A 19-setting final-stride sweep yielded the chosen 12% tapered hip correction over the last strides, clamped at ±14°. All measurements below are new runs with the C++ routine.

The engineering checks chosen here are ±0.5 mm nominal, ±5 mm across sensitivity cases and ≤0.1 mm forward range during the 23–33.6 s hold. These are model tolerances. An exact stop or a hard boundary never crossed is not established. [Nominal replay](M2-motion.json) crossed at 19.064 s, reached 309.936 mm while rocking, then settled at 300.037 mm. Lateral offset was 16.074 mm. [Walk alone](M2/stop-only.json) repeated the result with no measurable XYZ drift from 23–54.4 s. The ten-cycle distance remains only 139.712 mm. The controller is open-loop. The real robot has no calibrated position feedback to guarantee 300 mm.

| Condition | Final X mm | Side mm | Maximum overshoot mm | Peak tilt ° |
|---|---:|---:|---:|---:|
| repeat, μ 0.78, torque ×1 | 300.037 | 16.074 | 9.936 | 10.087 |
| less grip, μ 0.72, torque ×1 | 300.236 | 23.278 | 6.655 | 13.460 |
| more grip, μ 0.84, torque ×1 | 302.442 | -5.004 | 11.443 | 10.121 |
| lighter, μ 0.78, torque ×1 | 297.404 | 15.272 | 6.552 | 13.971 |
| heavier, μ 0.78, torque ×1 | 297.738 | 7.994 | 9.368 | 11.184 |
| torque loss, μ 0.78, torque ×0.9 | 297.292 | 16.479 | 6.672 | 11.121 |
| combined, μ 0.72, torque ×0.9 | 297.853 | 19.029 | 8.595 | 11.154 |
| repeat 2, μ 0.78, torque ×1 | 300.037 | 16.074 | 9.936 | 10.087 |
| 89 g pack, μ 0.78, torque ×1 | 300.356 | 9.321 | 10.224 | 10.820 |
| 89 g pack, μ 0.84, torque ×1 | 304.171 | 34.081 | 10.654 | 10.176 |
| 89 g pack, μ 0.78, torque ×0.9 | 301.335 | 4.408 | 11.288 | 11.130 |
| 95 g pack, μ 0.78, torque ×1 | 297.053 | 18.662 | 7.110 | 12.819 |
| 95 g pack, μ 0.84, torque ×1 | 301.438 | 11.609 | 11.002 | 10.217 |
| 95 g pack, μ 0.78, torque ×0.9 | 296.086 | 37.225 | 5.046 | 11.113 |

[Eight cases](M2/sensitivity.json) and [six battery trials](M2/battery-trials.json) stayed upright through all 54.4 seconds. Falling is base height under 55 mm or tilt over 38°. The cases are deterministic, including repeats. 6 stopped short of 300 mm. The three waves reached 162.94° with fingertips 296.64 mm, palm 276.65 mm and eye centres 275.97 mm. Palm height has less than 1 mm margin. Sway, heel taps and bounce produced joint movement. The [mesh audit](M2/geometry.json) repeated static, sweep and insertion tests and 680 sampled poses with no overlaps above 0.01 mm³ among checked pairs. The previously reopened 52-piece CAD with 34 hardware envelopes is unchanged. Wires, connector mating and pan retention still require samples.

### Display and wiring

The [standard board and uncased B alternative](../hardware/M2-RELEASE.md) share a manufacturer design. The India listings use reseller names. Obtain a PCB photograph, revision and measurements. Switched the visible model from the 44.45 mm marketing conversion to 43.76 mm inner drawing dimension and bracketed the larger 44.16 mm dimension. The [display profile](M2/Display-views.png) shows the reconstructed assembly at 0°, 30°, 60° and 90°. [75 distinct static placements](M2/display-fit.json) checked the 48.96 × 10.4 mm envelope, USB and H2 against surrounding head parts with radial offsets up to 0.12 mm and axial offsets ±0.10 mm. No sampled overlap. The full disc clears at 20° for both sizes. At 30° the 44.16 mm worst case may clip 0.124 mm from the edge. At 60° the full disc does not clear. The face artwork fits to about 59° by a conservative geometric bound. No optical, plug insertion or touch claim.

All 466 × 466 pixels addressable in the renderer. [Idle eyes](M2/display.json) now span 386 pixels together, 158 × 164 px each, with larger reaction foregrounds. [7,950 samples](M2/studio-checks.json) checked all 30 faces. LVGL rendered 24 reactions and six statuses with the existing duplicate-library warning. [Chrome offline](M2/studio-offline.json) and [server](M2/studio-server.json) passed all face selections, playback controls, manual joints and mobile width. Six [desktop scenarios](M2/panel-demo.json) reran using a local broker and synthetic speech. Pytest passed 136/136. Cloud, physical microphone and real Bluetooth testing are outside this run.

**H2 conflict** · The GitHub header table initially suggested an error in five pins. Direct inspection of sheet 1 in the manufacturer PDF supports the existing schedule. Preserved the PDF order and added [cross-checks](M2/wiring.json) against the GPIO routes for UART, I²C and OE. All 42 named nets, 13 neck leads, eight PWM assignments and seven inputs passed static checks. This cannot identify a delivered board. Do not fabricate the harness until the discrepancy is resolved on that board.

### Battery and electronics

Changed ADS1115 monitoring from a nominal 100 ms poll to each 20 ms control iteration. Check the mux, gain, rate and mode before accepting A0. Failed reads or reset configuration return invalid voltage. Both fixture and firmware use the same signed-code guard. The host test exhaustively checked all 65,536 raw codes against the 7.65 V start, 6.80 V run and 8.50 V high limits. Default and guarded ESP-IDF 5.5.5 head builds passed. Standard motor options remain off. ADC checks cannot guarantee detection of a sub-cycle sag, a plausible frozen sensor or a CPU failure.

[ngspice](M2/power.json) matched 81 expected outcomes. Reproduced the original 76, then forced 25, 50, 75, 100 and 200 mV over-reading at the start threshold and 80 mΩ total source resistance. The first four remained in-model. The 200 mV case was rejected by the analysis. Across 68 accepted cases minimum source 6.857 V, upper and leg rails 4.856 V and logic 4.955 V. Maximum source current 8.660 A. Seven inhibited starts and six rejected cases are included. The model assumes ideal output isolation and switched discharge with a worst residual 0.206 V at 150 ms. It cannot demonstrate real cutoff behavior. Verify the divider, actual protected pack, charger, converters, fuses, connector, thermal limits and discharge under instrumented loads.

[Wokwi CLI](M2/wokwi-live.json) 0.29.1 with a 65 s timeout ran the ESP32-S3 DevKit fixture before and after the ADC change and again after rearranging the diagram. The rebuilt sketch and three WASM chips passed all 33 ordered messages. [Offline replay](M2/controls.json) matched. ADC inputs 7.80, 7.44 and 6.30 V, button events, foot arming, eight PWM loopbacks, emergency stop, tilt, rearm and voice timeout are simulated. The ideal common rail, surrogate pins and modelled I²C registers cannot validate physical supply or connector routing.

### Handoff

The five films include the direct recordings, motion replay, face reel and 102.4 s composite with ten chapters. Sampled the combined motion, stop overlay, face library and walk-only footage. All scripts, checks and [reproduction notes](../cad/m2/README.md) apply to the current project. The priced subtotal is ₹14,687.25 with the cheaper listed display. Six rows await quotes. See [what to request](../hardware/M2-ORDER.md). This is a workshop review package.

The scoped 209-entry archive passed byte and checksum verification. A temporary extraction rebuilt the shared library and C++ safety test and reproduced controls, power, wiring, loads, motion and Webots world. Checked the priced subtotal and verified no tracked files under v2/.work. Webots generated a local project layout during capture. It is excluded from the handoff. No purchases, external messages or pushes made.

## Archived 20 December 2026 · M2

This historical record predates the 21-cycle stop. Linked M2 files now show the latest results. Use the current section above for procurement and performance.

**Ready for a workshop quotation. Hold purchasing and full printing.** All 14 final Webots runs cleared 300 mm without a fall. The live Wokwi controls scenario passed. These results apply to a model and an electronics fixture. They do not qualify a physical robot. GitHub main was 7b56823 when checked. This work is local.

[Webots recording](M2/Webots.mp4) · [Studio replay](M2/Dizzy-M2.mp4) · [Head detail](M2/Head.png) · [Wave](M2/Wave.png) · [Service view](M2/Service.png) · [Mechanical files and reproduction](../cad/m2/README.md) · [Quote sheet](../hardware/M2-BOM.csv) · [Workshop brief](../hardware/M2-BUILDER.md)

### Interactive simulator and expression checks

[Open offline studio](M2/Dizzy-Studio.html) · [Preview](M2/Studio.png) · [Complete film](M2/Complete.mp4) · [Face reel](M2/Expressions.mp4) · [Workshop quote request](../hardware/M2-ORDER.md)

Chrome with Playwright, local file and separate loopback server on port 19785, isolated Mosquitto on 19786, temporary storage. [Offline](M2/studio-offline.json) and [server](M2/studio-server.json) runs passed 30 distinct face previews, six playback selections, tour start, speed, seek, pause, reset, four joint sliders, 390 px layout and no page errors. The local server also followed a panel face change. The studio includes 52 CAD parts, four tread and boss meshes and 6,800 measured poses. Follow panel displays the primary simulated pet. Manual and live poses have a stationary base and no physics. The standard Webots launcher is separate. Ran Try Dizzy 3D.command on 8875 with isolated storage and a stub browser opener. Cold start and service reuse each issued exactly one open, and the served page matched the offline file byte for byte. Play M2 Webots.command selected dizzy_m2.wbt exactly once with the GUI launch intercepted. These dispatch checks exclude macOS Finder permissions.

The first reel exposed undersized reactions. Enlarged reaction and non-idle status foreground geometry by 1.44 horizontally and 1.26 vertically in the shared C++ renderer and relocated accent marks. [Face and action sweep](M2/studio-checks.json) covered all 30 faces at 20 ms spacing over 5.3 s, 7,950 frames, conservative bounds inside the 233 px radius, unique 400 ms frames, and blink endpoints. LVGL rendered 24 reactions and six statuses with a duplicate-library linker warning. The player samples at 40 ms. The 48 s reel uses 15 source frames per second encoded at 30 fps. The initial MP4 stream copy changed decoder parameters at the join and reset the thumbnail filter. Re-encoded the complete timeline as one stream. Decoded 3,072 frames in 102.4 s, nine chapters, and visually checked both halves. Menus and text overlays are excluded.

The panel still used an earlier shuffle and Stop cleared a latched fault. Replaced the desktop shuffle with the shared 35-cycle M2 routine. A normal stop now preserves a fault, clears stale head and arm targets and disarms movement. Quiet and alarms disarm and block rearming. Invalid durations leave the prior motion intact. The 20 ms simulated clock covered these rules, five motions, both 164° arm lifts, head limits, focus, stopwatch, tap tempo, phone transport, touch zones and status transitions. The independent reach test passed three wave peaks and return at 60, 100 and 130 BPM. Restart, saved alarm, duplicate suppression and expired gesture tests passed.

[Six desktop scenarios](M2/panel-demo.json), [browser panel](M2/panel-browser.json) and [HTTP device stand-in](M2/panel-bridge.json) passed. Covered reaction rotation, timer and snooze, partner MQTT in both directions, command acknowledgments, authentication, motion locks, phone audio ducking, three offline games and a synthetic Look left recording through Whisper and Piper. An initial pytest run passed 135/136 because a static test still expected the older battery check. Updated it to require the stricter 7.65 V start guard and disabled motor options. Final pytest passed 136/136. Rebuilt ESP-IDF default head, guarded head and audio after the face change. No device was flashed. Wokwi evidence below is the previous live run of the unchanged controls fixture. Its host replay was checked again.

Reproduce in the full project with PYTHONPATH set to the project root, the shared library built and a fresh simulator. Run v2/tools/test-studio.py, test-reach.py, test-persistence.py, test-demo.py with --url, and test-bridge.py with a dedicated local broker. Run node v2/studio/test.cjs offline or append the local /studio URL. Live cloud Q&A was not exercised in this pass. The optional camera is absent. Real Bluetooth, microphone, audio, contact sensing, thermal behavior, runtime and mechanical reliability remain untested.

### Walking and gestures

Webots R2025a, flat surface, 8 ms physics, self-collision, simplified rigid collision shapes, no base correction or support, 20 ms command interval applied on the next simulation tick and 1.8° increment limit. An observer moves the camera only. The 54.4 second test requires 300 mm net forward by 33.6 seconds and a wave of at least 160°. Tilt above 38° or base height below 55 mm counts as a fall. The nominal recording includes 6,800 samples. The 35-cycle open-loop shuffle at 130 BPM crossed the line at 19.360 s and continued. It cannot stop at precisely 30 cm. The previous ten-cycle goal still fails at 139.712 mm.

| [Full run](M2/sensitivity.json) | Forward mm | Side mm | Peak tilt |
|---|---:|---:|---:|
| Nominal, friction 0.78 | 506.202 | 19.410 | 10.087° |
| Friction 0.72 | 499.625 | 34.433 | 13.460° |
| Friction 0.84 | 506.228 | -9.228 | 10.121° |
| Mass and inertia −5% | 499.629 | 16.559 | 13.971° |
| Mass and inertia +5% | 503.522 | 11.529 | 11.184° |
| Torque −10% | 503.980 | 19.078 | 11.121° |
| Friction 0.72, mass +5%, torque −10% | 502.122 | 8.197 | 11.154° |
| Nominal repeat | 506.202 | 19.410 | 10.087° |

[Six further runs](M2/battery-trials.json) recomputed the pack inertia, mass and centre for 89 g and 95 g separately. Each ran at nominal conditions, higher friction and nominal friction with 10% torque loss. They covered 502.492–513.408 mm, maximum lateral displacement 33.253 mm. The worst drift occurred with the 95 g pack and reduced torque. A clear test lane and fall-arrest fixture remain necessary. These deterministic trials include a repeat and tuning cases. They cannot estimate real-world reliability.

[Recorded joint and pose analysis](M2-motion.json) covers sway at 33.6 s, heel taps at 37.2 s, bounce at 40.8 s and a right-hand wave at 44.8 s. Three wave peaks reached 162.94°, fingertips at 296.64 mm and palm centre at 276.65 mm against eyes at 276.00 mm. The palm has only 0.65 mm nominal margin. The arm returned to neutral. FFprobe decoded 1,360 Webots camera frames at 1280 × 720 and 25 fps and 1,632 studio replay frames at 1440 × 900 and 30 fps. Both cover the same 54.4 s. Visually sampled all phases.

**Failures and tuning.** The prior 108 g placeholder revision covered 437.70 mm nominally. After the battery and shell changes [two of eight runs fell](M2/geb-first.json), at higher friction and reduced torque. A [29-entry parameter sweep](M2/geb-trials.json) contains repeated baseline controls. Entry 23, numbered from one, changes hip phase from 0.60 to 0.45 radians. This retained low drift and cleared the distance in all eight search cases. The final shared C++ routine and complete sequence were then rerun to produce the table. Earlier M2 investigations are retained in the archive, including [the original 20-cycle failures](M2/sensitivity-initial.json) and [first geometry audit](M2/geometry-first.json).

### Appearance and mechanical checks

The reworked waist uses one loft and a 0.25 mm service split. Added four matching removable front screw covers, filled shoulder openings and added four curved hip returns. The [early pan](M2/pan-first.json) intersected the calves and hip hardware. Rejoined the spine ribs and assigned two detached corners to the rear cover. The 48-part interim fit still exposed clamps. A [full skirt](M2/skirt-first.json) fouled the motor area and calves. A wider rounded return still overlapped by about 2.57 mm³ at full travel. The final narrower 21 mm trim cleared the sampled sweep. All 14 final runs use the revised mass and shape. Fabrication still needs real attachment and tolerance checks.

The original CAD remains unavailable. Reconstructed the visible proportions from the [November reference](design-preview/standing.png). The [Waveshare 31261](https://docs.waveshare.com/ESP32-S3-Touch-AMOLED-1.75) stays at 466 × 466 pixels and nominal 44.45 mm active diameter. A separate 67.8 mm dark annulus reduces the visible border around a 45.4 mm clear aperture. The hardware has no additional pixels. Recessed curved capacitive windows with internal flanges replace raised blocks. The small screen opening margin, touch coupling, matching adhesive, board mounts and microphone paths need physical verification.

The [idle face check](M2/display.json) reads the shared firmware shapes. Eye width increased from 70 to 142 px and height from 91 to 164 px. Both renderers now use those open-eye shapes. The idle expression spans 33.58 mm. Blink transitions at 5160 and 5300 ms passed. The two motion films exclude menu, clock and status labels. An initial portrait showed the eyes at the floor because the display transform omitted the Z origin. The renderer now checks 3D placement and panel radius. Removed a missing SciPy dependency by constructing the convex glyphs directly.

[FreeCAD 1.1.4 reopen](M2-reopen.json) passed for 52 separate part solids and 34 hardware envelopes, 86 FCStd and combined STEP solids. The independent tread STEP reopened at 22,428 mm³. A [first revised fit](M2/visor-first.json) found a 0.012 mm³ helmet seam overlap and 9.403 mm³ neck wire interference. Introduced a 0.1 mm helmet split clearance and restored the cable opening. Moved the foot switches over the existing tread and replaced the exploratory toe boots with moulded 0.5 mm pad bosses. A physical actuator travel and force test is still required.

[Final mesh audit](M2/geometry.json) found zero invalid parts and zero overlaps above 0.01 mm³. Includes 42 neck and 5 mm bundle poses, 168 wave combinations, 83 arm samples, 35 leg settings per side, 105 paired foot poses, 112 motor insertion positions against their receiving pieces and 41 pack positions with rear hardware removed. Rechecked selected pairs every 80 ms over 680 recorded poses. The review excludes continuous interference, real wire routes, plug exits, tolerance stacks, printability and retention under shock. Moving clearances and removable panels remain visible.

[Load model](M2-loads.json) totals 1.11039 kg with 679.06 g estimated printed equivalent using 1.27 g/cm³ PETG, 0.9 mm skin and 20% remaining infill. Includes a 45 g harness reserve and 92 g nominal pack. These are estimates. Measure parts separately, especially the optical trim, tread stiffness, horn locations and wiring. The gait and electrical models are separate and cannot predict servo response under an actual supply transient.

### Battery and electronics

The [GEB protected 2S1P 1500 mAh 10C listing](https://www.geblipo.com/product/geb-18650-7-4v-1500mah-10c-li-ion-battery-pack-2s1p/) specifies 15 A continuous, 92 ±3 g, and side-by-side maximum dimensions of 37.5 × 69 × 19.5 mm in assembly axes. The revised bed has strap slots, side stops and a 2 mm liner. Only the body envelope was checked. Request an exact protected pack, matching charger and keyed connector. The listed ≤45 mΩ at 1 kHz does not establish DC resistance through the whole circuit. No single-unit price, shipment to Hyderabad, physical fit, measured voltage sag, thermal performance or runtime is confirmed.

[ngspice](M2/power.json) matched 76 expected outcomes. The new 7.65 V minimum start, arm and fault-clear setting trades some usable charge for greater sag margin. Running cutoff remains 6.80 V and readings above 8.50 V are implausible. Sixty-four operating cases covered 7.65, 7.8, 8.0 and 8.4 V, 45–80 mΩ effective source, four load splits up to 4 A per branch, 35 mΩ lines plus 1 mΩ ideal isolation, 80% conversion, 1 V motor dropout and 1.45 A logic. Minima were 6.968 V pack, 4.955 V logic and 4.856 V motor. Input peaked at 8.522 A. The two 1,000 µF reservoirs discharged below 0.206 V at 150 ms under ideal isolation and switched 47 Ω discharge. The model inhibited seven starts and rejected five faults including the prior forced 90 mΩ case. The 80 mΩ limit applies only to the new voltage window. It must be measured with protection, leads and contacts. The ADC samples every 100 ms and may miss short dips. Neither the regulator nor physical stop circuit is certified.

The [wiring check](M2/wiring.json) passed 42 named nets, eight PWM channels, seven input assignments and 13 neck leads. The estimated 4.24 mm bundle excludes wrap, rated wire selection, connectors, slack and repeated flex. The physical design uses separate upper and lower motor supplies plus logic.

**Live Wokwi completed.** CLI 0.29.1, ESP32-S3 DevKit surrogate, three custom chips, controls.yaml, 65 s timeout. The local credential stayed outside the archive. The first run matched 28 messages. A 30-message run added a blocked 7.44 V start. Its log did not explicitly capture the low ADC sample, so the sketch and scenario now verify the raw values and distinct fault reasons. [Live](M2/wokwi-live.json) and [host](M2/controls.json) both matched all 33 final expectations, including 7.80 V normal, 7.44 V marginal with both feet down, 6.30 V low, eight PWM channels, stop, tilt, rearm and voice timeout. This checks ideal digital fixture behavior and shared safety decisions. It does not simulate actual motor current, the three physical supply rails, ESP-IDF timing or touch performance.

The shared library, C++ safety tests and ESP-IDF 5.5.5 head builds passed with motion disabled by default and separately with all four guarded options enabled for compilation. No flashing or physical testing was performed.

### Release and quotation

The 33-row component estimate is ₹11,913.25 for priced entries with six quotes open, including battery with charger, disconnect, connectors, harness, parts fabrication and workshop integration. Both checked display listings were out of stock. The owner requires workshop support. Resolve actual display, battery, pack leads, shutdown, crown electrodes, cover retention and switch travel before production prints. Rerun the model with real weights, friction and drive performance before unaided walking.


### Handoff verification

The M2 consistency check passed for four films, all 14 final trials, display boundaries, mesh counts, live and host controls and power outcomes. The 192-entry review ZIP passed integrity, byte and SHA-256 verification. Tested a temporary extraction with shell syntax checks, shared C++ build and safety test. Wiring, host controls, power, replay, loads and regenerated Webots world matched the delivered evidence byte for byte. No tracked files under v2/.work. Git whitespace checks passed. The archive excludes local credentials, binaries from toolchains, generated build folders and FreeCAD backups. The project has local uncommitted changes. No purchase, print, external message or push was made.

## 20 December 2026 · M1 reconstruction and purchasing decision

**Hold the full build.** [New assembly](../cad/mechanical/README.md) · [42.8 s simulation](M1/Dizzy-M1.mp4) · [Source list](../hardware/M1-BOM.csv) · [Builder brief](../hardware/BUILDER.md). Local changes above GitHub main 7b56823. The original November CAD was unavailable. The earlier 592 g animation and Reach results cannot be used as M1 walking results. No parts were purchased, flashed, printed or physically measured.

### Handoff archive check

Ran `v2/cad/mechanical/package.py` in the project Python environment. The 133-entry archive passed ZIP integrity and byte comparisons. Repeated the lead mapping, motion replay calculations and five ngspice cases from a temporary extraction. All three JSON reports matched the packaged results including the power failures. The 33-line comparison sheet sums to ₹17,430.35 for priced entries and leaves three quote rows open. All entries remain on hold. Git whitespace checks passed, no v2/.work files are tracked and the local edits are unpublished.

### Mechanical checks

- FreeCAD 1.1.4, default M1 parameters, millimetres. Corrected disconnected spine, mounts and hand geometry, invalid helmet lugs and collar booleans, and the mass calculation on a compound. The [first screen](M1-initial.json) found 24 collision records with 33 parts, including mirrored cases and battery withdrawal. Changed key, bosses, mounting lands, switch and driver locations, battery bed, power shelf, servo openings, skirt clearance and lower-leg shape. The next screen had nine cases. After further fit changes the only static hit was 0.10 mm³ between the bezel skirt and display carrier. Enlarged the skirt bore to 36.8 mm radius.
- The first reopening script counted ten document groups as solids. Corrected the filter to Part::Feature. A STEP write stopped midway during a rebuild. Switched to temporary export, terminator check and atomic replacement. [Reopened results](M1-reopen.json) confirm 70 valid FreeCAD objects, 38 valid part STEP solids and 70 valid combined STEP solids. Separate trial tread STEP reopened as two solids with 22,344 mm³ total volume. An older mesh cylinder keyword failed in Manifold3D 4 and was updated.
- [Final clearance screen](M1-clearance.json) checked 38 single connected watertight STL volumes with maximum dimension below 180 mm, 32 provisional volumes and two trial pads. Manifold3D intersections used a 0.01 mm³ threshold. No flagged hits in the static test, 42 neck poses, 168 raised-arm/head combinations, 83 shoulder angles, 35 angles per hip/ankle pair, 105 opposing foot cases, 112 leg motor insertion samples, 41 pack removal samples or the selected moving pairs in 535 recorded poses every 80 ms. The pack test removes the rear cover and its switches. Motor insertion checks the bare receiving body only. Surface contact and small clearances can pass. These tests do not cover continuous motion, flex, horn and screw volumes, complete routing, print tolerances, structural strength or successful assembly.
- First 4.3 mm neck tube struck the helmet at 25° pitch. An earlier turn struck the fork. Enlarged the rear relief twice after a remaining 0.505 mm³ interference. A 5.4 mm trial grazed the spine by 0.142 mm³. The final 5 mm local path cleared 42 poses. [Wire schedule check](M1-wiring.json) matched the 13-lead neck schedule to the 39 named nets, checked eight PWM and seven GPIO assignments, and found expected firmware pin and address constants. Ideal straight packing gives 4.24 mm OD, with 0.05 mm minimum space between insulations. No jackets, terminations, electrical noise or fatigue modeled. The C++17 host safety_test.cpp passed. The previous Wokwi surrogate result is retained. The Wokwi scenario was not rerun during this revision.

### Motion and loads

Webots R2025a, 8 ms, friction 0.78, self-collision, 100 BPM, simplified contact shapes. [Mass and inertia inputs](M1-loads.json) use solid equivalent 1.27 g/cm³ for generated volumes, estimated electronics masses, 550 kg/m³ tread blanks and parallel-axis inertia. No weighed harness, adhesive, fasteners, actual infill or torque-speed curve. The Webots maximum torques are 0.11 N·m neck, 0.10 shoulder and 0.17 leg. These are idealized caps. Estimated peak static arm gravity torque is 0.021 N·m. The neutral centre of mass sits 46.5 mm outside the nearest single-pad support edge. One-foot static balance would require a weight shift. No endurance or balance controller validation.

- The [first rig](M1-proxy-failure.txt) jammed the arm and leg proxies at rest. The initial overlap along Z was 2 mm. Split the arm shape at the offset wrist. [Bare soles](M1-flat-sole.json) then waved successfully but travelled only 0.53 mm during the shuffle. Ankles stayed within 0.05° of level.
- [Twelve tread trials](M1-treads.json) ran the full sequence in a single minimized batch with the same joint limits, torque caps and rigid sole backing. Cases 3, 4 and 10 fell. Several others drifted more sideways than forward. Selected case 9 for the largest forward travel among upright runs. The two rigid 42 × 38 × 7 mm pads add about 12.3 g total. A single best case is vulnerable to selection bias. Repeat with actual compliant pads, switch actuators, friction, payload, floor and different initial conditions.
- [Selected take](M1-motion.json) at 1.347 kg recorded 5,350 samples without a fall. Peak tilt 17.58°. During the 0.8–21.6 s shuffle, forward travel was 79.29 mm, lateral drift −6.12 mm and heading change about −1.16°. **Failed the 300 mm in ten cycles target** even over the longer shuffle. The dance sections from 22.2 s reached arm peaks of 29.6°, 64.2° and 45.0°. From 33.6 s the right shoulder peaked at 162.94° with three distinct strokes and returned within 0.001° of zero. In torso coordinates at each peak, fingertip Z was 286.12 mm, palm centre 266.13 mm and eye centre 276.00 mm. The fingers passed eye height. The palm centre stayed below it.
- Metal replay of the recorded transforms uses the exported meshes, trial pads and an illustrative face. Installed a missing graph dependency and computed angle-weighted normals directly after unavailable sparse matrix support. Decoded the H.264 movie and inspected frames. 1,284 frames at 1440 × 900, 30 fps, five chapters, no dropped or duplicate frames reported by FFmpeg.

### Power and remaining release gates

[Five ngspice stress cases](M1-power.json) use the existing generic battery.cir with 9 A ceiling, 6.46 A motor pulse, 1.45 A logic peak, 82% efficiency and assumed dropout. The earlier 5 A candidate cannot supply the imposed pulse. This sensitivity study does not simulate a vendor regulator, stall currents, actual battery chemistry, disconnect, BMS response or temperature.

| Source V / Ω | Pack minimum V | Input peak A | Motor minimum V | Interpretation |
|---|---:|---:|---:|---|
| 8.4 / 0.06 | 8.04 | 6.04 | 4.81 | Within modeled limits |
| 7.4 / 0.04 | 7.13 | 6.81 | 4.81 | Within modeled limits |
| 7.4 / 0.09 | 6.75 | 7.18 | 4.81 | Below 6.8 V threshold |
| 7.0 / 0.11 | 6.13 | 7.90 | 4.81 | Below cutoff and over nominal 7.5 A |
| 6.7 / 0.13 | 5.57 | 8.69 | 4.38 | Both preceding failures and motor undervoltage |

A transient threshold crossing does not prove the firmware sampled it. Retain the cutoff. Have the integrator qualify the supply and protection, measure the stop independently of software, finish the cable, horn, shaft and foot switch interfaces, and validate a supported unit before free walking. The price sheet contains comparison parts with unresolved fit and power limits. No owner bench work is assumed.

## 18 December 2026 • Original proportions and complete sequence

[Full video](original/Dizzy.mp4) · [Front](original/Front.png) · [Three-quarter](original/Standing.png) · [Wave](original/Wave.png) · [Measurement summary](original/motion-check.json)

The visual model uses the November [front and rear](design-preview/front-rear.jpg), [standing](design-preview/standing.png), [hand](design-preview/hand.png) and [ankle](design-preview/ankle.png) references. The rounded torso, shoulder collars, bell-shaped hip shrouds, tapered leg covers, separate ankle cuffs, white shoes, forearms, thumbs and four curved fingers were rebuilt from contours. The original CAD was unavailable. Depth, hidden geometry, scale (0.5 mm per front-view pixel) and pivot positions are estimates. This is a visual and motion model. Keep its measurements separate from the Reach fit study. No physical tests were conducted.

### Recorded motion

Webots R2025a on Apple Silicon, 8 ms steps, friction 0.78, 100 BPM, 592 g assumed total, eight position sensors, simplified collision bodies, self-collision enabled. Commanded a single continuous take with a settling interval followed by 17 shuffle cycles and a ramp down, three dance styles, and one complete wave. The display expression is illustrative.

| Video time | Measured result |
|---|---|
| 0–22.2 s | 312.62 mm forward during the shuffle with 17.4 mm lateral drift. Peak tilt over the take was 10.2°. No fall. |
| 22.2–25.8 s | Sway reached 17.9° head yaw and 29.6° arm lift. |
| 25.8–29.4 s | Heel tap reached 11.6° ankle roll and 64.2° arm lift. |
| 29.4–33.6 s | Bounce reached 13.4° head yaw and about 45° arm lift, followed by a pause. |
| 33.6–42.8 s | Three right-arm strokes peaked at 162.94° and returned to 0°. In the torso frame the fingertip reference reached 201.15–206.26 mm against a 196.2 mm eye line, with the palm at 187.36–191.37 mm. The shoulder moves the entire arm. |

- The initial arm and shin contact boxes blocked both joints. The first walk advanced just 1.4 mm. Replaced these with shorter proxies for the primary moving masses. A preliminary Reach stride trial travelled 184 mm. A compact stride trial travelled 13.7 mm. Kept the Reach stride and extended the take to 17 cycles. The 31.26 cm result is for this longer sequence. It does not establish a 30 cm ten-cycle gait for this model.
- Initial visual-surface checks caught penetration at the hip skirts, ankle cuffs, neck and shoulder pins. Added swept recesses and ankle balls. Fixed a link-index mix-up that moved the calf in a draft render. The final screen found no intersections above 0.01 mm³ in 7,686 candidate pairs over 460 poses (every 96 ms plus joint extremes). Tested the principal adjacent moving surfaces and opposite feet. Decorative details, fasteners, inner hardware and wiring were outside scope. Sampled checks do not guarantee continuous clearance or manufacturability.
- The final repeat with all visual meshes and camera follow produced identical decoded position, rotation and eight-joint readings across 5,350 samples. Replayed the measured poses with Metal at 30 fps. The first renderer build needed explicit degrees-to-radians conversion. Adjusted the wave camera to make the forward arm sweep clearer. The complete MP4 decoded successfully with 1,284 frames at 1728 × 1080, five chapter markers and no duplicated or dropped frames. Keyframe-only chapter extraction cut the short clips at the wrong times, so the individual previews were decoded and encoded at exact frame boundaries.

### Reproduce the visual sequence

From the project root, install NumPy and Manifold3D in the project interpreter. The Mac renderer also needs Apple Metal, clang++ and FFmpeg. The live launcher accepts `--show` for a single performance that stays open at rest. Use `--cad` for the separate engineering model. No production firmware changes are required by this appearance update.

```sh
v2/tools/build-shared.sh
.venv/bin/python v2/cad/original/model.py
.venv/bin/python v2/cad/original/record.py
.venv/bin/python v2/cad/original/check.py
bash v2/cad/original/film.sh
```

## 18 December 2026 • Reach revision

**Status — ready for an integrator to quote and fit.** No board was flashed. No physical assembly, force, current, run-time or safety tests have been completed. The [one-unit request](../hardware/BUILDER.md) assigns bench work to the builder. Keep both motor options disabled pending supported tests. [Wave video](../cad/reach/output/Wave.mp4) · [Current CAD](../cad/README.md) · [BOM](../hardware/BOM.csv). Local working tree above GitHub main 7b56823.

### Assembly and appearance

- Reconstructed the [November appearance](design-preview/standing.png) from the available pictures. The interim rectangular fit model was superseded by an oval helmet, internal pitch fork, white body and hip covers, round grille, four fingers plus thumb, blue-grey limbs and mint controls. The torso is wider, arms longer and the legs differ from that illustration. The latest [standing](../cad/reach/output/Standing.png) and [raised](../cad/reach/output/Reach.png) renders use the actual STL files. The MP4 uses Blender 5.1.2 and the commanded angles over 106 frames at 12 fps. Its screen is illustrative. Webots sensor results are recorded separately.
- The first generator attempt produced disconnected helmet mounts. Intermediate fits caught electronics, carrier, hand, shoulder and opposing-foot collisions. Rounded covers initially produced multiple solids. Reworked their attachment webs. Recessed the control and regulator envelopes, trimmed the electronics carrier, narrowed the upper fork and relieved the shin and hip paths. The final FreeCAD assembly reopened with 59 valid objects. The reimported STEP contained 29 valid solids, approximately **220.7 mm wide × 124.6 mm deep × 308 mm tall** in neutral. Each STL was a connected, closed volume under 180 mm per dimension.
- [Reach audit](reach-clearance.json) found **zero** static pairs above 0.01 mm³ across 29 printed solids and 30 device boxes. **621 sampled comparisons** passed, including 42 head/fork, 42 head/body, 168 raised-arm and head, 83 shoulder, 100 hip or ankle, 150 opposing-leg and 36 battery-removal cases. These are discrete tests, with contact and gaps allowed. The actual screws, horn stack, bearing supports, harness, strain relief, adhesive or clips, clearances after printing and strength are unresolved. The listed solid volume is about 747 cm³ before slicing. Do not infer actual weight or print cost from the simulation.
- The older 49-part design still fails its own audit below. Do not mix its exports or its dock with Reach.

### Motion, power and controls

- Apple Silicon macOS, Webots R2025a, 8 ms steps, nominal friction 0.78, self-collision, ideal motors and simplified collision shapes. The [initial heavier rig](reach-initial.json) fell during shuffle and reached only 2.22° on heel tap. The first parameter trial controller stopped due to an incorrectly scoped variable. Corrected it before running [36 preliminary](tuning.json) and [60 refined](tuning2.json) trials. Parameters in order are hip amplitude, larger and smaller ankle amplitudes in degrees, phase offset in radians and BPM. The initial stable revision fell short at 27.62 cm. Changed bilateral heel roll, hip lead and amplitudes. The test target stayed at 30 cm forward over ten cycles.
- [Reach, 833 g assumed](webots-cad.json) passed six of six trials at 100 BPM. The right shoulder peaked at **162.92°**, crossed three peaks and returned to 0°. With the neutral palm point (1, −90, 74) and pivot (0, −90, 171) mm, sampled palm height during the strokes was **249.86–264.02 mm** in torso coordinates. The face centre is 258 mm high. The left arm stayed at rest. There is no independently rotating wrist. Both arms reached high in the limit sweep. Sway, heel tap, bounce and shuffle passed. The latter travelled **31.64 cm forward** with **14.4°** maximum tilt. A fall or substantial drift is still possible with different timing, friction or mass.
- [Cross-check](reach-crosscheck.json) shows that the same stride only moved the older 388 g fixture 19.15 cm. The compact Webots model now uses its original 13.4° hip and 18°/11° ankle profile for live and batch playback, while Reach uses 12.5° hips, 15°/9° ankles and 1.35 rad phase lead. [Compact reference](webots.json) passed all six including 31.16 cm forward. Only the Reach world has the new link dimensions. The compact report's Reach height is a projection. The two shuffle passes are specific to their own profiles. The final 12 trials ran in a single minimized process. The launcher now opens Reach by default.
- Rebuilt the shared code and both ESP-IDF 5.5.5 head configurations, default disabled and isolated motor/floor/SER0046 enabled. [Native and panel checks](reach-desktop.txt) passed three peaks and return at 60, 100 and 130 BPM, left/right lifts, fault, quiet and gesture checks. Persistence, [136 regression cases](v1-regression.txt) and [six offline integration checks](demo-offline.json) passed. Reran the wave checks after adding elapsed time to telemetry. The prior Wokwi test and audio firmware build below stand. The Wokwi stand-in verifies output gating and cannot validate this servo's travel, load or horn calibration.
- [Seven ngspice scenarios](power.json) matched expected behavior, including expected undervoltage. Added a hypothetical 6.46 A pulse to assess sensitivity, with an ideal higher-current source instead of clipping demand to 5 A. Nominal pack minimum was **6.754 V**, below the 6.8 V cutoff, and input peaked at **7.18 A**. This intentionally exceeds the candidate 5 A supply. The 1.66 A increment is a stress margin, not a measured load. Require measured startup, loaded and blocked currents, an appropriately rated converter, wiring, fuse, BMS, discharge check and charger match before a battery purchase.
- Rechecked all 30 BOM lines and arithmetic after the speaker quote changed. Parts plus allowances total ₹12,916.30 before printing, shipping, duties, service and any extra tax. No supplier confirmed a delivered price or reserved parts.

### Reproduce the current revision from the project root

Use the earlier toolchain setup below, plus Trimesh and Manifold3D in the audit interpreter. Use bpy 5.1.2 for optional offscreen rendering. Ignore the historical baseline commands that target the old shell.

```sh
v2/tools/build-shared.sh
v2/cad/build.sh
.venv/bin/python v2/cad/check_reach.py
.venv/bin/python v2/webots/build_world.py
.venv/bin/python v2/webots/build_world.py --cad
.venv/bin/python v2/webots/sweep.py v2/webots/worlds/dizzy_v2.wbt v2/webots/worlds/dizzy_v2_cad.wbt
env PYTHONPATH=. .venv/bin/python v2/tools/test-reach.py
.venv/bin/python v2/hardware/power/check.py
.venv/bin/python v2/cad/render_reach.py
.venv/bin/python v2/cad/render_reach.py --motion
ffmpeg -framerate 12 -i v2/.work/reach-frames/frame%03d.png -c:v libx264 -pix_fmt yuv420p -crf 16 -movflags +faststart v2/cad/reach/output/Wave.mp4
```

## 17 December 2026 • Archived pre-Reach review

**Proceed with unpowered samples and a supported electronics bench. Hold the full enclosure, battery order and free walking.** Local changes on top of GitHub main `7b56823`, Apple Silicon macOS. No board was flashed, powered or measured. [Buy list](../hardware/PROCUREMENT.md) · [Bring-up](../hardware/ASSEMBLY.md) · [Sample parts](../cad/bench/)

### Mechanical results

- **Available shell failed.** Rebuilt the checked-in FreeCAD generator and component manifest in a scratch directory. All 49 exports passed the original solid, watertight and 180 mm checks. All 25 provisional component boxes cleared one another. The new Trimesh 5.2.5 and Manifold3D 4.0.0 check found 65 component-to-print and 85 print-to-print pairs above 0.5 mm³, excluding dock and gauge. These are intersection candidates. Conservative boxes can overstate rounded parts, and some printed contacts may be intended. Investigate the display cassette, pitch servo/yoke, shoulder supports, battery opening and electronics backplane before printing. A [reference PCA9685](https://www.adafruit.com/product/815) is 62.5 × 25.4 mm before headers. The existing 25 × 28 mm board allocation cannot establish carrier fit.
- **Motion clearance failed.** Using the mesh exporter pivots, at least one intersection appeared in all 25 sampled head poses, 7 shoulder, 5 hip and 5 ankle samples per side, and 8 of 13 rearward battery positions with the door removed. This samples exported geometry, with each limb group tested separately. It excludes wiring, connectors and continuous collision detection. [Pair volumes and sample results](clearance.json)
- The November preview is a different 48-part assembly. Its Page is readable, but the binary attachments could not be retrieved through Pages. No matching source was found in this checkout, local downloads or Drive. Its archived clearance results cannot clear the checked-in shell. Obtain measured modules, the revised source and horn locations before finalizing supports and rerunning the audit.
- **Bench kit passed model checks.** Four new [FreeCAD bench tools](../cad/bench/checks.json) passed shape validity, single solid, watertight export, nominal envelope and mutual separation checks. The independent STL body-count routine needed unavailable SciPy. Manifold decomposition instead confirmed one connected solid per STL. Sample fit, load capacity and print accuracy remain unmeasured.

### Electronics and firmware

- **Wokwi CLI 0.29.1 passed the live scenario.** The first launch used an incorrect relative scenario path. Subsequent runs stalled on the custom OE assertion and Talk input. Probe loopbacks exposed failed body bus reads. Splitting the three body addresses into independent instances restored responses. Arduino ESP32-S3 and all three WASM models built. The final run shared floor-arm and stop decisions with the head firmware. Zero or one foot down blocked arming. Both feet allowed it. Four enable checks saw pulses on eight outputs. Startup, disarm and stop, low-voltage and horizontal-tilt injections disabled them. Both crown inputs and Talk toggle/30 s timeout passed. RTC boot read returned 13:20:00. [Serial evidence](wokwi.txt)
- Checked schematic H2 mapping, UART crossover, I²S pins, eight driver channels and the fixture's five bus endpoints against the wiring table and source. The fixture uses ideal rails, digital injection, a read-only clock subset and separate test code. Actual ADC conversion, BMI configuration, switch interruption, board pull-ups, audio, AMOLED and real PWM timing remain unverified. [Wiring](../hardware/wiring.csv) · [Waveshare schematic](https://files.waveshare.com/wiki/ESP32-S3-Touch-AMOLED-1.75/ESP32-S3-Touch-AMOLED-1.75.pdf)
- **Firmware builds passed.** Installed a missing RISC-V debugger in the local ESP-IDF toolchain. Built ESP-IDF 5.5.5 audio and S3 head, plus an isolated compile with both motor and floor options enabled. Production defaults keep both off. Host C++ safety checks passed. LVGL deprecation and UART initializer warnings remain. The BSP used controller 1, conflicting with the original body bus. The body now selects the other controller. Added OE preload, failed bus/IMU initialization checks, immediate stop assertion, local release after startup, fault latching on PWM write failure and upper-body sensor monitoring. Verify all of these on an unloaded rig.
- **Timing sensitivity.** Replayed native poses at 60, 100 and 130 BPM with the firmware's 1.8° per update limiter at 20/24/30 ms for 12 s. Targets stayed within software limits. At 100 BPM, maximum ankle tracking error after 2 s rose from 0.16° to 3.76° between 20 and 30 ms. The firmware now budgets I/O inside each 20 ms period. Both head configurations rebuilt successfully. Measure real loop time and jitter. Webots receives ideal targets.
- **Power limitations.** All six ngspice cases matched their expected outcomes with the prescribed 4.8 A motor and 1.45 A logic peaks. Only fresh and nominal sources cleared both 4.75 V rails and the 6.8 V pack threshold throughout the original five cases. Low charge dipped to 6.334 V at about 6.05 A input. Aged and undercharged cases also violated rail limits. A 100 ms firmware sample can miss a short sag. The original source forces motor voltage to zero on cut. An additional high-impedance cut with 1000 µF and a hypothetical 1 kΩ discharge path retained 4.934 V about 10 ms later. Measure discharge, actual disconnect time, startup, stall, heating and BMS behavior. [Power data](power.json)

### Motion and desktop

- **Webots R2025a passed 12/12 trials** with self-collision on. Initially the idle arm moved 2.68° in both wave trials, including after settling. Providing 0.5° clearance behind the 0° command limit stopped the simulated disturbance. Command range stays 0–90°. Reran both scenes in one hidden session. Each completed 10 shuffle cycles at 31.16 cm forward, 13.77° maximum tilt and no fall. The greeting peaked at 86.1° with 0.00° sampled idle-arm excursion. Sway, heel tap, bounce and limit sweeps passed. Both use the same simplified contact bodies and 388 g reference mass. Verify the physical hard stops, mass and balance separately. [Reference](pre-reach-webots.json) · [CAD visuals](pre-reach-webots-cad.json)
- **Desktop passed.** 136 pytest checks, LVGL 24 reactions plus six status faces, persistence, MQTT stand-in authentication and bidirectional gestures, and six integrated checks passed with a separate local state directory and Mosquitto. Chrome used a generated microphone fixture, Whisper and Piper. Mobile layout, three games, alarms, touch, movement lockout and simulated music passed. Archived live Gemini results below were not repeated. [Regression](v1-regression.txt) · [Offline run](demo-offline.json) · [Browser](browser.json)

### Reproduce from the project root

Use the toolchains in the [V2 guide](../README.md). Set the Wokwi token locally, install Trimesh and Manifold3D in the analysis environment, and run the clearance audit after rebuilding the CAD in a scratch copy. Its nonzero result flags pending intersections. Use the FreeCAD bundled Python with its Resources/lib on PYTHONPATH for bench.py.

```sh
.venv/bin/python -m pytest -q
v2/tools/build-shared.sh
v2/tools/build-preview.sh
v2/.work/preview/dizzy-preview --test
c++ -std=c++17 -Iv2/firmware/head/main v2/firmware/head/test/safety_test.cpp -o v2/.work/rig-safety
v2/.work/rig-safety
v2/tools/firmware.sh audio
v2/tools/firmware.sh head
v2/tools/build-wokwi.sh
wokwi-cli v2/hardware/wokwi --timeout 50000 --scenario controls.yaml
python3 v2/hardware/power/check.py
.venv/bin/python v2/webots/sweep.py v2/webots/worlds/dizzy_v2.wbt v2/webots/worlds/dizzy_v2_cad.wbt
.venv/bin/python v2/cad/check_clearance.py
```

For the demo, run `v2/tools/start-demo.sh --port 18941 --storage v2/.work/physical-review` and use the same MQTT port for each process. Run `v2/tools/test-demo.py --url http://127.0.0.1:18941`, `test-bridge.py` and `test-persistence.py` with the project Python and PYTHONPATH set to the repository root. The browser check needs its generated WAV and Playwright dependencies. Use `node v2/tools/browser-check.cjs http://127.0.0.1:18941`. This review redirected its screenshot to scratch storage.

## Archived design preview

The [26 November design preview](design-preview/) records 48 watertight printable parts, zero modeled component overlaps above 0.5 mm³, and clearance in sampled CAD poses. Both Webots scenes passed six trials. The revised CAD scene shuffled 30.87 cm without a fall and the greeting peaked at 86.1°. A live Wokwi harness run covered motor arming and lockout, eight PWM channels, both crown pads, and the Talk timeout. Five ngspice cases produced their expected results.

These are archived results from the preview revision. The checked-in CAD and Webots source below correspond to an earlier revision. The 180° shoulder is still a proposed upgrade. Physical fit, strength, power, touch, and audio checks remain pending.

During the preview import, all nine media files matched the source SHA-256 digests and both GIFs decoded frame by frame. The checkout's Python suite passed 136 tests, and the C++ firmware safety host test passed. Those checks apply to the checkout and the imported files. The simulator results above come from the earlier preview run.

## Earlier Mac results

| Check | Result |
|---|---|
| V1 regression | 131 tests passed. V2 assets and runtime are in a separate project. |
| Shared LVGL renderer | Rendered all 24 reactions and six status faces. Desktop actions preview and assign multiple picks. Idle held still between its clocked blink windows. |
| Local tools and preferences | Alarm, touch snooze, timer, and restart persistence passed with a simulated device. Preferences and alarms survived a fresh process loading saved state. |
| Phone controls | Simulated connection, track skip, disconnected command rejection and gain recovery passed. Volume returned to 65% after a speech duck. |
| Voice in the browser | Automated Chrome microphone fixture used Start and Stop. Generated audio (not a real microphone recording) passed through Whisper, transcribed “Look left,” drove the simulated head, and produced a Piper reply. The same panel was checked at mobile width. |
| Live Gemini | Text requests to the live Gemini provider received replies. A separate text request drove the device tool and confirmed a measured 24° simulated head turn. Gemini was not tested with live microphone audio. Ambiguous alarm wording asked for AM or PM and accepted the follow-up. |
| Partner gestures | Waves and good-night events were acknowledged by the two simulated identities on Mosquitto. Duplicated and expired events were covered. A stand-in for the hardware tested device authentication, action acknowledgments, and gestures in both directions. |
| Real firmware build | Both ESP-IDF targets built. The S3 build includes the Waveshare board support package, codec I/O and independent local tools. The Classic ESP32 build includes A2DP, AVRCP and I²S. Neither binary has been flashed to a physical robot on this Mac. |

## Earlier motion and power results

- **Webots.** Ten shuffle cycles covered **30.4 cm forward** and **31.6 cm total**, without a fall. The sway, heel-tap and bounce trials each remained upright for 60 seconds and moved their target joints. The joint-limit sweep measured approximately ±45° yaw and −20° to +25° pitch, plus both shoulder axes. The final run had self-collision enabled. The CAD-derived scene uses the same physics model with the exported visible shell meshes.
- **ngspice.** The fresh, nominal and low-charge source models kept both rails above 4.75 V under prescribed loads. Aged and undercharged profiles fell below the limit and were flagged as expected. The model reached about 6.1 A pack demand in the low-charge case. It does not model the actual BMS trip curve, converter loop, motor feedback or heating.
- **FreeCAD.** 49 individual printable solids were valid, watertight and within the provisional 180 mm envelope using sampled STL bounds. There were zero overlaps between modeled component boxes in the final placement layout. This check covers the boxes only. Connector extraction, cable strain, fastening, shell clearances and the final weight distribution need a measured assembly. The printed solids are about 268 g solid-equivalent for the robot and about 330 g including the dock and gauge. Slicer mass and a real loaded gait rig will determine the final mass.

## Pending and release conditions

| Check | Reason or release condition |
|---|---|
| Full firmware and circuit | Replay stop and fault tests with the actual firmware and bench instruments. The live Wokwi scenario uses a separate sketch and shared host logic. |
| CI coverage | The December 17 main push ran V1 pytest. The local checks above also cover V2. |
| Real Android and iPhone music | Verify actual pairing, AVRCP support, 30-minute audio streams, reconnect and ducking on the built speaker. |
| Real microphones and headphones-off speaker output | Verify the Waveshare mic channels, recording latency, local speaker playback and physical chest switch. The automated voice check used generated audio. |
| Real AMOLED response | Measure 100 ms input feedback, 30 fps animations, safe-area clipping and power on SKU 31261. |
| Physical power and gait | Verify protection, current ratings, rails, shutoff and temperature under load. Weigh the open rig before gait evaluation. Early simulated gait variations failed or fell, and the passing gait is closely tuned to the tested model. Add the actual battery, retest ten strides and three 60-second dances, and report measured battery runtime. |
| Print approval and budget | Confirm measured mounts and removal paths, slice the parts, and get a print and delivery quote. The [later buying estimate](../hardware/PROCUREMENT.md) exceeds the original ₹10,000 target. |

Raw checks are in [demo.json](demo.json), [browser.json](browser.json), [persistence.txt](persistence.txt), [device-bridge.json](device-bridge.json), [webots.json](webots.json), [webots-cad.json](webots-cad.json), [power.json](power.json) and the [FreeCAD fit report](../cad/output/fit-report.json).
