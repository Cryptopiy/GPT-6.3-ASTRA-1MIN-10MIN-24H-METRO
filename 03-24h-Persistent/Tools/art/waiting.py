"""Lost luggage, municipal seats and the ticket offices.
The front of each object is along +Z and the feet lie on y=0.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from barrel_vault import *
CAST='benchiron'
SEAT='seatwood'
OUTER='wornslat'
DARK='walnut'
NICK='nicks'
PANEL='panelling'
LOST='cowhide'
OX='russet'
LOCK='tarnish'
IRONBAND='luggage'
colors.update(dict(benchiron='463e36',seatwood='934620',wornslat='d39660',walnut='4c3021',
        nicks='7d4a2d',panelling='693b22',cowhide='603b2a',russet='8c5734',tarnish='977348',luggage='524c40'))
def foot(b,s):
    # Forged feet and a broad cast bracket in the plane parallel to the armrest.
    p=X*.749*s
    for v in [-1,1]:
        a=p+Z*.221*v
        b.box(a+Y*.016,(.146,.036,.129),CAST,.014)
        for k in [-1,1]:
            stud(b,a+Y*.034+X*.049*k,Y,.012,'nut')
        q=a+Y*.361
        path=[a+Y*.021,a+Y*.064-Z*.023*v,a+Y*.117-Z*.054*v,
              a+Y*.21-Z*.062*v,q-Z*.012*v]
        b.sweep([(v1,r) for v1,r in zip(path,[.047,.042,.032,.026,.043])],CAST,9,X)
        # C-shaped scrolls with a rosette.
        c=a+Y*.288-Z*.117*v
        arc=[c-Z*v*cos(t)*(.061+t*.0072)+Y*sin(t)*(.061+t*.0072)
                for t in (tau*i/18 for i in range(-4,19))]
        line(b,arc,.0139,CAST,6,up=X)
        b.orb(arc[0],(.023,.026,.022),OCHRE,9,6)
    b.box(p+Y*.356,(.073,.046,.541),CAST,.008)
    b.box(p+Y*.39,(.106,.037,.522),CAST,.008)
    c=p+Y*.271
    b.tube(c+Z*.019-X*.044,c+Z*.019+X*.044,.054,CAST,13)
    for r,dist in [(.041,.045),(.032,.053)]:
        b.torus(c+Z*.019+X*s*dist,X,r,.008,FASCIA,13,5)
    stud(b,c+Z*.019+X*s*.051,X*s,.023,TRUSS)
    # Back post tapered towards the crest.
    path=[(.0,.356,-.229),(.0,.446,-.235),(.0,.614,-.251),(.0,.85,-.289),(.0,.973,-.317)]
    b.sweep([(p+V(a),r) for a,r in zip(path,[.042,.044,.032,.027,.039])],CAST,9,X)
    b.orb(p+V(path[-1]),(.038,.041,.046),OCHRE,12,8)
    arm=[p+V(v) for v in [(.0,.39,.232),(.0,.49,.204),(.0,.537,.147),
             (.0,.516,.078),(.0,.494,.051),(.0,.469,.082),(.0,.498,.097)]]
    line(b,arm,.021,CAST,7,smooth=3)
    line(b,bezier(arm[2],p+Y*.621,p+Y*.637-Z*.262,9),.022,CAST,8)
    b.box(p+Y*.587-Z*.047,(.076,.042,.291),SEAT,.014,spin(X,.205))


def seat(index):
    b=Part("Bench"+str(index))
    for j in [-1,1]:foot(b,j)
    # The cast fittings are cross braced under the seat.
    b.tube(-X*.746+Y*.273,X*.746+Y*.273,.016,CAST,9)
    for s in [-1,1]:
        a=V((.742*s,.249,.0))
        c=V((.18*s,.387,-.144))
        b.tube(a,c,.013,CAST,7)
        b.tube(a,c.lerp(a,.81),.021,FASCIA,7)
    for i in range(6):
        at=V((.0,.421-.014*sin(pi*i/5.),-.211+.0843*i))
        turn=spin(X,.057*cos(pi*i/5.))
        key=R.choice([SEAT,SEAT,OUTER,DARK])
        b.box(at,(1.839,.038,.079),key,.006,turn)
        for side in [-1,1]:
            q=at+side*X*.749+turn@(Y*.019)
            b.tube(q-Y*.002,q+Y*.003,.012,CAST,8)
    for i in range(7):
        a=.436+i*.0799
        q=V((un(-.009,.008),a,-.179-.167*(a-.436)))
        turn=spin(X,-.166)
        key=R.choice([SEAT,SEAT,SEAT,OUTER,DARK])
        if index==1 and i in [3,4,5]:
            if i==4:
                cut=.347
                end=.574
                b.box(q-X*(.912-cut*.5),(cut,.077,.034),key,.005,turn)
                b.box(q+X*(.913-end*.5),(end,.077,.034),key,.005,turn)
                for side in [-1,1]:
                    for j in range(9):
                        a=q+X*(-.61 if side<0 else .379)+Y*un(-.027,.023)+Z*un(-.008,.007)
                        b.tube(a,a-X*side*un(.05,.268)+Y*un(-.007,.009),.007,NICK,5,.002)
            else:
                b.box(q,(1.834,.076,.036),key,.008,turn@spin(Z,.058 if i==5 else -.031))
        else:
            b.box(q,(1.839,.076,.038),key,.007,turn)
        for s in [-1,1]:
            p=q+X*(s*.746)+Z*.017
            b.tube(p,p+.006*Z,.011,CAST,8)
    b.box((0.,.976,-.278),(1.916,.065,.09),SEAT,.014,spin(X,-.139))
    return b

def bag():
    b=Part("Luggage")
    # Upright leather portmanteau with folded binding and a brass catch.
    w=.646
    h=.398
    d=.219
    m=V((0.,.219,.0))
    rolled(b,m-Z*.045,X,Y,w,h,.067,d*.67,LOST,.63,8)
    rolled(b,m+Z*.069,X,Y,w+.006,h+.005,.066,d*.367,OX,.71,8)
    for z in [-.112,.024,.105]:
        outline(b,m+Z*z,X,Y,.629,.386,.057,.0065,IRONBAND,8,7)
        outline(b,m+Z*z,X,Y,.6,.357,.048,.00162,NICK,8,5)
    for side in [-1,1]:
        p=m+X*side*.223
        outline(b,p,Z,Y,d+.022,h+.006,.032,.009,IRONBAND,6,7)
        for i in [-1,1]:
            p1=p+X*.014*i
            outline(b,p1,Z,Y,d+.021,h+.004,.031,.0078,IRONBAND,6,6)
            pad=m+X*side*.274+Y*.154*i
            for z in [-.103,.104]:
                b.box(pad+Z*z,(.071,.073,.019),LOCK,.008)
                for j in [-1,1]:
                    stud(b,pad+Z*1.11*z+X*j*.021,Z*(1 if z>0 else -1),.006,IRONBAND)
            if i<0:
                b.box(pad-Y*.055,(.046,.026,.153),IRONBAND,.007)
        clasp=m+X*side*.177+Y*.204
        b.box(clasp,(.074,.015,.122),LOCK,.006)
        b.box(clasp+Y*.008,(.062,.018,.036),IRONBAND,.006)
        b.box(clasp+Y*.013+Z*.036,(.043,.014,.052),LOCK,.005)
        b.tube(clasp+Y*.014-Z*.037,clasp+Y*.023-Z*.037,.011,IRONBAND,10)
        b.box(clasp+Y*.023-Z*.038,(.004,.003,.013),TRUSS)
        anchor=m+X*side*.091+Y*.208-Z*.049
        b.box(anchor,(.058,.01,.046),LOCK,.004)
        b.torus(anchor+Y*.017,Z,.018,.0043,LOCK,11,6)
    points=[m+V((x,y,-.049)) for x,y in [(-.09,.224),(-.08,.264),(-.054,.274),(.056,.274),(.082,.263),(.09,.224)]]
    line(b,rounded_line(points,.022,5),.011,IRONBAND,9)
    b.box(m+Y*.274-Z*.049,(.119,.022,.031),LOST,.01)
    # The strap of the departure tag loops round the handle.
    ring=m+Y*.251+X*.084-Z*.05
    line(b,[ring-Z*.013,ring+Y*.011,ring+Z*.017,m+Y*.212+Z*.114+X*.099,
            m+Y*.129+Z*.121+X*.138],.0032,IRONBAND,6,smooth=3)
    at=m+Y*.056+Z*.12+X*.169
    b.box(at,(.114,.167,.006),LIME,.002,spin(Z,.378))
    b.torus(at+Y*.066-X*.029+Z*.004,Z,.008,.002,LOCK,8,5)
    return b
if __name__=="__main__":
    library('waiting',[lambda:seat(0),lambda:seat(1),bag],.193,32)
