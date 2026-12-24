"""Pattern pieces and wear creases for Nadya's old deck coat."""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from sailor import *
from hairdress import power,PIN,DULL,HAT,SILK
from patterns import rounded_path,rounded_line,outline,rolled

DUCK="duck"
EDGE="binding"
CORD="topstitch"
TAPE="zipper"
LIGHT="flax"
DARK="breton"
FUR="sheepskin"
BRASS="snaps"
GRAIN="strap"
RUST="basket"
SKIN="handskin"
NAIL="nail"
WARM="woolcuff"
DENIM="dungaree"
BOOT="greased"
SOFT="glove"
GUM="bootsole"
RING="flamebadge"
PAPER="badgecanvas"
LACE="bootlace"
PATCH="knee"
SCARF="garnet"
colors.update(duck="394640",binding="59605a",topstitch="aa8f67",zipper="271e18",flax="e4d4b8",
              breton="302d32",sheepskin="cbb48e",snaps="b7834b",strap="492f25",basket="423327",
              handskin="ae7663",nail="d89d84",woolcuff="6a5a46",dungaree="564941",greased="48372a",
              glove="533323",bootsole="2d2521",flamebadge="cd5e32",badgecanvas="cabc9d",
              bootlace="b38552",knee="61594c",garnet="6c211f")
# height, developed half-width, front, seam, back, aperture
JACKET=[
    (862.,192.,116.,-12.,-147.,4.),(866.,196.,121.,-13.,-151.,4.),
    (877.,196.76,121.52,-13.,-149.,4.),(903.,193.1,121.,-13.,-146.,4.),
    (954.,183.,119.,-11.,-142.,4.),(1014.,169.,108.,-13.,-133.,4.),
    (1052.,156.,102.41,-14.,-121.,4.),(1083.,149.,96.,-14.,-114.,4.),
    (1104.,136.,87.,-11.,-107.,4.),(1128.,134.,86.,-10.,-106.,4.),
    (1153.,136.,91.,-12.,-108.,4.),(1167.,144.,101.,-11.,-114.,4.),
    (1189.,139.83,98.,-13.,-116.,4.),(1223.,144.,111.,-14.,-118.,4.),
    (1258.,151.,126.,-12.,-118.,4.),(1297.,159.,134.6,-9.,-120.,4.),
    (1318.,161.,133.,-7.,-119.,4.922),(1342.,157.,124.,-8.,-117.,15.441),
    (1373.,162.65,109.,-8.,-112.,34.911),(1401.,168.,98.,-6.,-103.,55.16),
    (1423.,166.,89.,-5.,-96.,72.3),(1439.,152.,81.,-7.,-88.,85.1),
    (1453.,114.,69.,-9.,-83.,88.6),(1464.,94.,59.,-9.,-78.,81.947)]
@lru_cache(maxsize=16384)
def section_coat(y):
    return tuple(hermite(JACKET,y,j) for j in range(1,6))
def crease(d,w):
    return exp(-(d/w)**2)-.563*exp(-((d-1.42*w)/(w*.631))**2)-.351*exp(-((d+1.3*w)/(w*.71))**2)
def side_a(y,amount=.0):
    rx,f,cz,rear,cut=section_coat(y)
    return math.asin(clamp(((cut+amount)/rx)**(1./.862),.0,.994))
