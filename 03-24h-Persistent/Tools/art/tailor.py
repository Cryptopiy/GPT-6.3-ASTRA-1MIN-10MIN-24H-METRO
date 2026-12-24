"""Gussets, pockets, seamed yokes and leather harness on jacket 087."""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from stormcoat import *

def pocket(b,s,a0,a1,lower,upper,flap=False,skirt=True):
    b.on("skirt" if skirt else "body")
    b.mat(DUCK)
    n=22
    m=10 if flap else 22
    def point(u,v):
        # The gusset is box stitched to the coat. It expands under the
        # flap and pinches at the two bottom corners.
        corner=(max(.0,abs(u-.5)*2.-.774)/.226)**1.781
        edge=(sin(pi*u)*sin(pi*v))**.561
        lift=5.471+9.667*edge+3.173*sin(6.141*u+.711*v)
        y=mix(lower,upper,v)
        if flap:
            y+=(8.211*corner-2.433*sin(pi*u)-7.171*g(u,.32,.16))*(1.-v)
            lift=21.143-16.713*ease(.137,1.,v)+1.431*sin(13.*u+3.*v)
        else:
            y+=corner*13.486*(1.-v)
            lift+=7.117*v
        y-=u*(8.66 if s>0 else 4.)+1.371*cos(4.086*u+2.6*v)
        h=hem(s*mix(a0,a1,u),y)
        normal=axis((s*(.214+.5*u),.123,1.-.452*u))
        p=h+normal*lift
        return p,h,normal
    rows=[]
    for j in range(m+1):
        v=j/m
        row=[]
        for i in range(n+1):
            u=i/n
            p,h,normal=point(u,v)
            uv=(u*.486,1.-v*(upper-lower)*.0037)
            edge=max(g(u,0.,.09),g(u,1.,.09),g(v,.0,.117),g(v,1.,.117))
            row.append(b.stitch(p,uv,1.,.48*edge))
        rows.append(row)
    b.connect(rows,False,s<0.)
    # Continuous leather bindings of the bellows.
    def border(a=.0):
        inset=1.-a
        q=.271*a*22/m
        pairs=[(mix(a,inset,i/n),q) for i in range(n)]
        pairs+=[(inset,mix(q,1.-q,j/m)) for j in range(m)]
        pairs+=[(mix(inset,a,i/n),1.-q) for i in range(n)]
        pairs+=[(a,mix(1.-q,q,j/m)) for j in range(m+1)]
        return [point(*uv) for uv in pairs]
    path=border()
    b.mat(EDGE)
    rings=[]
    for i,(p,h,normal) in enumerate(path):
        start=p-normal*3.411 if flap and (i<n or i>2*n+m) else h-normal*1.717
        rings.append([b.stitch(start.lerp(p,t),(i*.021,t*.071),.639+t*.36,.257+t*.33) for t in (.0,.291,.83,1.)])
    b.connect(rings,False,s<0.)
    b.curve([p for p,h,x in path],1.661,EDGE,1)
    for t in ([.036] if flap else [.035,.064]):
        b.curve([p+x*.463 for p,h,x in border(t)],.677,CORD,1)
    if flap:
        for u in ([.113,.856] if skirt else [.5]):
            p,h,normal=point(u,.336)
            snappers(b,p,normal,5.63 if skirt else 4.551)

