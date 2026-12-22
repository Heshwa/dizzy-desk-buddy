"""M2 finite 54.4 s test. Stand at rest indefinitely in the interactive world."""
from pathlib import Path
import ctypes as c
import gzip,json,math,os,sys
from controller import Supervisor
v2=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(v2.parent))
from v2.app.native import pose,lib,M2_SECONDS
lib.dizzy_m2_walk.argtypes=(c.c_double,c.POINTER(c.c_float))
lib.dizzy_m2_walk.restype=None
lib.dizzy_m2_walk_light.argtypes=lib.dizzy_m2_walk.argtypes
lib.dizzy_m2_walk_light.restype=None
walk=lib.dizzy_m2_walk
names=('yaw','pitch','left_arm','right_arm','left_hip','right_hip','left_ankle','right_ankle')
seq=((33.6,3.6,'sway'),(37.2,3.6,'heel'),(40.8,3.6,'bounce'),(44.8,8.4,'wave'))
def command(t):
    if .4<=t<.4+M2_SECONDS:
        a=(c.c_float*8)()
        walk(t-.4,a)
        return 'shuffle',list(a)
    if os.getenv('DIZZY_STOP_ONLY')=='1' and not suite:return 'rest',[0.]*8
    for start,length,name in seq:
        u=t-start
        if 0<=u<length:
            f=1 if name=='wave' else min(1,(length-u)/.4)
            return name,[x*f for x in pose(name,u,100)]
    return 'rest',[0.]*8
r=Supervisor()
node=r.getSelf()
motors=[r.getDevice(n) for n in names]
sensors=[r.getDevice(n+'_angle') for n in names]
for s in sensors:s.enable(8)
angles=[0.]*8
out=os.getenv('M2_CAPTURE')
suite=os.getenv('M2_SUITE')
if suite:
    folder=Path(suite)
    trials=json.loads((folder/'worlds.json').read_text())
    index=next(j for j in range(len(trials)) if not (folder/f'{j}.json').exists())
    if (folder/'profiles.json').exists() and json.loads((folder/'profiles.json').read_text())[index]=='light':
        walk=lib.dizzy_m2_walk_light
fell=False
tilt=0
samples=[]
next_time=0
mode='rest'
i=0
# No position correction, teleporting or support during the run.
while True:
    t=i*.008
    if t+1e-8>=next_time:
        next_time+=.02
        mode,target=command(t)
        for j,m in enumerate(motors):
            angles[j]+=min(1.8,max(-1.8,target[j]-angles[j]))
            m.setPosition(math.radians(angles[j]))
    if r.step(8)<0:break
    i+=1
    pos=node.getPosition()
    rot=node.getOrientation()
    tilt=max(tilt,math.degrees(math.acos(max(-1,min(1,rot[8])))))
    if not fell and (tilt>38 or pos[2]<.055):
        fell=True
        for m in motors:m.setAvailableTorque(0)
    if i<=6800:
        samples.append([round(i*.008,4),mode,*pos,*rot,*[math.degrees(s.getValue()) for s in sensors]])
    if not suite and not out and 50<=i<=6800 and i%10==0:
        distance=1000*(pos[0]-samples[49][2])
        if i==4200:held=distance
        phase='WALK' if mode=='shuffle' else 'SETTLING' if i<2875 else 'HOLD' if i<=4200 else mode.upper()
        r.setLabel(1,'M2   /   %s    %.2f cm    target 30 cm'%(phase,distance/10),.03,.07,.045,0xffffff)
    if i==6800:
        if suite:
            if index==0:
                with gzip.open(folder/'take.json.gz','wt') as f:
                    json.dump(dict(fell=fell,max_tilt=tilt,samples=samples),f,separators=(',',':'))
                r.step(400)
            start=samples[49]
            end=samples[4199]
            wave=max(x[17] for x in samples[5600:])
            result=dict(forward_mm=round(1000*(end[2]-start[2]),3),side_mm=round(1000*(end[3]-start[3]),3),
                hold_drift_mm=round(1000*(max(x[2] for x in samples[2874:4200])-min(x[2] for x in samples[2874:4200])),5),
                overshoot_mm=round(max(0,1000*(max(x[2] for x in samples[49:4200])-start[2])-300),3),
                peak_tilt=round(tilt,3),wave=round(wave,3),fell=fell)
            (folder/f'{index}.json').write_text(json.dumps(result))
            if index+1==len(trials):r.simulationQuit(0)
            else:r.worldLoad(trials[index+1])
            break
        elif out:
            with gzip.open(Path(out)/'motion.json.gz','wt') as f:
                json.dump(dict(fell=fell,max_tilt=tilt,samples=samples),f,separators=(',',':'))
        else:
            r.setLabel(1,'M2   /   Walk stop     %.2f cm forward     %.1f deg maximum tilt'%(held/10,tilt),.03,.07,.055,0xffffff)
    if out and i>=6850:
        r.simulationQuit(0)
        break
