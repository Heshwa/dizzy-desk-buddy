"""The eight-joint reference receives V2 preview commands or runs a finite gait trial."""
import json
import math
import os
from pathlib import Path
import sys
import threading
import time
from urllib.request import Request, urlopen

from controller import Supervisor

V2 = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(V2.parent))
from v2.app.native import pose

NAMES = ('yaw','pitch','left_arm','right_arm','left_hip','right_hip','left_ankle','right_ankle')
DEMO = os.getenv('DIZZY_V2_WEBOTS_TEST')
batch = os.getenv('DIZZY_V2_SWEEP')
if batch:
    folder = Path(batch)
    trials = json.loads((folder/'trials.json').read_text())
    index = next(i for i in range(len(trials)) if not (folder/f'{i}.json').exists())
    DEMO = trials[index]['mode']
URL = os.getenv('DIZZY_V2_PANEL','http://127.0.0.1:8875')
control = {'angles':[0.]*8}
online_at = 0.
telemetry = {}
finished = threading.Event()


def communicate():
    global control, online_at
    while not finished.is_set():
        try:
            with urlopen(URL+'/api/status',timeout=.35) as reply:
                control = json.load(reply)['state']
                online_at = time.monotonic()
            if telemetry:
                req=Request(URL+'/api/telemetry',data=json.dumps(telemetry).encode(),
                    headers={'Content-Type':'application/json'},method='POST')
                with urlopen(req,timeout=.35):
                    pass
        except (OSError,ValueError):
            pass
        time.sleep(.05)


def compact_stride(elapsed,bpm):
    """The archived 388 g rig uses its original shorter leg geometry and stride."""
    from ctypes import c_float
    phase = max(0,elapsed)*math.tau*bpm/120
    sine,cosine = math.sin(phase),math.cos(phase)
    fade = max(0,min(1,elapsed/.4))
    return [0.]*4+[c_float(c_float(a).value*fade).value for a in
        (13.4*cosine,-13.4*cosine,(18 if sine>=0 else 11)*sine,(11 if sine>=0 else 18)*sine)]


def sequence(t):
    # Single continuous take. Ramp out the dance moves before switching styles.
    for start, duration, mode in [(.8,20.8,'shuffle'),(22.2,3.6,'sway'),(25.8,3.6,'heel'),
                                  (29.4,3.6,'bounce'),(33.6,8.4,'wave')]:
        u=t-start
        if 0<=u<duration:
            angles=pose(mode,u,100)
            fade=min(1,(duration-u)/.4) if mode!='wave' else 1
            return mode,[a*fade for a in angles]
    return 'rest',[0.]*8


