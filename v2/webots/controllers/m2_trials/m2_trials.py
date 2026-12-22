"""Offline gait search. Reset each candidate to the same physical state."""
import json,math,os,time,traceback
from pathlib import Path
from ctypes import c_float
from controller import Supervisor
dir=Path(os.environ['M2_BATCH'])
r=Supervisor()
node=r.getSelf()
names=['yaw','pitch','left_arm','right_arm','left_hip','right_hip','left_ankle','right_ankle']
motors=[r.getDevice(n) for n in names]
dt=int(r.getBasicTimeStep())
node.saveState('home')
def trial(p):
    speed,hip,phase,outer,inner,offset,bias,second,arm,cycles=p
    period=120/speed
    node.loadState('home')
    r.simulationResetPhysics()
    for m in motors: m.setPosition(0)
    if r.step(400)<0:raise SystemExit
    start=node.getPosition()
    tilt=0
    angles=[0.]*6
    next_at=0
    for n in range(int((cycles*period+.64)*1000/dt)):
        t=(n+50)*.008-.4
        angle=math.tau*t*speed/120.
        s=math.sin(angle)
        f=max(0,min(1,t/.4,(period*cycles-t)/.36))
        h=hip*math.cos(angle+phase)
        a=s*(outer if s>0 else inner)
        b=s*(inner if s>0 else outer)
        u=bias+second*math.cos(2*angle)
        if t+1e-8>=next_at:
            next_at+=.02
            for j,z in enumerate((arm*(1+s),arm*(1-s),u+h,u-h,a+offset,b-offset)):
                angles[j]+=min(1.8,max(-1.8,c_float(z*f).value-angles[j]))
                motors[j+2].setPosition(math.radians(angles[j]))
        if r.step(dt)<0:raise SystemExit
        if n%5==0:
            tilt=max(tilt,math.degrees(math.acos(max(-1,min(1,node.getOrientation()[8])))))
            if tilt>36:break
    x,y,z=node.getPosition()
    rot=node.getOrientation()
    return [round(k,3) for k in ((x-start[0])*1000,(y-start[1])*1000,tilt,math.degrees(math.atan2(rot[3],rot[0])),start[0]*1000,start[2]*1000)]
matrix=dir/'matrix.json'
if matrix.exists():
    worlds,cases=json.loads(matrix.read_text())
    i=next(k for k in range(len(worlds)) if not (dir/f'{k}.json').exists())
    with (dir/f'{i}.json').open('w') as stream:
        for case in cases:
            print(json.dumps(trial(case)),file=stream,flush=True)
    if i+1<len(worlds):r.worldLoad(worlds[i+1])
    else:r.simulationQuit(0)
    raise SystemExit
try:
    deadline=time.time()+300
    while time.time()<deadline:
        if (dir/'stop').exists():break
        jobs=sorted(dir.glob('*.in'))
        if not jobs:
            time.sleep(.2)
            continue
        job=jobs[0]
        with job.with_suffix('.out').open('w') as stream:
            for p in json.loads(job.read_text()):
                result=trial(p)
                print(json.dumps([p,result]),file=stream,flush=True)
                if (dir/'stop').exists():break
        job.rename(job.with_suffix('.done'))
        deadline=time.time()+240
except Exception:
    (dir/'error').write_text(traceback.format_exc())
finally:
    r.simulationQuit(0)
