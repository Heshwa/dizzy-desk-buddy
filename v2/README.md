# Dizzy V2

[Status and open work](../STATUS.md) · [Project memory](../PROJECT_MEMORY.md) · [Workshop archive](deliverables/Dizzy-M2-Engineering.zip)

**Current M2 prototype** · [Webots video](reports/M2/Webots.mp4) · [Studio replay](reports/M2/Dizzy-M2.mp4) · [CAD](cad/m2/README.md) · [Tests](reports/TEST-REPORT.md) · [Costs](hardware/M2-BOM.csv) · [Builder brief](hardware/M2-BUILDER.md). Double-click **Play M2 Webots.command** for one live sequence ending at rest. The nominal base stopped at 300.472 mm. With a separate preset on the 5% lighter assembly, all 14 sequences finished the walk within 5 mm and remained upright. Peak travel exceeded the target while settling. See the [revised face](reports/M2/Head.png) and [33 live Wokwi checks](reports/M2/wokwi-live.json). Hold purchases for physical fit, battery, protection and workshop verification. The M1 and Reach studies below are historical.

[Start with the illustrated guide](reports/M2/Guide.html) · [Fitted STEP](cad/m2/output/Fitted_interfaces.step) · [All 30 faces](reports/M2/Faces.png)

## Wiring and unpowered assembly

[System map](deliverables/assembly/Wiring-map.png) · [Print guide](deliverables/assembly/Wiring-Assembly.pdf) · [Trace a wire offline](deliverables/assembly/Trace-a-wire.html) · [Narrated video](deliverables/assembly/Wiring-Assembly.mp4) · [Rebuild the guide](tools/assembly/README.md)

Open the downloaded HTML locally to search a pin or joint. The video switches from wiring to exploded CAD at 03:39. Print pages 16-23 for the inspection record and tags. Keep power disconnected. The H2 drawing is provisional and the dry-fit sequence does not qualify the assembly.

## Try the current robot

Double-click **Walk 30 cm.command** to run only the walk and hold in Webots. Use **Live Wokwi.command** for [circuit controls and activation](hardware/wokwi/README.md) or **Test Wokwi.command** for the automated scenario. [Display availability, H2 wiring hold and battery request](hardware/M2-RELEASE.md) · [Walk-only recording](reports/M2/Walk-30cm.mp4)

Open [Dizzy Studio](reports/M2/Dizzy-Studio.html) in Chrome. It runs offline. Select **Full run**, **Walk**, **Sway**, **Heel tap**, **Bounce** or **Wave**. Drag to inspect the shell, scroll to zoom, or use **Face** and **Play all 30**. Expand **Move the head and arms** for manual poses. The timeline replays the measured Webots run. Manual changes preview poses without recomputing contacts or balance.

For the companion features on the configured Mac, double-click **Try Dizzy 3D.command**, choose **Follow panel**, then **Controls ↗**. Leave the terminal open. Keep the pet set to Dizzy and try the reaction library, games, clock, timers, speech and simulated phone. In Movement, select floor mode and arm the simulated robot before trying a dance or Shuffle. The live pose stays in place. For a new physics run use **Play M2 Webots.command**. Quit the local service with Control-C in its terminal.

[Complete film with chapters](reports/M2/Complete.mp4) · [30 expressions](reports/M2/Expressions.mp4) · [Workshop quote request](hardware/M2-ORDER.md)

## Earlier visual demo

[Watch the complete simulation](reports/original/Dizzy.mp4) · [Standing view](reports/original/Standing.png) · [Head-height wave](reports/original/Wave.png) · [Test report](reports/TEST-REPORT.md)

The default Webots scene recreates the [November proportions](reports/design-preview/standing.png) using the available views. The [Reach assembly](cad/reach/output/Standing.png) remains the larger engineering fit study. The smaller visual model has no verified internal layout.

