# Dizzy V2 prototype test report

## Later design preview

The [26 November design preview](design-preview/) records 48 watertight printable parts, zero modeled component overlaps above 0.5 mm³, and clearance in sampled CAD poses. Both Webots scenes passed six trials. The revised CAD scene shuffled 30.87 cm without a fall and the greeting peaked at 86.1°. A live Wokwi harness run covered motor arming and lockout, eight PWM channels, both crown pads, and the Talk timeout. Five ngspice cases produced their expected results.

These are archived results from the preview revision. The checked-in CAD and Webots source below correspond to an earlier revision. The 180° shoulder is still a proposed upgrade. Physical fit, strength, power, touch, and audio checks remain pending.

During the preview import, all nine media files matched the source SHA-256 digests and both GIFs decoded frame by frame. The checkout's Python suite passed 136 tests, and the C++ firmware safety host test passed. Those checks apply to the checkout and the imported files. The simulator results above come from the earlier preview run.

## Passed on the Mac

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

## Passed in the motion and power models

- **Webots.** Ten shuffle cycles covered **30.4 cm forward** and **31.6 cm total**, without a fall. The sway, heel-tap and bounce trials each remained upright for 60 seconds and moved their target joints. The joint-limit sweep measured approximately ±45° yaw and −20° to +25° pitch, plus both shoulder axes. The final run had self-collision enabled. The CAD-derived scene uses the same physics model with the exported visible shell meshes.
- **ngspice.** The fresh, nominal and low-charge source models kept both rails above 4.75 V under prescribed loads. Aged and undercharged profiles fell below the limit and were flagged as expected. The model reached about 6.1 A pack demand in the low-charge case. It does not model the actual BMS trip curve, converter loop, motor feedback or heating.
- **FreeCAD.** 49 individual printable solids were valid, watertight and within the provisional 180 mm envelope using sampled STL bounds. There were zero overlaps between modeled component boxes in the final placement layout. This check covers the boxes only. Connector extraction, cable strain, fastening, shell clearances and the final weight distribution need a measured assembly. The printed solids are about 268 g solid-equivalent for the robot and about 330 g including the dock and gauge. Slicer mass and a real loaded gait rig will determine the final mass.

## Pending and release conditions

| Check | Reason or release condition |
|---|---|
| Wokwi live circuit | The earlier ESP32-S3 fixture and three custom WASM chips compiled. The initial CLI attempt stopped at its token check. See the later preview above for the live run. To reproduce on the checkout, first run `v2/tools/build-wokwi.sh` because `build/` is ignored. Wokwi exercises the separate Arduino harness. ESP-IDF firmware motor safety has its own verification. |
| Firmware ARM-key fault clear | Code review (not run, not built, not on hardware) found the physical ARM key cleared a latched motor fault without checking tilt. The fix requires a fresh IMU read at or below 12 degrees, stop switch released, IO ready and a healthy battery. The decision now lives in `v2/firmware/head/main/safety.hpp`, with `main.cpp` calling it. `v2/firmware/head/test/safety_test.cpp` checks the fault clear, floor arm, tilt latch, motion gate and servo power gate on a host compiler, including limits, a failed IMU read and NaN inputs. That is a logic test only. The ESP-IDF build of this change has not been run and nothing has been tested on a robot. Motor outputs stay off unless `CONFIG_DIZZY_ALLOW_MOTORS` is enabled (default off). Known small behavior changes: NaN tilt or battery readings now count as unsafe, and `board_buttons()` is read each time floor arming is checked. |
| Automated tests in CI | A GitHub Actions workflow runs the V1 pytest suite, the firmware safety-logic host test and static source guards on push and pull request. It does not run Webots, ngspice, Wokwi, FreeCAD or the ESP-IDF builds. V2 `v2/tools/test-*.py` checks need a running demo server and are not in CI. |
| Real Android and iPhone music | Verify actual pairing, AVRCP support, 30-minute audio streams, reconnect and ducking on the built speaker. |
| Real microphones and headphones-off speaker output | Verify the Waveshare mic channels, recording latency, local speaker playback and physical chest switch. The automated voice check used generated audio. |
| Real AMOLED response | Measure 100 ms input feedback, 30 fps animations, safe-area clipping and power on SKU 31261. |
| Physical power and gait | Verify protection, current ratings, rails, shutoff and temperature under load. Weigh the open rig before gait evaluation. Early simulated gait variations failed or fell, and the passing gait is closely tuned to the tested model. Add the actual battery, retest ten strides and three 60-second dances, and report measured battery runtime. |
| Print approval and budget | Confirm measured mounts and removal paths, slice the parts, and get a print and delivery quote. The [later buying estimate](../hardware/PROCUREMENT.md) exceeds the original ₹10,000 target. |

Raw checks are in [demo.json](demo.json), [browser.json](browser.json), [persistence.txt](persistence.txt), [device-bridge.json](device-bridge.json), [webots.json](webots.json), [webots-cad.json](webots-cad.json), [power.json](power.json) and the [FreeCAD fit report](../cad/output/fit-report.json).
