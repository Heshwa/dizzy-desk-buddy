"""Separate nominal tread solids in assembly coordinates for integrator review."""
from pathlib import Path
import FreeCAD,Part,json
root=Path(__file__).resolve().parent
cfg=json.loads((root/'tread.json').read_text())
a,b,c=cfg['size']
pair=Part.makeCompound([Part.makeBox(a,b,c,FreeCAD.Vector(cfg['x']-a/2,s*66-b/2,-c)).fuse(Part.makeBox(7,12,.5,FreeCAD.Vector(5.5,s*66-6,0))) for s in (-1,1)])
name=str(root/'output/Tread_pair.step')
pair.exportStep(name)
check=Part.read(name)
assert len(check.Solids)==2 and check.isValid() and abs(check.Volume-2*(a*b*c+7*12*.5))<.001
print('Two pads, nominal volume',check.Volume,'mm3')
