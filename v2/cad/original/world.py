"""Make the original-proportions scene. One drawing unit represents 0.5 mm."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
V2=HERE.parents[1]
sys.path.insert(0,str(V2/'webots'))
from build_world import solid, joint, shape, box
origins={'body':(0,0,162),'yaw':(0,0,300),'pitch':(0,0,392)}
for side,s in [('left',1),('right',-1)]:
    origins.update({side+'_arm':(0,s*132,264),side+'_hip':(0,s*94,146),side+'_ankle':(0,s*94,52)})


def build():
    meshfile=HERE/'meshes/links.json'
    meshes=json.loads(meshfile.read_text()) if meshfile.exists() else {}
    def visual(name):
        return [shape('Mesh { url [ "../../cad/original/meshes/'+path+'" ] }',' '.join(map(str,col)))
                for path,col in meshes.get(name,[])]
    links=visual('body')
    head=solid('Helmet','0 0 .046',.092,visual('pitch'),'Sphere { radius .039 }')
    pitch=joint('pitch','0 -1 0','0 0 .046',(-.349066,.436333),head,.11)
    neck=solid('Neck','0 0 .069',.017,[*visual('yaw'),pitch],'Cylinder { radius .015 height .009 }')
    links.append(joint('yaw','0 0 1','0 0 .069',(-.785398,.785398),neck,.11))
    for side,s in [('left',1),('right',-1)]:
        h=side+'_hip'
        a=side+'_ankle'
        arm=side+'_arm'
        base=f'0 {s*.047} -.008'
        shoulder=f'0 {s*.066} .051'
        foot=solid(side+' shoe','0 0 -.047',.028,visual(a),
            'Pose { translation .009 0 -.021 children [ Box { size .072 .044 .010 } ] }')
        ankle=joint(a,'1 0 0','0 0 -.047',(-.31416,.31416),foot,.17)
        leg=solid(side+' leg',base,.042,[*visual(h),ankle],
            'Pose { translation 0 0 -.026 children [ Box { size .035 .030 .033 } ] }')
        links.append(joint(h,'0 -1 0',base,(-.24435,.24435),leg,.17))
        sleeve=solid(side+' arm',shoulder,.024,visual(arm),
            'Pose { translation .002 0 -.014 children [ Box { size .021 .022 .060 } ] }')
        links.append(joint(arm,'0 -1 0',shoulder,(0,2.86234),sleeve,.10))
    content=f'''#VRML_SIM R2025a utf8
WorldInfo {{
  title "Dizzy • November proportions"
  basicTimeStep 8
  contactProperties [ ContactProperties {{ material1 "default" material2 "default" coulombFriction [ 0.78 ] bounce 0 softCFM 0.0002 }} ]
}}
Viewpoint {{ follow "Dizzy original" orientation -0.093065 0.019941 0.99546 2.721304 position .52 -.234 .226 fieldOfView .83 }}
Background {{ skyColor [ .09 .14 .18 ] }}
DirectionalLight {{ direction -.7 -.8 -1 intensity 1.35 castShadows TRUE }}
DirectionalLight {{ direction -.4 1 -1 intensity .7 }}
Solid {{
  translation 0 0 -.012
  children [ {box('2 2 .024','.44 .54 .60')} ]
  boundingObject Box {{ size 2 2 .024 }}
}}
Robot {{
  translation 0 0 .081
  name "Dizzy original"
  customData "original"
  supervisor TRUE
  controller "dizzy_v2"
  selfCollision TRUE
  children [ {" ".join(links)} ]
  boundingObject Pose {{ translation 0 0 .025 children [ Box {{ size .078 .090 .090 }} ] }}
  physics Physics {{ density -1 mass .295 centerOfMass [ 0 0 .018 ] }}
}}
'''
    (V2/'webots/worlds/dizzy_original.wbt').write_text(content)


if __name__=='__main__':
    build()
