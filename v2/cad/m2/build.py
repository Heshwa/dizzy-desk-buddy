"""Dizzy V2 M2. Analytic FreeCAD solids, mm, +X front, +Y left, +Z up.
Rebuild in FreeCAD Python. Use model dimensions for review only.
"""
import FreeCAD as App
import Part, MeshPart
from pathlib import Path
import json, csv, math, os

root=Path(__file__).resolve().parent
out=root/'output'
(out/'STL').mkdir(parents=True,exist_ok=True)
doc=App.newDocument('Dizzy_M2')
V=App.Vector
X,Y,Z=V(1,0,0),V(0,1,0),V(0,0,1)
white=(.92,.94,.94)
blue=(.30,.42,.50)
ink=(.11,.16,.19)
green=(.34,.78,.71)
rubber=(.08,.10,.115)
groups={}
parts=[]
hardware=[]
objs=[]
envelopes=[]
fasteners=[]
pivots={'body':[0,0,114],'yaw':[0,0,212],'pitch':[0,0,274]}
for side,s in [('left',1),('right',-1)]:
    pivots.update({side+'_arm':[0,s*92,184],side+'_hip':[0,s*66,102],side+'_ankle':[0,s*66,36]})


def box(loc,size,r=0):
    b=Part.makeBox(*size,V(*[x-y/2 for x,y in zip(loc,size)]))
    return b.makeFillet(r,b.Edges) if r else b


def pin(loc,r,d,axis=Z):
    return Part.makeCylinder(r,d,V(*loc)-axis*(d*.5),axis)


def ring(loc,r,inner,d,axis=Z):
    return pin(loc,r,d,axis).cut(pin(loc,inner,d+2,axis))


def form(rows):
    # Closed ellipse sections. Radii along X and Y, optionally offset in X or Y.
    wires=[]
    for z,a,b,*offset in rows:
        x,y=(offset+[0,0])[:2]
        center=V(x,y,z)
        edge=Part.Ellipse(center,max(a,b),min(a,b)).toShape()
        if b>a:
            edge.rotate(center,Z,90)
        wires.append(Part.Wire([edge]))
    return Part.makeLoft(wires,True,False,False,4)


def ellipsoid(center,radii):
    mat=App.Matrix()
    mat.A11,mat.A22,mat.A33=radii
    shape=Part.makeSphere(1).transformGeometry(mat)
    shape.translate(V(*center))
    return shape


def make_obj(group,name,shape,col):
    if group not in groups:
        groups[group]=doc.addObject('App::DocumentObjectGroup',group)
    feat=doc.addObject('Part::Feature',name)
    feat.Label=name
    feat.Shape=shape
    groups[group].addObject(feat)
    if App.GuiUp:
        feat.ViewObject.ShapeColor=col
        if group=='Purchased': feat.ViewObject.Transparency=42
    return feat


def add(name,shape,link='body',color=white,fit=''):
    print('part',name,flush=True)
    refined=shape.removeSplitter()
    if refined.isValid(): shape=refined
    if not shape.isValid(): shape.check(True)
    assert shape.isValid() and len(shape.Solids)==1,(name,shape.isValid(),[s.BoundBox for s in shape.Solids])
    shape=shape.Solids[0]
    obj=make_obj(link,name,shape,color)
    obj.addProperty('App::PropertyString','AssemblyNote','Dizzy')
    obj.AssemblyNote=fit
    objs.append(obj)
    mesh=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.08,AngularDeflection=.21,Relative=False)
    assert mesh.isSolid(),name
    mesh.write(str(out/'STL'/(name+'.stl')))
    parts.append(dict(name=name,link=link,color=color,volume_mm3=round(shape.Volume,3),
                      centroid=list(shape.CenterOfMass),fit=fit))


def unit(name,center,size,link='body',mass=5,mount='',radius=0):
    shape=pin(center,radius,size[0],X) if radius else box(center,size)
    feat=make_obj('Purchased',name,shape,(.19,.54,.45))
    envelopes.append(feat)
    hardware.append(dict(name=name,center=center,size=size,link=link,grams=mass,mount=mount,radius=radius))


def screw(name,count,size,method):
    fasteners.append([name,count,size,method])


