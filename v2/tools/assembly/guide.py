"""M2 printable route diagrams, CAD dry fit, continuity log and labels."""
from pathlib import Path
import csv
import subprocess
import os
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from voice import V, work, script

out=V/'deliverables/assembly'
out.mkdir(exist_ok=True,parents=True)
hardware=V/'hardware'
def read(name):
    with (hardware/name).open() as f:
        return list(csv.DictReader(f))
nets=read('M2-wiring.csv')
neck=read('M2-neck.csv')
byname={r['signal']:r for r in nets}
servos='YAW PITCH LEFT_ARM RIGHT_ARM LEFT_HIP RIGHT_HIP LEFT_ANKLE RIGHT_ANKLE'.split()
buttons='TALK CROWN_LEFT CROWN_RIGHT ARM MOTOR_STOP_SENSE LEFT_FOOT RIGHT_FOOT'.split()
assert len(nets)==len(byname)==44 and len(neck)==13
assert [byname[n]['from'] for n in servos]==[f'PCA channel {i}' for i in range(8)]
assert [byname[n]['from'] for n in buttons]==[f'MCP23017 GPA{i}' for i in range(7)]
subprocess.run([os.sys.executable,hardware/'check_m2.py'],check=True,stdout=subprocess.DEVNULL)
font=Path('/System/Library/Fonts/Supplemental')
for tag,fn in [('A','Arial'),('B','Arial Bold')]:
    pm.registerFont(TTFont(tag,str(font/(fn+'.ttf'))))
ink='#102F42'
teal='#00786F'
blue='#235CA0'
purple='#6841A3'
amber='#A54D0D'
red='#AC3427'
sub='#455E6B'
mist='#EDF4F5'
pale='#FFF0DE'
white='#FFFFFF'
line='#BED2D8'
W,H=960,540
c=Canvas(str(out/'Wiring-Assembly.pdf'),pagesize=(W,H),pageCompression=1,invariant=1)
c.setTitle('Dizzy M2 | Wiring and assembly review')
c.setAuthor('Dizzy engineering')
def rect(x,y,w,h,fill=mist,r=6,stroke=None):
    c.setFillColor(HexColor(fill))
    if stroke:
        c.setStrokeColor(HexColor(stroke));c.setLineWidth(1)
    c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=bool(stroke))
def text(x,y,s,size=14,col=ink,b=False,w=None,align='left'):
    face='B' if b else 'A'
    length=pm.stringWidth(s,face,size)
    if w and length>w+.1:
        raise ValueError((page,s,length,w))
    c.setFont(face,size); c.setFillColor(HexColor(col))
    c.drawString(x-{'left':0,'center':.5,'right':1}[align]*length,H-y,s)
def wrap(x,y,s,w,size=14,lead=18,col=sub,num=3,b=False):
    rows=simpleSplit(s,'B' if b else 'A',size,w)
    assert len(rows)<=num,(page,s,rows)
    for i,t in enumerate(rows):text(x,y+i*lead,t,size,col,b,w)
def wire(points,col=teal,width=2.4,dash=False):
    c.setStrokeColor(HexColor(col)); c.setLineWidth(width)
    if dash:c.setDash(5,4)
    for (a,b),(d,e) in zip(points,points[1:]):c.line(a,H-b,d,H-e)
    c.setDash()
def dot(x,y,col=teal,r=3):
    c.setFillColor(HexColor(col));c.circle(x,H-y,r,stroke=0,fill=1)
def box(x,y,w,h,a,b='',col=teal):
    rect(x,y,w,h,white,7,col)
    text(x+w/2,y+h/2+(0 if b else 5)- (3 if b else 0),a,14,ink,True,w-9,'center')
    if b:text(x+w/2,y+h/2+14,b,11.5,col,True,w-8,'center')
def tag(x,y,w,s,col=teal):
    rect(x,y,w,23,col,4)
    text(x+w/2,y+16,s,11,white,True,w-6,'center')
def picture(path,x,y,d):
    c.drawImage(str(path),x,H-y-d,d,d,preserveAspectRatio=True,anchor='c')