def breast_zip(b):
    def loc(t):
        a=.219+.84*t
        p=hem(-a,1308.-22.371*t+1.511*sin(4.471*t))
        n=axis((-.189-.448*t,.036,1.-.391*t))
        return p+2.326*n,n
    b.on("Thorax")
    profile=[(-11.,.0),(-9.,1.61),(-6.,1.777),(-5.41,.331),
             (5.41,.331),(6.,1.777),(9.,1.61),(11.,.0)]
    for i,mat in enumerate([EDGE,DUCK,EDGE,TAPE,EDGE,DUCK,EDGE]):
        b.mat(mat)
        strip=[]
        for j in range(33):
            t=j/32.
            p,n=loc(t)
            strip.append([b.stitch(p+Y*y+n*z,(t*.417,y*.0093),.979,.374) for y,z in profile[i:i+2]])
        b.connect(strip,False)
    for y,r,m in [(-8.14,.68,CORD),(-6.,1.267,EDGE),(8.14,.68,CORD),(6.,1.267,EDGE)]:
        path=[p+Y*y+n*2.761 for p,n in [loc(j/32.) for j in range(33)]]
        b.curve(path,r,m,1)
    for i in range(56):
        t=i/55.
        p,n=loc(t)
        d=axis(loc(t+.01)[0]-loc(t-.01)[0])
        s=1. if i%2 else -1.
        tooth(b,p+Y*s*2.863,-Y*s,d,n,.981)
    p,n=loc(.068)
    tab(b,p+3.73*n,axis(Y.cross(n)),Y,size=.906)


def beltpos(a,y,lift=.0):
    width=144.71+.063*abs(y)
    sag=4.731*sin(a+.591)+2.431*cos(2.*a)+1.771*sin(5.*a+.731)
    x=power(sin(a),.868)*(width+lift)
    z=power(cos(a),.873)*(108.11+lift+1.336*cos(3.*a))-11.21
    return V((x,BELT+y+sag,z))
def belt(b):
    b.on("Lumbar")
    b.mat(GRAIN)
    profile=[(-17.,-6.),(-20.,-4.1),(-20.71,-1.23),(-20.19,.0),(-18.85,1.),
        (-17.213,1.43),(-15.44,1.13),(-14.,.368),(-7.,.74),(.0,1.),
        (7.47,.73),(14.64,.33),(15.3,1.171),(17.471,1.711),(19.3,.73),
        (20.,-.63),(19.,-5.),(17.611,-6.431)]
    rows=[]
    for i in range(129):
        a=tau*i/128.
        row=[]
        for h,z in profile:
            p=beltpos(a,h,z)
            val=.746 if abs(h)>17. else .114
            row.append(b.stitch(p,(a*.449,h*.004),.973,val))
        rows.append(row)
    b.connect(rows,True,True)
    for h in [-15.,15.]:
        b.curve([beltpos(tau*i/128.,h,1.377) for i in range(129)],.416,RUST,1,5)
    for s in [-1,1]:
        count=9 if s==1 else 4
        for i in range(count):
            angle=s*(.216+i*.113)
            for h in [-7.336,7.336]:
                p=beltpos(angle,h,1.071)*.001
                n=axis((.59*sin(angle),.0,cos(angle)))
                b.torus(p,n,.00243,.00051,RUST,9,5,ao=.826)
                b.tube(p+n*.00013,p+n*.00048,.002296,TAPE,10,ao=.52)
    # Belt loops behind and in front of the side seams.
    for a0 in [-2.377,-1.473,-.54,.824,1.593,2.38]:
        rows=[]
        b.mat(GRAIN if abs(a0)<1.12 else DUCK)
        for i,(y,r) in enumerate([(-32.,-11.),(-26.,-3.),(-23.,3.),(-19.,5.44),
                                   (.0,6.),(17.,5.14),(22.,3.2),(25.,-3.),(33.,-9.)]):
            row=[]
            for j in range(7):
                a=a0+(j-3)*.0223
                p=beltpos(a,y,r+.54*sin(12.*a+.43*y))
                row.append(b.stitch(p,(j*.021,i*.033),.978,.71 if j in [0,6] else .142))
            rows.append(row)
        b.connect(rows,False)
        for dx in [-.062,.062]:
            b.curve([beltpos(a0+dx,y,r) for y,r in [(-27.,-3.),(-21.,4.7),(-14.,6.),(14.,6.),(21.,4.7),(27.,-3.)]],.861,RUST,2,5)
    p=beltpos(.0,.0,7.)*.001
    u=axis((1.,.026,-.036))
    v=axis((-.026,1.,.0))
    n=u.cross(v)
    outline(b,p,u,v,.0437,.049,.0063,.00344,BRASS,5,8)
    outline(b,p+Z*.00217,u,v,.04731,.0524,.0064,.001137,DULL,5,6)
    b.tube(p-u*.0193-v*.019,p-u*.0193+v*.019,.00437,DULL,14,bevel=.000447)
    for s in [-1,1]:
        h=s*.00733
        b.tube(p+v*h-u*.0218+n*.001,p+v*h+u*.021+n*.00421,.00151,BRASS,10,bevel=.00041)
        b.torus(p+v*h-u*.01914,v,.00451,.00163,BRASS,14,6)
    b.tube(p-v*.0218+u*.021,p+v*.0218+u*.021,.00416,DULL,14)
    b.tube(p-v*.01933+u*.021,p+v*.01933+u*.021,.00487,BRASS,14,bevel=.00076)