def bore(shape,locations,r,d,axis):
    for p in locations:
        shape=shape.cut(pin(p,r,d,axis))
    return shape


# Split at two service seams. Broad midsection for the serviceable pack.
skin=[(72,15,21),(77,29,39),(86,41.5,55),(100,51,61),(119,59,66),(145,62,69),(171,59,66),
      (190,51,56),(203,37,43),(211,25,33)]
outer=form(skin)
inner=form([(max(74.4,min(z,208.6)),a-2.6,b-2.6) for z,a,b in skin])
shell=outer.cut(inner)
# Split the same curved surface at the service line. Keep the lower pan removable.
body=shell.cut(box((0,0,51),(160,180,99)))
tray=shell.common(box((0,0,51),(160,94,98.5)))
# Independent front grille and Talk button.
body=body.fuse(ring((56,0,136),25,21.5,6,X))
body=body.fuse(ring((55,0,170),11.7,8,4,X))
body=body.cut(pin((68,0,136),23.3,18,X)).cut(pin((65,0,170),10.6,16,X))
body=body.cut(pin((60,0,136),21.5,22,X)).cut(pin((57,0,170),8,28,X))
grille=pin((61,0,136),23,4,X)
for i in range(-3,4):
    for j in range(-3,4):
        y,z=i*6.15+(j%2)*3.075,j*5.35
        if y*y+z*z<19.3**2:
            grille=grille.cut(pin((61,y,136+z),1.7,9,X))
add('Grille',grille,color=blue,fit='Bond to lip after speaker test')
add('Talk_ring',ring((60,0,170),10.25,6.2,6,X),color=green)
add('Talk_key',pin((60,0,170),5.9,8,X).fuse(pin((56.3,0,170),7,1,X)),color=ink)
unit('Talk',(51.05,0,170),(9,9,9),mount='Behind return key')
unit('Music_speaker',(51,0,136),(14,29,29),mass=15,mount='Rear shoulder of grille',radius=14.5)
add('Music_seat',ring((53,0,136),18,15,11,X),color=ink,fit='Bond to rear of grille, thin foam gasket')
# Side slots for arm cables and servo masters.
for side,s in [('left',1),('right',-1)]:
    # Fixed white collar keyed into torso. Axial datum at 73.
    collar=pin((0,s*60,184),20,26,Y)
    body=body.fuse(collar)
    body=body.cut(box((0,s*50,178),(18,40,37)))
    body=body.cut(pin((0,s*71,184),6.2,11,Y))
    body=body.cut(box((0,s*36,167),(13,16,7)))
    # Strap channels in the shoulder wall. Long servo axis is vertical.
    for x in (-11.7,11.7):
        body=body.cut(box((x,s*56,180),(2.7,5,31)))
    unit(side+'_SER0046',(0,s*52,178),(14,34,35),mass=13,mount='Shoulder pocket, shaft outward')
    # Narrow the torso below the hip arch for swinging shin cheeks.
    body=body.cut(box((0,s*80,96),(101,66,54)))
    bulk=box((3,s*27,102),(45,52,26),4)
    bulk=bulk.cut(box((6,s*20,102),(36,64,16))).cut(pin((0,s*51,102),6,12,Y))
    body=body.fuse(bulk)
    body=body.cut(box((6,s*25,102),(36,53,16))).cut(pin((0,s*51,102),6,10,Y))
    unit(side+'_hip_MG90S',(6,s*35,102),(34,30,14),mass=14,mount='Insert through underside before retaining plate')
    # Service access through the lower face, two screws per removable strap.
    body=body.cut(box((6,s*32,86),(36,36,19)))
    body=body.fuse(box((27,s*32,98),(6,14,18)))
    body=body.cut(box((6,s*32,83.5),(51,16,11)))
    strap=box((6,s*32,87.4),(48,12,3))
    strap=strap.fuse(box((6,s*32,91.5),(33,12,6)))
    for x in (-15,27):
        body=body.cut(pin((x,s*32,90),1.1,23))
        strap=strap.cut(pin((x,s*32,87),1.4,8))
    add(side+'_hip_clamp',strap,color=ink,fit='Shim to measured motor height')
    screw(side+' hip clamp',2,'M2.5 x 10','Check pilot and clamp preload')
    # Thigh cap wraps the joint. Recess clears the rotating calf.
    cap=ellipsoid((0,s*60,99),(31,22,48))
    cap=cap.common(box((0,s*62,124),(66,50,47)))
    cap=cap.cut(ellipsoid((0,s*60,99),(28.8,19.8,45.8)))
    cap=cap.cut(form([(z,a+.35,b+.35) for z,a,b in skin])).cut(box((0,s*48,106),(58,11,22)))
    cap=cap.cut(box((0,s*58,108),(26,9,18)))
    # Restore the front and rear curved cheeks around the hip servo apertures.
    cheek=outer.cut(inner).common(box((0,s*68,111.6),(98,41.5,22.2)))
    cheek=cheek.cut(box((2,s*50,108),(53,8,16)))
    cheek=cheek.cut(box((0,s*57,107),(28,19,22)))
    cheek=cheek.cut(box((0,s*49,124),(101,10,8)))
    cheek=cheek.cut(box((0,s*58,100),(34,12,6),2))
    add(side+'_waist',cheek,fit='Serviceable infill between cowl and torso')
    add(side+'_hip_cowl',cap,fit='Bond to flank after joint setup')
    # Body feedthrough to the two ankle leads.
    body=body.cut(box((-19,s*43,112),(8,21,8)))

