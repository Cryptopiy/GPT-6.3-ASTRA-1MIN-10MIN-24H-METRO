"""Panel sleeves, gathered elbows, storm cuffs, shoulder straps and insignia."""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from stormcoat import *

# Distance along the sleeve and centreline of successive pattern sections,
# then two widths across the upper arm or radius.
SLEEVE=[
    (0.,141.,1432.,-17.,12.,31.),(8.,154.,1430.,-16.,26.,56.),
    (20.,164.,1425.,-16.,39.,68.),(35.,170.,1413.,-17.,48.,73.3),
    (53.,174.,1397.,-17.,53.36,74.59),(74.,178.,1376.,-19.,56.38,74.14),
    (106.,183.,1346.,-21.,57.17,71.33),(147.,191.,1308.,-24.,58.61,65.53),
    (189.,201.,1268.,-32.,58.63,63.96),(224.,209.,1233.,-38.,57.84,62.71),
    (255.,219.,1203.,-43.,55.16,60.88),(284.,229.,1174.,-49.,56.17,58.74),
    (303.,237.,1156.,-49.,59.77,60.13),(329.,245.,1131.,-48.,56.3,61.92),
    (346.,249.,1115.,-46.,54.77,60.882),(361.,249.,1101.,-41.,54.69,58.92),
    (377.,251.,1086.,-34.,57.56,59.67),(401.,254.,1064.,-24.,54.79,58.4),
    (421.,257.,1046.,-14.,55.,56.711),(446.,261.,1024.,-4.,55.17,57.4),
    (467.,266.,1006.,5.,58.17,59.44),(488.,269.,988.,13.,54.82,57.12),
    (503.,271.,974.,19.,52.14,54.1),(518.,273.,960.,25.,50.29,53.42)]
@lru_cache(maxsize=16384)
def sleeve_key(d):
    return tuple(hermite(SLEEVE,d,i) for i in range(1,6))
@lru_cache(maxsize=16384)
def axis_key(d):
    a=V(sleeve_key(max(.0,d-8.))[:3])
    p=V(sleeve_key(d)[:3])
    c=V(sleeve_key(min(518.,d+8.))[:3])
    direct=axis(c-a)
    u=axis(direct.cross(-Z))
    v=axis(direct.cross(u))
    return p,direct,u,v
def sleeve_point(s,a,d,lift=.0):
    p,ax,u,v=axis_key(d)
    co=cos(a);si=sin(a)
    w,r=sleeve_key(d)[3:]
    warp=.037*sin(a*3.+d*.019)+.029*cos(a*6.-d*.033)
    ripple=1.177*sin(a*9.+.013*d)+.873*cos(5.*a-.041*d)
    accent=ease(37.,107.,d)
    inside=1.-ease(-1.,1.,co)
    field=accent*ripple+.311*aperiodic(a,d+s*173.)
    # Bent elbow creates oblique bunched folds in addition to the volume
    # at the two pressure points. Creases continue through the piped seam.
    for i,(l,h,breadth,slope) in enumerate([(212.,-4.,14.,21.),(268.,6.,20.,18.),
            (301.,6.5,17.,-13.),(339.,-6.,16.,12.),(372.,7.14,15.,-16.),
            (411.,5.161,17.4,11.),(457.,8.81,15.77,18.),(479.,4.89,11.44,-7.)]):
        y=d-l+slope*sin(a+i*1.41)+4.691*cos(3.*a-.763*i)+s*4.339
        mask=.63+.33*sin(a*2.-.871*i)+.147*inside
        field+=h*crease(y,breadth)*mask
    field+=accent*inside*3.1*crease(d-87.-32.*si,17.)
    field+=lift
    p=p+u*(co*(field+w*(1.+warp)))+v*(si*(field+r*(1.+warp)))
    return V((s*p.x,p.y,p.z))