def hem(a,y):
    # Long creases radiate from the belt, broken by two shallow compression
    # folds at each armhole and a row of smaller gathers above the hip.
    rx,front,cz,rear,cut=section_coat(y)
    sin_a=sin(a)
    k=cos(a)
    s=1. if sin_a>.0 else -1.
    t=abs(math.atan2(sin_a,k))
    cx=power(sin_a,.862)
    nz=power(k,.897)
    x=rx*cx
    z=cz+nz*(front-cz if k>=.0 else cz-rear)
    l=abs(x)
    broad=ease(.0,.673,t)
    armpit=g(t,1.167,.733)
    base=ease(1098.,1016.,y)
    zipmask=ease(.0,34.,l-cut) if k>.0 else 1.
    folds=sin(9.*a+.015*y)+.463*cos(14.*a-.022*y)+.33*sin(21.*a-.052*y)
    swirl=sin(15.*a+.019*y+.77*sin(7.*a-y*.012))+.59*sin(24.*a-.023*y)
    gather=1.-ease(1089.,1111.,y)+ease(1152.,1183.,y)
    bias=(1.61+3.517*base)*folds+swirl*(1.371+1.214*base)
    bias+=-3.131*crease(l-38.-.187*(1104.-y),9.74)*base*g(t,.36,.359)
    # Along the back, two loose pleats turn into the yoke.
    bias-=5.311*crease(l-63.+.117*(1297.-y),8.793)*ease(-.4,-.92,k)*g(y,1191.,286.)
    bias+=.4*s*base
    bias*=gather*zipmask
    stress=.0
    for level,slope,depth,width,phase in [
        (1086.,-15.,5.161,12.,1.61),(1177.,37.,8.634,14.3,.02),
        (1208.,47.,7.312,16.47,.66),(1269.,-52.,-6.176,13.01,.31),
        (1321.,67.,-5.127,9.23,1.14)]:
        u=y-level-5.331*s-slope*(t-1.177)-6.48*sin(6.11*a+phase)
        stress+=depth*crease(u,width)*armpit
    bias+=stress*gather*zipmask
    bias+=1.721*sin(13.*a+y*.041)*broad*g(y,1391.,48.)
    bias+=.731*aperiodic(a,y)
    bias+=5.417*g(l,65.,46.)*g(y,1294.,52.)*ease(.091,.689,k)
    x+=sin_a*bias
    z+=k*bias
    # Lateral sag at the shoulders, soft waviness at the hem.
    down=17.36*ease(1377.,1452.,y)*abs(sin_a)**2.1
    down+=g(y,862.,109.)*(3.951*sin(4.*a)+1.971*cos(7.*a)+1.1*sin(17.*a))
    x+=2.16*sin(y*.022+1.42)+1.462*sin(y*.037-.68)
    return V((x,y-down,z))

def aperiodic(a,y):
    return .749*sin(31.*a-y*.049)+.474*sin(23.*a+.132*y)+.371*cos(15.*a+.063*y)

def atcoat(s,x,y,towards=.0):
    rx,_,_,_,cut=section_coat(y)
    ang=math.asin(clamp((abs(x)/rx)**(1./.862),.0,.982))
    p=hem(s*ang,y)
    return p+axis((s*.621*sin(ang),.0,cos(ang)))*towards
def lip(s,y,add=.0,lift=.0):
    return hem(s*side_a(y,add),y)+Z*lift
def mesh_body(b):
    b.mat(DUCK)
    b.on("skirt")
    count=121
    rows=[]
    for j in range(100):
        y=mix(862.,1464.,j/99.)
        start=side_a(y)
        row=[]
        for i in range(count):
            u=i/(count-1)
            a=mix(start,tau-start,u)
            p=hem(a,y)
            uv=(a*.483,-y/286.)
            faded=.346*g(y,873.,12.)+.37*g(y,1176.,23.)+.233*g(y,1424.,39.)
            faded+=.473*g(abs(p.x),24.,12.)*ease(21.,84.,p.z)
            row.append(b.stitch(p,uv,1.,faded,.36+.17*sin(a*13.+y*.043)))
        rows.append(row)
    b.connect(rows,False)
    for yy,r in [(862.,2.74),(870.,.927),(875.,.733)]:
        path=[hem(mix(side_a(yy),tau-side_a(yy),j/128.),yy) for j in range(129)]
        b.curve(path,r,EDGE if yy==862. else CORD,1,6)

