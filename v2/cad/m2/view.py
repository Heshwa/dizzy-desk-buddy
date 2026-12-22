"""Feed STL geometry and measured M2 poses to the studio Metal renderer."""
from pathlib import Path
import numpy as np
import trimesh,json,gzip,sys
root=Path(__file__).resolve().parent
out=root.parents[1]/'.work/m2-view'
out.mkdir(exist_ok=True,parents=True)
data=json.loads((root/'output/assembly.json').read_text())
names=list(data['pivots'])
pivots={k:np.array(v)/.7 for k,v in data['pivots'].items()}
channels=['yaw','pitch','left_arm','right_arm','left_hip','right_hip','left_ankle','right_ankle']


def geometry(service=False):
    vertices,faces=[],[]
    offset=0
    def append(obj,link,color,lit=0):
        nonlocal offset
        obj=trimesh.graph.smooth_shade(obj,angle=.55)
        v=obj.vertices/.7
        normals=np.zeros_like(v)
        for i in range(3):
            np.add.at(normals,obj.faces[:,i],obj.face_normals*obj.face_angles[:,i,None])
        normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-8)
        vertices.append(np.c_[v,np.full(len(v),names.index(link)),normals,np.zeros(len(v)),np.tile([*color,lit],(len(v),1))])
        faces.append(obj.faces+offset)
        offset+=len(v)
    for part in data['parts']:
        if service and part['name'] in ['Service_cover','Driver_carrier']:continue
        append(trimesh.load_mesh(root/'output/STL'/(part['name']+'.stl')),part['link'],part['color'])
    from interfaces import meshes
    for name,link,geo,col in meshes():
        if not service or link!='body':append(geo,link,col)
    if (root/'tread.json').exists():
        tread=json.loads((root/'tread.json').read_text())
        for side,s in [('left',1),('right',-1)]:
            obj=trimesh.creation.box(tread['size'])
            obj.apply_translation((tread['x'],s*66,-tread['size'][2]/2))
            append(obj,side+'_ankle',(.06,.08,.09))
            boss=trimesh.creation.box([7,12,.5])
            boss.apply_translation((9,s*66,.25))
            append(boss,side+'_ankle',(.06,.08,.09))
    if service:
        for part in data['hardware']:
            if part['name'] in ['Master','Stop','Fuse','Arm_switch','PCA9685'] or part['link']!='body':continue
            obj=trimesh.creation.box(extents=part['size'])
            obj.apply_translation(part['center'])
            append(obj,'body',(.94,.52,.16) if part['name']=='Pack' else (.09,.45,.38))
    def disc(x,y,z,w,h,col,lit):
        obj=trimesh.creation.cylinder(1,.32,sections=96)
        obj.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0]))
        obj.apply_scale((1,w,h))
        obj.apply_translation((x,y,z))
        append(obj,'pitch',col,lit)
    from expression import marks
    disc(48.87,0,274,24.48,24.48,(.001,.001,.001),0)
    for glyph in marks():append(glyph,'pitch',(.64,.97,.91),1)
    np.vstack(vertices).astype('f').tofile(out/'vertices')
    np.vstack(faces).astype('I').tofile(out/'indices')


def poses(angles):
    mats={'body':np.eye(4)}
    for name,angle in zip(channels,angles):
        axis=[0,0,1] if name=='yaw' else [1,0,0] if 'ankle' in name else [0,-1,0]
        parent='yaw' if name=='pitch' else name.replace('ankle','hip') if 'ankle' in name else 'body'
        mats[name]=mats[parent]@trimesh.transformations.rotation_matrix(np.radians(angle),axis,pivots[name])
    return np.array([mats[k] for k in names])


def frame(mats,cam):
    return np.r_[mats.transpose(0,2,1).ravel(),cam].astype('f')


if __name__=='__main__':
    service='--open' in sys.argv
    geometry(service)
    still=poses([0]*8)
    wave=poses([5,4,0,163,0,0,0,0])
    photos=[frame(still,[0,0,235,-28,11,547,0,0]),frame(wave,[0,0,235,29,8,547,0,0])]
    if '--detail' in sys.argv:
        photos=[frame(still,[0,0,388,21,16,258,0,0]),frame(still,[0,0,390,0,0,247,0,0])]
    if service:photos=[frame(still,[0,0,204,174,8,344,0,0])]
    np.stack(photos).tofile(out/'portraits')
