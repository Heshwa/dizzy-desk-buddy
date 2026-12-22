"""Reopen saved solids in an independent FreeCAD process."""
from pathlib import Path
import FreeCAD as app, Part, json
here=Path(__file__).resolve().parent
folder=here/'output'
data=json.loads((folder/'assembly.json').read_text())
printed=len(data['parts'])
expected=printed+len(data['hardware'])
doc=app.openDocument(str(folder/'Dizzy_M1.FCStd'))
objects=[obj for obj in doc.Objects if obj.TypeId=='Part::Feature']
assert len(objects)==expected
assert all(obj.Shape.isValid() and len(obj.Shape.Solids)==1 for obj in objects)
results={'FreeCAD':app.Version()[:3],'FCStd':len(objects)}
for key,n in [('Dizzy_M1',printed),('M1_with_envelopes',expected)]:
    shape=Part.read(str(folder/(key+'.step')))
    solids=shape.Solids
    errors=[i for i,s in enumerate(solids) if not s.isValid()]
    results[key]={'count':len(solids),'invalid':errors,'expected':n}
print(results)
(here.parents[1]/'reports/M1-reopen.json').write_text(json.dumps(results,indent=2)+'\n')
assert all(not row['invalid'] and row['count']==row['expected'] for row in list(results.values())[2:])