def start(i,title,small,group='WIRING'):
    global page
    page=i
    c.bookmarkPage(str(i));c.addOutlineEntry(f'{i:02}   {title}',str(i))
    rect(0,0,960,540,white,0)
    rect(0,0,960,5,teal,0)
    text(32,29,'DIZZY   /   V2 M2      +      '+group,11,teal,True)
    text(928,29,'WORKSHOP REVIEW     /     POWER OFF        '+f'{i:02}',11,red,True,align='right')
    text(31,65,title,28,ink,True,897)
    text(33,89,small,14,sub,False,895)
def end(s):
    rect(31,481,898,40,pale,5)
    text(45,506,'HOLD',12,red,True)
    text(99,506,s,13,ink,True,816)
    c.showPage()
def label(x,y,s):text(x,y,s,11,sub,True)
def pair(y,left,net,right,col=teal):
    rect(32,y,251,32,mist,4);rect(603,y,325,32,mist,4)
    text(44,y+21,left,14,ink,True,228)
    text(616,y+21,right,14,ink,True,302)
    wire([(283,y+16),(603,y+16)],col)
    for x in [283,603]:dot(x,y+16,col)
    rect(345,y+3,196,26,white,0)
    text(443,y+20,net,12.3,col,True,194,'center')
def item(x,y,n,title,desc,w=450):
    rect(x,y,27,27,teal,5)
    text(x+13.5,y+19,str(n),14,white,True,align='center')
    text(x+40,y+19,title,16,ink,True,w-42)
    wrap(x+40,y+40,desc,w-45,14,18,sub,3)
def jump(x,y,w,h,i):
    c.linkRect('',str(i),(x,H-y-h,x+w,H-y),relative=0,thickness=0)

start(1,'Dizzy   /   Wiring and assembly','Follow the page numbers in order. Select a section below to jump to its diagram.','WORKSHOP GUIDE')
picture(V/'reports/M2/Standing.png',32,108,349)
tag(44,120,138,'SYSTEM MAP    /    24')
jump(44,120,138,23,24)
for j,(i,a,b) in enumerate([
    (2,'Power distribution','Three separate positive rails and a common return'),
    (3,'Head and neck','Compare both H2 maps before tracing all 13 leads'),
    (5,'Body connections','Sensors, eight motors, seven inputs and two speakers'),
    (9,'Battery monitoring','Proposed divider and shut-down isolation'),
    (10,'Mechanical dry fit','Six exploded views from the M2 assembly'),
    (16,'Inspection and cable labels','Sign-off sheet, 44 routes and paired tags')]):
    y=108+j*59
    rect(402,y,526,53,mist,5)
    tag(412,y+15,42,f'{i:02}',amber if i in [3,9] else teal)
    text(471,y+21,a,16,ink,True)
    text(471,y+40,b,13,sub)
    jump(402,y,526,53,i)
end('Leave the battery and USB cables disconnected. These are proposed routes and unpowered fit checks.')

start(2,'Power   /   Trace each positive supply separately','Read from left to right. The star return is the shared ground point. Branch ratings and protective devices are pending.')
for x,w,a,b in [(32,144,'Protected 2S','pack candidate'),(207,128,'Main fuse','near pack +'),(366,147,'Master switch','DC rated'),(544,139,'BATT_RAW','switched +'),(716,211,'Voltage monitor','divider first   /   p. 09')]:
    box(x,113,w,50,a,b,red)
for x,x2 in [(176,207),(335,366),(513,544),(683,716)]:wire([(x,138),(x2,138)],red)
wire([(613,163),(613,182),(57,182),(57,236),(91,236)],red)
dot(57,236,red)
wire([(57,236),(57,343),(91,343)],red)
box(91,210,159,52,'Logic buck','MP1584EN   /   5 V',blue)
wire([(250,236),(294,236)],blue)
box(294,210,170,52,'LOGIC_5V','USB isolation',blue)
wire([(464,236),(502,236)],blue)
box(502,210,425,52,'Head VBUS   +   WROOM 5V   +   MAX98357A VIN','Head 3V3 supplies sensor logic after budget review',blue)
box(91,316,159,54,'Motor stop','physical disconnect',red)
wire([(250,343),(273,343),(273,307),(294,307)],red)
wire([(273,343),(273,380),(294,380)],red)
dot(273,343,red)
for y,k,col,l in [(307,'Upper',teal,'CH 0-3   /   head and arms'),(380,'Leg',purple,'CH 4-7   /   hips and ankles')]:
    box(294,y-26,170,52,k+' protection','branch fuse + UBEC',col)
    wire([(464,y),(502,y)],col)
    box(502,y-26,151,52,k.upper()+'_5V','isolate + discharge',col)
    wire([(653,y),(686,y)],col)
    box(686,y-26,241,52,l,'dedicated distribution block',col)
