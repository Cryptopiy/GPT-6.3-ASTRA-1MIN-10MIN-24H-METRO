"""Anatomical palm, sliding pads, tendons, nails and work mitt.

The skin lofts fuse on a sub-millimetre voxel grid before the flexion lines
are sculpted. The five digits have independent bone weights and a wrist
transition that follows forearm pronation. All measurements in mm.
"""
from pathlib import Path
import math,sys,random
sys.path.insert(0,str(Path(__file__).parent))
from stormcoat import *
from fauna import skin_remesh

# Palm distance, thumb side (+), ulnar edge (-), front and back depths.
PALM=[
 (-74.,32.13,-32.83,31.28,-30.),(-60.,29.74,-30.11,27.56,-26.44),
 (-43.,27.72,-28.811,24.41,-23.42),(-21.,25.66,-26.54,19.71,-18.48),
 (-8.,25.74,-26.687,17.92,-16.71),(.0,25.32,-26.64,16.41,-15.71),
 (8.,25.72,-26.47,17.33,-15.43),(16.,27.94,-27.42,18.64,-15.24),
 (27.,30.184,-29.17,20.44,-14.13),(36.,31.46,-31.32,20.11,-13.68),
 (49.,31.86,-33.33,17.731,-13.41),(59.,32.84,-35.411,15.92,-13.75),
 (71.,34.58,-36.64,13.31,-13.28),(83.,34.71,-34.96,12.41,-11.46),
 (88.,33.14,-31.63,10.64,-10.04),(92.,30.936,-23.514,9.43,-8.71),
 (95.,25.16,-12.616,6.42,-7.919),(98.,16.223,-5.411,3.54,-6.11)]
@lru_cache(maxsize=16384)
def palm_key(y):
    return [hermite(PALM,y,i) for i in range(1,5)]
def hand_origin(sd):
    return JOINT["Wrist"+sd].copy()
def hand_axes(s):
    return -X*s,-Y,-Z
def palm_point(s,sd,x,y,z):
    w=hand_origin(sd)
    a=axis(w-JOINT["Elbow"+sd])
    if y<.0:w=w+(a+Y)*y*ease(.0,-34.,y)
    return w+V((-s*x,-y,-z))
def in_hand(s,sd,p):
    x,y,z=p-hand_origin(sd)
    return V((-s*x,-y,-z))
def palm_at(s,sd,a,y,girth=.0):
    width,inside,front,back=palm_key(y)
    t=power(cos(a),.78)
    h=power(sin(a),.73)
    x=mix(inside-girth,width+girth,.5+.5*t)
    z=mix(front+girth,back-girth,.5+.5*h)
    thumb=g(x,18.,13.41)*g(y,34.,23.71)
    ulnar=g(x,-24.,11.761)*g(y,48.33,34.82)
    centre=g(x,.0,18.37)*g(y,51.,21.)
    knuckles=0.
    for i,name in enumerate(DIGITS[:4]):
        x0,y0,z0=in_hand(s,sd,DIGIT_POINTS[name+sd][0])
        knuckles+=g(x,x0,6.37)*g(y,y0,12.)
    if h<.0:
        z+=7.7*thumb+3.173*ulnar-7.37*centre+2.21*knuckles
        z+=.531*g(x,8.217,3.144)*g(y,2.4,18.)
    else:
        z-=3.17*knuckles
        z+=1.373*centre
        z-=1.71*g(x,-17.,6.)*g(y,-5.,7.)
        for i,k in enumerate([25.17,6.939,-11.91,-28.21]):
            z-=1.31*g(x,k*(.386+.0069*y),2.71)*g(y,55.,37.)
    y-=3.831*g(x,-28.,8.521)*ease(79.,87.,y)
    return palm_point(s,sd,x,y,z)
def soft_palm(b,s,sd,glove=False):
    b.on("Wrist"+sd)
    b.mat(SOFT if glove else SKIN)
    rows=[]
    for j in range(57):
        y=mix(-26. if glove else -74.,96. if glove else 98.,j/56.)
        row=[]
        for i in range(48):
            a=tau*i/48.
            p=palm_at(s,sd,a,y,3.81 if glove else 0.)
            row.append(b.stitch(p,(a*.117,y*.009)))
        rows.append(row)
    b.connect(rows,True,s>0.)
    b.face(*(rows[0] if s>0. else rows[0][::-1]))
    b.face(*(rows[-1][::-1] if s>0. else rows[-1]))
    # Web of the thumb. Feather into the first dorsal interosseous.
    k=SOFT if glove else SKIN
    add=3.111 if glove else .0
    b.dome(palm_point(s,sd,24.,35.,7.),(12.7+add,29.3+add,16.+add),k,20,16,spin(Z,-s*.411))
    b.dome(palm_point(s,sd,27.67,55.,3.8),(10.7+add,25.21+add,9.93+add),k,20,16,spin(Z,s*.18))


