# Dizzy project memory

Updated 22 December 2026 · [Status and next actions](STATUS.md) · [Runbook](HANDOVER.md) · [Evidence](v2/reports/TEST-REPORT.md)

## What we are building

Dizzy is a small, expressive desk companion. V2 M2 is the current full-motion prototype. The goal is a workshop-built unit that can stand, walk about 30 cm on a suitable floor, stop, dance, wave beside its face and respond to touch and voice. Preserve V1 as the runnable seated version.

The owner needs an outside workshop in Hyderabad for assembly and powered tests. Prefer components available in India and include GST, delivery, fixtures and labour in comparisons. The original ₹10,000 goal is already below the priced allowance. Keep one-unit quotations separate from purchase approval.

## Decisions to preserve

| Decision | Reason and consequence |
|---|---|
| Reconstruct the November appearance in FreeCAD | The original source assembly could not be retrieved. Use the [November reference](v2/reports/design-preview/standing.png) for appearance and the [M2 generator](v2/cad/m2/build.py) for dimensions. Earlier CAD is useful history. |
| Use the round Waveshare 31261, without GPS | The M2 holder, 466 × 466 renderer and bus assignments assume this board. The rear photo and schematic agree. A conflicting pin table makes the actual board revision and unpowered continuity evidence essential. [Pin orientation](v2/hardware/M2-RELEASE.md) |
| Keep faces to eyes and mouth on black | Use the full visible width, without concentric backgrounds or status dots. Edit [shared drawing code](v2/shared/face.cpp), then regenerate and check [all 30 expressions](v2/reports/M2/Faces.png). Clock and menu are separate UI states. |
| Keep the contour continuous while preserving service access | The display sits in a white contoured collar. The upper shoe and sole share their toe profile. Remove the rear cover with its switch heads before pack extraction. Preserve ankle travel, cable slack, panel clearance and the two separate tread pads. |
| Keep the shared gait and measured run together | A 21-cycle sequence meets the nominal target in the model. The ten-cycle stretch goal remains unmet. The 5% lighter assembly needs its own preset. There is no automatic mass or position feedback. Keep the [failed comparison](v2/reports/M2/fixed-profile.json) when reporting the configured passes. |
| Keep the two motor rails and logic supply separate | Motor load and a power-down fault in the original battery sensing path motivated the [44-net design](v2/hardware/M2-wiring.csv). The proposed isolation board, matched charger, protected pack and cut-off still need engineering and bench evidence. Never use the single-cell port for the 2S pack. |
| Leave motor outputs and floor arming disabled by default | The electrical fixture, mechanical contact model and interactive replay exercise different parts of the design. Only measured hardware can establish safe motor travel, thermal behaviour, emergency cut and real balance. |

## How the project reached M2

- **November** · The compact V1 and the visual V2 reference established the appearance. V1 uses different electronics and a different face.
- **17–18 December** · The Reach fit study and the [appearance reconstruction](v2/reports/original/) separated styling from component space and collision testing.
- **20 December** · [M1](v2/cad/mechanical/) and the early M2 studies exposed foot-contact, panel, packing and stopping issues. Keep these baselines for comparison.
- **22 December** · M2 gained a flush face surround, revised shoes and controls, measured motion replay, a new landing adjustment, a supervised sensing path and live Wokwi controls. Consult the current report before quoting a result from an archived section.

- **22 December, assembly handoff** · The workshop packet now includes printable routes, an offline wire finder and six narrated CAD views. Update all three from [the assembly sources](v2/tools/assembly/README.md) after a board, harness or mechanical change. Preserve the H2 hold until there is physical evidence.

## Rules for the next change

1. Start with [STATUS.md](STATUS.md) and the current section of the [test report](v2/reports/TEST-REPORT.md). Keep source, evidence and dated decisions together.
2. For a changed component, capture its exact revision, measurements, mass, connector orientation and replacement price. Revisit its clearances, service path, load budget and dependent tests.
3. Edit generators before regenerating CAD, worlds, HTML, images or films. The [M2 runbook](v2/cad/m2/README.md) lists dependencies and order. The inspection world preserves a saved camera angle. The canonical contact study is `dizzy_m2.wbt`.
4. Record setup, failures and limitations even when a later run succeeds. Update this file when a decision changes. Update the tracker when evidence or ownership changes.
5. Keep credentials, API tokens, voice models, toolchains, build products and runtime state local. Use blank configuration templates. Review any report or image before publishing.
