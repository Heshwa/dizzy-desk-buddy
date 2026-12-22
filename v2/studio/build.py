"""Build the local 3D player from the delivered CAD, Webots log and compiled face library."""
import base64, json, gzip, os, sys
from pathlib import Path
import numpy as np
import trimesh
here=Path(__file__).resolve().parent
v=here.parent
sys.path.insert(0,str(v.parent))
from v2.app.native import CATALOG, frame
cad=v/'cad/m2'
source=cad/'output'
bundle=json.loads((source/'assembly.json').read_text())
def encode(array,dtype):
    return base64.b64encode(np.ascontiguousarray(array,dtype=dtype).tobytes()).decode('ascii')
def mesh(obj):
    obj=trimesh.graph.smooth_shade(obj,angle=.55)
    normals=np.zeros_like(obj.vertices)
    for i in range(3):
        np.add.at(normals,obj.faces[:,i],obj.face_normals*obj.face_angles[:,i,None])
    normals/=np.maximum(1e-8,np.linalg.norm(normals,axis=1))[:,None]
    assert np.max(abs(obj.vertices))<409
    return dict(p=encode(np.round(obj.vertices*80),'<i2'),n=encode(np.round(normals*127),'i1'),i=encode(obj.faces,'<u4'))
parts=[]
for item in bundle['parts']:
    geo=trimesh.load_mesh(source/'STL'/(item['name']+'.stl'))
    parts.append(dict(name=item['name'],link=item['link'],color=item['color'],**mesh(geo)))
sys.path.insert(0,str(cad))
from interfaces import meshes
for name,link,geo,col in meshes():
    parts.append(dict(name=name,link=link,color=col,**mesh(geo)))
pad=json.loads((cad/'tread.json').read_text())
for side,s in [('left',1),('right',-1)]:
    for label,size,loc in [('tread',pad['size'],(pad['x'],s*66,-3.5)),('boss',[7,12,.5],(9,s*66,.25))]:
        obj=trimesh.creation.box(size)
        obj.apply_translation(loc)
        parts.append(dict(name=side+'_'+label,link=side+'_ankle',color=[.06,.08,.09],**mesh(obj)))
raw=json.load(gzip.open(cad/'motion.json.gz'))
assert not raw['fell'] and len(raw['samples'])==6800
log=np.array([r[2:] for r in raw['samples']],dtype='<f4')
assert log.shape==(6800,20)
faces=[]
for face in CATALOG:
    frames=[frame(face['id'],t) for t in range(0,5300 if face['id']==24 else 2400,40)]
    assert all(0<len(row)<64 for row in frames)
    faces.append(dict(**face,frames=frames))
assert len({json.dumps(x['frames']) for x in faces})==30
data=dict(parts=parts,pivots=bundle['pivots'],faces=faces,log=encode(log,'<f4'))
three=Path(os.getenv('DIZZY_THREE',v/'.work/m4/npm/node_modules/three'))
assert json.loads((three/'package.json').read_text())['version']=='0.160.1'
lib='/*'+(three/'LICENSE').read_text()+'*/\n'+(three/'build/three.min.js').read_text()
s=(here/'player.html').read_text().replace('/* THREE */',lib).replace('/* BUNDLE */',json.dumps(data,separators=(',',':')))
out=v/'reports/M2/Dizzy-Studio.html'
out.write_text(s)
print(len(parts),'meshes,',len(faces),'expressions,',len(raw['samples']),'samples,',out.stat().st_size,'bytes')