def radio(b):
    b.on("Radio")
    # Hard case clipped into a leather carrier, swinging about one loop.
    turn=spin(Y,-.652)@spin(Z,-.079)@spin(X,-.143)
    u=turn@X
    v=turn@Y
    n=u.cross(v)
    c=V((-127.,1082.,121.))*.001
    def at(x,y,z):
        return c+u*x*.001+v*y*.001+n*z*.001
    for s in [-1,1]:
        b.box(at(s*24.,27.,-35.),(.016,.083,.012),GRAIN,.002,turn,steps=1)
    rolled(b,c,u,v,.081,.139,.009,.054,TAPE,steps=4)
    rolled(b,c+n*.004,u,v,.089,.129,.011,.059,GRAIN,steps=4)
    outline(b,c+n*.033,u,v,.083,.124,.0086,.00216,RUST,4,7)
    outline(b,c+n*.03377,u,v,.077,.117,.0073,.00061,CORD,4,5)
    rolled(b,at(.0,24.,34.),u,v,.076,.084,.013,.008,RUST,steps=4)
    outline(b,at(.0,24.,38.),u,v,.074,.081,.012,.001211,GRAIN,3,7)
    outline(b,at(.0,24.,38.),u,v,.069,.076,.012,.000741,CORD,3,6)
    for i in range(-4,5):
        for j in range(-3,4):
            x=i*6.66+(j%2)*2.94-1.42
            y=j*6.614
            if (x/31.)**2+(y/23.)**2>1.:continue
            base=at(x,25.+y,38.)
            b.tube(base,base+n*.00074,.00232,TAPE,8,ao=.453)
            b.torus(base+n*.000791,n,.002413,.00034,GRAIN,8,4)
    b.box(at(.0,-34.,37.),(.019,.059,.0067),GRAIN,.002,turn)
    snappers(b,at(.0,-49.,41.)*1000.,n,6.553)
    for h in [-19.,51.]:
        b.box(at(.0,h,1.),(.097,.014,.017),RUST,.003,turn)
    for x in [-22.,2.]:
        b.tube(at(x,69.,1.),at(x,85.,1.),.00841,TAPE,14,bevel=.00127)
        b.tube(at(x,82.,1.),at(x,86.,1.),.008637,DULL,14,bevel=.00065)
    a=at(26.,69.,3.)
    t=axis(v+u*.068+n*.083)
    b.tube(a,a+t*.014,.00711,DULL,12,bevel=.0014)
    b.tube(a+t*.012,a+t*.108,.00461,TAPE,11,.00347,.00113)
    b.tube(a+t*.104,a+t*.211,.00247,PIN,11,.001418)
    b.tube(a+t*.132,a+t*.135,.00317,DULL,10)
    b.tube(a+t*.206,a+t*.218,.003114,TAPE,11,bevel=.00163)

def kit():
    b=Garment("CoatKit")
    for s,sd in SIDES:
        pocket(b,s,.218,1.116,917.,1064.)
        pocket(b,s,.192,1.137,1028.,1079.,True)
    pocket(b,1.,.317,1.192,1221.,1282.,True,False)
    breast_zip(b)
    belt(b)
    radio(b)
    return b