rect(32,422,895,44,ink)
text(46,441,'PACK-     /     STAR GROUND',13,white,True)
text(46,457,'Separate motor return paths to star. Include the logic boards, amplifier, regulators and sensor grounds.',13,white)
end('Never join the three +5 V outputs. No 2S connection to the head cell port. Isolate external feeds before USB.')

start(3,'H2   /   Stop before making the plug','Waveshare 31261, non-GPS. Two manufacturer sources disagree. This board-side reference is not a crimp template.')
rect(32,109,389,350,ink)
text(53,137,'PCB REAR    /    SCHEMATIC CANDIDATE',13,white,True)
dot(224,269,'#295063',116)
dot(224,269,'#183D50',107)
rect(324,239,35,58,white,4)
text(342,272,'USB',10,ink,True,align='center')
text(225,224,'31261',23,white,True,align='center')
text(224,251,'USB on the right',14,white,align='center')
text(224,272,'H2 along the bottom',14,white,align='center')
rect(58,314,335,67,white,4)
for j,s in enumerate(['IO18','IO17','IO16','RX','TX','3V3','GND','VBUS']):
    x=82+j*41
    text(x,333,s,10.6,ink,True,align='center')
    dot(x,349,amber if j<5 else teal,6)
    text(x,373,str(8-j),13,ink,True,align='center')
text(373,404,'PIN 1 ?',13,'#FFD19B',True,align='right')
text(52,436,'The mating plug may appear mirrored.',14,white,True)
for x,t in [(447,'PIN'),(520,'PDF / SHEET 1'),(734,'GITHUB TABLE')]:label(x,124,t)
for j,(one,two) in enumerate(zip(['VBUS','GND','3V3','TX / GPIO43','RX / GPIO44','GPIO16','GPIO17','GPIO18'],
                                    ['VBUS','GND','3V3','RX / GPIO44','TX / GPIO43','GPIO17','GPIO18','GPIO16'])):
    y=137+35*j
    rect(443,y,485,32,pale if j>=3 else mist,3)
    for x,s in [(456,str(j+1)),(520,one),(734,two)]:text(x,y+21,s,14,amber if j>=3 else ink,True)
wrap(446,437,'Photograph the revision and pin 1. Record unpowered continuity to each destination or obtain confirmation from Waveshare.',478,13.5,17,sub,2)
end('Pins 4-8 conflict. Do not test by powering the plug. Stop until the actual board and every route are confirmed.')

start(4,'Neck   /   Label all 13 conductors','Trace by signal name on a verified board. The eight H2 entries below follow the PDF candidate only. No plug orientation is implied.')
for x,s in [(40,'CABLE ID'),(167,'HEAD END'),(418,'SIGNAL'),(624,'BODY END')]:label(x,116,s)
for j,r in enumerate(neck):
    y=125+j*26.1
    color=amber if j<8 else (purple if j<11 else teal)
    rect(32,y,896,24,pale if j<8 else mist,2)
    text(42,y+17,r['termination'],13,color,True)
    text(167,y+17,r['head'],13,ink,True,224)
    wire([(367,y+12),(407,y+12)],color,1.6,j<8)
    text(418,y+17,r['signal'],12.5,color,True,166)
    wire([(565,y+12),(610,y+12)],color,1.6,j<8)
    dest=['Isolated logic +5 V feed','Logic ground to star','3.3 V logic and sensor supply'][j] if j<3 else r['body']
    text(624,y+17,dest,12.6,ink,False,296)
