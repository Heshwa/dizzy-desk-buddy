# Dizzy M2 · display, battery and wiring review

**Request a sample quotation only.** Do not order the full set, make a production cable, print all parts or enable motor outputs. I need a workshop to handle fitting and powered tests. Please provide a written quotation for one prototype and identify any conditions you cannot meet.

## Display options in India

| India listing at review | Listed price | Fit decision |
|---|---:|---|
| [DNA Technology, 11390 / DAK649](https://www.dnatechindia.com/waveshare-esp32-s3-touch-amoled-1-75-development.html) | ₹4,672.80 incl. GST | Selected. Product page showed 15 in stock. Waveshare 31261, 466 × 466, standard board. |
| [Hubtronics, 31261](https://hubtronics.in/esp32-s3-touch-amoled-1.75) | ₹3,439 incl. GST | Lower price, zero available on direct page. Check again before ordering. |
| [31262 with case](https://hubtronics.in/esp32-s3-touch-amoled-1.75-b) | ₹3,949 | Alternate only after verifying the removable case and identical bare stack. Zero listed. |

The direct product pages take priority over conflicting cached search snippets. No reservation or Hyderabad delivery check. Request the speaker, plug and rear board photograph before authorising a sample. The [manufacturer's hardware reference](https://github.com/waveshareteam/ESP32-S3-Touch-AMOLED-1.75/blob/main/HARDWARE_REFERENCE.md) identifies 31262 as the standard board supplied with a case. Reject the GPS version because it can share the two body bus pins. A 2.8-inch round screen alone exceeds the existing 49.9 mm bore. It would require a different head, carrier, display driver and load model.

[Side views](../reports/M2/Display-views.png) · [Clearance results](../reports/M2/display-fit.json) · [CAD](../cad/m2/README.md)

Measure a 48.96 mm outside diameter, 10.40 mm stack, standoff positions and actual header against the design. The design places the front surface at X 49 mm, with a 46.6 mm mask opening, 0.18 mm nominal axial gap to the mask and 0.47 mm nominal radial gap to the bore. Check screw tips, adhesive thickness and plug clearance. USB is a service connection with the board removed. Test the lit edge, clock, menu targets, microphones and crown touch controls with a sample bezel. The view-angle estimates are geometric bounds. There is no optical or touch test on a retail unit yet.

## H2 on the photographed board

The [Waveshare PDF, sheet 1, H2](https://files.waveshare.com/wiki/ESP32-S3-Touch-AMOLED-1.75/ESP32-S3-Touch-AMOLED-1.75.pdf) and [Waveshare GitHub reference](https://github.com/waveshareteam/ESP32-S3-Touch-AMOLED-1.75/blob/main/HARDWARE_REFERENCE.md) disagree. [The neck schedule](M2-neck.csv) uses the PDF, independently corroborated by the [Waveshare rear photograph](https://www.waveshare.com/img/devkit/ESP32-S3-Touch-AMOLED-1.75/ESP32-S3-Touch-AMOLED-1.75-details-intro.jpg). Looking at the PCB rear with the USB socket on the right and the long socket at the bottom, read **IO18 · IO17 · IO16 · RXD · TXD · 3V3 · GND · VBUS** left to right. Pin 1 is on the right. A mating plug viewed from the other side is mirrored. Follow verified **signals** on the actual revision. Never select a mapping by trial power-up.

| Pin | PDF and current CAD schedule | GitHub hardware reference |
|---:|---|---|
| 1 | VBUS | VBUS |
| 2 | GND | GND |
| 3 | 3V3 | 3V3 |
| 4 | GPIO43 TX | GPIO44 RX |
| 5 | GPIO44 RX | GPIO43 TX |
| 6 | GPIO16 OE | GPIO17 SDA |
| 7 | GPIO17 SDA | GPIO18 SCL |
| 8 | GPIO18 SCL | GPIO16 OE |

Workshop sign-off requires the board revision, pin-one photograph and unpowered continuity record. Confirm each route against the matching schematic and accessible test points. If inaccessible, obtain manufacturer confirmation. Update the harness drawing before fabrication. Check OE through reset and cut-off on a current-limited fixture with the motor supplies disconnected. Verify 3.3 V logic and cross the UART by signal. Isolate external VBUS before USB. The onboard cell port is for one cell only. Never connect the 2S pack there.

## Battery request for one unit

[VoltBee](https://voltbee.in/custom-battery-packs) accepts single prototypes. Please quote one finished protected pack with a manufacturer-matched charger and delivered test report. The [GEB reference](https://www.geblipo.com/product/geb-18650-7-4v-1500mah-10c-li-ion-battery-pack-2s1p/) is the model envelope. A custom equivalent needs its own qualification.

- 2S1P lithium-ion, 7.4 V nominal, 1,500 mAh target, integrated protection and documented cell balancing, rated keyed connector, strain relief and insulated leads. Provide cell type, protection thresholds, charger specification and compliance documents.
- Please quote a 15 A continuous pack. Document at least 10 A continuous capability through the entire protected path, including the connector. Report measured DC voltage drop under load. The assembly allowance is 80 mΩ total including protection, contacts, wiring, switches and fuses. A 1 kHz impedance figure alone is insufficient.
- Maximum pack body 37.5 × 69 × 19.5 mm, mass 89–95 g. Include a dimensioned drawing with lead exit, plug and bend space. Please advise before any substitution or case change.
- Return scope readings and thermal data to the integrator. Confirm charger compatibility in writing. Integrate only after separate protection, fuse, emergency cut and rail-discharge checks. Repeat gait trials using actual mass, balance, load and floor friction. No assumption of real battery life or safe operation follows from the circuit model.

[Complete cost list](M2-BOM.csv) · [Full commissioning requirements](M2-BUILDER.md) · [Power model results](../reports/M2/power.json)

## Battery reading and loss of logic power

The old divider could drive an unpowered ADC. The [ADS1115 data sheet](https://www.ti.com/lit/ds/symlink/ads1115.pdf) limits AIN0 to VDD + 0.3 V. Use the [new wiring schedule](M2-wiring.csv). The proposed sensing board requires an integrator to design and test it.

- Feed a 2.94 kΩ upper and 1 kΩ lower divider from BATT_RAW downstream of the master. Fit 100 nF across the lower resistor. This is the only battery-side feed to the measurement circuit.
- Route the divided signal through channel 1 of [TMUX1511PWR](https://www.ti.com/lit/ds/symlink/tmux1511.pdf). The TSSOP pins are 2 in, 3 out, 1 select, 14 supply and 7 ground. Connect a 49.9 kΩ bleed from the output at AIN0 to ground. Use 0.1% resistors. The effective ratio is about 4 to 1 when enabled. Keep the filter on the divider side. Ground unused selects.
- Power the mux and [MCP100-315](https://ww1.microchip.com/downloads/en/devicedoc/11187f.pdf) from the ADC 3.3 V rail with local bypasses. Drive SEL1 with the supervisor's active-low reset output. Only a released reset connects the measurement. Keep wiring, shunt and return away from the motor path. Check supervisor delay, abrupt brownouts, rise, fall and partial power with an oscilloscope. The proposed interlock is independent of the physical motor cut.
- [448 calculated corners plus simulated ramp](../reports/M2/sense.json) assume an ideal power-good edge and a 5 ms rail ramp. Require measured total battery error within ±0.10 V throughout commissioning. A stuck-high or biased reading can still defeat a software threshold. Require independent pack protection.
- Three consecutive acceptable samples are required before local clearing, arming or a fresh motion command. Starts below 7.65 V are blocked. A running voltage below 6.80 V, above 8.50 V or an invalid measurement latches stop without waiting for three samples. The threshold is for motor operation only. Never bypass the pack BMS.
