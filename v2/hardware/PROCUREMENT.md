# Dizzy V2 • Hyderabad buying guide

**Current M2 work** · [Builder brief](M2-BUILDER.md) · [Cost sheet](M2-BOM.csv) · [Three-rail wiring](M2-wiring.csv) · [Neck leads](M2-neck.csv) · [Report](../reports/TEST-REPORT.md). Use these files for quotations only. Keep purchases on hold. The old single motor supply, pack and shopping stages below are superseded.

## Historical instructions and references

## M1 quote update

Use the [M1 comparison sheet](M1-BOM.csv) for the rebuilt enclosure. **No approved shopping cart yet.** Replacing the old ₹474.95 UBEC price with a [₹4,989 MG Super Labs reference](https://www.mgsuperlabs.co.in/estore/Brand/Pololu-India/Pololu-5V-9A-Step-Down-Voltage-Regulator-D24V90F5?limit=75) yields ₹17,430.35 across priced rows. This retains a ₹749 pack for comparison that fails stress cases. Excludes the new harness, prints, fixture, engineering, shipping and tax adjustments. Confirm prices and stock. [Pololu describes variable available current](https://www.pololu.com/product/2866) depending on input and cooling. Obtain a delivered quote and instrumented qualification at the actual operating point before accepting this or a cheaper substitute. The 22 × 44 × 12 mm volume assumes direct leads. A terminal block could exceed it.

The shops below are leads. The old sample stages and ₹12,916.30 figure below refer to Reach. Request a supported integration quote with the M1 files first. No local stock or build contract has been confirmed.

## Earlier price survey and shop contacts

18 December 2026 · One open prototype · [Shopping CSV](BOM.csv) · [Wiring](wiring.csv) · [Test results](../reports/TEST-REPORT.md)

## Hyderabad supply and assembly

**Request a complete build quote first.** The owner has no bench. Send the [one-unit brief](BUILDER.md) to [T-Works prototype services](https://tworks.telangana.gov.in/proto-services), which covers individual innovators. Ask if they will take on sourcing, mechanical changes, wiring, calibration and instrumented testing as one job. [Electronics and testing lab](https://tworks.telangana.gov.in/electronics-testing-lab) · [Raidurgam office](https://tworks.telangana.gov.in/contact) · enquiries@tworks.in · proto@tworks.in · listed visit hours Mon–Fri 11 am–5 pm. Arrange the visit first. [iMake](https://www.imake.in/product-development.html) is an alternative at Hardware Park Phase 2. Ask whether it takes individual projects.

- **Koti, Waveshare and special orders** — [Roland Electronics](https://rolandelectronics.in/brand/waveshare/), 4-3-345/5 Gujarati Galli, Bank Street, Koti 500095. WhatsApp **+91 98490 70411**. [Special imports and pickup](https://rolandelectronics.in/). Request a landed quote on Waveshare 31261, two DFRobot SER0046s, PCA9685 with accessible OE and a 28 mm, 4 Ω speaker. Ask for photos of labels, connectors and dimensions.
- **Uppal** — [KSP Electronics](https://kspelectronics.in/contact-us/), **+91 95504 21866**, another lead for basic parts and local delivery. Confirm stock, pickup location and cost first.
- **Kondapur** — RoboKreeda, office 223, second floor, Divine Hive Space 2.0, Whitefields Road, 500084. Call or WhatsApp **+91 73963 72530** to confirm pickup and stock. The listed MG90S is ₹188.80. If you only need one, the online ₹142 option saves ₹46.80 before travel and shipping. Ask for a 180° positional unit with horn and mounting screws. [Store listing](https://robokreeda.com/product/robokreeda-servo-motor-mg90-9g/) · [Directions from your current location](https://www.google.com/maps/dir/?api=1&destination=Divine+Hive+Space+2.0+Whitefields+Road+Kondapur+Hyderabad)
- **Koti** — Compare small parts at Gujarati Galli, Sultan Bazaar. Heera Electronics, G-8 Jain Market opposite Gujarati School, **040 6610 8033**, is a directory lead. Ask for wires, switches, connectors, passives, perfboard and hardware. Get a quote before traveling. [Market guide](https://lbb.in/hyderabad/gujarati-galli-c9e1e0/) · [Shop directory](https://www.bharatibiz.com/en/heera-electronics_8o-040-6610-8033) · [Directions](https://www.google.com/maps/dir/?api=1&destination=Gujarati+Galli+Koti+Hyderabad)
- **Comparison for the builder** — All seven Sample items can be sourced from Techtonics with its [₹190 MG90S](https://techtonics.in/product/towerpro-mg90s-mini-digital-metal-gear-servo-motor-180-degree/). Total ₹1,113. Its pages advertise free shipping above ₹999. Prefer that cart if the split cart adds more than ₹48 in fees, after checking availability and tax for your PIN code.
- **Head** — Both [Hubtronics ₹3,439](https://hubtronics.in/esp32-s3-touch-amoled-1.75) and [DNA ₹4,198.99](https://www.dnatechindia.com/waveshare-esp32-s3-touch-amoled-1-75-development.html) showed no stock. Ask for a delivered quote and lead time on **31261** with its voice speaker. [Manufacturer listing](https://www.waveshare.com/esp32-s3-touch-amoled-1.75.htm?sku=31261). The current BSP targets the standard 1.75 board. Other screen sizes and variants require separate checks.
- **Shoulders** — [DigiKey India](https://www.digikey.in/en/products/detail/dfrobot/SER0046/11613083) lists SER0046 at ₹659.30 each. Get the delivered pair cost including tax and shipping. A substitute must be positional, fit the case and horn, pass current and load tests, and reproduce 164° usable travel with its own calibrated pulse map. A 360° continuous-rotation drive will not hold these poses.
- **Printing** — Quote the [servo bridge](../cad/bench/Servo_bridge.stl) first. A [Hyderabad PETG service](https://www.uncalledinnovators.com/store/shiv-ajay-3d/3d-printing) lists ₹6/g and an hourly rate. The bridge is about 10.7 g solid-equivalent, roughly ₹64 by weight before minimums, setup and delivery. Request a slicer quote. Hold the full shell.

## Budget and quantities

| Stage | Amount | When to spend |
|---|---:|---|
| Sample | ₹1,065.00 | Verify horn, gear play, control inputs and driver OE behavior. |
| Logic | ₹2,006.62 | Once the head supply is confirmed. Reuse cables and shop stock where possible. |
| Hold | ₹9,844.68 | Includes ₹4,200 for the head. Confirm availability, power, dimensions and fit before ordering individual lines. |
| Parts including allowances | **₹12,916.30** | Two SG90 neck, two SER0046 shoulder and four MG90S leg servos. |
| Additional costs | Quote separately | Printing, revisions, shipping, import fees, tax where excluded, assembly, programming and testing. |

The three stages are for the builder. They describe the order of verification. No checkout or local counter quotes were obtained. The catalog prices and allowances exceed ₹10,000 before fabrication. The standard head board is a procurement risk. Alternate pages show inconsistent inventory. Require explicit confirmation before paying. Other Waveshare sizes, display families and variants require a port, pin review and revised mechanical seat.

## Parts for one prototype

All amounts are in INR. Catalog links on allowance lines are sourcing leads. A second price check found the [same PUI speaker](https://www.digikey.in/en/products/detail/pui-audio-inc/AS02804PR-N50-R/7622242) at ₹433.13, saving ₹422.11 against the earlier allowance. Combine it with the two shoulders. Their merchandise subtotal is ₹1,751.73. DigiKey lists ₹1,200 delivery below ₹7,000, so compare the **₹2,951.73** combined delivered benchmark before taxes against a Koti quote. The project subtotal including this one shipment would be ₹14,116.30. Other shipping and assembly are extra. A lower-cost [₹149 28 mm 4 Ω speaker](https://www.rytronics.in/product/4ohm-3w-28mm-mini-speaker/) showed out of stock. Match depth and power rating before substitution.

| Stage | Part | Qty | Unit | Line | Source | Check |
|---|---|---:|---:|---:|---|---|
| Sample | SG90 positional 180° with horn and screws | 1 | 89.00 | 89.00 | [Techtonics](https://techtonics.in/product/towerpro-sg90-9g-micro-servo-motor-180-degree-rotation/) | Neck only. Check case and horn. |
| Sample | MG90S positional 180° metal gear with horn | 1 | 142.00 | 142.00 | [Quartz](https://quartzcomponents.com/collections/servo-motor/products/tower-pro-mg90s-servo-motor-with-metal-gear) | Generic. Confirm lot and tax, check backlash. |
| Sample | PCA9685 16-channel servo driver with accessible OE | 1 | 275.00 | 275.00 | [Techtonics](https://techtonics.in/product/pca9685-16-channel-12-bit-pwm-servo-driver-i2c-interface/) | Check OE bias before connecting servos. Keep V+ separate. |
| Sample | ESP32-WROOM-32 38-pin Bluetooth Classic dev board | 1 | 399.00 | 399.00 | [Techtonics](https://techtonics.in/product/esp-wroom-32-mcu-development-module-38-pin/) | Confirm GPIO16/17 exposed and USB type. |
| Sample | MAX98357A I²S mono amplifier | 1 | 130.00 | 130.00 | [Techtonics](https://techtonics.in/product/max98357-i2s-3w-class-d-amplifier-interface-audio-decoder-module-filterless-board/) | For chest audio only. |
| Sample | TTP223 3.3 V configurable touch module | 2 | 10.00 | 20.00 | [Techtonics](https://techtonics.in/product/ttp223-capacitive-touch-sensor-module-red/) | Require momentary active-low configuration. |
| Sample | 6×6 mm momentary tactile button | 10 | 1.00 | 10.00 | [Techtonics](https://techtonics.in/product/tactile-push-button-switch-4-pin-6x6x5-pack-of-10/) | Pack minimum. Two for Talk and Arm, simulate feet with spares. |
| Logic | 7Semi BMI270 Nano IMU Qwiic | 1 | 501.50 | 501.50 | [Evelta](https://evelta.com/7semi-bmi270-nano-6-axis-imu-sensor-board-qwiic/) | Torso, default 0x69. Include matching cable. |
| Logic | ADS1115 16-bit breakout | 1 | 205.32 | 205.32 | [Evelta](https://evelta.com/7semi-ads1115-16bit-4-channel-adc-board-with-pga-i2c/) | ADDR to GND for 0x48. |
| Logic | MCP23017 16-bit GPIO module | 1 | 424.80 | 424.80 | [DNA](https://www.dnatechindia.com/mcp-23017-16-bit-input-output-expander-I2C-module.html) | Require accessible GPA0–6, address straps low, RESET high. |
| Logic | DS3231 RTC and compatible backup cell | 1 | 235.00 | 235.00 | [Techtonics](https://techtonics.in/product/ds3231-real-time-clock-module-3-3v-5v-precise-with-battery/) | Check cell inclusion, 3.3 V operation and charging circuit. |
| Logic | USB-C data cable | 1 | 70.00 | 70.00 | [Techtonics](https://techtonics.in/product/usb-to-type-c-data-charging-cable-1-mtr/) | Reuse if owned. |
| Logic | Micro-USB data cable | 1 | 50.00 | 50.00 | [Techtonics](https://techtonics.in/product/usb-type-a-to-micro-usb-cable-1meter/) | Match audio board connector. |
| Logic | Resistors and capacitors assortment | 1 | 120.00 | 120.00 | [Local allowance](https://techtonics.in/product-category/electronic-components/capacitors/) | 30k and 10k 1% divider, 4.7k ×3, 10k spares, 100nF ceramics, 470 and 1000 µF 10 V or higher on 5 V rails. |
| Logic | Perfboard, jumpers, leads, wire, insulation, headers | 1 | 400.00 | 400.00 | [Local allowance](https://techtonics.in/product-category/electronics-parts/connector-and-jumpers/) | Qwiic 1 mm, 8-pin header, JST as fitted, heat shrink, wire sized to measured load, star terminals. |
| Hold | Waveshare ESP32-S3-Touch-AMOLED-1.75 SKU 31261 with voice speaker | 1 | 4200.00 | 4200.00 | [Allowance](https://hubtronics.in/esp32-s3-touch-amoled-1.75) | Out of stock. Verify 8-pin header, supplied speaker and exact bare-board version. |
| Hold | 28 mm 4 Ω chest speaker PUI AS02804PR-N50-R | 1 | 433.13 | 433.13 | [DigiKey India](https://www.digikey.in/en/products/detail/pui-audio-inc/AS02804PR-N50-R/7622242) | Verify depth, connector and speaker rating. |
| Hold | SG90 positional 180° second neck motor | 1 | 89.00 | 89.00 | [Techtonics](https://techtonics.in/product/towerpro-sg90-9g-micro-servo-motor-180-degree-rotation/) | Two total including sample. |
| Hold | SER0046 positional shoulder | 2 | 659.30 | 1318.60 | [DigiKey](https://www.digikey.in/en/products/detail/dfrobot/SER0046/11613083) | Verify usable travel, feedback insulation, load and horn before installing. |
| Hold | MG90S positional 180° remaining motors | 3 | 142.00 | 426.00 | [Quartz](https://quartzcomponents.com/collections/servo-motor/products/tower-pro-mg90s-servo-motor-with-metal-gear) | After load test. Four total including sample. |
| Hold | Normally open miniature foot switches | 2 | 75.00 | 150.00 | [Local allowance](https://techtonics.in/product-category/electronics-parts/switches-and-relays/) | Choose after measuring sole, lever travel and force. |
| Hold | Servo extension leads | 4 | 70.00 | 280.00 | [Techtonics](https://techtonics.in/product/servo-lead-extension-jr-cable-60cm-22awg/) | Only if required by routing. |
| Hold | Protected 7.4 V 2S 2500 mAh 3C pack with DC jack and Nylon-T | 1 | 749.00 | 749.00 | [Robu](https://robu.in/product/18650-li-ion-2500mah-7-4v-2s1p-protected-battery-pack-3c-2/) | Confirm BMS, connector polarity, current, dimensions and matched charger. |
| Hold | 8.4 V 1 A 2S Li-ion CC/CV DC plug charger | 1 | 709.00 | 709.00 | [Robu](https://robu.in/product/lithium-battery-charger-8-4v-1a-with-dc-plug-2-indicators/) | Candidate only. Require pack vendor confirmation. |
| Hold | 5 V 5 A motor UBEC | 1 | 474.95 | 474.95 | [Xbotics](https://xbotics.in/product/ubec-5v-5a-hv-switch-mode-bec-module/) | 4.8 A pulse nearly uses rating. Bench qualification required. |
| Hold | MP1584EN adjustable logic buck | 1 | 45.00 | 45.00 | [Techtonics](https://techtonics.in/product/mini-mp1584en-dc-dc-3a-adjustable-step-down-buck-converter-module/) | Bench candidate only. Set and load-test 5 V separately. |
| Hold | DC-rated master and independent latching motor cut-off with auxiliary sense contact | 1 | 500.00 | 500.00 | [Local allowance](https://techtonics.in/product-category/electronics-parts/switches-and-relays/) | Select ratings after measured start and stall currents. |
| Hold | Inline fuse holder and spare fuses | 1 | 100.00 | 100.00 | [Local allowance](https://techtonics.in/shop/) | Select from wiring, BMS and actual load. |
| Hold | Nylon-T mating connector pair | 1 | 20.00 | 20.00 | [Techtonics](https://techtonics.in/product/deans-nylon-t-connector-plug-male-female-connector-for-rc-lipo-esc-battery/) | Check pack termination. |
| Hold | M2/M3 screws, nuts, spacers, support pins, foot pads and straps | 1 | 350.00 | 350.00 | [Local allowance](https://techtonics.in/shop/) | Confirm lengths from real assembly. Include insulating pads. |

## Tools and decisions before powered tests

The contracted builder should provide a current-limited DC supply, multimeter, oscilloscope or suitable current probe, USB data leads, soldering tools, calipers, scale and a supported fixture. A supply for the complete rig must handle the measured transients. A PCA9685 output-enable pull-down, unsuitable charger plug, insufficient cut-off rating or missing BMS data blocks the corresponding power test. Verify the actual pack and charger together with the vendor. See the [bench sequence](ASSEMBLY.md).
