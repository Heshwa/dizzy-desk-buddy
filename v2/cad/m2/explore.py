"""Run multiple screening trials in one background process. Always confirm from cold start."""
from pathlib import Path
import subprocess,os,sys,random,json
v=Path(__file__).resolve().parents[2]
run=v/'.work'/sys.argv[1]
run.mkdir(exist_ok=False)
world=v/'webots/worlds'/('dizzy_'+sys.argv[2]+'.wbt')
tmp=world.with_name('gait_'+run.name+'.wbt')
tmp.write_text(world.read_text().replace('controller "dizzy_m2"' if sys.argv[2]=="m2" else 'controller "dizzy_v2"','controller "m2_trials"'))
random.seed(287)
cases=[[100,12.5,1.35,15,9,0,0,0,0,4]]*2
for speed in (100,120,80,65):
    for phase in [0,.5,1,1.5,2,2.5,3,3.5,4,4.5,5,5.5,6]:
        cases.append([speed,12,phase,16,7,0,0,0,0,4])
for i in range(140):
    cases.append([random.randrange(65,131,5),random.choice([9,11,12,13]),round(random.random()*6.28,2),
        random.choice([10,14,16]),random.choice([2,6,10,14,16]),random.choice([-2,0,2]),random.choice([-1,0,1]),0,random.choice([0,0,8,16]),4])
if len(sys.argv)>3:
    cases=json.loads(Path(sys.argv[3]).read_text())
(run/'a.in').write_text(json.dumps(cases))
try:
    subprocess.run(['/usr/bin/open','-gjWn','-a','/Applications/Webots.app','--env',f'M2_BATCH={run}','--args',
        '--minimize','--batch','--mode=fast','--no-rendering',str(tmp)],check=True)
finally:
    tmp.unlink(missing_ok=True)
    tmp.with_name('.'+tmp.stem+'.wbproj').unlink(missing_ok=True)