def collarbone(b):
    # The unzipped front exposes the striped rib sweater.
    b.on("body")
    values=[(1253.,110.,109.,-79.),(1321.,133.,117.,-91.),
            (1368.,133.,97.,-87.),(1409.,128.,89.,-81.),
            (1447.,91.,76.,-66.),(1469.,65.,63.,-58.)]
    rows=[]
    for j in range(43):
        y=mix(1253.,1469.,j/42.)
        rx,f,r=(hermite(values,y,i) for i in range(1,4))
        row=[]
        b.mat(LIGHT if int((y-1242.)/11.46)%2 else DARK)
        for i in range(65):
            a=tau*i/64.
            front=ease(.0,1.,cos(a))
            gap=(29.33+1.19*sin(a*7.+.03*y))*front*ease(1358.,1469.,y)
            x=rx*power(sin(a),.857)
            z=power(cos(a),.864)*(f if cos(a)>.0 else -r)
            p=V((x,y-gap,z+10.647*front*ease(1384.,1469.,y)))
            row.append(b.stitch(p,(a*1.85,-y*.027),.963,.483))
        if rows:b.connect([rows[-1],row],False)
        rows.append(row)
    rows=[]
    for y,wide,f,r in [(1446.,76.,72.,-57.),(1463.,66.,72.,-58.),
                        (1470.,63.,70.,-59.),(1473.,62.,66.,-56.),(1472.,57.,60.,-52.)]:
        b.mat(LIGHT if y<1470. else DARK)
        row=[]
        for i in range(65):
            a=tau*i/64.
            gap=30.41*ease(.0,1.,cos(a))
            p=V((wide*sin(a),y-gap,cos(a)*(f if cos(a)>.0 else -r)+10.81))
            row.append(b.stitch(p,(a*1.748,-y*.027),.924,.471))
        if rows:b.connect([rows[-1],row],False)
        rows.append(row)
    # Neck, under the jaw and into the shoulders.
    b.on("throat")
    b.mat(SKIN)
    neck=[(1403.,73.,93.,-78.),(1444.,62.,83.,-53.),(1462.,55.,74.,-42.),
          (1492.,48.,68.,-32.),(1511.,46.,70.,-31.),(1532.,48.,75.,-33.),
          (1550.,52.,87.,-36.),(1577.,56.,98.,-42.),(1594.,59.,103.,-39.)]
    rows=[]
    for j in range(27):
        y=mix(1403.,1594.,j/26.)
        rx,f,r=(hermite(neck,y,i) for i in range(1,4))
        row=[]
        for i in range(49):
            a=tau*i/48.
            t=math.atan2(sin(a),cos(a))
            muscle=3.14*g(abs(t),.714+.00533*(y-1462.),.169)*g(y,1494.,61.)
            z=mix(r,f,.5+.5*cos(a))+cos(a)*muscle
            x=(rx+muscle)*sin(a)
            shade=(.467+.343*ease(1431.,1477.,y))*(1.-.379*ease(1486.,1538.,y))
            row.append(b.stitch((x,y,z),(a*.74,y*.013),shade,.09,.43+.21*cos(a*3.+1.)))
        rows.append(row)
    b.connect(rows,False)


def metallic(b,p,up,normal,w,h,d,m=BRASS,r=.19):
    uy=axis(up)
    uz=axis(normal-uy*normal.dot(uy))
    ux=uy.cross(uz)
    b.box(position(p),position((w,h,d)),m,r*.001,Matrix((ux,uy,uz)).transposed(),steps=1)
def snappers(b,p,n,r=7.63):
    c=position(p)
    n=axis(n)
    b.tube(c-n*.002,c+n*.00063,r*.0011,TAPE,16,bevel=.0005)
    b.tube(c,c+n*.0023,r*.001,DULL,16,r*.000939,.00071)
    b.torus(c+n*.0022,n,r*.000796,.000562,BRASS,16,5)
    b.tube(c+n*.00231,c+n*.00274,r*.000641,BRASS,14)
    b.tube(c+n*.00274,c+n*.00293,r*.000277,DULL,9)

def tooth(b,p,u,v,n,h=1.):
    # The alternating brass teeth are separate all the way to the slider.
    r=[]
    b.mat(BRASS)
    for x,w,d in [(-2.87,.93,1.56),(.51,.94,1.771),(1.71,1.26,1.636),(2.433,.93,1.314)]:
        row=[]
        for a,z in [(-w,-.48),(w,-.48),(w,.63*d),(.733*w,d),(-.733*w,d),(-w,.63*d)]:
            row.append(b.stitch(p+u*x+v*(a*h)+n*z,(x,a),1.,.51))
        r.append(row)
    flip=u.dot(v.cross(n))<0.
    b.connect(r,True,flip)
    b.face(*(r[0] if flip else r[0][::-1]))
    b.face(*(r[-1][::-1] if flip else r[-1]))