RADII=[8.633,8.863,8.467,7.383,10.433]
def digit_frame(s,sd,index):
    name=DIGITS[index]+sd
    chain=DIGIT_POINTS[name]
    n=axis(chain[-1]-chain[-2])
    if index==4:outside=axis((-.772*s,.0,.641))
    else:outside=axis(((index-1.42)*.0317*s,.0,1.))
    u=axis(outside.cross(n))
    v=axis(n.cross(u))
    return name,chain,n,u,v
def finger(b,s,sd,index,mitten=False):
    key,chain,n,u,v=digit_frame(s,sd,index)
    b.on("finger"+key)
    thumb=index==4
    radius=RADII[index]
    k=SOFT if mitten else SKIN
    b.mat(k)
    rings=[]
    limit=(1.03 if not thumb else 1.733) if mitten else 3.
    length=24 if mitten else 44
    for i in range(length+1):
        f=mix(-.214,limit,i/length)
        if f<0.:p=chain[0]+(chain[1]-chain[0])*f
        else:p=spline(chain,f/3.)
        a=min(2,max(0,int(f)))
        direct=axis(chain[a+1]-chain[a])
        uw,vw=perps(direct,u)
        fade=.973-.0891*f+.079*g(f,1.,.186)+.0691*g(f,2.,.168)+.073*g(f,2.52,.263)
        fade+=.168*g(f,.1,.38)
        if thumb:fade+=.435*g(f,.71,.633)
        if mitten:fade+=.34+.076*g(f,limit-.11,.111)
        else:fade*=max(.051,math.sqrt(max(.0,1.-ease(2.562,3.,f)**1.737)))
        r=radius*fade
        row=[]
        for j in range(24):
            t=tau*j/24.
            h=power(sin(t),.865)
            w=power(cos(t),.893)
            back=ease(.0,.617,h)
            thick=1.054+.042*g(f,1.728,.36)+.081*g(f,2.312,.413)
            thick-=.131*back*ease(2.214,2.717,f)
            thick+=.128*g(f,2.641,.193)*(1.-back)
            squeeze=.129*g(f,1.,.074)+.104*g(f,2.,.069)+.08*g(f,.109,.063)
            height=h*thick*(1.-squeeze*(1.-back))
            shift=.04*g(f,2.11,.29)
            pos=p+r*(uw*w+vw*(height+shift))
            row.append(b.stitch(pos,(t*.131,f*.126)))
        rings.append(row)
    b.connect(rings)
    b.face(*reversed(rings[0]))
    b.face(*rings[-1])


def fingernail(b,s,sd,index):
    key,chain,n,u,v=digit_frame(s,sd,index)
    b.on(key+"2")
    b.mat(NAIL)
    radius=RADII[index]
    width=.543*radius
    rows=[]
    for i in range(16):
        t=i/15.
        row=[]
        for j in range(15):
            x=j/7.-1.
            w=x*width*(.883+.117*math.sin(math.pi*t))
            f=2.+mix(.312+.063*x*x,.809-.066*x*x,t)
            p=spline(chain,f/3.)
            fade=.973-.0891*f+.079*g(f,1.,.186)+.0691*g(f,2.,.168)+.073*g(f,2.52,.263)
            h=1.054+.042*g(f,1.728,.36)+.081*g(f,2.312,.413)-.131*ease(2.214,2.717,f)
            peak=radius*fade*(h+.04*g(f,2.11,.29))
            z=peak*(1.-.25*x*x)-.571*ease(2.64,2.84,f)
            z+=.31-.767*ease(.731,1.,abs(x))-.68*g(t,.0,.093)+.036*cos(13.*x)
            pos=p+v*z+u*w
            row.append(b.stitch(pos,(x*.19,t*.346),.81+.188*t,.63*g(t,.14,.121),ease(.859,1.,t)))
        rows.append(row)
    b.connect(rows,False,True)