# Braces tie the lower shell to the hip beam without blocking the centre bay.
for s in (-1,1):
    # Join both ribs to the fixed motor carrier above the saddle, leaving the cable passage.
    body=body.fuse(box((-17,s*41,102),(6,7,8)))
    body=body.fuse(box((27.75,s*41,109),(7.5,7,7)))
    body=body.fuse(box((-19,s*44,102),(6,5,39)).common(outer))
    body=body.fuse(box((30,s*44,104),(5,6,36)).common(outer))
    body=body.cut(box((2,s*54,87),(56,17,21)))
    body=body.fuse(box((21,s*47.7,164),(23,3.8,4)))
    body=body.fuse(box((11.5,s*45.5,164),(5,6,4)))
    for z in (123,171):
        body=body.fuse(box((11.5,s*42,z-3),(6,5,14)))
        body=body.cut(pin((11.5,s*42,z),1.1,10,X))
screw('Logic rack',4,'M2.5 x 8','Pilot diameter trial required')
# Neck motor cradle and offset harness opening.
for y in (-10,10):
    body=body.fuse(box((6,y,193),(36,3,31)))
body=body.cut(pin((0,0,209),7,10)).cut(box((-19,0,207),(10,13,21)))
body=body.cut(box((6,0,191),(36,16,33)))
unit('yaw_SG90',(6,0,192),(34,14,30),mass=10,mount='Top cradle')
# Four attachment bosses at each seam. Opposite threaded halves are drilled
# separately. Clearance side takes a screw from the outside.
for face in (-1,1):
    for s in (-1,1):
        for z in (125,162):
            y=s*46
            if face==1:
                # Matched removable adhesive dots over the recessed front screws.
                dot=outer.cut(form([(v,a-.7,b-.7) for v,a,b in skin]))
                dot=dot.common(pin((40,y,z),3.1,37,X))
                name=('left' if s>0 else 'right')+('_upper' if z>150 else '_lower')+'_plug'
                add(name,dot,fit='Removable curved fastener cap. Check countersink and adhesive thickness.')
            boss=box((face*35,s*47.6,z),(19,11.8,9)).common(outer)
            body=body.fuse(boss)
            if face==1:
                body=body.cut(pin((40,y,z),3.38,37,X).cut(form([(v,a-.95,b-.95) for v,a,b in skin])))
            body=body.cut(pin((face*35,y,z),1.12,30,X))
            body=body.cut(pin((face*50,y,z),1.52,30,X))
    screw('Rear cover' if face<0 else 'Front cover',4,'M2.5','Confirm engagement or heat-set pilot in coupon')
# Arm, master and independent power cut on the rear cover.
for y,z,r in [(-24,143,6.3),(24,143,8.6),(0,149,3.4)]:
    body=body.cut(pin((-56,y,z),r,27,X))
for y in range(-20,21,8):
    for z in (174,180):
        body=body.cut(pin((-52,y,z),1.6,24,X))
