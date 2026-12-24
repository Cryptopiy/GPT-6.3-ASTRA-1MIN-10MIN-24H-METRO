"""Anatomy and garment rig for greeter on motor ferry 087.

Dimensions in millimetres. Axes are those of the game, right-handed with
Y up and Z towards the person standing opposite her. Joint labels follow
the wearer's right and left. The face is attached at the external auditory
meatus, above the head pivot.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from visage import *
from hairdress import Fabric
from fauna import bind,skeleton,weight_pair,spline,curve
from finish import bake
from collections import defaultdict

SIDES=((-1,"R"),(1,"L"))
EYES=V((0.,1604.,40.))
WAIST=1144.
BELT=1129.
BONES={}
JOINT={}
WEIGHTS={}
def joint(key,parent,p):
    p=V(p)
    JOINT[key]=p
    BONES[key]=(parent,p*.001)
    return p

def crossfade(a,b,x):
    return [(k,m*(1.-x)) for k,m in a]+[(k,m*x) for k,m in b]
def pair(a,b,x):
    return weight_pair(a,b,clamp(x,.0,1.))
def point(m):
    return V(m)*1000.
def position(a):
    return V(a)*.001

joint("Pelvis",None,(0.,945.,-9.))
joint("Lumbar","Pelvis",(0.,1083.,-17.))
joint("Thorax","Lumbar",(0.,1249.,-21.))
joint("Neck","Thorax",(0.,1453.,-2.))
joint("Skull","Neck",(0.,1564.,23.))
joint("Radio","Lumbar",(-109.,1128.,84.))
joint("Pigtail","Thorax",(101.,1449.,78.))
joint("Endlock","Pigtail",(81.,1357.,148.))
DIGITS=("Index","Middle","Ring","Little","Thumb")
DIGIT_POINTS={}
for s,side in SIDES:
    joint("Collar"+side,"Thorax",(43.*s,1414.,-5.))
    joint("Humerus"+side,"Collar"+side,(173.*s,1398.,-13.))
    joint("Elbow"+side,"Humerus"+side,(246.*s,1123.,-49.))
    joint("Twist"+side,"Elbow"+side,(260.*s,1014.,-.52))
    wrist=joint("Wrist"+side,"Twist"+side,(276.*s,893.,53.))
    joint("Femur"+side,"Pelvis",(89.*s,925.,-7.))
    joint("Knee"+side,"Femur"+side,(107.*s,522.,11.))
    joint("Ankle"+side,"Knee"+side,(119.*s,104.,-16.))
    joint("Toe"+side,"Ankle"+side,(128.*s,45.,132.))
    def hand(x,y,z):
        return wrist+V((-s*x,-y,-z))
    # Bind pose. In palm space +X is on the thumb side, +Y points
    # towards the fingertips and +Z out of the palm.
    for index,(x,len0,lengths,dx,z) in enumerate((
        (25.17,87.31,[36.832,21.417,18.336],6.64,-.361),
        (6.939,90.13,[39.419,24.336,19.102],1.674,-1.62),
        (-11.91,86.49,[36.117,23.216,17.713],-3.041,-.732),
        (-28.21,78.633,[29.611,17.841,15.019],-9.463,1.714))):
        name=DIGITS[index]+side
        parent="Wrist"+side
        chain=[]
        for j in range(4):
            t=sum(lengths[:j])/sum(lengths)
            p=hand(x+dx*t,len0+sum(lengths[:j]),z-2.831*math.sin(math.pi*t)+1.883*t)
            if j<3:
                joint(name+str(j),parent,p)
                parent=name+str(j)
            chain.append(p)
        DIGIT_POINTS[name]=chain
    thumb=[hand(*p) for p in [(17.937,23.114,4.341),(38.036,44.831,11.629),
                                (50.442,66.731,14.861),(58.472,85.127,14.163)]]
    parent="Wrist"+side
    for j in range(3):
        joint("Thumb"+side+str(j),parent,thumb[j])
        parent="Thumb"+side+str(j)
    DIGIT_POINTS["Thumb"+side]=thumb

def body(p):
    p=point(p)
    y=p.y
    if y<1152.:
        return pair("Pelvis","Lumbar",ease(1001.,1148.,y))
    thorax=ease(1152.,1299.,y)
    if thorax<1.:return pair("Lumbar","Thorax",thorax)
    side="L" if p.x>=0 else "R"
    amt=ease(70.,169.,abs(p.x))*ease(1302.,1431.,y)
    return pair("Thorax","Collar"+side,amt*.918)
def throat(p):
    y=p.y*1000.
    if y<=1472.:return pair("Thorax","Neck",ease(1403.,1472.,y))
    return pair("Neck","Skull",ease(1472.,1557.,y))
def braid(p):
    p=point(p)
    if p.z<55.:
        return pair("Skull","Thorax",ease(-43.,55.,p.z))
    if p.y>1383.:
        return pair("Thorax","Pigtail",ease(1457.,1383.,p.y))
    return pair("Pigtail","Endlock",ease(1383.,1311.,p.y))
def skirt(p):
    q=point(p)
    side="L" if q.x>=.0 else "R"
    amt=ease(1004.,854.,q.y)*(.212+.304*ease(.0,131.,abs(q.x)))
    if q.y<1001.:return pair("Pelvis","Femur"+side,amt)
    return body(p)

WEIGHTS.update(body=body,throat=throat,braid=braid,skirt=skirt)
def sleeve_skin(side):
    h,e,f,w=("Humerus"+side,"Elbow"+side,"Twist"+side,"Wrist"+side)
    a,b,c=[JOINT[j] for j in (h,e,w)]
    arm=axis(b-a)
    fore=axis(c-b)
    along=axis(c-a)
    def weight(p):
        p=point(p)
        root=(p-a).dot(arm)
        mid=(p-b).dot(along)
        extension=(p-b).dot(fore)
        if root<92.:
            field=ease(-63.,82.,root+.51*(abs(p.x)-156.))
            return pair("Collar"+side,h,field)
        if mid<96.:
            return pair(h,e,ease(-83.,94.,mid))
        if extension<212.:
            return pair(e,f,ease(95.,211.,extension))
        return pair(f,w,ease(213.,275.,extension))
    return weight
def leg_skin(side):
    h,k,a,t=["Femur"+side,"Knee"+side,"Ankle"+side,"Toe"+side]
    def weight(p):
        q=point(p)
        if q.y>748.:
            return pair("Pelvis",h,ease(992.,754.,q.y-abs(q.x)*.147))
        if q.y>296.:
            return pair(h,k,ease(627.,413.,q.y))
        if q.y>84.:return pair(k,a,ease(207.,84.,q.y))
        return pair(a,t,ease(99.,182.,q.z))
    return weight
def digital(key,side):
    name=key+side
    p0,p1,p2,tip=DIGIT_POINTS[name]
    d=(tip-p0).normalized()
    radius=13.63 if key=="Thumb" else 8.67
    def weight(p):
        q=point(p)
        x0=(q-p0).dot(d)
        x1=(q-p1).dot(d)
        x2=(q-p2).dot(d)
        if x0<radius:
            return pair("Wrist"+side,name+"0",ease(-radius,radius,x0))
        if x2<-radius:
            return pair(name+"0",name+"1",ease(-radius,radius,x1))
        return pair(name+"1",name+"2",ease(-radius,radius,x2))
    return weight
for s,side in SIDES:
    WEIGHTS["sleeve"+side]=sleeve_skin(side)
    WEIGHTS["leg"+side]=leg_skin(side)
    for digit in DIGITS:WEIGHTS["finger"+digit+side]=digital(digit,side)

class Garment(Fabric):
    def __init__(self,name,anchor="body"):
        super().__init__(name)
        self.active_bone=anchor
        self.labels=[]
    def on(self,bone):
        self.active_bone=bone
        return self
    def vert(self,p,n=None,edge=.0,ao=1.,extra=.5,uv=None):
        self.labels.append(self.active_bone)
        return super().vert(p,n,edge,ao,extra,uv)
    def curve(self,pts,radius,mat,k=2,n=6,up=None):
        line=[position(q) for q in pts]
        if k>1:line=curve(line,k)
        self.path(line,.001*radius,mat,n,up)
    def dome(self,p,radii,mat,n=16,sides=10,rot=None):
        self.orb(position(p),position(radii),mat,n,sides,rot)

def dress(name,parts,samples=26,distance=.103):
    for p in parts:
        p.create()
        n=sum(len(face)-2 for face in p.polys)
        print("DRESS",p.name,len(p.pts),n)
    if samples>0:bake(parts,distance,samples)
    arm=skeleton(BONES)
    arm.name='Nadya'
    for b in parts:
        if not hasattr(b,"labels"):
            raise ValueError(b.name+" is not bound")
        if len(b.pts)!=len(b.labels):raise ValueError("Vertex map size")
        bind(b,arm,WEIGHTS)
    print("SKELETON",name,len(BONES))
    export(name,parts)
