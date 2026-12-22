"""Cross-check revision artifacts before packaging. This never authorizes hardware use."""
from pathlib import Path
import json, subprocess
root=Path(__file__).resolve().parent
reports=root.parents[1]/'reports'
def load(name):
    return json.loads((reports/name).read_text())
motion=load('M2-motion.json')
trials=load('M2/sensitivity.json')
packs=load('M2/battery-trials.json')
assert load('M2/wiring.json')['nets']==44
sense=load('M2/sense.json')
assert sense['corners']==448 and sense['ngspice_V']['above_supply']<.11
assert (reports/'M2/Guide.html').is_file()
assert load('M2/geometry.json')['purchased_ends']==11
assert [r['case'] for r in trials+packs if r['preset']=='light']==['lighter']
fixed=load('M2/fixed-profile.json')
assert len(fixed)==8 and all(r['preset']=='standard' for r in fixed)
print('Fixed preset misses:',[(r['case'],r['forward_mm']) for r in fixed if not r['reached']])
assert len(trials)==8 and len(packs)==6
assert len({(p['case'],p['friction'],p['torque_factor']) for p in packs})==6
assert all(x['reached'] and abs(x['forward_mm']-300)<=5 and x['hold_drift_mm']<=.1 and not x['fell'] and x['peak_tilt']<=38 and x['wave']>=160 for x in trials+packs)
assert abs(motion['course_delta_mm'][0]-trials[0]['forward_mm'])<.001
assert abs(motion['stop_error_mm'])<=.5 and motion['hold_drift_mm']<=.1
assert motion['first_300mm_s']<=33.6 and motion['samples']==6800 and not motion['fell']
peaks=motion['wave_peaks_deg_fingertip_palm_eye_mm']
assert len(peaks)==3 and all(finger>palm>=eye and angle>=160 for angle,finger,palm,eye in peaks)
assert abs(motion['end_right_arm_deg'])<.1
for phase in ('sway','heel','bounce'):
    assert max(motion['phases'][phase]['peak_degrees'].values())>5
geometry=load('M2/geometry.json')
assert not geometry['invalid'] and not geometry['failures'] and geometry['tests']['actual_head']==680
assembly=json.loads((root/'output/assembly.json').read_text())
assert {x['name'] for x in assembly['parts']}=={p.stem for p in (root/'output/STL').glob('*.stl')}
assert len(assembly['parts'])==geometry['prints']==52 and len(assembly['hardware'])==geometry['envelopes']==34
reopened=load('M2-reopen.json')
assert reopened['FCStd']==reopened['M2_with_envelopes']['count']==86
assert reopened['Dizzy_M2']['count']==52
assert not any(reopened[k]['invalid'] for k in ('Dizzy_M2','M2_with_envelopes'))
pack=next(x for x in assembly['hardware'] if x['name']=='Pack')
assert pack['grams']==92 and pack['size']==[37.5,69,19.5]
power=load('M2/power.json')
assert power['summary']['matched']==len(power['rows'])==81
assert all(r['expected']==r['observed'] for r in power['rows'])
live=load('M2/wokwi-live.json')
assert live['completed'] and live['matched']==33 and live['serial_in_order']==load('M2/controls.json')['serial_in_order']
stop=load('M2/stop-only.json')
assert not stop['fell'] and abs(stop['forward_mm']-300)<.5 and max(stop['xyz_hold_range_mm'])<.1
fit=load('M2/display-fit.json')
assert fit['checks']==75 and fit['max_overlap_mm3']<.01 and fit['full_face_conservative_angle_deg']>55
assert load('M2/display.json')['maximum_radius_mm']<21.88
for mode in ('offline','server'):
    run=load('M2/studio-'+mode+'.json')
    assert run['pass'] and run['distinct']==30 and not run['errors']
faces=load('M2/studio-checks.json')
assert faces['passed'] and len(faces['faces'])==30 and all(f['max_radius_px']<233 for f in faces['faces'])
assert (reports/'M2/Dizzy-Studio.html').stat().st_size>1000000
assert all(r['test']=='PASS' for r in load('M2/panel-demo.json')) and len(load('M2/panel-demo.json'))==6
assert all(load('M2/panel-'+k+'.json')['test']=='PASS' for k in ('browser','bridge'))
for name,n,duration in [('Walk-30cm',1360,54.4),('Webots',1360,54.4),('Dizzy-M2',1632,54.4),('Expressions',1440,48),('Complete',3072,102.4)]:
    data=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-count_frames',
        '-show_entries','stream=duration,nb_read_frames','-of','json',str(reports/'M2'/(name+'.mp4'))])
    video=json.loads(data)['streams'][0]
    assert int(video['nb_read_frames'])==n and abs(float(video['duration'])-duration)<.001
print('M2 evidence consistent. 14 motion trials plus walk-only, 33 controls, 81 power outcomes, geometry, 30 faces and five movies. Physical tests pending.')
