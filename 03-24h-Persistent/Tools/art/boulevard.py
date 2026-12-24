"""Swan-neck lamps and trolley line fittings for Zaton's old river terminal."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from patterns import *
colors.update(dict(striped='d7c6a9',tarblack='23282a',pedestal='847c6f',opal='708889',porcelain='c9b796',zincstrap='9f937c',petrol='547575'))
def cover(b,c,profile,key,n=24,ribs=0):
    """Turned oval shell, Y axis. Rows run from bottom to top on the outside."""
    b.mat(key)
    rings=[]
    for i,(dy,rx,rz,rim) in enumerate(profile):
        ring=[]
        for j in range(n):
            t=tau*j/n
            bump=1.+(.016*sin(t*ribs) if ribs else .0)
            q=c+V((rx*cos(t)*bump,dy,-rz*sin(t)*bump))
            ring.append(b.vert(q,None,rim))
        rings.append(ring)
    b.connect(rings)
def insulator(b,p,d,sz=1.):
    def height(y):return p+d*(y*sz)
    b.tube(height(.0),height(.194),.021*sz,'edgeiron',7)
    b.tube(height(.017),height(.173),.041*sz,'porcelain',10)
    for j in range(3):
        q=height(.025+j*.044)
        b.tube(q,q+d*(.029*sz),.066*sz,'porcelain',12,.041*sz,bevel=.004)
    b.tube(height(.145),height(.167),.058*sz,'porcelain',12,bevel=.004)
    b.tube(height(.187),height(.202),.035*sz,'nut',8,.027*sz)

def lamp_post():
    b=Part('Pole')
    # Slight taper, eight facets, three bands of hand-applied limewash.
    def radius(y):return .167-.0127*y
    for lo,hi,k in [(-.36,.448,'tarblack'),(.444,1.067,'striped'),(1.065,1.342,'tarblack'),(1.34,2.214,'striped'),(2.21,6.182,'pedestal')]:
        b.tube(Y*lo,Y*hi,radius(lo),k,10,radius(hi),phase=pi*.1)
    b.tube(Y*(-.208),Y*.211,.225,'pedestal',12,.204,bevel=.017)
    for h in [.201,2.197,4.995,5.673,5.906,6.139]:
        b.tube(Y*(h-.034),Y*(h+.034),radius(h)+.009,'edgeiron',12,bevel=.004)
    b.tube(Y*5.786,Y*6.225,.097,'zincstrap',12,.094)
    b.tube(Y*6.195,Y*6.248,.103,'nut',12,.097,bevel=.011)
    for y in [5.733,6.08]:
        b.tube(Y*y-X*.126,Y*y+X*.126,.014,'edgeiron',8)
        stud(b,Y*y+X*.123,X,.024)
    # Arm bends continuously into the enamel reflector, with a second brace.
    curve=[(0,6.17,0),(0,6.309,0)]+bezier((.0,6.323,0),(.0,6.695,0),(.446,6.718,0),10)
    curve+=bezier((.446,6.718,0),(1.382,6.808,0),(2.395,6.769,0),8)[1:]
    curve+=bezier((2.395,6.769,0),(2.534,6.768,0),(2.534,6.639,0),5)[1:]+[V((2.534,6.523,0))]
    b.path(curve,.046,'zincstrap',12,Z)
    curve=bezier((.056,5.611,0),(.466,6.636,0),(1.651,6.732,0),16)
    b.path(curve,.025,'edgeiron',8,Z)
    for x,y in [(1.52,6.765),(.417,6.713)]:
        b.tube((x-.062,y,0),(x+.062,y+.004,0),.058,'edgeiron',12)
        b.box((x,y-.068,0),(.031,.153,.049),'nut',.005,steps=1)
    b.tube((2.534,6.551,0),(2.534,6.645,0),.064,'iron',12,.056,bevel=.009)
    b.tube((2.534,6.482,0),(2.534,6.571,0),.139,'galvanized',16,.089,bevel=.009)
    # Service and anchor eyes.
    for h in [5.919,5.197]:
        b.box((.0,h-.042,.0),(.194,.079,.593),'iron',.007,steps=1)
        for k in (-1,1):
            p=V((.0,h,.234*k))
            insulator(b,p,Y,.818)
    b.torus((.132,5.651,.0),Z,.068,.015,'nut',12,6)
    return b

def equipment():
    b=Part('CutOut')
    # Porcelain fuse box strapped to the post at eye level.
    for y in [1.046,1.532]:
        b.tube(Y*(y-.025),Y*(y+.025),.177-.0127*y,'edgeiron',14,bevel=.002)
        b.box((0,y,.143),(.194,.066,.056),'zincstrap',.003,steps=1)
    p=V((0,1.292,.239))
    rolled(b,p,X,Y,.316,.506,.031,.168,'petrol',steps=3)
    rolled(b,p+Z*.102,X,Y,.339,.529,.033,.046,'galvanized',steps=3)
    pressed(b,p,X,Y,.301,.479,.022,[(.0,.13,.0),(-.003,.136,.66),(-.006,.137,.93),(-.009,.131,.21),(-.012,.126,.15)],'petrol',steps=3)
    for x in [-.129,.129]:
        for y in [-.221,.221]:
            stud(b,p+X*x+Y*y+Z*.126,Z,.011)
    for s in (-1,1):
        a=p+X*(s*.081)-Y*.234
        insulator(b,a,-Y,.712)
        q=a-Y*.142
        path=[q,q-Y*.038,q-Y*.103-Z*.019,q-Y*.128-Z*.098,q-Y*.096-Z*.157]
        if s==1:
            path.extend([V((.178,.763,.0)),(.181,.635,0),(.188,.22,0),(.223,.144,.0),(.233,-.041,.0)])
        else:
            path.extend([V((-.144,.834,.0)),(-.166,.915,0),(-.174,1.146,0),(-.166,1.411,0),(-.151,2.22,0),(-.121,4.984,0),(-.116,5.512,0),(-.084,5.602,0),(-.079,5.693,.0)])
        b.path(rounded_line(path,.069,3),.015,'rubber',8)
    for y in [1.129,1.45]:
        b.tube((-.158,y-.053,.325),(-.158,y+.053,.325),.023,'edgeiron',10,bevel=.006)
    p=V((.135,1.308,.371))
    b.box(p,(.04,.061,.021),'edgeiron',.003,steps=1)
    b.tube(p+Z*.003,p+Z*.037,.016,'nut',8,.014,bevel=.004)
    b.box(p+Z*.037,(.008,.018,.002),'pureblack')
    # Identification plate.
    b.box((.0,1.902,.145),(.292,.149,.019),'tarblack',.006)
    for x in (-.123,.123):
        stud(b,V((x,1.902,.155)),Z,.01)
    return b

def canopy():
    b=Part('Reflector')
    profile=[(-.008,.423,.204,.12),(-.003,.429,.209,.68),(.009,.428,.21,.71),(.019,.419,.197,.26),
             (.069,.391,.183,.09),(.114,.334,.171,.0),(.15,.256,.144,.022),(.167,.195,.121,.02),(.176,.112,.082,.0),(.182,.0005,.0005,.0)]
    cover(b,O,profile,'petrol',36)
    cover(b,O,[(.15,.001,.001,.0),(.137,.194,.12,.15),(.099,.303,.146,.11),(.071,.353,.164,.25),(.003,.394,.174,.61),(-.009,.423,.205,.41)],'zincstrap',36)
    cover(b,O,[(-.028,.393,.181,.22),(-.017,.421,.199,.27),(-.005,.424,.202,.77),(.004,.411,.195,.48)],'edgeiron',36)
    b.tube((.0,.129,.0),(.0,.196,.0),.112,'iron',16,.094,bevel=.007)
    b.tube((-.315,.041,.0),(-.143,.041,.0),.069,'porcelain',14)
    b.tube((-.153,.041,.0),(-.108,.041,.0),.052,'nut',12)
    b.tube((-.111,.041,.0),(.136,.041,.0),.021,'iron',7)
    for x in (-.296,0,.296):
        for s in (-1,1):
            r=math.sqrt(1.-(x/.42)**2)*.2
            pt=V((x,-.007,r*s))
            b.box(pt,(.036,.068,.038),'nut',.005,steps=1)
            b.tube(pt-X*.027-Y*.017,pt+X*.027-Y*.017,.013,'edgeiron',7)
    return b

def lens():
    b=Part('Diffuser')
    cover(b,O,[(-.146,.001,.001,.0),(-.144,.092,.049,.01),(-.136,.174,.084,.013),(-.119,.247,.111,.16),(-.095,.314,.144,.21),(-.062,.364,.166,.251),(-.031,.382,.174,.16),(.003,.386,.175,.1)],'opal',72,18)
    return b


def shoe():
    b=Part('Hanger')
    # The upper transverse wire passes through the idler at the origin.
    b.tube(-X*.129,X*.129,.031,'edgeiron',10,.029)
    for x in [-.107,.107]:
        b.tube(X*(x-.013),X*(x+.013),.045,'nut',8,.043)
    insulator(b,-Y*.011,-Y,.963)
    for s in (-1,1):
        a=V((.0,-.191,.0))
        c=V((.0,-.253,s*.106))
        b.tube(a,c,.016,'iron',7)
        b.tube(c,c-Y*.054,.019,'nut',8)
    b.box((0,-.285,.0),(.037,.045,.36),'copper',.012,steps=1)
    return b
def stay():
    b=Part('Eye')
    b.box((.0,.0,-.004),(.236,.326,.032),'edgeiron',.016,steps=1)
    for x in [-.082,.082]:
        for y in [-.124,.124]:stud(b,V((x,y,.013)),Z,.019)
    b.torus((0,.0,.074),Y,.068,.015,'nut',16,6)
    return b
def terminal():
    b=Part('Strain')
    insulator(b,Y*(-.096),Y,1.)
    for s in (-1,1):
        b.torus((.0,.134*s,.0),Z,.036,.01,'iron',12,6)
    return b
def tether():
    b=Part('Harness')
    # The crossing stays low beneath the steam bridge.
    b.box((.0,.0,.0),(.089,.043,.981),'edgeiron',.008,steps=1)
    for s in (-1,1):
        a=V((.0,.0,s*.381))
        b.tube(a,a+Y*.151,.02,'zincstrap',8)
        stud(b,a-Y*.023,-Y,.031)
    insulator(b,-Y*.017,-Y,1.151)
    b.tube((0,-.249,-.164),(0,-.249,.164),.023,'copper',9)
    return b
if __name__=="__main__":
    library('boulevard',[lamp_post,equipment,canopy,lens,shoe,stay,terminal,tether],.137,24)
