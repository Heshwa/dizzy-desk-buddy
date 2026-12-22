"""November silhouette reconstruction. Coordinates follow the front-view drawing.
The visual meshes are separate from the Reach parts used for hardware fitting.
"""
from collections import defaultdict
import numpy as np
import json
import manifold3d as m
from world import HERE, origins, build

white=(.91,.93,.93)
steel=(.36,.49,.56)
dark=(.122,.178,.205)
edge=(.092,.13,.15)
mint=(.425,.71,.68)
glass=(.068,.091,.105)
light=(.735,.93,.89)
links=list(origins)
geometry=defaultdict(list)


def loft(name,link,rgb,rings,axis=2,n=40,k=3):
    # Uniform cubic B-spline through axial position, half widths, offsets and
    # superellipse exponent. Circular shoulders blend into rounded rectangles.
    controls=np.array([list(row)+[0.,0.,2.][len(row)-3:] for row in rings],float)
    padded=np.vstack([controls[0],controls[0],controls,controls[-1],controls[-1]])
    u=np.arange(k)[:,None]/k
    weights=np.hstack([(1-u)**3,3*u**3-6*u*u+4,-3*u**3+3*u*u+3*u+1,u**3])/6
    sections=np.vstack([weights@padded[i:i+4] for i in range(len(padded)-3)]+[controls[-1]])
    t=np.arange(n)*2*np.pi/n
    c,s=np.cos(t),np.sin(t)
    def shape(v,e):
        return np.sign(v)*np.abs(v)**(2/e)
    verts=[]
    for z,a,b,x,y,e in sections:
        verts.append(np.column_stack((x+a*shape(c,e),y+b*shape(s,e),np.full(n,z))))
    verts=np.vstack(verts)
    length=len(verts)
    verts=np.vstack([verts,verts[:n].mean(0),verts[-n:].mean(0)])
    verts=np.roll(verts,axis+1,axis=1)
    a=np.arange(length-n)
    b=a+(1-(a%n==n-1)*n)
    i=np.arange(n)
    j=(i+1)%n
    triangles=np.vstack([np.stack((a,b,b+n),1),np.stack((a,b+n,a+n),1),
                         np.stack((i*0+length,j,i),1),
                         np.stack((i*0+length+1,length-n+i,length-n+j),1)])
    normal=np.zeros_like(verts)
    v=verts[triangles]
    normals=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-12)
    for p in triangles.T:
        np.add.at(normal,p,normals)
    normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-12)
    geometry[link,rgb].append((name,verts,normal,triangles))


def pad(name,link,rgb,center,half,axis=2,e=2,r=1,n=40):
    x,y,z=np.roll(center,-axis-1)
    a,b,d=np.roll(half,-axis-1)
    r=min(r,a*.85,b*.85,d*.88)
    rings=[(z+u,a-v,b-v,x,y,e) for u,v in [(-d,r),(-d,0),(-d+r,0),(d-r,0),(d,0),(d,r)]]
    loft(name,link,rgb,rings,axis,n,2)


def body():
    B='body'
    loft('Pear shell',B,white,[
        (109,34,53,0,0,3),(110,39,59,0,0,3),(124,48,60),(136,60,79),
        (157,69,89),(190,74,94),(231,74,99),(255,67,94),
        (278,52,76),(294,38,51),(302,37,51),(302.5,36,49)],n=88,k=5)
    pad('Collar',B,edge,(0,0,302),(34,34,1.7))
    pad('Neck','yaw',steel,(0,0,311),(32,32,14),r=2)
    pad('Speaker grille',B,steel,(71,0,194),(4.4,34,34),0,n=72)
    for row in range(-3,4):
        for col in range(-3,4):
            y=col*9+(row%2)*4.5
            z=row*7.8
            if y*y+z*z<=28**2:
                pad('Acoustic port',B,edge,(75.42,y,194+z),(.16,2.45,2.45),0,n=14)
                pad('Port shadow',B,(.044,.061,.07),(75.61,y,194+z-.26),(.08,1.98,1.87),0,n=14)
    pad('Talk',B,mint,(71,0,242),(3.1,15.5,15.5),0)
    pad('Talk rim',B,edge,(74,0,242),(1.1,8.8,8.8),0)
    pad('Key',B,(.18,.26,.30),(75,0,242),(.82,7.7,7.7),0)
    pad('Battery hatch',B,steel,(-54,0,147),(23,57,31),0,8,4)
    pad('Control panel',B,dark,(-60,-42,224),(19,24,28),0,8,2)
    pad('Port cover',B,steel,(-67,28,224),(11,24,15),0,7,3)
    for y in (-55,-29):
        pad('Switch',B,edge,(-80,y,224-(y+42)),(2,6,6),0)
    for y in (-10,0,10,20,30):
        for z in (253,262):
            pad('Vent',B,dark,(-62,y,z),(5,1.9,1.9),0,n=12)


