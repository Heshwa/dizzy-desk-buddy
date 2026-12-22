"""Build a single-file, offline harness reference from the M2 tables and diagrams."""
import base64
import csv
import json
from pathlib import Path
import subprocess as sp
from voice import V, work

out=V/'deliverables/assembly'
def rows(name):
    with (V/'hardware'/name).open() as f:
        return list(csv.DictReader(f))
routes=rows('M2-wiring.csv')
neck=rows('M2-neck.csv')
pages=[2]*7+[5]*4+[2]+[5]*3+[6]*8+[7]*7+[9]*3+[8]*7+[5]+[2]*3
assert len(routes)==len(pages)==44
for i,(r,p) in enumerate(zip(routes,pages),1):
    r.update(page=p,id=i,neck=[k for k in neck if k['signal']==r['signal']])
images={}
for p in [*range(2,17),23,24]:
    sp.run(['pdftoppm','-png','-f',str(p),'-l',str(p),'-scale-to','1700','-singlefile',
            out/'Wiring-Assembly.pdf',work/'sheet'],check=True)
    images[p]='data:image/png;base64,'+base64.b64encode((work/'sheet.png').read_bytes()).decode()
template=(Path(__file__).parent/'explorer.html').read_text()
(out/'Trace-a-wire.html').write_text(template.replace('ROUTE_DATA',json.dumps(routes).replace('</','<\\/'))
                                    .replace('PAGE_IMAGES',json.dumps(images)))