end('Rows 1-8 are on hold. Touch boards share head 3V3 and GND. Run the pitch return separately to star.')

start(5,'Body bus   /   Five modules share four wires','SDA carries data. SCL carries the clock. Connect at dots only. Match the module’s own 3.3 V supply label.')
bus=[('3V3',red),('GND',ink),('GPIO17 / SDA',teal),('GPIO18 / SCL',blue)]
for i,(s,col) in enumerate(bus):
    y=143+45*i
    tag(32,y-12,120,s,col)
    wire([(152,y),(908,y)],col,1.7)
for i,(s,col) in enumerate(bus):
    y=143+45*i
    for j in range(5):
        x=184+j*151+i*31
        # insulated crossings over other bus lines
        wire([(x,y+3),(x,314)],white,5)
        wire([(x,y),(x,314)],col,1.6); dot(x,y,col)
        rect(x-14,292,28,17,white,0)
        text(x,305,['VCC','GND','SDA','SCL'][i],10,col,True,align='center')
for i,(s,t) in enumerate([('PCA9685','0x40   /   PWM'),('MCP23017','0x20   /   inputs'),('BMI270','0x69   /   motion'),('ADS1115','0x48   /   ADC'),('DS3231','0x68   /   clock')]):
    box(161+i*151,314,140,48,s,t)
text(32,385,'100 kHz   /   Check combined pull-ups to 3V3 and total current. MCP A0-A2 and ADS ADDR go to GND. Pull MCP RESET to 3V3.',13,ink,True,900)
pair(399,'Head GPIO16  /  open drain','PWM_DISABLE','PCA9685 OE   /   HIGH disables',purple)
text(32,455,'OE needs a verified 4.7 kΩ pull-up to 3V3. Check for a conflicting board pull-down. The spare expansion header stays empty.',13,sub,False,898)
end('Verify OE stays high through reset with motor power removed. A high OE signal cannot replace a physical motor cut.')

start(6,'Servo driver   /   Match each signal to its joint','Use the robot’s own left and right. CH means PCA9685 signal channel. Each motor also needs its own supply and return leads.')
for x,s in [(36,'PCA9685'),(206,'SIGNAL LABEL'),(438,'MOTOR'),(685,'POWER DISTRIBUTION')]:label(x,122,s)
for j,key in enumerate(servos):
    y=135+j*37+(8 if j>=4 else 0)
    col=teal if j<4 else purple
    tag(32,y+3,85,f'CH {j}',col)
    wire([(117,y+14),(421,y+14)],col)
    rect(176,y,180,28,white,0)
    text(266,y+19,key,13,col,True,174,'center')
    rect(421,y,212,29,mist,4)
    title=['Yaw   /   SG90','Pitch   /   SG90','Left arm   /   SER0046','Right arm   /   SER0046','Left hip   /   MG90S','Right hip   /   MG90S','Left ankle   /   MG90S','Right ankle   /   MG90S'][j]
    text(433,y+19,title,13.5,ink,True)
    wire([(633,y+10),(682,y+10)],col,2)
    wire([(633,y+20),(682,y+20)],ink,2)
    text(693,y+19,('UPPER_5V' if j<4 else 'LEG_5V')+'  +  motor GND',13,col,True)
text(32,457,'Keep servo current off the PCA logic board and breadboard. Insulate both unused shoulder feedback leads individually.',13.5,sub,False,894)
end('Confirm the signal, supply and return on each actual servo. Wire colors vary. Leave both motor branches isolated.')

start(7,'Inputs   /   Test each switch separately','MCP23017 port A uses pull-ups. LOW means active. A contact closes to GND. Touch outputs must be 3.3 V compatible.')
for j,(key,target) in enumerate(zip(buttons,['Chest pushbutton to GND','Left crown touch OUT','Right crown touch OUT','Rear arm button to GND','Stop auxiliary contact to GND','Left sole NO contact, COM to GND','Right sole NO contact, COM to GND'])):
    pair(115+j*42,f'MCP23017  /  GPA{j}',key,target,red if j==4 else teal)