def main():
    global telemetry
    robot = Supervisor()
    step = int(robot.getBasicTimeStep())
    motors = [robot.getDevice(n) for n in NAMES]
    sensors = [robot.getDevice(n+'_angle') for n in NAMES]
    for sensor in sensors:
        sensor.enable(step)
    node = robot.getSelf()
    profile = robot.getCustomData()
    show=not DEMO and profile=='original' and os.getenv('DIZZY_V2_SHOW')=='1'
    start = node.getPosition()
    angles = (0.,)*8
    fell = False
    max_tilt = 0.
    samples = []
    if not DEMO and not show:
        threading.Thread(target=communicate,daemon=True).start()
    try:
        while robot.step(step) != -1:
            t=robot.getTime()
            rotation=node.getOrientation()
            tilt=math.degrees(math.acos(max(-1,min(1,rotation[8]))))
            max_tilt=max(max_tilt,tilt)
            pos=node.getPosition()
            displacement=math.hypot(pos[0]-start[0],pos[1]-start[1])
            fell |= (tilt>52 or pos[2]<.041)
            if show or DEMO == 'performance':
                mode,angles=sequence(t)
                if DEMO:
                    samples.append([round(t,4),mode,*pos,*rotation,*[math.degrees(s.getValue()) for s in sensors]])
                if DEMO and t>=42.8:
                    out=folder/f'{index}.json' if batch else Path(os.environ['DIZZY_V2_WEBOTS_OUT'])
                    out.write_text(json.dumps(dict(fell=fell,max_tilt=max_tilt,samples=samples)))
                    if batch and index+1<len(trials):
                        robot.worldLoad(trials[index+1]['world'])
                    else:
                        robot.simulationQuit(0)
                    break
            elif DEMO == 'limits':
                angles=([0,0,0,0],[-45,-20,160,0],[45,25,0,160],[0,0,0,0])[min(3,int(t/2))]
                angles=[*angles,0,0,0,0]
            elif DEMO:
                angles=pose(DEMO,max(0,t-.8),100)
            else:
                angles=control.get('angles',[0.]*8) if time.monotonic()-online_at<.6 else [0.]*8
            if profile=='compact':
                if DEMO=='shuffle':
                    angles=compact_stride(t-.8,100)
                elif not DEMO and time.monotonic()-online_at<.6 and control.get('motion')=='shuffle':
                    angles=compact_stride(control.get('motion_elapsed',0),control.get('bpm',100))
            moving=not fell
            if not DEMO and control.get('fault'):
                moving=False
            for i,motor in enumerate(motors):
                motor.setAvailableTorque(motor.getMaxTorque() if moving else 0)
                motor.setPosition(math.radians(angles[i] if moving else 0))
            if show or DEMO=='performance':
                continue
            if int(t*10)!=int((t-step/1000)*10):
                telemetry={'t':round(t,3),'distance':round(displacement,4),'x':round(pos[0]-start[0],4),
                    'y':round(pos[1]-start[1],4),'tilt':round(tilt,1),'fallen':fell,
                    'targets':list(angles),'measured':[round(math.degrees(s.getValue()),2) for s in sensors]}
                samples.append(telemetry)
            deadline={'shuffle':12.804, 'limits':8, 'wave':9.8}.get(DEMO,61)
            if DEMO and t>=deadline:
                report={'motion':DEMO,'profile':profile,'distance':displacement,'forward':pos[0]-start[0],
                    'fell':fell,'max_tilt':max_tilt,'cycles':{'shuffle':10,'limits':0,'wave':3}.get(DEMO,50),
                    'observed_peak_joint_deg':[max(abs(s['measured'][i]) for s in samples) for i in range(8)],
                    'observed_min_joint_deg':[min(s['measured'][i] for s in samples) for i in range(8)],
                    'observed_max_joint_deg':[max(s['measured'][i] for s in samples) for i in range(8)],
                    'samples':samples}
                if DEMO=='wave':
                    # Measure disturbance relative to the resting arm after settling under gravity.
                    idle=[s['measured'][2] for s in samples if s['t']>=.8]
                    report['idle_arm_excursion_deg']=round(max(idle)-min(idle),2)
                    strokes=[s['measured'][3] for s in samples if 3.3<=s['t']<=6.8]
                    report['strokes']=sum(a<b and b>=c and b>=159 for a,b,c in zip(strokes,strokes[1:],strokes[2:]))
                    report['returned_deg']=samples[-1]['measured'][3]
                    # Equivalent Reach geometry for comparison. The compact world
                    # has a shorter arm, so the height metric only applies to Reach.
                    heights=[171-97*math.cos(math.radians(a))+math.sin(math.radians(a)) for a in strokes]
                    report['reach_palm_z_mm']=[round(min(heights),2),round(max(heights),2)]
                out=folder/f'{index}.json' if batch else Path(os.environ['DIZZY_V2_WEBOTS_OUT'])
                out.write_text(json.dumps(report,indent=2))
                if batch and index+1<len(trials):
                    if trials[index+1]['world']==trials[index]['world']:
                        robot.worldReload()
                    else:
                        robot.worldLoad(trials[index+1]['world'])
                else:
                    robot.simulationQuit(0)
                break
    finally:
        finished.set()


if __name__=='__main__':
    main()