def head():
    P='pitch'
    # Oval crown and an inset circular display with a shallow dark lip.
    loft('Helmet',P,white,[(x,w,h,0,392) for x,w,h in [
        (-81,1,1),(-81,19,17),(-74,48,38),(-58,73,58),(-33,94,74),
        (-6,103,80),(13,101,79),(35,94,76),(52,80,70),(60,66,64),
        (60.8,61,61),(60,59,59)]],0,n=104,k=5)
    pad('Rim',P,(.135,.165,.18),(60,0,389),(4,62,62),0,r=2,n=96)
    pad('Glass',P,glass,(64,0,389),(1.2,52.4,52.4),0,n=88)
    for s in (-1,1):
        pad('Crown seat',P,steel,(19,s*34,461),(12,12,1.5),2,5,2)
        pad('Touch pad',P,mint,(19,s*34,462),(11,11,1.5),2,5,2)
        pad('Eye',P,light,(65.45,s*17.8,392.4),(.3,10.15,12.1),0,2.8,n=36)
    for i in range(-8,9):
        pad('Smile',P,light,(65.52,i*.7,375.2+.023*i*i),(.25,1.1,1.06),0,n=10)
    for y in range(-20,21,10):
        for z in range(381,406,12):
            pad('Rear vent',P,dark,(-78,y,z),(3.2,2,2),0,n=12)


def limb(side,s):
    A=side+'_arm'
    H=side+'_hip'
    F=side+'_ankle'
    B='body'
    pad('Shoulder cap',B,white,(0,s*91,257),(28,11,27),1,r=6)
    pad('Shoulder pin',A,dark,(0,s*105,264),(10,6,10),1)
    pad('Shoulder disc',A,mint,(0,s*156,257),(15.6,2.6,15.6),1,r=1.5)
    # Wrist and palm blend continuously into the tapered forearm.
    loft('Arm',A,steel,[(z,w,d,x,s*y,e) for z,w,d,x,y,e in [
        (140,13,17,32,147,4),(140,15,19,32,147,4.8),(145,15,19,32,147,4.8),
        (153,17,20,29,146,4.5),(158,17,18,23,145,4.3),(168,15,14,8,143,3.6),
        (174,14,13,1,142,3.4),(187,19,16,0,140,3.5),(198,17,16,0,139,3.8),
        (205,20,17,0,137,4),(217,26,25,0,132,4.2),(236,24,24,0,132,4.4),
        (256,24,21,0,132,4.6),(274,24,23,0,132,4.8),(285,23,22,0,132,5),
        (287,21,20,0,132,5),(288,16,16,0,132,5)]],n=52)
    for i,(off,tip) in enumerate([(-14.1,125),(-4.7,121),(4.7,120),(14.1,126)]):
        loft('Finger'+str(i),A,steel,[(z,r,r*.92,x,s*(147+off+spread)) for z,r,x,spread in [
            (tip,.8,37,off*.07),(tip+.7,3.3,37,off*.07),(tip+3,4.35,37,off*.06),
            (132,4.7,33,off*.03),(140,4.9,32,0),(146,4.75,31,0)]],n=20)
    loft('Thumb',A,steel,[(z,rx,ry,x,y*s) for z,rx,ry,x,y in [
        (134,1,1,43,125),(135,4,3.8,43,125),(142,6,4.6,41,125),
        (153,8,5,34,127),(160,6,4,26,131)]],n=24)
    # Bell-shaped upper hip cover, tapered calves, narrow separate ankle cuffs.
    loft('Hip cover',B,white,[(z,w,d,x,y*s,e) for z,w,d,x,y,e in [
        (146,36,29,0,94,3.1),(147,37,29.5,0,94,3.1),(160,36,29,0,94,3),
        (180,34,27,0,94,2.8),(200,27,21,0,92,2.6),(208,20,15,0,90,2.5),
        (209,8,8,0,89,2)]])
    loft('Calf',H,steel,[(z,w,d,0,94*s,e) for z,w,d,e in [
        (56,15,13,4),(60,19,17,4),(68,23,21,3.7),(81,27,28,3.1),
        (105,31,30,3),(125,34,32,3),(137,31,31,3.1),(146,26,28,3.5),
        (155,19,20,3),(159,14,14,3)]],n=52)
    loft('Ankle ball',F,edge,[(52+17*np.sin(u),17*np.cos(u),17*np.cos(u),0,94*s)
         for u in np.linspace(-1.53,1.53,17)],n=32,k=2)
    pad('Axle',F,dark,(0,94*s,50),(20,20,10),2,5,3)
    pad('Cuff',F,(.28,.34,.37),(11,94*s,53),(14,15,6),2,6,1)
    pad('Shoe lining',F,edge,(0,94*s,37),(27,22,10),2,4,2)
    def shoe(name,color,rows):
        loft(name,F,color,[(z,w,d,x,94*s,4.6) for z,w,d,x in rows],n=64)
    shoe('Sole',edge,[(0,67,40,18),(.1,70,43,18),(3,74,45,18),(8,76,46,18),(10,76,46,18)])
    shoe('Shoe',white,[(9.8,76,46,18),(12,77,47,18),(21,76,46.5,18),(29,72,44,18),
                        (33,65,39,17),(35,45,35,22),(40,24,31,27),(41,18,22,29)])