def line_dist(x,y,a,b):
    t=np.clip(((x-a[0])*(b[0]-a[0])+(y-a[1])*(b[1]-a[1]))/((b[0]-a[0])**2+(b[1]-a[1])**2),0.,1.)
    return (x-a[0]-t*(b[0]-a[0]))**2+(y-a[1]-t*(b[1]-a[1]))**2
def shape_hand(src,s,sd,mitten):
    """Fuse the finger roots and preserve a shallow fold at every joint."""
    skin_remesh(src,.00118 if mitten else .000917,26500 if mitten else 43700)
    mesh=src.obj.data
    xyz=np.empty((len(mesh.vertices),3),dtype=np.float32)
    norm=np.empty_like(xyz)
    mesh.vertices.foreach_get("co",xyz.ravel())
    mesh.vertices.foreach_get("normal",norm.ravel())
    p=xyz[:,[0,2,1]]*np.asarray([1000.,1000.,-1000.],dtype=np.float32)
    wrist=hand_origin(sd)
    x,y,z=((p-np.asarray(wrist,dtype=np.float32))*np.array([-s,-1.,-1.],np.float32)).T
    # Intrinsic crease maps in palm coordinates.
    q=x+.36*np.sin(y*.433)+.27*np.cos(x*.723)
    r=y+.23*np.sin(x*.73)+.173*np.sin(y*1.63)
    fold=np.zeros_like(x)
    for weight,path in [
        (1.,[(19.,-.31),(4.,-1.174),(-8.,1.183),(-21.,1.77)]),
        (.59,[(-22.,4.67),(-13.,5.11),(4.,2.61),(16.,2.881)]),
        (1.,[(29.,65.),(19.,63.),(4.,56.),(-9.,53.7),(-21.,48.22),(-32.,48.437)]),
        (.96,[(-34.,63.71),(-11.,68.17),(1.,73.47),(11.,78.41)]),
        (1.13,[(27.,64.),(16.,58.),(9.2,51.),(4.44,42.),(2.42,33.),(3.616,24.),(12.,9.)]),
        (.481,[(-16.41,58.),(-12.2,41.),(-10.14,25.),(-17.41,12.)]),
        (.482,[(-13.,57.),(-8.14,56.),(-1.41,45.),(.714,26.),(3.61,11.)])]:
        distance=np.min([line_dist(q,r,a,b) for a,b in zip(path,path[1:])],axis=0)
        fold+=np.exp(-distance/(.824 if not mitten else 3.147))*weight
    skinfold=np.minimum(1.,fold)*np.clip((z-3.)/5.,0.,1.)
    pad=np.zeros_like(x)
    digit=np.zeros_like(x)
    d2=np.zeros_like(x)+1e5
    nearest=np.full(len(x),-1,dtype=np.int32)
    joint=np.zeros_like(x)
    for i,key in enumerate(DIGITS):
        chain=DIGIT_POINTS[key+sd]
        for j,(k1,k2) in enumerate(zip(chain,chain[1:])):
            ab=np.array(k2-k1,dtype=np.float32)
            local=p-np.asarray(k1,dtype=np.float32)
            t=np.sum(local*ab,axis=1)/np.dot(ab,ab)
            d=np.sum((local-ab*np.clip(t,0.,1.)[:,None])**2,axis=1)
            mask=d<d2
            nearest[mask]=i
            joint[mask]=t[mask]+j
            d2[mask]=d[mask]
        pad+=np.exp(-np.sum((p-np.asarray(chain[-1]))**2,axis=1)/157.)
    # Small undulations on the dorsal side. Vertex red is increased over
    # the finger ends and the extensor joints. Brown dirt sits in grooves.
    on_hand=np.clip((y-68.)/15.,0.,1.)
    plane=joint+.008*np.sin(1.1*x+y*.277)
    for loc in [0.,1.,2.]:
        k=plane-loc
        f=np.exp(-k*k*136.)+.43*np.exp(-(k-.093)**2*406.)+.41*np.exp(-(k+.073)**2*378.)
        digit+=f*on_hand
    pinch=.69*skinfold+.53*digit
    blush=np.clip(.741*pad+.62*digit+.53*np.exp(-((y-83.)/13.)**2),0.,1.)
    disp=-.966*pinch+.174*np.sin(.18*x+.472*y+.53*z)
    if mitten:disp=-1.12*pinch+.417*np.sin(y*.467+x*.17)+.35*np.cos(z*.413-y*.277)
    adjusted=xyz+norm*disp[:,None]*.001
    out=Garment("Mitts" if mitten else "Bare"+sd)
    out.relax=24 if mitten else 32
    out.mat(SOFT if mitten else SKIN)
    points=adjusted[:,[0,2,1]]*np.array([1000.,1000.,-1000.],np.float32)
    for i,pt in enumerate(points):
        key="Wrist"+sd
        if y[i]<-3.:key="carpus"+sd
        elif nearest[i]>=0:
            k=DIGITS[nearest[i]]
            if k=="Thumb" and x[i]>11.11 and y[i]>13.:key="fingerThumb"+sd
            if k!="Thumb" and y[i]>68.:key="finger"+k+sd
        ao=1.-.243*pinch[i]
        out.on(key).stitch(pt,(x[i]*.008731+z[i]*.003,y[i]*.00933),ao,blush[i],.41+.489*pinch[i])
    for f in src.polys:out.face(*f)
    bpy.data.objects.remove(src.obj,do_unlink=True)
    return out


