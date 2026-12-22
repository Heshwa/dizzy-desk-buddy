"""Read the real idle primitives from the firmware library. Panel dimensions in mm."""
from pathlib import Path
import sys, json
import numpy as np
import trimesh

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
from v2.app.native import frame

scale=43.76/466
def contour(shape):
    kind,x,y,a,b,r,color=shape
    if kind==0:
        centres=np.array([[u,v] for u in (x+r,x+a-r) for v in (y+r,y+b-r)])
    elif kind==2:
        centres=np.array([[x,y],[a,b]])
        r/=2
    else:raise ValueError(shape)
    angles=(np.arange(96)+.5)*(np.pi/48)
    normals=np.stack((np.cos(angles),np.sin(angles)),axis=1)
    q=centres[(normals@centres.T).argmax(axis=1)]+normals*r
    assert np.max(np.linalg.norm(q-233,axis=1))<232
    return (233-q)*scale

def marks():
    for s in frame(24,0):
        yz=contour(s)+np.array([0.,274.])
        vertices=np.vstack([np.column_stack((np.full(len(yz),x),yz)) for x in [49.05,49.15]])
        n=len(yz)
        faces=[]
        for i in range(n):
            j=(i+1)%n
            faces.extend([(i,j,n+j),(i,n+j,n+i)])
            if 0<i<n-1:
                faces.extend([(0,j,i),(n,n+i,n+j)])
        glyph=trimesh.Trimesh(vertices=vertices,faces=faces,process=False)
        assert glyph.is_volume
        yield glyph

if __name__=='__main__':
    for t in [0,5159,5160,5299,5300]:
        shapes=frame(24,t)
        assert len(shapes)==6 and shapes[0][4]==(16 if t%5300>=5160 else 164)
        for s in shapes:
            q=contour(s)
            assert abs(q[:,1]).max()<12
    geometry=list(marks())
    assert len(geometry)==6
    for part in geometry:
        lo,hi=part.bounds
        assert 49<=lo[0]<hi[0]<49.18 and 254<lo[2]<hi[2]<294
        assert np.max(np.linalg.norm(part.vertices[:,1:]-[0,274],axis=1))<21.88
    print(json.dumps(dict(active_mm=43.76,display_px=466,opening_mm=46.6,mask_mm=59.6,
        eye_size_mm=np.round(np.array([158,164])*scale,3).tolist(),
        eye_centre_z_mm=274+21*scale,span_mm=386*scale,
        maximum_radius_mm=max(np.max(np.linalg.norm(contour(s),axis=1)) for s in frame(24,0)),
        blink_boundaries='pass',scope='idle marks only, excluding clock, text, controls and other expressions'),indent=2))