For historical context only, see the [Hyderabad supply guide](hardware/PROCUREMENT.md), [parts list](hardware/BOM.csv) and [one-unit quote request](hardware/BUILDER.md). Use the [M2 quote request](hardware/M2-ORDER.md) for current work. An experienced builder should source and fit the measured parts, provide a supported rig and test the electronics. Defer production prints and battery selection until those checks are complete.

## Run on this Mac

1. Double-click **Start Dizzy V2.command**. It opens [the local control panel](http://127.0.0.1:8875).
2. Double-click **Open V2 Webots.command** to see the original proportions. Select **Movement → Wave** or say “Wave your hand”. Use `--show` to run the whole sequence once, `--cad` for Reach, or `--reference` for the historical compact rig. Select floor mode and arm it before trying a short dance or shuffle.
3. Try **Reactions**, select several stars and use **Use my favorites** to assign them to an event. Switch between Dizzy and Partner to see a wave or good-night greeting arrive.
4. Use **Start recording**, say “Look left”, then click **Stop recording**. Try “Tell me a fact about the Moon” for conversation and “Set an alarm for seven” for time clarification. Typed prompts use the same action path. Browser voice uses macOS microphone permission. The latest automated run used simulated microphone audio through the real Whisper/Piper pipeline.

The desktop demo uses the existing `.venv`, Whisper and Piper models, and Mosquitto. It reads the existing local `.env` for the Gemini key without printing it. Use `--provider ollama` to choose a local model instead. Clock, alarms, games and simulated phone music work with the language model unavailable. The desktop alarm and gesture state belong to the active simulator process. The flashed head firmware owns those local desk tools on the physical robot.

To open the independent LVGL preview, run `v2/tools/build-preview.sh` from the project root. Open `v2/.work/preview/dizzy-preview` and use the arrow keys to step through reactions. It uses the same C++ renderer as the AMOLED firmware.

## Circuits and firmware

- [M2 wiring](hardware/M2-wiring.csv), [workshop commissioning](hardware/M2-BUILDER.md), [Wokwi guide](hardware/wokwi/README.md) and [ngspice model](hardware/power/m2.cir).
- Run `v2/tools/firmware.sh audio` for the Classic ESP32 build and `v2/tools/firmware.sh head` for the Waveshare S3 build. The helper stages builds in a path without spaces and uses ESP-IDF 5.5.5.
- Set Wi-Fi, the Mac bridge URL and a local device token in the head's ESP-IDF **Dizzy V2** settings. Build with `v2/tools/firmware.sh head menuconfig`. Use the same token in the Mac environment as `DIZZY_V2_DEVICE_TOKEN` and run `v2/tools/start-demo.sh --bind 0.0.0.0` on a trusted LAN. Keep the token and Wi-Fi password out of project files and shared binaries.
- Use `v2/tools/firmware.sh head -p PORT flash monitor` and the equivalent `audio` command for each device. The default S3 image leaves motors disabled. Use the physical bring-up sequence before enabling upper-body or floor motion. On the completed hardware, put the audio board into discovery with **Menu → Phone music → Pair**, then pair with **Dizzy Music** in the phone's Bluetooth settings.
- The existing simulation and real device bridge have separate identities. The V2 body uses ESP-IDF and the Waveshare board support package. The electronics harness uses a DevKit surrogate and its own sketch.

## CAD and validation

- [Current CAD](cad/m2/output/Dizzy_M2.FCStd), [STEP](cad/m2/output/Dizzy_M2.step) and [clearance report](reports/M2/geometry.json).
- [November preview images and recordings](reports/design-preview/) and [design preview Page downloads](https://chatgpt.com/space/page_20179f4d3d408191a9832c3d7dc09176).
- [Checked-in FreeCAD assembly](cad/output/Dizzy_V2.FCStd), [CAD assembly guide](cad/README.md), and [component fit report](cad/output/fit-report.json) for the earlier source revision.
- The default world is `webots/worlds/dizzy_original.wbt`. The separate `webots/worlds/dizzy_v2_cad.wbt` scene displays CAD-derived meshes. See the [test report](reports/TEST-REPORT.md) for confirmed, failed and hardware-dependent checks.
