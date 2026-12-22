"""Check the reconstructed skin against measured link transforms."""
from playback import *

cache=generate()
pieces=defaultdict(list)
for (link,color),group in geometry.items():
    for i,part in enumerate(group):
        label=part[0]
        if label in ('Acoustic port','Port shadow','Vent','Rear vent','Smile','Eye','Switch'):
            continue
        key=(link,color,i)
        solid=cache[key] if key in cache else as_solid(part)
        pieces[link].append((label,solid))

pairs=[('pitch','body'),('pitch','yaw')]
for side in ['left','right']:
    h=side+'_hip'
    a=side+'_arm'
    f=side+'_ankle'
    pairs.extend([(a,h),(a,'body'),(a,'pitch'),(h,'body'),(f,h)])
pairs.append(('left_ankle','right_ankle'))
hits={}
checked=0
# Check every 96 ms plus each motion's extremal shoulder, hip and ankle.
idx=set(range(0,len(state),12))
for col in state[:,12:].T:
    idx.update([int(np.argmax(col)),int(np.argmin(col))])
for i in sorted(idx):
    matrices=local(state[i,12:])
    shapes={}
    for link,group in pieces.items():
        shapes[link]=[]
        for name,solid in group:
            p=solid.transform(matrices[link][:3])
            shapes[link].append((name,p,p.bounding_box()))
    for first,second in pairs:
        for name,p,a in shapes[first]:
            for other,q,b in shapes[second]:
                if any(a[j]>=b[j+3] or b[j]>=a[j+3] for j in range(3)):continue
                checked+=1
                volume=(p^q).volume()*.125
                if volume>.01:
                    k=f'{first}/{name} + {second}/{other}'
                    if k not in hits or hits[k][0]<volume:
                        hits[k]=[round(volume,4),rows[i][0]]
window=[i for i,r in enumerate(rows) if 36.12<=r[0]<=39.6]
def height(i,p):
    return .5*(joint('right_arm',state[i,15])@p)[2]
def span(point):
    return [round(x,2) for x in (min(height(i,point) for i in window),max(height(i,point) for i in window))]
peaks=[i for i in window if state[i-1,15]<state[i,15]>=state[i+1,15] and state[i,15]>158]
walk=[r for r in rows if r[1]=='shuffle']
report=dict(samples=len(rows),checked_poses=len(idx),boolean_tests=checked,overlaps_mm3_and_time=hits,
    forward_mm=round((walk[-1][2]-walk[0][2])*1000,2),drift_mm=round((walk[-1][3]-walk[0][3])*1000,2),
    max_tilt_deg=round(float(np.degrees(np.arccos(np.clip(state[:,11],-1,1))).max()),2),
    wave_peak_deg=round(float(np.max(state[:,15])),2),wave_strokes=len(peaks),
    fingertip_mm=span([37,-152,120,1]),palm_mm=span([30,-147,149,1]),eye_line_mm=196.2,
    final_arm_deg=round(float(state[-1,15]),2))
print(json.dumps(report,indent=2))
