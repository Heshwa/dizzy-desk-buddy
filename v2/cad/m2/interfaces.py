"""Exposed ends of bought components, in mm. Check against supplier drawings.
Mass is already included in the host envelopes. These are not printable parts.
"""
dark=(.12,.19,.22)
metal=(.34,.45,.49)
mint=(.29,.82,.72)
red=(.88,.24,.16)
# name, moving link, X minimum and maximum, Y, Z, radius, colour
ends=[
 ('Master_body','body',-62,-50,-24,143,5.9,dark),
 ('Master_button','body',-64,-62,-24,143,4.7,mint),
 ('Arm_key','body',-62,-58,0,149,3.05,metal),
 ('Stop_stem','body',-62,-50,24,143,8.1,dark),
 ('Stop_key','body',-67,-62,24,143,10.1,red)]
for side,y in [('left',66),('right',-66)]:
    ends.extend([(side+'_ankle_axle',side+'_ankle',-26.5,-21.5,y,36,2.7,metal),
                 (side+'_spline',side+'_ankle',-18.6,-15,y,36,2.7,metal),
                 (side+'_horn',side+'_ankle',-21.5,-18.6,y,36,9.3,dark)])
def fronts():
    for name,link,x0,x1,y,z,r,c in ends:
        yield name,link,[(x0+x1)/2,y,z],x1-x0,r,c
def meshes():
    import numpy as np,trimesh
    for name,link,pos,length,r,c in fronts():
        mesh=trimesh.creation.cylinder(r,length,sections=64)
        mesh.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0]))
        mesh.apply_translation(pos)
        yield name,link,mesh,c

if __name__=='__main__':
    from pathlib import Path
    import FreeCAD as app, Part
    folder=Path(__file__).resolve().parent/'output'
    base=Part.read(str(folder/'M2_with_envelopes.step'))
    direction=app.Vector(1,0,0)
    bodies=[]
    for name,link,x0,x1,y,z,r,c in ends:
        bodies.append(Part.makeCylinder(r,x1-x0,app.Vector(x0,y,z),direction))
    file=str(folder/'Fitted_interfaces.step')
    Part.makeCompound([base]+bodies).exportStep(file)
    check=Part.read(file)
    assert check.isValid() and len(check.Solids)==86+len(ends)
    print('Reopened',len(check.Solids),'solids')
