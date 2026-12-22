"""Webots full sequences at nearby operating points, recording the nominal Webots camera once."""
import shutil,json,sys,subprocess,os,tempfile,re
from pathlib import Path
v=Path(__file__).resolve().parents[2]
nom=v/'webots/worlds/dizzy_m2.wbt'
cases=[('repeat',.78,1,1),('less grip',.72,1,1),('more grip',.84,1,1),
       ('lighter',.78,.95,1),('heavier',.78,1.05,1),('torque loss',.78,1,.90),
       ('combined',.72,1.05,.9),('repeat 2',.78,1,1)]
fixed='--fixed' in sys.argv
if fixed:sys.argv.remove('--fixed')
pilot='--pilot' in sys.argv
if pilot:sys.argv.remove('--pilot')
battery=sys.argv[1:]==['--battery']
search=len(sys.argv)>1 and not battery
if search and pilot:cases=cases[:1]
if battery:
    cases=[(str(g)+' g pack',mu,1,tq) for g in (89,95) for mu,tq in [(.78,1),(.84,1),(.78,.9)]]
def variant(mu,mass,torque,source):
    s=source.read_text().replace('coulombFriction [ 0.78 ]',f'coulombFriction [ {mu} ]')
    if mass!=1:
        s=re.sub(r'mass ([.\d]+)',lambda m:'mass '+str(float(m[1])*mass),s)
        def scale(m):
            return 'inertiaMatrix [ '+re.sub(r'-?[\d.]+(?:e[+-]?\d+)?',lambda t:str(float(t[0])*mass),m[1])+' ]'
        s=re.sub(r'inertiaMatrix \[ ([^\]]+) \]',scale,s)
    if torque!=1:
        s=re.sub(r'maxTorque ([.\d]+)',lambda m:'maxTorque '+str(float(m[1])*torque),s)
    return s
with tempfile.TemporaryDirectory(prefix='m2suite-') as td:
    folder=Path(td)
    paths=[]
    try:
        for i,(title,mu,load,tq) in enumerate(cases):
            p=nom.with_name(f'{folder.name}-{i}.wbt')
            source=nom
            if battery:
                grams=title.split()[0]
                source=folder/(grams+'.wbt')
                if not source.exists():
                    subprocess.run([sys.executable,str(Path(__file__).with_name('dynamics.py')),'--pack-test',grams,str(source)],check=True)
            scene=variant(mu,load,tq,source)
            if battery or pilot or fixed:scene=scene.replace('controller "m2_camera"','controller "<none>"')
            if search:
                scene=scene.replace('controller "dizzy_m2"','controller "m2_trials"').replace('controller "m2_camera"','controller "<none>"')
            p.write_text(scene)
            paths.append(p)
        (folder/'worlds.json').write_text(json.dumps(list(map(str,paths))))
        profiles=['light' if title=='lighter' and not fixed else 'standard' for title,*_ in cases]
        (folder/'profiles.json').write_text(json.dumps(profiles))
        if search:
            name="M2_BATCH"
            batch=json.loads(Path(sys.argv[1]).read_text())
            (folder/'matrix.json').write_text(json.dumps([list(map(str,paths)),batch]))
        else:name="M2_SUITE"
        args=['--batch','--mode=fast','--no-rendering',str(paths[0])]
        cmd=['/usr/bin/open','-gjWn','-a','/Applications/Webots.app','--env',f'{name}={folder}',
            '--args','--minimize',*args] if sys.platform=='darwin' else ['webots',*args]
        encoder=shutil.which('ffmpeg')
        if sys.platform=='darwin' and encoder:cmd[4:4]=['--env',f'M2_ENCODER={encoder}']
        subprocess.run(cmd,env={**os.environ,name:td,'M2_ENCODER':encoder or ''},timeout=600,check=True)
        if search:
            grid=[[json.loads(l) for l in (folder/f'{i}.json').read_text().splitlines()] for i in range(len(paths))]
            Path(sys.argv[1]+'.results').write_text(json.dumps(list(zip(batch,*grid))))
            sys.exit(0)
        recorded=(folder/'frames').exists() and (folder/'frames').read_text()=='1360'
        if recorded and not battery:
            shutil.copyfile(folder/'take.json.gz',v/'cad/m2/motion.json.gz')
            shutil.copyfile(folder/'webots.mp4',v/'reports/M2/Webots.mp4')
        elif (folder/'camera-error').exists():print((folder/'camera-error').read_text())
        results=[]
        for i,(title,mu,load,tq) in enumerate(cases):
            x=json.loads((folder/f'{i}.json').read_text())
            x.update(preset=profiles[i],stop_error_mm=round(x['forward_mm']-300,3),crossed_300=x['forward_mm']>=300,case=title,friction=mu,mass_factor=load,torque_factor=tq,
                     reached=not x['fell'] and abs(x['forward_mm']-300)<=5 and x['hold_drift_mm']<=.1 and x['wave']>=160)
            print(x)
            results.append(x)
        report=v/'reports/M2'/('battery-trials.json' if battery else 'sensitivity.json')
        if fixed:report=v/'reports/M2/fixed-profile.json'
        if pilot:report=v/".work/m5"/report.name
        report.write_text(json.dumps(results,indent=2)+'\n')
        if pilot:sys.exit(0)
        if not battery and not fixed and not recorded:
            raise RuntimeError('Incomplete Webots camera capture. Do not reuse an old recording.')
        if not all(case['reached'] for case in results):
            raise RuntimeError(f'M2 failed a motion trial. See {report.name}.')
    finally:
        for p in paths:
            p.unlink(missing_ok=True)
            p.with_name('.'+p.stem+'.wbproj').unlink(missing_ok=True)
