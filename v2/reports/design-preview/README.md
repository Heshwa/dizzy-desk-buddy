# Dizzy V2 enclosure and motion preview

These files came from the [26 November 2026 design preview](https://chatgpt.com/space/page_20179f4d3d408191a9832c3d7dc09176). The preview records recessed crown controls, a round AMOLED bezel, lower upper arms seated below fixed shoulder collars, and overlapping hip shrouds. The hand and front forearm print as one piece with four curved fingers and a tapered thumb.

![Dizzy V2 with the revised shoulder collars and overlapping hip covers](standing.png)

| Design detail | Files |
|---|---|
| Front and rear enclosure | [Front and rear views](front-rear.jpg) · [Assembly animation](assembly.gif) |
| Head, hand and ankle | [Round face and neck](head.png) · [Hand and forearm](hand.png) · [Ankle cuff](ankle.png) |
| Webots | [Greeting pose](wave.jpg) · [Wave, dance and shuffle recording](motion.gif) |
| Wokwi | [Startup, arming, stop, and fault lockout capture](wokwi.jpg) |

The preview records a **30.87 cm** shuffle without falling, an **86.1°** right-arm greeting, and passing sway, heel-tap, bounce, and joint-limit trials in both Webots scenes. The live Wokwi run covered motor lockouts, eight PWM channels, both crown pads, and the Talk button timeout. It used the separate Arduino harness on a simulated DevKit.

The preview reports **48 watertight printable parts** and zero modeled component overlaps above **0.5 mm³**. Sampled CAD checks cleared shoulder and hip movement, battery removal, and 25 combined neck poses. The Page has the updated FreeCAD assembly and the bench sample ZIP. This checkout's buildable CAD, Webots scenes, and firmware still describe the earlier checked-in configuration. The later preview measurements apply to the Page revision.

The 180° shoulder is a future revision. Bench measurements are still needed for finger strength, actual servo and pack fit, touch, microphone and speaker output, phone Bluetooth, and power under load. The rear USB-C outline reserves space. Main battery charging uses a matched 8.4 V charger on the dedicated battery lead with the robot switched off.
