"""Run the live Wokwi fixture locally. Only sanitized serial evidence leaves the process."""
from pathlib import Path
import os, json, subprocess, shutil, re, sys
v=Path(__file__).resolve().parents[1]
cli=os.getenv('WOKWI_CLI') or shutil.which('wokwi-cli') or str(v/'.work/wokwi-cli')
env=os.environ.copy()
if not env.get('WOKWI_CLI_TOKEN') and (v.parent/'wokwi-token').is_file():
    env['WOKWI_CLI_TOKEN']=(v.parent/'wokwi-token').read_text().strip()
fixture=v/'hardware/wokwi'
want=re.findall(r'wait-serial: "([^"]+)"',(fixture/'controls.yaml').read_text())
version=subprocess.check_output([cli,'--version'],text=True).split()[0]
print('Starting Wokwi. Waiting for the button sequence and 30-second voice timeout…',flush=True)
result=subprocess.run([cli,str(fixture),'--timeout','65000','--scenario','controls.yaml'],
                       env=env,capture_output=True,text=True,timeout=165)
log=result.stdout
if env.get('WOKWI_CLI_TOKEN'):
    log=log.replace(env['WOKWI_CLI_TOKEN'],'[redacted]')
events=[s.strip() for s in log.splitlines() if any(i in s for i in ['IO ','OE=','ARM','fixture','PET ','LOCKOUT','STOP after']) and len(s)<140]
events=[line for line in events if 'Expected text matched' not in line]
log='\n'.join(events)
pos=0
for item in want:
    index=log.find(item,pos)
    if index<0:
        print('Missing',item,'Exit',result.returncode)
        sys.exit(1)
    pos=index+len(item)
    print(item,flush=True)
if result.returncode or len(want)!=33:
    sys.exit('Simulation did not finish successfully')
report=dict(cli=version,timeout_ms=65000,scenario='controls.yaml',matched=len(want),serial_in_order=want,completed=True,adc_volts=[7.8,7.44,6.3],events=events)
if '--record' in sys.argv:
    (v/'reports/M2/wokwi-live.json').write_text(json.dumps(report,indent=2)+'\n')
print('Passed all',len(want),'ordered Wokwi checks.')
