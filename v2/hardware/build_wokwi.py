"""Generate board-labelled Wokwi harness and reuse the V1 PCA/RTC functional models."""
from pathlib import Path
import json
import shutil

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'wokwi'
SHARED=ROOT.parents[1]/'electronics/wokwi'
source=(SHARED/'pca9685.chip.c').read_text().replace('[3]', '[8]').replace('i<3','i<8')
source=source.replace('"PWM0","PWM1","PWM2"',','.join(f'"PWM{i}"' for i in range(8)))
(OUT/'pca9685.chip.c').write_text(source)
pca=json.loads((SHARED/'pca9685.chip.json').read_text())
pca['pins']=pca['pins'][:6]+[f'PWM{i}' for i in range(8)]
(OUT/'pca9685.chip.json').write_text(json.dumps(pca,indent=2))
for ext in ('.c','.json'):
    shutil.copyfile(SHARED/f'ds3231.chip{ext}',OUT/f'ds3231.chip{ext}')
body_pins=['VCC','GND','SDA','SCL','TALK','CROWN_L','CROWN_R','ARM','STOP','LOW_BAT','TILT','FOOT_L','FOOT_R','MARGINAL']
(OUT/'body.chip.json').write_text(json.dumps({'name':'Dizzy body I²C sensor surrogate','author':'Dizzy V2','pins':body_pins},indent=2))
parts=[
    {'type':'board-esp32-s3-devkitc-1','id':'s3','top':-96,'left':-180,'attrs':{}},
    {'type':'chip-pca9685','id':'pwm','top':-86,'left':110,'attrs':{}},
    {'type':'chip-ds3231','id':'rtc','top':184,'left':-165,'attrs':{}},
    {'type':'chip-body','id':'body','top':155,'left':50,'attrs':{'address':'32'}},
    {'type':'chip-body','id':'adc','top':155,'left':200,'attrs':{'address':'72'}},
    {'type':'chip-body','id':'imu','top':155,'left':350,'attrs':{'address':'105'}},
    {'type':'wokwi-logic-analyzer','id':'logic','top':-295,'left':-55,'attrs':{}}]
connections=[]
def route(a,b,c):connections.append([a,b,c,[]])
route('s3:TX','$serialMonitor:RX','')
route('s3:RX','$serialMonitor:TX','')
parts.append({'type':'wokwi-resistor','id':'oePullup','top':-145,'left':80,'attrs':{'value':'4700'}})
route('oePullup:1','s3:3V3.1','red')
route('oePullup:2','pwm:OE','orange')
for part in ('pwm','body','rtc','adc','imu'):
    route('s3:17',part+':SDA','green')
    route('s3:18',part+':SCL','blue')
    route('s3:3V3.1',part+':VCC','red')
    route('s3:GND.1',part+':GND','black')
route('s3:16','pwm:OE','orange')
route('s3:5V','pwm:VPLUS','red')
route('s3:GND.1','logic:GND','black')
route('s3:16','logic:D0','orange')
route('pwm:OE','s3:12','purple')
for i in range(8):
    name='servo'+str(i)
    parts.append({'type':'wokwi-servo','id':name,'top':-320+115*i,'left':555,'attrs':{}})
    route(name+':PWM',f'pwm:PWM{i}','orange')
    route(f'pwm:PWM{i}',f's3:{4+i}','purple')
    route(name+':V+','s3:5V','red')
    route(name+':GND','s3:GND.1','black')
for i,pin in enumerate(body_pins[4:]):
    name=f'button{i}'
    parts.append({'type':'wokwi-pushbutton','id':name,'top':376+(i//5)*145,'left':-266+(i%5)*145,
                  'attrs':{'color':'red' if pin in ('STOP','LOW_BAT','TILT') else 'blue','label':pin,'key':str((i+1)%10)}})
    device={'MARGINAL':'adc','LOW_BAT':'adc','TILT':'imu'}.get(pin,'body')
    route(f'{device}:{pin}',name+':1.l','purple')
    pullup=f'pullup{i}'
    parts.append({'type':'wokwi-resistor','id':pullup,'top':328+(i//5)*145,'left':-266+(i%5)*145,
                  'attrs':{'value':'10000'}})
    route(pullup+':1','s3:3V3.1','red')
    route(pullup+':2',name+':1.l','purple')
    route(name+':2.l','s3:GND.1','black')
route('pwm:PWM0','logic:D1','orange')
route('pwm:PWM4','logic:D2','orange')
route('s3:17','logic:D3','green')
(OUT/'diagram.json').write_text(json.dumps({'version':1,'author':'Dizzy V2','editor':'wokwi','parts':parts,'connections':connections},indent=2))
