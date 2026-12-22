"""Run stated load cases. No converter loop, thermal or BMS behavior is inferred."""
from pathlib import Path
import json
import re
import subprocess
import tempfile

ROOT=Path(__file__).parent
template=(ROOT/'battery.cir').read_text()
CASES=[('fresh',8.4,.06,5),('nominal',7.4,.09,5),('low charge',7.0,.11,5),
       ('aged pack',7.0,.25,5),('undercharged pack',6.7,.13,5),
       ('open motor supply after cut',7.4,.09,5),
       ('6.46 A hypothetical motor overload',7.4,.09,7)]
report=[]
with tempfile.TemporaryDirectory() as folder:
    for name,voltage,source,cap in CASES:
        content=template.replace('.param P=7.4 RPACK=.09 RMOTOR=.030 RLOGIC=.045 LIM=5',
            f'.param P={voltage} RPACK={source} RMOTOR=.030 RLOGIC=.045 LIM={cap}')
        # Sensitivity only. Remove the 5 A clamp for an ideal higher-rated
        # source and add 1.66 A to the previous pulse as a stress margin.
        overload = cap>5
        if overload:
            content=content.replace('.3001 4.8 .316 4.8','.3001 6.46 .316 6.46')
        # The original source sinks current when set to 0 V. Also test a high
        # impedance output with only a hypothetical 1k discharge path.
        open_cut=name=='open motor supply after cut'
        if open_cut:
            content=content.replace('V=V(cut)*min', 'V=min').replace('Rmotor srcM rail', '''
Scut srcM disconnected cut 0 isolate
.model isolate sw(Ron=0.0001 Roff=1e9 Vt=0.5 Vh=0.01)
Rbleed rail 0 1k
Rmotor disconnected rail''')
        path=Path(folder)/'power.cir';path.write_text(content)
        run=subprocess.run(['ngspice','-b',str(path)],capture_output=True,text=True,check=True)
        data={key:float(value) for key,value in re.findall(
            r'^(board_min|motor_min|battery_min|input_max|after_cut)\s*=\s*([\d.e+-]+)',run.stdout,re.M)}
        assert len(data)==5,run.stdout
        data['input_max']=abs(data['input_max'])
        voltage_ok=data['board_min']>=4.75 and data['motor_min']>=4.75
        expected=overload or open_cut or name in ('fresh','nominal','low charge')
        # A transient below the firmware threshold can occur even with regulated rails.
        battery_ok=data['battery_min']>=6.8
        matches=voltage_ok==expected and battery_ok==(open_cut or name in ('fresh','nominal'))
        discharge_matches=data['after_cut']>4.75 if open_cut else data['after_cut']<.02
        report.append({'case':name,'test':('PASS' if matches and discharge_matches else 'FAIL'),
            'within_candidate_5A':not overload,'rails_in_bounds':voltage_ok,'above_motor_cutoff':battery_ok,**data})
print(json.dumps(report,indent=2))
raise SystemExit(any(row['test']=='FAIL' for row in report))
