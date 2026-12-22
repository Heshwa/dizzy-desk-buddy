# M2 wiring and assembly resources

[System map](../../deliverables/assembly/Wiring-map.png) · [Printable guide](../../deliverables/assembly/Wiring-Assembly.pdf) · [Trace a wire](../../deliverables/assembly/Trace-a-wire.html) · [Narrated film](../../deliverables/assembly/Wiring-Assembly.mp4)

Download the HTML and open it locally. Search for a motor, joint, cable name or pin, for example `left ankle`, `CH6`, `GPIO17` or `CAP-L`. Pick the drawing from the menu to zoom in on a section. The 13 neck conductors use 12 distinct signal names because the two ground leads return separately to the star point. The records include grouped nets and design requirements. The count of 44 does not specify the total number of individual wires.

## How to follow the guide

| PDF | Video | What to review |
|---|---|---|
| 24, 1-2 | 00:00 | System overview, separate positive supplies, common return and motor cutoff |
| 3-4 | 00:48 | H2 conflict and provisional signal schedule |
| 5-8 | 01:35 | Sensor bus, servo labels, switch contacts, serial and audio paths |
| 9 | 03:16 | Battery sensing proposal for the workshop engineer |
| 10-12 | 03:39 | Frame, legs, sole contacts and electronics |
| 13-15 | 04:45 | Arms, neck, head and rear service opening |
| 16-23 | 05:55 | Inspection record, route log and matching tags |

Print landscape with fit-to-page enabled. Use the [neck schedule](../../hardware/M2-neck.csv), [wiring notes](../../hardware/M2-wiring.csv) and [mechanical guide](../../cad/m2/README.md) alongside the drawings. The narration is synthesized locally with Piper. The video includes selectable English captions and chapter markers.

**No battery, USB or live commissioning.** The proposed H2 order on [Waveshare sheet 1](https://files.waveshare.com/wiki/ESP32-S3-Touch-AMOLED-1.75/ESP32-S3-Touch-AMOLED-1.75.pdf) differs from the [manufacturer header table](https://github.com/waveshareteam/ESP32-S3-Touch-AMOLED-1.75/blob/main/HARDWARE_REFERENCE.md) at pins 4-8. Keep connector fabrication on hold until the [release checks](../../hardware/M2-RELEASE.md) are complete. The [builder brief](../../hardware/M2-BUILDER.md) covers electrical protection, load measurements and the supported test fixture. This is an unpowered review sequence. The diagrams omit final wire gauges, crimps, rated protection values, fastening details and the custom interlock implementation.

## Rebuild on the configured Mac

Use the repository root. The generator requires the M2 meshes, Python 3.13 with NumPy, trimesh, NetworkX, Pillow, ReportLab, piper-tts and the local Lessac voice installed by the project setup. Use Apple Metal, clang++, Arial, Poppler, FFmpeg with libx264 and the existing Chrome and Playwright Core test setup. Keep dependencies and voice weights outside Git.

```sh
mkdir -p v2/.work/walkthrough
export PYTHONPATH="v2/.work/mesh-tools:v2/.work/walkthrough/lib:${PYTHONPATH:-}"
.venv/bin/python v2/tools/assembly/explode.py
.venv/bin/python v2/tools/assembly/voice.py
.venv/bin/python v2/tools/assembly/guide.py
.venv/bin/python v2/tools/assembly/film.py
.venv/bin/python v2/tools/assembly/explorer.py
node v2/tools/assembly/test-explorer.cjs
.venv/bin/python v2/tools/assembly/check.py
```

The generator reads CAD and tables for dimensions, routes and labels. Review the manually drawn schematics, spoken names, scene groups, highlight positions and physical mounting instructions before regenerating. Re-render the PDF pages for visual inspection. Verify the recording and refresh the archive using the [handover](../../../HANDOVER.md). Exploded offsets separate groups for visibility. They do not simulate insertion paths, flexible cables or mounting strength.
