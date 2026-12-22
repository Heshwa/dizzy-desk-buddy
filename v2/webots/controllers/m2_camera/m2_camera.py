"""Raw Webots camera frames, lossless timing. No synthetic replacement of robot or floor."""
from controller import Supervisor
from pathlib import Path
import subprocess,os,math,traceback
r=Supervisor()
target=os.getenv('M2_CAPTURE')
if os.getenv('M2_SUITE') and os.getenv('M2_ENCODER'):
    folder=Path(os.environ['M2_SUITE'])
    if not (folder/'0.json').exists():target=str(folder)
if not target:
    while r.step(40)!=-1:pass
    raise SystemExit
root=Path(target)
cam=r.getDevice('inspection')
cam.enable(40)
eye=r.getSelf()
xyz=eye.getField('translation')
rot=eye.getField('rotation')
def move(t):
    def ramp(start,end):
        u=min(1,max(0,(t-start)/(end-start)))
        return u*u*(3-2*u)
    # Fixed view across the measured course, then orbit for the gestures.
    f=ramp(32,37.8)
    g=ramp(37.8,46.3)
    a=math.radians(-63+32*f+54*g)
    d=.914-.116*f-.06*g
    xyz.setSFVec3f([.15+.15*f+d*math.cos(a),d*math.sin(a),.17+d*.1768])
    rot.setSFRotation([0,0,1,a+math.pi])
try:
    with (root/'encoder.log').open('w') as log:
        enc=subprocess.Popen([os.environ['M2_ENCODER'],'-loglevel','error','-y','-f','rawvideo',
           '-pixel_format','bgra','-framerate','25','-video_size',f'{cam.getWidth()}x{cam.getHeight()}',
           '-i','-','-c:v','libx264','-threads','3','-crf','16','-preset','veryfast','-pix_fmt','yuv420p',
           '-movflags','+faststart',str(root/'webots.mp4')],stdin=subprocess.PIPE,stderr=log)
        for i in range(1360):
            move(i*.04)
            if r.step(40)<0:break
            image=cam.getImage()
            if i in [0,50,250,850,1235]:(root/f'frame-{i}.bgra').write_bytes(image)
            enc.stdin.write(image)
        enc.stdin.close()
        assert enc.wait()==0
        (root/'frames').write_text(str(i+1))
except Exception:
    (root/'camera-error').write_text(traceback.format_exc())
while r.step(40)!=-1:pass
