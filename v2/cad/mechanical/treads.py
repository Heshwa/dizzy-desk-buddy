"""Run complete M1 takes in a single minimized Webots batch. Scratch files only."""
import json,subprocess,sys,tempfile,os,gzip
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
v2=root.parents[1]
scratch=v2/'.work/m1-treads'
scratch.mkdir(exist_ok=True,parents=True)
cases=[(56,34,6,4),(56,28,7,4),(56,22,8,4),(42,24,8,4),(42,34,8,4),(62,36,5,3),(40,18,10,0),(50,30,10,0),(62,26,10,-1),(42,38,7,-3),(36,28,12,0),(58,16,7,4)]
# Generate into scratch by substituting only destinations and pad inputs.
source=(root/'dynamics.py').read_text()
src=source.replace("world=v2/'webots/worlds/dizzy_m1.wbt'","world=target").replace('padfile=root','padfile=scratch').replace("v2/'reports/M1-loads.json'","scratch/'loads.json'")
controller=v2/'webots/worlds'
with tempfile.TemporaryDirectory(prefix='dizzy-tread-') as td:
    tmp=Path(td)
    trials=[]
    for i,(length,width,depth,x) in enumerate(cases):
        cfg=dict(size=[length,width,depth],x=x,density_kg_m3=550)
        (scratch/'tread.json').write_text(json.dumps(cfg))
        target=controller/f'm1_trial_{tmp.name}_{i}.wbt'
        exec(compile(src,'dynamics.py','exec'),dict(__file__=str(root/'dynamics.py'),scratch=scratch,target=target))
        trials.append(dict(world=str(target),mode='performance',pad=cfg))
    (tmp/'trials.json').write_text(json.dumps(trials))
    args=['--batch','--mode=fast','--no-rendering',trials[0]['world']]
    cmd=['/usr/bin/open','-gjWn','-a','/Applications/Webots.app','--env',f'DIZZY_V2_SWEEP={td}',
         '--args','--minimize',*args] if sys.platform=='darwin' else ['webots',*args]
    try:
        subprocess.run(cmd,env=dict(os.environ,DIZZY_V2_SWEEP=td),timeout=360,check=True)
        summary=[]
        for i,trial in enumerate(trials):
            result=json.loads((tmp/f'{i}.json').read_text())
            with gzip.open(scratch/f'{i}.json.gz','wt') as f: json.dump(result,f,separators=(',',':'))
            a=np.array([r[2:] for r in result['samples'] if r[1]=='shuffle'])
            row=dict(id=i,pad=trial['pad'],fell=result['fell'],tilt=round(result['max_tilt'],2),
                     travel_mm=np.round((a[-1,:3]-a[0,:3])*1000,2).tolist(),
                     yaw_deg=round(float(np.degrees(np.arctan2(a[-1,6],a[-1,3]))),2),
                     ankle_deg=round(float(abs(a[:,-2:]).max()),2))
            print(row,flush=True)
            summary.append(row)
        (v2/'reports/M1-treads.json').write_text(json.dumps(summary,indent=2)+'\n')
    finally:
        for trial in trials:
            w=Path(trial['world'])
            w.unlink(missing_ok=True)
            w.with_name('.'+w.stem+'.wbproj').unlink(missing_ok=True)
