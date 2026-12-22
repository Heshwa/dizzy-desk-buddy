"""Record the independent walk-only Webots mode with an extended stationary interval."""
from pathlib import Path
import tempfile,sys,os,subprocess,shutil,json,gzip
v=Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory(prefix='stop-m2-') as td:
    env=dict(M2_CAPTURE=td,DIZZY_STOP_ONLY='1',M2_ENCODER=shutil.which('ffmpeg'))
    args=['--batch','--mode=fast','--no-rendering',str(v/'webots/worlds/dizzy_m2.wbt')]
    cmd=['webots',*args]
    if sys.platform=='darwin':
        cmd=['/usr/bin/open','-gjWn','-a','/Applications/Webots.app']
        for name,value in env.items():cmd.extend(['--env',name+'='+value])
        cmd+=['--args','--minimize',*args]
    subprocess.run(cmd,env={**os.environ,**env},check=True,timeout=300)
    tmp=Path(td)
    data=json.load(gzip.open(tmp/'motion.json.gz'))
    s=data['samples']
    assert not data['fell'] and len(s)==6800 and (tmp/'frames').read_text()=='1360'
    assert all(row[1]=='rest' for row in s[2874:])
    net=[round(1000*(s[-1][i]-s[49][i]),5) for i in (2,3)]
    drift=[round(1000*(max(row[i] for row in s[2874:])-min(row[i] for row in s[2874:])),5) for i in (2,3,4)]
    result=dict(forward_mm=net[0],side_mm=net[1],peak_tilt_deg=data['max_tilt'],fell=data['fell'],
                hold_s=[23,54.4],xyz_hold_range_mm=drift,frames=1360)
    print(result)
    assert abs(net[0]-300)<.5 and max(drift)<.1
    shutil.copyfile(tmp/'webots.mp4',v/'reports/M2/Walk-30cm.mp4')
    (v/'reports/M2/stop-only.json').write_text(json.dumps(result,indent=2)+'\n')