def generate():
    geometry.clear()
    body()
    head()
    limb('left',1)
    limb('right',-1)
    return clear_joints()


def as_solid(part):
    _,v,n,f=part
    mesh=m.Mesh(vert_properties=v.astype('f'),tri_verts=f.astype('I'))
    mesh.merge()
    return m.Manifold(mesh)


def clear_joints():
    # Relieve the fixed hip bells and the ankle cuffs for the moving links.
    def swept(solid, link, axis, degrees):
        p=np.array(origins[link])
        centered=solid.translate(-p).scale((1.022,1.022,1.022))
        return m.Manifold.batch_hull([centered.rotate(np.array(axis)*angle)
              for angle in range(-degrees,degrees+1,3)]).translate(p)
    # Seat the neck against the underside of the rotating helmet.
    helmet=as_solid(geometry['pitch',white][0])
    neck=as_solid(geometry['yaw',steel][0])
    center=np.array(origins['pitch'])
    envelope=m.Manifold.batch_hull([helmet.translate(-center).scale((1.002,1.002,1.002))
                                  .rotate((0,a,0)).translate(center) for a in range(-26,27,2)])
    neck=neck-envelope
    cap=neck.calculate_normals(36).to_mesh()
    verts=np.asarray(cap.vert_properties)
    geometry['yaw',steel][0]=('Neck',verts[:,:3],verts[:,3:6],np.array(cap.tri_verts,dtype=int))
    solids={('yaw',steel,0):neck}
    for side in ('left','right'):
        hip=side+'_hip'
        foot=side+'_ankle'
        arm=side+'_arm'
        calf=as_solid(geometry[hip,steel][0])
        bell=swept(calf,hip,(0,1,0),15)
        for (link,color),parts in geometry.items():
            for i,part in enumerate(parts):
                label=part[0]
                cuts=[]
                if link=='body' and label in ('Hip cover','Pear shell'):
                    cuts=[bell]
                elif link==hip and label=='Calf':
                    cuts=[swept(as_solid(p),foot,(1,0,0),18) for (l,_),group in geometry.items()
                          for p in group if l==foot and p[0] in ('Axle','Cuff','Ankle ball')]
                elif link=='body' and label=='Shoulder cap':
                    cuts=[swept(as_solid(geometry[arm,dark][0]),arm,(0,1,0),3)]
                if not cuts:continue
                key=(link,color,i)
                solid=solids[key] if key in solids else as_solid(part)
                for cutter in cuts:
                    solid=solid-cutter
                solids[key]=solid
                mesh=solid.calculate_normals(40).to_mesh()
                pts=np.asarray(mesh.vert_properties)
                parts[i]=(label,pts[:,:3],pts[:,3:6],np.asarray(mesh.tri_verts,dtype=int))
    return solids


def export():
    folder=HERE/'meshes'
    folder.mkdir(exist_ok=True)
    files=defaultdict(list)
    for (link,rgb),parts in geometry.items():
        name=f'{link}_{len(files[link])}.obj'
        files[link].append((name,rgb))
        with (folder/name).open('w') as f:
            offset=1
            for label,v,n,t in parts:
                f.write('# '+label+'\n')
                for p in (v-origins[link])*.0005:
                    f.write('v %.8f %.8f %.8f\n'%tuple(p))
                for normal in n:
                    f.write('vn %.5f %.5f %.5f\n'%tuple(normal))
                for a,b,c in t+offset:
                    f.write(f'f {a}//{a} {b}//{b} {c}//{c}\n')
                offset+=len(v)
    (folder/'links.json').write_text(json.dumps(files,indent=2)+'\n')


if __name__=='__main__':
    generate()
    export()
    build()
