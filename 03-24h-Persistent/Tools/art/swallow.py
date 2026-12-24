"""Launch 087, Lastochka. Riveted motor ferry, waterline at Y=0, bow +Z.
The starboard side is -X, and all sections of the boat use the same origin.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from river_port import *
SEA='petrol'
RED='waterband'
RUB='rubrail'
PALE='whitespar'
TIN='latch'
DARK='hullbare'
DECK='dockwood'
LAMP='lantern'
GOLD='sailingbrass'
BOLT='rivets'
GRAY='saltflake'
BLACK='smokestack'
PLATE='ferryname'
RUBBER='fender'
WEAVE='hawser'
TAR='hawk'
GLASS='portlight'
colors.update(dict(petrol='244446',waterband='ac3526',rubrail='232f2d',whitespar='eddfbb',
                   latch='776051',hullbare='403731',dockwood='78543a',lantern='ffd480',
                   sailingbrass='a5683b',rivets='845b3c',saltflake='938671',smokestack='201d1b',
                   ferryname='ffe7b0',fender='252427',hawser='9b7153',hawk='4e3627',portlight='a6783e'))
# Design stations. Coordinate is taken at the head of the frame. The stem
# and counter recede at the waterline and the gunwale turns back over a lip.
AFT=-8.133
BOW=8.723
BEAM=2.803
DECK_H=1.347
SECTIONS=[
    (AFT,.022,1.486),(-8.118,.611,1.486),(-8.061,1.367,1.486),(-7.924,1.876,1.481),
    (-7.631,2.273,1.463),(-7.339,2.467,1.427),(-6.819,2.651,1.388),
    (-6.036,2.749,1.356),(-5.147,2.792,DECK_H),(-4.449,BEAM,DECK_H),
    (2.021,BEAM,DECK_H),(3.291,2.767,1.358),(4.278,2.719,1.396),
    (5.236,2.595,1.498),(6.072,2.33,1.64),(6.753,1.976,1.786),
    (7.379,1.536,1.933),(7.816,1.148,2.039),(8.277,.643,2.153),
    (BOW,.022,2.261)]
def curve(z,which):
    # C1 monotone cubic, secants limited at the flat of the deck.
    i=0
    while i<len(SECTIONS)-2 and z>SECTIONS[i+1][0]:i+=1
    def sec(j):
        a,b=SECTIONS[j:j+2]
        return (b[which]-a[which])/(b[0]-a[0])
    def slope(j):
        if j==0:return sec(j)
        if j==len(SECTIONS)-1:return sec(j-1)
        w,r=sec(j-1),sec(j)
        return 2*w*r/(w+r) if w*r>0 else 0.
    a,b=SECTIONS[i:i+2]
    dz=b[0]-a[0]
    t=clamp((z-a[0])/dz,0.,1.)
    return mix(a[which],b[which],t*t*(3.-2*t))+t*(1.-t)*dz*((1-t)*slope(i)-t*slope(i+1))
def half(z):return curve(z,1)
def sheer(z):return curve(z,2)
def eased(a,c,x):
    f=clamp((x-a)/(c-a),0.,1.)
    return f*f*(3.-f*2.)
def skin(s,z,y,expand=.0):
    width=half(z)
    h=sheer(z)
    rake=eased(2.77,BOW,z)*.348-eased(-4.17,AFT,z)*.177
    depth=h-y
    tumble=.0232*depth+eased(.17,-1.272,y)*.289
    tumble+=eased(3.21,BOW,z)*.056*depth
    return V((s*(width*(1.-tumble)+expand),y,z-rake*depth))
def normal(s,z,y):
    a=skin(s,z+.003,y)-skin(s,z-.003,y)
    v=skin(s,z,y+.008)-skin(s,z,y-.008)
    return axis(v.cross(a))*s
def rim(s,z,off=0.,dh=0.):
    return V((s*(half(z)+off),sheer(z)+dh,z))
def samples(lo=AFT,hi=BOW,d=.239):
    # Keep the more closely spaced stations at each end of the launch.
    keys=[lo]+[z for z,w,h in SECTIONS if lo<z<hi]+[hi]
    result=[lo]
    for a,c in zip(keys,keys[1:]):
        n=max(1 if abs(a-c)<.287 else 2,math.ceil((c-a)/d))
        if a< -7.8:n=max(n,4)
        result.extend(mix(a,c,i/n) for i in range(1,n+1))
    return result

def panel(b,k,coords,ys,at,normal_hint,details=lambda x,y:(.0,1.)):
    b.mat(k)
    rings=[]
    for v in ys:
        row=[]
        for u in coords:
            edge,ao=details(u,v)
            row.append(b.vert(at(u,v),None,edge,ao))
        rings.append(row)
    u=coords[len(coords)//2];v=ys[len(ys)//2-1]
    d=(at(u+.003,v)-at(u,v)).cross(at(u,v+.003)-at(u,v))
    b.connect(rings,False,d.dot(normal_hint)<0.)

def hull():
    b=Part("SwallowHull")
    zs=samples(d=.185)
    for s in [-1,1]:
        for color,lo,hi in [(RUB,-1.273,-.193),(RED,-.193,.218),(SEA,.218,1.)]:
            def point(z,t):
                y=mix(lo,sheer(z) if hi==1. else hi,t)
                return skin(s,z,y)
            panel(b,color,zs,[i/9 for i in range(10)],point,X*s,
                  lambda z,v:(.21 if v>.998 else .0,.883+.104*sin(pi*v)))
        # Cover the end of the return with a rolled upper rail.
        line(b,[rim(s,z,.011,.002) for z in zs],.071,RUB,14)
        line(b,[rim(s,z,.043,.03) for z in zs],.036,SEA,10)
        line(b,[rim(s,z,.006,-.084) for z in zs],.014,DARK,8)
        line(b,[skin(s,z,.194,.001) for z in zs],.014,BOLT,7)
        # A long doubler just below the lettering, a second one over the antifouling.
        for f in [.138,.631]:
            def point(z,h):
                return skin(s,z,.219+(sheer(z)-.219)*f+h,.012)
            panel(b,SEA,zs,[-.021,.021],point,X*s,lambda z,v:(.33,1.))
            line(b,[point(z,.021) for z in zs],.007,DARK,6)
    for z,side in [(AFT,-1),(BOW,1)]:
        path=[skin(1,z,mix(-1.27,sheer(z),i/12)) for i in range(13)]
        line(b,[p-X*p.x for p in path],.045,RUB,12,caps=True)
        if z>0:
            b.tube(path[-1]-X*.037,path[-1]+X*.008,.061,SEA,18,bevel=.014)
    panel(b,DECK,zs,[-1.,-.8,.0,.8,1.],lambda z,s:V((s*half(z),sheer(z),z)),Y)
    panel(b,RUB,zs,[-1.,-.85,.0,.85,1.],lambda z,s:skin(s,z,-1.273),-Y)
    for s in [-1,1]:
        for off in [.207,.408,.622,.81,1.024,1.217,1.434,1.622,1.811,2.,2.214,2.43,2.665]:
            keys=[z for z in zs if half(z)>off+.042 and (abs(z)>4. or off>2.112 or z<-6.)]
            front=[z for z in keys if z>0.]
            back=[z for z in keys if z<=0.]
            for values in ([keys] if off>2.112 else [back,front]):
                if len(values)>1:line(b,[V((off*s,sheer(z)+.0002,z)) for z in values],.0042,TAR,5)
    return b

def riveted():
    b=Part("SwallowRivets")
    for s in [-1,1]:
        def rivet(z,y,special):
            p=skin(s,z,y)
            n=normal(s,z,y)
            k=choice([SEA,BOLT,BOLT,SEA,DARK])
            b.tube(p+n*(.004 if special else -.005),p+n*(.026 if special else .013),.014,k,7,.009,ao=.873)
        for f in [.138,.631]:
            z=-7.862
            while z<BOW-.08:
                rivet(z,.219+(sheer(z)-.219)*f,True)
                z+=.115/(1.+.451*eased(6.,BOW,z))
        for z in [-6.79,-4.76,-2.62,-.13,2.32,4.369,6.237,8.392]:
            lo=.209
            hi=sheer(z)-.021
            line(b,[skin(s,z,mix(lo,hi,t/5),.004) for t in range(6)],.0078,DARK,6)
            y=.247
            while y<hi-.035:
                if y<.22+(sheer(z)-.22)*.632 or z<4.4:rivet(z+.031,y,False)
                y+=.103
    return b

class RenderPlate(Part):
    def __init__(self,name):
        super().__init__(name)
        self.uv=[]
    def create(self):
        obj=super().create()
        m=obj.data
        uv=m.uv_layers.new(name="Print")
        for loop in m.loops:
            uv.data[loop.index].uv=self.uv[loop.vertex_index]
        return obj

def letters():
    b=RenderPlate('SwallowName')
    b.mat(PLATE)
    for s in [-1,1]:
        rows=[]
        for i in range(5):
            row=[]
            for j in range(41):
                u=j/40.
                v=i/4.
                # Follow the plated sheer of the bow.
                z=mix(5.156,8.172,u)
                h=sheer(z)
                y=mix(h-(h-.222)*.314,h-.121,v)
                pos=skin(s,z,y,.018)
                row.append(b.vert(pos,normal(s,z,y)))
                b.uv.append((u if s<0 else 1.-u,v))
            rows.append(row)
        b.connect(rows,False,s>0)
    return b


def brass(b,c,n,w=.017):
    b.tube(c-n*.005,c+n*w,w*1.27,BOLT,11,w*.954,bevel=.004)
    b.tube(c+n*w*.812,c+n*w*1.523,w*.741,GOLD,7,bevel=w*.16)

def ports():
    b=Part("SwallowSides")
    for s in [-1,1]:
        for j,z in enumerate([2.938,3.911,4.958,5.935]):
            h=.217+(sheer(z)-.217)*.384
            n=normal(s,z,h)
            c=skin(s,z,h)+n*.003
            u,v=perps(n,Y)
            bands(b,RUB,n,c,[(-.037,.156),(-.003,.161,.37),(.013,.151,.67),(.016,.137,.42),
                             (.023,.124,.741),(.021,.116)],32)
            b.tube(c,c+n*.021,.134,GLASS,28)
            b.torus(c+n*.017,n,.119,.013,GOLD,32,8)
            b.torus(c+n*.024,n,.102,.008,DARK,32,7)
            for i in range(10):
                a=tau*i/10
                brass(b,c+(u*cos(a)+v*sin(a))*.14+n*.011,n,.007)
        for z in [7.594]:
            n=normal(s,z,1.037)
            u=axis(Y.cross(n));v=n.cross(u)
            c=skin(s,z,1.037)+n*.031
            # Recessed hawse pipe, flukes drawn up against the hull.
            rolled(b,c,u,v,.597,.422,.116,.087,DARK)
            outline(b,c+n*.04,u,v,.557,.387,.11,.016,BOLT)
            rolled(b,c+n*.044,u,v,.497,.315,.104,.003,BLACK)
            p=c+n*.037
            a=p+v*.097
            b.tube(a-n*.017,a+n*.11,.091,BOLT,18,bevel=.018)
            b.torus(a+n*.091,n,.088,.016,DARK,18,7)
            b.tube(a+n*.083,a+n*.109,.062,RUB,14)
            end=p+n*.157-v*.157
            b.tube(a+n*.105,end,.044,DARK,14,.061,bevel=.011)
            b.tube(end-u*.091,end+u*.091,.068,BOLT,10,bevel=.014)
            for t in [-1,1]:
                arm=end+u*.262*t+v*.042
                d=arm+u*.082*t+v*.19-n*.095
                b.tube(end,arm,.049,BOLT,12,.039)
                b.sweep([(arm-v*.041,.031,.023),(arm,.055,.029),(arm.lerp(d,.46),.064,.041),(d,.015,.017)],
                        DARK,9,u)
                for k in [-1,1]:
                    brass(b,p+u*.225*t+v*.159*k,n)
    return b

def bumper():
    b=Part("FenderRing")
    # Old worn-out van tyres in cross section about X. Some have the
    # original chevrons, smoothed with use at the contact patch.
    bands(b,RUBBER,X,O,[(-.102,.242,.1,.414),(-.119,.242,.38),
            (-.13,.263,.431),(-.119,.276,.089),(-.117,.304),(-.118,.323),
            (-.122,.336),(-.116,.38),(-.108,.412,.153),(-.092,.433,.196),
            (-.081,.438,.23),(.081,.438,.23),(.092,.433,.24),(.108,.412,.12),
            (.116,.38),(.121,.336),(.114,.27),(.13,.25,.23),
            (.12,.242,.28),(.103,.242,.11,.427),(-.102,.242,.1,.414)],44)
    for s in [-1,1]:
        for r in [.296,.367]:
            b.torus(X*.118*s,X,r,.003,RUBBER,44,5)
    for j in range(37):
        a=tau*j/37
        n=spin(X,a)@Y
        v=X.cross(n)
        for s in [-1,1]:
            pos=n*.439+X*s*.049
            rot=spin(X,a)@spin(Y,s*.341)
            b.box(pos,(.097,.012,.043),RUBBER,.003,rot,steps=1)
    return b

def lugs():
    b=Part("Tethers")
    for s in [-1,1]:
        for i,z in enumerate(FENDERS):
            h=sheer(z)
            rise=height_of_tyre(i)
            t=V((s*(half(z)+.14),rise,z))
            p=V((s*min(half(z)-.314,2.234),h+.21,z-.129))
            d=X*s
            b.tube(p-d*.145,p+d*.067,.126,SEA,18,.089,bevel=.019)
            b.torus(p+d*.099,Z,.072,.022,BOLT,18,6)
            for g in [-1,1]:
                start=p+d*.103+Z*.022*g
                go=t+Z*.024*g
                pts=[start,V((s*(half(z)-.128),h+.148,z-.032)),V((s*(half(z)+.122),h+.047,z+.03)),
                     go+Y*.402+d*.149,go+Y*.274+d*.163,go+Y*.196,go+Y*.207-d*.172,
                     go+Y*.399-d*.14,start]
                cord=rounded_line(pts,.089,4)
                b.path(cord,.024,WEAVE,7)
            for j in range(4):
                b.torus(t+Y*.37+d*.134,Y,.039,.006,TAR,14,6)
        start=V((s*2.39,DECK_H+.21,FENDERS[3]-.129))
        path=[start,V((s*2.76,DECK_H+.093,FENDERS[3]+.05))]
        for i in range(13):
            t=i/12
            z=mix(2.844,4.613,t)
            path.append(skin(s,z,sheer(z)+.01-.44*sin(t*pi),.108))
        path.extend([rim(s,4.69,.035,.112),rim(s,4.81,-.32,.206)])
        b.path(rounded_line(path,.08,4),.037,WEAVE,11)
    return b

FENDERS=[-6.397,-3.537,-.584,2.696]
def height_of_tyre(i):return [.799,.757,.837,.781][i]

def steps_and_rails():
    b=Part("SwallowRails")
    for s in [-1,1]:
        for front in [False,True]:
            lo=4.591 if front else AFT
            hi=BOW if front else -6.187
            loop=samples(lo,hi,.175)
            def place(z,h):
                return V((s*max(.0,half(z)-.093+.017*h),sheer(z)+h,z))
            for h in [.352,.636,.947]:
                line(b,[place(z,h) for z in loop],.031 if h>.92 else .018,PALE,11)
            for z in ([4.592,5.363,6.369,7.194,7.885,8.448] if front else [-8.11,-7.915,-7.343,-6.343]):
                a=place(z,.014)
                c=place(z,.952)
                b.tube(a,c,.024,PALE,14,bevel=.004)
                b.tube(a-Y*.014,a+Y*.127,.037,SEA,11,.032,bevel=.008)
                for h in [.352,.636,.944]:
                    b.tube(place(z,h-.041),place(z,h+.036),.032,GRAY,10,bevel=.004)
            if s==1:
                z=hi if front else lo
                b.tube(place(z,.021),place(z,.96),.037,PALE,12,bevel=.009)
        # Clear passage beside the aft boarding door. Lower removable chain.
        for z in [-6.027,-4.268,4.618]:
            a=rim(s,z,-.139,.0)
            b.tube(a-Y*.018,a+Y*.269,.039,SEA,9)
            b.torus(a+Y*.253,X,.041,.013,BOLT,18,6)
        for z in [5.013,7.339,-6.938]:
            x=half(z)-.39
            q=V((s*x,sheer(z)+.023,z))
            b.box(q,(.269,.059,.641),SEA,.021)
            for dz in [-.159,.159]:
                end=q+Z*dz
                b.tube(end,end+Y*.211,.073,RUB,16,.077,bevel=.011)
                b.tube(end+Y*.178,end+Y*.226,.103,DARK,14,bevel=.016)
                b.torus(end+Y*.057,Y,.073,.012,GRAY,16,6)
    return b

if __name__=="__main__":
    library("swallow",[hull,riveted,letters,ports,bumper,lugs,steps_and_rails],.376,26)