unit('Master',(-43,-24,143),(14,16,18),mass=7,mount='Rear round switch')
unit('Stop',(-42,24,143),(16,20,22),mass=12,mount='Rear latching disconnect plus sense')
unit('Arm_switch',(-54,0,149),(8,9,9),mount='Rear momentary')
# Battery bed and compression strap windows, accessible with rear shell off.
bed=box((-11,0,117),(50,78.4,2.4))
for y in (-24,24):
    for x in (-31.6,9.6):
        bed=bed.cut(box((x,y,117),(3,11,6)))
# Clear 9 mm straps. End stops retain the pack laterally but leave the rear slide open.
for side in [-1,1]:
    bed=bed.fuse(box((-11,side*36.6,122),(36,2.5,10),1))
add('Battery_bed',bed,color=blue,fit='9 mm insulating straps through four slots. End rails leave 70.7 mm clear.')
unit('Pack_liner',(-11,0,119.25),(36,68,2),mass=2,mount='Compliant liner on flat bed, keep strap slots open')
unit('Pack',(-11,0,130.25),(37.5,69,19.5),mass=92,mount='GEB 2S1P 1500 mAh 10C protected. Maximum dimensions, nominal mass. Leads and plug separate.')
# Vertical strap rack for the driver. Allow board, headers and terminal.
shelf=box((-.65,-5,146.6),(30.4,87,2))
for x in (-12.9,12.9):
    for y in (-36,-15,12,27):
        shelf=shelf.cut(box((x,y,146.6),(2.2,8,5)))
shelf=shelf.fuse(box((-14.6,0,150),(2.8,70,7)))
add('Power_shelf',shelf,color=blue,fit='Bond to rack, seat removable driver plate with strips')
driver=box((-17,0,169.5),(2,77,34))
for y in (-31,31):
    driver=driver.cut(box((-17,y,169.5),(6,3,24)))
add('Driver_carrier',driver,color=ink,fit='PCA faces rear, remove plug before cover service')
unit('PCA9685',(-28,0,169.5),(18,67,29),mass=16,mount='Driver carrier')
unit('Leg_regulator',(0,-25,154),(23,42,12),mass=12,mount='Power shelf, four MG90S only')
unit('Upper_regulator',(0,17,154),(23,40,12),mass=12,mount='Two neck and two shoulder servos only')
unit('Logic_regulator',(0,16,169),(16,28,14),mass=6,mount='Separate logic branch')
unit('RTC',(40,0,170),(11,33,20),mass=6,mount='Cell outward')
unit('MAX98357A',(0,-23,171),(12,20,18),mount='I2S amplifier')
unit('Fuse',(-44,0,126),(13,29,10),mount='Inside removable rear cover')
# Removable forward electronics plate and fastener lands.
plate=box((16,0,147),(2.5,90,56))
for y in (-37,-8,29,38):
    for z in (127,160):
        plate=plate.cut(box((16,y,z),(7,2.6,13)))
for y in (-42,42):
    for z in (123,171):
        plate=plate.cut(pin((16,y,z),1.55,6,X))
add('Logic_rack',plate,color=ink,fit='Mount on insulated spacers with ties through slots')
unit('WROOM',(26,-25,144),(15,32,57),mass=14,mount='Logic rack, USB downward')
unit('MCP23017',(26,10,151),(15,31,30),mass=7,mount='Logic rack')
unit('ADS1115',(26,10,126),(15,28,20),mount='Logic rack')
unit('BMI270',(24,36,143),(11,16,20),mass=3,mount='Body datum, Z upright')
# Leave the pack slot clear when the rear panel is off.
rear=box((-74,0,144),(78,180,165))
front=box((74,0,144),(78,180,165))
# Clear the bearing and strap volumes beneath both removable hip covers.
for sign in (-1,1):
    tray=tray.cut(box((3,sign*32,101),(46,54,25.8),1.5))
    tray=tray.cut(box((6,sign*32,94),(49,13,17),.6))
    tray=tray.cut(box((27,sign*32,98),(7,15,19)))
    tray=tray.cut(box((-19,sign*44,102),(7,6,40)))
    tray=tray.cut(box((30,sign*44,104),(6,7,37)))
    # Recess the inside edge where the rotating calf crosses the underside.
    tray=tray.cut(box((0,sign*50,80),(38,13,18),4))
