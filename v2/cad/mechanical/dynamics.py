"""Build the M1 Webots contact rig from the CAD volumes and nominal electronics."""
from view import *
v2=root.parents[1]
sys.path.insert(0,str(v2/'webots'))
from build_world import joint,shape,box
format3=lambda a:' '.join(f'{x:.9g}' for x in a)
world=v2/'webots/worlds/dizzy_m1.wbt'
p={key:np.array(pt)*.001 for key,pt in data['pivots'].items()}
density=1.27
padfile=root/'tread.json'
pad=json.loads(padfile.read_text()) if padfile.exists() else None
summary={'density_g_cm3':density,'links':{}}
def link(key):
    visuals=[]
    objects=[]
    for item in data['parts']:
        if item['link']!=key:continue
        file=item['name']+'.stl'
        geo=trimesh.load_mesh(root/'output/STL'/file)
        geo.apply_scale(.001)
        mass=item['volume_mm3']*density*1e-6
        geo.density=mass/geo.volume
        objects.append(geo)
        visuals.append(shape('Mesh { url [ "../../cad/mechanical/output/STL/'+file+'" ] }',format3(item['color'])))
    for item in data['hardware']:
        if item['link']!=key or not item['grams']:continue
        geo=trimesh.creation.box(np.array(item['size'])*.001)
        geo.apply_translation(np.array(item['center'])*.001)
        geo.density=item['grams']*.001/geo.volume
        objects.append(geo)
    if key.endswith('_ankle') and pad:
        size=np.array(pad['size'])*.001
        centre=[pad['x']*.001,0,-.036-size[2]*.5]
        geo=trimesh.creation.box(size)
        geo.apply_translation(centre+p[key])
        geo.density=pad['density_kg_m3']
        objects.append(geo)
        visuals.append(box(format3(size*1000),'.06 .08 .09',format3((centre+p[key])*1000)))
    wt=sum(g.mass for g in objects)
    center=sum(g.mass*g.center_mass for g in objects)/wt
    inertia=np.zeros((3,3))
    for g in objects:
        d=g.center_mass-center
        inertia+=g.moment_inertia+g.mass*(d@d*np.eye(3)-np.outer(d,d))
    diag=format3(inertia.diagonal())
    off=format3(inertia[(0,0,1),(1,2,2)])
    summary['links'][key]=dict(kg=wt,com_mm=(center*1000).tolist())
    physics=f'Physics {{ density -1 mass {wt} centerOfMass [ {format3(center-p[key])} ] inertiaMatrix [ {diag}, {off} ] }}'
    art=f'Transform {{ translation {format3(-p[key])} scale .001 .001 .001 children [ {" ".join(visuals)} ] }}'
    return art,physics

def motor(key,parent,axis,limits,torque,bound,children=''):
    vis,phys=link(key)
    pos=format3(p[key]-p[parent])
    end=f'Solid {{ name "{key}" translation {pos} children [ {vis} {children} ] boundingObject {bound} physics {phys} }}'
    return joint(key,axis,pos,tuple(np.radians(limits)),end,torque)

art,phys=link('body')
pitch=motor('pitch','yaw','0 -1 0',[-20,25],.11,'Sphere { radius .053 }')
neck=motor('yaw','body','0 0 1',[-45,45],.11,'Cylinder { radius .018 height .010 }',pitch)
elements=[art,neck]
for side in ['left','right']:
    hip=side+'_hip'
    sole='Pose { translation .012 0 -.033 children [ Box { size .101 .062 .006 } ] }'
    if pad:
        size=np.array(pad['size'])*.001
        centre=[pad['x']*.001,0,-.036-size[2]*.5]
        sole='Group { children [ '+sole+' Pose { translation '+format3(centre)+' children [ Box { size '+format3(size)+' } ] } ] }'
    foot=motor(side+'_ankle',hip,'1 0 0',[-18,18],.17,sole)
    elements.append(motor(hip,'body','0 -1 0',[-14,14],.17,
        'Pose { translation 0 0 -.040 children [ Box { size .038 .037 .058 } ] }',foot))
    sign=1 if side=='left' else -1
    elements.append(motor(side+'_arm','body','0 -1 0',[0,164],.10,
        'Group { children [ Pose { translation 0 0 -.016 children [ Box { size .029 .028 .066 } ] } '
        f'Pose {{ translation .011 {sign*.010} -.071 children [ Box {{ size .021 .024 .050 }} ] }} ] }}'))
world.write_text(f'''#VRML_SIM R2025a utf8
WorldInfo {{
  title "Dizzy M1 contact study"
  basicTimeStep 8
  contactProperties [ ContactProperties {{ material1 "default" material2 "default" coulombFriction [ 0.78 ] bounce 0 softCFM 0.0002 }} ]
}}
Viewpoint {{ follow "Dizzy M1" orientation -0.093065 0.019941 0.99546 2.721304 position .72 -.32 .31 fieldOfView .83 }}
Background {{ skyColor [ .09 .14 .18 ] }}
DirectionalLight {{ direction -.7 -.8 -1 intensity 1.35 castShadows TRUE }}
DirectionalLight {{ direction -.4 1 -1 intensity .7 }}
Solid {{
  translation 0 0 -.012
  children [ {box('3 3 .024','.44 .54 .60')} ]
  boundingObject Box {{ size 3 3 .024 }}
}}
Robot {{
  translation 0 0 {(.114+pad["size"][2]*.001) if pad else .114}
  name "Dizzy M1"
  customData "m1"
  supervisor TRUE
  controller "dizzy_v2"
  selfCollision TRUE
  children [ {" ".join(elements)} ]
  boundingObject Pose {{ translation 0 0 .030 children [ Box {{ size .106 .120 .120 }} ] }}
  physics {phys}
}}
''')
links=summary['links']
mass=sum(o['kg'] for o in links.values())
com=sum(np.array(o['com_mm'])*o['kg'] for o in links.values())/mass
arm=links['right_arm']
xz=(np.array(arm['com_mm'])-p['right_arm']*1000)[[0,2]]
inner=66-pad["size"][1]/2 if pad else 35
summary.update(pad=pad,mass_kg=mass,center_mm=com.tolist(),arm_max_gravity_Nm=float(np.linalg.norm(xz)*.00981*arm['kg']),
               upright_one_foot_offset_mm=inner-abs(com[1]),gravity_moment_about_inner_edge_Nm=(inner-abs(com[1]))*.00981*mass)
(v2/'reports/M1-loads.json').write_text(json.dumps(summary,indent=2)+'\n')
print(mass,com,summary['arm_max_gravity_Nm'])
