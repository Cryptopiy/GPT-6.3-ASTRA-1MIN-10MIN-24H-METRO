"""Nadya. Hand-authored facial anatomy, eye plane at Y=0, tragus at Z=0.
Local +Z faces the viewer. Sculpting dimensions are in millimetres. Rest UVs
are laid out against the neutral portrait 23. Eyes, lids and lips have their
own topology. Only the skin colour is taken from the portrait.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from forge import *
from math import exp,atan2
import numpy as np
from bisect import bisect_right
from functools import lru_cache

SKIN="cheek"
LID="lidmargin"
LASH="lashes"
WET="tear"
GUM="mouth"
MILK="enamelteeth"
BROW="brow"
PALATE="lipinside"
IRIS="iris"
EAR="helix"
colors.update(cheek="d99679",lidmargin="bf7565",tear="c97460",lashes="301d17",mouth="391918",
    enamelteeth="e8d1b3",brow="503124",lipinside="91393b",iris="dbc4aa",helix="c38367")
KEYS=("Smile","Blink","Jaw","Brow","Purse","Seal","Spread","Squeeze")
ZOOM=5.75
SOURCE=1254.
def ease(a,b,x):
    r=clamp((x-a)/(b-a),0.,1.)
    return r*r*(3.-2*r)
def g(x,c,w):return exp(-((x-c)/w)**2)
def hermite(rows,x,n):
    if x<=rows[0][0]:return rows[0][n]
    if x>=rows[-1][0]:return rows[-1][n]
    i=bisect_right(rows,(x,999.))-1
    a,b=rows[i:i+2]
    p,q=rows[max(0,i-1)],rows[min(i+2,len(rows)-1)]
    dx=b[0]-a[0]
    v=(x-a[0])/dx
    slope_a=(b[n]-p[n])/(b[0]-p[0])
    slope_b=(q[n]-a[n])/(q[0]-a[0])
    return mix(a[n],b[n],v*v*(3.-2*v))+v*(1.-v)*dx*((1.-v)*slope_a-v*slope_b)

# Crown and jaw sections from the frontal and lateral sculpting studies.
# y, half breadth, centre-front, soft temple, occiput and frontal flatness
SKULL=[
 (-109.,6.,69.,63.,57.,2.34),(-107.,14.,78.,55.,43.,2.21),
 (-102.,27.,85.,43.,22.,2.07),(-94.,40.,88.,32.,6.,2.038),
 (-87.,48.61,86.,20.,-13.,2.074),(-82.,52.292,85.32,12.,-21.,2.169),
 (-76.,55.87,87.79,4.,-33.,2.186),(-67.,58.15,89.913,-3.,-49.,2.161),
 (-60.,59.24,91.624,-7.,-59.,2.139),(-51.,60.783,92.,-11.,-71.,2.18),
 (-44.,61.521,91.087,-13.,-76.,2.307),(-27.,64.713,87.862,-12.,-84.,2.458),
 (-18.,65.971,85.719,-11.,-87.,2.413),(-7.,64.573,84.259,-9.,-91.,2.318),
 (0.,63.702,83.909,-7.,-93.,2.316),(13.,62.848,86.53,-6.,-95.,2.389),
 (24.,63.47,86.361,-6.,-96.,2.427),(47.,65.895,81.348,-7.,-96.,2.363),
 (63.,66.463,74.518,-10.,-94.,2.274),(77.,63.461,65.106,-12.,-87.,2.173),
 (91.,53.115,50.737,-14.,-74.,2.087),(102.,39.521,29.4,-16.,-59.,2.02),
 (110.,19.438,6.42,-17.,-37.,2.0),(112.41,4.,-13.,-17.,-21.,2.)]
# Nasal spine, glabella and lobule. Values are absolute depths.
NOSE=[
 (-51.,92.,5.,1.81),(-46.,92.,6.,2.),(-44.,94.92,5.9,1.832),
 (-42.,100.89,5.489,1.671),(-40.,106.638,6.514,1.819),
 (-37.,111.19,7.311,2.1),(-33.71,112.932,8.589,2.212),(-30.,112.34,8.891,2.164),
 (-22.,107.582,8.884,1.874),(-11.,100.931,9.547,1.696),
 (-1.,94.993,9.915,1.788),(7.,91.786,10.64,1.913),
 (15.,89.398,10.121,2.),(24.,86.361,10.,2.)]
@lru_cache(maxsize=16384)
def section(y):
    return tuple(hermite(SKULL,y,i) for i in range(1,6))
@lru_cache(maxsize=16384)
def ridge(y):
    return tuple(hermite(NOSE,y,i) for i in range(1,4))
def screen(x,y):
    # The upper and lower facial midlines are slightly offset. The
    # asymmetric slope of her mouth is retained in the lip mesh.
    mid=634.367+g(x,0.,39.)*(12.427*ease(-3.,-28.,y)+2.871*ease(-36.,-61.,y))
    mid-=13.29*ease(-79.,-112.,y)
    return ((mid+x*ZOOM)/SOURCE,(526.391-y*ZOOM)/SOURCE)
def skin_mask(x,y):
    w=section(y)[0]
    return (1.-ease(.869,1.004,abs(x)/w))*(1.-ease(49.,74.,y))*(1.-ease(-102.,-109.,y))
def front(x,y):
    u=abs(x)
    w,f,side,rear,pow0=section(y)
    z=side+(f-side)*max(.0,1.-(u/w)**pow0)**.519
    # The tear trough is set back. Zygoma and cheek fat sit on top.
    z-=5.318*g(u,31.68,15.137)*g(y,.0,10.61)
    z+=5.417*g(u,32.,17.227)*g(y,14.43,6.037)
    z+=2.47*g(u,11.,8.371)*g(y,11.,7.792)
    z-=1.411*g(u,24.78,13.418)*g(y,-10.65,4.38)
    z+=7.882*g(u,38.043,17.582)*g(y,-22.79,16.387)
    z+=2.068*g(u,29.554,12.827)*g(y,-37.4,11.67)
    z-=2.318*g(u,49.21,10.835)*g(y,-54.4,18.86)
    z+=1.316*g(u,48.43,11.77)*g(y,-66.295,14.76)
    # Wings of the nose with alar grooves and nostril cups.
    if u<46. and y>=-51. and y<=24.:
        f1,r1,p= ridge(y)
        a=u+sin(y*.17)*.228
        z+=max(.0,f1-f)*exp(-abs(a/r1)**p)
        z+=12.213*g(u,12.132,5.84)*g(y,-38.16,6.037)
        z-=4.485*g(u,8.71,3.257)*g(y,-41.5+.109*(u-9),1.713)
        z+=2.811*g(u,2.04,3.193)*g(y,-43.127,3.246)
        z-=2.437*g(u,17.16,1.96)*g(y,-40.891,5.92)
    z-=1.513*g(u,18.731+(-42.713-y)*.51,2.146)*g(y,-54.,12.193)
    z+=1.543*g(u,4.94,2.491)*g(y,-54.828,7.483)
    z-=.739*g(u,.0,2.612)*g(y,-54.431,5.184)
    # Muzzle and mental fold, ahead of the neck.
    z+=2.12*g(u,13.,12.441)*g(y,-62.731,12.379)
    z-=1.238*g(u,25.172,3.84)*g(y,-68.326,4.039)
    z-=1.36*g(u,.0,12.937)*g(y,-82.09,2.114)
    z+=.763*g(u,7.1,8.31)*g(y,-96.,6.741)
    return z

def expression(point):
    x,y,z=point
    a=abs(x);s=1. if x>=0. else -1.
    side=ease(4.,62.,z)
    cheeks=g(a,36.,20.441)*g(y,-31.,22.84)
    risorius=g(a,24.67,15.821)*g(y,-68.,17.237)
    corners=g(a,28.5,7.91)*g(y,-66.,9.567)
    cheeks_z=cheeks*4.932-g(a,22.,10.)*g(y,-57.,10.)*2.186
    squint=g(a,32.211,14.621)*g(y,-8.,7.116)
    nose=g(a,12.067,7.722)*g(y,-38.492,8.25)
    dx=s*(cheeks*1.893+risorius*4.143+.79*nose)*ease(.0,7.,a)
    dy=cheeks*5.741+risorius*(6.942+.697*s)+1.473*nose+1.231*squint
    dz=cheeks_z-4.013*risorius-1.812*corners+.774*squint
    smile=V((dx,dy,dz))*side
    # Mandible rotates about the joint ahead of the ear.
    jaw=V((.0,-(z+.652)*.117,(y+4.41)*.116))
    jaw*=ease(-53.,-82.,y)*ease(-29.,38.,z)
    browshape=(g(a,18.8,24.915)+.17*g(a,42.59,14.12))*g(y,14.08,13.56)
    brow=V((-s*.54,4.189-.971*s,.73))*browshape*side*ease(3.,10.,y)
    return smile,V((0.,0.,0.)),jaw,brow

def muscle(p):
    # Orbicularis oris, cheek fold, orbicularis oculi. Loose skin reacts
    # to the vowel shape without dragging the nose or the line of the jaw.
    x,y,z=p
    u=abs(x);s=1. if x>=0. else -1.
    front=ease(36.,72.,z)
    cheeks=g(u,25.9,17.4)*g(y,-65.,13.41)*front*ease(3.,11.,u)
    lower=g(u,11.,17.)*g(y,-76.,10.72)*front
    flesh=g(u,39.16,15.87)*g(y,-16.72,10.38)*front
    purse=V((-2.14*s*cheeks,-.631*cheeks+.217*lower,1.131*cheeks+.861*lower))
    seal=V((.0,.29*lower,.341*lower))
    spread=V((1.779*s*cheeks,.411*cheeks,-.919*cheeks))
    squeeze=V((.337*s,1.691,.841))*flesh
    return purse,seal,spread,squeeze

def diction(p,u,v,r,positive):
    # Preserve the volume of the vermilion as it comes forward. Meet
    # at the wet edge before the release of a bilabial consonant.
    purse,seal,spread,squeeze=muscle(p)
    side=1. if positive else -1.
    body=ease(1.429,.163,r)
    edge=ease(.921,.071,r)
    middle=ease(.934,.31,abs(u))
    bow=(1.-abs(u)**1.729)
    push=V((-8.963*u,.612-1.17*u*u+side*(1.913*middle-.813)*v,2.796+2.607*bow+1.129*r))
    purse=purse.lerp(push,.583+.417*body)
    press=V((-.378*u,-side*(3.627*v**1.763+.429*v)*(.81+.19*edge),1.013*bow))
    seal=seal.lerp(press,edge)
    wide=V((3.682*u+.279*u*u,1.211*u*u-.173*side,-.867-.616*abs(u)))
    spread=spread.lerp(wide,.569+.431*body)
    return purse,seal,spread,squeeze

class Head(Part):
    def __init__(self,name):
        super().__init__(name)
        self.tex=[]
        self.pose=[]
        self.mm=[]
    def add(self,p,uv=None,stamp=None,custom=None,ao=1.,rim=.0):
        v=V(p)
        if uv is None:uv=screen(v.x,v.y)
        if stamp is None:stamp=skin_mask(v.x,v.y)
        if custom is None:custom=expression(v)
        self.tex.append(uv)
        self.mm.append(v)
        self.pose.append(custom if len(custom)>4 else tuple(custom)+muscle(v))
        return self.vert(v*.001,None,stamp,ao,rim)
    def create(self):
        obj=super().create()
        m=obj.data
        uv=m.uv_layers.new(name='Epidermis')
        index=np.empty(len(m.loops),dtype=np.int32)
        m.loops.foreach_get("vertex_index",index)
        vals=np.asarray(self.tex,dtype=np.float32)
        vals[:,1]=1.-vals[:,1]
        uv.data.foreach_set("uv",vals[index].ravel())
        m.update()
        obj.shape_key_add(name="Basis")
        for i,k in enumerate(KEYS):
            data=np.array([xyz(q[i]*.001) for q in self.pose],dtype=np.float32)
            if np.max(np.abs(data))<.00001:continue
            val=obj.shape_key_add(name=k,from_mix=False)
            val.data.foreach_set("co",(np.asarray(self.pts,dtype=np.float32)+data).ravel())
        m.update()
        return obj


def surface(u,y):
    width=section(y)[0]
    # The outer 19 mm of the front grid curve around to meet the occiput.
    edge=min(1.,width/57.)
    k=abs(u)
    if k<=53:x=u*edge
    else:
        inset=53.*edge
        x=math.copysign(inset+(width-inset)*sin(.5*pi*(k-53.)/19.),u)
    return V((x,y,front(x,y)))

# The annuli are part of the continuous head mesh, sharing vertices at the
# socket and at the cutaneous margin of the upper and lower lips.
def skull(b):
    openings=[(-54,-9,-17,15),(9,54,-17,15),(-35,35,-87,-50)]
    cols=list(range(-72,73))
    cols+= [k+.5 for k in range(-19,19)]
    cols.sort()
    ys=[-109,-107,-105,-103,-101,-99,-97,-95,-93,-91,-89]
    ys+=list(range(-87,28))+[y+.5 for y in range(-46,-29)]
    ys+=list(range(28,85,2))+[86,89,92,95,98,101,104,107,109,110,111,112,112.41]
    ys.sort()
    count=len(cols)
    mesh={}
    b.mat(SKIN)
    finished=[]
    for y in ys:
        row=[]
        w,f,s,r,p=section(y)
        for u in cols:
            if any(l<u<h and down<y<up for l,h,down,up in openings):
                row.append(-1)
            else:
                point=surface(u,y)
                index=b.add(point,ao=1.-.071*g(abs(point.x),29.,17.)*g(y,0.,10.))
                mesh[u,y]=index
                row.append(index)
        for j in range(1,63):
            t=pi*j/63.
            pos=V((cos(t)*w,y,s+(r-s)*sin(t)))
            row.append(b.add(pos,(.0,.0),.0))
        if finished:
            prev=finished[-1]
            for i,a in enumerate(row):
                j=(i+1)%len(row)
                face=[prev[i],prev[j],row[j],a]
                if -1 not in face:b.face(*face)
        finished.append(row)
    for j in [0,-1]:
        row=finished[j]
        at=sum([b.mm[i] for i in row],O.copy())/len(row)
        k=b.add(at,(.0,.0),.0)
        for i,a in enumerate(row):
            h=row[(i+1)%len(row)]
            b.face(k,a,h) if j else b.face(k,h,a)
    def frame(lo,hi,bot,top):
        edge=[(x,bot) for x in cols if lo<=x<hi]
        edge+=[(hi,y) for y in ys if bot<=y<top]
        edge+=[(x,top) for x in reversed(cols) if lo<x<=hi]
        edge+=[(lo,y) for y in reversed(ys) if bot<y<=top]
        return [(mesh[x,y],atan2((y-bot)/(top-bot)-.5,(x-lo)/(hi-lo)-.5)) for x,y in edge]
    return [frame(*hole) for hole in openings]

EYE=31.592
# The limbus has a shallower curvature than the cornea itself.
def globe(u,v):
    d2=u*u+v*v
    return 79.729-.0312*u*u-.0374*v*v-.326*u+.858*exp(-d2/34.51)
def crease(side,t):
    # Positive u always points toward the temple.
    a=cos(t)*side
    b=sin(t)
    v=abs(b)
    x=14.796*a
    y=-3.03+1.084*a+.051*side+(6.838*b*pow(v,.662) if b>.0 else 2.782*b*pow(v,.436))
    y-=.409*g(a,-.88,.159)
    return x,y
def lid_shape(side,t,i,edge):
    # Eyeline, tear strip, tarsal plate, lid fold, socket and outer brow.
    # This map follows the convex surface during closure.
    u,v=crease(side,t)
    s=sin(t)
    h=abs(s)
    sign=1. if s>=.0 else -1.
    scale=cos(t)*side
    inner=exp(-((scale+1.)/.177)**2)
    open_margin=abs(s)**.84
    dst=-2.271+.691*scale-.851*scale**2+.039*side-.28*inner
    bx=side*(EYE+u)
    oval=V((bx,v,globe(u,v)))
    r,sk,hold,mask,occlude,red=[
        (-.07,-.231,1.,.0,.843,1.),
        (.072,.087,1.,.0,.912,.78),
        (.351,.392,1.,.021,.949,.594),
        (.763,.878,.96,.53,.914,.262),
        (1.209,1.032,.941,.937,.92,.116),
        (2.072,1.251,.883,1.,.998,.064),
        (3.191,1.564,.796,1.,1.,.0),
        (4.349,1.67,.681,1.,1.,.0),
        (5.223,1.024,.579,1.,.94,.0),
        (5.614,.417,.461,1.,.918,.0),
        (6.21,.873,.351,1.,1.,.0),
        (7.432,1.117,.247,1.,1.,.0)][i]
    if sign<0.:
        r*=.929
        sk=sk if i<5 else [1.046,1.13,.731,.427,.291,.212,.117][i-5]
    sx=bx+cos(t)*r*.642
    sy=v+s*r
    if i>0:sy+=sign*.042*h
    base=front(sx,sy)
    outer=V((sx,sy,base))
    gx=side*sx-EYE
    gl=globe(gx,sy)
    border=gl+sk
    blend=ease(0.,6.78,r)*(.213+.713*ease(1.38,7.63,r))
    z=mix(border,max(base,gl+.384),blend)
    if i in (8,9) and sign>0:z-=.519*open_margin
    if i==0:z-=.314
    if i>=2:z=max(gl+.367,z)
    p=V((sx,sy,z))
    smile,blink,jaw,brow=expression(p)
    # The lower lid lifts with the cheek. The upper lid closes farther
    # than the lower, with the two edges meeting just below the pupil.
    shut=dst-sign*.117*h
    sy2=sy+hold*(shut-v)
    if i<=2:sy2=shut+s*r*.291
    blink.y=sy2-sy
    blink.z=(globe(gx,sy2)-gl)+.638*hold*open_margin
    dy=smile.y
    smile.y=mix(dy,(1.531 if sign<0 else -.19)*h+1.319*scale+.32,hold)
    smile.x*=1.-hold*.94
    smile.z=mix(smile.z,(globe(gx+smile.x*side,sy+smile.y)-gl),hold)
    # Capture the border from the portrait while the actual eye is separate.
    uy=sy+(.383 if sign>0 else -.54)*h
    # A smile also raises the lower lid. A separate cheek action can
    # narrow an open eye without starting a blink.
    purse,seal,spread,squeeze=muscle(p)
    offset_y=h*(1.86 if sign<0. else -.538)
    lid_delta=V((-.39*cos(t),offset_y,globe(gx,sy+offset_y)-gl+.257*h))
    squeeze=squeeze.lerp(lid_delta,hold**.8)
    return p,screen(sx,uy),mask,(smile,blink,jaw,brow,purse,seal,spread,squeeze),occlude,red

def sockets(b,frame,side):
    keys,times=zip(*frame)
    rings=[]
    for i in range(12):
        b.mat(LID if i<3 else SKIN)
        ring=[]
        for k,t in frame:
            p,uv,mask,pose,ao,red=lid_shape(side,t,i,b.mm[k])
            ring.append(b.add(p,uv,mask,pose,ao,red))
        if rings:b.connect([ring,rings[-1]])
        rings.append(ring)
    inner=rings[-1]
    b.mat(SKIN)
    for j in range(1,5):
        row=[]
        a=j/5.
        for n,k in enumerate(keys):
            prev=inner[n]
            p=b.mm[prev].lerp(b.mm[k],a)
            p.z=mix(p.z,front(p.x,p.y),sin(pi*a)*.81)
            default=expression(p)+muscle(p)
            pose=tuple(b.pose[prev][i].lerp(default[i],ease(.0,.73,a)) for i in range(len(KEYS)))
            row.append(b.add(p,custom=pose))
        b.connect([row,rings[-1]])
        rings.append(row)
    b.connect([keys,rings[-1]])
    return rings


def lips(b,frame):
    rings=[]
    # Through the mouth lining, across the vermilion and back into the cheek.
    rests=[(-.034,-5.0),(.0,-2.613),(.021,.0),(.101,.243),(.23,.582),(.387,.827),
           (.547,1.0),(.718,.814),(.871,.497),(1.,.207),(1.074,.159),(1.18,.013)]
    for i,(r,height) in enumerate(rests):
        b.mat(PALATE if i<2 else SKIN)
        row=[]
        for index,t in frame:
            u=cos(t);s=sin(t)
            v=abs(s)
            positive=s>.0
            x=24.81*u
            centre=-68.079+.357*u-1.26*abs(u)**1.729+.252*math.sin(7.*u)
            height_top=6.125+2.071*g(abs(u),.246,.212)-.926*g(u,.0,.096)
            h=height_top if positive else 10.281
            h*=v**.51*(1.213-.32*v)
            x+=r*4.631*u
            pos=centre+s*(.111+h*r)
            z=front(x,pos)
            bulge=(1.-pow(abs(u),2.82))*(4.97 if positive else 5.436)
            if positive:bulge*=.815+.239*g(u,.0,.43)
            if i>=2:z+=bulge*height
            else:z+=height
            if i>=2:z+=.51*(1.-r)*v
            p=V((x,pos,z))
            lift,blink,jaw,brow=expression(p)
            a=ease(1.217,.37,r)
            # A flatter Cupid's bow and a round bottom arch as the lips part.
            border=-62.641+2.029*u*u+1.083*u-.393*g(u,0.,.144)
            if not positive:border-=7.338*pow(v,1.763)
            lip_depth=pos-centre
            target=border+lip_depth*(.738 if positive else .813)
            lift.y=target-pos
            lift.x=(4.44+.561*u)*u
            lift.z=-1.263-4.357*u*u-1.096*v*a
            lift.z+=1.17*s*min(1.,r*3.)
            chin=0. if positive else 1.
            jaw=jaw.lerp(V((0.,-9.17*chin,-4.749*chin)),a*v)
            shade=clamp(.467+i*.18,.41,1.)
            diction_pose=(lift,blink,jaw,brow)+diction(p,u,v,r,positive)
            row.append(b.add(p,custom=diction_pose,ao=shade,rim=max(.0,1.133-r)*v))
        if rings:b.connect([row,rings[-1]])
        rings.append(row)
    inner=rings[-1]
    b.mat(SKIN)
    for j in range(1,6):
        row=[]
        a=j/6.
        for n,(k,t) in enumerate(frame):
            prev=inner[n]
            p=b.mm[prev].lerp(b.mm[k],a)
            p.z=mix(p.z,front(p.x,p.y),sin(pi*a)*.971)
            restpose=expression(p)+muscle(p)
            motion=tuple(b.pose[prev][i].lerp(restpose[i],ease(.0,1.,a)) for i in range(len(KEYS)))
            row.append(b.add(p,custom=motion))
        b.connect([row,rings[-1]])
        rings.append(row)
    b.connect([[k for k,t in frame],rings[-1]])
    return rings

def eyeballs():
    b=Head("NadyaEyes")
    b.mat(IRIS)
    frozen=tuple(O.copy() for i in range(len(KEYS)))
    for side in (-1,1):
        rings=[]
        # This small aspheric cap sits beneath the two eyelids. The limbus
        # and corneal highlight derive from the millimetre UV at runtime.
        for j in range(1,31):
            row=[]
            for i in range(88):
                t=tau*i/88.
                dx=cos(t)*j*16.174/30.
                dy=sin(t)*j*9.472/30.
                z=globe(dx*side,dy)-.25-2.147*ease(3.13,9.341,abs(dy))
                uv=(.5+dx/41.,.5-dy/41.)
                row.append(b.add((side*EYE+dx,dy,z),uv,.0,frozen,rim=.0 if side<0 else 1.))
            rings.append(row)
        k=b.add((side*EYE,.0,globe(0.,0.)),(.5,.5),.0,frozen,rim=.0 if side<0 else 1.)
        for i,k1 in enumerate(rings[0]):
            b.face(k,k1,rings[0][(i+1)%88])
        b.connect(rings,True,True)
    return b

def lashes(b,side):
    b.mat(LASH)
    rng=random.Random(3017+side)
    for sign in (-1.,1.):
        n=101 if sign>0 else 61
        for i in range(n):
            angle=mix(.167,2.584,(i+rng.random())/n)
            t=(angle if side>0 else pi-angle)*sign
            p,uv,mask,pose,_,_=lid_shape(side,t,3 if sign>0 else 2,None)
            length=(2.391+1.207*rng.random())*(1.12-.72*cos(angle*.798+1.723))
            length*=1. if sign>0 else .567
            r=rng.uniform(.069,.129)*(1. if sign>0 else .69)
            card=[]
            for j in range(4):
                v=j/3.
                dir1=V((side*(.29+cos(angle)*.34),sign*(.09+.68*v),.899-.28*v))
                point=p+dir1*length*v
                width=r*(1.-.94*v)
                k=list(map(lambda x:x.copy(),pose))
                k[1].y-=max(.0,sign)*length*v*.867
                row=[b.add(point+X*w*width,custom=k) for w in (-1,1)]
                card.append(row)
            b.connect(card,False,sign<0)
    # A thin dark margin between skin and upper lashes.
    rows=[]
    for i in range(83):
        t=mix(.13,pi-.12,i/82.)
        row=[]
        for j in [2,3]:
            p,uv,mask,pose,_,_=lid_shape(side,t,j,None)
            row.append(b.add(p+Z*.107,custom=pose))
        rows.append(row)
    b.connect(rows,False)

def dental():
    b=Part("NadyaSmile")
    # The mouth lining recedes round the molars. Teeth are separate, with
    # a slightly uneven edge, since only their lower ends show in a smile.
    r=random.Random(912)
    b.orb((0,-.068,.0605),(.031,.014,.021),GUM,36,23)
    for side in (-1,1):
        for i,(x,w,h,z) in enumerate([(4.071,8.387,13.43,83.792),(11.274,7.416,13.214,82.332),(17.168,7.042,12.611,78.238),(22.025,6.362,11.882,71.299),(25.217,5.433,10.631,65.481)]):
            y=-68.531+.081*side+.41*i*i+r.uniform(-.17,.17)
            turn=spin(Y,side*(.148+.278*i))@spin(X,-.097)@spin(Z,.03*side+.027*r.random())
            b.mat(MILK)
            tooth=[]
            for t,rx,depth in [(.0,.62,.31),(.007,.81,.56),(.033,.93,.82),(.082,.97,.935),(.23,1.,1.),(.43,1.004,1.07),(.642,.941,1.129),(.88,.841,.84),(1.,.817,.782)]:
                ring=[]
                for j in range(20):
                    a=tau*j/20.
                    def bend(v):return math.copysign(abs(v)**.673,v)
                    u=bend(sin(a));d=bend(cos(a))
                    top=V((w*.5*u*rx,h*(t-.5)+(.176+.104*i)*u*u*(1.-t),2.117*d*depth-.469*t*t))
                    p=V((side*x,y+h*.5,z-2.117))+turn@top
                    ring.append(b.vert(p*.001,None,0.,(.956-.37*t)*(1.-.114*i)))
                tooth.append(ring)
            b.connect(tooth)
            b.face(*reversed(tooth[0]))
            b.face(*tooth[-1])
    return b

def face():
    b=Head("NadyaFace")
    left,right,mouth=skull(b)
    sockets(b,left,-1)
    sockets(b,right,1)
    lips(b,mouth)
    lashes(b,-1)
    lashes(b,1)
    return [b,eyeballs(),dental()]

def make():
    reset()
    model=face()
    for b in model:
        b.create()
        m=b.obj.data
        m.calc_loop_triangles()
        print("PART",b.name,len(m.vertices),len(m.loop_triangles))
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'Tools'/'art'/'visage.blend'),compress=True)
    opts=dict(filepath=str(src/'visage.glb'),export_format='GLB',export_yup=True,export_apply=False,export_materials='EXPORT',
        export_animations=False,export_morph=True,export_morph_normal=True,export_morph_tangent=False,export_all_vertex_colors=True,
        export_vertex_color='ACTIVE',export_cameras=False,export_lights=False,export_normals=True,export_tangents=False,
        export_attributes=False,export_extras=False)
    valid=bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k:v for k,v in opts.items() if k in valid})
if __name__=="__main__":make()
