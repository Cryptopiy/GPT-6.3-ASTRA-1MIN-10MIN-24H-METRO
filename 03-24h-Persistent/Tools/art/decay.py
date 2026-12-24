"""Broken masonry, exposed reinforcing bars and trailing plants for the old harbour."""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parent))
from patterns import *
colors.update(dict(chalk='c7bca9',grout='635a4c',rebar='674431',silt='49433b',
    granite='81776b',lichen='706c3e',ivy='505c28',runner='644f31',new_ivy='92a04e',reed='707c44',dryreed='b29b52'))

def pick(keys):
    return R.choice(keys)
def jitter(lo,hi):
    return R.uniform(lo,hi)
def random_vec(dx=1,dy=1,dz=1):
    return V((jitter(-dx,dx),jitter(-dy,dy),jitter(-dz,dz)))

def poly_triangles(b,rings,reverse=False,closed=True):
    for a,c in zip(rings,rings[1:]):
        for i in range(len(a) if closed else len(a)-1):
            j=(i+1)%len(a)
            if R.random()>.5:
                faces=[[a[i],a[j],c[j]],[a[i],c[j],c[i]]]
            else:faces=[[a[i],a[j],c[i]],[a[j],c[j],c[i]]]
            if reverse:faces=[f[::-1] for f in faces]
            for f in faces:b.face(*f)
def rock(b,p,size,k,rot=None,n=7,cube=.54,disorder=.244,rough=True):
    """A four-tiered broken aggregate with chipped shoulders and a tilted cleavage plane."""
    p=V(p)
    size=V(size)
    rot=rot if rot is not None else Matrix.Identity(3)
    hub=V((jitter(-.23,.23),0,jitter(-.193,.193)))
    tilt=jitter(-.38,.38)
    start=jitter(-.16,.16)
    def sq(a):return math.copysign(abs(a)**cube,a)
    points=[]
    for i in range(n):
        theta=start+tau*(i+jitter(-.23,.23))/n
        points.append(V((sq(cos(theta)),0,sq(sin(theta))))*jitter(1.-disorder,1.+disorder))
    rings=[]
    b.mat(k)
    for j,(h,fac) in enumerate([(-.96,.687),(-.51,1.0),(.39,.91),(.81,.683)]):
        row=[]
        for i,r in enumerate(points):
            q=r*fac+hub*h+random_vec(.086,.126,.112)
            q.y+=h+tilt*r.z
            norm=axis(rot@V((r.x*(1-abs(h)*.78),h,r.z*(1-abs(h)*.78))))
            row.append(b.vert(p+rot@(q*size),None if rough else norm,.62 if j in [1,2] else .03,jitter(.68,.982)))
        rings.append(row)
    poly_triangles(b,rings,True)
    b.face(*rings[0]);b.face(*rings[-1][::-1])

def rod_exposed(b,a,d,reach,width=.012):
    a,d=V(a),axis(d)
    f=random_vec(.18,.087,.148)
    q=a+d*.32*reach
    t=a+d*.69*reach+f*.42
    end=a+d*reach+f-Y*jitter(.03,.241)
    b.sweep([(a,width*1.04),(q,width),(t,width),(end,width*.84)],'rebar',7,up=X if abs(d.x)<.8 else Z)
    if reach<.3:return
    for i in range(int(reach/.062)):
        x=(i+.5)*.062/reach
        p=(a.lerp(q,x/.32) if x<=.32 else q.lerp(t,(x-.32)/.37) if x<.69 else t.lerp(end,(x-.69)/.31))
        b.tube(p-d*.0021,p+d*.0021,width*1.21,'edgeiron',6,caps=False)


def frond(b,base,direction,transverse,length,breadth,sag,material='ivy',wind=1.,sides=6):
    """Folded leaf, fading from a dark stem to sunlit tip, mapped onto two lobes."""
    b.mat(material)
    base=V(base);d=axis(direction)
    u=axis(transverse);v=axis(d.cross(u))
    bend=jitter(-.42,.42)
    rows=[]
    for i in range(sides+1):
        t=i/sides
        w=breadth*(.009+.991*sin(pi*pow(t,.79))**.81)*(.74+.26*math.sin(1.33+i*1.78))
        pos=base+d*(t*length)-Y*(t**2*sag)+u*(t**2*bend*length*.28)+v*(sin(t*pi)*length*.041)
        line=[]
        for j in [-1,0,1]:
            q=pos+u*(w*j)-v*w*(j*j*.33+j*t*bend)
            line.append(b.vert(q,None,.048 if j else .81,.53+.37*t+.067*j,wind*t))
        rows.append(line)
    b.connect(rows,False)

def ivy(b,p,length,height=.0,r=.009,scale=1.):
    """A runner clinging at its root, with opposite pairs of curling green leaves."""
    q=V(p)
    drift=V((jitter(-.18,.18),-.91,jitter(-.19,.19)))
    count=max(5,int(length/(.069*scale)))
    wave=jitter(.0,6.)
    path=[]
    for j in range(count+1):
        t=j/count
        p=q+drift*length*t+V((sin(t*12.+wave)*.067,height*t+.013*cos(t*11.),sin(7.5*t+1.481*wave)*.072))
        if j==0:p=q
        path.append((p,.0018+(1.-t)*r))
        if j<1 or j>count-2 or R.random()<.082:continue
        angle=wave+j*2.38194
        u=V((cos(angle),0,sin(angle)))
        d=axis(u+Y*jitter(-1.41,.03))
        tip=p+d*jitter(.029,.068)
        b.tube(p,tip,.004,'runner',5,r2=.0016,caps=False)
        s=scale*(1.-t*.52)*jitter(.719,1.51)
        frond(b,tip,axis(d+random_vec(.41,.44,.49)),axis(d.cross(V((.081,.91,.11)))),.143*s,.063*s,.043*s,'ivy' if R.random()>.3 else 'new_ivy',.587+.41*t,5)
    b.sweep(path,'runner',7,Z,False)

def tuft(b,p,normal=Y,scale=1.,count=13,k='reed'):
    p=V(p);n=axis(normal);u,v=perps(n)
    for i in range(count):
        theta=2.399963*i+jitter(-.131,.144)
        out=cos(theta)*u+sin(theta)*v
        x=(i+.23)/count
        pt=p+out*jitter(.02,.07)*scale*x
        size=scale*jitter(.21,.56)
        d=axis(n+out*x*jitter(.58,2.1))
        frond(b,pt,d,n.cross(out),size,jitter(.005,.021)*scale,size*x*jitter(.31,.77),k if R.random()<.78 else 'dryreed',1.,4)

def scrub(b,p,scale=1.):
    for i in range(6):
        theta=i*2.399+jitter(-.47,.47)
        u=V((sin(theta),0,cos(theta)))
        length=scale*jitter(.61,1.23)
        bough=[]
        for j in range(14):
            t=j/13.
            q=V(p)+u*(t**1.36*length)+Y*(.37*t+.24*sin(t*pi))*scale
            h=.031+.19*sin(t*pi)**.56*(1.-.4*t)
            bough.append((q,(1.-t)*.009+.001))
            if j<3:continue
            for sign in (-1,1):
                d=axis(u.cross(Y)*sign+u*jitter(.09,.49)+Y*jitter(.22,.83))
                frond(b,q,d,u,h*scale,.033*scale,.043*scale,'new_ivy' if R.random()<.38 else 'ivy',.724,4)
        b.sweep(bough,'runner',6,X,False)
