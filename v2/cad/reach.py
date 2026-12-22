"""Reach revision, mm, neutral assembly. Build with FreeCAD's Python."""
import json
from pathlib import Path
import FreeCAD as App
import Part, MeshPart

V = App.Vector
ROOT = Path(__file__).resolve().parent/'reach'
OUT = ROOT/'output'
for folder in ('stl', 'webots'):
    (OUT/folder).mkdir(parents=True, exist_ok=True)
doc = App.newDocument('DizzyReach')
doc.Label = 'Dizzy V2 • Reach • fit study'
ivory, clay, ink = (.95,.96,.95), (.35,.48,.56), (.11,.16,.20)
mint = (.38,.69,.67)
black = (.105,.13,.145)
parts, devices, links, features = [], [], {}, []
origins = dict(body=(0,0,81), yaw=(0,0,200), pitch=(0,0,258))
X,Y,Z = (1,0,0),(0,1,0),(0,0,1)


def box(pos, size, radius=0):
    shape = Part.makeBox(*size, V(*[p-d/2 for p,d in zip(pos,size)]))
    return shape.makeFillet(radius,shape.Edges) if radius else shape


def pin(pos, radius, length, axis):
    return Part.makeCylinder(radius,length,V(*pos)-V(*axis)*(length/2),V(*axis))


def shell(pos, size, radius, wall=2.4):
    return box(pos,size,radius).cut(box(pos,tuple(d-2*wall for d in size),radius-wall))


def obj(name, shape, color):
    item = doc.addObject('Part::Feature',name)
    item.Shape = shape
    if App.GuiUp:
        item.ViewObject.ShapeColor = color
    return item


def device(name, pos, size, link='body'):
    devices.append(dict(id=name, center=pos, size=size, link=link))
    entry = obj(name,box(pos,size),(.2,.48,.43))
    if App.GuiUp:
        entry.ViewObject.Transparency = 55


def emit(name, shape, link='body', color=ivory):
    shape = shape.removeSplitter()
    assert shape.isValid() and len(shape.Solids)==1, (name,shape.isValid(),[s.BoundBox for s in shape.Solids])
    features.append(obj(name,shape,color))
    mesh = MeshPart.meshFromShape(Shape=shape,LinearDeflection=.09,AngularDeflection=.22,Relative=False)
    assert mesh.isSolid(), name
    mesh.write(str(OUT/'stl'/(name+'.stl')))
    axis = [1,0,0] if link in ('pitch','body') else [0,1 if link.startswith('left') else -1,0]
    parts.append(dict(part=name,link=link,color=color,explosion_axis=axis,volume_cm3=round(shape.Volume/1000,3)))
    vertices, faces = mesh.Topology
    with (OUT/'webots'/(name+'.obj')).open('w') as stream:
        for vertex in vertices:
            stream.write('v %.8f %.8f %.8f\n'%tuple((vertex-V(*origins[link]))*.001))
        for a,b,c in faces:
            stream.write(f'f {a+1} {b+1} {c+1}\n')
    links.setdefault(link,[]).append(dict(file=name+'.obj',color=color))


def strap_plate(pos, size, slots):
    panel = box(pos,size)
    for y,z in slots:
        panel = panel.cut(box((pos[0],y,z),(10,3,9)))
    return panel


def oval(pos, radii):
    transform = App.Matrix()
    transform.A11,transform.A22,transform.A33 = radii
    part = Part.makeSphere(1).transformGeometry(transform)
    part.translate(V(*pos))
    return part


def barrel(w):
    # Large tangent radii, with planar lands at the neck and hips.
    return box((0,0,128),(122-2*w,140-2*w,146-2*w),49-w).common(
        box((0,0,139),(160,160,110-2*w)))