def tab(b,p,u,v,material=BRASS,size=1.):
    n=u.cross(v)
    metallic(b,p+n*1.3,v,n,12.*size,15.*size,4.6,material,1.)
    metallic(b,p+v*1.63+n*4.4,v,n,5.4*size,9.*size,3.8,material,.781)
    q=p+n*6.411-v*11.132*size
    outline(b,position(q),u,v,.00914*size,.0191*size,.003*size,.00136*size,material,3,7)
    metallic(b,q-v*3.71*size,v,n,8.2*size,7.36*size,2.,material,.71)
    metallic(b,q-v*3.71*size+n*1.171,v,n,4.231*size,1.29*size,.621,DULL)
def closure(b):
    b.on("skirt")
    for s,side in SIDES:
        rings=[]
        top=1427.
        b.mat(TAPE)
        for i in range(90):
            y=mix(862.,top,i/89.)
            c=lip(s,y)
            row=[]
            for x,z in [(-5.3,-1.7),(-4.3,.96),(-1.7,2.1),(8.731,2.71),(13.1,.71),(14.6,-2.61)]:
                p=lip(s,y,x,z) if x>=0. else c+X*(s*x)+Z*z
                row.append(b.stitch(p,(x*.039,-y*.0053)))
            rings.append(row)
        b.connect(rings,False,s<0.)
        for x,h,m,radius in [(11.,3.33,EDGE,2.69),(17.,.93,CORD,.733),(21.72,.69,CORD,.671)]:
            b.curve([lip(s,mix(866.,1417.,j/91.),x,h) for j in range(92)],radius,m,1)
        for j in range(121):
            y=870.+4.496*j+(1.97 if s>0 else .0)
            p=lip(s,y)-X*s*2.23+Z*2.71
            d=axis(lip(s,y+1.)-lip(s,y-1.))
            u=axis(d.cross(Z))
            n=u.cross(d)
            tooth(b,p,-s*u,d,n)
    for a,z in [(1314.,6.),(878.,6.)]:
        q=(lip(1,a)+lip(-1,a))*.5+Z*z
        tab(b,q,X,Y,BRASS,1.134)


def scarf(b):
    b.on("Thorax")
    b.mat(SCARF)
    # Twisted wool. A second loop crosses the first in front of the throat.
    for layer in (0,1):
        rings=[]
        for i in range(117):
            a=mix(-pi,pi,i/116.)
            t=sin(a)
            c=cos(a)
            fall=ease(-.65,.969,c)
            y=1491.-fall*72.+.141*t*71.+4.33*sin(3.*a-.173)
            if layer:y+=15.412+13.25*sin(a+.261)
            off=79.17+2.436*sin(a*4.44)
            dx2=off*t
            dz2=13.+(91.633+5.73*sin(2.*a)+layer*2.7)*c
            angle=a-1.144*layer+.437*sin(2.*a+1.14)
            width=14.-4.*layer
            h=19.711-3.14*layer
            row=[]
            for j in range(27):
                u=tau*j/26.
                wrinkle=1.+.118*cos(5.*u+angle*4.113)+.054*sin(7.*u+7.*a-.362)
                fold=cos(u)*width*wrinkle
                rise=h*sin(u)*wrinkle+fall*4.3*sin(3.*u+a*3.1)
                p=V((dx2+t*fold,y+rise,dz2+c*fold))
                uv=(u*.438+a*.391,1.8*a)
                row.append(b.stitch(p,uv,.946,.39+.216*sin(u),.57+.211*cos(a*3.)))
            rings.append(row)
        b.connect(rings,False,True)
    # Two ends are tucked into the opening in the coat.
    for s,sd in SIDES:
        rings=[]
        centres=[V((s*x,y,z)) for x,y,z in [(53.,1421.,63.),(52.,1411.,78.),(38.,1387.,91.),
            (23.,1360.,104.),(9.7,1332.,121.),(4.,1302.,117.)]]
        pts=curve(centres,5)
        for j,p in enumerate(pts):
            row=[]
            f=j/(len(pts)-1)
            t=axis(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)])
            u,v=perps(t,X)
            for i in range(19):
                a=tau*i/18.
                d=cos(a)*(20.737-11.*f)
                w=(sin(a)+.21*cos(6.*a+4.57*f))*(9.247-4.11*f)
                pos=p+u*d+v*w
                row.append(b.stitch(pos,(i/18.*1.73+.311*f,4.117*f),1.,.303,.541))
            rings.append(row)
        b.connect(rings,False)