text(33,429,'NO = normally open. COM = common. For each touch board, use 3V3, GND and active-low momentary OUT.',14,ink,True,895)
text(33,453,'GPA4 must read LOW when the motor cut is engaged. Confirm both foot switches release when unloaded.',14,sub,False,895)
end('The auxiliary contact reports stop state only. The independent physical disconnect must interrupt both motor supplies.')

start(8,'Audio   /   Two independent speakers','The head exchanges serial commands with the body. The body drives the music amplifier. TX sends data and RX receives it.')
for j,(a,b,d) in enumerate([
    ('Head GPIO43  /  TX','UART_HEAD_TX','WROOM GPIO16  /  RX2'),
    ('Head GPIO44  /  RX','UART_HEAD_RX','WROOM GPIO17  /  TX2'),
    ('WROOM GPIO26','MUSIC_BCLK','MAX98357A BCLK'),
    ('WROOM GPIO25','MUSIC_WS','MAX98357A LRC'),
    ('WROOM GPIO22','MUSIC_DOUT','MAX98357A DIN'),
    ('MAX98357A  +  and  -','MUSIC_SPK','Chest speaker  /  4 Ω'),
    ('Head SPK  /  MX1.25','VOICE_SPK','Kit voice speaker  /  helmet')]):
    pair(111+42*j+(11 if j>=2 else 0)+(11 if j>=5 else 0),a,b,d,[teal,teal,blue,blue,blue,purple,purple][j])
text(33,448,'3.3 V serial signals share GND. Use LOGIC_5V for WROOM 5V and amplifier VIN. Confirm the exact board labels first.',13.5,sub,False,895)
end('Leave both amplifier speaker terminals floating relative to ground. Never join the two speaker outputs.')

start(9,'Battery monitor   /   Design review only','The ADC measures a divided voltage. This is a proposed signal path. It does not define a finished protection board.')
box(32,148,135,56,'BATT_RAW','after master',red)
wire([(167,176),(189,176)],red)
box(189,148,105,56,'2.94 kΩ','0.1%',amber)
wire([(294,176),(504,176)],amber)
text(394,150,'SENSE_DIV',12,amber,True,align='center')
for x,s in [(338,'1 kΩ'),(451,'100 nF')]:
    dot(x,176,amber)
    wire([(x,176),(x,256)],amber)
    box(x-47,256,94,49,s,'to GND',amber)
box(504,127,180,98,'TMUX1511PWR','S1 pin 2   /   D1 pin 3',teal)
wire([(684,176),(791,176)],teal)
dot(740,176,teal)
wire([(740,176),(740,256)],teal)
box(693,256,94,49,'49.9 kΩ','to GND',teal)
box(791,148,137,56,'ADS1115','AIN0 input',teal)
box(504,256,180,49,'MCP100-315','RESET to SEL1 pin 1',blue)
wire([(594,225),(594,256)],blue)
tag(32,244,212,'WORKSHOP DESIGN REQUIRED',amber)
wrap(32,291,'The 1 kΩ and 49.9 kΩ resistors also need 0.1% tolerance.',241,13.5,17,sub,2)
rect(32,332,896,126,mist)
for j,s in enumerate(['Use the same 3.3 V supply for the ADC, supervisor and switch. TMUX VDD pin 14, GND pin 7. Hold other SEL inputs low.',
                     'Keep the 100 nF capacitor on the divider side. Do not put a large storage capacitor on AIN0. Include local supply bypasses.',
                     'Require a reviewed PCB, verified pin numbering and oscilloscope traces of AIN0 against VDD on startup and shutdown.',
                     'Each isolated motor rail needs its own discharge circuit. The 47 Ω model value is not a hardware specification.']):
    text(47,356+27*j,s,13.3,ink,j==2,862)
end('Never apply raw pack voltage to the switch input, ADC or head. Use a protected pack and supplier-matched charger only.')

