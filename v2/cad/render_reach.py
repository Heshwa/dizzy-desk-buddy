"""Render the actual FreeCAD STLs in Blender 5.1. Add the active display and a studio floor."""
import json
from math import radians, pi, sin, cos
from pathlib import Path
import sys
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parent/'reach/output'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4
scene.render.resolution_percentage=100
scene.render.resolution_x=scene.render.resolution_y=860
scene.world=bpy.data.worlds.new('Studio')
scene.world.color=(.35,.4,.44)
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'


def finish(ob,rgb,glow=False):
    material=bpy.data.materials.new(ob.name)
    material.use_nodes=True
    node=material.node_tree.nodes['Principled BSDF']
    color=tuple(a**2.2 for a in rgb)+(1.,)
    node.inputs['Base Color'].default_value=color
    node.inputs['Roughness'].default_value=.36
    if glow:
        node.inputs['Emission Color'].default_value=color
        node.inputs['Emission Strength'].default_value=1.25
    ob.data.materials.append(material)
    if ob.type=='MESH':
        ob.data.set_sharp_from_angle(angle=radians(34))
        for face in ob.data.polygons:
            face.use_smooth=True


pivot=Vector((0,-.90,1.71))
moving=[]
for part in json.loads((ROOT/'parts.json').read_text()):
    bpy.ops.wm.stl_import(filepath=str(ROOT/'stl'/(part['part']+'.stl')),global_scale=.01)
    ob=bpy.context.object
    finish(ob,part['color'])
    if part['link']=='right_arm':
        moving.append(ob)
bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=.226,depth=.01,location=(.44,0,2.58),rotation=(0,pi/2,0))
finish(bpy.context.object,(.05,.085,.105))
for sign in (-1,1):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(.446,sign*.091,2.609))
    eye=bpy.context.object
    eye.dimensions=(.105,.105,.128)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bevel=eye.modifiers.new('Soft corners','BEVEL')
    bevel.width=.042
    bevel.segments=8
    eye.scale.x=.06
    finish(eye,(.63,.97,.9),True)
curve=bpy.data.curves.new('Smile','CURVE')
curve.dimensions='3D'
curve.bevel_depth=.0065
curve.bevel_resolution=4
arc=curve.splines.new('POLY')
arc.points.add(24)
for i,point in enumerate(arc.points):
    u=(i-12)/12
    point.co=(.449,.034*u,2.519+.011*u*u,1)
smile=bpy.data.objects.new('Smile',curve)
scene.collection.objects.link(smile)
finish(smile,(.63,.97,.9),True)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.002))
finish(bpy.context.object,(.49,.59,.65))
target=Vector((0,0,1.52))
for loc,power,size in [((3,-4,6),370,4),((3,4,4),225,3),((-3,1,5),480,3)]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    light=bpy.context.object
    light.data.energy=power
    light.data.shape='DISK'
    light.data.size=size
    light.rotation_euler=(target-light.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(8,-3.6,3.14))
scene.camera=bpy.context.object
scene.camera.rotation_euler=(target-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera.data.type='ORTHO'
scene.camera.data.ortho_scale=3.66


def render(angle, path):
    for ob in moving:
        ob.rotation_euler.y=-radians(angle)
        ob.location=pivot-ob.rotation_euler.to_matrix()@pivot
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)


if '--motion' in sys.argv:
    sys.path.insert(0,str(ROOT.parents[3]))
    from v2.app.native import pose
    scene.render.resolution_percentage=70
    scene.cycles.samples=5
    scene.render.use_persistent_data=True
    frames=ROOT.parents[2]/'.work/reach-frames'
    frames.mkdir(exist_ok=True)
    for i in range(106):
        render(pose('wave',i/12)[3],frames/f'frame{i:03d}.png')
else:
    render(164,ROOT/'Reach.png')
    render(0,ROOT/'Standing.png')
