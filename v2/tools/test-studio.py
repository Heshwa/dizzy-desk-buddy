"""Exercise the compiled display and simulated pet with a deterministic 20 ms clock."""
import json
import math
import tempfile
from pathlib import Path
from v2.app.native import CATALOG, M2_SECONDS, frame, walk_m2
from v2.app.pet import Pet, DeviceError

def extent(shape):
    k,x,y,w,h,r,color=shape
    assert 0 <= color <= 0xffffff
    if k==2:
        return max(math.hypot(x-233,y-233),math.hypot(w-233,h-233))+r/2
    assert k in (0,1) and w>0 and h>0
    if k==1:
        return math.hypot(x-233,y-233)+max(w,h)/2
    return max(math.hypot(a-233,b-233) for a in (x,x+w) for b in (y,y+h))

faces=[]
for face in CATALOG:
    i=face['id']
    samples=[frame(i,t) for t in range(0,5300,20)]
    assert all(0<len(s)<64 for s in samples)
    # No backdrop discs or status decorations between or outside the eyes.
    for sample in samples:
        for k,x,y,a,b,r,col in sample:
            if k==1: assert max(a,b)<80
            assert (y>=270 and abs(x-233)<=47) or (100<=y<270 and abs(x-233)>=35), (i,x,y)
    radius=max(extent(x) for s in samples for x in s)
    assert radius<233,(face,radius)
    faces.append(dict(**face,max_radius_px=round(radius,2),distinct_frames=len(set(map(str,samples)))))
assert len(set(str(frame(i,400)) for i in range(30)))==30
assert [frame(24,t)[0][4] for t in (5159,5160,5299,5300)]==[164,16,16,164]
limits=[(-45,45),(-20,25),(0,164),(0,164),(-20,20),(-20,20),(-20,20),(-20,20)]
with tempfile.TemporaryDirectory() as folder:
    clock=[10000.]
    pet=Pet('standalone',Path(folder)/'test.json',now=lambda:clock[0],motion_now=lambda:clock[0])
    def do(action,**args):
        return pet.execute(action,args)
    def reject(action,**args):
        try:
            do(action,**args)
        except DeviceError:
            return
        raise AssertionError((action,args))
    def advance(steps):
        rows=[]
        for _ in range(steps):
            clock[0]+=.02
            previous=pet.angles[:]
            pet.tick()
            rows.append(pet.angles[:])
            for x,(lo,hi),prev in zip(pet.angles,limits,previous):
                assert lo<=x<=hi and abs(x-prev)<=1.80001
        return rows
    for i in range(24):
        do('face_preview',id=i)
        assert pet.visual()[0]==i
    reject('face_preview',id=24)
    advance(155)
    assert pet.visual()[0]==24
    for state,i in [('recording',25),('thinking',26),('speaking',27),('fault',29),('idle',24)]:
        do('voice_state',state=state)
        assert pet.visual()[0]==i
    for action,axis in [('head_turn',0),('head_pitch',1)]:
        for angle in limits[axis]:
            do(action,degrees=angle)
            assert advance(145)[-1][axis]==angle
        reject(action,degrees=limits[axis][1]+1)
    do('motion_stop')
    assert advance(100)[-1]==[0]*8
    for j,side in enumerate(('left','right')):
        do('arm_lift',side=side,degrees=164)
        rows=advance(330)
        assert max(a[j+2] for a in rows)==164 and rows[-1]==[0]*8
        reject('arm_lift',side=side,degrees=165)
    do('tempo_tap')
    advance(25)
    assert do('tempo_tap')['bpm']==120
    do('stopwatch',command='start')
    advance(100)
    assert abs(do('stopwatch',command='stop')['seconds']-2)<1e-6
    assert do('stopwatch',command='reset')['seconds']==0
    do('focus_start',minutes=1)
    assert do('timer_check')['seconds_remaining']==60
    do('timer_cancel')
    do('phone_connect',connected=True)
    do('music_control',command='play')
    for command in ('next','previous','pause','resume'):
        do('music_control',command=command)
    do('phone_forget')
    assert not pet.phone and not pet.playing
    do('reaction_assign',event='pet',ids=[9,23])
    do('touch',phase='tap')
    advance(20)
    assert pet.visual()[0]==9
    for zone in ('left','right'):
        do('touch',phase='zone',zone=zone)
    assert pet.visual()[0]==23
    do('floor_select',enabled=True)
    reject('motion_arm',local='true')
    reject('motion_play',name='shuffle')
    do('motion_arm',local=True)
    for name in ('wave','sway','heel','bounce','shuffle'):
        do('motion_play',name=name)
        reject('motion_play',name='heel',seconds=-1)
        assert pet.motion==name
        rows=advance(1700 if name=='shuffle' else 440)
        assert max(map(max,rows))>5
        if name=='shuffle':
            assert pet.motion=='rest' and rows[-1]==[0]*8
            assert abs(pet.motion_until-pet.motion_started-M2_SECONDS)<.001
            assert max(abs(a-b) for a,b in zip(rows[500],walk_m2(10.02)))<.001
        do('motion_stop')
        advance(110)
        do('motion_arm',local=True)
    do('motion_play',name='shuffle')
    do('quiet_set',enabled=True)
    assert not pet.leg_armed and pet.motion=='rest'
    reject('motion_arm',local=True)
    do('quiet_set',enabled=False)
    do('motion_arm',local=True)
    do('motion_play',name='sway')
    do('timer_start',seconds=1)
    advance(55)
    assert pet.visual()[0]==28 and not pet.leg_armed and pet.motion=='rest'
    reject('motion_arm',local=True)
    do('alarm_dismiss')
    do('motion_fault',reason='Tilt')
    do('motion_stop')
    assert pet.motion_fault=='Tilt' and pet.visual()[0]==29
    reject('motion_play',name='wave')
    reject('head_pitch',degrees=5)
    do('motion_arm',local=True)
    assert pet.leg_armed and not pet.motion_fault
    for action in ('photo_capture','tracking_set'):
        reject(action)
print(json.dumps(dict(passed=True,faces=faces,samples_per_face=len(samples),step_ms=20,
    checked=['voice states','blink','neck','both arms','tempo','stopwatch','focus','phone transport',
             'tap and stroke','wave','sway','heel','bounce','M2 shuffle','quiet','alarm','fault latch',
             'duration validation','camera unavailable']),indent=2))
