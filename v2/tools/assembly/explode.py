"""Render educational exploded CAD views with Dizzy's own Metal renderer."""
import json
import subprocess as sp
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image

V = Path(__file__).resolve().parents[2]
work = V / '.work/walkthrough'
cad = V / 'cad/m2/output'
art = V / 'cad/original'
data = json.loads((cad / 'assembly.json').read_text())
work.mkdir(parents=True, exist_ok=True)
# Each row translates a group of solids in millimetres. These are illustrative
# separations, deliberately not mating paths or tool-clearance simulations.
scenes = {
    'hips': (44, 19, [
        ((0, 0, 0), 'Spine'), ((0, 0, -35), 'left_hip_MG90S right_hip_MG90S'),
        ((0, 0, -58), 'left_hip_clamp right_hip_clamp'), ((0, 0, -86), 'Belly_pan'),
        ((0, 33, 0), 'left_hip_cowl left_waist'), ((0, -33, 0), 'right_hip_cowl right_waist')]),
    'feet': (56, 15, [
        ((0, 0, 0), 'left_calf'), ((50, 0, 0), 'left_ankle_MG90S'),
        ((75, 0, 0), 'left_ankle_door'), ((0, 0, -41), 'left_shoe'),
        ((0, 0, -58), 'left_sole_switch'), ((0, 0, -71), 'left_sole'),
        ((0, 0, -87), 'tread boss')]),
    'rack': (48, 27, [
        ((0, 0, 0), 'Power_shelf Upper_regulator Leg_regulator Logic_regulator MAX98357A'),
        ((0, 0, -29), 'Battery_bed Pack_liner'),
        ((41, 0, 0), 'Logic_rack MCP23017 WROOM ADS1115 BMI270 RTC'),
        ((-47, 0, 0), 'Driver_carrier PCA9685'), ((88, 0, 0), 'Breastplate'),
        ((115, 0, 0), 'Talk Talk_ring Talk_key Music_speaker Grille Music_seat')]),
    'arms': (22, 15, [
        ((0, 0, 0), 'Spine'), ((0, 25, 0), 'left_SER0046'),
        ((0, 56, 0), 'left_sleeve'), ((0, 82, 0), 'left_disc'),
        ((0, 56, -33), 'left_hand'), ((0, 0, 36), 'yaw_SG90'),
        ((0, 0, 64), 'Pitch_fork Neck_shield')]),
    'head': (59, 16, [
        ((0, 0, 0), 'pitch_SG90 Pitch_saddle Trunnion Voice_speaker'),
        ((-56, 0, 0), 'Helmet_rear'), ((0, 0, 32), 'left_crown right_crown left_touch right_touch'),
        ((48, 0, 0), 'Helmet_front'), ((90, 0, 0), 'Display_retainer H2_plug'),
        ((113, 0, 0), 'AMOLED_31261'), ((137, 0, 0), 'Display_bezel'),
        ((153, 0, 0), 'Lens_trim Visor_mask')]),
    'back': (133, 23, [
        ((0, 0, 0), 'Spine Breastplate Power_shelf Battery_bed Pack_liner'),
        ((-69, 0, 0), 'Pack'), ((-100, 0, 33), 'Driver_carrier PCA9685'),
        ((-139, 0, 0), 'Fuse Arm_switch Stop Master'), ((-174, 0, 0), 'Service_cover')])
}
parts = {p['name']:p for p in data['parts']}
hardware = {p['name']:p for p in data['hardware']}


def mesh(name):
    if name in parts:
        return trimesh.load_mesh(cad / 'STL' / (name+'.stl')), parts[name]['color']
    if name in ('tread','boss'):
        pad = json.loads((cad.parent / 'tread.json').read_text())
        size, center = (pad['size'], [pad['x'],66,-3.5]) if name=='tread' else ([7,12,.5],[9,66,.25])
        return trimesh.creation.box(size).apply_translation(center), [.08,.13,.17]
    item = hardware[name]
    shape = trimesh.creation.box(item['size'])
    if name=='AMOLED_31261':
        shape = trimesh.creation.cylinder(24.48,10.4,sections=96)
        shape.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0]))
    gold = any(k in name for k in ['SG90','MG90','SER0046','Pack','switch','Master','Stop','Fuse','H2_plug'])
    return shape.apply_translation(item['center']), [.99,.57,.15] if gold else [.08,.64,.58]


def render(name, az, el, groups):
    vertices, indices, n, samples = [], [], 0, []
    for i,(delta,items) in enumerate(groups):
        for key in items.split():
            obj, col = mesh(key)
            obj = trimesh.graph.smooth_shade(obj,angle=.55)
            pts = obj.vertices
            samples.extend([pts, pts+delta])
            normals = np.zeros_like(pts)
            for j in range(3):
                np.add.at(normals, obj.faces[:,j], obj.face_normals*obj.face_angles[:,j,None])
            normals /= np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-8)
            vertices.append(np.c_[pts, np.full(len(pts),i), normals,
                                  np.zeros(len(pts)), np.tile([*col,0], (len(pts),1))])
            indices.append(obj.faces+n)
            n += len(pts)
    np.vstack(vertices).astype('f').tofile(work/'vertices')
    np.vstack(indices).astype('I').tofile(work/'indices')
    a,h = np.radians([az,el])
    normal = [np.cos(a)*np.cos(h),np.sin(a)*np.cos(h),np.sin(h)]
    side = [-np.sin(a),np.cos(a),0]
    basis = np.array([side, np.cross(normal,side), normal])
    proj = np.vstack(samples)@basis.T
    center = (proj.max(0)+proj.min(0))*.5@basis
    width = np.ptp(proj,axis=0)[:2].max()*1.13
    frames = []
    for t in np.linspace(0,1,121):
        bones = np.tile(np.eye(4),(9,1,1))
        for i,(delta,_) in enumerate(groups):
            u = np.clip((t-i*.045)/.67,0,1)
            bones[i,:3,3] = np.array(delta)*(1-u*u*(3-2*u))
        frames.append(np.r_[bones.transpose(0,2,1).ravel(),center,az,el,width,0,0])
    np.array(frames,dtype='f').tofile(work/'poses')
    dim = 880
    with sp.Popen([work/'studio',work/'assembly.metal',work,'poses',str(dim),str(dim)],stdout=sp.PIPE) as proc:
        with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s',f'{dim}x{dim}','-pix_fmt','bgra',
                       '-r','24','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p',work/(name+'.mp4')],stdin=sp.PIPE) as enc:
            for i in range(len(frames)):
                raw = proc.stdout.read(dim*dim*4)
                if i==0:
                    Image.frombytes('RGBA',(dim,dim),raw,'raw','BGRA').convert('RGB').save(work/(name+'.png'))
                enc.stdin.write(raw)
        assert enc.returncode == 0
    assert proc.returncode == 0
    print(name, flush=True)


if __name__=='__main__':
    sp.run(['clang++','-std=c++17','-O2','-fobjc-arc','-framework','Foundation','-framework','Metal',
            art/'studio.mm','-o',work/'studio'],check=True)
    # Exploded parts extend beneath the floor. Suppress the ground and fake foot shadows.
    shader = (art/'studio.metal').read_text().replace('if(f.lens.x>0)', 'if(false)').replace(
        'col*=.81+.19*smoothstep(0.f,25.f,p.z);','')
    (work/'assembly.metal').write_text(shader)
    for scene, args in scenes.items():
        render(scene,*args)