tray=max(tray.Solids,key=lambda x:x.Volume)
add('Belly_pan',tray,fit='Remove before releasing the hip clamps')
# Wrap the two small lower seam corners onto the removable back panel.
spine=body.cut(front).cut(rear)
pieces=sorted(spine.Solids,key=lambda x:x.Volume,reverse=True)
back=body.common(rear)
for tip in pieces[1:]:
    assert tip.Volume < 80 and tip.CenterOfMass.x < -30
    back=back.fuse(tip)
add('Service_cover',back)
add('Breastplate',body.common(front))
add('Spine',pieces[0])
# Lower cowl returns follow the leg opening. They attach to the fixed side above the hip.
for side,s in [('left',1),('right',-1)]:
    guard=form([(81,32,26,0,s*59),(88,32.1,26,0,s*59),(100.2,31.7,25,0,s*59)])
    guard=guard.cut(form([(80,30.3,24.3,0,s*59),(88,30.4,24.3,0,s*59),(101,30,23.3,0,s*59)]))
    guard=guard.common(box((0,s*65,91),(70,35.5,22)))
    trim=box((0,s*57.75,102),(80,21,36),8)
    guard=guard.common(trim)
    for direction,u in [('front',1),('rear',-1)]:
        part=guard.common(box((u*26,s*58,91),(33,36,22)))
        add(side+'_'+direction+'_skirt',part,fit='Bond to fixed cowl upper edge with adhesive film after commissioning the horn.')

# Internal fork and rounded helmet
P='pitch'
fork=ring((0,0,218),19,6.5,10)
for s in (-1,1):
    fork=fork.fuse(box((0,s*9,247),(17,5,54)))
    fork=fork.fuse(pin((0,s*9,274),10,5,Y))
    for z,r in [(274,3.2),(267,1.25),(281,1.25)]:
        fork=fork.cut(pin((0,s*9,z),r,12,Y))
    fork=fork.cut(pin((s*8, s*10,218),1.3,16))
fork=fork.cut(box((-16,0,218),(12,15,15)))
collar=ring((0,0,229),17.9,15.8,11.5).cut(box((-16,0,229),(22,29,16)))
add('Neck_shield',collar,'yaw',ink,'Conceals drive on front. Keep rear lead free')
add('Pitch_fork',fork,'yaw',blue,'Two horn screws and opposing support pivot')
screw('Yaw horn',2,'M2','Use only after matching supplied horn')
hc=(0,0,274)
head=ellipsoid(hc,(60,70,55)).cut(ellipsoid(hc,(57.6,67.6,52.6)))
head=head.cut(box((0,0,221),(82,43,44),6))
head=head.cut(box((-41,0,224),(30,29,36),4))
head=head.cut(pin((54,0,274),39.6,41,X))
for y in range(-12,13,6):
    for z in (268,274,280):
        head=head.cut(pin((-57,y,z),1.4,18,X))
for s in (-1,1):
    # Conformal touch windows recessed 0.30 mm. Rounded aperture and 0.30 mm side gap.
    # Retaining land follows the inside of the helmet instead of projecting above it.
    window=box((18,s*22,322),(17,16,32),5.8)
    head=head.cut(window)
    patch=ellipsoid(hc,(59.7,69.7,54.7)).cut(ellipsoid(hc,(56,66,51)))
    cap=patch.common(box((18,s*22,322),(16.4,15.4,32),5.5))
    land=ellipsoid(hc,(57.25,67.25,52.25)).cut(ellipsoid(hc,(56,66,51)))
    cap=cap.fuse(land.common(box((18,s*22,322),(20,19,32),6.5)))
    key=('left' if s==1 else 'right')
    add(key+'_crown',cap,P,(.49,.73,.70),'Inner flange bonded under crown. Continuous surface, capacitive input.')
    unit(key+'_touch',(18,s*22,309.5),(17,15,5),P,2,'Support board behind crown. Check electrode coupling and adjust before bonding.')
# Split at equator, with four ears and registration holes.
for s in (-1,1):
    for z in (250,298):
        lug=box((0,s*55,z),(16,10,9),1)
        head=head.fuse(lug).cut(pin((0,s*55,z),1.4,21,X))