torso = barrel(0).cut(barrel(2.4))
for s in (-1,1):
    # Collar extends through the curved wall to support the shoulder cage.
    shoulder = pin((4,s*61,171),26,27,Y)
    torso = torso.fuse(shoulder).cut(box((6,s*50,171),(41,36,23)))
    torso = torso.cut(box((18.5,s*46,130),(18,26,55)))
    torso = torso.cut(box((-24,s*40,165),(23,22,30)))
    torso = torso.cut(box((-14,s*46,165),(3.5,17,31)))
    torso = torso.cut(pin((0,s*69,171),7,20,Y))
    torso = torso.cut(box((4,s*22,85),(14,10,9)))
    for x in (-10,20):
        torso = torso.cut(pin((x,s*22,85),1.6,10,Z))
    for y in (-9.5,9.5):
        if s>0:
            torso = torso.fuse(box((6,y,175),(37,2.8,32))).fuse(box((4,y,191),(20,2.8,4)))
torso = torso.cut(pin((0,0,193),7,10,Z)).cut(box((-22,0,193),(9,14,10)))
# Internal seam tabs for the full back service cover
for s in (-1,1):
    for z in (115,148):
        torso = torso.fuse(box((-37,s*60,z),(18,9,9)).common(barrel(0)))
        torso = torso.cut(pin((-44,s*59,z),1.6,43,X))
for y in range(-16,17,8):
    for z in (157,164):
        torso = torso.cut(pin((-55,y,z),1.6,28,X))
for y,z,r in [(30,132,9),(-30,132,6),(30,154,4)]:
    torso = torso.cut(pin((-56,y,z),r,30,X))
rear = box((-70,0,139),(62,180,130))
lid, torso = torso.common(rear), torso.cut(rear)
emit('Battery_door',lid)
device('battery_pack_2s',(-13,0,100),(48,82,26))
for name,y,z,w,h in [('classic_esp32',-31,145,32,57),('pca9685',20,131,68,29),
                       ('mcp23017',3,164,32,30),('ads1115',36,164,28,29)]:
    device(name,(-26,y,z),(18,w,h))
tray = strap_plate((-14,0,148),(2,106,66),[(y,z) for y in (-51,-13,21,55) for z in (130,165)])
tray = tray.cut(box((-14,0,178),(6,120,14))).fuse(box((-14,0,173),(2,88,12)))
for s in (-1,1):
    tray = tray.fuse(box((-14,s*60,135),(2,14,27)))
    for x in (-16.8,-11.2):
        torso = torso.fuse(box((x,s*65,135),(2,8,30)))
emit('Carrier',tray,color=ink)
device('yaw_sg90',(6,0,174),(35,15,32))
device('chest_speaker',(50,0,122),(15,30,30))
device('talk_switch',(52,0,154),(9,9,9))
for name,y,z,w,h,d in [('arm_button',30,154,9,9,9),('cut',27,132,22,26,16),('master',-30,132,16,19,15)]:
    device(name,(-54.5+d/2,y,z),(d,w,h))
for name,z,y,d,w,h in [('motor_buck',130,-46,14,23,52),('logic_buck',110,42,13,19,30),
                        ('max98357a',144,44,9,21,24),('bmi270',150,0,10,17,16),
                        ('ds3231',109,0,13,40,24),('fuse',103,-27,13,11,31)]:
    device(name,(18.5,y,z),(d,w,h))
# Front grille and concentric Talk control are independent flush inserts.
torso = torso.cut(pin((60,0,122),20.3,18,X)).cut(pin((60,0,154),9.3,18,X))
grille = pin((61,0,122),20,4,X)
for i in range(-3,4):
    for j in range(-3,4):
        y,z = i*5+(j%2)*2.5,j*4.4
        if y*y+z*z<=16.5**2:
            grille = grille.cut(pin((60,y,122+z),1.53,10,X))
emit('Speaker_grille',grille,color=clay)
emit('Talk_ring',pin((60,0,154),9,5,X).cut(pin((60,0,154),5.4,10,X)),color=mint)
emit('Talk_key',pin((60.6,0,154),5,6,X),color=ink)
front = box((60,0,139),(60,160,130))
for s in (-1,1):
    for z in (111,148):
        hole = pin((32,s*53,z),1.45,16,X)
        torso = torso.fuse(box((32,s*59,z),(12,18,8)).common(barrel(0))).cut(hole)
