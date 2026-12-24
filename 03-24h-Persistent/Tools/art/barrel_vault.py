"""Pedestrian concourse. Architectural kit and suspended lamps."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from river_port import *
FLOOR=.072
TILE="gatebrick"
LIME="ivorytile"
RUBBLE="sandy"
GLAZE="ochretile"
RAIN="terrazzo"
RIM="frosted"
colors.update(dict(gatebrick="327673",ivorytile="d8c496",sandy="785c42",ochretile="bd864b",terrazzo="978877",frosted="e9ba83"))

def hall():
    b=Part("Vault")
    at=Y*SPRING
    r=RADIUS
    shell(b,at,[(r+.04,-4.796),(r+.04,4.879)],LINTEL,57)
    for s in [-1,1]:
        x=s*(r+.032)
        b.box((x+.094*s,1.56,0),(.217,3.319,9.52),LIME,.008)
        b.box((x,1.024,.0),(.081,1.778,9.442),TILE,.013)
        b.box((x,2.786,.0),(.083,.321,9.447),TILE,.009)
        for h in [.352,1.881,2.65,2.913]:
            b.box((x,h,.0),(.091,.046,9.441),GLAZE,.008)
        for i in range(13):
            z=(i-6)*.724
            b.box((x,.181,z),(.218,.341,.714),BASE,.017)
            b.box((x,.338,z),(.246,.066,.72),STONE,.009)
        for pos,h,d,k in [(3.126,.074,.176,LINTEL),(3.183,.047,.236,REVEAL),(3.226,.074,.258,LINTEL)]:
            b.box((x,pos,.0),(d,h,9.526),k,.007)
    b.box((.0,9.001,.0),(6.256,5.985,9.477),YELLOW,.048)
    b.box((.0,12.137,.0),(6.651,.332,9.524),COPPER,.037)
    return b

def drum():
    b=Part("Rib")
    p=Y*SPRING
    r=RADIUS
    shell(b,p,[(r+.114,-.216,LINTEL),(r-.019,-.216,REVEAL),(r-.083,-.173,REVEAL,.633),
             (r-.081,-.137,LINTEL),(r-.136,-.106,YELLOW,.816),(r-.136,.106,LINTEL),
             (r-.081,.138,REVEAL),(r-.083,.171,REVEAL,.57),(r-.013,.217,LINTEL),
             (r+.112,.217,LINTEL)],LINTEL,45)
    for s in [-1,1]:
        x=s*(r-.006)
        b.box((x,1.604,.0),(.162,3.211,.299),TILE,.019)
        b.box((x-s*.061,1.69,.0),(.139,2.622,.171),TILE,.027)
        b.box((x,.268,.0),(.367,.543,.456),BASE,.031)
        b.box((x,.552,.0),(.396,.094,.502),STONE,.018)
        for y,w,h,d in [(2.803,.286,.129,.353),(2.93,.327,.194,.393),
                (3.034,.418,.051,.451),(3.091,.39,.066,.441),(3.15,.536,.091,.536)]:
            b.box((x,y,.0),(w,h,d),LINTEL,.009)
        b.box((x-s*.103,2.892,.0),(.174,.132,.209),GLAZE,.02)
    return b


def conduits():
    b=Part("Feed")
    for s in [-1,1]:
        for j in range(3):
            x=s*(2.651-.017*(j%2))
            y=2.997+.058*j
            line(b,[(x,y,-4.731),(x,y,4.777)],.026 if j!=0 else .015,TRUSS if j>0 else OCHRE,9)
            for i,z in enumerate([-3.661,-2.613,-1.376,-.536,.724,1.382,2.833,3.586]):
                v=V((x,y,z))
                b.tube(v-Z*.056,v+Z*.056,.038,SILLKEY if i%2 else FASCIA,9)
                if j==2:
                    b.box(v-X*(s*.036)-Y*.04,(.036,.214,.057),FASCIA,.006)
                    for h in [-.124,.043]:
                        stud(b,v-X*(s*.061)+Y*h,-X*s,.012)
        for z in [.731,-3.96]:
            p=V((s*2.636,2.927,z))
            b.box(p,(.144,.236,.227),TRUSS,.013)
            b.box(p-X*s*.077,(.042,.193,.196),SILLKEY,.021)
            for sign in [-1,1]:
                stud(b,p-X*s*.098+Z*sign*.07,-X*s,.011)
        # Electrical runs climb the vault and disappear inside the ceiling roses.
        z=2.289*s
        r=RADIUS-.028
        route=[V((s*2.591,3.037,z)),V((s*2.641,3.191,z))]
        for i in range(21):
            t=(i+1)*pi/42
            route.append(Y*SPRING+r*(X*s*cos(t)+Y*sin(t))+Z*z)
        line(b,route,.023,TRUSS,8)
        line(b,[p+Z*.066 for p in route],.014,COPPER,7)
        for k in [3,7,13,16,19]:
            radial=axis(route[k]-Y*SPRING-Z*z)
            q=route[k]+Z*.033
            line(b,[q-Z*.054+radial*.06,q-Z*.061-radial*.022,q+Z*.064-radial*.018,
                    q+Z*.061+radial*.054],.009,TRUSS,6,smooth=2)
    return b
SILLKEY="coasttin"
DROP=1.723
def fitting():
    b=Part("Rose")
    bands(b,TRUSS,Y,O,[(-.102,.041),(-.082,.071),(-.064,.093),(-.051,.163),
                       (-.013,.177),(.031,.158),(.063,.116)],18)
    b.torus(-Y*.088,Z,.054,.014,OCHRE,16,5)
    b.torus(-Y*.041,Y,.119,.022,FASCIA,19,6)
    return b
def pendant():
    b=Part("Lantern")
    c=-Y*DROP
    for j in range(11):
        q=-Y*(.174+.091*j)
        u=spin(Y,.215+j*pi*.5)@X
        outline(b,q,u,Y,.071,.124,.033,.011,TRUSS,4,6)
    b.torus(c+Y*.582,Z,.057,.015,FASCIA,19,7)
    bands(b,FASCIA,Y,c,[(.271,.277),(.301,.313),(.336,.301),(.369,.232),(.468,.109),
                       (.493,.103),(.511,.063),(.548,.054)],6,pi/6)
    bands(b,TRUSS,Y,c,[(-.586,.016),(-.534,.044),(-.498,.061),(-.453,.026),(-.407,.081),
                       (-.357,.156),(-.314,.221),(-.284,.217)],6,pi/6)
    for h,r,k in [(.519,.061,GOLD),(.481,.106,OCHRE),(.39,.207,FASCIA),
                  (.323,.326,GOLD),(.264,.291,FASCIA),(-.278,.234,FASCIA),
                  (-.326,.206,OCHRE),(-.409,.093,GOLD)]:
        path=[c+Y*h+spin(Y,tau*(i+.5)/6)@(X*r) for i in range(7)]
        line(b,path,.016 if k==GOLD else .021,k,6)
    for s in range(6):
        d=spin(Y,tau*(s+.5)/6)@X
        v=Y.cross(d)
        line(b,[c+Y*h+d*r for h,r in [(.518,.073),(.475,.097),(.336,.323),(.271,.302),
                (-.269,.221),(-.343,.163),(-.416,.032)]],.016,TRUSS,7)
        q=c+d*.291+Y*.277
        stud(b,q,d,.015,GOLD)
        if s in [1,3]:
            q=c+d*.221-Y*.204
            b.tube(q-Y*.054,q+Y*.065,.024,OCHRE,7)
    b.orb(c-Y*.532,(.045,.076,.045),FASCIA,11,8)
    return b
def frosted():
    b=Part("RippleGlass")
    bands(b,RIM,Y,O,[(-.392,.083),(-.291,.209),(-.226,.215),(.194,.264),
                     (.29,.281),(.323,.246)],6,pi/6)
    return b

def scar(index):
    b=Part("Blemish"+str(index))
    # A thin dish with a broken, chipped edge, tangent to the arch at its centre.
    # X is along the barrel, Y down the curved surface, +Z is the exposed side.
    ring=[]
    phases=[un(.0,tau) for _ in range(6)]
    for i in range(57):
        alpha=tau*i/57
        factor=.792+un(-.086,.092)
        for k,r in zip([2,3,4,5,8,11],[.194,.197,.16,.143,.075,.042]):
            factor+=r*cos(alpha*k+phases[k%6])
        ring.append(V((cos(alpha)*factor*.613,sin(alpha)*factor*.434,.0)))
    def wrap(p,rise):
        theta=p.y/(RADIUS+.04)
        return V((p.x,sin(theta)*(RADIUS+.04),(1.-cos(theta))*(RADIUS+.04)+rise))
    q=b.vert(wrap(O,.006),Z,.034,.946)
    rows=[]
    for shift,z,k in [(.798,.006,RUBBLE),(.923,.008,RUBBLE),(.992,.012,LINTEL),(1.033,-.006,LINTEL)]:
        a=[]
        for p in ring:
            normal=axis(Z-Y*p.y*.36)
            a.append(b.vert(wrap(p*shift,z),normal,.37,.747))
        b.mat(k)
        if rows:b.connect([rows[-1],a],True,True)
        else:
            for j in range(len(a)):b.face(q,a[j],a[(j+1)%len(a)])
        rows.append(a)
    for k in range(14):
        p=choice(ring)*un(.353,.914)
        rock(b,wrap(p,.007),(.056,.026,.008),choice([RUBBLE,SALTS,REVEAL]),None,6)
    return b
if __name__=="__main__":
    library('barrel_vault',[hall,drum,conduits,fitting,pendant,frosted,
                           *(lambda i=i:scar(i) for i in range(4))],.23,31)
