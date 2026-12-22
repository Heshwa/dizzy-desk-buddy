"""Check actual V2 desktop dispatch and native wave at three tempos."""
import tempfile
from pathlib import Path
from v2.app.pet import Pet, DeviceError
from v2.app.voice import shortcut
from v2.app.native import pose


def blocked(robot):
    try:
        robot.execute('motion_play',{'name':'wave'})
    except DeviceError:
        return
    raise AssertionError('Blocked motion accepted')


with tempfile.TemporaryDirectory() as folder:
    clock=[1000.]
    robot=Pet('standalone',Path(folder)/'test.json',motion_now=lambda:clock[0])
    for bpm in (60,100,130):
        robot.settings['tempo']=bpm
        action, args, _ = shortcut('Wave your hand!')
        robot.execute(action,args)
        samples=[]
        for step in range(451):
            robot.tick()
            samples.append(robot.status()['angles'][3])
            assert abs(robot.angles[2]) < .01
            assert abs(samples[-1]-pose('wave',step*.02,bpm)[3])<.05
            clock[0]+=.02
        assert sum(a<b>=c and b>160 for a,b,c in zip(samples,samples[1:],samples[2:]))==3
        assert max(samples)<=164 and samples[-1]==0 and robot.motion=='rest'
        print(f'PASS {bpm} BPM, three peaks at {max(samples)} degrees, returned to rest')
    for index,side in enumerate(('left','right')):
        robot.execute('arm_lift',{'side':side})
        peak=0
        for step in range(351):
            clock[0]+=.02
            robot.tick()
            peak=max(peak,robot.angles[index+2])
        assert peak==160 and robot.angles[index+2]==0
    robot.execute('arms_pose',{'pose':'wave'})
    assert robot.motion=='wave'
    robot.execute('motion_fault',{'reason':'test'})
    blocked(robot)
    robot.execute('motion_stop',{})
    robot.settings['quiet']=True
    blocked(robot)
    print('PASS both lifts, gesture dispatch, fault and quiet lockout')
