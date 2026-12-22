"""Capture the Webots camera and encoders in a single finite run."""
from pathlib import Path
import subprocess,os,shutil,sys,gzip,json
root=Path(__file__).resolve().parent
v=root.parents[1]
out=v/'.work'/('m2-camera'+(sys.argv[1] if len(sys.argv)>1 else ''))
out.mkdir(exist_ok=False)
world=v/'webots/worlds/dizzy_m2.wbt'
env={'M2_CAPTURE':str(out),'M2_ENCODER':shutil.which('ffmpeg')}
assert env['M2_ENCODER']
args=['--batch','--mode=fast','--no-rendering',str(world)]
if sys.platform=='darwin':
    cmd=['/usr/bin/open','-gjWn','-a','/Applications/Webots.app']
    for k,value in env.items():cmd.extend(['--env',f'{k}={value}'])
    cmd+=['--args','--minimize',*args]
else:cmd=[os.getenv('DIZZY_WEBOTS','webots'),*args]
subprocess.run(cmd,env={**os.environ,**env},check=True,timeout=360)
a=json.load(gzip.open(out/'motion.json.gz'))
print('Travel, tilt, fall',a['samples'][4199][2]-a['samples'][49][2],a['max_tilt'],a['fell'])
assert (out/'frames').read_text()=='1360'
assert len(a['samples'])==6800
shutil.copyfile(out/'motion.json.gz',root/'motion.json.gz')
shutil.copyfile(out/'webots.mp4',v/'reports/M2/Webots.mp4')
