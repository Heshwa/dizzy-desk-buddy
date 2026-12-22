"""Sample the 31261 or uncased 31262 stack and clearance to side-facing parts."""
import json, math
from audit import here,items,groups,data
spec={p['name']:p for p in data['hardware']}
assert spec['AMOLED_31261']['size']==[10.4,48.96,48.96]
board=['AMOLED_31261','H2_plug','USB_C']
near={name:g for name,g in groups['pitch'].items() if name not in board}
worst=0
n=0
for dx in [-.1,0,.1]:
    for angle in range(0,360,15):
        for r in [0,.12]:
            if not r and angle:continue
            offset=(dx,r*math.cos(math.radians(angle)),r*math.sin(math.radians(angle)))
            for name in board:
                part=items[name].translate(offset)
                for k,g in near.items():
                    if not part.bounding_box()[3]>=g.bounding_box()[0]:continue
                    intersection=(part^g).volume()
                    assert intersection<.01,(name,k,offset,intersection)
                    worst=max(worst,intersection)
            n+=1

# Retainer holes are 2.30 mm for M2. Axial clearance depends on the actual standoff.
assert .12<(2.30-2)/2
# 46.6 mm mask. Include aim error and 0.10 mm axial shift away from front.
# Check nominal active diameter plus the larger dimension on the vendor drawing.
visibility=[]
for d in [43.76,44.16]:
    for a in [0,20,25,30,45,60]:
        margin=(46.6-d)/2-.12-(49.98-49+.10)*math.tan(math.radians(a))
        visibility.append(dict(diameter_mm=d,view_angle_deg=a,margin_mm=round(margin,3),full_disc=margin>=0))
        if a<=20:assert margin>0
faces=json.loads((here.parents[1]/'reports/M2/studio-checks.json').read_text())
art_radius=max(x['max_radius_px'] for x in faces['faces'])*44.16/466
angle_limit=math.degrees(math.atan((23.3-.12-art_radius)/1.08))
assert angle_limit>55
print(json.dumps(dict(supported=['31261','31262 after removing case, subject to bare stack confirmation'],
 full_face_conservative_angle_deg=round(angle_limit,1),checks=n,radial_offset_mm=.12,axial_offset_mm=.10,max_overlap_mm3=worst,screen=visibility,
 scope='Static envelopes. Analytical aperture bound excludes optical layers, print error, leads and plug insertion. Service USB with board removed.'),indent=2))
