"""Half drowned train No 47, measured from the rear vestibule at deck height.
The nominal cab is at +X. The long wall facing the passengers is at +Z.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from coachworks import *
BONE='rime'
STRIPE='bloodorange'
RUBBER='washer'
DARK='cabdark'
ROOF='pitch'
TRIM='tin'
DECK='coupler'
COPPER='jumper'
GLASS='lampblack'
H=1.637
LOW=.923
HIGH=2.077
LENGTH=19.341
def flat(b,points,n,key,ao=1.,edge=.0):
    polygon(b,points,n,key,ao,edge)

def gasket(b,p,u,v,w,h,r,finish=BONE,clip=False):
    c=V(p)
    d=u.cross(v)
    # Rolled lips and deep rubber gasket in the pressed opening.
    pressed(b,p,u,v,w,h,r,[(.091,-.008,.0,.67),(.071,.011,.545),(.036,.017,.823),(.027,.011,.0,.776)],finish,4)
    pressed(b,p,u,v,w,h,r,[(.032,.008,.0,.765),(.022,.031,.2,.901),(.006,.026,.188,.67),(-.004,-.027,.1,.414),(.0,-.067,.0,.611),(.024,-.081,.0,.781)],RUBBER,4)
    if clip:
        pressed(b,c+d*.01,u,v,w,h,r,[(.062,.003,.6),(.042,.014,.99)],TRIM,4)

def rim(b,c,u,v,w,h,r,surplus,k=BONE,clip=False):
    # A true hole: the corner patches are bounded by a straight box sill and a quadrant.
    c=V(c)
    n=u.cross(v)
    sw=w*.5+surplus
    sh=h*.5+surplus
    rad=r+surplus
    for i in range(4):
        sx=1 if i in (0,3) else -1
        sy=1 if i in (0,1) else -1
        a=c+u*(sx*sw)+v*(sy*sh)
        hub=a-rad*(sx*u+sy*v)
        for j in range(5):
            phi=pi*.5*(i+j/5)
            theta=phi+pi*.1
            q=hub+rad*(u*cos(phi)+v*sin(phi))
            end=hub+rad*(u*cos(theta)+v*sin(theta))
            flat(b,[a,q,end],n,k,.92)
    gasket(b,c,u,v,w,h,r,k,clip)

def bolts(b,p,u,d,span,count,r=.017,k=TRIM):
    for i in range(count):
        q=p+u*(span*i)
        b.tube(q,q+d*(r*.694),r,k,6,r*.757,ao=.827)
def duct(b,a,c,r=.021,k=DECK):
    b.tube(a,c,r,k,7)

def marker(b,c,d,r):
    c,d=V(c),V(d)
    bands(b,TRIM,d,c,[(-r*.317,1.318*r,.31,.581),(-r*.11,1.297*r,.41),(.148*r,1.042*r,.897),(.121*r,.94*r,.57),(-r*.41,.901*r,.0,.54)],20)
    b.tube(c-d*.117,c-d*.01,r*.967,DARK,22)
    b.orb(c-d*r*.089,(r*.261,r*.856,r*.856),GLASS,16,6)
    b.torus(c+d*r*.067,d,r*1.173,.017,DECK,20,5)
    for i in range(6):
        a=tau*(i+.33)/6
        k=c+r*1.144*(Y*cos(a)+Z*sin(a))
        b.tube(k,k+d*.021,.017,DECK,5)


TALL=2.341
STRIPS=[(-.166,.126,BONE),(.126,.758,STRIPE),(.758,.818,BONE),(.818,.884,STRIPE),(.884,LOW,BONE)]
MAIN=[.679+1.528*i for i in range(10)]
DOOR=16.479
DOOR_W=1.617
RADIUS=.527
FRONT=LENGTH+RADIUS
SILL=.934
CAB=1.687
WING=H-RADIUS
PANE_W=.949
PANE_H=.896
BOW=.171
RAKE=math.atan(BOW)
CENTER=1.48

def rectangle(b,x1,x2,y1,y2,k,s,z=H,d=.069):
    b.box(((x1+x2)*.5,(y1+y2)*.5,(z-d*.5)*s),(x2-x1,y2-y1,d),k)

def sidewall(b,s):
    u=X*s
    normal=Z*s
    end=DOOR-DOOR_W*.5
    start=DOOR+DOOR_W*.5
    for x1,x2 in [(-.09,end),(start,LENGTH)]:
        for bot,top,k in STRIPS:
            rectangle(b,x1,x2,bot,top,k,s)
    rectangle(b,-.09,end,HIGH,TALL,BONE,s)
    rectangle(b,start,LENGTH,LOW,1.024,BONE,s)
    tip=bow_x(TALL)-RADIUS
    flat(b,[(start,1.024,H*s),(LENGTH,1.024,H*s),(tip,TALL,H*s),(start,TALL,H*s)],Z*s,BONE)
    a=-.09
    for j,x in enumerate(MAIN):
        # The opening is larger than the clear width by .034 on each side.
        w=.589
        if w<x-a:
            rectangle(b,a,x-w,LOW,HIGH,BONE,s)
        a=x+w
        center=V((x,CENTER+.02,H*s))
        rim(b,center,u,Y,w*2.-.068,HIGH-LOW-.068,.093,.034,BONE,j%3==0)
        if j in ([1,4,8] if s<0 else [2,3,7]):
            b.box(center+Y*.151-normal*.013,(w*2,.039,.061),TRIM)
            b.box(center+Y*.186-normal*.023,(w*2,.019,.042),DARK)
    rectangle(b,a,end,LOW,HIGH,BONE,s)
    for h in [.024,.162,.302,.44,.583]:
        for dx in [.0,.029]:
            o=Y*(h+dx)+normal*(H+.013)
            duct(b,o-X*.081,o+X*end,.018,STRIPE if h>.071 else BONE)
    for h in [2.192,2.273]:
        b.box((end*.5,h,(H+.009)*s),(end,.023,.024),BONE)
    # Rows of spot welds and riveted strengthening posts in the cab sides.
    for x in [.081,3.012,7.601,13.686,end-.053,start+.068,18.109,LENGTH-.15]:
        strip=Y*(-.073)+X*x+normal*H
        bolts(b,strip,Y,normal,.195,12,.013,TRIM)
    for x in [start+.041,18.638]:
        for bot,top,k in STRIPS+[(LOW,TALL,BONE)]:
            b.box((x,(bot+top)*.5,(H+.014)*s),(.039,top-bot,.025),k)

def sliding(b,s):
    normal=Z*s
    center=DOOR
    # The leaves sit below the curved opening flange.
    c=X*center+Y*1.132+normal*H
    rim(b,c,X*s,Y,DOOR_W-.068,2.404-.068,.173,.034,BONE,True)
    rectangle(b,DOOR-DOOR_W*.5,DOOR+DOOR_W*.5,-.156,-.07,DECK,s)
    for j in [-1,1]:
        left=center+DOOR_W*.5*min(j,0)+.017
        right=left+DOOR_W*.5-.034
        x=(left+right)*.5
        for y1,y2,k in STRIPS:
            rectangle(b,left,right,max(y1,-.078),y2,k,s,H-.087)
        rectangle(b,left,right,LOW,1.176,BONE,s,H-.087)
        rectangle(b,left,right,2.05,TALL,BONE,s,H-.087)
        for t in [-1,1]:
            a,bx=sorted([x+.226*t,x+t*(right-left)*.5])
            rectangle(b,a,bx,1.176,2.05,BONE,s,H-.087)
        rim(b,V((x,1.613,(H-.088)*s)),X*s,Y,.406,.828,.073,.023,BONE)
        rectangle(b,x-j*.344-.035,x-j*.344+.035,.87,1.021,DARK,s,H-.071)
        edge=V((center+j*DOOR_W*.524,.182,(H+.026)*s))
        line(b,rounded_line([edge,edge+normal*.102,edge+Y*.827+normal*.102,edge+Y*.827]),.027,TRIM)
        for ht in [0,.83]:
            loc=edge+Y*ht
            b.tube(loc-normal*.054,loc+normal*.027,.059,DECK,8,.047)
    rectangle(b,center-.021,center+.021,-.077,TALL,RUBBER,s,H-.122)
    rectangle(b,center-.816,center+.816,-.168,-.081,DECK,s,H+.091,.24)
    rectangle(b,center-.781,center+.781,-.309,-.264,TRIM,s,H+.204,.329)
    for j in [-1,1]:
        b.box((center+j*.676,-.19,(H-.067)*s),(.054,.41,.186),DECK)

def bow_x(h):
    return FRONT-max(.0,h-1.024)*BOW
def hood_curve(b,s):
    # The corner described by a quarter circle continues above the sloping screen.
    for y0,y1,k in STRIPS+[(LOW,1.024,BONE),(1.024,TALL,BONE)]:
        def point(u,v):
            angle=.5*pi*u
            y=mix(y0,y1,v)
            return V((bow_x(y)-RADIUS+RADIUS*cos(angle),y,s*(WING+RADIUS*sin(angle))))
        grid(b,k,9,1,point,X+s*Z)

    for theta in [.141,.871,1.428]:
        d=X*cos(theta)+Z*(sin(theta)*s)
        for i in range(10):
            h=i*.233+.063
            at=V((bow_x(h)-RADIUS,h,WING*s))+RADIUS*d
            b.tube(at,at+d*.011,.016,TRIM,5)

def faceplate(b):
    def strip(low,high,left,right,k=BONE):
        if high<=low+.000001:return
        h=(low+high)*.5
        dx=bow_x(high)-bow_x(low)
        dh=high-low
        slope=-math.atan2(dx,dh)
        d=V((cos(slope),sin(slope),.0))
        c=V((bow_x(h),h,(left+right)*.5))-d*.052
        b.box(c,(.104,math.hypot(dx,dh),right-left),k,rot=spin(Z,slope))
    lo=CAB-(PANE_H*.5+.031)*cos(RAKE)
    hi=CAB+(PANE_H*.5+.031)*cos(RAKE)
    for low,high,k in STRIPS+[(LOW,1.024,BONE),(1.024,lo,BONE),(hi,TALL,BONE)]:
        strip(low,high,-WING,WING,k)
    strip(lo,hi,-.043,.043)
    up=spin(Z,RAKE)@Y
    d=spin(Z,RAKE)@X
    for s in (-1,1):
        centre=.043+PANE_W*.5+.031
        outer=(centre*2-.043)*s
        strip(lo,hi,min(outer,WING*s),max(outer,WING*s))
        c=V((bow_x(CAB),CAB,centre*s))
        rim(b,c,-Z,up,PANE_W,PANE_H,.146,.031,BONE,True)
        marker(b,V((FRONT+.047,.336,s*.896)),X,.133)
        # One wiper hanging from its park position and a second from the top.
        for top in [-1,1]:
            pivot=c+up*(.546*top)+Z*((.131 if top>0 else -.252)*s)
            far=pivot+d*.073+Z*(.232*s*top)-up*(top*.343)
            b.tube(pivot,pivot+d*.098,.034,DECK,8)
            duct(b,pivot+d*.082,far,.017,TRIM)
            span=up*(-top*.224)+Z*(.138*top*s)
            duct(b,far-span,far+span,.022,RUBBER)
        hood_curve(b,s)
    # Two inset, high-contrast railway digits, in filled strokes.
    centre=V((FRONT+.012,.452,.0))
    def mark(i,j):
        def p2(pt):return centre+Y*pt[1]-Z*pt[0]
        a=p2(i)
        c=p2(j)
        u=X.cross((c-a).normalized())*.019
        flat(b,[a-u,a+u,c+u,c-u],X,'number')
    for edge in [((-.053,.148),(-.196,-.042)),((-.196,-.023),(-.007,-.023)),
        ((-.047,.146),(-.047,-.147)),((.027,.126),(.198,.126)),((.187,.147),(.079,-.149))]:
        mark(*edge)


ROOF_H=.821
def brow(z):
    diff=max(0.,abs(z)-WING)
    return bow_x(TALL)-RADIUS+sqrt(max(.0,RADIUS**2-diff**2))

def roofpoint(a,x,rise=0.):
    return V((x,TALL+(ROOF_H+rise)*sin(a),(H+rise)*cos(a)))

def fanlight(b,p,a,width):
    tilt=spin(X,-a)
    u=tilt@Y
    normal=tilt@Z
    b.box(p,(width,.246,.089),DECK,rot=tilt)
    b.box(p+.051*normal,(width-.06,.204,.031),DARK,rot=tilt)
    for j in range(3):
        q=p+u*(.071*(j-1))+normal*.079
        b.box(q,(width-.067,.023,.067),TRIM,rot=spin(X,-a-.471))

def roof(b):
    def section(x):
        return lambda u,v:roofpoint(pi*u,mix(x,19.112,v))
    def cap(u,v):
        a=pi*u
        return roofpoint(a,mix(18.381,brow(H*cos(a)),v))
    grid(b,ROOF,32,14,lambda u,v:roofpoint(pi*u,mix(-.11,18.381,v)),Y,lambda u,v:.826)
    grid(b,BONE,32,7,cap,Y)
    grid(b,BONE,32,4,lambda u,v:V((brow(H*cos(pi*u)),TALL+ROOF_H*sin(pi*u)*v,H*cos(pi*u))),X)
    for x in [-.09,1.375,3.994,5.299,7.194,9.521,11.337,12.899,15.034,17.274,18.38]:
        line(b,[roofpoint(t*pi/28,x,.004) for t in range(29)],.019,BONE if x>18.3 else DECK)
    for s in [-1,1]:
        a=V((-.14,TALL,H*s))
        k=V((bow_x(TALL)-RADIUS,TALL,H*s))
        length_curve=V((k.x,TALL,s*WING))
        path=[a,k]
        path.extend([length_curve+RADIUS*(X*sin(q*pi/18)+s*Z*cos(q*pi/18)) for q in range(1,10)])
        path.append(V((bow_x(TALL),TALL,.0)))
        for d,r,m in [(.0,.034,TRIM),(-.038,.019,DECK)]:
            line(b,[k+Y*d for k in path],r,m,7)
        for x in [2.841,8.489,14.206,16.523,18.701]:
            angle=.391 if s>0 else pi-.391
            theta=math.atan2(H*sin(angle),ROOF_H*cos(angle))
            p=roofpoint(angle,x,.009)
            fanlight(b,p,theta,1.245 if x<18 else .471)
        for x in [1.73,6.724,12.713]:
            b.box((x,3.166,s*.473),(.94,.236,.524),ROOF,.041,steps=1)
            b.box((x+.036,3.273,s*.473),(1.126,.074,.57),TRIM)
            b.box((x+.037,3.214,s*.746),(.881,.094,.069),DARK)
    for x in [3.7,8.13]:
        q=V((x,3.244,.0))
        b.tube(q-X*.77,q+X*.77,.179,TRIM,12,.184)
        for side in (-1,1):
            b.tube(q-X*side*.841,q-X*side*.787,.153,DECK,12)
            b.torus(q-X*side*.537,X,.187,.024,DECK,14,5)
    # Floodlight and clasps above the mullion.
    nose=V((bow_x(TALL)+.13,3.005,0))
    b.tube(nose-X*.947,nose-X*.034,.219,BONE,24,.328)
    b.tube(nose-X*.573,nose-X*.53,.288,DECK,20)
    marker(b,nose,X,.267)
    for j in [-1,1]:
        for x in [19.123,19.413]:
            b.box((x,2.978,j*.251),(.046,.203,.093),DECK)
    # Dark underside of the steel roof visible through the window remnants.
    grid(b,DARK,24,7,lambda u,v:roofpoint(pi*u,mix(.0,brow(H*cos(pi*u))-.095,v),-.083),-Y)
    for j in [2.3,6.11,10.6,14.3,17.74]:
        line(b,[roofpoint(t*pi/24,j,-.107) for t in range(25)],.042,DECK)

def collector(b):
    # Base of the old parallelogram. One half is bent aft and the collector
    # shoe has dropped onto the far side.
    def insulator(c,height=.321):
        b.tube(c-Y*.113,c+Y*height,.081,DECK,7)
        for i in range(4):
            q=c+Y*(.036+i*height*.225)
            b.tube(q,q+Y*.054,.147,TRIM,9,.096)
    def frame(a,c,width=.057,depth=.044):
        vec=c-a
        u,v=perps(vec.normalized(),Z)
        rot=Matrix([u,v,vec.normalized()]).transposed()
        b.box((a+c)*.5,(width,depth,vec.length),DECK,rot=rot)
    center=13.918
    for s in [-1,1]:
        for x in [9.28,11.903,12.646,15.088,16.917,18.214]:
            p=V((x,3.135,s*.514))
            insulator(p,.346 if x<17. else .237)
        b.box((center,3.471,s*.528),(2.861,.143,.117),DECK)
        line(b,[(9.28,3.514,s*.533),(10.781,3.343,s*.494),(11.96,3.52,s*.483),(12.787,3.521,s*.533)],.028,COPPER,smooth=4)
        line(b,[(15.214,3.49,s*.512),(15.629,3.27,s*.572),(16.89,3.514,s*.531),(18.2,3.39,s*.516)],.021,COPPER,smooth=6)
    teeter=[V((13.426,4.633,-.712)),V((13.611,4.927,.54))]
    pivots=[]
    for s in [-1,1]:
        x=center+.889*s
        shaft=V((x,3.581,.0))
        b.tube(shaft-Z*.701,shaft+Z*.711,.074,DECK,7)
        ends=[]
        for j in range(2):
            t=2*j-1
            q=shaft+Z*(t*.539)
            knuckle=q+V((.616*s-.336,.609+.233*s+.112*j,-.107+.062*j*s))
            high=teeter[j]
            frame(q,knuckle,.094,.089)
            frame(knuckle,high)
            frame(q+X*(-s*.243),knuckle-Y*.064,.032,.041)
            b.tube(knuckle-Z*.084,knuckle+Z*.079,.093,DECK,7)
            b.tube(q-Z*.056,q+Z*.054,.126,TRIM,7)
            ends.append(knuckle)
        frame(*ends,.041,.048)
        frame(ends[1],teeter[0],.033,.038)
        pivots+=ends
    for s in (-1,1):
        a,c=[p+X*(s*.169) for p in teeter]
        direction=(c-a).normalized()
        line(b,[a-direction*.262-Y*.203,a-direction*.177,a,c,c+direction*.243,c+direction*.389-Y*.169],.043,TRIM)
    for p in teeter:duct(b,p-X*.19,p+X*.19,.067)
    for j in range(3):
        point=pivots[1]+Z*(j*.041)
        line(b,[point,point-X*(.08*j)-Y*.417,point-Y*(.575+j*.136)+X*.137],.014,COPPER,smooth=4)


def fittings(b):
    # Underframe, pilot and draw gear.
    b.box((9.838,-.157,.0),(19.814,.293,3.257),DECK)
    b.box((9.748,.014,.0),(19.657,.043,3.164),DARK)
    b.box((19.762,-.244,.0),(.356,.247,3.107),TRIM)
    b.box((19.877,-.257,.0),(.317,.286,1.076),RUBBER)
    b.box((20.126,-.237,.0),(.588,.201,.226),DECK)
    b.box((20.419,-.224,-.069),(.229,.284,.287),TRIM)
    b.box((20.351,-.226,.128),(.127,.332,.129),TRIM)
    b.box((20.716,-.961,.0),(.106,.098,2.964),DECK)
    for s in (-1,1):
        for i in range(8):
            k=.118+.167*i
            a=V((19.916,-.356,k*s))
            c=V((20.711,-.914,k*s))
            d=c-a
            b.box((a+c)*.5,(d.length+.096,.077,.068),DECK,rot=spin(Z,math.atan2(d.y,d.x)))
        line(b,[(19.718,-.121,s*.804),(20.19,-.323,s*.886),(20.297,-.67,s*.884),
                (20.443,-.947,s*.669)],.033,RUBBER,smooth=4)
        b.box((17.56,-.493,s*.731),(2.901,.487,.41),DECK)
        for x in [16.73,18.72]:
            k=V((x,-.641,s*.896))
            b.tube(k-Z*.23,k+Z*.227,.46,DARK,18)
            b.tube(k-Z*.267,k+Z*.26,.132,DECK,8)
        # Driver workstation, chair and benches on either side of the aisle.
        b.box((19.148,.483,s*.687),(.776,.964,1.23),DARK)
        b.box((19.023,.961,s*.628),(.618,.174,1.369),DECK,rot=spin(Z,.236))
        b.tube((18.12,.0,s*.724),(18.12,.617,s*.724),.074,DECK,6)
        b.box((18.153,.519,s*.754),(.437,.122,.468),RUBBER)
        b.box((17.935,.872,s*.719),(.111,.676,.482),DARK,rot=spin(Z,.129))
        b.box((17.46,1.345,s*.953),(.071,2.679,1.094),DARK)
        for j in range(3,10):
            x=MAIN[j]
            b.box((x,.529,s*1.028),(.476,.133,.924),DECK)
            b.box((x-.237,1.029,s*1.091),(.129,.931,.883),DARK,rot=spin(Z,.094))
            b.tube((x+.313,1.384,s*.773),(x+.313,2.813,s*.773),.023,TRIM,7)
        line(b,[(5.497,2.314,s*.78),(15.806,2.314,s*.78)],.022,TRIM)
    # Behind the cab the connecting door is ajar.
    b.box((17.68,1.236,-.199),(.084,2.471,.884),ROOF,rot=spin(Y,.943))
    b.box((17.46,2.23,.0),(.11,.417,1.18),DECK)

def railcar():
    b=Part("FloodedCab")
    for s in (-1,1):
        sidewall(b,s)
        sliding(b,s)
    faceplate(b)
    roof(b)
    fittings(b)
    return b

def electrics():
    b=Part("Diamond")
    collector(b)
    return b

if __name__=="__main__":
    library('electric_car',[railcar,electrics],.394,28)
