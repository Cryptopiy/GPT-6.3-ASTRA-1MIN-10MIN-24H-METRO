"""Two sides of the Zaton riverboat terminal.
Metres, +Z facing the observer, with origin at the foot of the arch.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from quay import *
from decay import rock,rod_exposed,tuft,ivy
RADIUS=2.717
SPRING=3.176
YELLOW='warmstucco'
SALTS='privet'
REVEAL='chalky'
BAND='tealbrick'
GOLD='sungilt'
COPPER='patinated'
LINTEL='cornice'
SHADOW='shaded'
TRUSS='ironbrace'
LEGEND='letters'
DIAL='clockivory'
FACE='dialtone'
FASCIA='dialedge'
BLACK='needles'
OCHRE='oxidized'
colors.update(dict(warmstucco='dbbc8f',privet='8b765d',chalky='eee0bf',tealbrick='367875',
                  sungilt='ce9a48',patinated='447062',cornice='dacba8',shaded='34272a',ironbrace='443a30',
                  letters='c09449',clockivory='f6d590',dialtone='dfc899',dialedge='916136',needles='29251d',
                  oxidized='734735'))
def ext(b,mat,path,z,d):
    # A polygon on the vertical facade with separate flat sides.
    pts=[V((x,y,z)) for x,y in path]
    polygon(b,pts,Z,mat)
    polygon(b,[p-Z*d for p in pts],-Z,mat)
    n=len(pts)
    rev=sum(p.x*q.y-p.y*q.x for p,q in zip(pts,pts[1:]+pts[:1]))<0
    for i,p in enumerate(pts):
        q=pts[(i+1)%n]
        axis1=axis((q-p).cross(Z))
        if rev:axis1=-axis1
        polygon(b,[p,q,q-Z*d,p-Z*d],axis1,mat)

def shell(b,at,pts,surface,n=44,start=.0,end=pi,open_sides=True):
    # Lathed profiles around Z. Profile is a series (radius,z,material,edge)
    # running from inside towards outside as viewed from the water.
    at=V(at)
    for j,(s1,s2) in enumerate(zip(pts,pts[1:])):
        r,z=s1[:2]
        r2,z2=s2[:2]
        mat=surface if len(s1)<3 else s1[2]
        b.mat(mat)
        rows=[]
        for radius,depth,edge in [(r,z,s1[3] if len(s1)>3 else .067),
                                  (r2,z2,s2[3] if len(s2)>3 else .067)]:
            row=[]
            for k in range(n+1):
                a=mix(start,end,k/n)
                radial=V((cos(a),sin(a),.0))
                norm=axis(Z*(r2-r)-radial*(z2-z))
                p=at+radial*radius+Z*depth
                row.append(b.vert(p,norm,edge,1.,.51))
            rows.append(row)
        b.connect(rows,False,True)
        if not open_sides and end-start<tau-.001:
            for k in [0,-1]:
                a=end if k else start
                d=V((-sin(a),cos(a),0))*(1 if k else -1)
                # The end faces are closed at the springing with an impost.
def arch():
    b=Part("Arcade")
    r=RADIUS
    at=Y*SPRING
    # Mass of the arch. The adjoining returns are covered by ribs.
    b.box((0,9.841,.115),(8.58,5.02,1.103),YELLOW,.02)
    cap=7.364
    for j in range(32):
        a,beta=pi*j/32.,pi*(j+1)/32.
        p=(cos(a)*r,SPRING+sin(a)*r)
        q=(cos(beta)*r,SPRING+sin(beta)*r)
        ext(b,YELLOW,[p,(p[0],cap),(q[0],cap),q],.641,1.034)
    for side in (-1,1):
        cy=(4.32+r)*.5*side
        b.box((cy,cap*.5,.126),(4.32-r,cap,1.03),YELLOW,.02)
        b.box((4.25*side,5.536,.062),(1.282,11.193,1.18),REVEAL,.024)
        b.box((5.967*side,5.561,-.032),(2.561,11.147,1.037),YELLOW,.022)
        b.box((7.324*side,5.461,.047),(.417,11.328,1.086),LINTEL,.019)
        # Recessed bed for the coloured glass mural.
        b.box((5.997*side,5.871,.488),(2.311,9.224,.106),SALTS,.009,steps=1)
        for k in [-1,1]:
            x=5.998*side+k*1.173
            b.box((x,5.888,.6),(.082,9.253,.187),REVEAL,.009)
        for z in [(1.224,.161,.249),(10.519,.123,.163)]:
            b.box((5.998*side,z[0],.577),(2.403,z[1],z[2]),LINTEL,.017)
        b.box((7.377*side,5.904,.648),(.16,9.526,.216),LINTEL,.019)
        for j in range(5):
            x=(3.752+.226*j)*side
            b.box((x,5.783,.658),(.216,9.46,.232),LINTEL,.013)
            b.box((x,5.803,.793),(.094,9.484,.117),REVEAL,.013)
            b.box((x,10.574,.813),(.088,.158,.099),REVEAL,.012)
        for x,w in [(4.187,1.277),(7.282,.512)]:
            for h,y,d in [(.207,1.174,.425),(.103,1.332,.323),(.189,10.614,.476),
                    (.057,10.766,.539),(.182,10.901,.596)]:
                b.box((x*side,y,.713),(w,h,d),LINTEL,.022)
        # Dark plinth with a tooled stone lip.
        for j in range(5):
            x=(3.662+.856*j)*side
            b.box((x,.524,.696),(.85,1.092,.328),BASE,.012)
            b.box((x,.064,.815),(.851,.153,.213),STONE,.008,steps=1)
            b.box((x,1.1,.756),(.852,.134,.319),STONE,.014)
        for x,w,y,z,h,d,mat in [
                (2.788,.166,SPRING*.5,.621,SPRING,.296,BAND),
                (3.021,.312,SPRING*.5,.716,SPRING,.227,BAND),
                (3.223,.092,SPRING*.5,.737,SPRING,.27,GOLD),
                (3.333,.147,SPRING*.5,.713,SPRING,.236,LINTEL),
                (3.514,.221,SPRING*.5,.618,SPRING,.251,YELLOW),
                (3.016,.709,SPRING,.696,.123,.399,LINTEL)]:
            b.box((x*side,y,z),(w,h,d),mat,.012)
    shell(b,at,[(r,-.351,SALTS),(r,.694,BAND),(r+.018,.775,BAND,.48),
            (r+.047,.836,BAND),(r+.439,.836,BAND),(r+.451,.856,GOLD,.86),
            (r+.486,.863,GOLD),(r+.503,.823,LINTEL),(r+.599,.828,LINTEL),
            (r+.632,.777,LINTEL,.76),(r+.685,.764,YELLOW),(r+.693,.532)],BAND,61)
    # Individual keystones above the ceramic trim.
    for j in range(23):
        a=pi*(j+.045)/23
        c=pi*(j+.961)/23
        shell(b,at,[(3.374,.638),(3.378,.744),(3.413,.787),(3.509,.787),(3.54,.738),(3.54,.633)],LINTEL,3,a,c)
    ext(b,REVEAL,[(-.147,6.214),(.144,6.214),(.207,6.901),(-.21,6.901)],.926,.29)
    for j in range(3):
        b.box((.0,6.574+j*.076,.938),(.268+j*.025,.035,.038),GOLD,.006,steps=1)
    return b


def crown():
    b=Part("Gable")
    for s in [-1,1]:
        for x,w,y0,y1,z,d in [
                (6.256,2.597,10.96,11.44,.233,.948),
                (4.257,1.417,10.829,12.181,.361,.832),
                (3.187,.886,10.878,12.539,.443,.777),
                (2.326,.923,10.871,12.926,.488,.826),
                (1.281,1.223,11.315,13.139,.658,.61),
                (.435,.882,11.944,13.44,.733,.649)]:
            p=V((x*s,(y0+y1)/2.,z))
            b.box(p,(w,y1-y0,d),YELLOW,.018)
            b.box((x*s,y1,z+.037),(w+.041,.109,d+.134),REVEAL,.012)
            b.box((x*s,y1+.088,z+.079),(w+.048,.083,d+.167),COPPER,.016)
            b.box((x*s,y1+.023,z+d*.5+.167),(w+.053,.061,.053),OCHRE,.014)
        for j in range(7):
            x=(1.87+.318*j)*s
            stop=12.903 if j<3 else 12.509 if j<5 else 12.227
            foot=7.626 if j>3 else 9.612
            if j<3:foot=9.874
            b.box((x,(stop+foot)*.5,.756),(.271,stop-foot,.273),LINTEL,.016)
            b.box((x,(stop+foot)*.5,.889),(.116,stop-foot,.087),REVEAL,.017)
        for j in range(2):
            x=(4.871+j*1.666)*s
            top=14.162+j*.43
            b.tube((x,11.021,.18),(x,top,.18),.037,TRUSS,9,.023)
            for y in [11.501,11.724,top-.066]:
                b.torus((x,y,.18),Y,.036,.012,GOLD,11,5)
            b.orb((x,top,.18),(.048,.051,.048),GOLD,12,7)
            line(b,[(x,top-.047,.18),(x+s*.011,(11.43+top)*.5,.249),(x,11.513,.22)],.005,'iron',5)
        for h,w,d,k in [(10.538,.101,.48,LINTEL),(10.662,.123,.619,REVEAL),
                        (10.834,.299,.56,YELLOW),(11.043,.08,.718,LINTEL),(11.117,.067,.841,COPPER)]:
            b.box((s*5.774,h,.554),(3.715,w,d),k,.016)
        # Ends of the spandrel where the station meets the adjoining house.
        b.box((s*7.511,5.562,-.243),(.328,11.104,1.586),YELLOW,.032)
        b.box((s*7.571,5.502,.347),(.316,10.981,.62),REVEAL,.032)
        b.box((s*7.538,.557,.346),(.479,1.149,.721),BASE,.026)
        b.box((s*7.467,11.152,.376),(.685,.243,.944),LINTEL,.021)
    b.box((.0,12.218,.427),(2.947,1.742,.913),YELLOW,.028)
    b.box((0.,13.297,.483),(3.481,.179,1.593),LINTEL,.021)
    b.box((0.,13.431,.49),(3.531,.141,1.663),COPPER,.023)
    apex=V((.0,13.933,.511))
    for j in range(4):
        corners=[V((s*1.773,13.48,.5+v*.85)) for s,v in [(1,1),(-1,1),(-1,-1),(1,-1)]]
        a=corners[j]
        c=corners[(j+1)%4]
        n=axis((a-c).cross(apex-c))
        if n.y<0:n=-n
        polygon(b,[a,c,apex],n,COPPER)
        for t in range(4):
            q=mix(a,c,t*.25)
            b.tube(q,apex,.016,OCHRE,6)
    bands(b,COPPER,Y,apex,[(-.191,.116),(-.029,.307),(.048,.235),(.163,.088),
              (.267,.144),(.38,.132),(.455,.079),(.642,.046),(1.618,.01)],18)
    b.orb(apex+Y*.331,(.178,.229,.178),GOLD,22,14)
    b.torus(apex+Y*.318,Y,.179,.012,COPPER,22,6)
    return b

def canopy():
    b=Part("Verandah")
    # Standing seams, drip edge, metal soffit and the two triangular braces.
    z0=.682
    z1=2.363
    r=spin(X,.214)
    c=V((0,7.618,(z0+z1)*.5))
    b.box(c,(8.951,.136,1.728),COPPER,.019,r)
    for i in range(27):
        x=(i-13)*.342
        p=c+X*x+r@(Y*.069)
        b.box(p,(.031,.066,1.728),OCHRE,.007,r,steps=1)
        if i%2==0:
            b.box(p-r@(Y*.182),(.096,.126,1.753),TRUSS,.012,r)
        if i==26:continue
        edge=c+X*(x+.171)+r@(Y*.071)
        b.box(edge,(.316,.013,1.687),COPPER,.004,r,steps=1)
    for s in [-1,1]:
        x=s*4.456
        b.box(c+X*x-r@(Y*.082),(.093,.195,1.741),COPPER,.017,r)
        p=V((x*.902,6.328,.826))
        b.box(p+Y*.55,(.206,1.383,.084),TRUSS,.013)
        for k in range(4):
            stud(b,p+Y*(.348*k)+Z*.047,Z,.036)
        beam(b,p,p+V((.0,1.013,1.334)),.1,.111,TRUSS,X)
        line(b,bezier(p+Y*.232,p+Y*1.163,p+Y*1.012+Z*1.074,13),.034,OCHRE,8)
        b.torus(p+Y*.839+Z*.278,X,.186,.033,TRUSS,19,6)
        b.box(p+Y*1.038+Z*.731,(.174,.143,1.594),TRUSS,.012)
    b.box((0.,7.313,z1),(9.033,.206,.143),COPPER,.022)
    b.box((0.,7.234,z1+.062),(9.049,.082,.062),OCHRE,.013)
    b.tube((-4.552,7.459,z1+.067),(4.552,7.459,z1+.067),.069,COPPER,16,bevel=.014)
    for j in range(16):
        x=(j-7.5)*.57
        b.torus((x,7.459,z1+.067),X,.073,.012,TRUSS,11,6)
    return b


def sign():
    b=Part("Nameplate")
    y=8.637
    h=.917
    depth=.183
    # A hand-drawn Didone inscription, cast in metal on standoffs.
    centres=[-2.292,-1.146,.0,1.146,2.292]
    for i,x in enumerate(centres):
        b.tube((x,y,.431),(x,y,.871),.036,TRUSS,7)
        for q in (-.268,.268):
            b.tube((x+q,y+.233,.484),(x+q,y+.233,.864),.031,TRUSS,7)
    def plate(x,path,rise=.0):
        ext(b,LEGEND,[(x+dx*h,y+dy*h) for dx,dy in path],1.031+rise,depth)
    def bar(x,px,py,width,height,layer=.0):
        b.box((x+px*h,y+py*h,.944+layer),(width*h,height*h,depth),LEGEND,.013)
    # Cyrillic Ze. Two asymmetric bowls built from offset elliptical arcs.
    x=centres[0]
    for k in [1,-1]:
        path=[]
        for t in range(28):
            a=mix(-pi*.51,pi*.82,t/27.)
            r=.41 if k<0 else .38
            path.append((-.084+r*cos(a),k*(.245+.273*sin(a))))
        for t in range(28):
            a=mix(pi*.804,-pi*.533,t/27.)
            r=.276 if k<0 else .251
            path.append((-.116+r*cos(a),k*(.259+.184*sin(a))))
        plate(x,path,k*.013)
        plate(x,[(-.423,k*.244),(-.389,k*.46),(-.319,k*.433),(-.319,k*.208)],k*.008)
    bar(x,-.107,-.003,.217,.092,.008)
    # A. Triangular counter, full slab serifs.
    x=centres[1]
    plate(x,[(-.459,-.464),(-.073,.507),(.012,.507),(-.33,-.461)])
    plate(x,[(-.132,.433),(-.04,.516),(.081,.516),(.467,-.462),(.229,-.483)])
    bar(x,-.023,-.148,.523,.088)
    for k in [-1,1]:
        bar(x,.381*k,-.444,.354,.086,.011)
    x=centres[2]
    bar(x,0.,.0,.206,.944)
    bar(x,.0,-.444,.552,.09,.007)
    bar(x,.0,.455,.956,.102,.008)
    for s in [-1,1]:plate(x,[(s*.478,.5),(s*.478,.195),(s*.409,.195),(s*.344,.416)],.015)
    # O. Off-axis oval with visibly thinner crown.
    x=centres[3]
    b.mat(LEGEND)
    ring=[]
    for j in range(61):
        a=tau*j/60
        d=X*cos(a)+Y*sin(a)
        outer=V((x,y,.0))+d*h*.528
        inner=V((x,y,.0))+V((h*.296*cos(a),h*.432*sin(a),.0))
        row=[]
        for v1,z,n in [(inner,.851,-d),(inner,1.028,-d),(inner+.018*d,1.049,Z),
                       (outer-.016*d,1.049,Z),(outer,1.032,d),(outer,.851,d),
                       (outer-.022*d,.833,-Z),(inner+.011*d,.833,-Z)]:
            row.append(b.vert(v1+Z*z,n,.268 if z>1.02 else .033))
        ring.append(row)
    b.connect(ring,True,False)
    x=centres[4]
    for s in [-1,1]:
        bar(x,s*.305,.0,.194,.946)
        for k in [-1,1]:
            bar(x,s*.305,k*.457,.424,.088,.006)
    bar(x,.0,.024,.611,.102,-.007)
    # Actual anchors must finish beneath the glyphs.
    for i,x in enumerate(centres):
        for k in [-1,1]:
            p=V((x+k*[.181,.311,.041,.323,.277][i],y-.179,.663))
            b.tube(p,p+Z*.193,.043,TRUSS,7)
    return b

def clock():
    b=Part("ClockCase")
    at=O
    # Drum, rain lip and the two concentric bronze beads.
    b.tube(-Z*.412,-Z*.016,1.375,TRUSS,64,bevel=.024)
    b.tube(-Z*.064,Z*.002,1.253,DIAL,72,bevel=.009)
    shell(b,at,[(1.208,-.081,TRUSS),(1.218,.061,GOLD),(1.227,.079,FASCIA,.922),
                (1.281,.071,OCHRE),(1.302,.104,GOLD),(1.333,.113,FASCIA,.971),
                (1.366,.091,FASCIA),(1.396,.033,COPPER),(1.41,-.09,COPPER),
                (1.384,-.11,FASCIA),(1.393,-.266,FASCIA),(1.423,-.279,COPPER),
                (1.445,-.311,COPPER,.751),(1.448,-.438)],FASCIA,80,.0,tau)
    for i in range(24):
        d=spin(Z,tau*(i+.5)/24)@Y
        stud(b,1.265*d+Z*.069,Z,.022,'brass',7)
    for j in range(60):
        d=spin(Z,tau*j/60)@Y
        r=1.145 if j%5==0 else 1.172
        length=.116 if j%5==0 else .063
        b.box(d*r+Z*.021,(.034 if j%5==0 else .014,length,.022),BLACK,.003,
              spin(Z,tau*j/60),steps=1)
    b.torus(.019*Z,Z,1.105,.007,FASCIA,72,5)
    b.tube(.003*Z,Z*.13,.098,FASCIA,21,bevel=.007)
    b.tube(.077*Z,Z*.162,.053,BLACK,18,bevel=.007)
    b.orb(.161*Z,(.048,.048,.024),GOLD,16,8)
    return b
def pointer(j):
    b=Part(["Hours","Minutes","Seconds"][j])
    h=[.741,1.039,1.147][j]
    k=[.096,.058,.018][j]
    z=.083+.028*j
    mat=BLACK if j!=2 else 'redsecond'
    shape=[(-.269,.433),(.112,.578),(.34,1.),(.644,.573),(.71,.431),(.928,.367),(1.,.017)]
    plate=[(k*width,h*t) for t,width in shape]+[(-k*width,h*t) for t,width in shape[::-1]]
    ext(b,mat,plate,z,.025)
    if j<2:
        b.box((0.,.416*h,z+.001),(k*.27,h*.649,.012),GOLD,.003)
    else:
        b.torus(Y*-.221+Z*(z-.009),Z,.068,.017,mat,18,6)
    return b

if __name__=="__main__":
    library('river_port',[arch,crown,canopy,sign,clock,lambda:pointer(0),lambda:pointer(1),lambda:pointer(2)],.391,32)
