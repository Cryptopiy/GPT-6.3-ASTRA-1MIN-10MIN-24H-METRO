"""First aid cabinet and single-use pressure cartridge of the station.
Dimensions are in millimetres. Positive Z faces the user on the wall.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from smithy import *

colors.update(dict(ivorycase='dcceaf',medicine='1a5756',opalgreen='61db60',
    sediment='342a25',wavetag='d19d38',ochreclip='8f6e3d',capsafety='d24a16',capwhite='dfcba2',
    capblack='201d1a',capclear='9f4e0a',serum='ffac28',spruce='124a4e'))

X0=-57.
Y0=-133.
Z0=108.

def body(p):
    # Deep drawn shell. The front rim rolls around the mouth and returns
    # right to the back wall. No flat rectangle on top of the recess.
    profile=[
        (0.,0.,199.,255.,47.,4.,.0,.41,'sediment'),
        (0.,0.,199.,255.,47.,9.,.1,.42,'sediment'),
        (0.,0.,202.,258.,49.,11.,.79,.641,'sediment'),
        (0.,0.,205.,261.,52.,13.,.84,.77,'ivorycase'),
        (0.,0.,208.,264.,55.,19.,.36,.926,'ivorycase'),
        (0.,0.,208.,264.,55.,24.,.06,.977,'ivorycase'),
        (0.,0.,208.,264.,55.,114.,.16,1.,'ivorycase'),
        (0.,0.,206.,262.,53.,122.,.38,1.,'ivorycase'),
        (0.,0.,202.,258.,49.,126.,.74,1.,'ivorycase'),
        (0.,0.,197.,253.,44.,128.,.87,1.,'ivorycase'),
        (0.,0.,192.,248.,39.,129.,.143,1.,'ivorycase'),
        (X0,Y0,108.,114.,42.,129.,.03,.96,'ivorycase'),
        (X0,Y0,104.,110.,38.,128.,.73,.93,'ivorycase'),
        (X0,Y0,101.,107.,35.,125.,.847,.84,'ivorycase'),
        (X0,Y0,99.,105.,33.,119.,.43,.814,'tin'),
        (X0,Y0,99.,105.,33.,49.,.071,.85,'tin'),
        (X0,Y0,96.,102.,30.,41.,.024,.82,'tin'),
        (X0,Y0,88.,94.,22.,37.,.023,.631,'tin'),
        (X0,Y0,82.,88.,16.,36.,.0,.73,'plate')]
    lines=[]
    for i,(x,y,a,b,r,z,wear,ao,k) in enumerate(profile):
        ring=[]
        xy=rounded_profile(a,b,r,r,9)
        for j,(xx,yy) in enumerate(xy):
            ring.append(p.point((x+xx,y+yy,z),None,wear,ao))
        if i:
            p.mat(k)
            p.connect([lines[-1],ring])
        lines.append(ring)
    p.face(*lines[-1])
    p.mat("sediment")
    p.face(*lines[0][::-1])
    for s in [-1,1]:
        for t in [-1,1]:
            centre=V((s*181.,t*229.,129.))
            p.fastener(centre,Z,6.12,'ochreclip')
            u=V((s*203.,t*173.,6.))
            p.block(u,(64.,37.,12.),'plate',5.81)
            p.fastener(u+X*(s*18.)+Z*6.,Z,8.,'brass')
    # Ribbed rubber conduit. Its return bend passes behind the hand rail.
    end=V((-101.,-264.,46.))
    p.barrel(end-Y*11.,end+Y*7.,21.2,'plate',8,lip=2.14)
    p.barrel(end-Y*18.,end-Y*9.,16.8,'brass',20,lip=1.6)
    p.barrel(end-Y*26.,end-Y*13.,13.02,'rubber',27)
    ps=cubic(end-Y*20.,end-Y*146.,(-172.,-304.,68.),(-172.,-322.,-18.),32)
    p.trail(ps,10.18,'rubber',16)
    for i,q in enumerate(ps[1:-1]):p.rim(q,ps[i+2]-ps[i],10.08,1.276,'rubber',14,5)
    p.block((-172.,-322.,3.),(48.,46.,18.),'plate',8.4)
    p.barrel((-172.,-322.,4.),(-172.,-322.,16.),17.,'brass',10,lip=2.1)

def door(p):
    out=[(-116.,239.),(175.,239.),(175.,-52.),(78.,-52.),(46.,-7.),(-116.,-7.)]
    radii=[35.,33.,32.,28.,24.,25.]
    p.face2((0,0,131.3),Z,X,out,'sediment',5.72,1.7,radii,7)
    p.face2((1.,1.,140.),Z,X,[(x*.977,y*.976) for x,y in out],'medicine',8.46,3.546,[v*.97 for v in radii],8)
    # The cream cross stands just proud of the enamel.
    cross=[(-20.,62.),(20.,62.),(20.,20.),(62.,20.),(62.,-20.),(20.,-20.),
        (20.,-62.),(-20.,-62.),(-20.,-20.),(-62.,-20.),(-62.,20.),(-20.,20.)]
    p.face2((34.,91.,141.12),Z,X,cross,'ivorycase',1.331,.44,1.832)
    p.block((33.,197.,142.),(195.,43.,6.),'ochreclip',2.93,steps=4)
    for sign in (-1,1):p.fastener((33.+sign*86.31,197.,145.7),Z,4.12,'brass')
    # Caution triangle for submerged works. Its enamel is scuffed away
    # over the ridge and around two small screws.
    flag=[(-53.,-37.),(.0,53.),(53.,-37.)]
    p.face2((118.,-146.,130.29),Z,X,flag,'sediment',2.04,.53,5.6)
    p.face2((118.,-146.,131.21),Z,X,[(x*.912,y*.911) for x,y in flag],'wavetag',1.27,.28,4.3)
    for j in range(3):
        q=127. if j==0 else (139. if j==1 else 151.)
        line=[(118.+x,-q-13.+3.17*cos(x*.314),131.83) for x in arc(-21.,21.,34)]
        p.trail(line,2.351,'sediment',6)
    for sign in (-1,1):
        p.fastener((118.+sign*37.81,-174.344,131.23),Z,1.91,'plate',flange=False)
    for j in [17.,164.]:
        p.block((171.,j,139.),(34.,38.,6.4),'ochreclip',3.13)
        p.block((184.,j,135.),(22.,38.,9.2),'ochreclip',3.3)
        p.barrel((177.,j-22.,144.),(177.,j+22.,144.),7.8,'brass',19,lip=1.18)
        for i in [-1.,1.]:
            p.fastener((161.,j+i*11.,141.5),Z,2.91,'brass')
            p.fastener((191.,j+i*11.,139.2),Z,2.91,'tin')
            p.rim((177.,j+i*7.,144.),Y,7.23,1.11,'sediment',17,6)
    for spot in [(-81.,19.),(-86.,211.),(92.,-28.),(149.,211.)]:
        p.fastener((*spot,140.12),Z,3.587,'ochreclip')
    # Small cast handle with a catch behind the door.
    v=V((-93.,79.,140.))
    p.block((-121.,79.,134.),(61.,32.,14.),'ochreclip',5.981)
    p.fastener((-140.,79.,141.),Z,4.33,'brass')
    p.barrel(v-Z*6.,v+Z*12.3,18.96,'brass',32,lip=3.651)
    p.rim(v+Z*12.,Z,12.12,1.,'plate',24,6)
    p.barrel(v+Z*6.,v+Z*27.3,9.131,'brass',23,r2=7.21,lip=1.381)
    p.trail(cubic(v+Z*20.,v+Z*26.+X*24.,v+V((46,-13,28)),v+V((57,-19,27)),11),5.87,'brass',13)
    p.bead(v+V((57,-19,27)),(6.,6.,6.),'brass',11,7)
    p.fastener(v+Z*27.,Z,3.39,'plate')

def lamp(p,opal):
    c=V((-157.41,168.,140.317))
    p.block(c-Z*9.,(65.,108.,22.),'ochreclip',11.,steps=5)
    p.block(c-Z*5.,(59.,102.,14.),'sediment',5.81)
    p.barrel(c-Y*45.+Z*6.,c+Y*45.+Z*6.,21.41,'sediment',32)
    for sign in (-1,1):
        p.fastener(c+Y*(sign*48.5)+Z*3.,Z,4.163,'brass')
        q=c+Y*(sign*31.)+Z*8.
        opal.bead(q,(21.,13.,21.),'opalgreen',21,10)
    opal.barrel(c+Z*8.-Y*31.,c+Z*8.+Y*31.,21.,'opalgreen',32)
    for j in [-1,0,1]:
        pts=[c+X*(cos(a)*26.76)+Y*(j*27.)+Z*(7.13+26.76*sin(a)) for a in arc(-.19,pi+.19,18)]
        p.trail(pts,1.882,'ochreclip',8)
    for a in [pi*.218,pi*.5,pi*.782]:
        pts=[]
        for t in arc(-pi*.5,pi*.5,22):
            y=(33. if t>0 else -33.)+cos(t+pi*.5)*(-16.1)
            pts.append(c+X*(cos(a)*27.33*cos(t))+Y*y+Z*(6.+27.33*cos(t)*sin(a)))
        p.trail(pts,1.821,'brass',7)

def clamps(p):
    # A pair of spring arms are articulated around the brass collar
    # rivets. The two inner edges follow the cylinder before tapering.
    pieces=[p]
    c=V((X0,Y0,Z0))
    p.block(c-Z*65.,(73.,171.,11.4),'plate',5.1)
    for sign in [-1.,1.]:
        about=c+X*sign*35.6-Z*25.2
        arm=Metal('CatchL' if sign<0. else 'CatchR',about)
        pieces.append(arm)
        for y in [-53.,51.]:
            p.block(about+Y*y-Z*19.,(19.,26.,41.),'brass',4.312)
            p.barrel(about+Y*(y-12.31),about+Y*(y+12.31),8.43,'plate',23,lip=2.31)
            p.barrel(about+Y*(y-14.74),about+Y*(y+14.74),5.31,'brass',19,lip=.931)
            p.fastener(about+Y*y+Z*9.,Z,4.33,'brass')
            path=[about+Y*y+X*(sign*q)+Z*w for q,w in [(0.,.0),(-6.,1.),(-10.,5.),(-12.,10.)]]
            path.extend([c+Y*y+X*(sign*23.111*cos(a))+Z*(23.111*sin(a)) for a in arc(-.513,.719,16)])
            for dy in [-5.,0.,5.]:
                arm.trail([v+Y*dy for v in path],2.96,'ochreclip',9,Y)
            arm.barrel(path[-1]+Y*8.,path[-1]-Y*8.,3.1,'brass',10,lip=1.5)
            p.block(c+Y*y-Z*41.,(31.,14.1,38.),'rubber',2.41)
    return pieces

def cabinet():
    reset()
    R.seed(9842)
    unit=Metal("FirstAid")
    lens=Metal("Lens")
    body(unit)
    door(unit)
    lamp(unit,lens)
    parts=clamps(unit)
    finish("sanitary",parts+[lens],.071,42)

if __name__=="__main__":
    cabinet()