fit=[
('hips','Frame and hips','Bottom access   /   hip motors shown in gold',[
    ('Support the frame','Set the spine on a fixture. Leave the lower pan, both hip clamps and the side covers off.'),
    ('Check the hip pockets','Offer the two MG90S motors from below. Keep their leads away from the moving horns. Mark left CH4 and right CH5.'),
    ('Trial fit both clamps','Each clamp has two nominal M2.5 x 10 screws. Check depth and preload on a sample first.'),
    ('Keep the bottom accessible','Check the fixed hip covers and skirts against calf travel. Leave the pan loose until its retention is designed.')]),
('feet','Calves, ankles and soles','Left leg shown   /   repeat on the right',[
    ('Fit the ankle before the shoe','Test each MG90S through the front calf opening, shaft rearward. Take the lead up through the top. Left CH6, right CH7.'),
    ('Check the sole switch','Align the normally open switch over the boss at X = 9 mm. Label left GPA5 and right GPA6. Keep wires clear of the axle.'),
    ('Check contact travel','Fit the shoe and trial the sole with four M2.5 screws per side. Check the 7 mm tread and 0.5 mm boss loaded and unloaded.'),
    ('Leave doors removable','Check the horn, bearing, recessed screw heads and nonslip pads. Confirm free switch release before closing the access door.')]),
('rack','Electronics and chest','Front at left   /   colored solids reserve hardware space',[
    ('Place the logic rack','Use insulating spacers. WROOM USB faces down. Locate MCP23017 and ADS1115 on the rack. Keep BMI270 upright.'),
    ('Separate the supplies','Reserve the shelf for two motor converters and a logic buck. Route motor current separately from sensor wires.'),
    ('Keep rear connectors accessible','Face the PCA9685 toward the rear. Check clearance for fuse, disconnect, sensing PCB, terminals and cable bends.'),
    ('Test the front panel fit','Locate the clock, talk key, ring and switch. Align the speaker and gasket with the grille. Leave the front panel loose.')]),
('arms','Arms and neck pivot','Robot’s left shoulder shown   /   repeat for the right',[
    ('Check the shoulder horn','Use the SER0046 pair. Test the sleeve with its recessed horn before fitting the disc. Left CH2, right CH3.'),
    ('Fit the hand key','Check each 2 mm wrist pin and its retention. Insulate the spare feedback conductor on each shoulder separately.'),
    ('Align the neck support','Yaw SG90 sits in the top cradle on CH0. Match the fork and horn. Check the support pivot and shield clearance.'),
    ('Protect the moving bundle','Allow slack for pitch and yaw. Test strain relief with a dummy loom. Never force a gear or bond caps before calibration.')]),
('head','Display and helmet','Rear at right   /   mask at left   /   H2 stays unplugged',[
    ('Support the pitch motor','Locate CH1 in the saddle. Align the fork and trunnion before checking the pin. Keep the rear voice speaker vent clear.'),
    ('Locate the crown controls','Place touch boards behind the two inserts. Route their outputs to GPA1 and GPA2. Check the 13-lead bundle at the neck.'),
    ('Check the display stack','Trial the 31261 carrier with three M2 standoffs and insulating washers. Confirm screw tips, connector and microphone space.'),
    ('Check the visible edge','Center the 46.6 mm opening. Trial the bezel, mask and trim without adhesive. Confirm the H2 revision before any termination.')]),
('back','Rear cover and service path','Inert mockup only   /   simulated pack space in gold',[
    ('Clear the service path','Leave the rear cover, master, stop, arm switch and fuse out. Check driver access. Plan removable, keyed connections.'),
    ('Trial a dummy pack','Use a 37.5 x 69 x 19.5 mm mockup. Check the liner, two 9 mm strap paths, lead exit, strain relief and bend room.'),
    ('Check closure and removal','Test rear switch travel. Check the front screw caps, rear cover and belly pan. Reopen without pulling on wires.'),
    ('Stop before bonding','Pan retention, cable routing and connector fit remain open. Keep the battery out and all covers removable for inspection.')])]
for j,(img,title,subhead,steps) in enumerate(fit):
    start(10+j,f'{j+1:02}   /   '+title,subhead,'MECHANICAL DRY FIT')
    picture(work/(img+'.png'),32,105,360)
    for k,(a,b) in enumerate(steps):item(418,105+k*91,k+1,a,b,510)
    end('Illustrative separation only. Hardware shapes are nominal. Verify fastener lengths, access and retention with actual parts.')

