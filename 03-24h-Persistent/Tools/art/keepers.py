"""The keeper's left hand. A lined leather gauntlet with a heart dial.
Dimensions in mm in tools, exported in metres. Four finger caps, topstitched
panels, watch and cuff share a live skeleton for reaching and waving.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from hands import *
from mathutils.bvhtree import BVHTree
from fauna import remap

SIDE="L"
W=hand_origin(SIDE)
D=axis(JOINT["ElbowL"]-W)
U=axis(D.cross(Z))
N=axis(U.cross(D))
C=W+D*66.+N*33.
PALM="WristL"
WRIST="TwistL"
SKIN="leather"
RIM="lightleather"
INK="sole"
CORD="seam"
STITCH="thread"
def patch(b,curve,k,r=1.177,mat=INK):
    b.curve(curve,r,mat,k,7)

def tuck(b,curve,r=.411,mat=STITCH):
    for i in range(0,len(curve)-1,3):
        part=curve[i:i+3]
        if len(part)>1:b.curve(part,r,mat,1,5)

def fit(a,y,girth=1.04):
    return palm_at(1.,SIDE,a,y,girth)
def knuckle(b):
    # A separate saddle of thicker cowhide and a raised bead on the edges.
    b.on(PALM)
    def back(x,y,r):
        width,inner,front,deep=palm_key(y)
        c=clamp((x-(inner+width)*.5)/((width-inner)*.5),-.996,.996)
        a=math.acos(power(c,1./.78))
        return fit(a,y,r)
    def point(u,v):
        x=v*(24.01+5.42*u+1.314*sin(pi*u))-.441*u
        y=mix(13.873+11.437*v*v,78.212+4.384*cos(2.148*v),u)
        y-=7.187*g(v,-.91,.37)*u
        edge=min(1.-u,u,1.-abs(v))
        lift=1.711+1.935*ease(.0,.081,edge)+.251*sin(pi*u)
        lift+=.481*sin(11.*u+v)*sin(v*4.3)
        return back(x,y,lift)
    rows=[]
    b.mat(INK)
    for i in range(41):
        u=i/40.
        row=[]
        for j in range(48):
            v=mix(-1.,1.,j/47)
            p=point(u,v)
            row.append(b.stitch(p,(v*.63,u*.611),.966,.262))
        rows.append(row)
    b.connect(rows,False,False)
    for s in [-1,1]:
        patch(b,[point(i/40.,s) for i in range(41)],1,1.215,RIM)
        tuck(b,[point(i/60.,s*.903)+Z*.336 for i in range(61)],.457)
    for v in [.0,1.]:
        patch(b,[point(v,mix(-1.,1.,i/48.)) for i in range(49)],1,1.13,RIM)
        u=.061 if v==0. else .95
        tuck(b,[point(u,mix(-.88,.88,i/54.))+Z*.511 for i in range(55)],.41)
    # Three stitched raised darts on the back of the hand.
    for j in [-1.,.0,1.]:
        def dart(t,off=.0):
            return point(.119+.73*t,.532*j*(.68+.37*t)+off)
        for off in [-.05,.05]:
            tuck(b,[dart(i/42.,off)+Z*.531 for i in range(43)],.371,CORD)
        patch(b,[dart(i/37.)+Z*.367 for i in range(38)],1,1.28,SKIN)
    # Tighter grain at the root of the thumb.
    for a in [.117,2.994]:
        patch(b,[fit(a+.067*sin(i*.076),mix(-9.,71.,i/41.),.883) for i in range(42)],1,1.06,INK)
        tuck(b,[fit(a+.089,mix(4.,72.,i/63.),1.291) for i in range(64)],.441,CORD)

def tops(b,base):
    surface=BVHTree.FromPolygons([remap(p)*1000. for p in base.pts],base.polys)
    for i in range(5):
        key,path,n,u,v=digit_frame(1.,SIDE,i)
        b.on("finger"+key)
        def edge(t,a,r):
            c=spline(path,t)
            axis_d=axis(spline(path,min(1.,t+.001))-spline(path,max(.0,t-.001)))
            x,z=perps(axis_d,u)
            k=t*3.
            radius=RADII[i]*(.973-.0891*k+.077*g(k,1.,.186)+.0691*g(k,2.,.168)+.073*g(k,2.52,.263))
            radius+=RADII[i]*.167*g(k,.1,.38)
            if i==4:radius+=RADII[i]*.423*g(k,.71,.633)
            fade=max(.103,math.sqrt(max(.0,1.-ease(2.532,3.,k)**1.737)))
            depth=(1.017+.043*g(k,1.733,.34))*radius
            span=fade*(radius*x*power(cos(a),.866)+depth*z*power(sin(a),.866))
            radial=axis(span)
            q,normal,idx,distance=surface.ray_cast(c,radial,span.length+2.617)
            if q is None or distance<span.length-3.639:q=c+span
            return q+radial*r
        for side in [0.,pi]:
            p=[edge(mix(.117,.979,j/37.),side+.034,.137) for j in range(38)]
            patch(b,p,1,.758,INK)
            tuck(b,[edge(mix(.147,.917,j/44.),side+.15,.349) for j in range(45)],.31,CORD)
        # Knuckle guards and accordion ridges over both interphalangeal joints.
        for point,f in [(1,.31),(2,.648)]:
            p=[edge(f,mix(.024,pi-.024,j/24.),.175) for j in range(25)]
            patch(b,p,1,.871 if point==1 else .641,RIM)
        centre=path[0].lerp(path[1],.227)
        c=centre+v*RADII[i]*1.17
        basis=Matrix((u,v,n)).transposed()
        b.dome(c,(RADII[i]*.779,2.71,9.391),RIM,15,8,basis)
        tuck(b,[c+v*1.83+u*(5.219*cos(tau*j/24))+n*(7.074*sin(tau*j/24)) for j in range(25)],.366,CORD)

def shell_hand():
    WEIGHTS["carpusL"]=palm_weight("L")
    base=setup(1.,SIDE,False)
    base.mats=[SKIN]*len(base.mats)
    base.name="Keepsake"
    base.relax=24
    work=Garment("Thimble")
    knuckle(work)
    tops(work,base)
    # Narrow band at the flexible wrist.
    for y,k,r in [(-9.,INK,1.07),(-2.,RIM,1.02),(.6,CORD,.437)]:
        work.on("carpusL")
        patch(work,[fit(tau*j/64.,y,.951) for j in range(65)],1,r,k)
    return [base,work]


def wrist_pos(t,a,x,y):
    return W+D*t+x*U*math.cos(a)+y*N*math.sin(a)
def cuff():
    b=Garment("Oilskin")
    b.on(WRIST)
    def turn(t,a,r):
        return wrist_pos(t,a,1.116*r,r)
    def section(profile,k):
        b.mat(k)
        rows=[]
        for t,r in profile:
            ring=[]
            for j in range(53):
                a=tau*j/52.
                p=turn(t,a,r)
                detail=.331*sin(a*7.+t*.103)+.134*sin(a*17.-t*.153)
                p+=axis(p-W-D*t)*detail
                ring.append(b.stitch(p,(a*.38,t*.012),.87,.29))
            rows.append(ring)
        b.connect(rows,False,True)
    section([(3.,23.),(6.,25.),(11.,26.121),(21.,27.5),(35.,28.1),(43.,29.7),
             (66.,31.82),(85.,34.01),(114.,37.73),(128.,36.)],SKIN)
    section([(6.,24.),(8.,27.),(11.,28.),(15.,27.33),(17.,26.8)],INK)
    section([(34.,28.),(39.,33.),(41.,34.21),(87.,35.342),(91.,34.64),(94.,33.83)],INK)
    for t,r in [(8.,26.783),(16.,26.79),(41.,34.013),(89.,35.311),(105.,37.42)]:
        patch(b,[turn(t,tau*i/64.,r) for i in range(65)],1,1.141,RIM)
        tuck(b,[turn(t+2.9,tau*i/115.,r+.141) for i in range(116)],.478)
    for s in [-1,1]:
        centre=W+D*63.+U*(38.3*s)
        b.dome(centre,(2.411,12.433,6.158),RIM,14,9,Matrix((U,D,N)).transposed())
        b.tube(position(centre+U*s*1.516),position(centre+U*s*3.514),.0041,'brass',15,bevel=.00055)
    return b

def tunic():
    b=Garment("Surveyor")
    b.on(WRIST)
    def surface(t,a,off=.0):
        edge=1.-ease(109.,133.,t)
        taper=ease(107.,248.,t)
        amount=41.+21.17*taper
        twist=.0078*t+.49*sin(t*.036)+.131*sin(t*.095)
        fold=4.681*sin(t*.146+1.414*sin(2.*a)+.671*twist)+2.32*sin(t*.251+twist-a)
        fold+=2.884*sin(4.136*a+twist)+1.861*sin(8.*a+twist-.171)
        crease=g(t,132.+4.568*sin(3.*a),5.068)+g(t,206.+7.867*sin(5.*a),5.241)
        r=amount+(1.-edge)*(fold-5.01*crease)+off
        fabric=1.417*math.cos(3.1*a+t*.111)+.61*sin(t*.217-a*11.)
        return wrist_pos(t+fabric,a,r*1.065,r)
    b.mat("canvas")
    rows=[]
    for i in range(94):
        t=mix(102.,417.,i/93.)
        row=[]
        for j in range(55):
            a=tau*j/54.
            p=surface(t,a)
            row.append(b.stitch(p,(a*.56,t*.008),.891,.22))
        rows.append(row)
    b.connect(rows,False,True)
    for t,r in [(107.,3.947),(121.,2.113),(139.,1.649)]:
        patch(b,[surface(t,tau*j/56.,.9) for j in range(57)],1,r,"strip")
        tuck(b,[surface(t+4.41,tau*j/117.,1.1) for j in range(118)],.587,CORD)
    for a in [.633,3.911]:
        patch(b,[surface(t,a,.317) for t in range(113,402,3)],1,2.117,"strip")
        for da in [-.101,.101]:
            tuck(b,[surface(t,a+da,.25) for t in range(113,402,2)],.584,CORD)
    band=Matrix((U,D,N)).transposed()
    for s in [-1,1]:
        c=surface(148.,.62 if s<0 else 3.91,.713)
        b.dome(c,(5.283,10.717,5.318),"leather",15,9,band)
    return b


CENTRE=C+N*12.98
def dial():
    b=Garment("LifeGauge")
    b.on(WRIST)
    def disk(lo,hi,r,k,n=54,bevel=.82):
        b.tube(position(C+N*lo),position(C+N*hi),r*.001,k,n,bevel=bevel*.001)
    disk(-10.,.0,28.761,INK)
    disk(-4.,5.,25.416,"bronze")
    disk(1.42,11.81,23.166,"brass",64,.671)
    disk(9.4,12.12,21.03,"iron")
    disk(11.,12.337,19.631,"gauge",74,.14)
    for off,r,bead,k in [(2.1,23.242,.681,"iron"),(9.3,23.16,.736,"bronze"),
                         (12.36,20.56,1.121,"brass"),(12.37,18.614,.321,"iron")]:
        b.torus(position(C+N*off),N,r*.001,bead*.001,k,64,7)
    for s in [-1,1]:
        p=C+U*s*24.1+N*4.86
        b.tube(position(p-U*2.7),position(p+U*2.7),.0051,"bronze",14,bevel=.0005)
        b.screw(position(p+N*4.77),N,.00273,"polish","black")
    for j in range(41):
        a=mix(-.27*pi,1.27*pi,j/40.)
        direction=U*cos(a)+D*sin(a)
        p=C+N*12.571
        color="red" if j>30 else "iron"
        b.tube(position(p+direction*(11.7 if j%5==0 else 14.716)),position(p+direction*17.314),
               .00053 if j%5==0 else .000261,color,7)
    # Pair of engraved bars and the heart counterweight.
    p=C+N*12.584-D*7.
    for s in [-1,1]:
        b.tube(position(p-D*1.381*s-U*5.),position(p-D*1.381*s+U*5.),.000351,"bronze" if s<0 else "iron",6)
    b.dome(CENTRE+N*.48,(1.971,1.971,1.271),"bronze",18,11,Matrix((U,D,N)).transposed())
    joint("Pointer",WRIST,CENTRE)
    b.on("Pointer")
    b.tube(position(CENTRE-U*4.349),position(CENTRE+U*16.31),.000861,"red",8,.000253)
    b.dome(CENTRE-U*3.48,(1.634,1.047,.661),"iron",14,8,Matrix((U,D,N)).transposed())
    return b

def build():
    reset()
    parts=shell_hand()+[cuff(),tunic(),dial()]
    for part in parts:
        part.create()
    bake(parts,.034,29)
    selected=["ElbowL",WRIST,PALM]+[d+SIDE+str(j) for d in DIGITS for j in range(3)]+["Pointer"]
    bones={k:(BONES[k][0] if k!="ElbowL" else None,BONES[k][1]) for k in selected}
    skeleton_obj=skeleton(bones)
    skeleton_obj.name="Смотритель"
    for b in parts:bind(b,skeleton_obj,WEIGHTS)
    print("GLOVE left",len(bones),"joints")
    export("keepers",parts)

if __name__=="__main__":build()
