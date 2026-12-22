"""Replay M1 Webots encoders and base transforms without editing the motion."""
from view import *
rows=json.load(gzip.open(root/'motion.json.gz'))
raw=rows.pop('samples')
state=np.array([r[2:] for r in raw])
assert len(state)==5350 and np.isfinite(state).all()
rows['samples']=len(raw)
rows['phases']={}
for name in ['shuffle','sway','heel','bounce','wave']:
    a=state[[r[1]==name for r in raw]]
    rows['phases'][name]=dict(delta_mm=((a[-1,:3]-a[0,:3])*1000).round(2).tolist(),
        peak_degrees=dict(zip(channels,np.abs(a[:,12:]).max(axis=0).round(3).tolist())))
def pose_at(t):
    i=np.clip(t/.008-1,0,len(state)-1.0001)
    frac=i-int(i)
    a=state[int(i)]*(1-frac)+frac*state[int(i)+1]
    u,_,v=np.linalg.svd(a[3:12].reshape(3,3))
    base=np.eye(4)
    base[:3,:3]=u@v
    base[:3,3]=a[:3]*1000/.7-base[:3,:3]@pivots['body']
    return base@poses(a[12:])
# Check actual extremum of the hand mesh and the display eye centres in the torso frame.
hand=trimesh.load_mesh(root/'output/STL/right_hand.stl').vertices
wave=state[[r[1]=='wave' for r in raw]]
measure=[]
for a in wave:
    tr=poses(a[12:])
    arm=tr[names.index('right_arm')]
    head=tr[names.index('pitch')]
    finger=np.max(hand@arm[2,:3]+arm[2,3]*.7)
    palm=arm[2,:3]@[16,-103,103]+arm[2,3]*.7
    eye=head[2,:3]@[49.25,0,276]+head[2,3]*.7
    measure.append((a[15],finger,palm,eye))
peaks=[v for i,v in enumerate(measure[1:-1],1) if v[0]>155 and measure[i-1][0]<v[0]>=measure[i+1][0]]
rows['wave_peaks_deg_fingertip_palm_eye_mm']=np.round(peaks,2).tolist()
rows['end_right_arm_deg']=float(state[-1,15])
print(json.dumps(rows,indent=2))
(root.parents[1]/'reports/M1-motion.json').write_text(json.dumps(rows,indent=2)+'\n')
if '--film' in sys.argv:
    geometry()
    def cam(t):
        def ramp(a,b):
            u=np.clip((t-a)/(b-a),0,1)
            return u*u*(3-2*u)
        az=-28-30*ramp(0,7)+30*ramp(14,22)+50*ramp(22,32)+8*ramp(33,37)-24*ramp(39,43)
        follow=state[max(0,int((t-.67)/.008)):int((t+.67)/.008),:2].mean(axis=0)*1000/.7
        return [*follow,233,az,11-4*ramp(28,36),912-81*ramp(20,35),t,0]
    np.stack([frame(pose_at(i/30),cam(i/30)) for i in range(1284)]).tofile(out/'motion')
    t=float(raw[int(np.argmax(state[:,15]))][0])
    def still(t,az):
        m=pose_at(t)
        return frame(m,[*m[0,:2,3],235,az,10,545,0,0])
    np.stack([still(.64,-28),still(t,29)]).tofile(out/'portraits')