emit('Chest',torso.common(front))
emit('Chassis',torso.cut(front))

# The pitch support and spindle are concealed inside the helmet.
yoke = pin((0,0,201),18.5,11,Z).fuse(pin((0,0,210),13,11,Z)).cut(pin((0,0,207),6,25,Z))
for y in (-10,10):
    yoke = yoke.cut(pin((0,y,207),1.3,23,Z))
for s in (-1,1):
    yoke = yoke.fuse(box((0,s*9,236),(14,5,48)))
    yoke = yoke.fuse(pin((0,s*9,258),9,5,Y))
    for z,r in [(258,3.2),(252,1.15),(264,1.15)]:
        yoke = yoke.cut(pin((0,s*9,z),r,9,Y))
emit('Fork',yoke,'yaw',clay)
hc=(0,0,258)
head = oval(hc,(54,64,50)).cut(oval(hc,(51.6,61.6,47.6)))
head = head.cut(box((0,0,209),(67,39,43),6))
head = head.cut(pin((47,0,258),32.3,44,X))
for y in range(-12,13,6):
    for z in (252,258,264):
        head = head.cut(pin((-50,y,z),1.5,20,X))
for s in (-1,1):
    head = head.cut(box((9,s*21,305),(13,15,15),3))
    emit(('left' if s>0 else 'right')+'_crown',box((9,s*21,302.2),(12,14,2.6),1.25),'pitch',mint)
