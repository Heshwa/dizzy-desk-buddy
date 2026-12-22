"""Independent M2 mesh, service path, and multi-axis motion screen."""
import json,sys,itertools,math
import numpy as np
import trimesh
import manifold3d as m
from pathlib import Path

here=Path(__file__).resolve().parent
out=here/'output'
sys.path.insert(0,str(here.parent))
from check_clearance import solid
data=json.loads((out/'assembly.json').read_text())
centers=data['pivots']
groups={key:{} for key in centers}
items={}
invalid=[]
for part in data['parts']:
    key=part['name']
    mesh=trimesh.load_mesh(out/'STL'/(key+'.stl'))
    try:
        shape=solid(mesh)
    except ValueError:
        invalid.append(key)
        continue
    if not mesh.is_volume or max(mesh.extents)>180 or len(shape.decompose())!=1:
        invalid.append(key)
    items[key]=groups[part['link']][key]=shape
for u in data['hardware']:
    if u['radius']:
        obj=m.Manifold.cylinder(u['size'][0],u['radius'],quality=96,center=True).rotate((0,90,0))
    else:
        obj=m.Manifold.cube(u['size'],center=True)
    items[u['name']]=groups[u['link']][u['name']]=obj.translate(u['center'])
from interfaces import fronts
for key,link,pos,length,r,c in fronts():
    obj=m.Manifold.cylinder(length,r,quality=64,center=True).rotate((0,90,0))
    items[key]=groups[link][key]=obj.translate(pos)
if (here/'tread.json').exists():
    tread=json.loads((here/'tread.json').read_text())
    for side,s in [('left',1),('right',-1)]:
        obj=m.Manifold.cube(tread['size'],center=True).translate((tread['x'],s*66,-tread['size'][2]/2))
        obj=obj+m.Manifold.cube((7,12,.5),center=True).translate((9,s*66,.25))
        items[side+'_pad']=groups[side+'_ankle'][side+'_pad']=obj
report=dict(purchased_ends=sum(1 for _ in fronts()),invalid=invalid,prints=len(data['parts']),envelopes=len(data['hardware']),tests={},threshold_mm3=.01)
fail={}


def sample(name,coord,a,b):
    report['tests'][name]=report['tests'].get(name,0)+1
    for ka,x in a.items():
        ba=x.bounding_box()
        for kb,y in b.items():
            if a is b and ka>=kb:continue
            bb=y.bounding_box()
            if any(ba[i]>=bb[i+3] or bb[i]>=ba[i+3] for i in range(3)):continue
            z=x^y
            v=z.volume()
            label=' | '.join([name,ka,kb])
            if v>.01 and (label not in fail or v>fail[label]['mm3']):
                fail[label]=dict(mm3=round(v,3),at=coord,bounds=np.round(z.bounding_box(),2).tolist())


def rot(group,link,angle):
    p=np.array(centers[link])
    return {k:v.translate(-p).rotate(angle).translate(p) for k,v in group.items()}


def swing(name,deg):
    return rot(groups[name],name,(0,-deg,0))


def tube(points,r):
    # Hull the two end spheres of each segment, with a shared centre at the bend.
    nodes=[m.Manifold.sphere(r,quality=20).translate(p) for p in points]
    return m.Manifold.batch_boolean([m.Manifold.batch_hull([x,y]) for x,y in zip(nodes,nodes[1:])],m.OpType.Add)


def motion():
    body=groups['body']
    both=lambda d:swing('left_arm',d)|swing('right_arm',d)
    for yaw,pitch in itertools.product(range(-45,46,15),(-20,-10,0,10,20,25)):
        h=swing('pitch',pitch)
        sample('fork',[yaw,pitch],h,groups['yaw'])
        neck=rot(h|groups['yaw'],'yaw',(0,0,yaw))
        sample('neck',[yaw,pitch],neck,body)
        # Short local passage only, flexible bundle has no plugs in the moving zone.
        q=math.radians(yaw)
        cable=tube([(-20.4,0,198),(-20.5,0,208),(-21.8,0,214),(-21.8,0,225),(-14*math.cos(q),-14*math.sin(q),236),
                    (-14*math.cos(q),-14*math.sin(q),249)],2.5)
        sample('neck_wire',[yaw,pitch],{'bundle':cable},neck|body)
        for a in (115,144,154,164):
            sample('wave',[yaw,pitch,a],both(a),neck)
    legs=groups['left_hip']|groups['right_hip']|groups['left_ankle']|groups['right_ankle']
    for a in range(0,165,2):
        sample('arms',a,both(a),body|legs)
    for h,a in itertools.product(range(-14,15,7),range(-18,19,6)):
        for s in ('left','right'):
            hip,ankle=s+'_hip',s+'_ankle'
            shoe=rot(groups[ankle],ankle,(a,0,0))
            sample(s+'_ankle',[h,a],shoe,groups[hip])
            leg=rot(shoe|groups[hip],hip,(0,-h,0))
            sample(s+'_hip',[h,a],leg,body|both(0))
            if s=='left':
                for b in (-18,0,18):
                    other=rot(groups['right_ankle'],'right_ankle',(b,0,0))
                    sample('feet',[h,a,b],leg,rot(other|groups['right_hip'],'right_hip',(0,h,0)))
    for side in ('left','right'):
        for d in range(0,55,2):
            for joint,vec,recipient in [('hip',(0,0,-d),'Spine'),('ankle',(d,0,0),side+'_calf')]:
                key=side+'_'+joint+'_MG90S'
                sample('motor_insertion',d,{key:items[key].translate(vec)},{recipient:items[recipient]})
    # First lift off the rear service cover with all attached switch hardware.
    cover={'Service_cover','Arm_switch','Master','Stop','Fuse'}
    cover.update(key for key,link,*_ in fronts() if link=='body')
    fixed={k:v for k,v in items.items() if k not in cover}
    for d in range(0,61,3):
        sample('remove_cover',d,{k:items[k].translate((-d,0,0)) for k in cover},fixed)
    for d in range(0,121,3):
        sample('pack',d,{'Pack':items['Pack'].translate((-d,0,0))},
               {k:v for k,v in fixed.items() if k!='Pack'})


def playback():
    import gzip
    data=json.load(gzip.open(here/'motion.json.gz'))
    for row in data['samples'][::10]:
        time=row[0]
        yaw,pitch,la,ra,lh,rh,lf,rf=row[-8:]
        neck=rot(swing('pitch',pitch)|groups['yaw'],'yaw',(0,0,yaw))
        arms=swing('left_arm',la)|swing('right_arm',ra)
        sample('actual_head',time,neck,arms|groups['body'])
        legs=[]
        for side,h,a in [('left',lh,lf),('right',rh,rf)]:
            ankle=side+'_ankle'
            hip=side+'_hip'
            foot=rot(groups[ankle],ankle,(a,0,0))
            sample('actual_foot',time,foot,groups[hip])
            leg=rot(foot|groups[hip],hip,(0,-h,0))
            sample('actual_leg',time,leg,arms|groups['body'])
            legs.append(leg)
        sample('actual_feet',time,*legs)


if __name__=='__main__':
    sample('static',0,items,items)
    if '--static' not in sys.argv: motion()
    if '--playback' in sys.argv: playback()
    report['failures']=fail
    print(json.dumps(report,indent=2))
    raise SystemExit(bool(fail or invalid))
