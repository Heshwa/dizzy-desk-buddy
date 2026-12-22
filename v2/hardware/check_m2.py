"""Cross-check the mechanical neck wire schedule against named nets and firmware."""
from pathlib import Path
from math import sin, cos, dist, tau
from itertools import combinations
import csv, json
root=Path(__file__).resolve().parent
nets={r['signal']:r for r in csv.DictReader((root/'M2-wiring.csv').open())}
neck=list(csv.DictReader((root/'M2-neck.csv').open()))
assert len(nets)==44 and len(neck)==13
assert [r['termination'] for r in neck[:8]]==[f'H2-{i}' for i in range(1,9)]
assert [r['signal'] for r in neck[:8]]=='LOGIC_5V GND I2C_3V3 UART_HEAD_TX UART_HEAD_RX PWM_DISABLE BODY_SDA BODY_SCL'.split()
assert 'MOTOR_5V' not in nets and {'UPPER_5V','LEG_5V','LOGIC_5V'}<=nets.keys()
assert next(r['signal'] for r in neck if r['termination']=='PITCH-V')=='UPPER_5V'
# Explicit reference to sheet 1 of the 31261 PDF. Only a board check can resolve
# the conflicting alternate order in Waveshare's GitHub hardware reference.
pdf_order=['VBUS','Head return','3V3 and touch VCC','TX43','RX44','IO16','IO17','IO18']
assert [r['head'] for r in neck[:8]]==pdf_order
for row in neck: assert row['signal'] in nets
for row,pin,remote in zip(neck[3:8],['GPIO43','GPIO44','GPIO16','GPIO17','GPIO18'],
                          ['GPIO16','GPIO17','PCA9685 OE','SDA','SCL']):
    edge=nets[row['signal']]
    assert pin in edge['from'] and remote in edge['to'] and remote in row['body']
assert '2.94k' in nets['SENSE_DIV']['from'] and 'S1 pin 2' in nets['SENSE_DIV']['to']
assert 'MCP100-315' in nets['SENSE_OK']['from'] and 'SEL1 pin 1' in nets['SENSE_OK']['to']
assert 'D1 pin 3' in nets['BATTERY_ADS']['from'] and 'A0' in nets['BATTERY_ADS']['to']
assert '49.9k' in nets['BATTERY_ADS']['notes']
# Rear view from Waveshare product photo. USB on the right, connector at bottom.
silkscreen='IO18 IO17 IO16 RXD TXD 3V3 GND VBUS'.split()
assert [r['signal'] for r in neck[:8]][::-1]==['BODY_SCL','BODY_SDA','PWM_DISABLE','UART_HEAD_RX','UART_HEAD_TX','I2C_3V3','GND','LOGIC_5V']
for i,k in enumerate('YAW PITCH LEFT_ARM RIGHT_ARM LEFT_HIP RIGHT_HIP LEFT_ANKLE RIGHT_ANKLE'.split()):
    assert nets[k]['from']==f'PCA channel {i}'
for i,k in enumerate('TALK CROWN_LEFT CROWN_RIGHT ARM MOTOR_STOP_SENSE LEFT_FOOT RIGHT_FOOT'.split()):
    assert nets[k]['from']==f'MCP23017 GPA{i}'
head=(root.parent/'firmware/head/main/board.cpp').read_text()
audio=(root.parent/'firmware/audio/main/audio.cpp').read_text()
for token in ['enable_pin=GPIO_NUM_16','sda_io_num=GPIO_NUM_17','scl_io_num=GPIO_NUM_18',
              'uart_set_pin(phone_uart,43,44','PCA=0x40','IO=0x20','ADC=0x48','RTC=0x68','IMU=0x69']:
    assert token in head,token
for token in ['uart_set_pin(control_uart,17,16','bclk=GPIO_NUM_26','ws=GPIO_NUM_25','dout=GPIO_NUM_22']:
    assert token in audio,token
# Geometric trial only. Four power conductors in a square, nine around them.
inner=iter([(x,y) for x in (-.55,.55) for y in (-.55,.55)])
outer=iter([(1.745*cos(i*tau/9),1.745*sin(i*tau/9)) for i in range(9)])
wires=[]
for r in neck:
    radius=float(r['trial_insulated_OD_mm'])/2
    center=next(inner if radius>.5 else outer)
    wires.append((center,radius))
gap=min(dist(a,b)-ra-rb for (a,ra),(b,rb) in combinations(wires,2))
od=2*max(dist(p,(0,0))+r for p,r in wires)
assert gap>0 and od<=5.0
print(json.dumps(dict(nets=len(nets),neck_leads=len(neck),PCA_channels=8,GPIO_inputs=7,source_tokens=True,
      pdf_h2_order=pdf_order,rear_left_to_right=silkscreen,board_continuity_verified=False,
      warning='PDF agrees with photographed board. Check sample before wiring. GitHub HARDWARE_REFERENCE.md differs from the 31261 PDF at H2 pins 4-8.',
      trial_OD_mm=round(od,3),min_insulation_gap_mm=round(gap,3),passage_screen_mm=5.0,
      excluded='Wrap, connectors, flex, slack, bend radius, current capacity, noise and thermal limits'),indent=2))