split = box((52,0,258),(100,150,130))
emit('Helmet',head.cut(split),'pitch')
emit('Faceplate',head.common(split),'pitch')
emit('Trim',pin((41,0,258),32,7,X).cut(pin((41,0,258),22.6,11,X)),'pitch',black)
device('amoled_31261',(30,0,258),(11,50,50),'pitch')
device('voice_speaker',(-43,0,258),(10,28,18),'pitch')
device('pitch_sg90',(6,29,258),(35,30,15),'pitch')
for side,s in [('left',1),('right',-1)]:
    device(side+'_touch',(9,20*s,294),(17,14,6),'pitch')
    arm,hip,foot = (side+'_'+joint for joint in ('arm','hip','ankle'))
    origins.update({arm:(0,s*90,171),hip:(0,s*34,66),foot:(0,s*34,30)})
    device(arm+'_ser0046',(6,s*50,171),(35,32,15))
    saddle = box((7,s*51.1,171),(38,33,20)).cut(box((6.5,s*49,171),(36.6,38,16)))
    saddle = saddle.cut(box((6,s*50,182),(23,38,9)))
    emit(side+'_shoulder_cage',saddle,color=ink)
    sleeve = box((0,s*90,155),(35,27,63),8)
    sleeve = sleeve.fuse(box((0,s*90,122),(26,22,45),10))
    sleeve = sleeve.cut(pin((0,s*88,171),3.2,40,Y))
    for z in (165,177):
        sleeve = sleeve.cut(pin((0,s*88,z),1.2,40,Y))
    sleeve = sleeve.cut(box((0,s*90,136),(18,14,50),6))
    sleeve = sleeve.fuse(box((0,s*90,98),(9,9,17)))
    emit(side+'_sleeve',sleeve,arm,clay)
    emit(side+'_accent',pin((0,s*105.1,171),8.5,3,Y),arm,mint)
    hand = box((0,s*90,90),(21,19,30),8)
    hand = hand.fuse(box((1,s*90,74),(19,29,23),7))
    thumb = box((3,s*105,67),(9,7,18),3)
    thumb.rotate(V(3,s*105,67),V(*X),s*18)
    hand = hand.fuse(thumb)
    for x,d in [(-10.5,16),(-3.5,20),(3.5,21),(10.5,18)]:
        digit = box((2,s*(90+x),69-d/2),(8,6.2,d),3)
        digit.rotate(V(2,s*(90+x),69),V(*Y),-9)
        hand = hand.fuse(digit)
    hand = hand.cut(box((0,s*90,96),(10,10,16)))
    hand = hand.cut(box((0,s*90,111),(40,44,24)))
    emit(side+'_hand',hand,arm,clay)
    # Hip socket open inward. Ankle socket open forward.
    device(hip+'_mg90s',(5,s*21,66),(34,30,14))
    socket = box((5,s*22,71),(40,36,26))
    socket = socket.cut(box((5,s*19,66),(35,36,15))).cut(pin((0,s*38,66),5,10,Y))
    socket = socket.cut(box((4,s*22,80),(13,10,17)))
    for x in (-10,20):
        socket = socket.cut(pin((x,s*22,79),1.6,15,Z))
    shroud = box((2,s*33,74),(58,55,39),16)
    shroud = shroud.common(box((2,s*33,74),(70,75,20)))
    shroud = shroud.cut(box((1,s*33,59),(48,49,40),5))
    socket = socket.fuse(shroud).cut(box((5,s*19,66),(35,36,15)))
    socket = socket.fuse(box((31.5,s*33,68),(8,49,31),3.8))
    socket = socket.fuse(box((6,s*33,77),(50,50,13),6).cut(box((5,s*29,74),(44,55,11))))
    socket = socket.cut(pin((0,s*38,66),5,10,Y))
    socket = socket.cut(box((0,s*48,66),(40,10,25)))
    socket = socket.cut(box((4,s*22,80),(13,10,17)))
    for x in (-10,20):
        socket = socket.cut(pin((x,s*22,79),1.6,15,Z))
    emit(side+'_socket',socket)
    device(foot+'_mg90s',(0,s*34,30),(30,34,14),hip)
    shin = box((0,s*34,32),(36,40,28)).cut(box((2,s*34,30),(36,35,15)))
    shin = shin.cut(pin((-17,s*34,30),5,9,X)).cut(box((0,s*34,42),(13,9,13)))
    shin = shin.fuse(box((0,s*48,54),(19,6,25))).fuse(pin((0,s*48,66),11,6,Y))
    for z,r in [(66,3),(59,1.2),(73,1.2)]:
        shin = shin.cut(pin((0,s*48,z),r,14,Y))
    calf = box((1,s*34,39),(45,45,48),12)
    calf = calf.cut(box((-6,s*34,38),(50,39,51)))
    calf = calf.cut(box((0,s*34,60),(55,60,18)))
    shin = shin.fuse(calf).fuse(box((18,s*34,33),(4,32,21),1.5))
    shin = shin.fuse(box((20,s*34,33),(10,40,33),4.9))
    shin = shin.cut(box((1,s*34,30),(34,35,15)))
    emit(side+'_shin',shin,hip,clay)
    shoe = box((0,s*34,4),(78,50,8),3.7)
    toe = box((1,s*34,6),(80,50,27),12)
    toe = toe.common(box((0,s*34,16),(86,60,16)))
    toe = toe.cut(box((-6,s*34,24),(64,54,30)))
    toe = toe.cut(box((-24,s*34,12),(7,22,26)))
    toe = toe.cut(box((23,s*34,12),(9,13,28)))
    emit(side+'_upper',toe,foot)
    shoe = shoe.fuse(box((-24,s*34,18),(5,20,27))).fuse(pin((-24,s*34,30),10,5,X))
    for y,r in [(0,3),(-7,1.2),(7,1.2)]:
        shoe = shoe.cut(pin((-24,s*34+y,30),r,11,X))
    shoe = shoe.cut(box((23,s*34,4),(9,13,12)))
    device(side+'_sole_switch',(23,s*34,3.5),(7,11,6),foot)
    emit(side+'_foot',shoe,foot,ink)

doc.recompute()
doc.saveAs(str(OUT/'Dizzy_Reach.FCStd'))
Part.export(features,str(OUT/'Dizzy_Reach.step'))
for path, data in [(ROOT/'components.json',dict(units='mm',origins=origins,components=devices)),
                   (OUT/'parts.json',parts),(OUT/'webots'/'links.json',links)]:
    path.write_text(json.dumps(data,indent=2)+'\n')
print(len(parts),'print solids',len(devices),'provisional component boxes')