def sleeve(b,s,sd):
    b.on("sleeve"+sd)
    b.mat(DUCK)
    rows=[]
    for i in range(81):
        d=518.*i/80.
        row=[]
        for j in range(49):
            a=tau*j/48.
            p=sleeve_point(s,a,d)
            uv=(a*.221,d/283.)
            wear=.29*g(d,342.,58.)*g(sin(a),-.4,.83)+.39*g(d,475.,24.)
            wear+=.126*sin(a*7.+.018*d)+.12*g(d,24.,47.)
            row.append(b.stitch(p,uv,1.,wear,.517))
        rows.append(row)
    b.connect(rows,False,s<0.)
    b.face(*(rows[0][:-1] if s<0. else rows[0][:-1][::-1]))
    for loc in [.311,2.78]:
        for da,mask,k in [(.0,1.671,EDGE),(.084,.671,CORD),(-.084,.581,CORD)]:
            if k==CORD and loc>2.:continue
            pts=[sleeve_point(s,loc+da,mix(18.,492.,j/72.),.216) for j in range(73)]
            b.curve(pts,mask,k,1)
    for d,r,m in [(31.,1.72,EDGE),(36.,.867,CORD)]:
        path=[sleeve_point(s,tau*j/56.,d,.643) for j in range(57)]
        b.curve(path,r,m,1)
    cuff(b,s,sd)
def cuff(b,s,sd):
    # Rolled cuff and two-tone wrist ribbing. Free lower fold projects
    # over the skin and moves with the pronation of the forearm.
    w=JOINT["Wrist"+sd]
    e=JOINT["Elbow"+sd]
    a=axis(w-e)
    u=axis(a.cross(-Z))
    v=axis(a.cross(u))
    def ring_position(h,r,t):
        centre=w-a*h
        z=r*(1.+.037*cos(4.*t+h*.019)+.021*sin(7.*t+.061*h+s))
        return centre+u*(z*cos(t))+v*((z+1.93)*sin(t))+a*(2.661*sin(2.*t-.037*h)+1.2*sin(7.*t+.019*h))
    rings=[]
    for i,(h,r,mat) in enumerate([(81.,42.,DUCK),(93.,53.,DUCK),(97.,57.,EDGE),(96.,60.,EDGE),
            (93.,61.,DUCK),(83.,61.49,DUCK),(69.,60.,DUCK),(60.,59.117,DUCK),(55.,57.74,EDGE),
            (53.,55.16,EDGE),(54.,51.14,EDGE),(57.,49.,FUR),(68.,47.61,FUR),(80.,43.,FUR)]):
        row=[]
        b.mat(mat)
        for j in range(49):
            t=tau*j/48.
            p=ring_position(h,r,t)
            row.append(b.stitch(p,(t*.212,h*.004),.973,.47 if i in (3,4,8,9) else .237))
        if rings:b.connect([rings[-1],row],False)
        rings.append(row)
    for h,radius,rad,mat in [(89.,61.53,.712,CORD),(59.17,59.41,.671,CORD),(56.,58.9,1.231,EDGE)]:
        b.curve([ring_position(h,radius,tau*k/56.) for k in range(57)],rad,mat,1)
    rings=[]
    for h,rx,mat in [(79.,45.,WARM),(63.,46.71,WARM),(52.,43.432,WARM),(49.,43.43,DARK),
            (41.,41.72,LIGHT),(32.,39.66,DARK),(28.,38.,WARM),(26.53,34.43,WARM),
            (28.61,30.,WARM),(40.,28.,WARM)]:
        b.mat(mat)
        row=[]
        for j in range(73):
            t=tau*j/72.
            p=ring_position(h,rx+1.03*cos(t*24.),t)
            row.append(b.stitch(p,(t*1.27,h*.027),.96,.237))
        if rings:b.connect([rings[-1],row],False)
        rings.append(row)


