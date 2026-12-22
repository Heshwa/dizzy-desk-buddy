"""Stress repeat with a 9 A ceiling. Generic model, no device qualification."""
from pathlib import Path
import json, re, subprocess, tempfile
root=Path(__file__).parent
source=(root/'battery.cir').read_text().replace('LIM=5','LIM=9').replace('.3001 4.8 .316 4.8','.3001 6.46 .316 6.46')
rows=[]
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'load.cir'
    for v,r in [(8.4,.06),(7.4,.04),(7.4,.09),(7.0,.11),(6.7,.13)]:
        path.write_text(source.replace('P=7.4 RPACK=.09',f'P={v} RPACK={r}'))
        result=subprocess.run(['ngspice','-b',str(path)],capture_output=True,text=True,check=True)
        row={k:float(x) for k,x in re.findall(r'^(board_min|motor_min|battery_min|input_max)\s*=\s*([\d.e+-]+)',result.stdout,re.M)}
        assert len(row)==4
        row['input_max']=abs(row['input_max'])
        rows.append(dict(V=v,ohm=r,**row,rails_over_4V75=min(row['board_min'],row['motor_min'])>=4.75,
                         above_cutoff=row['battery_min']>=6.8,within_7A5=row['input_max']<=7.5))
print(json.dumps(rows,indent=2))
