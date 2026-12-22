"""Run power cases including expected fault controls. No regulator or BMS certification."""
import json,re,subprocess,tempfile
from pathlib import Path
here=Path(__file__).resolve().parent
safety=(here.parents[1]/'firmware/head/main/safety.hpp').read_text()
threshold=lambda key:float(re.search(r'k'+key+r'BatteryVolts = ([\d.]+)f',safety)[1])
start=threshold('Start')
cutoff=threshold('Min')
rows=[]
def run(name,p,r,leg,upper,expected,force=False,line=.035):
    # Source open circuit is an optimistic pre-arm reading. Also test the low voltage lockout.
    on=int(force or start<=p<=8.50)
    text=(here/'m2.cir').read_text()
    text=re.sub(r'(?m)^\.param .*',f'.param P={p} RPACK={r} UPPER={upper} LEG={leg} ENABLE={on} RLINE={line}',text)
    with tempfile.TemporaryDirectory() as td:
        deck=Path(td)/'model.cir'
        deck.write_text(text)
        proc=subprocess.run(['ngspice','-b',str(deck)],capture_output=True,text=True,check=True)
    values={key:float(val) for key,val in re.findall(r'^(\w+)\s*=\s+(-?\d+\.\d+e[+-]\d+)',proc.stdout,re.M)}
    assert len(values)==9,values
    values['input_peak']=abs(values['input_peak'])
    result='run' if on else 'locked'
    if (values['input_peak']>10 or values['logic_min']<4.75 or max(values['coast_u'],values['coast_f'])>.25
        or (on and (max(leg,upper)>5 or min(values['upper_min'],values['legs_min'])<4.75 or values['battery_min']<cutoff))
        or (not on and max(values['motor_peak'],values['aux_peak'])>.01)):result='reject'
    rows.append(dict(case=name,source=p,ohms=r,leg_A=leg,upper_A=upper,wire_ohms=line,expected=expected,observed=result,**values))
for p in (8.4,8.0,7.8,7.65):
    for r in (.045,.05,.065,.08):
        for leg,upper in [(4,2.46),(3.23,3.23),(2.46,4),(4,4)]:
            run('qualified envelope',p,r,leg,upper,'run')
for p,r in [(7,.11),(6.7,.13),(6.5,.2),(7.34,.05),(7.44,.08),(7.649,.08),(8.55,.05)]:
    run('inhibit before arming',p,r,4,2.46,'locked')
run('previous high impedance pack',7.4,.09,4,2.46,'reject',force=True)
run('hot branch resistance',7.65,.05,4,2.46,'reject',line=.075)
run('imbalanced branch',7.65,.05,5.2,1.26,'reject')
run('aging or high contact resistance',7.65,.115,4,4,'reject')
run('forced depleted source',6.7,.13,4,2.46,'reject',force=True)
# The ADC may over-read. Stress the true input behind a displayed 7.65 V
# at the worst accepted DC path resistance. Force the switch on for this test.
for error in (.025,.050,.075,.100):
    run('start reading high by '+str(error)+' V',start-error,.080,4,4,'run',force=True)
run('unacceptable sensing error',start-.2,.080,4,4,'reject',force=True)
active=[r for r in rows if r['expected']=='run']
summary=dict(matched=sum(r['observed']==r['expected'] for r in rows),total=len(rows),
    enabled=len(active),minima={k:min(r[k] for r in active) for k in ['battery_min','logic_min','legs_min','upper_min']},
    max_A=max(r['input_peak'] for r in active),max_V_150ms_after_disconnect=max(max(r['coast_u'],r['coast_f']) for r in active))
print(json.dumps(dict(summary=summary,rows=rows),indent=2))
assert summary['matched']==len(rows),[r for r in rows if r['expected']!=r['observed']]