screw('Helmet seam',4,'M2.5','Internal tabs, confirm driver access on sample')
# The pitch drive case seats on a padded shelf and drives the fork on its inside face.
bridge=box((-6,35,263),(39,40,3)).fuse(box((-6,52,275),(39,4,26)))
bridge=bridge.fuse(box((-5,58,274),(21,11,10)))
bridge=bridge.cut(box((-6,31,263),(12,26,8)))
bridge=bridge.fuse(box((-6,35,285),(39,40,3)).cut(box((-6,31,285),(12,26,8))))
bridge=bridge.cut(box((-6,29,274),(36,33,16)))
add('Pitch_saddle',bridge,P,ink,'Tie through slots and bond rear land')
unit('pitch_SG90',(-6,30,274),(34,30,14),P,10,'Shaft points toward fork')
# Opposite trunnion takes a through pin and spacer.
post=ring((0,-38,274),6,2,48,Y)
add('Trunnion',post,P,blue,'Fit pin after confirming alignment')
unit('Voice_speaker',(-48,0,274),(10,27,18),P,8,'Rear vent with foam seat')
front=box((43,0,274),(86,160,130))
add('Helmet_rear',head.cut(box((42.9,0,274),(86,160,130))),P)
add('Helmet_front',head.common(front),P)
# Bare Waveshare stack, profile from manufacturer's drawing. Rear-view bosses.
# Glass surface at x=49. M2 standoffs finish at x=38.60.
unit('AMOLED_31261',(43.8,0,274),(10.4,48.96,48.96),P,25,'Three M2.0-H3.5 standoffs',24.48)
unit('H2_plug',(31.5,0,255.32),(13,22,6),P,2,'Right angle 8-way plug keep-out')
unit('USB_C',(44,-25.1,274),(7,1,10),P,0,'Allow plug with display removed')
bezel=ring((47,0,274),39.3,24.95,6,X).fuse(ring((40,0,274),39.3,36.8,10,X))
bezel=bezel.cut(box((45,-25,274),(7,3,12)))
# Recess the annular optical mask over the fasteners. Touch glass remains uncovered.
# Radius the nose into the helmet, preserving its wider horizontal contours.
# An elliptical shoulder keeps the horizontal edge flush with the wider shell.
lip=form([(x,ry,rz) for x,ry,rz in [
    (32,39.7,39.7),(40,39.65,39.6),(43,39.62,39.36),(46,39.58,38.3),
    (48,39.55,36.7),(49.4,39.28,34.3),(49.9,38.8,32.7),(50,38.2,31.9)]])
lip.rotate(V(0,0,0),Y,90)
lip.rotate(V(0,0,0),X,90)
lip.translate(V(0,0,274))
bezel=bezel.common(lip)
bezel=bezel.cut(pin((51,0,274),30.95,4.0,X))
for s in (-1,1):
    for z in (262,286):
        bezel=bezel.cut(pin((47,s*25,z),1.65,12,X))
add('Lens_trim',ring((49.58,0,274),30.75,29.95,.8,X),P,white,'Inset perimeter strip bonded in recess')
add('Visor_mask',ring((49.58,0,274),29.8,23.3,.8,X),P,(.001,.001,.001),'Removable flat black insert, 46.6 mm clear aperture.')
add('Display_bezel',bezel,P,white,'Bond skirt at 0.3 mm radial gap after microphone and USB checks')
seat=ring((36.8,0,274),30,26,3,X)
holes=[(0,20.50),(-13.75,-14.70),(13.75,-14.70)]
for y,z in holes:
    # Individual ears keep clear of H2 and the speaker plug.
    seat=seat.fuse(box((36.8,y*1.31,274+z*1.26),(3,6 if not y else 14,15)))
    seat=seat.cut(pin((37,y,274+z),1.15,8,X))
seat=seat.cut(box((37,0,255.32),(7,22.5,7)))
for s in (-1,1):
    seat=seat.fuse(box((40,s*29,274),(8,4,10)))
    for z in (262,286):
        seat=seat.cut(pin((37,s*25,z),1.09,8,X))
screw('Display bezel',4,'M2.5','Measure stack before selecting length')
add('Display_retainer',seat,P,ink,'M2 clearance Ø2.3. Shim 0.3 mm to actual board height')
screw('AMOLED standoffs',3,'M2','Measure available thread. Include insulating washers')

