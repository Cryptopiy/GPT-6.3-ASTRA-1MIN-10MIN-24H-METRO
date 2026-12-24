"""An original suburban electric carriage converted to an ambulance train.
One bay occupies 1.56 m. Interior is on the -X side. Origin in the aisle.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from patterns import *
colors.update(dict(carpaint='21595b',carwall='d7c89d', carpipe='a8a195',cardark='262621',
                   carseat='6b3924',carseam='47211a',carbrim='bc874e',cargold='dba749',
                   carcloth='888774',carcase='50311d',carband='351e19',carlight='ffb64f',
                   carwool='9e4130',cardull='fff0c8',carcanvas='6b6d50'))
S=1.56
def base(b):
    # Edge irons, dipped lower panel, raised external rub rails and pressed fluting.
    b.box((1.338,.456,0),(.131,.92,S),'carpaint')
    b.box((1.337,2.025,0),(.132,.178,S),'carpaint')
    b.box((1.273,2.022,0),(.022,.174,S),'carwall')
    for h in [.094,.176,.258,.34,.422]:
        b.box((1.404,h,0),(.023,.037,S),'carpaint',.011,steps=1)
    for h in [.548,.613]:
        b.box((1.404,h,0),(.004,.035,S),'cargold')
    for h,x,z,k in [(.016,1.411,.038,'edgeiron'),(.485,1.411,.026,'carbrim'),(.791,1.416,.032,'edgeiron'),(.896,1.418,.02,'carpipe'),(1.975,1.406,.015,'carbrim'),(2.07,1.406,.032,'carpaint'),(.9,1.249,.03,'carpipe'),(1.963,1.248,.021,'carpipe'),(2.073,1.239,.024,'edgeiron')]:
        b.box((x,h,0),(z*1.6,z,S),k,.007,steps=1)
    b.box((1.311,.874,.0),(.228,.052,S),'carwall',.012,steps=2)
    for s in [-1,1]:
        b.box((1.407,.424,s*.771),(.022,.827,.013),'edgeiron')
        b.box((1.261,1.43,s*.771),(.028,1.27,.018),'edgeiron')
        for h in [.519,.811,.947,1.519,1.91,2.034]:
            stud(b,(1.406,h,s*.749),X,.009,'carpipe',6,False)

def panel():
    b=Part("CoachPanel")
    base(b)
    b.box((1.339,1.426,0),(.129,1.036,S),'carpaint')
    b.box((1.275,1.431,0),(.027,1.096,S-.015),'carwall')
    pressed(b,(1.404,1.43,0),-Z,Y,1.301,.981,.112,[(.033,0),(.017,.009,.21),(.0,.017,.32),(-.012,.013,.73),(-.018,0)],'carpaint',6)
    return b

def window():
    b=Part("CoachBay")
    base(b)
    w,h=1.284,1.02
    for s in (-1,1):
        for x,t,k in [(1.338,.131,'carpaint'),(1.275,.024,'carwall')]:
            b.box((x,1.426,s*(w+S)*.25),(t,1.031,(S-w)*.5),k)
        b.box((1.247,1.43,s*.745),(.023,1.118,.051),'carpipe',.006,steps=1)
        for t in (1,1.49,1.879):
            stud(b,(1.235,t,s*.744),-X,.008,'nut',8,False)
        b.box((1.335,1.426+s*.514,0),(.126,.017,1.367),'carwall')
    c=V((1.339,1.426,0))
    # The window reveal forms a watertight lip all the way through the car wall.
    pressed(b,c,Z,Y,w,h,.121,[(.056,.058),(.052,.073,.22),(.044,.094,.92),(.011,.096,.52),(-.016,.087,.76),(-.03,.067),(-.041,-.044),(-.035,-.068,.43),(-.017,-.082,.77),(.031,-.084,.74),(.05,-.072),(.055,-.057)],'carpaint')
    # The corners of the stamped surround fill the rectangle cut out of the side.
    for side in (-1,1):
        for j in range(4):
            u,v=Z*(1 if j in [0,3] else -1),Y*(1 if j in [0,1] else -1)
            p=c-X*side*.068
            q=p+u*w*.5+v*h*.5
            ids=[b.vert(q+u*.026+v*.025,-X*side,0,.81)]
            b.mat('carpaint')
            for i in range(9):
                t=i*pi/16
                ids.append(b.vert(q-u*.133*(1.-cos(t))-v*.133*(1.-sin(t)),-X*side))
            rev=u.cross(v).dot(-X*side)>0
            b.face(*(ids[::-1] if rev else ids))
    pressed(b,c,Z,Y,w,h,.121,[(-.031,.066),(-.04,.073),(-.057,.069,.29),(-.061,.014,.0),(-.067,.006,.22),(-.067,-.017),(-.049,-.025),(-.035,-.019)],'rubber')
    outline(b,c-X*.084,Z,Y,w-.005,h-.005,.116,.009,'carpipe',7)
    outline(b,c+X*.078,Z,Y,w-.061,h-.061,.084,.013,'edgeiron',7)
    b.box((1.337,1.645,0),(.112,.044,1.224),'carpipe',.009,steps=1)
    b.box((1.299,1.616,0),(.038,.016,1.206),'rubber')
    for s in (-1,1):
        b.box((1.263,1.646,.374*s),(.046,.065,.123),'carpipe',.008,steps=1)
        b.tube((1.234,1.645,.382*s),(1.249,1.645,.382*s),.024,'brass',11)
        b.tube((1.227,1.646,.387*s),(1.227,1.647,.324*s),.01,'edgeiron',8)
        stud(b,(1.234,1.645,.39*s),-X,.007)
        for y in [1.046,1.846]:
            stud(b,(1.242,y,s*.668),-X,.007,'nut',8,False)
    return b

def leaf():
    b=Part("SlidingDoor")
    # Narrow glass observation window and double raised beading on a heavy sliding leaf.
    b.box((1.347,.435,0),(.084,.882,.744),'carpaint',.018)
    b.box((1.347,1.994,0),(.084,.234,.744),'carpaint',.018)
    for s in (-1,1):
        b.box((1.347,1.375,.279*s),(.083,1.045,.186),'carpaint',.016)
        b.box((1.342,1.048,.364*s),(.108,2.084,.032),'rubber',.007,steps=1)
        for i in range(8):
            stud(b,(1.305,.132+.261*i,s*.311),-X,.008,'edgeiron',7,False)
        for d in (s,):
            pressed(b,(1.347+(.042*d),1.376,0),Z*(-d),Y,.382,1.054,.155,
                    [(.042,-.009),(.036,.012,.67),(.012,.017,.75),(-.016,.008,.28),(-.035,-.006,.065),(-.05,-.034)],'edgeiron')
            pressed(b,(1.347+.042*d,.467,0),Z*(-d),Y,.53,.667,.038,
                    [(.012,-.005),(.008,.003,.37),(.002,.006,.64),(-.005,.0)],'carpaint')
            b.box((1.349+.045*d,.148,0),(.018,.19,.64),'edgeiron',.007,steps=1)
            b.box((1.344+.049*d,.591,0),(.008,.056,.728),'cargold')
        # Flush handles and the rubber buffer along the edge.
        b.tube((1.272,.986,.291*s),(1.272,1.169,.291*s),.017,'carpipe',10)
        for h in [.986,1.169]:
            b.tube((1.265,h,.291*s),(1.32,h,.291*s),.018,'edgeiron',9)
    b.box((1.347,1.377,0),(.014,1.019,.351),'opal')
    return b

def portal():
    b=Part("Vestibule")
    b.box((1.327,2.115,.0),(.201,.112,S+.147),'carpaint',.015,steps=1)
    b.box((1.219,2.122,.0),(.075,.112,S+.08),'carpipe',.006,steps=1)
    b.box((1.332,.009,.0),(.361,.041,S+.091),'edgeiron',.009,steps=1)
    for i in range(4):
        b.box((1.193+.085*i,.033,.0),(.016,.01,1.48),'carpipe')
    for s in [-1,1]:
        b.box((1.336,1.042,s*.758),(.226,2.106,.102),'carpaint',.017)
        b.box((1.330,1.04,s*.709),(.216,2.077,.026),'edgeiron',.011,steps=1)
        b.box((1.328,1.06,s*.699),(.088,2.049,.011),'rubber')
        for d in (-1,1):
            b.box((1.346+.117*d,1.063,s*.781),(.031,2.124,.079),'carpipe',.009,steps=1)
            for i in range(8):
                stud(b,(1.344+.133*d,.158+.265*i,s*.78),X*d,.009,'nut',8,False)
        b.path(rounded_line([(1.28,.815,.751*s),(1.137,.815,.751*s),(1.137,1.713,.751*s),(1.272,1.713,.751*s)],.082),.018,'carpipe',10)
        for h in [.812,1.71]:
            b.tube((1.196,h,s*.757),(1.231,h,s*.757),.042,'edgeiron',12)
    return b


def curve(t,x=1.256,y=.465):
    return V((x*sin(t),2.079+y*cos(t),0))
def roof():
    b=Part("CoachVault")
    def layer(k,x,y,reverse=False):
        b.mat(k)
        rows=[]
        for z in [-.78,-.691,.0,.68,.78]:
            line=[]
            for i in range(41):
                t=pi*(i/40-.5)
                p=curve(t,x,y)+Z*z
                n=axis((sin(t)/x,cos(t)/y,0))
                line.append(b.vert(p,n*(1 if reverse else -1),.01,.70+.28*abs(cos(t))**.3))
            rows.append(line)
        b.connect(rows,False,reverse)
    layer('carwall',1.25,.482)
    layer('carpaint',1.411,.61,True)
    # Ribs and keel. The halves roll over into the continuous luggage valance.
    for i,z in enumerate([-.75,.03]):
        b.mat("carpipe")
        rings=[]
        for depth,width in [(0,.032),(.018,.029),(.022,.021),(.022,-.021),(.018,-.029),(0,-.032)]:
            row=[]
            for j in range(37):
                t=pi*(j/36-.5)
                q=curve(t,1.25-depth,.482-depth)+Z*(z-width)
                row.append(b.vert(q,None,.55 if depth>.019 else .0,.793))
            rings.append(row)
        b.connect(rings,False,True)
    b.box((0,2.526,0),(.351,.064,S),'carwall',.01,steps=1)
    for s in [-1,1]:
        b.box((s*.193,2.501,0),(.036,.024,S),'carpipe',.007,steps=1)
        b.box((s*1.204,2.085,0),(.125,.077,S),'carwall',.014,steps=1)
        b.box((s*1.185,2.041,0),(.089,.043,S),'edgeiron',.007,steps=1)
        b.tube((s*.752,2.175,-.78),(s*.752,2.175,.78),.02,'carpipe',14)
        b.tube((s*.752,2.175,-.762),(s*.752,2.175,-.718),.029,'edgeiron',14)
        b.tube((s*.752,2.175,-.745),(s*.752,2.47,-.745),.018,'carpipe',10)
        b.tube((s*.752,2.402,-.745),(s*.752,2.454,-.745),.033,'edgeiron',10)
        # Recessed ventilation louvers, inset into the ceiling arc.
        a=s*-.161
        turn=spin(Z,a)
        p=curve(.401*s,1.239,.456)+Z*.39
        b.box(p,(.255,.031,.335),'edgeiron',.014,turn,steps=1)
        b.box(p-turn@Y*.015,(.211,.01,.287),'black',.004,turn,steps=1)
        for i in range(9):
            b.box(p+Z*(.133-.031*i)-turn@Y*.023,(.206,.014,.017),'iron',0,turn@spin(X,.61))
        for i in range(9):
            t=s*(.25+.14*i)
            d=axis((sin(t)/1.25,cos(t)/.482,0))
            stud(b,curve(t,1.23,.46)-Z*.75,-d,.011,'carpipe',6,False)
    return b

def chair_mesh(b,origin,rot,size):
    # Slightly compressed cushions with a softened square section and puckering at the piping.
    w,h,zlength=size
    def sp(x,k=.41):
        return math.copysign(abs(x)**k,x)
    def coord(a,t):
        end=abs(t)
        pinch=max(.0,(end-.798)/.202)**2.4
        groove=math.exp(-((end-.911)/.037)**2)
        x=sp(cos(a))
        y=sp(sin(a))
        bulge=.009*sin(x*12.23+t*4.)+.0055*cos(x*28-t*8.)
        sags=.008*(1.-t*t)**2*max(0.,1.0-x*x)**2
        creases=(.0045*cos(31.3*a+4*t)+.0023*cos(18*a-t*10)+.0016*sin(49*a+14.17*t))*(.21+.84*abs(t)**3)
        p=V((x*(w*.5-.026*pinch-.003*groove+creases*.38),y*(h*.5-.027*pinch+.22*bulge+creases-sags-.002*groove),t*zlength*.5))
        return V(origin)+rot@p
    b.mat("carseat")
    cross=52
    def loop(t):
        return [coord(tau*i/cross,t) for i in range(cross)]
    ts=[-1.,-.991,-.966,-.914,-.853,-.764,-.66,-.55,-.4,-.23,-.05,.134,.257,.39,.513,.646,.774,.851,.914,.965,.991,1.]
    lines=[]
    for t in ts:
        end=abs(t)
        line=[]
        for j,q in enumerate(loop(t)):
            wear=.43*max(.0,end-.48)+.17*abs(sin(tau*j/cross*2))
            line.append(b.vert(q,None,wear,1.0-max(0,end-.75)*.59))
        lines.append(line)
    b.connect(lines)
    for s in (-1,1):
        ids=[b.vert(q,rot@(Z*s),.0,.73) for q in loop(s)]
        b.face(*ids[::s])
        path=loop(s*.911)
        b.sweep([(q,.0038) for q in path+[path[0]]],"carseam",6,rot@Z,False,closed=True)
    # Double top stitch at the rounded edge facing the passenger.
    for z in [-.81,.81]:
        b.path([coord(pi*.5+i*pi/48,z) for i in range(-19,22)],.00135,'carbrim',5)

def seats():
    b=Part("Seating")
    b.box((1.037,.214,.0),(.458,.36,1.554),'carpaint',.028)
    b.box((1.013,.057,0),(.462,.084,1.554),'edgeiron',.009,steps=1)
    b.box((1.009,.361,0),(.518,.073,1.558),'edgeiron',.012,steps=1)
    b.box((1.209,.64,0),(.092,.478,1.555),'edgeiron',.011,spin(Z,-.123))
    b.box((1.212,.862,0),(.1,.026,1.559),'carpipe',.011,steps=1)
    pressed(b,(.806,.214,0),Z,Y,1.411,.21,.03,[(.017,-.008),(.008,.002,.61),(.003,.007,.32),(.0,.004,.52),(-.009,.0)],'carpaint',3)
    for i in range(3):
        at=-.52+.52*i
        chair_mesh(b,(.973,.425,at),spin(Z,-.046),(.516,.121,.517))
        chair_mesh(b,(1.137,.659,at),spin(Z,-.095),(.142,.409,.516))
        for j in range(8):
            b.box((.804,.202,at-.14+.041*j),(.013,.083,.012),'black')
            b.box((.799,.204,at-.142+.041*j),(.012,.083,.008),'carpipe',.0,spin(Y,.52))
        for s in (-1,1):
            stud(b,(.804,.214,at+s*.195),-X,.01,'nut')
    return b

def armrest():
    b=Part("BenchEnd")
    b.path(rounded_line([(1.237,.842,0),(.782,.842,.0),(.723,.806,.0),(.723,.101,0),(.844,.101,0)],.136,7),.0185,'carpipe',14)
    b.tube((1.198,.843,0),(1.256,.843,0),.043,'edgeiron',14)
    b.tube((.723,.281,0),(.723,.318,0),.029,'brass',14)
    b.tube((.713,.302,0),(.864,.302,0),.019,'edgeiron',10)
    stud(b,(.699,.303,0),-X,.014,'nut')
    return b

def strap():
    b=Part("GrabLoop")
    b.torus(O,Z,.025,.006,'edgeiron',20,8)
    b.tube(-Z*.016,Z*.016,.026,'edgeiron',16)
    b.box((0,-.046,0),(.018,.058,.032),'carband',.006)
    for n in [-1,1]:
        b.tube((.0,-.076,.016*n),(.0,-.077,.026*n),.009,'brass',10)
    path=[]
    for i in range(33):
        a=tau*i/32
        wz=.051-.028*cos(a)
        path.append((V((sin(a)*wz,-.153+.101*cos(a),.002*sin(a))),.014,.0076))
    b.sweep(path,'cardull',9,Z,False,closed=True)
    b.box((0,-.08,.0),(.041,.033,.036),'carband',.006)
    stud(b,(0,-.081,.018),Z,.007,'nut',8)
    return b

def dome():
    b=Part("CoachLight")
    b.tube((0,-.032,0),(0,.018,0),.171,'edgeiron',32,.191,.005)
    b.tube((0,-.057,0),(0,-.022,0),.157,'carpipe',32,.177,.004)
    b.torus((0,-.048,0),Y,.154,.009,'carbrim',32,7)
    b.orb((0,-.04,0),(.146,.121,.146),'carlight',24,12)
    b.torus((0,-.113,0),Y,.128,.0046,'edgeiron',30,6)
    b.torus((0,-.151,0),Y,.082,.0046,'edgeiron',26,6)
    for i in range(8):
        d=X*cos(i*pi*.25)+Z*sin(i*pi*.25)
        b.path([d*.164-Y*.031,d*.155-Y*.065,d*.128-Y*.113,d*.088-Y*.146,d*.052-Y*.163,-Y*.173],.005,'edgeiron',6)
        stud(b,d*.176-Y*.017,d,.006)
    b.tube((0,-.18,0),(0,-.166,0),.032,'brass',12)
    return b
if __name__=="__main__":
    library('saloon',[panel,window,leaf,portal,roof,seats,armrest,strap,dome],.246,40)
