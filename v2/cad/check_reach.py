"""FreeCAD Reach output audit. Returns nonzero for any detected penetration."""
import itertools
import json
from pathlib import Path
from functools import partial
import manifold3d as m
import numpy as np
import trimesh
from check_clearance import solid, intersections

folder = Path(__file__).parent / 'reach'
out = folder / 'output'
data = json.loads((folder/'components.json').read_text())
parts = json.loads((out/'parts.json').read_text())
origins = data['origins']
links = {link:{} for link in origins}
check = partial(intersections,threshold=.01)
meshes, devices, invalid = {}, {}, []
for part in parts:
    name = part['part']
    mesh = trimesh.load_mesh(out/'stl'/(name+'.stl'))
    item = solid(mesh)
    if not mesh.is_volume or max(mesh.extents)>180 or len(item.decompose())!=1:
        invalid.append(name)
    links[part['link']][name] = meshes[name] = item
for device in data['components']:
    name = device['id']
    links[device['link']][name] = devices[name] = m.Manifold.cube(
        device['size'],center=True).translate(device['center'])
report = dict(parts=len(parts), boxes=len(devices), threshold_mm3=.01,
              invalid=invalid, devices=check(devices,devices),
              mounts=check(devices,meshes), prints=check(meshes,meshes))
samples = {}


def rotate(group, link, angles):
    pivot = np.array(origins[link])
    return {key:mesh.translate(-pivot).rotate(angles).translate(pivot)
            for key,mesh in group.items()}


def test(name, position, moving, fixed):
    pairs = check(moving,fixed)
    record = samples.setdefault(name,dict(count=0,failures=[]))
    record['count'] += 1
    if pairs:
        record['failures'].append(dict(position=position,pairs=pairs))


body = links['body']
sides = ['left','right']
def arms(angle):
    return {k:v for side in sides for k,v in rotate(links[side+'_arm'],side+'_arm',(0,-angle,0)).items()}


for yaw,pitch in itertools.product(range(-45,46,15),(-20,-10,0,10,20,25)):
    head = rotate(links['pitch'],'pitch',(0,-pitch,0))
    test('fork', [yaw,pitch],head,links['yaw'])
    assembly = rotate(head|links['yaw'],'yaw',(0,0,yaw))
    test('neck',[yaw,pitch],assembly,body)
    for angle in (120,144,154,164):
        test('raised',[yaw,pitch,angle],assembly,arms(angle))
for angle in range(0,165,2):
    test('arms',angle,arms(angle),{k:v for key,items in links.items() if not key.endswith('_arm') for k,v in items.items()})
for side in sides:
    hip,foot = side+'_hip',side+'_ankle'
    for h,a in itertools.product((-14,-7,0,7,14),(-18,-9,0,9,18)):
        shoe = rotate(links[foot],foot,(a,0,0))
        test(foot,[h,a],shoe,links[hip])
        leg = rotate(shoe|links[hip],hip,(0,-h,0))
        test(hip,[h,a],leg,body|arms(0))
        other = 'right' if side=='left' else 'left'
        for other_a in (-18,0,18):
            other_leg = rotate(links[other+'_ankle'],other+'_ankle',(other_a,0,0))|links[other+'_hip']
            test('legs',[side,h,a,other_a],leg,rotate(other_leg,other+'_hip',(0,h,0)))
for travel in range(0,106,3):
    pack = devices['battery_pack_2s'].translate((-travel,0,0))
    test('pack',travel,{'pack':pack},{k:v for k,v in (meshes|devices).items()
                                     if k not in ('Battery_door','battery_pack_2s')})
report['samples'] = samples
print(json.dumps(report,indent=2))
raise SystemExit(any(report[key] for key in ('invalid','devices','mounts','prints')) or
                 any(test['failures'] for test in samples.values()))