start(16,'Handoff   /   Record what was actually checked','Initial only after inspection. Leave unresolved checks blank. This sheet does not authorize powered operation.','INSPECTION')
for j,(title,desc) in enumerate([
    ('Board identification','31261 revision, rear photograph, pin 1, plug view and all eight H2 routes documented.'),
    ('Cables and returns','Isolated harness checked end to end for opens, shorts and reversed pairs. Both ends labeled.'),
    ('Motor distribution','Three positive rails remain separate. Dedicated returns, fusing, physical stop and discharge reviewed.'),
    ('Protection review','Pack, charger, harness ratings, load data, sensor PCB, cutoff and USB isolation accepted by engineer.'),
    ('Mechanical fit','Unpowered movement, cable slack, switch travel, rear removal, pan retention and fasteners checked.'),
    ('Next test plan','Workshop has a current-limited, supported rig and written stop criteria. No floor operation approved.')]):
    y=107+j*49
    rect(32,y,896,46,mist,4)
    rect(45,y+13,19,19,white,2,sub)
    text(78,y+18,title,14,ink,True)
    text(78,y+36,desc,13,sub,False,753)
    wire([(837,y+31),(910,y+31)],sub,1)
for x,t,w in [(32,'Board revision',201),(260,'Inspector',186),(470,'Date',121),(621,'Evidence reference',304)]:
    label(x,428,t.upper());wire([(x,456),(x+w,456)],sub,1)
end('Pages 17-22 are the route log. Page 23 has cable tags. Page 24 is the system map. Keep motors disabled.')

