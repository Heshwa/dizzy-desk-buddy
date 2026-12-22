"""Replay measured Webots root matrices and joint encoders at film frame times."""
from model import *
import gzip,math,sys

out=HERE.parents[1]/'.work/original'
out.mkdir(exist_ok=True)
FPS=30
rows=json.load(gzip.open(HERE/'motion.json.gz'))['samples']
state=np.array([r[2:] for r in rows])
channels=['yaw','pitch','left_arm','right_arm','left_hip','right_hip','left_ankle','right_ankle']


def transform(R=None,t=None):
    m=np.eye(4)
    if R is not None:m[:3,:3]=R
    if t is not None:m[:3,3]=t
    return m


def joint(link,deg):
    angle=np.deg2rad(deg)
    c,s=np.cos(angle),np.sin(angle)
    if link=='yaw':R=[[c,-s,0],[s,c,0],[0,0,1]]
    elif 'ankle' in link:R=[[1,0,0],[0,c,-s],[0,s,c]]
    else:R=[[c,0,-s],[0,1,0],[s,0,c]]
    p=np.array(origins[link])
    return transform(t=p)@transform(R)@transform(t=-p)


def local(angles):
    poses={'body':np.eye(4)}
    for link,a in zip(channels,angles):
        parent='yaw' if link=='pitch' else link.replace('ankle','hip') if 'ankle' in link else 'body'
        poses[link]=poses[parent]@joint(link,a)
    return poses


def sample(time):
    u=min(max(0,time/.008-1),len(state)-1.00001)
    i=int(u)
    row=state[i]*(1-(u-i))+state[i+1]*(u-i)
    m,_,n=np.linalg.svd(row[3:12].reshape(3,3))
    base=transform(m@n,row[:3]*2000)@transform(t=-np.array(origins['body']))
    poses=local(row[12:])
    return [base@poses[link] for link in links]


def camera(time):
    def ramp(start,end):
        t=min(max((time-start)/(end-start),0),1)
        return t*t*(3-2*t)
    # Orbit to a broadside tracking shot, then return to front three-quarter.
    az=-32-28*ramp(.6,6.5)+33*ramp(14,22.2)+44*ramp(22.2,29.4)+14*ramp(29.4,35.8)-29*ramp(39.8,42.8)
    width=1080+80*ramp(1,7)-157*ramp(15,22.2)-37*ramp(33,36.8)
    x=267+64*ramp(0,15)+296*ramp(15,22.2)
    return (x,15+19*ramp(16,22),241-10*ramp(1,15),az,10-3*ramp(29,37),width,time,1)


def packet(time,cam=None):
    # Column-major for Metal.
    return np.r_[np.array(sample(time)).transpose(0,2,1).ravel(),cam or camera(time)].astype('f')


def prepare():
    generate()
    vertices=[]
    faces=[]
    offset=0
    for (link,color),parts in geometry.items():
        for label,v,n,f in parts:
            vertices.append(np.c_[v,np.full(len(v),links.index(link)),n,np.zeros(len(v)),np.tile([*color,int(color==light)],(len(v),1))])
            faces.append(f+offset)
            offset+=len(v)
    np.vstack(vertices).astype('f').tofile(out/'vertices')
    np.vstack(faces).astype('I').tofile(out/'indices')
    np.stack([packet(i/FPS) for i in range(round(42.8*FPS))]).tofile(out/'motion')
    np.stack([packet(.6,(0,0,235,0,0,570,0,0)),
              packet(.6,(0,0,235,-31,14,549,0,0)),
              packet(37.9,(627,34,235,30,9,565,0,0))]).tofile(out/'portraits')
    print(offset,'vertices',len(np.vstack(faces)),'triangles')


if __name__=='__main__':
    prepare()