# Armature, X-forward. Split cuff at the wrist and a keyed, pinned palm.
for side,s in [('left',1),('right',-1)]:
    A,H,F=side+'_arm',side+'_hip',side+'_ankle'
    def profile(rows):
        return form([(z,xr,yr,x,s*y) for z,xr,yr,x,y in rows])
    upper=box((0,s*92,177),(33,31,45),9)
    fore=profile([(99,11,11,7,102),(111,10.2,9.8,3,100),(134,13,11,0,98),
                  (147,14,13,0,95),(158,17,16,0,93),(168,15,14,0,92)])
    arm=upper.fuse(fore)
    arm=arm.cut(box((0,s*92,174),(23,21,44),5))
    arm=arm.cut(box((1,s*96,140),(13,10,40),4))
    arm=arm.cut(box((6,s*101,105),(9,9,15)))
    # Horn plate, access through the outboard wall, removable cosmetic cap.
    arm=arm.fuse(pin((0,s*78,184),12,5,Y))
    arm=arm.cut(pin((0,s*92,184),3,56,Y))
    for z in (177,191):
        arm=arm.cut(pin((0,s*92,z),1.25,52,Y))
        arm=arm.cut(pin((0,s*107,z),2.7,11,Y))
    arm=arm.cut(pin((6,s*102,105),1.22,34,Y))
    add(side+'_sleeve',arm,A,blue,'Horn recessed inboard. Fit before cap')
    add(side+'_disc',pin((0,s*109,184),10.6,3,Y),A,green,'Removable adhesive')
    hand=box((16,s*103,103),(26,27,13),5).fuse(box((9,s*102,106),(16,15,7),3))
    hand=hand.fuse(box((6,s*101,115),(8.4,8.4,15)))
    hand=hand.cut(pin((6,s*102,116),1.22,34,Y))
    for dy,length in [(-9.15,14),(-3.05,17),(3.05,17.6),(9.15,14.5)]:
        tip=box((21,s*(103+dy),102-length/2),(7,5.5,length),2.65)
        tip.rotate(V(21,s*(103+dy),101),Y,-11)
        hand=hand.fuse(tip)
    thumb=box((14,s*90,99),(8,6,15),2.7)
    thumb.rotate(V(14,s*90,99),Y,-20)
    hand=hand.fuse(thumb)
    hand.translate(V(0,0,-11))
    add(side+'_hand',hand,A,blue,'0.3 mm per side at key. Fit 2 mm pin')
    screw(side+' wrist',1,'2 mm dowel','Check retention after cycling')
    screw(side+' shoulder',2,'M2','Confirm horn centres and spline screw')

    # Tapered, hollow lower leg and separate ankle cassette. The socket opens forward.
    calf=profile([(49,17,17,0,66),(58,20,20,0,66),(76,23,22,0,66),(88,21,20,0,66)])
    inner=profile([(48,14,14,0,66),(58,17,17,0,66),(76,20,19,0,66),(89,18,17,0,66)])
    calf=calf.cut(inner)
    drive=box((0,s*58,90),(21,5,26)).fuse(pin((0,s*58,102),11,5,Y))
    for z,r in [(102,3.1),(95,1.2),(109,1.2)]:
        drive=drive.cut(pin((0,s*58,z),r,10,Y))
    top=pin((0,s*66,84),19,3).cut(pin((0,s*70,84),6,8))
    guard=profile([(84,20,19,0,66),(91,20,18,0,66),(99,15,13,0,66)])
    guard=guard.cut(profile([(83,17,16,0,66),(91,17,15,0,66),(100,12,10,0,66)]))
    guard=guard.cut(box((0,s*53,95),(26,17,23)))
    calf=calf.fuse(top).fuse(drive).fuse(guard)
    ankle=box((0,s*69,39),(36,42,30),5)
    ankle=ankle.cut(box((2,s*69,36),(36,36,16)))
    ankle=ankle.cut(pin((-17,s*66,36),5,12,X))
    ankle=ankle.cut(box((0,s*70,50),(12,14,14)))
    for y in (56,82):
        ankle=ankle.cut(box((1,s*y,46),(24,3,8)))
    calf=calf.fuse(ankle)
    cover=box((0,s*69,39),(46,47,36),11)
    cover=cover.cut(box((0,s*69,39),(37,43,32),4.7))
    cover=cover.cut(box((-15,s*69,39),(28,60,46)))
    cover=cover.cut(pin((0,s*66,57),21,12))
    add(side+'_ankle_door',cover,H,blue,'Removable tape over servo bay after retention test')
    add(side+'_calf',calf,H,blue,'Fit ankle motor through front. Route leads through top')
    unit(side+'_ankle_MG90S',(0,s*69,36),(30,34,14),H,14,'Shaft faces rear')
    # Rounded toe and sole. Ankle bracket is on the rear of the shoe, with an open cuff.
    # Use the same toe profile on both sides of the parting plane.
    blank=box((12,s*66,5),(101,62,37),16)
    sole=blank.common(box((12,s*66,3),(105,66,6)))
    sole=sole.makeFillet(1.6,[e for e in sole.Edges if e.BoundBox.ZMax<.001])
    sole=sole.cut(box((9,s*66,4),(10,15,12)))
    shoe=blank.common(box((12,s*66,20),(105,66,28)))
    shoe=shoe.cut(box((-4,s*67,29),(57,59,31),5))
    shoe=shoe.cut(box((44,s*66,10),(22,42,12),5))
    shoe=shoe.cut(box((-1,s*67,7),(36,50,8),3))
    shoe=shoe.cut(box((9,s*66,9),(10,15,12)))
    shoe=shoe.cut(box((0,s*66,26),(47,54,23),3))
    shoe=shoe.cut(box((-25,s*66,16),(10,26,32)))
    stem=box((-24,s*66,20),(5,23,32)).fuse(pin((-24,s*66,36),11,5,X))
    for dy,r in [(0,3),(-7,1.25),(7,1.25)]:
        stem=stem.cut(pin((-24,s*(66+dy),36),r,10,X))
    # Roll-clear lower cuff around the longitudinal ankle axis.
    for x in (-9,10):
        sole=sole.cut(box((x,s*66,6),(15,50,7),2))
    sole=sole.fuse(stem)
    for x in (32,49):
        for y in (49,83):
            sole=sole.cut(pin((x,s*y,4),1.45,12))
            sole=sole.cut(pin((x,s*y,1),2.55,3))
            shoe=shoe.cut(pin((x,s*y,9),1.05,9))
    add(side+'_sole',sole,F,ink,'Recess screw heads below sole. Bond nonslip pads')
    add(side+'_shoe',shoe,F,white,'Test switch travel before fitting')
    # The switch now sits over the existing contact patch. Its pad boss is in pads.py.
    unit(side+'_sole_switch',(9,s*66,5),(8,13,9),F,2,'Compression boss on top of tread. Verify force and travel under real loads.')
    screw(side+' sole',4,'M2.5','Fit depth to pilot, verify toe thickness')
    screw(side+' hip and ankle',4,'M2','Confirm horn centres, spline screws supplied')

