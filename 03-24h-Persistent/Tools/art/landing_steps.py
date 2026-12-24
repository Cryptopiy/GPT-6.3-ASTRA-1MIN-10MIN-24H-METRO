"""An underslung pilot ladder on launch 087. A drawer and two pairs of
long links keep all four treads at the same angle as the deck. +Z outward."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from bulkheads import *

SPACING=.288
LENGTH=SPACING*3
OFFSET=.041
INNER=.442
UPPER=.472
OUTER=.503
STRUT=.527
WIDE=.534
BRIGHT='stepedge'
WET='safetygrate'
IRON='safetyiron'
MARK='stepmark'
colors.update(dict(stepedge='bb6331',safetygrate='434645',safetyiron='43474b',stepmark='ecd89b'))

def fasten(b,p,d,r=.009,shade=TIN):
    p=V(p)
    b.tube(p-d*r*.218,p+d*r*.146,r*1.299,IRON,12,bevel=r*.129)
    b.tube(p+d*r*.079,p+d*r*.791,r,shade,6,bevel=r*.151)
    b.tube(p+d*r*.681,p+d*r*.937,r*.591,DARK,9,bevel=r*.137)

def scuttle():
    # Shadowed opening, yellow lip, guides and lanyards.
    b=Part("StairFrame")
    b.box((0,-.013,-.064),(1.241,.246,.151),SEA,.018,steps=1)
    b.box((0,-.009,.008),(1.145,.162,.024),BLACK,.005,steps=1)
    for s in [-1,1]:
        b.box((.564*s,-.013,.018),(.049,.192,.054),GRAY,.004,steps=1)
        b.box((.562*s,-.013,.046),(.033,.154,.007),SEA,.002,steps=1)
        for k in [-1,1]:
            fasten(b,(.562*s,-.012+.061*k,.05),Z,.009)
        for j in range(3):
            fasten(b,(.603*s,-.09+j*.081,.014),Z,.008)
        b.box((s*.575,-.017,.014),(.109,.033,.052),DARK,.004,steps=1)
        b.tube((s*.589,-.017,.021),(s*.589,-.017,.061),.018,TIN,11,bevel=.004)
        b.torus((s*.589,-.017,.071),X,.025,.006,GOLD,14,7)
        b.box((0,.091*s-.006,.008),(1.126,.034,.059),RUB,.005,steps=1)
        b.box((0,.089*s-.006,.037),(1.094,.018,.019),BRIGHT,.003,steps=1)
        for j in range(8):
            fasten(b,(-.514+.147*j,.089*s-.006,.046),Z,.0075)
    return b

def drawer():
    b=Part("StairHead")
    for s in [-1,1]:
        u=X*s
        p=u*(UPPER+.013)-Y*.011
        b.box(p-Z*.224,(.064,.092,.441),DARK,.009,steps=1)
        b.box(p-Z*.217,(.079,.046,.388),IRON,.007,steps=1)
        b.box(p-Z*.064,(.063,.043,.114),SEA,.005,steps=1)
        b.box(p-Z*.037+Y*.006,(.107,.097,.109),BRIGHT,.008,steps=1)
    b.box((.0,-.021,-.177),(.941,.078,.131),SEA,.011,steps=1)
    b.tube((0,-.036,-.791),(0,-.036,-.227),.024,TIN,14,bevel=.004)
    b.tube((0,-.036,-.269),(0,-.036,-.113),.041,BRIGHT,14,bevel=.006)
    b.box((0,.042,-.13),(.802,.017,.089),GRAY,.003,steps=1)
    return b

def link(b,centre,h,w,k):
    p=V(centre)
    b.box(p+Z*(LENGTH*.5),(w,h,LENGTH),k,.0034,steps=1)
    for j in range(4):
        q=p+Z*(SPACING*j)
        b.tube(q-X*w*.5,q+X*w*.5,h*.781,k,13,bevel=.003)
        inner=1 if p.x>0 else -1
        fasten(b,q+X*(w*.5*inner),X*inner,.011,GOLD if j in [0,3] else TIN)

def links():
    b=Part("StairSide")
    lower=Part("StairReturn")
    for s in [-1,1]:
        link(b,X*UPPER*s,.047,.029,SEA)
        link(lower,X*OUTER*s,.031,.023,GRAY)
        for k in range(3):
            p=X*.487*s+Z*SPACING*(k+.5)
            b.box(p,(.006,.011,.197),BRIGHT,.002,steps=1)
    return b,lower

def frame():
    b=Part("StairTread")
    b.box((0,.012,.0),(.875,.049,.248),IRON,.006,steps=1)
    b.box((0,.038,-.012),(.85,.024,.195),WET,.005,steps=1)
    for s in [-1,1]:
        b.box((.433*s,-.004,.0),(.022,.088,.251),SEA,.004,steps=1)
        p=X*INNER*s
        b.tube(p-X*.023*s,p+X*.059*s,.021,GRAY,13,bevel=.003)
        b.tube(p-X*.011*s-Y*OFFSET,p+X*.073*s-Y*OFFSET,.013,GRAY,11,bevel=.002)
        b.box((.44*s,-.023,0),(.021,.083,.061),DARK,.003,steps=1)
        for k in [-1,1]:
            b.box((.421*s,.048,.087*k),(.036,.015,.037),GRAY,.004,steps=1)
            fasten(b,(.421*s,.054,.087*k),Y,.007)
    b.box((0,.023,.109),(.871,.057,.032),BRIGHT,.004,steps=1)
    b.box((0,.046,.105),(.839,.019,.021),MARK,.003,steps=1)
    for x in [-.383,.383]:
        fasten(b,(x,.021,.127),Z,.0068)
    # Serrated tread. Avoid paper-thin edges at a grazing view.
    for j in range(6):
        z=-.091+j*.032
        b.box((0,.051,z),(.791,.007,.008),RUB,.002,steps=1)
        for s in [-1,1]:
            b.box((s*.20,.054,z),(.323,.004,.0047),TIN,.001,steps=1)
    return b

def shoe():
    b=Part("StairShoe")
    b.box((0,-.009,.134),(1.047,.129,.024),SEA,.007,steps=2)
    b.box((0,-.012,.147),(.966,.076,.008),DARK,.004,steps=1)
    for k in range(12):
        p=V((-.432+k*.078,-.012,.154))
        b.box(p,(.043,.061,.006),MARK if k%2 else BRIGHT,.002,spin(Z,.39),steps=1)
    for s in [-1,1]:
        c=X*.347*s+Z*.047-Y*.051
        b.box(c,(.139,.038,.153),DARK,.008,steps=1)
        b.box(c-Y*.021,(.114,.024,.121),RUBBER,.009,steps=2)
        b.box(c+Y*.022,(.086,.072,.062),IRON,.004,steps=1)
        for k in [-1,1]:
            fasten(b,(.502*s,k*.03-.01,.144),Z,.009)
            fasten(b,c+X*.051*k+Y*.019,Y,.009)
    return b

if __name__=="__main__":
    library("landing_steps",[scuttle,drawer,links,frame,shoe],.186,29)