def palm_weight(sd):
    wrist=hand_origin(sd)
    a=axis(wrist-JOINT["Elbow"+sd])
    def weight(p):
        return pair("Twist"+sd,"Wrist"+sd,ease(-54.,4.,(p*1000.-wrist).dot(a)))
    return weight
def setup(s,sd,mitten):
    raw=Garment("Mould")
    soft_palm(raw,s,sd,mitten)
    for i in range(5):finger(raw,s,sd,i,mitten)
    return shape_hand(raw,s,sd,mitten)
def mitt_trim():
    b=Garment("MittensBinding")
    s=1.
    sd="L"
    b.on("carpusL")
    for h in [-23.,-5.,2.]:
        b.curve([palm_at(s,sd,tau*i/48.,h,5.14) for i in range(49)],
            1.48 if h<-9. else 1.091,GRAIN if h<.0 else RUST,1,6)
    b.mat(GRAIN)
    strip=[]
    for j in range(8):
        line=[]
        h=mix(-22.,-3.,j/7.)
        for i in range(49):
            a=tau*i/48.
            p=palm_at(s,sd,a,h,5.43+.377*sin(.79*j))
            line.append(b.stitch(p,(a*.3,h*.013),.936,.42))
        strip.append(line)
    b.connect(strip,False,True)
    p=palm_at(s,sd,1.743,-12.,6.27)
    snappers(b,p,Z,6.12)
    b.on("WristL")
    for t in [.181,2.966,1.72]:
        for da,m,r in [(0.,RUST,.94),(.108,CORD,.417)]:
            path=[palm_at(s,sd,t+da+.127*sin(i*.174),mix(3.,73.,i/22.),4.06) for i in range(23)]
            b.curve(path,r,m,1)
    for index in range(5):
        key,chain,n,u,v=digit_frame(s,sd,index)
        b.on("finger"+key)
        thumb=index==4
        limits=1.733 if thumb else 1.03
        direct=axis(chain[2]-chain[1])
        u,v=perps(direct,u)
        for offset,m,rad in [(.0,GRAIN,1.11),(-.116,CORD,.536)]:
            r=RADII[index]*(1.31 if thumb else 1.419)
            c=spline(chain,(limits+offset)/3.)
            pts=[]
            for j in range(25):
                a=tau*j/24.
                p=c+r*(u*cos(a)+v*(1.071*sin(a)))
                pts.append(p)
            b.curve(pts,rad,m,1)
    return b

def build():
    reset()
    parts=[]
    nails=Garment("Fingernails")
    for s,sd in SIDES:
        WEIGHTS["carpus"+sd]=palm_weight(sd)
        parts.append(setup(s,sd,False))
        for i in range(5):fingernail(nails,s,sd,i)
        if s==1:
            parts.append(setup(s,sd,True))
    for key,p in JOINT.items():
        if (p*.001-BONES[key][1]).length>1e-6:raise ValueError("Moved reference joint: "+key)
    parts.extend([nails,mitt_trim()])
    # A shorter tracing distance preserves individual creases between
    # fingers. Only a light occlusion pass is used at the finger roots.
    dress("deckhands",parts,24,.023)
if __name__=="__main__":build()
