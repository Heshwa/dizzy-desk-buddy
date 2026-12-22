# Dizzy V2 Wokwi circuit harness

The M2 fixture models 7.80 V nominal, 7.44 V marginal and 6.30 V depleted. Press 0 for the marginal level. With both feet pressed, a fresh start must be refused below 7.65 V. The running low cutoff remains 6.80 V. The scenario checks the ADC code before accepting the blocked start, and checks distinct STOP, BATTERY and TILT reasons. See [the recorded live results](../../reports/M2/wokwi-live.json). Its ideal common 5 V supply is for loopback only. Follow the [separate motor rails](../M2-wiring.csv) in the physical design.

The circuit boots an ESP32-S3 test sketch on the DevKitC surrogate. The custom WASM chips model the PCA9685 PWM signals, DS3231 register access and the relevant registers for body buttons, ADC voltage and torso orientation. The three chip JSON files declare pins. The head AMOLED and audio run in other test environments.

The RTC model uses a fixed calendar and time derived from simulation seconds. It only checks read access. Backup operation, oscillator faults and time setting require separate tests.

The Arduino sketch includes the ESP-IDF project's `safety.hpp` for floor arming and stop decisions. It runs on a simulated DevKit with ideal supplies and button inputs. The Waveshare firmware, analog divider, physical cut-off, motor torque and current still need bench tests. GPIO4–12 are temporary output probes on the surrogate only. The same pins drive other peripherals on the Waveshare.

**On this configured Mac** use **Live Wokwi.command** in v2. This starts the [local controller](http://127.0.0.1:19787) for the official Wokwi CLI. Keep the terminal open. Use Restart circuit if the session expires. Turn on both feet, press Arm and wait for eight pulses. Stop should return the count to zero. Expand connections to inspect every simulator wire. This control panel uses buttons and serial output. For the graphical diagram, use **Wokwi VS Code.command** in its own VS Code profile. Press Shift-Command-P and choose **Wokwi: Start Simulator**. First use may require **Wokwi: Request a New License** and user sign-in. See the [official activation guide](https://docs.wokwi.com/vscode/getting-started). Use the serial monitor. Hold 8 and 9 together, tap 4, then use 5 to check stop. Hold 0 while pressing 4 with both feet pressed to test a refused marginal start. Use **Test Wokwi.command** for the full automated run. These buttons exercise the surrogate only. [Check the pictured physical header](../M2-RELEASE.md) before making a cable.

**For a fresh copy, build first.** Neither the `.wasm` chips nor the firmware binary are committed (`build/` is git-ignored). Create the `.wasm` files and `build/dizzy-v2-wokwi.bin` and `.elf` with `v2/tools/build-wokwi.sh`, which needs `arduino-cli` with the ESP32 core and `wokwi-cli`. Then open this folder in Wokwi for VS Code, or use the CLI with your local Wokwi token.

```sh
wokwi-cli v2/hardware/wokwi --timeout 65000 --scenario controls.yaml
```

| Control | Expected result |
|---|---|
| 1 Talk twice | Serial shows recording, then stop. Holding the test state for 30 seconds times out. |
| 2 and 3 Crown | Each produces a separate pet event. |
| 4 Arm | With both feet pressed, OE goes low and all eight channels pulse. Press again to disarm. |
| 5 Stop | The fixture disables servo PWM and reports motor lockout. |
| 6 Low battery | The fixture reports low voltage and disarms. Release the switch and rearm locally. |
| 7 Tilt | The fixture reports an invalid upright orientation and disarms. Release and rearm. |
| 8 and 9 Feet | Hold both for initial arming. With either missing, arming is rejected. |

The logic analyzer probes OE, yaw PWM, hip PWM and SDA. ADC voltage and tilt are injected fixtures. The 5 V circuit joins in this harness are idealized for Wokwi. Use the hardware wiring table for the actual isolated motor and logic supplies.

The ESP32-S3 sketch and all three WASM chips built successfully. The Wokwi CLI runtime requires a local `WOKWI_CLI_TOKEN`.

