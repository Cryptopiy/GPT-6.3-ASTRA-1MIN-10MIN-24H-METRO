"""The Zaton red signal box. +Z points towards the operator. Units in metres.
The lever, pilot lamp, safety cap and stationary parts are exported separately.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from river_port import *
RED='scarlet'
CASE='saffron'
BOLT='oldbolt'
HANDLE='phenol'
BORE='sooty'
WIRE='marine'
PILOT='amberprism'
BRONZE='dullbrass'
PLATE='bakedivory'
colors.update(dict(scarlet='bc3116',saffron='eba139',oldbolt='814728',phenol='231d1d',sooty='241f1d',
                   marine='41332a',amberprism='e57b0b',dullbrass='b07435',bakedivory='ebd3a9'))
D=axis((-.052,1.,-.139))
T=Y.rotation_difference(D).to_matrix()
BASE=Y*.303
def radial(t):
    return cos(t)*X-sin(t)*Z

def locknut(b,p,d,r=.016,k=BOLT):
    u,v=perps(d)
    b.tube(p-d*r*.12,p+d*r*.211,r*1.436,'edgeiron',18,r*1.301,bevel=r*.081)
    phase=un(.0,pi)
    pts=[(r*.161,r*.96,.14),(r*.237,r*1.02,.531),(r*.779,r*1.01,.32),(r*.84,r*.91,.963),(r*.852,r*.614,.2)]
    bands(b,k,d,p,pts,6,phase)
    b.tube(p+d*r*.298,p+d*r*1.01,r*.646,k,11,bevel=r*.128)
    b.torus(p+d*r*.911,d,r*.614,r*.053,'black',13,5)
    
def shoe():
    b=Part("SignalFoot")
    bands(b,BOLT,Y,O,[(-.031,.471,.1),(.021,.476,.32),(.03,.474,.53),(.034,.469,.992),
                    (.036,.449,.15),(.036,.349,.0),(.037,.309,.0,.751),(.05,.288,.451),
                    (.102,.278,.1)],64)
    b.tube(-Y*.029,Y*.008,.47,BORE,48)
    b.torus(Y*.038,Y,.297,.0063,BOLT,57,7)
    bands(b,RED,Y,O,[(.039,.306,.02,.72),(.046,.288,.516),(.062,.277,.28),(.111,.273),
                       (.255,.272),(.342,.271,.126),(.357,.267,.691),(.361,.261,.38),(.362,.02,.02)],64)
    for i in range(12):
        v=radial(tau*(i+.826)/12)
        locknut(b,v*.413+Y*.036,Y,un(.024,.029))
    for j in range(6):
        u=radial((j+.33)*tau/6)
        v=u.cross(Y)
        profile=[(.254,.039),(.433,.036),(.428,.058),(.398,.069),(.309,.26),(.301,.314),(.283,.334),(.256,.333)]
        rim=[]
        b.mat(RED)
        for t,dep,w in [(.012,-.024,.02),(.004,-.023,.63),(.0,-.018,.8),(.0,.018,.21),(.004,.023,.8),(.012,.024,.01)]:
            row=[]
            for x,y in profile:
                p=v*dep+u*mix(x,.31,t/.084)+Y*mix(y,.139,t/.166)
                row.append(b.vert(p,None,w))
            rim.append(row)
        b.connect(rim)
        b.face(*rim[0][::-1]);b.face(*rim[-1])
        for s in [-1,1]:
            path=rounded_line([u*.273+v*s*.023+Y*.311,u*.273+v*.023*s+Y*.043,
                         u*.419+v*.023*s+Y*.038],.03,4)
            b.path(path,.009,BOLT,7)
    return b

def shaft():
    b=Part("SignalShaft")
    bands(b,RED,D,BASE,[(-.02,.256,.07),(.043,.266,.24),(.078,.262,.312),(.297,.248),
            (.573,.229),(.875,.212),(.927,.208,.148),(1.009,.187),(1.015,.187)],68)
    # Both lips turn inwards into the shadowy mouth. Keep a distinct bore
    # surface so none of the bright red outside spills into the opening.
    bands(b,RED,D,BASE,[(.923,.205),(.93,.224,.71),(.943,.227,.28),
          (.964,.227,.19),(.968,.222,.63),(1.013,.217,.01),
          (1.017,.224,.55),(1.027,.223,.48),(1.03,.22,.85),(1.032,.204,.31),
          (1.079,.204,.06),(1.087,.201,.784),(1.09,.194,.973),(1.09,.174,.521)],64)
    bands(b,BORE,D,BASE,[(1.091,.175,.912),(1.084,.166,.134),(1.063,.165,.0,.84),
             (.947,.164,.0,.437),(.856,.163,.0,.237),(.686,.158,.0,.18)],64)
    b.tube(BASE+D*.67,BASE+D*.726,.166,BORE,48,ao=.21)
    for h in [.946,.979,1.027]:
        b.torus(BASE+D*h,D,.222 if h!=.979 else .218,.0046,RED if h!=.979 else BOLT,64,7)
    for i in range(10):
        u=T@radial((i+.5)*tau/10)
        locknut(b,BASE+D*.991+u*.217,u,.015)
    # Belt straps holding the offset cabinet to the casing.
    for h in [.503,.861]:
        r=.264-.061*h
        bands(b,BOLT,D,BASE,[(h-.021,r-.009),(h-.019,r+.006,.391),
              (h+.019,r+.005,.574),(h+.021,r-.01)],63)
        for i in range(5):
            n=T@radial((i+.328)*tau/5)
            b.tube(BASE+n*r+D*h,BASE+n*(r+.012)+D*h,.011,BOLT,9,bevel=.003)
    return b

def guard():
    # A sweeping bent hand rail and narrow protective half-ring at the rear.
    b=Part("SignalGuard")
    for s in [-1,1]:
        a=V((.411*s,.036,-.018))
        p=a+Y*.579
        n=axis((s,0,.24))
        arc=[a,p]+[p+Y*.16*sin(i*pi/20)+n*.16*(cos(i*pi/20)-1.) for i in range(1,11)]
        b.path(arc+[arc[-1]-n*.118],.024,RED,15)
        b.tube(a-Y*.004,a+Y*.103,.03,RED,16,.028,bevel=.009)
        b.tube(a-Y*.005,a+Y*.046,.041,BOLT,14,.034,bevel=.007)
        b.tube(a+Y*.28,a+Y*.28-n*.211,.0194,RED,12)
        b.tube(a+Y*.28-n*.116,arc[-3],.019,RED,12)
    path=[(.411,.488,-.018),(.382,.491,-.241),(.171,.49,-.384),
          (-.232,.482,-.382),(-.39,.484,-.234),(-.411,.488,-.018)]
    b.path(rounded_line(path,.192,6),.017,RED,13)
    for x in [-.135,.135]:
        b.tube((x,.485,-.39),(x,.484,-.202),.015,BOLT,9)
    return b

def hatch():
    b=Part("SignalCap")
    # Pivot through the pin. The cap starts in local coordinates shut.
    p=-X*.231+Y*.006
    bands(b,RED,Y,p,[(-.011,.185,.127),(-.012,.202,.77),(-.009,.209,.472),
        (.013,.208,.2),(.021,.196,.83),(.023,.16,.173),(.026,.15),
        (.038,.121,.81),(.041,.032,.321)],58)
    b.tube(p+Y*.023,p+Y*.041,.033,RED,22)
    bands(b,BOLT,Y,p,[(-.001,.014),(-.001,.153,.1),(-.004,.182,.238),
          (-.013,.187,.812),(-.009,.194,.621)],60)
    b.torus(p-Y*.003,Y,.161,.006,BORE,53,8)
    b.tube(p-Y*.001,p+Y*.008,.028,BOLT,23)
    for s in [-1,1]:
        b.box(p+X*.209+Z*s*.051,(.083,.022,.031),RED,.006)
        b.tube(Z*s*.037,Z*s*.066,.0268,BOLT,18,bevel=.004)
    b.box(p-X*.208,(.069,.018,.064),RED,.006)
    locknut(b,p-X*.207+Y*.011,Y,.011)
    return b

def pin():
    b=Part("SignalHinge")
    p=BASE+D*1.092+T@X*.231
    for s in [-1,1]:
        n=T@Z*s
        locknut(b,p+n*.076,n,.021,BRONZE)
        q=p+T@Z*.043*s-D*.103-T@X*.023
        b.box(q,(.064,.074,.022),BOLT,.003,T)
        locknut(b,q+n*.011,n,.014)
    end=p-D*.117
    b.box(end+D*.062,(.049,.139,.064),BOLT,.008,T)
    b.tube(p-T@Z*.038,p+T@Z*.038,.03,BOLT,18,bevel=.005)
    b.tube(p-T@Z*.079,p+T@Z*.079,.015,'edgeiron',16,bevel=.003)
    return b


CENTRE=Y*1.013
DRUM=Y*1.163+Z*.306
EYE=Y*.936+Z*.338
def cabinet():
    b=Part("SignalCase")
    for h in [.811,1.146]:
        q=Y*h+Z*.082
        rolled(b,q,X,Y,.349,.052,.018,.112,BOLT)
        for s in [-1,1]:
            q2=q+X*.165*s
            b.box(q2,(.022,.052,.124),BOLT,.003)
            locknut(b,q2+X*s*.011,X*s,.015)
    rolled(b,CENTRE+Z*.179,X,Y,.336,.496,.036,.158,CASE)
    rolled(b,CENTRE+Z*.262,X,Y,.323,.479,.03,.021,HANDLE)
    rolled(b,CENTRE+Z*.285,X,Y,.342,.504,.031,.04,CASE)
    outline(b,CENTRE+Z*.303,X,Y,.324,.485,.026,.004,BOLT)
    for s in [-1,1]:
        for t in [-1,1]:
            q=CENTRE+X*.142*s+Y*.222*t+Z*.305
            locknut(b,q,Z,.013)
    # The padlock lug folds back over a captive pin.
    b.box((0,1.267,.22),(.053,.018,.119),BOLT,.003)
    b.tube((-.044,1.277,.202),(.044,1.277,.202),.015,BRONZE,12,bevel=.004)
    b.tube((-.035,1.277,.202),(.035,1.277,.202),.021,BOLT,15,bevel=.003)
    b.box((0,1.289,.179),(.052,.02,.068),BRONZE,.005,spin(X,.25))
    rolled(b,(.0,1.042,.31),X,Y,.287,.098,.009,.012,PLATE)
    for s in [-1,1]:
        for t in [-1,1]:
            b.screw((s*.128,1.042+t*.035,.317),Z,.0075,BOLT)
        q=EYE+X*s*.104
        rolled(b,q-Z*.023,X,Y,.043,.091,.012,.038,BOLT)
        b.tube(q-X*.031,q+X*.031,.021,RED,17,bevel=.004)
        b.tube(q-X*.036,q+X*.036,.013,BOLT,9,bevel=.002)
    for s in [-1,1]:
        p=V((s*.086,.761,.206))
        b.tube(p+Y*.004,p-Y*.029,.028,BOLT,10,bevel=.003)
        b.tube(p-Y*.027,p-Y*.046,.02,BRONZE,12,bevel=.003)
        b.torus(p-Y*.054,Z,.014,.004,BRONZE,16,6)
    return b

def cord():
    b=Part("SignalLine")
    # Oilproof cloth jacket and a pair of steel cleats.
    q=V((-.186,1.038,.171))
    b.tube(q+X*.017,q-X*.014,.032,BOLT,11,bevel=.004)
    b.tube(q-X*.013,q-X*.038,.018,BOLT,10)
    path=rounded_line([q-X*.024,q-X*.053,(-.222,.859,.179),(-.203,.701,.21),
         (-.221,.564,.174),(-.194,.392,.198),(-.152,.339,.21),(-.152,.305,.132)],.088,6)
    b.path(path,.016,WIRE,14)
    for p in (path[12],path[24]):
        n=axis((p.x,.0,p.z))
        v=n.cross(Y)
        b.box(p-n*.029,(.091,.027,.049),BOLT,.004,spin(Y,math.atan2(n.x,n.z)))
        pts=[p+v*.046-n*.022,p+v*.021-n*.011,p+v*.018+n*.02,p-v*.018+n*.02,p-v*.022-n*.018,p-v*.042-n*.022]
        b.sweep([(x,.016,.003) for x in rounded_line(pts,.012,5)],'tin',10,Y)
        b.screw(p+v*.033-n*.006,n,.008,BRONZE)
    # The lanyard hangs below the cabinet in a catenary.
    path=[(.086*t,.474+.236*(math.cosh(t*2.7)-1.)/(math.cosh(2.7)-1.),.206+.039*(1.-abs(t)**3))
            for t in [i/40.-1. for i in range(81)]]
    pts,total=uniform_path(path,.025)
    for j,p in enumerate(pts):
        d=axis(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)])
        r=axis(d.cross(Z))
        v=axis(r.cross(d))
        a=pi*.5*(j%2)+.314*sin(.51*j)+.137
        u=r*cos(a)+v*sin(a)
        line=rounded_path(p,u,d,.017,.041,.008,4)
        b.sweep([(y,.0037) for y in line],BOLT if j%5==1 else BRONZE,7,u.cross(d),False,closed=True)
    return b

def lever():
    b=Part("LaunchLever")
    for s in [-1,1]:
        q=X*s*.118
        b.box(q+Z*.079,(.021,.038,.158),RED,.006)
        for h in [.0,.166]:
            p=q+Z*h
            b.tube(p-X*.011,p+X*.011,.033,RED,28,bevel=.003)
            locknut(b,p+X*.011*s,X*s,.017,BRONZE)
        p=q+Z*.166
        b.tube(p-X*.019,p+X*.019,.017,BOLT,16,bevel=.004)
    p=Z*.166
    b.tube(p-X*.118,p+X*.118,.022,BOLT,24,bevel=.004)
    prof=[(-.106,.02,.06),(-.105,.031,.62),(-.097,.033,.41),(-.087,.031,.11),
          (-.059,.029,.02),(.002,.032,.14),(.058,.029,.04),(.09,.031,.03),(.099,.033,.73),
          (.105,.031,.34),(.106,.021,.17)]
    bands(b,HANDLE,X,p,prof,34)
    for s in [-1,1]:
        b.torus(p+X*.098*s,X,.032,.002,HANDLE,32,7)
        b.torus(p+X*.105*s,X,.026,.002,BRONZE,28,7)
        for j in range(3):
            b.torus(p+X*(.07+j*.005)*s,X,.0296,.001,HANDLE,32,6)
    return b

def cage():
    b=Part("SignalCage")
    rolled(b,DRUM+Z*.004,X,Y,.137,.126,.017,.012,BOLT)
    for s in [-1,1]:
        for t in [-1,1]:
            b.screw(DRUM+X*.054*s+Y*.049*t+Z*.012,Z,.008,BRONZE)
    b.tube(DRUM+Z*.009,DRUM+Z*.021,.062,BOLT,36,bevel=.004)
    b.torus(DRUM+Z*.021,Z,.053,.006,BRONZE,40,9)
    b.torus(DRUM+Z*.026,Z,.048,.004,BOLT,40,7)
    for j in range(3):
        d=spin(Z,pi/3*(j+.5))@X
        path=[DRUM+d*.055*cos(t)+Z*(.024+.067*sin(t)) for t in [i*pi/24. for i in range(25)]]
        b.path(path,.0029,BRONZE,8)
    for h in [.041,.071]:
        b.torus(DRUM+Z*h,Z,.055*sqrt(1.-((h-.024)/.067)**2),.003,BRONZE,40,7)
    return b

def lens():
    b=Part("SignalPrism")
    b.mat(PILOT)
    rows=[]
    for i in range(15):
        a=i*pi/28*.999
        ring=[]
        for j in range(120):
            t=tau*j/120
            v=spin(Z,t)@X
            r=.047+.0017*cos(30*t)
            q=DRUM+Z*(.019+.061*sin(a))+v*r*cos(a)
            ring.append(b.vert(q,None,.092+.068*sin(30*t)))
        rows.append(ring)
    b.connect(rows)
    return b

if __name__=="__main__":
    print('Hinge',BASE+D*1.092+T@X*.231, 'mouth',BASE+D*1.09,'orientation',T.to_euler("YXZ"))
    library('dispenser',[shoe,shaft,guard,hatch,pin,cabinet,cord,lever,cage,lens],.165,38)
