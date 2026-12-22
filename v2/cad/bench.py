"""Open bench tools in mm. Print each flat with the large face on the bed."""
import json
from pathlib import Path

import FreeCAD as App
import MeshPart
import Part

V = App.Vector
output = Path(__file__).parent / 'bench'
output.mkdir(exist_ok=True)
doc = App.newDocument('Bench')
checks = {}


def box(width, depth, height, x=0, y=0, z=0):
    return Part.makeBox(width, depth, height, V(x-width/2, y-depth/2, z))


def bore(radius, x=0, y=0):
    return Part.makeCylinder(radius, 7, V(x, y, -1))


def export(name, shape, origin, envelopes):
    shape = shape.removeSplitter()
    assert shape.isValid() and len(shape.Solids) == 1 and shape.Volume > 0, name
    for envelope in envelopes:
        assert shape.common(envelope).Volume < 0.001, name
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=.05, AngularDeflection=.15, Relative=False)
    assert mesh.isSolid() and mesh.BoundBox.ZMin >= -.001, name
    mesh.write(str(output / (name+'.stl')))
    obj = doc.addObject('Part::Feature', name)
    obj.Shape = shape
    obj.Placement = App.Placement(V(*origin), App.Rotation())
    checks[name] = dict(dimensions_mm=[round(v, 2) for v in
                         (mesh.BoundBox.XLength, mesh.BoundBox.YLength, mesh.BoundBox.ZLength)],
                         solid_mm3=round(shape.Volume), envelopes_checked=len(envelopes))


# An open cable notch lets a connector pass before the servo drops through.
# Drill the ear holes to match the sample, leaving the area around the slot intact.
plate = box(64, 40, 4).cut(box(24.4, 13.6, 6, z=-1))
plate = plate.cut(box(7, 16, 6, -6, -14, -1))
for x in (-26, 26):
    for y in (-13, 13):
        plate = plate.cut(bore(1.7, x, y))
export('Servo_bridge', plate, (0, 0, 0),
       [box(w, d, 30, z=-20) for w, d in [(23,13), (22.8,12), (22,11.5)]])

# Clear apertures only. These gauges do not capture glass, lens edges or tabs.
gauge = box(104, 62, 3)
for x, diameter in [(-20,49.8), (31,29.0)]:
    gauge = gauge.cut(bore(diameter/2, x))
export('Face_and_speaker_gauge', gauge, (0, 57, 0), [bore(24.5,-20), bore(14,31)])

# Open carriers avoid the legacy enclosed electronics and battery pockets.
# Strap slots accept up to 5 mm wide ties. Use an insulating pad under electronics.
def carrier(name, width, depth, origin):
    base = box(width+20, depth+10, 3)
    for side in (-1,1):
        for y in (-depth/4, depth/4):
            base = base.cut(box(3, 6, 5, side*(width/2+4), y, -1))
        for x in (-width/2-5, width/2+5):
            base = base.cut(bore(1.7, x, side*depth/2))
    export(name, base, origin, [box(width, depth, 25, z=3)])


carrier('Electronics_plate', 100, 80, (120, 40, 0))
carrier('Pack_mockup_plate', 80, 46, (0, 125, 0))
doc.recompute()
for i, part in enumerate(doc.Objects):
    for other in doc.Objects[i+1:]:
        assert part.Shape.common(other.Shape).Volume < .001
doc.saveAs(str(output/'Bench.FCStd'))
(output/'checks.json').write_text(json.dumps(checks, indent=2)+'\n')
print(checks)
