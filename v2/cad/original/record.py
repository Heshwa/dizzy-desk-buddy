"""Capture the root transform and eight joint encoders in a single Webots run."""
import json,os,subprocess,tempfile,sys
from pathlib import Path
import numpy as np
import gzip

HERE=Path(__file__).resolve().parent
world=HERE.parents[1]/'webots/worlds/dizzy_original.wbt'
with tempfile.TemporaryDirectory(prefix='dizzy-motion-') as td:
    tmp=Path(td)
    (tmp/'trials.json').write_text(json.dumps([dict(world=str(world),mode='performance')]))
    args=['--batch','--mode=fast','--no-rendering',str(world)]
    if sys.platform=='darwin':
        cmd=['/usr/bin/open','-gjWn','-a','/Applications/Webots.app','--env',f'DIZZY_V2_SWEEP={td}',
             '--args','--minimize',*args]
    else:
        cmd=[os.getenv('DIZZY_WEBOTS','webots'),*args]
    subprocess.run(cmd,env=dict(os.environ,DIZZY_V2_SWEEP=td),timeout=120,check=True)
    data=json.loads((tmp/'0.json').read_text())
with gzip.open(HERE/'motion.json.gz','wt') as f:
    json.dump(data,f,separators=(',',':'))
a=data.pop('samples')
for name in ['shuffle','sway','heel','bounce','wave','rest']:
    rows=np.array([r[2:] for r in a if r[1]==name])
    print(name,len(rows),'travel',np.round((rows[-1,:3]-rows[0,:3])*1000,1),
          'max',np.round(abs(rows[:,12:]).max(axis=0),1),'yaw',round(np.degrees(np.arctan2(rows[-1,6],rows[-1,3])),2))
print(data)
if data['fell']: sys.exit(1)