def collar(b):
    b.on("body")
    # Outer shoulder, crest of the turned edge and the foot of the lining.
    outer=[(24.,1354.,122.),(45.,1377.,110.),(68.,1396.,95.),(95.,1411.,76.),
           (118.,1423.,52.),(121.,1431.,13.),(106.,1432.,-51.),(78.,1436.,-83.),
           (37.,1438.,-97.),(0.,1439.,-100.)]
    crest=[(25.,1356.,122.),(45.,1388.,117.),(65.,1416.,117.),(99.,1428.,93.),
           (126.,1442.,79.),(122.,1477.,26.),(106.,1493.,-43.),(76.,1503.,-82.),
           (34.,1507.,-104.),(0.,1508.,-106.)]
    inner=[(24.,1351.,112.),(37.,1384.,101.),(49.,1415.,91.),(61.,1434.,74.),
           (74.,1441.,51.),(72.,1444.,15.),(67.,1447.,-29.),(56.,1446.,-57.),
           (24.,1443.,-69.),(0.,1442.,-71.)]
    def around(path):
        pts=[V((-x,y,z)) for x,y,z in path]+[V(p) for p in path[-2::-1]]
        return curve(pts,5)
    run=list(zip(around(outer),around(crest),around(inner)))
    rows=[]
    for i,(p,c,q) in enumerate(run):
        f=i/(len(run)-1)
        s=-1. if f<.5 else 1.
        cover=pow(max(.0,sin(pi*f)),.67)
        side=axis((s,c.y*.0,(c.z-6.)/81.))
        c+=V((s*2.9*sin(13.*f),4.4*cos(11.*f),.71+3.46*sin(31.*f)))*cover
        t=axis(c-p)
        h=axis(q-c)
        # Compressed shell, piping tape, lambskin turned down at the seam.
        lip=[p,p.lerp(c,.43)+side*6.817*cover,c-t*9.19*cover,c-t*4.3*cover,c-t*1.613*cover,
             c+Y*.723,c+h*1.43,c+h*4.714*cover,c+h*7.177*cover]
        for j in range(1,12):
            u=j/11.
            puff=Y*(5.33+1.866*sin(113.*f+11.*u))-side*3.707
            lip.append((c+h*7.177*cover).lerp(q,u)+puff*(cover*sin(pi*u)))
        rows.append(lip)
    for lower,upper,mat in [(0,3,DUCK),(3,7,EDGE),(7,len(rows[0])-1,FUR)]:
        b.mat(mat)
        strip=[]
        for i,spoke in enumerate(rows):
            r=[]
            for j in range(lower,upper+1):
                p=spoke[j]
                u=i*.0247
                v=j*.03117
                if mat==FUR:
                    u*=1.93
                    v*=1.93
                shade=.716 if j==0 else .914
                mask=.657 if mat==EDGE else .214
                r.append(b.stitch(p,(u,v),shade,mask))
            strip.append(r)
        b.connect(strip,False)
    for j,k,r in [(3,CORD,.761),(5,EDGE,1.77),(7,CORD,.73)]:
        b.curve([points[j] for points in rows],r,k,1)
    rng=random.Random(54128)
    for _ in range(281):
        i=rng.randrange(9,len(rows)-10)
        j=rng.randrange(8,len(rows[i])-2)
        p=rows[i][j].lerp(rows[i+1][j+1],rng.random())
        r=rng.uniform(1.71,4.27)
        b.dome(p,(1.163*r,r,.841*r),FUR,6,4)
