"""The keeper, drawn from concept 33. Dimensions are millimetres. +Z is the
front of the body, +X the wearer's left side. Rings follow real boot lasts,
calves and folded heavy canvas. The split between the part in our view and
the upper silhouette is above the belt. Both share the same bones.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from stormcoat import *
from math import atan

# All the wearer's clothes use the same local pivots. The small independent
# ring below the buckle can swing before the skirt follows the hips.
RIG={}
def pivot(key,parent,p):
    RIG[key]=(parent,V(p)*.001)
for name,parent,p in [
    ('Pelvis',None,(0.,945.,-9.)),('Lumbar','Pelvis',(0.,1083.,-17.)),
    ('Thorax','Lumbar',(0.,1248.,-13.)),('Head','Thorax',(0.,1502.,29.)),
    ('Loop','Lumbar',(114.,1080.,126.)),('Receiver','Thorax',(-129.,1289.,373.))]:
    pivot(name,parent,p)
for s,side in SIDES:
    pivot('Femur'+side,'Pelvis',(95.*s,929.,-7.))
    pivot('Knee'+side,'Femur'+side,(113.*s,519.,13.))
    pivot('Ankle'+side,'Knee'+side,(125.*s,105.,-16.))
    pivot('Toe'+side,'Ankle'+side,(132.*s,44.,137.))
    pivot('Arm'+side,'Thorax',(199.*s,1421.,-5.))
    pivot('Elbow'+side,'Arm'+side,(237.*s,1143.,54.))
    pivot('Hand'+side,'Elbow'+side,(196.*s,927.,247.))

METAL="catches"
MUD="galosh"
WELT="welt"
SOLE="tread"
WAX="hullboot"
EDGE2="buff"
SHELL="dryduck"
CANV="wader"
REPAIR="double"
BINDING="stiff"
STITCH="waxflax"
DARKER="shade"
COTTON="lining"
SEAT="keeperleather"
HOLLOW="holes"
colors.update(catches="b88745",galosh="372d24",welt="54301b",tread="221f1c",hullboot="452d20",
              buff="754224",dryduck="3c4236",wader="443f33",double="65533d",stiff="424335",
              waxflax="9b7849",shade="252521",lining="776548",keeperleather="513426",holes="12130f")

# Height, front, rear, half-width. A break at 124 mm below the instep and a
# ledge just over the sole. The shank is pinched at the waist of the foot.
PROFILE=[
    (6.,222.,-85.,59.),(9.,224.,-87.,60.),(22.,224.,-87.,60.),
    (26.,223.,-86.,59.),(29.,219.,-83.,56.7),(32.,216.5,-81.,54.8),
    (36.,214.,-79.,54.5),(48.,212.,-76.,55.),(59.,208.,-75.,54.8),
    (67.,202.,-75.,53.9),(73.,187.,-75.,53.1),(77.,163.,-74.,52.),
    (81.,123.,-74.,51.),(91.,99.,-72.,50.4),(108.,73.,-69.,50.61),
    (126.,60.,-66.,51.6),(151.,56.,-68.2,51.3),(183.,56.,-72.,54.77),
    (223.,57.,-78.,59.14),(251.,58.,-85.,62.),(287.,64.,-90.,65.7),
    (316.,69.,-93.,68.),(339.,70.,-94.,69.),(359.,69.,-93.,69.21),
    (379.,69.,-89.,68.4),(395.,69.,-88.,68.6),(398.,66.,-86.,66.)]
@lru_cache(maxsize=16384)
def last(y):
    return [hermite(PROFILE,y,i) for i in range(1,4)]

def shoe(s,x,y,z):
    return V((s*(125.+x+.0526*(z+16.)-5.*ease(211.,422.,y)),y,z-.0526*x))
def leather(s,a,y,r=.0):
    toe,heel,w=last(y)
    c=cos(a)
    k=sin(a)
    low=1.-ease(48.,137.,y)
    x=power(k,.829-.217*low)
    z=mix(heel-r,toe+r,.5+.5*power(c,.784-.093*low))
    x*=w+r
    x*=1.-low*(.194*g(z,27.,44.)+.161*g(z,-51.,29.)-.016*g(z,113.,39.))
    x+=low*(3.836*g(z,104.,77.)-7.27*g(z,204.,37.))
    roll=ease(37.,107.,y)*ease(389.,317.,y)
    # Acute compression along the ankle. Above it the shank catches in
    # broader oblique folds and lingers against the outside calf seam.
    d=.781*sin(9.*a+sin(y*.036))+1.316*sin(a*7.+.015*y)+.671*sin(13.*a-y*.034)
    for lag,spread,depth,drift,ax in [
        (113.,10.,-5.6,-14.,.3),(142.,12.,6.67,15.,.11),(167.,12.51,-4.76,-12.,1.4),
        (198.,15.,-6.38,21.,.64),(233.,14.6,6.51,-18.,-1.6),(275.,23.,-2.67,-12.,-1.)]:
        at=y-lag-3.72*sin(3.*a+ax)-drift*sin(a+ax)-4.21*s
        d+=depth*crease(at,spread)*(.664+.39*sin(a*2.0+ax))
    d*=roll
    d+=.831*ease(106.,65.,y)*ease(48.,73.,y)*sin(31.*a+(.091*y))
    x+=k*d
    z+=c*d
    y+=low*(12.67*ease(151.,217.,z)+9.97*g(z,8.,30.41))
    y-=3.17*ease(332.,392.,y)*(.51*sin(4.*a)+cos(2.*a))
    return shoe(s,x,y,z)

def toe_panel(b,s):
    # A waterproof rubber cap wrapped around the vamp and double stitched.
    rows=[]
    b.mat(MUD)
    for j in range(15):
        row=[]
        u=j/14.
        stop=mix(1.086,.012,u**7.)
        for i in range(35):
            a=mix(-stop,stop,i/34.)
            y=mix(33.,80.25-2.5*a*a,u)
            row.append(b.stitch(leather(s,a,y,1.31),(.14+a*.373,-y*.0053),.951,.283))
        rows.append(row)
    b.connect(rows,False,s<0.)
    for dh,key,r in [(.0,WELT,1.91),(-3.01,STITCH,.76)]:
        path=[]
        for i in range(61):
            u=i/60.
            a=1.086*(1.-u**7.)
            y=mix(33.,80.25-2.5*a*a,u)+dh
            path.append(leather(s,a,y,1.627))
        other=[]
        for i in range(59,-1,-1):
            u=i/60.
            a=-1.086*(1.-u**7.)
            y=mix(33.,80.25-2.5*a*a,u)+dh
            other.append(leather(s,a,y,1.627))
        b.curve(path+other,r,key,1,5)

def last_shell(b,s,sd):
    b.on("leg"+sd)
    rows=[]
    for j in range(79):
        h=mix(6.,36.,j/9.) if j<=9 else mix(36.,398.,(j-9.)/69.)
        b.mat(SOLE if h<=26. else (WELT if h<=33. else WAX))
        row=[]
        for i in range(53):
            a=tau*i/52.
            p=leather(s,a,h)
            mask=.521*g(h,33.,7.)+.192*ease(177.,205.,p.z)+.193*g(h,143.,22.)
            mask+=.132*g(h,97.,17.)+.176*g(h,393.,14.)
            row.append(b.stitch(p,(a*.291,-h*.0062),.984,mask,.5-.27*ease(76.,.0,h)))
        if rows:b.connect([rows[-1],row],False,s<0.)
        rows.append(row)
    b.face(*(rows[-1][:-1] if s>0. else rows[-1][:-1][::-1]))
    b.mat(SOLE)
    b.face(*(rows[0][:-1][::-1] if s>0. else rows[0][:-1]))
    for h,r,k in [(12.,1.067,SOLE),(25.,1.61,SOLE),(30.,1.9,EDGE2),(34.,.927,STITCH),
                  (388.,1.37,EDGE2),(395.,2.81,WELT)]:
        path=[leather(s,tau*i/64.,h,.731) for i in range(65)]
        b.curve(path,r,k,1,5)
    for i in range(17):
        z=-72.+i*17.67
        if 3<=i<=5:continue
        w=47.83-13.*g(z,-61.,32.)+9.61*g(z,119.,41.)-7.64*g(z,195.,27.)
        for k in [-1,1]:
            y=6.01+13.81*ease(142.,211.,z)
            c=shoe(s,k*w*.49,y,z+1.93*k)
            b.box(position(c),(.00102*w,.0119,.0161),SOLE,.00131,spin(Y,s*k*.116),steps=1)
    # Curved heel counter, gusset and seam.
    b.mat(SEAT)
    rows=[]
    for j in range(10):
        row=[]
        for i in range(26):
            a=mix(1.46,tau-1.46,i/25.)
            y=mix(35.,132.466-28.28*cos(a),j/9.)
            p=leather(s,a,y,1.374)
            row.append(b.stitch(p,(a*.391,-y*.00541),.998,.233))
        rows.append(row)
    b.connect(rows,False,s<0.)
    for dh,r,key in [(1.37,1.29,WELT),(-3.43,.731,STITCH)]:
        line=[]
        for i in range(32):
            a=mix(1.46,tau-1.46,i/31.)
            line.append(leather(s,a,132.466-28.28*cos(a)+dh,1.681))
        b.curve(line,r,key,1,5)
    for a,r,k in [(1.371,2.1,WELT),(1.428,.791,STITCH),(4.782,1.917,WELT)]:
        line=[leather(s,a,38.+j*(350./47.),1.731) for j in range(48)]
        b.curve(line,r,k,1,5)
    toe_panel(b,s)


def frame(b,c,width,height,r,rot,k=METAL):
    corner=r*1.7
    pts=[]
    for i in range(4):
        a=tau*i/4.
        o=V(((1 if i in [3,0] else -1)*(width*.5-corner),
             (1 if i<2 else -1)*(height*.5-corner),.0))
        for j in range(5):
            phi=a+pi*.125*j
            pts.append(c+rot@(o+V((cos(phi),sin(phi),0))*corner))
    b.curve(pts+[pts[0]],r,k,1,7)
    for u in (-1,1):
        a=c+rot@V((-width*.41,u*height*.209,1.67))
        tip=c+rot@V((width*.47,u*height*.209,2.911))
        mid=c.lerp(tip,.3)+rot@V((0.,u*height*.149,3.319))
        b.curve([a,mid,tip],r*.617,k,2,6)

def bands(b,s,sd):
    b.on("Knee"+sd)
    y0=341.+s*3.
    a0=.88
    # Outer strap keyed to the same calf joint as the upper boot leg.
    b.mat(SEAT)
    rows=[]
    def belt(a,y,r=.0):
        return leather(s,a,y0+y-5.49*cos(a-.4),5.41+r)
    for j in range(6):
        row=[]
        y=mix(-17.,17.,j/5.)
        for i in range(57):
            a=tau*i/56.
            row.append(b.stitch(belt(a,y),(.14+a*.375,.33+y*.00491),.971,
                     .096+.44*(1.-ease(14.,9.,abs(y)))))
        rows.append(row)
    b.connect(rows,False,s<0.)
    for sign in (-1,1):
        for edge,key,r in [(17.,WELT,1.421),(14.,STITCH,.591)]:
            b.curve([belt(tau*i/60.,edge*sign,1.153) for i in range(61)],r,key,1,5)
    for j in range(6):
        a=a0-.13-.228*j
        n=axis((s*sin(a),.0,cos(a)))
        for h in [-6.31,6.31]:
            p=belt(a,h,1.91)
            b.dome(p,(2.217,2.217,1.361),HOLLOW,7,5,spin(Y,s*a))
    n=axis((s*sin(a0),.0,cos(a0)))
    c=belt(a0,.0,2.987)
    rot=spin(Y,s*a0)
    frame(b,c,38.17,44.367,2.514,rot)
    b.box(position(belt(a0+.541,.0,1.86)),(.011,.041,.013),SEAT,.00213,spin(Y,s*(a0+.541)))
    b.dome(c+n*1.471,(3.,3.,1.4),HOLLOW,9,6,rot)
    b.box(position(belt(a0+.786,1.1,.71)),(.012,.061,.009),EDGE2,.0014,spin(Y,s*(a0+.786)))
    # Woven pull tap inside the rim.
    b.curve([leather(s,3.14,y,r) for y,r in [(365.,2.),(394.,4.7),(411.,2.71),
                         (419.,-2.),(416.,-7.),(381.,-12.)]],4.137,BINDING,4,7)
def footwear():
    b=Garment("RiverLast")
    for s,sd in SIDES:
        last_shell(b,s,sd)
        bands(b,s,sd)
    return b

# Loose drill. The rise in front of the knee lets the patch open out in the
# forward swing. The taper through the cuff remains tucked into the boot.
PANTS=[
    (366.,121.,-13.,60.,72.),(394.,121.,-12.,61.,74.),
    (404.,121.,-12.,65.,78.),(412.,121.,-11.,71.,82.),
    (427.,120.,-9.,81.,90.),(449.,119.,-7.,80.,93.),
    (463.,117.,1.,76.,94.),(482.,115.,8.,80.,96.),
    (522.,113.,14.,78.,93.),(548.,112.,14.,78.,92.),
    (575.,110.,11.,83.,97.),(619.,107.,9.,84.,102.13),
    (687.,105.,5.,86.,113.),(754.,101.,2.,89.,117.),
    (791.,99.,-2.,95.,121.),(851.,93.,-3.,101.,131.),
    (906.,83.,-4.,98.,129.7),(956.,78.,-8.,88.,119.),
    (1007.,71.,-12.,76.,109.)]
@lru_cache(maxsize=16384)
def size_at(y):return [hermite(PANTS,y,i) for i in range(1,5)]
def drill(s,a,y,r=.0):
    x,z,w,d=size_at(y)
    u=sin(a)
    k=cos(a)
    mild=ease(384.,422.,y)
    seam=.52+.28*ease(.031,.88,k)
    b=(sin(9.*a+.0311*y)+.731*sin(13.*a-.0264*y)+.37*sin(17.*a-.023*y))*1.433
    b+=1.633*aperiodic(a,y)
    pinch=g(y,427.,33.)
    b+=pinch*(2.37*cos(13.*a+.037*y)+1.16*sin(17.*a-.062*y)+2.71*cos(8.*a+.71*s))
    for j,(pivot,height,width,tilt) in enumerate([(414.,5.73,9.,2.),(428.,-7.73,8.62,6.),
            (454.,5.31,12.,-13.),(469.,-5.77,14.61,18.),(503.,6.617,18.,-7.),
            (554.,-5.831,21.,-9.),(594.,7.461,22.,18.),(643.,-6.871,18.,-21.),
            (689.,6.33,26.8,27.),(739.,-6.13,21.,-19.),(784.,4.93,19.,31.),
            (837.,6.31,22.,-28.),(872.,-5.31,16.,8.)]):
        m=s*(6.71*cos(.61*j)+.019*(y-500))
        value=y-pivot+tilt*cos(a+.73*j)+6.613*sin(3.*a+j*.94)+m
        fold=crease(value,width)
        b+=fold*height*(.73+.234*sin(a+1.79*j))*(1.-.711*g(y,513.,74.)*max(k,.0))
    b=mild*(b+.315*sin(21.*a+y*.273))
    x+=(w+b+r)*power(u,.876)
    z+=(d+b+r)*power(k,.864)
    y+=2.77*mild*sin(3.*a+.926*s)
    return V((s*x,y,z))

def trousers():
    b=Garment("CanvasTrousers")
    for s,sd in SIDES:
        b.on("leg"+sd)
        b.mat(CANV)
        rows=[]
        for j in range(74):
            row=[]
            y=mix(367.,1007.,j/73.)
            for i in range(47):
                a=tau*i/46.
                mask=.169+(.23*sin(4.*a+y*.027)+.211)*g(y,434.,26.)+.212*g(y,524.,57.)
                row.append(b.stitch(drill(s,a,y),(.33*a,-.00436*y),.976,mask))
            rows.append(row)
        b.connect(rows,False,s<0.)
        # Topstitched flat-felled seams.
        for a,k,r in [(1.582,BINDING,2.913),(1.631,STITCH,.826),(1.524,STITCH,.821),(4.697,BINDING,2.413)]:
            b.curve([drill(s,a,mix(392.,943.,j/54.),1.731) for j in range(55)],r,k,1,5)
        for h,r,k in [(401.,2.33,BINDING),(405.,1.12,STITCH),(414.,1.02,STITCH)]:
            b.curve([drill(s,tau*i/55.,h,1.397) for i in range(56)],r,k,1,5)
        def panel(u,v,lift=.0):
            a=mix(-.83,1.219,u)+.049*sin(v*4.211+s)
            h=mix(471.7,663.6,v)+4.67*s+2.371*cos(6.11*u)+4.11*u
            return drill(s,a,h,4.87+lift+1.17*sin(v*6.28+.5))
        b.mat(REPAIR)
        rows=[]
        for j in range(29):
            row=[]
            v=j/28.
            for i in range(25):
                u=i/24.
                q=panel(u,v)
                line=.257*(.5+.5*cos(v*5.31+u*1.183))
                row.append(b.stitch(q,(u*.654,-v*.916),.976,line+.137))
            rows.append(row)
        b.connect(rows,False,s<0.)
        for a in range(4):
            def rim(t,h,r):
                u,v=[(t,h),(1.-h,t),(1.-t,1.-h),(h,1.-t)][a]
                return panel(u,v,r)
            b.curve([rim(i/30.,0.,.0) for i in range(31)],1.721,BINDING,1,5)
            b.curve([rim(i/30.,.024,.971) for i in range(31)],.815,STITCH,1,5)
            b.curve([rim(i/30.,.041,.411) for i in range(31)],.721,STITCH,1,5)
        for u in [.083,.934]:
            for v in [.064,.551,.944]:
                q=panel(u,v,1.49)
                m=spin(Y,s*mix(-.83,1.219,u))
                b.dome(q,(4.213,4.213,1.66),DARKER,8,6,m)
                b.dome(q+(m@Z)*1.76,(2.967,2.967,1.52),METAL,8,6,m)
    return b


# Only the skirt and the underside of the coat are visible from the eye.
# The hidden upper chest shares the shoulder silhouette of the shadow mesh.
WAISTLINE=[
    (829.,213.,172.,-163.),(839.,217.,174.,-164.),
    (867.,215.,171.,-161.),(931.,202.,166.,-154.),
    (995.,196.,157.,-148.),(1031.,187.,143.,-139.),
    (1049.,181.,134.,-132.),(1105.,179.,132.,-131.),
    (1119.,189.,141.,-137.),(1167.,194.,127.,-151.),
    (1199.,194.,90.,-163.),(1234.,189.,46.,-191.),
    (1271.,191.,-31.,-234.),(1321.,173.,-126.,-275.),
    (1357.,148.,-177.,-311.),(1388.,113.,-198.,-314.)]

@lru_cache(maxsize=16384)
def waist(y):return [hermite(WAISTLINE,y,i) for i in range(1,4)]
def jacket(a,y,r=.0):
    w,f,rear=waist(y)
    c=cos(a)
    k=sin(a)
    centre=.5*(f+rear)
    lift=ease(1045.,994.,y)+ease(1106.,1149.,y)
    fold=sin(9.*a+.015*y)+.463*cos(14.*a-.022*y)+.33*sin(21.*a-.052*y)
    tension=sin(15.*a+.019*y+.77*sin(7.*a-y*.012))+.59*sin(24.*a-.023*y)
    curve=lift*(fold*4.169+tension*1.67+aperiodic(a,y))
    curve+=lift*6.341*crease(y-1151.-28.*cos(4.*a),21.)*ease(-.4,.8,c)
    curve+=lift*5.312*crease(y-1011.-16.*cos(5.*a),14.)*ease(-.4,.8,c)
    curve-=lift*4.31*g(y,901.,108.)*g(c,.863,.179)
    sag=5.63*sin(4.*a)+2.19*cos(11.*a)+2.11*sin(8.*a)
    x=power(k,.882)*(w+r+curve)
    z=power(c,.841)*((f-rear)*.5+r+curve)+centre
    return V((x,y+lift*sag,z))
def body_panel(b,fn,n,m,key,edge=.133,grain=(1.,1.),rev=False):
    b.mat(key)
    rows=[]
    for j in range(m):
        v=j/float(m-1)
        row=[]
        for i in range(n):
            u=i/float(n-1)
            p=fn(u,v)
            wear=edge+.26*(1.-ease(.0,.109,min(u,1.-u,v,1.-v)))
            row.append(b.stitch(p,(u*grain[0],-v*grain[1]),.993,wear))
        rows.append(row)
    b.connect(rows,False,rev)
    return rows

def keeper_smock():
    b=Garment("MooringJacket")
    b.on("skirt")
    def shell(u,v):
        return jacket(tau*u,mix(829.,1388.,v))
    shell_rows=body_panel(b,shell,79,66,SHELL,.075,(4.731,2.553))
    b.mat(DARKER)
    b.face(*shell_rows[-1][:-1])
    for h,k,r in [(830.,BINDING,4.11),(839.,STITCH,1.),(847.,STITCH,.817)]:
        path=[jacket(tau*i/96.,h,2.63) for i in range(97)]
        b.curve(path,r,k,1,6)
    # Concealed placket and pressed studs.
    def front(u,v):
        a=mix(-.127,.124,u)
        y=mix(832.,1291.,v)
        return jacket(a,y,5.63)
    body_panel(b,front,9,47,BINDING,.179,(.426,2.8))
    for u in [.0,.081,.931,1.]:
        b.curve([front(u,j/60.)+Z*1.031 for j in range(61)],
                 1.57 if u in [.0,1.] else .821,BINDING if u in [.0,1.] else STITCH,1,5)
    for v in [.084,.284,.684,.898]:
        centre=front(.441,v)
        b.dome(centre+Z*2.7,(9.91,9.91,3.911),DARKER,16,8)
        b.torus(position(centre+Z*4.41),Z,.00731,.00134,WELT,17,5)
        b.dome(centre+Z*6.,(3.49,3.49,1.41),MUD,9,5)

    # A patch pocket partly folded into the hem.
    for s in [-1,1]:
        def side(u,v):
            angle=s*mix(.316,1.169,u)
            y=mix(871.,1009.+13.*u,v)+3.*s
            return jacket(angle,y,7.63+4.41*sin(u*pi)*sin(v*pi))
        def flap(u,v):
            angle=s*mix(.307,1.171,u)
            y=mix(967.+13.*u-12.31*sin(pi*u),1017.+13.*u,v)+3.*s
            return jacket(angle,y,19.1-9.17*v+2.*sin(pi*u))
        body_panel(b,side,21,21,SHELL,.137,(.761,.673),s<0)
        body_panel(b,flap,21,9,BINDING,.175,(.718,.22),s<0)
        for f in [side,flap]:
            for v in [.0,.048]:
                path=[f(j/28.,v) for j in range(29)]
                b.curve(path,1.113 if v>0 else 2.337,STITCH if v>0 else BINDING,1,5)
        n=axis((s*.631,.0,.836))
        b.tube(position(flap(.5,.356)),position(flap(.5,.356)+n*4.),.00531,DARKER,13,bevel=.00063)

    b.on("Lumbar")
    def leather_belt(u,v):
        return jacket(u*tau,mix(1047.,1109.,v),8.261)
    body_panel(b,leather_belt,77,9,SEAT,.087,(3.637,.271))
    for y,r,k in [(1047.,2.317,WELT),(1051.,.98,STITCH),(1105.,.884,STITCH),(1109.,2.317,WELT)]:
        b.curve([jacket(tau*i/88.,y,8.376) for i in range(89)],r,k,1,6)
    for s in [-1,1]:
        for a in [.268,.407,.54,.677,.814,.95,1.08]:
            p=V((s*sin(a),.0,cos(a)))
            for h in [-11.,11.]:
                loc=jacket(s*a,1079.+h,8.741)
                b.dome(loc,(3.11,3.11,1.813),HOLLOW,11,6,spin(Y,s*a))
        for a in [.353,.916,1.813,2.611]:
            loc=jacket(a*s,1078.,10.1)
            b.box(position(loc),(.014,.073,.018),WELT,.00231,spin(Y,a*s))
    centre=jacket(.043,1076.,19.91)
    b.box(position(centre-Z*5.4),(.106,.056,.009),SEAT,.00271)
    frame(b,centre,83.17,64.311,4.43,spin(Z,-.064))
    for x in [-1.,1.]:
        b.tube(position(centre+X*(41.*x)-Y*25.),position(centre+X*(41.*x)+Y*25.),.00561,METAL,11,bevel=.0011)

    # A belt pouch, its lower half tilting out from the jacket.
    loc=V((-176.,982.,134.))
    turn=spin(Y,-.931)@spin(X,-.169)@spin(Z,-.084)
    def around(x,y,z):
        return loc+turn@V((x,y,z))
    for x in (-34.,34.):
        b.box(position(around(x,71.,-16.)),(.018,.127,.031),WELT,.004,turn)
    b.box(position(loc),(.129,.136,.066),COTTON,.016,turn,steps=4)
    b.box(position(around(.0,46.,19.)),(.134,.061,.043),COTTON,.013,turn,steps=4)
    b.box(position(around(.0,17.,41.)),(.027,.109,.013),SEAT,.005,turn,steps=3)
    frame(b,around(.0,-7.,48.),31.9,19.71,1.73,turn)
    for s in [-1.,1.]:
        b.curve([around(49.*s,y,33.6) for y in range(-47,51,5)],1.13,STITCH,1)
    b.curve([around(x,31.-11.4*g(x,.0,31.),41.) for x in range(-51,52,5)],1.23,STITCH,1)
    b.dome(around(.0,50.,47.),(5.931,5.931,1.91),METAL,10,7,turn)

    # Brass key on a steel split ring. A separate joint takes its weight.
    loop=V((114.,1080.,126.))
    turn=spin(Y,.614)
    b.box(position(loop-Y*11.),(.018,.079,.011),SEAT,.00216,turn)
    b.dome(loop+turn@Z*7.,(4.231,4.231,2.13),METAL,11,6,turn)
    b.on("Loop")
    def at(x,y,z):
        return position(loop+turn@V((x,y,z)))
    b.torus(at(0.,-58.,9.),turn@Z,.01817,.00214,METAL,23,6)
    b.torus(at(2.,-79.,9.),turn@X,.0061,.00174,METAL,16,6)
    b.tube(at(2.,-77.,9.),at(2.,-131.,11.),.00317,METAL,11,bevel=.00067)
    for j in [0,1]:
        b.box(at(8.7,-118.-j*9.,10.),(.0131,.0064,.0049),METAL,.00067,turn)
    return b


# Lower-cost shell visible only to shadow maps. A single material allows
# one pass per light, even with separate weighted arms, hood and head.
def shade():
    b=Garment("ShadeKeeper")
    t=DARKER
    b.on("Thorax")
    b.dome((0.,1306.,-17.),(223.,234.,153.),t,18,14)
    b.dome((0.,1451.,-106.),(178.,132.,127.),t,15,12)
    b.dome((.0,1393.,-17.),(267.,106.,134.),t,17,10)
    b.on("Lumbar")
    b.dome((.0,1166.,-.0),(194.,156.,148.),t,18,10)
    b.on("Head")
    b.dome((.0,1522.,22.),(83.,91.,86.),t,16,10)
    b.dome((.0,1618.,57.),(94.,133.,127.),t,17,13,spin(X,.087))
    b.dome((.0,1686.,46.),(107.,93.,126.),t,17,13)
    b.dome((.0,1716.,6.),(84.,71.,89.),t,15,9)
    b.dome((.0,1614.,173.),(22.,28.,21.),t,9,7)
    b.dome((.0,1543.,116.),(69.,62.,53.),t,11,9)
    for s,sd in SIDES:
        c,d,e=[RIG[n+sd][1] for n in ('Arm','Elbow','Hand')]
        b.on("Arm"+sd)
        b.orb(c,(.096,.089,.092),t,11,8)
        b.tube(c,d,.093,t,11,r2=.073,bevel=.014)
        b.orb(c.lerp(d,.39),(.101,.119,.099),t,11,8)
        b.on("Elbow"+sd)
        b.orb(d,(.081,.079,.081),t,11,8)
        b.tube(d,e,.079,t,11,r2=.061,bevel=.011)
        b.tube(d.lerp(e,.81),d.lerp(e,.96),.066,t,11,r2=.063,bevel=.004)
        b.on("Hand"+sd)
        b.orb(e,(.046,.064,.089),t,11,8)
        hip,knee,ankle=[RIG[n+sd][1] for n in ('Femur','Knee','Ankle')]
        b.on("Femur"+sd)
        b.orb(hip,(.108,.109,.138),t,11,8)
        b.tube(hip,knee,.108,t,13,r2=.081,bevel=.014)
        b.on("Knee"+sd)
        b.orb(knee,(.079,.089,.092),t,11,8)
        b.tube(knee,ankle,.080,t,13,r2=.059,bevel=.013)
        b.on("Ankle"+sd)
        b.box(ankle+V((.0,-.061,.086)),(.114,.083,.301),t,.032,spin(Y,.053*s),steps=2)
        b.orb(ankle,(.049,.091,.073),t,11,8)
    b.on("Pelvis")
    b.dome((.0,957.,.0),(213.,164.,163.),t,15,12)
    return b

def firearm(i):
    b=Garment("ShadeGun"+str(i),"Receiver")
    t=DARKER
    c=RIG["Receiver"][1]
    b.box(c-Y*.039,(.053,.132,.068),t,.007,spin(X,-.147),steps=1)
    if i==0:
        b.box(c+Z*.101+Y*.037,(.041,.066,.247),t,.007,steps=1)
        b.tube(c+Y*.023+Z*.187,c+Y*.023+Z*.259,.013,t,9)
        b.box(c+Y*.068+Z*.183,(.011,.036,.012),t)
    else:
        b.box(c+Z*.113+Y*.043,(.071,.107,.342),t,.021,steps=1)
        b.box(c-Z*.18+Y*.006,(.063,.093,.341),t,.022,spin(X,-.127),steps=1)
        b.box(c-Z*.327+Y*.006,(.063,.148,.046),t,.013,steps=1)
        b.tube(c+Y*.036+Z*.243,c+Y*.036+Z*(.849 if i==1 else .724),.021,t,11)
        b.box(c+Y*.011+Z*.383,(.066,.084,.286),t,.027,steps=2)
        if i==1:
            b.tube(c-Y*.006+Z*.321,c-Y*.006+Z*.771,.019,t,9)
        else:
            b.box(c+Z*.148-Y*.103,(.046,.211,.093),t,.013,spin(X,.33),steps=1)
            b.box(c+Z*.614+Y*.073,(.029,.107,.024),t,.003)
    return b


def front_piece(p):
    q=point(p)
    if q.y<1001.:
        side="L" if q.x>=.0 else "R"
        amt=ease(1004.,854.,q.y)*(.212+.304*ease(.0,131.,abs(q.x)))
        return pair("Pelvis","Femur"+side,amt)
    if q.y<1152.:return pair("Pelvis","Lumbar",ease(1001.,1148.,q.y))
    return pair("Lumbar","Thorax",ease(1152.,1299.,q.y))

def make(name,parts,samples=20):
    for p in parts:
        p.create()
        n=sum(len(face)-2 for face in p.polys)
        print("DRESS",p.name,len(p.pts),n)
    if samples>0:bake([p for p in parts if not p.name.startswith("Shade")],.138,samples)
    arm=skeleton(RIG)
    arm.name='ZatonKeeper'
    for b in parts:
        assert len(b.pts)==len(b.labels),b.name
        bind(b,arm,dict(WEIGHTS,skirt=front_piece))
    print("SKELETON",name,len(RIG))
    export(name,parts)

if __name__=="__main__":
    reset()
    make("keeper",[trousers(),footwear(),keeper_smock(),shade()]+[firearm(i) for i in range(3)],36)
