"""Stone revetment, cast iron screens and hardware of Landing Three.
-Z faces the river. Top of the pavement is the boarding datum, y=0.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from hawser import *
from harbor import beam
STONE='quayrock'
CORE='aggregate'
WASH='kerbstone'
PAVER='flags'
TRIM='wharfedge'
FE='jettyiron'
ENAMEL='jettygreen'
BASE='bluestone'
colors.update(dict(quayrock='736961',aggregate='c6b3a5',kerbstone='9d8772',flags='816a5b',
                   wharfedge='a6774e',jettyiron='4d4a47',jettygreen='3e615b',bluestone='435760'))

def slabbed(b,p,w,h,l,stone,breakage=1.,crease=.015):
    # A stone with chipped arrises and spalls in plan. Keep the centre of
    # gravity well inside the outline even on the damaged end.
    p=V(p)
    rad=min(w,l)*.114
    ring=[]
    snag=R.randint(0,3)
    broad=R.random()<.297
    seed=un(.0,1.)
    for j in range(4):
        phase=pi*.5*j
        u=V((cos(phase),.0,-sin(phase)))
        v=Y.cross(u)
        a=[w,l][j%2]*.5
        c=[l,w][j%2]*.5
        start=-c+rad*un(.196,.574)
        end=c-rad*un(.277,.737)
        crack=un(.19,.81)
        width=un(.031,.091)
        apron=un(.0,.194)*rad
        peak=rad*un(.616,1.533)*(1. if broad else .52)
        for t in (0.,crack-width,crack-.51*width,crack,crack+.69*width,crack+width,1.):
            shift=un(-.0061,.0053)
            f=clamp(1.-abs(t-crack)/width,0.,1.)
            damage=f**.376*(peak if j==snag else apron)*breakage
            q=u*(a+shift-damage)+v*mix(start,end,t)
            ring.append((q,u.copy(),un(.681,1.21),damage))
    rows=[]
    for level in range(5):
        row=[]
        for q,n,scale,damage in ring:
            depth=crease*scale
            r=axis(q)
            if level==0:
                pos=q-r*depth-Y*h
                normal=n
                ao=.519
                wear=.131
            elif level==1:
                pos=q*un(.984,1.002)-Y*(h-.039)
                normal=n
                ao=.682
                wear=.12
            elif level==2:
                pos=q-Y*(depth*1.6+damage*.53)
                normal=axis(n+Y*.093)
                ao=.876
                wear=.223
            elif level==3:
                pos=q-r*depth*.303-Y*(depth*.542+damage*.31)
                normal=axis(n+Y*.757)
                ao=.966
                wear=.934
            else:
                pos=q-r*(depth+damage*.387)-Y*un(.0,.0036)
                normal=Y
                ao=1.
                wear=.473
            row.append(b.vert(p+pos,normal,wear,ao,seed))
        if level:
            b.mat(stone)
            b.connect([rows[-1],row])
        rows.append(row)
    b.face(*rows[0][::-1])
    top=b.vert(p+Y*un(-.0038,.0038),Y,.063,.999,seed)
    for i,k in enumerate(rows[-1]):
        b.face(top,k,rows[-1][(i+1)%len(ring)])

def capstone(i):
    b=Part("Parapet"+str(i))
    slabbed(b,O,1.328,.238,.812,WASH,1.241,.023)
    return b
def ashlar(i):
    b=Part("Abutment"+str(i))
    slabbed(b,O,1.157,.458,.731,STONE,1.374,.017)
    return b
def paver(i):
    b=Part("Paving"+str(i))
    slabbed(b,O,.865,.123,.548,PAVER,.833,.009)
    return b


SPAN=1.936
def rack(b,c,s,wear):
    k=ENAMEL if wear<.69 else FE
    f=Y*.44
    for side in [-1,1]:
        centre=c+side*s*.44
        lo=centre-Y*.164
        high=centre+Y*.151
        v=Y*side
        line(b,[lo,high],.016,k,6)
        for a,p,r in [(1.,high,.155),(-1.,lo,.163)]:
            if wear>.936 and side>0:
                line(b,[p,p+v*a*.112+s*.36],.016,k,6)
                continue
            arc=bezier(p,p+Y*a*r,p+Y*a*r-side*s*.443,7)
            line(b,arc,.0173,k,6)
        bands(b,FE,Y,centre,[(-.06,.018),(-.045,.027),(-.031,.02),(.028,.021),(.039,.028),(.052,.017)],7)
    for t in [-.301,.287]:
        b.tube(c+Y*t-Z*.027,c+Y*t+Z*.019,.035,FE,9,.024)
        b.tube(c+Y*t-Z*.037,c+Y*t-Z*.024,.017,TRIM,7)

def scrollrail(index):
    b=Part("Scroll"+str(index))
    width=SPAN
    k=ENAMEL
    crown=Y*.951
    lean=R.uniform(-.041,.051) if index>=2 else .0
    for v in [-1,1]:
        a=V((v*(width/2-.066),.1,.0))
        b.tube(a,a+Y*.826,.023,k,7)
    for at,h,w in [(.126,.047,.049),(.857,.036,.049),(.956,.072,.089)]:
        b.box(Y*at,(width,h,w),k,.007,steps=1)
    b.box(crown+Y*.041,(width,.012,.07),FE,.004,steps=1)
    n=6
    step=(width-.134)/n
    for j in range(n):
        pos=(j-(n-1)*.5)*step
        center=V((pos,.492,lean*cos(j*.68)))
        broken=R.random() if index>0 else un(.01,.54)
        if index==2 and j in [1,2]:broken=.99
        if index==3 and j==4:continue
        rack(b,center,X*step,broken)
        b.tube(center+Y*.358,center+Y*.437,.019,FE,6)
        for side in [-1,1]:
            x=center+X*step*side*.418
            b.tube(x+Y*.345,x+Y*.443,.011,FE,6)
            b.box(x+Y*.419,(.029,.023,.024),TRIM,.003,steps=1)
    return b
def post():
    b=Part("ScreenPost")
    b.box(Y*.041,(.211,.092,.203),FE,.012)
    b.box(Y*.105,(.131,.082,.134),ENAMEL,.009)
    b.box(Y*.562,(.089,.881,.089),ENAMEL,.009,steps=1)
    for t in [.148,.852,.968]:
        b.box(Y*t,(.121,.056,.127),FE,.007)
        for side in [-1,1]:
            stud(b,Y*t+Z*.063*side,Z*side,.012,TRIM)
    bands(b,ENAMEL,Y,O,[(.999,.088),(1.032,.078),(1.05,.043),(1.085,.045),(1.091,.066),(1.103,.046)],10)
    b.orb(Y*1.127,(.05,.059,.05),TRIM,11,7)
    for s in [-1,1]:
        for v in [-1,1]:
            stud(b,V((s*.083,.089,v*.073)),Y,.011)
    return b

def wreath():
    b=Part("Loop")
    p=O
    b.box(p-Z*.016,(.194,.229,.047),FE,.014)
    for s in [-1,1]:
        for i in [-1,1]:
            stud(b,p+Y*.069*s+X*.063*i-Z*.038,-Z,.018)
    b.torus(p-Z*.076,X,.071,.024,FE,18,7)
    b.torus(p-Z*.137-Y*.144,axis(Z+X*.043+Y*.031),.14,.026,CRUST,24,7)
    return b


def lampstand():
    b=Part("QuayLight")
    for center,scale,k,bevel in [
        ((.0,.084,.0),(.713,.199,.721),BASE,.031),
        ((.0,.161,.0),(.671,.093,.674),STONE,.024),
        ((.0,.623,.0),(.61,.91,.61),STONE,.034),
        ((.0,1.04,.0),(.647,.088,.662),WASH,.013),
        ((.0,1.141,.0),(.736,.161,.729),WASH,.027)]:
        b.box(center,scale,k,bevel)
    for t in range(4):
        d=spin(Y,t*pi*.5)@X
        v=Y.cross(d)
        p=.303*d+Y*.598
        pressed(b,p,v,-Y,.374,.624,.012,[(.033,.0),(.022,.021,.841),(.0,.013),(-.012,-.001)],WASH,3)
    bands(b,FE,Y,O,[(1.184,.259),(1.239,.247),(1.261,.203),(1.298,.197),
         (1.318,.227),(1.349,.221),(1.402,.154),(1.45,.126),(1.523,.136),
         (1.644,.164),(1.711,.123),(1.755,.144),(1.819,.131),(1.843,.089)],12)
    bands(b,ENAMEL,Y,O,[(1.767,.089),(1.838,.111),(1.87,.092),(1.95,.067),(3.897,.058)],14)
    for i in range(8):
        d=spin(Y,i*.785397)@X
        stud(b,Y*1.249+d*.213,Y,.025)
        strut=[d*r+Y*y for r,y in [(.159,1.33),(.157,1.405),(.111,1.593),(.114,1.72),(.097,1.784)]]
        line(b,rounded_line(strut,.044,3),.023,TRIM,7)
    for y,r in [(1.862,.117),(2.037,.084),(2.077,.081),(3.795,.071),(3.811,.073)]:
        b.torus(Y*y,Y,r,.016,TRIM,16,6)
    bend=[Y*3.667]
    center=V((.534,3.892,.0))
    bend+=[center+V((-.534*cos(pi*i/28),.553*sin(pi*i/28),.0)) for i in range(29)]
    bend+=[V((1.068,3.798,0))]
    line(b,bend,.055,ENAMEL,12,up=Z)
    for a in [0.,1.395,1.45,3.13]:
        d=axis(V((sin(a),cos(a),.0)))
        v=center+V((-.534*cos(a),.553*sin(a),0.))
        b.torus(v,d,.059,.011,TRIM,18,6)
    p=V((1.068,3.29,.0))
    bands(b,ENAMEL,Y,p,[(.181,.312),(.194,.326),(.213,.327),(.237,.294),(.273,.196),
          (.341,.136),(.398,.121),(.419,.082),(.481,.068),(.525,.08),(.544,.063)],24)
    bands(b,FE,Y,p,[(.176,.189),(.172,.314),(.194,.337),(.214,.334)],24)
    for r,y in [(.126,.358),(.095,.417),(.267,.232),(.327,.208)]:
        b.torus(p+Y*y,Y,r,.012,TRIM,24,6)
    for j in range(6):
        d=spin(Y,(j+.5)*pi/3)@X
        arm=[d*r+Y*h+p for r,h in [(.19,.198),(.202,.112),(.143,-.183),(.092,-.234),(.013,-.273)]]
        line(b,arm,.012,FE,6)
        rivet(b,p+Y*.196+d*.319,d,.011)
    b.torus(p-Y*.19,Y,.14,.0123,FE,18,6)
    b.orb(p-Y*.275,(.028,.051,.028),TRIM,9,7)
    return b
def pane():
    b=Part("QuayGlass")
    bands(b,'quayglass',Y,O,[(-.24,.031),(-.213,.093),(-.179,.126),(-.057,.154),(.09,.179),(.181,.166),(.202,.145)],12)
    return b

def towpost():
    b=Part("MoorPost")
    b.box((0,.042,.0),(.511,.126,.343),FE,.017)
    bands(b,FE,Y,O,[(.075,.154),(.132,.156),(.161,.116),(.25,.099),(.32,.107),(.368,.151)],21)
    b.tube(-X*.324+Y*.361,X*.324+Y*.361,.123,FE,21,bevel=.024)
    for i in [-1,1]:
        b.torus(X*.294*i+Y*.361,X,.124,.014,CRUST,19,6)
        for t in [-1,1]:
            stud(b,i*X*.193+Z*.137*t+Y*.106,Y,.026)
    return b

def lanyard():
    b=Part("Lanyard")
    for j,k in enumerate([1.,-1.]):
        q=Y*(.174+.074*j)
        path=[q+X*.137+Z*.178]
        for i in range(19):
            a=1.829*pi*i/18
            path.append(q+(X*cos(a)+Z*sin(a))*.149)
        path.extend([V((.114,.061,-.268)),V((.024+j*.147,.028,-.417)),
                     V((-.041+j*.159,-.037,-.493)),V((-.142+j*.147,-.32,-.53)),
                     V((-.294+j*.206,-.562,-.564)),V((-.72+j*.191,-.7,-.783)),
                     V((-1.02+j*.245,-.781,-1.276))])
        rope(b,rounded_line(path,.051,3),.033,5,.149,8.7,TWINE,10)
    return b


def stairs():
    b=Part("Tideway")
    for j in range(7):
        a=V((.0,-(j+1)*.142,-.161-j*.344))
        slabbed(b,a,1.725,.201,.364,WASH,1.224,.022)
        b.box(a-Y*.343,(1.693,.53,.336),STONE,.009,steps=1)
        for t in [-1,1]:
            q=a+X*.997*t+Y*(.174+.022*j)
            slabbed(b,q,.254,.258,.356,STONE,1.176,.016)
            b.box(q-Y*.631,(.247,.978,.341),CORE)
    return b

def chain():
    b=Part("GateChain")
    a=V((-SPAN*.5,.837,.003))
    c=V((SPAN*.5,.838,.0))
    path=bezier(a,(.0,.144,-.117),c,26)
    for i,(p,q) in enumerate(zip(path,path[1:])):
        center=.5*(p+q)
        d=axis(q-p)
        up=axis(Z.cross(d))
        v=spin(d,i*pi*.5+sin(i*.28)*.444)@up
        outline(b,center,d,v,(q-p).length+.025,.053,.025,.009,CRUST,3,6)
    return b

if __name__=="__main__":
    library('quay',[*(lambda i=i:capstone(i) for i in range(5)),
                   *(lambda i=i:ashlar(i) for i in range(4)),
                   *(lambda i=i:paver(i) for i in range(6)),
                   *(lambda i=i:scrollrail(i) for i in range(4)),
                   post,wreath,lampstand,pane,towpost,lanyard,stairs,chain],.188,31)
