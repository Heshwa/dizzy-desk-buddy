"""Run independent Webots check cases and report their measured outputs."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parent
cmd=os.getenv('DIZZY_WEBOTS','/Applications/Webots.app/Contents/MacOS/webots')
worlds=[Path(arg).resolve() for arg in sys.argv[1:]] or [ROOT/'worlds/dizzy_v2.wbt']
modes=('shuffle','sway','heel','bounce','limits','wave')
trials=[{'mode':mode,'world':str(world)} for world in worlds for mode in modes]
results={world.stem:{} for world in worlds}
with tempfile.TemporaryDirectory(prefix='dizzy-gait-') as folder:
    directory=Path(folder)
    (directory/'trials.json').write_text(json.dumps(trials))
    args=['--batch','--mode=fast','--no-rendering',str(worlds[0])]
    env={**os.environ,'DIZZY_V2_SWEEP':folder}
    command=[cmd,*args]
    if sys.platform=='darwin' and cmd.endswith('.app/Contents/MacOS/webots'):
        app=Path(cmd).parents[2]
        command=['/usr/bin/open','-gjWn','-a',str(app),'--env',f'DIZZY_V2_SWEEP={folder}',
                 '--args','--minimize',*args]
    run=subprocess.run(command,env=env,capture_output=True,text=True,timeout=100*len(trials))
    for index,case in enumerate(trials):
        mode=case['mode']
        path=directory/f'{index}.json'
        if not path.exists():
            raise RuntimeError(f"Missing result for {case}: {run.stderr[-1000:]} {run.stdout[-500:]}")
        output=results[Path(case['world']).stem]
        trial=json.loads(path.read_text())
        trial.pop('samples',None)
        peaks=trial['observed_peak_joint_deg']
        low,high=trial['observed_min_joint_deg'],trial['observed_max_joint_deg']
        if mode=='shuffle':
            reached=trial['forward']>=.30 and peaks[4]>=5
        elif mode=='wave':
            reached=(159 <= high[3] <= 165 and trial['idle_arm_excursion_deg'] < 2
                     and trial['strokes']==3 and abs(trial['returned_deg'])<2
                     and trial['reach_palm_z_mm'][0]>=248 and trial['reach_palm_z_mm'][1]>=258)
        elif mode=='limits':
            reached=low[0]<=-43 and high[0]>=43 and low[1]<=-18 and high[1]>=23 and min(peaks[2:4])>=155 and low[0]>=-45.8 and high[0]<=45.8 and low[1]>=-20.8 and high[1]<=25.8
        else:
            reached=peaks[2]>=8 and peaks[6]>=3
        trial['pass']=not trial['fell'] and reached
        output[mode]=trial
print(json.dumps(results if len(worlds)>1 else output,indent=2))
sys.exit(any(not trial['pass'] for group in results.values() for trial in group.values()))