def strap(b,s,sd):
    b.on("Collar"+sd)
    # Continuous shoulder yoke bridges the raglan under the epaulette.
    values=[(62.,1407.,-4.,47.,72.),(89.,1404.,-7.,46.,74.33),
        (118.,1407.,-7.,48.,76.),(139.,1405.,-8.,47.,73.4),
        (161.,1406.,-9.,44.23,69.),(177.,1404.,-10.,33.4,64.),
        (193.,1398.,-13.,26.71,51.),(204.,1392.,-17.,12.14,36.4)]
    b.mat(DUCK)
    rings=[]
    for i in range(25):
        x=mix(62.,204.,i/24.)
        h,z,r,w=[hermite(values,x,k) for k in range(1,5)]
        row=[]
        for j in range(33):
            a=tau*j/32.
            edge=1.1*cos(7.*a+.073*x)+.791*cos(4.*a-.17*x)
            p=V((s*x,h+power(cos(a),.886)*(r+edge),z+sin(a)*(w+edge)))
            row.append(b.stitch(p,(x*.00374,a*.211),.968,.173))
        rings.append(row)
    b.connect(rings,False,s<0.)
    b.on("sleeve"+sd)
    centre=curve([(101.,1448.,-6.),(126.,1454.,-7.),(151.,1457.,-8.),
                  (172.,1452.,-7.),(189.,1445.,-7.),(207.,1428.,-8.),
                  (216.,1401.,-9.)],4)
    profile=[(-17.23,-4.),(-18.,-.61),(-17.44,2.4),(-15.43,2.9),(-11.,3.),
             (-3.,3.17),(4.,3.281),(11.,3.52),(15.437,3.),(17.39,2.13),(18.,-.83),(17.167,-4.)]
    b.mat(DUCK)
    paths=[]
    rings=[]
    for i,c in enumerate(centre):
        f=i/(len(centre)-1)
        d=axis(centre[min(i+1,len(centre)-1)]-centre[max(0,i-1)])
        n=axis(Z.cross(d))
        row=[]
        path=[]
        for j,(z,t) in enumerate(profile):
            v=c+n*(t+2.663*cos(8.*f))+Z*z*(.748+.252*ease(.0,.109,f))
            v.x*=s
            path.append(v)
            row.append(b.stitch(v,(z*.004,i*.016),.98,.271 if j in (2,3,8,9) else .079))
        paths.append(path)
        rings.append(row)
    b.connect(rings,True,s>0.)
    b.face(*(rings[0] if s>0. else rings[0][::-1]))
    for j in [3,8]:
        b.curve([path[j] for path in paths],.787,CORD,1)
    snappers(b,paths[6][5]+Z*3.1,V((s*.197,1.,.017)),10.644)
def rescue(b):
    b.on("sleeveL")
    a=.556
    def patch(x,y,r):
        return sleeve_point(1.,a+x/66.1,181.4+y,r)
    radius=39.1
    for j in range(8):
        for inner,outer,d,m in [(.04,19.,1.617,EDGE),(18.,radius,2.416,RING if j%2==0 else PAPER)]:
            b.mat(m)
            rings=[]
            for l in range(6):
                r=mix(inner,outer,l/5.)
                row=[]
                for i in range(9):
                    t=(j+i/8.-.5)*tau/8.
                    x=r*cos(t);y=r*sin(t)
                    p=patch(x,y,d+.913*sin(pi*l/5.))
                    row.append(b.stitch(p,(x*.011,y*.011),.983,.13))
                rings.append(row)
            b.connect(rings,False,True)
    for r,m,radius,depth in [(18.42,EDGE,1.34,2.639),(20.631,CORD,.727,2.847),
                       (36.824,CORD,.517,2.897),(39.88,EDGE,1.696,1.919)]:
        path=[patch(r*cos(tau*i/64.),r*sin(tau*i/64.),depth) for i in range(65)]
        b.curve(path,radius,m,1)
def arms():
    b=Garment("OilskinSleeves")
    for s,sd in SIDES:
        sleeve(b,s,sd)
        strap(b,s,sd)
    rescue(b)
    return b
