"""Run the Arduino control sketch and register callbacks on a host, with synchronous pin mocks."""
import json, re, subprocess, tempfile
from pathlib import Path
here=Path(__file__).resolve().parent
fixture=here/'wokwi'
d=json.loads((fixture/'diagram.json').read_text())
edges={frozenset(c[:2]) for c in d['connections']}
def check(a,b):
    assert frozenset((a,b)) in edges,(a,b)
for chip in ['body','adc','imu','pwm','rtc']:
    for port,source in zip(['SDA','SCL','VCC','GND'],['17','18','3V3.1','GND.1']):
        check(chip+':'+port,'s3:'+source)
for i in range(8):
    check(f'pwm:PWM{i}',f's3:{i+4}')
    check(f'pwm:PWM{i}',f'servo{i}:PWM')
    check(f'servo{i}:V+','s3:5V')
    check(f'servo{i}:GND','s3:GND.1')
for i,key in enumerate('body:TALK body:CROWN_L body:CROWN_R body:ARM body:STOP adc:LOW_BAT imu:TILT body:FOOT_L body:FOOT_R adc:MARGINAL'.split()):
    check(key,f'button{i}:1.l')
    check(f'button{i}:2.l','s3:GND.1')
    check(f'pullup{i}:2',f'button{i}:1.l')
    check(f'pullup{i}:1','s3:3V3.1')
for pin in (12,16):check('pwm:OE',f's3:{pin}')
check('pwm:VPLUS','s3:5V')
addresses={p['id']:int(p['attrs']['address']) for p in d['parts'] if 'address' in p['attrs']}
assert addresses==dict(body=32,adc=72,imu=105)
source=r'''
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cassert>
#include <cmath>
#include <string>
using pin_t=int;
constexpr int HIGH=1,LOW=0,INPUT=2,OUTPUT_OPEN_DRAIN=3;
uint32_t tick=0;
uint32_t millis(){return tick;}
uint64_t get_sim_nanos(){return tick*1000000ULL;}
void delay(int ms){tick+=ms;}
bool pins[40]={};
unsigned width=0;
bool pin_read(int p){return pins[p];}
void pin_write(int p,int v){pins[p]=v;}
void timer_start(int,unsigned us,bool){width=us;}
void pinMode(int,int){}
struct Log {
  std::string history;
  void begin(int){}
  void println(const char *s){history+=s;history+='\n';}
  template<typename... T> void printf(const char *s,T... args){
    char buf[256];std::snprintf(buf,sizeof buf,s,args...);history+=buf;
  }
} Serial;
'''
for name in ('body','pca9685','ds3231'):
    code=(fixture/(name+'.chip.c')).read_text().split('void chip_init(')[0]
    code=re.sub(r'(?m)^#include .*','',code).replace('timer_t timer','int timer')
    code=re.sub(r'(device|peripheral|pwm_channel) \*(\w+)=data;',r'\1 *\2=static_cast<\1 *>(data);',code)
    source+='\nnamespace '+name+' {\n'+code+'\n}\n#undef CHIP_KIND\n#undef CHIP_ADDRESS\n'
source+=r'''
body::device sensor{};
pca9685::peripheral driver{};
ds3231::peripheral clockdev{};
struct Bus {
  int a;
  void begin(int sda,int scl,int hz){assert(sda==17&&scl==18&&hz==100000);}
  void beginTransmission(int address){
    a=address;
    if(a==64)assert(pca9685::connect_bus(&driver,a,false));
    else if(a==104)assert(ds3231::connect_bus(&clockdev,a,false));
    else {assert(a==32||a==72||a==105);sensor.address=a;assert(body::connected(&sensor,a,false));}
  }
  void write(uint8_t b){
    if(a==64)pca9685::write_bus(&driver,b);
    else if(a==104)ds3231::write_bus(&clockdev,b);
    else body::writing(&sensor,b);
  }
  void write(uint8_t *p,int n){while(n--)write(*p++);}
  int endTransmission(bool=true){return 0;}
  int requestFrom(int addr,int n){assert(addr==a);return n;}
  int read(){return a==104?ds3231::read_bus(&clockdev):body::reading(&sensor);}
} Wire;
void digitalWrite(int pin,int high){
  assert(pin==16);pins[pin]=high;pca9685::output_disable(&driver,pin,high);
}
int digitalRead(int pin){assert(pin==12);return pins[16];}
unsigned pulseIn(int pin,int,int){
  int c=pin-4;assert(c>=0&&c<8);
  auto &ch=driver.channels[c];ch.dev=&driver;ch.channel=c;ch.high=false;
  pca9685::pulse(&ch);
  return ch.high?width:0;
}
#include "sketch.ino"
size_t nextLine=0;
void expect(const char *msg){
  for(int j=0;j<1000;j++){
    auto i=Serial.history.find(msg,nextLine);
    if(i!=std::string::npos){nextLine=i+strlen(msg);return;}
    loop();
  }
  std::fprintf(stderr,"Missing %s\n%s",msg,Serial.history.c_str());std::exit(1);
}
int main(){
  pins[30]=true;driver.vcc=driver.supply=sensor.power=clockdev.vcc=30;
  driver.oe=16;for(int i=0;i<8;i++)driver.pwm[i]=i+4;
  for(int i=0;i<10;i++){sensor.inputs[i]=i+18;pins[i+18]=true;}
  setup();
'''
expected=[]
for line in (fixture/'controls.yaml').read_text().splitlines():
    row=line.strip()
    if not row.startswith('- '):continue
    if row.startswith('- wait-serial:'):
        msg=json.loads(row.split(': ',1)[1])
        expected.append(msg)
        source+=f'expect({json.dumps(msg)});\n'
    elif row.startswith('- delay:'):
        ms=int(re.search(r'(\d+)ms',row)[1])
        source+=f'for(auto end=tick+{ms};tick<end;)loop();\n'
    else:
        button,value=map(int,re.search(r'button(\d+), name: pressed, value: ([01])',row).groups())
        source+=f'pins[{18+button}]={1-value};loop();\n'
source+='\nassert(!armed && !voice && pins[16]);assert(Serial.history.find("failure")==std::string::npos);\n}\n'
with tempfile.TemporaryDirectory() as td:
    work=Path(td)
    (work/'Wire.h').touch()
    (work/'run.cpp').write_text(source)
    subprocess.run(['c++','-std=c++17','-I',td,'-I',fixture,'-I',here.parent/'firmware/head/main',work/'run.cpp','-o',work/'run'],check=True)
    subprocess.run([work/'run'],check=True)
print(json.dumps(dict(host_checks=len(expected),serial_in_order=expected,
    limits="Host callbacks only. Ideal power, synchronous I2C and single pulse evaluation. No Wokwi engine, physical timing or motor current."),indent=2))