for j in range(6):
    group=nets[j*8:j*8+8]
    start(17+j,'Route log   /   '+f'{j*8+1:02} to {j*8+len(group):02}',
          'Use the source labels to identify intended endpoints. Some rows describe groups, straps or design checks rather than one wire.','CONTINUITY RECORD')
    for x,s in [(37,'ID'),(76,'NET'),(282,'FROM'),(556,'TO'),(872,'CHECK')]:label(x,119,s)
    for k,row in enumerate(group):
        y=130+k*42
        rect(32,y,896,39,mist if k%2==0 else white,3)
        text(39,y+24,f'{j*8+k+1:02}',12,sub,True)
        text(76,y+24,row['signal'],12,teal,True,202)
        for x,key,w in [(282,'from',260),(556,'to',301)]:
            wrap(x,y+15,row[key],w,12.2,15,ink,2)
        rect(881,y+11,16,16,white,1,sub)
    if j==5:
        text(33,335,'Sources and revision checks',17,ink,True)
        for k,(s,url) in enumerate([
          ('Waveshare schematic, H2 on sheet 1','https://files.waveshare.com/wiki/ESP32-S3-Touch-AMOLED-1.75/ESP32-S3-Touch-AMOLED-1.75.pdf'),
          ('Waveshare alternate header table','https://github.com/waveshareteam/ESP32-S3-Touch-AMOLED-1.75/blob/main/HARDWARE_REFERENCE.md'),
          ('NXP PCA9685 output enable','https://www.nxp.com/docs/en/data-sheet/PCA9685.pdf'),
          ('TI TMUX1511 pin functions','https://www.ti.com/lit/ds/symlink/tmux1511.pdf'),
          ('M2 wiring and notes','https://github.com/Heshwa/dizzy-desk-buddy/blob/ef1a896/v2/hardware/M2-wiring.csv'),
          ('M2 connector release review','https://github.com/Heshwa/dizzy-desk-buddy/blob/ef1a896/v2/hardware/M2-RELEASE.md')]):
            x,y=35+(k%2)*453,366+31*(k//2)
            text(x,y,s+'   >',13,blue,True)
            c.linkURL(url,(x,H-y-4,x+396,H-y+14),relative=0)
    end('A tick confirms a documented review only. Record measured continuity and any deviations on a separate signed sheet.')

start(23,'Cable tags   /   Cut and pair','Each box contains two identical tags. Cut at the center and fit one at each end. H2 tags identify signals only, never pin order.','LABEL SHEET')
tags=[(f'CH{i}  '+key,teal if i<4 else purple) for i,key in enumerate(servos)]
tags+=[(f'GPA{i}  '+key,blue) for i,key in enumerate(buttons)]
tags+=[(('HOLD  '+r['signal']) if i<8 else r['termination']+'  '+r['signal'],amber if i<8 else teal) for i,r in enumerate(neck)]
tags+=[(k,ink) for k in ['LOGIC_5V','UPPER_5V','LEG_5V','GND','MUSIC_BCLK','MUSIC_WS','MUSIC_DOUT','VOICE_SPK']]
for j,(s,col) in enumerate(tags):
    x,y=32+301*(j//12),108+30*(j%12)
    rect(x,y,292,28,white,0,line)
    wire([(x+146,y),(x+146,y+28)],sub,.55,True)
    for k in [73,219]:
        text(x+k,y+18,s,9.2,col,True,141,'center')
end('Keep HOLD tags on the review sheet until H2 is resolved. Use durable insulated labels on the final harness.')

start(24,'Dizzy M2   /   System wiring map','Blocks show functional connections. See each page for returns, isolation and pin names. Colors describe functions, not wire insulation.','ONE-PAGE OVERVIEW')
def route(x1,x2,y,col=teal):
    wire([(x1,y),(x2,y)],col)
    dot(x1,y,col);dot(x2,y,col)
for y,a,b,col in [(135,'Protected 2S','fuse + master',red),(218,'Logic buck','LOGIC_5V',blue),(301,'Motor cutoff','physical stop',red),(391,'Upper + leg','two separate UBECs',purple)]:
    box(32,y-27,177,54,a,b,col)
wire([(120,162),(120,191)],red)
wire([(32,177),(20,177),(20,301),(32,301)],red);wire([(32,177),(120,177)],red);dot(120,177,red)
wire([(120,328),(120,364)],red)
route(209,274,218,blue)
wire([(240,135),(240,104),(616,104),(616,108)],blue,1.75)
dot(240,135,blue)
rect(464,96,62,16,white,0)
text(495,108,'Logic 5 V',11,blue,True,align='center')
box(274,191,187,54,'Head 31261   /   03','H2 mapping on hold',amber)
box(274,108,187,54,'WROOM   /   08','serial + logic 5 V',blue)
wire([(367,162),(367,191)],blue)
wire([(240,218),(240,135),(274,135)],blue);dot(240,218,blue)
box(274,274,187,54,'Body bus   /   05','SDA + SCL + 3V3 + GND')
wire([(367,245),(367,274)])
box(274,364,187,54,'Motor distribution','UPPER_5V   /   LEG_5V',purple)
route(209,274,391,purple)
for y,a,b,col in [(135,'MAX98357A','I2S from WROOM',blue),(218,'Head SPK','voice only',blue),(301,'MCP23017   /   07','GPA0-6',teal),(391,'PCA9685   /   06','PWM signals only',teal)]:
    box(532,y-27,168,54,a,b,col)
for y,a,b,col in [(135,'Chest speaker','bridge output',blue),(218,'Voice speaker','kit cable',blue),(301,'Buttons + touch','stop sense + feet',teal),(391,'Eight servos','CH0-3   /   CH4-7',purple)]:
    box(760,y-27,168,54,a,b,col)
    route(700,760,y,teal if y==391 else col)
for y in (135,218,301):route(461,532,y,teal if y==301 else blue)
wire([(498,301),(498,391),(532,391)]);dot(498,301)
wire([(437,245),(437,257),(477,257),(477,353),(605,353),(605,364)],white,5)
wire([(437,245),(437,257),(477,257),(477,353),(605,353),(605,364)],amber,1.8)
rect(490,344,102,16,white,0)
text(541,357,'GPIO16 to OE',11,amber,True,align='center')
wire([(367,418),(367,437),(844,437),(844,418)],purple)
text(33,463,'Also on the body bus     /     BMI270 motion sensor     +     DS3231 clock     +     ADS1115 battery monitor via divider and isolation (p. 09)',12.4,ink,True,894)
end('Power off. Keep the three 5 V supplies separate. Verify H2 and all protection circuits with a qualified workshop.')
c.save()
print('24 pages, 44 routes, 13 neck leads and 36 pairs of cable tags')
