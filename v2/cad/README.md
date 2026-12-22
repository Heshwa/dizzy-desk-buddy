# Dizzy V2 mechanical studies

[Current M2 design](m2/README.md) · [Webots](../reports/M2/Webots.mp4) · [Test results](../reports/TEST-REPORT.md) · [Earlier M1](mechanical/README.md)

Use `v2/cad/build.sh` or `Build.FCMacro` for M2 and run `m2/pads.py` separately with FreeCAD Python. Use `mechanical/build.py` directly to regenerate M1.

## Reach · earlier fit study

[Standing](reach/output/Standing.png) · [Head-height wave](reach/output/Wave.mp4) · [Editable assembly](reach/output/Dizzy_Reach.FCStd) · [STEP](reach/output/Dizzy_Reach.step) · [Mesh checks](../reports/reach-clearance.json)

Run `reach.py` directly in FreeCAD Python to rebuild Reach. The generator `reach.py` writes `reach/components.json`, 29 named STL and OBJ files each, editable individual solids and 30 provisional hardware envelopes. STEP exports the shell parts in assembly coordinates. Use the FCStd for the hardware envelopes. Units are mm with +X forward, +Y left, +Z up. Webots geometry uses metres and local joint frames. The [November render](../reports/design-preview/standing.png) is the appearance reference. This is a reconstruction with a wider electronics bay, revised legs and longer arms.

### What to inspect before manufacturing

- Assemble on a fixture. The arm pivots are at (0, ±90, 171), the neutral right palm reference at (1, −90, 74) and the face centre at height 258. There is one rotating shoulder per arm. Fit the mirrored horn positions after measuring each SER0046. Test the accent cap, hand tenon and finger strength on a sample. Check that the cap can be removed to reach the horn screws.
- Trial-fit the yaw plate, pitch servo mount, opposing bearing and internal fork before closing the helmet. Measure the actual glass-to-bezel distance and touch sensitivity. The mouth and eyes represent pixels, not extra prints. Add measured retention, microphone ports and crown supports as needed.
- The rear cover exposes the electronics tray and pack. Disconnect the pack before pulling toward −X. The grille, key, cosmetic caps, inner boards and servo saddles require retention or adhesive selection. Transfer the actual fastener pattern and specify inserts, engagement, fillet tolerances and cable loops. The cover split, straps, switch access and the foot contact opening need physical fitting. No dock is validated for this size.
- `check_reach.py` checks geometrical penetration above 0.01 mm³. Touching faces and air gaps are both possible on passing meshes. The mechanism needs hardware between printed links. Verify axial play, positive drive, actual mass, torque, deflection, manufacturing clearance, ventilation and thermal behavior separately. Do not order a full print from these files alone.

### Earlier project archive

The instructions below refer only to the original generator and are retained to reproduce the baseline.

**Full print on hold.** The [mesh audit](../reports/clearance.json) found interference that the original component-box comparison missed. Use the [bench sample kit](bench/) for measurements. The assembly sequence below describes the intended layout.

Open `output/Dizzy_V2.FCStd` to inspect printable solids and provisional component envelopes. The Parts group, individual STEP/STL files, front/rear pictures and assembly GIF correspond to this revision. Rebuild the archived model using FreeCAD Python with `build.py`. The part dimensions and removal labels come from `components.json`.

The [later enclosure preview](../reports/design-preview/) shows the revised shoulder collars, hip shrouds, and hands. Its updated FreeCAD assembly and bench sample STLs are linked on the [design preview Page](https://chatgpt.com/space/page_20179f4d3d408191a9832c3d7dc09176). The build files here regenerate the earlier assembly.

1. Bring up the two electronic branches and controls on the open rig. Measure every board, the display cover glass and connector, the battery and supplied servo horns.
2. Compare the measurements to the component envelopes. Check the display seat, neck pin gauge, chosen captive nuts and trial screw bosses before ordering a full shell print.
3. Install the battery drawer, board retainers and controls in the torso. Place the pack low and leave the rear removal path and harness slack available.
4. Install the supported neck yaw and pitch joints. Fit the display cassette and voice speaker before closing the helmet. Check the camera add-on cover and crown controls while the rear half is still open.
5. Mount the shoulders and individual leg cassettes using the supplied servo horns and separate support pins. Test motion with covers off, then sweep again with the shell and actual connectors installed. Keep the motor cut-off accessible.
6. Add limb covers, soles and the seated dock. Check fastener access, cable retention, foot contact and final balance.

PETG shell defaults are a 0.4 mm nozzle and 0.2 mm layers. Lay thin shell edge faces down where stable, use supports under load-bearing overhangs, and print the gauge before press fits. Use M3 machine screws and captive nuts for access panels, M2 hardware where the board hole size permits, and the selected servo screws and factory horns. Verify each fastener length against the actual part and cable path. Foot pads may be printed in TPU or cut from rubber.

The CAD envelope uses provisional module dimensions. The Webots CAD world displays the actual exported shell shapes over the joint rig's simplified contact bodies. Final cover seams, support-pin fit, real cable sweep, dynamic balance and a priced print quote require a physical build.
