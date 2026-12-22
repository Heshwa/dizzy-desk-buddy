"""Check the proposed isolated battery sense path against component bounds."""
import itertools,json,subprocess,tempfile,re
from pathlib import Path

# Conservative signed +/-2uA leak and extra ADC input load. Analog switch has
# 0..4.5 ohms series resistance. Resistor values include +/-0.1 percent.
rows=[]
for v in [6.3,6.8,7.44,7.65,7.8,8.4,8.5]:
    errors=[]
    for a,b,c,r,i,load in itertools.product(*([[.999,1.001]]*3),[0,4.5],[-2e-6,2e-6],[5e6,1e12]):
        hi,lo=2940*a,1000*b
        th=hi*lo/(hi+lo)+r
        out=(v*lo/(hi+lo)+th*i)/(1+th/(49900*c)+th/load)
        errors.append(out*4-v)
    assert max(map(abs,errors))<.025
    rows.append(dict(input_V=v,low_error_mV=round(min(errors)*1000,3),high_error_mV=round(max(errors)*1000,3)))
off=2e-6*49900*1.001
assert off<.11
deck="""* Battery divider remains live during logic loss. Simulate the two nodes separately.
Vbat input 0 8.5
R1 input div 2940
R2 div 0 1k
C1 div 0 100n
R3 adc 0 49.9k
C2 adc 0 50p
Vdd vdd 0 PWL(0 0 .05 0 .055 3.3 .8 3.3 .805 0)
* Idealised delayed power-good signal, off at 3 V on a falling rail.
Vok en 0 PWL(0 0 .4 0 .400001 3.3 .80045 3.3 .800451 0)
.model gate sw(Ron=4.5 Roff=1e10 Vt=1.5 Vh=.01)
S1 div adc en 0 gate
Ileak 0 adc 2u
Bmargin excursion 0 V=V(adc)-V(vdd)
.tran 20u .88
.meas tran off_max MAX V(adc) from=0 to=.05
.meas tran above_supply MAX V(excursion)
.meas tran live FIND V(adc) at=.75
.meas tran after FIND V(adc) at=.86
.end
"""
with tempfile.TemporaryDirectory() as work:
    p=Path(work)/'sense.cir'
    p.write_text(deck)
    log=subprocess.check_output(['ngspice','-b',str(p)],text=True)
actual={k:float(v) for k,v in re.findall(r'^(off_max|above_supply|live|after)\s*=\s*([-0-9.e+]+)',log,re.M)}
assert max(actual['off_max'],actual['above_supply'],actual['after'])<.11
assert abs(4*actual['live']-8.5)<.025
print(json.dumps(dict(corners=7*64,range=rows,off_bound_V=off,ngspice_V=actual,
    scope='Ideal switch timing, 5 ms supply ramps and 50 pF at A0. Excludes ADC gain, abrupt brownouts, PCB, pack, leakage outside model, pickup and regulator response. Scope full power sequence and calibrate.'),indent=2))
