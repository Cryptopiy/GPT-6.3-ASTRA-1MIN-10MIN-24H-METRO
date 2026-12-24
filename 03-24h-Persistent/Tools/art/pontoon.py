"""Ferry landing. Units in metres, origin at the edge of the stone quay.
The deck top is Y=0, X is along the shore, -Z points down the pontoon.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from coachworks import *
from harbor import beam
from breakwater import pile
W=4.972
L=11.312
CROSS='cedar'
STRAIGHT='stave'
POST='stile'
BARK='dampoak'
STEEL='berth'
IRON='fastener'
EDGE='pontoonedge'
CRUST='wharfrust'
RUST='jumper'
un=R.uniform
choice=R.choice
colors.update(dict(cedar='633a27',stave='664232',stile='4c3527',berth='3c4f44',fastener='714833',pontoonedge='ac876c',wharfrust='7d4022'))

def rivet(b,c,d=Y,r=.016,smooth=False):
    p=V(c)
    b.tube(p-d*.009,p+d*.006,r*1.396,CRUST,9,r*1.211)
    if smooth:
        b.tube(p+d*.004,p+d*r*.75,r,IRON,9,r*.763)
    else:
        phase=un(.0,pi)
        b.tube(p+d*.003,p+d*r*.794,r,IRON,6,phase=phase)
        b.tube(p+d*r*.74,p+d*r*.917,r*.627,EDGE,8)
def board(b,origin,u,w,l,thickness=.14):
    u=V(u).normalized()
    v=u.cross(Y)
    c=V(origin)
    seed=R.random()
    grain=CROSS if abs(u.x)>.8 else STRAIGHT
    # Offsets across the top face, rounded edge and inner layer.
    cross=[(-.5,-thickness+.014),(-.5,-.012),(-.488,-.004),(-.467,-.00061),
           (-.377,.0),(-.151,.0),(.016,.0),(.269,.0),(.468,-.001),
           (.491,-.0048),(.5,-.014),(.5,-thickness+.012),(.483,-thickness),(-.48,-thickness)]
    # Slight loading camber. Age is correlated along the grain.
    arch=un(-.009,.008)
    length_rot=un(-.0061,.0044)
    cup=un(-.0064,.004)
    phase=un(.0,tau)
    cant=un(-.0027,.0038)
    slide=un(-.0024,.0022)
    reach=[(un(-.023,.014),un(-.031,.02)) for _ in cross]
    if R.random()<.663:
        j=R.randint(3,8)
        reach[j]=(un(-.156,-.051),un(.017,.036))
    j=R.randint(0,8)
    knot=un(.117,.84)
    b.mat(grain)
    rows=[]
    for i,t in enumerate([.0,.049,.097,.192,.25,.367,.45,.512,.633,.74,.842,.933,.969,1.]):
        row=[]
        bow=arch*sin(pi*t)
        for k,(g,y) in enumerate(cross):
            x=(t-.5)*l
            terminal=reach[k][0] if t==1. else (-reach[k][1] if t==.0 else .0)
            x+=terminal
            if t not in [0.,1.]:x+=un(-.011,.011)
            cy=bow+length_rot*(t-.5)+cup*4*g*g+cant*g*2.+slide
            cy+=.0015*sin(phase+9.*t+g)
            if k==j:cy-=.0073*math.exp(-((t-knot)/.084)**2)
            ridge=1. if k in [1,2,8,9] else .0
            fray=un(.16,.88) if t==.0 or t==1. else .03
            ao=.463 if k in [0,11,12,13] else .99
            if k in [1,10]:ao=.733
            up=Y.copy()
            if k<=1:up=-v
            if k in [10,11]:up=v
            if k>11:up=-Y
            if k==2:up=(Y-v*.73).normalized()
            if k==9:up=(Y+v*.63).normalized()
            if k in range(3,9):up=axis(up+v*(g*cup*4/w)+u*(.038*cos(phase+t*4)))
            z=g*w+un(-.0019,.0019)
            p=c+x*u+Y*(y+cy)+v*z
            row.append(b.vert(p,up,ridge*.7+fray,ao,seed))
        rows.append(row)
    # Ring advances from -v upwards. The outer winding faces away from the core.
    b.connect(rows,True,False)
    for k in [0,-1]:
        d=u*(1 if k else -1)
        pts=[V((b.pts[idx][0],b.pts[idx][2],-b.pts[idx][1])) for idx in rows[k]]
        polygon(b,pts,d,'oakend',.811,un(.33,.86),seed)
    # Small slivers of wood split away from a few of the gaps.
    if R.random()>.43:
        side=choice([-1,1])
        center=c+u*un(-.42,.42)*l+v*side*(.483*w)
        tip=center+u*un(.041,.193)+Y*un(.003,.018)
        tail=center-u*un(.051,.187)
        polygon(b,[tail-Y*.003,center-v*.012,tip,center+v*.003],Y,'oakend',.89,.8,seed)
def slab():
    b=Part('Treads')
    # The middle stretch was relaid lengthwise after ice damage.
    for a,c,n in [(.019,1.998,8),(6.753,L,17)]:
        pitch=(c-a)/n
        for j in range(n):
            pos=(j+.5)*pitch+a
            gap=un(.008,.017)
            start=un(-.021,.021)
            if j in [3,6] and a>5.:
                cut=choice([-1.,1.])*.689
                left=cut+W*.5-.011
                right=W*.5-cut-.014
                board(b,(-W*.5+left*.5,.0,-pos),X,pitch-gap,left)
                board(b,(W*.5-right*.5,.0,-pos),X,pitch-gap,right)
            else:board(b,(start,.0,-pos),X,pitch-gap,W+un(-.018,.027))
    n=21
    pitch=W/n
    for i in range(n):
        pos=(i+.5)*pitch-W*.5
        a,c=2.01,6.746
        if R.random()<.56:
            for lo,hi in [(a,4.413),(4.426,c)]:
                board(b,(pos,.0,-(lo+hi)*.5),-Z,pitch-un(.008,.015),hi-lo)
        else:
            board(b,(pos,.0,-(a+c)*.5),-Z,pitch-un(.008,.014),c-a)
    return b
def ironband(b,z,full=True):
    w=4.961 if full else 4.77
    c=-Y*.003+Z*z
    b.box(c,(w,.028,.131),CRUST,.006,steps=1)
    for i in range(19):
        x=(i-9)*W/21.
        q=c+X*x+Y*.013+Z*un(-.007,.007)
        if i%2==0:rivet(b,q,Y,.019,True)
        else:b.tube(q-Y*.002,q+Y*.011,.016,IRON,8,.014)
def eye(b,c,d=Y,u=Z):
    c=V(c)
    b.box(c,(.134,.024,.234),IRON,.007,steps=1)
    arch=[c+u*.077,c+u*.077+Y*.087,c+u*.043+Y*.121,c-u*.041+Y*.121,c-u*.077+Y*.087,c-u*.077]
    line(b,rounded_line(arch,.029,3),.019,CRUST,n=7,caps=False)
    for s in [-1,1]:rivet(b,c+s*X*.041+Y*.011,Y,.011)
def clamp_angle(b,c,s):
    b.box(c,(.313,.022,.111),STEEL,.006,steps=1)
    b.box(c+X*.136*s+Y*.091,(.034,.201,.111),STEEL,.007,steps=1)
    for j in [-1,1]:
        v=c+Z*(j*.041)
        polygon(b,[v-.051*s*X,v+.133*s*X,v+.133*s*X+Y*.168],Z*j,STEEL)
    rivet(b,c-X*.103*s+Y*.011,Y,.024)
    rivet(b,c+X*.119*s+Y*.141,-s*X,.022)
def trim():
    b=Part('Bindings')
    for z in [-.087,-2.015,-4.421,-6.759,-11.232]:
        ironband(b,z)
    for s in [-1,1]:
        for j in range(3):
            c=V((s*2.381,.092,-L*(j+.5)/3))
            b.box(c,(.194,.219,L/3-.016),STRAIGHT,.014,steps=2)
            if j<2:
                p=c-Z*L/6
                b.box(p+Y*.113,(.214,.016,.371),STEEL)
                for k in [-1,1]:
                    b.box(p+X*.098*k,(.026,.218,.372),STEEL)
                    for t in [-1,1]:
                        rivet(b,p+X*.111*k+Z*.122*t,X*k,.024)
            for k in [-1,1]:
                p=c+Z*(1.134*k)
                clamp_angle(b,V((s*2.145,.009,p.z)),s)
                eye(b,V((s*2.381,.216,p.z+.198*s)))
        for j in range(6):
            pos=(j+.5)*L/6
            b.tube((s*2.381,.187,-pos),(s*2.381,.22,-pos),.028,IRON,7)
    for z in [.53,1.314,7.119,8.231,9.359,10.48]:
        for x in [-2.127,-.719,.721,2.127]:
            head=V((x,.001,-z))
            b.tube(head-.011*Y,head+.006*Y,.015,IRON,7,.011)
    return b


def trestles():
    b=Part('Trestles')
    for s in [-1,1]:
        for x in [.711,2.211]:
            b.box((s*x,-.278,-5.684),(.284,.311,11.314),STRAIGHT,.017,steps=1)
    for i,z in enumerate([-.361,-2.337,-4.422,-6.733,-8.746,-10.984]):
        b.box((0,-.489,z),(4.993,.247,.233),CROSS,.014,steps=2)
        for s in [-1,1]:
            x=2.327*s
            if s<0 and i<5:
                tip=[1.068,1.012,.994,1.163,.873][i]
                tilt=V((un(-.029,.023),.0,un(-.036,.033)))
            else:
                tip=un(.111,.198)
                tilt=V((.0,.0,.0))
            c=V((x,0,z))
            pile(b,c,.157,tip,tilt,False,True)
            if s<0 and i<5:
                v=c+Y*.336
                b.tube(v-Y*.056,v+Y*.06,.169,STEEL,18)
                for k in range(3):
                    a=tau*k/3+.046
                    d=X*cos(a)+Z*sin(a)
                    rivet(b,v+d*.163,d,.018)
            if i<5:
                rivet(b,c+Y*.117+X*.165*s,X*s,.023)
                beam(b,c+X*.1*s-Y*.316,c-X*.107*s-Z*1.94-Y*1.099,.114,.166,CROSS)
    # Large rubber fenders tied to the outside of the frame.
    for i,z in enumerate([-1.292,-3.527,-7.139,-10.126]):
        s=1 if i!=1 else -1
        p=V((2.536*s,-.147,z))
        normal=axis(V((s,un(-.21,.34),un(-.14,.074))))
        bands(b,'tyre',normal,p,[(-.09,.266),(-.113,.308),(-.106,.379),(-.067,.423),
              (.064,.423),(.102,.381),(.099,.321),(.089,.262),(.058,.239),(-.061,.239),(-.09,.266)],28)
        for v in [-1,1]:
            b.torus(p+normal*(.094*v),normal,.274,.009,'tyre',28,5)
            b.torus(p+normal*(.046*v),normal,.419,.01,'tyre',28,5)
            a=c=V((s*2.351,.176,z+v*.317))
            end=p+normal*.114+Y*.132+Z*(v*.219)
            line(b,[a,a+Y*.081+X*.136*s,end+Y*.173,end-Y*.044,p+Y*.136],.016,'tarrope',smooth=3)
    return b

def scar(b,center,d,u,thickness,height,material):
    """Split end of timber with warped splinters."""
    n=axis(d.cross(u))
    for _ in range(16):
        h=un(-.42,.42)
        k=un(-.426,.426)
        c=center+height*h*u+thickness*k*n
        tip=c+d*un(.053,.468)+Y*un(-.063,.017)+n*un(-.034,.037)
        b.tube(c-d*.073,tip,un(.014,.028),material,5,.002)
def handrail():
    b=Part('Rail')
    x=-2.347
    # The last knee rail is missing. Top rail breaks just short of its post.
    for j,(a,c) in enumerate([(-.27,-4.401),(-4.413,-6.727),(-6.744,-8.659)]):
        h=.936-.017*j
        p=V((x+.167,h,a))
        q=V((x+.167,h+.011,c))
        if j==2:q+=Y*-.173+Z*.263
        beam(b,p,q,.169,.071,STRAIGHT,X)
        if j==2:
            scar(b,q,axis(q-p),Y,.063,.151,'oakend')
        line(b,[p+Y*.084,q+Y*.084],.014,STRAIGHT,7)
        if j>0:continue
        low=V((x+.151,.49,a))
        high=V((x+.151,.479,c+.596))
        beam(b,low,high,.104,.074,STRAIGHT,X)
        scar(b,high,axis(high-low),Y,.063,.091,'oakend')
    for k,z in enumerate([-.361,-2.337,-4.422,-6.733]):
        p=V((x+.203,.921-.012*k,z))
        for s in [-1,1]:
            rivet(b,p+Z*s*.058,X,.023)
        b.box(p-X*.11,(.039,.287,.213),STEEL,.006,steps=1)
        if k<3:
            rivet(b,p-Y*.417,X,.021)
        if k in [0,2]:
            beam(b,(x+.061,.262,z-.073),(x+.061,.891,z-.761),.129,.085,STRAIGHT,X)
            rivet(b,(x+.119,.353,z-.174),X,.022)
    beam(b,(x+.022,.36,-8.724),(x+.022,.78,-8.091),.119,.087,STRAIGHT,X)
    return b
def bollard():
    b=Part('Bitt')
    b.box((.0,.016,.0),(.468,.055,.464),STEEL,.016,steps=2)
    bands(b,CRUST,Y,O,[(.033,.206),(.061,.208),(.067,.183),(.074,.163),(.103,.134),
           (.139,.123),(.228,.117),(.283,.121),(.311,.137),(.341,.146)],28)
    bands(b,IRON,Y,O,[(.318,.134),(.327,.167),(.358,.18),(.386,.182),(.406,.169),(.422,.113),(.425,.001)],28)
    b.torus(Y*.066,Y,.182,.011,EDGE,20,6)
    for s in [-1,1]:
        for k in [-1,1]:
            rivet(b,(.184*s,.041,.184*k),Y,.025)
    return b
if __name__=="__main__":
    library('pontoon',[slab,trim,trestles,handrail,bollard],.267,27)