doc.recompute()
def save_csv(path,rows):
    with path.open('w',newline='') as f:
        csv.writer(f).writerows(rows)

outdata=dict(pivots=pivots,parts=parts,hardware=hardware)
(out/'assembly.json').write_text(json.dumps(outdata,indent=2)+'\n')
save_csv(out/'Fasteners.csv',[['Joint','Quantity','Nominal screw','Confirm before ordering']]+fasteners)
save_csv(out/'Envelopes.csv',[['Item','Joint','X mm','Y mm','Z mm','Depth X','Width Y','Height Z','Mass allowance g','Mount']]+
    [[u['name'],u['link'],*u['center'],*u['size'],u['grams'],u['mount']] for u in hardware])
if not os.getenv('M2_QUICK'):
    doc.saveAs(str(out/'Dizzy_M2.FCStd'))
    import tempfile,shutil
    with tempfile.TemporaryDirectory() as td:
        for name,features in [('Dizzy_M2.step',objs),('M2_with_envelopes.step',objs+envelopes)]:
            staged=Path(td)/name
            Part.export(features,str(staged))
            assert b'END-ISO-10303-21;' in staged.read_bytes()[-120:]
            shutil.copyfile(staged,out/(name+'.partial'))
            (out/(name+'.partial')).replace(out/name)
print(len(parts),'single solids,',len(hardware),'envelopes')
