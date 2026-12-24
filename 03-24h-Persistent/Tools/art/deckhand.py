"""First-person hand work for the ferryman. Gloved fingers follow shaped
joint paths. The gauntlet turns at the wrist, independently from the palm.
Each ring of the gauge uses its own natural axis. See the arms rig in Godot."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from smithy import *

# Measured from the origin of the weapon, in millimetres.
RP=V((47.,-76.,73.))
LP=V((-92.,-76.,4.))
LL=V((-88.,-102.,-245.))
ELBOW=(V((294.,-202.,304.)),V((-498.,-183.,154.)),V((-391.,-294.,171.)))
colors.update(dict(harness='594235',harness_dark='3a2a21',welt='8d6243',linenwax='b08352',
    sail='505038',sailrim='30322b',bottle='424637',sailash='615f47',ebon='201b1a',braided='785335',
    undercoat='25251c',placket='39281d',clasp='866136',pointer='38312d',pointer_red='9d2922',
    glassrim='33291c'))

def path_samples(knots,count):
    """Catmull-Rom over sampled stations and their two separate radii."""
    out=[]
    for i in range(len(knots)-1):
        a,b,c,d=[knots[max(0,min(i+j,len(knots)-1))] for j in (-1,0,1,2)]
        for t in arc(0.,1.,count)[:-1]:
            row=[]
            for q,w,e,r in zip(a,b,c,d):
                row.append(.5*(2*w+(-q+e)*t+(2*q-5*w+4*e-r)*t*t+(-q+3*w-3*e+r)*t**3))
            out.append((V(row[:3]),row[3],row[4]))
    out.append((V(knots[-1][:3]),*knots[-1][3:5]))
    return out

def gauss(z):
    return exp(-z*z) if abs(z)<3.7 else .0

def thread(o,ps,thick=.451,spacing=4.7,k='linenwax',normal=None):
    if len(ps)<2:return
    q=V(ps[0])
    length=0.
    even=True
    for p in ps[1:]:
        p=V(p)
        distance=(p-q).length
        if distance<.001:continue
        axis1=(p-q)/distance
        while distance>=length:
            last=q
            q=q+axis1*length
            distance-=length
            if even and length>.134:
                o.barrel(last,q,thick,k,5,caps=False)
            even=not even
            length=spacing*(.628 if even else .372)
        if even and distance>.118:
            o.barrel(q,p,thick,k,5,caps=False)
        length-=distance
        q=p

class Tailor:
    def __init__(self,stations,spokes,up,crinkle=None):
        self.stations=stations
        self.n=spokes
        self.frames=[]
        self.lines=[]
        self.crinkle=crinkle
        last=up
        for i,(p,w,h) in enumerate(stations):
            d=axis(stations[min(i+1,len(stations)-1)][0]-stations[max(0,i-1)][0])
            u,v=perps(d,last)
            last=u
            self.frames.append((d,u,v))
        for i in range(len(stations)):
            self.lines.append([self.sample(i,j*tau/spokes) for j in range(spokes)])
    def sample(self,i,a):
        p,w,h=self.stations[i]
        d,u,v=self.frames[i]
        r,shift,wear,ao=(1.,0.,.0,1.) if self.crinkle is None else self.crinkle(i,a,i/(len(self.stations)-1))
        return (p+(w*cos(a)*u+h*sin(a)*v)*r+d*shift,wear,ao)
    def ring(self,i,a,lift=.0):
        pos=self.sample(i,a)[0]
        return pos+axis(pos-self.stations[i][0])*lift
    def seam(self,p,a,start=0,end=None,body='harness_dark',trim='welt',radius=.681,stitch=.36,shift=0.,gap=4.357):
        last=len(self.stations) if end is None else end
        points=[]
        sewing=[]
        for i in range(start,last):
            angle=a if isinstance(a,(int,float)) else a(i)
            points.append(self.ring(i,angle,.321))
            sewing.append(self.ring(i,angle+shift,.238 if abs(shift)>.01 else radius+.44))
        p.trail(points,radius,body,7)
        if trim:thread(p,sewing,stitch,gap,trim)
    def piping(self,p,i,key='harness_dark',r=1.21,lift=.0):
        line=[self.ring(i,a,lift) for a in arc(0.,tau,self.n)]
        p.trail(line,r,key,7)
    def draw(self,o,key,close_start=True,close_end=True):
        o.mat(key)
        grid=[]
        for i,row in enumerate(self.lines):
            vertices=[]
            forward=self.lines[min(i+1,len(self.lines)-1)]
            reverse=self.lines[max(0,i-1)]
            for j,(p,wear,ao) in enumerate(row):
                lengthwise=axis(forward[j][0]-p)+axis(p-reverse[j][0])
                around=axis(row[(j+1)%self.n][0]-p)+axis(p-row[j-1][0])
                n=axis(around.cross(lengthwise))
                vertices.append(o.point(p,n,wear,ao))
            grid.append(vertices)
        o.connect(grid)
        for i,close in [(0,close_start),(-1,close_end)]:
            if not close:continue
            n=self.frames[i][0]*(-1 if i==0 else 1)
            center=o.point(self.stations[i][0],n,.0,.63)
            ids=[o.point(p,n,w,ao) for p,w,ao in self.lines[i]]
            if i==0:ids.reverse()
            for j,q in enumerate(ids):o.face(center,q,ids[(j+1)%len(ids)])
        return self

def phalanx(p,pts,radius,up,thumb=False,accent=False,exposed=False,reverse=False,shift=.0):
    # Separate distal pad, knuckle creases and flattened fingertip.
    size=[1.149,1.083,1.024,.934,.891,.827,.671,.493,.194]
    if thumb:size=[1.217,1.168,1.046,.981,.936,.892,.743,.581,.224]
    knots=[]
    for j,k in enumerate(pts):
        width=radius*size[j]
        knots.append([*k,width*(1.013-.061*(j/8)),width*(1.018+.046*(j/8))])
    values=path_samples(knots,5 if thumb or exposed else 3)
    def crimp(i,a,t):
        strength=.681+.317*cos(a+.83)
        group1=(t-.236-.024*sin(a*2+shift))/.049
        group2=(t-.608-.021*sin(a*1.871+shift))/.048
        group3=(t-.147-.018*sin(a*2.7+.12))/.044
        fold=gauss(group1)+.928*gauss(group2)+.793*gauss(group3)
        layer=gauss(group1-1.42)+gauss(group2-1.46)+.71*gauss(group3+.99)
        grain=sin(a*4.32+shift+i*.513)*.021+cos(a*3.-.31*i)*.026
        ripple=sin(i*1.72+sin(2*a))*.033+.016*sin(i*.713+a*2.)
        r=1.+grain+strength*(.081*layer-.112*fold+ripple)
        return r,.441*strength*sin(2*a+t*3.),.119+layer*.267+.344*gauss((t-.781)/.134),.962-.218*fold
    body=Tailor(values,22 if exposed else 14,up,crimp)
    body.draw(p,"harness")
    # Turned seam on the thumb and a second line of hand stitching.
    a=pi*.5 if reverse else -pi*.5
    body.seam(p,a+.061,3,len(values)-2,'welt' if accent else 'harness_dark','linenwax' if accent else 'welt',.744 if thumb else .591,.384 if thumb else .283,.084)
    if thumb or exposed:
        body.seam(p,a+pi+.14,4,len(values)-3,"harness_dark","welt",.632,.321,.104)
        for sign in (-1,1):
            t=round(len(values)*(.66 if sign>0 else .222))
            strip=[]
            for s in arc(-.827,.642,12):
                strip.append(body.ring(t+(1 if abs(s)<.37 else 0),s+pi*.43,.182))
            p.trail(strip,.423,'harness_dark',5)
    return body

def palm(o,knots,up,phase):
    station=path_samples(knots,4)
    def wrinkle(i,a,t):
        folds=[(t-p+.033*cos(a*3.+phase+p*3.1))/.052 for p in [.257,.416,.674,.811]]
        pinch=sum(gauss(w) for w in folds)
        rise=sum(gauss(w+1.671) for w in folds)
        l=.47+.39*cos(a+phase)
        field=cos(i*.473+3.99*a)*.012+sin(i*1.32+1.73*cos(a*3.21))*.019
        return (1.+field+l*(.07*rise-.071*pinch),.591*sin(a*3+t*7),.13+.272*rise,.97-.128*pinch)
    return Tailor(station,34,up,wrinkle).draw(o,"harness")


def gauntlet(index):
    a=(RP,LP,LL)[index]
    s=1 if index==0 else -1
    o=Metal('Gauntlet',a)
    b=ELBOW[index]
    d=axis(b-a)
    u,v=perps(d,(-.176,.987,.58) if index==1 else (-.147,.987,.631))
    def station(t):
        return a+t*d
    def rings(knots,slack=None):
        def loop(data):
            t,w,h=data[:3]
            return station(t)+(slack(t) if slack else O),w,h
        return [loop(data) for data in knots]
    def gripping(i,phi,t):
        valley=.0
        high=.0
        for j,k in enumerate([.177,.323,.467,.799]):
            q=(t-k+.037*sin(phi*1.93+.37*j))/.052
            valley+=gauss(q)
            high+=gauss(q-1.42)
        height=.923+.081*cos(phi*3.1)
        radius=1.+.041*cos(3*phi+i*.131)+.023*sin(5*phi+.211*i)+height*(.046*high-.065*valley)
        return radius,2.273*sin(phi*2.08+3.46*t),.072+.239*high,.964-.158*valley
    cap=[(-38,32.,35.),(-29.,36.1,38.),(-18.,42.1,40.31),(-12.,43.1,40.84),(-8.,43.6,41.41),(-2.,45.,41.94),
        (3.,44.63,42.84),(8.,44.922,43.74),(13.,45.711,44.94),(16.,46.341,45.61),(23.,46.83,46.94),
        (27.,46.153,46.2),(32.,46.76,46.74),(39.,47.07,46.94),(43.,46.93,45.881),
        (49.,45.611,45.167),(52.,46.211,47.41),(58.,47.61,46.91),(65.,48.73,47.81),
        (71.,48.165,48.314),(78.,47.633,48.634),(92.,48.,48.81),(101.,48.,48.492),
        (117.,48.11,49.),(130.,49.,50.),(139.,51.,50.271),(148.,53.,52.),(164.,53.,53.)]
    leather=Tailor(rings(cap),42,u,gripping).draw(o,"harness")
    for angle in [-2.7,-1.27,.68,2.17]:
        leather.seam(o,angle,1,25,'harness_dark','welt',1.04,.384,-.071)
    for i in [7,10,16]:
        leather.piping(o,i,"harness_dark" if i!=10 else "welt",.969 if i==10 else 1.21,.11)
    swatch=[(44.1,46.,46.),(45.9,48.,48.),(48.4,49.,48.),(50.,48.2,47.94),(52.,47.4,47.793)]
    rim=Tailor(rings(swatch),42,u).draw(o,'harness_dark',False,False)
    rim.piping(o,2,'welt',1.1)
    # Thick sewn leather strap around the hardened wrist.
    belt_at=(96.31 if index==1 else 99.7) if index!=0 else 75.17
    bw=32.82 if index else 19.933
    belt=[]
    for q,r in [(-1.,46.4),(-1.,50.12),(-.98,53.79),(-.926,54.1),(-.801,53.55),(-.729,53.01),
                (-.461,52.8),(.0,53.),(.475,52.795),(.729,53.01),(.801,53.55),(.926,54.219),(.98,53.73),(1.,51.14),(1.,47.32)]:
        belt.append((belt_at+bw*q,r,r+1.12))
    def bend(i,w,t):
        return (1.+.0133*sin(w*4.32+t*1.568)+.0091*cos(7*w+.31*t),.472*sin(w*3.),.082+.26*gauss((i-3)/1.4)+.262*gauss((i-11)/1.447),.95)
    strap=Tailor(rings(belt),62,u,bend).draw(o,"harness_dark",False,False)
    for i in (3,11):
        strap.piping(o,i,"welt",1.034,.31)
        k=4 if i==3 else 10
        thread(o,[strap.ring(k,w,.481) for w in arc(.0,tau,139)],.659,5.631,'linenwax')
    # Brass square keeper with rounded corners and a central tongue.
    phi=1.6 if index else -1.329
    out=u*cos(phi)+v*sin(phi)
    across=d.cross(out)
    hinge=station(belt_at)+out*55.41
    line=[hinge+x*d+y*across-out*(y*y/111.16) for x,y in rounded_profile(bw+2.6,18.16,4.84,4.84)]
    o.trail(line+[line[0]],2.04,'ochre',9)
    o.barrel(hinge-d*bw,hinge+d*bw,2.29,'marina',10)
    o.barrel(hinge,hinge-across*21.31-out*2.09,1.813,'ochre',10)
    for t in [-bw+3.,bw-3.]:o.fastener(hinge+across*25.+d*t-out*5.2,out,2.253,'ochre')
    # Turned seam where the glove joins the coat.
    offset=149.17 if index>0 else 96.826
    base=[(-11.,52.),(-9.,55.1),(-6.,58.71),(-4.,61.74),(-.33,63.9),(5.,61.14),(7.,57.743),(11.,59.),(15.,61.74),
          (17.,66.34),(22.,68.4),(27.,68.14),(32.,66.3),(37.,63.4),(41.,65.4)]
    for x in arc(45.,(b-a).length-offset,69):
        dist=x/((b-a).length-offset)
        radius=67.+dist*16.3+4.74*sin(dist*8.)+4.36*sin(dist*21.+.221)
        base.append((x,radius))
    def cotton(i,phi,t):
        x=base[i][0]
        amp=.65+.35*sin(min(1.,t*4.)*pi*.5)
        pinch=.0
        rise=.0
        for j,(at,width) in enumerate([(9.,3.1),(39.,5.74),(62.,5.13),(119.,9.2),(181.,7.3),(237.,8.35)]):
            kink=sin(phi*2+.641*j)*width*1.937+sin(phi*3-.86*j)*width*.697
            q=(x-at+kink)/width
            pinch+=gauss(q)
            rise+=gauss(q+1.17)
        folds=.061*sin(3.*phi+.032*x)+.025*cos(6.*phi-.042*x)+.018*sin(9*phi+.023*x)
        folds+=.043*sin(1.71*phi+.117*x+.76*cos(phi*4.+.387))+.016*sin(x*.164+phi*2.3)
        sx=1.+amp*(folds+rise*.086-pinch*.103)
        return sx,2.819*cos(2*phi+.041*x)+1.331*sin(4*phi),.17+.28*rise,.96-.222*pinch
    shell=[(offset+x,r*.954,r*1.034) for x,r in base]
    coat=Tailor(rings(shell),62,u,cotton).draw(o,'sail')
    coat.piping(o,4,"sailrim",1.743,.87)
    coat.piping(o,9,"sailash",1.024,.67)
    thread(o,[coat.ring(11,w,.654) for w in arc(.0,tau,163)],.681,6.34,'sailash')
    for a0 in [-1.57,.31,2.72]:
        phase=lambda i:a0+.086*sin(i*.137)
        coat.seam(o,phase,4,len(shell)-2,'sailrim','sailash',1.872,.611,.093,6.541)
    if index==0:return [o]
    return [o]+instrument(o,station(belt_at),u,d,v,index)


def instrument(sleeve,wrist,n,d,t,index):
    # The origin of the case and the axis of the hand determine both the
    # dial plane and the animation axis. The mesh remains useful in Blender.
    c=wrist+n*54.91
    u,v=perps(n,X)
    print("INSTRUMENT",index,c,n,u,v)
    h=Metal('Housing',c,sleeve)
    needle=Metal('Needle',c+n*15.46,h)
    h.barrel(c-n*7.65,c+n*3.13,39.6,'placket',60,lip=2.23)
    h.barrel(c-n*3.,c+n*5.,36.423,'marina',54,lip=1.741)
    h.barrel(c+n*1.1,c+n*8.46,33.73,'glassrim',64)
    h.lathe(c,n,[(1.31,36.211,.2),(1.72,38.617,.516),(3.36,39.021,.76),
        (5.211,38.931,.3),(7.13,38.52,.07),(13.33,37.746,.11),(15.474,37.347,.253),
        (17.233,36.31,.741),(17.827,35.971,.96),(18.236,35.12,.721),
        (18.26,34.614,.372),(17.719,34.2,.176),(16.823,34.107,.11),
        (16.719,33.342,.04),(16.981,32.831,.281),(16.617,32.231,.748),
        (15.917,31.873,.23),(11.341,31.826,.12,'marina'),(7.21,32.452,.06,'glassrim'),
        (2.43,32.864,.0,'glassrim')],'ochre',64,closed=True)
    h.rim(c+n*5.347,n,38.721,.513,'firebrass',64)
    h.rim(c+n*13.751,n,37.691,.65,'marina',64)
    h.rim(c+n*17.113,n,33.24,.468,'glassrim',64)
    for j in range(6):
        a=tau*(j+.46)/6.
        q=c+(u*cos(a)+v*sin(a))*38.713
        h.barrel(q-n*.761,q+n*14.37,5.972,'marina',17,r2=5.39,lip=1.388)
        h.barrel(q+n*10.77,q+n*15.54,5.761,'ochre',22,r2=5.23,lip=1.12)
        h.fastener(q+n*15.42,n,3.682,'ochre',flange=False)
    for side in (-1,1):
        m=Matrix([d,t,n]).transposed()
        # Rolled end caps follow the bracelet over the cuff.
        for sign in (-1,1):
            q=c+t*sign*26.+d*side*20.17
            h.block(q-n*5.6,(11.,18.37,17.1),'marina',3.331,m,steps=3)
            h.block(q+t*sign*9.34-n*7.13,(10.739,9.133,15.77),'ochre',3.18,m)
            h.fastener(q+t*sign*9.34+n*1.,n,2.973,'rib')
        q=c+t*side*37.4-n*7.391
        h.barrel(q-d*23.37,q+d*23.37,5.714,'ochre',20,lip=1.37)
        h.barrel(q-d*17.94,q+d*17.94,8.458,'harness',26,lip=1.71)
        h.barrel(q-d*26.341,q+d*26.341,3.547,'marina',16,lip=.911)
    pos=c+n*15.46
    # Fine black pointer with counterweight and tapered ivory insert.
    needle.face2(pos+n*.156,n,u,[(-12.436,-.131),(-10.779,-2.16),(-5.177,-1.173),(5.281,-1.177),
        (8.461,-2.073),(28.943,-.148),(29.554,.05),(8.64,1.936),(5.111,1.167),(-5.011,.976),(-10.85,2.216)],'pointer',.924,.215,.38)
    needle.barrel(pos+n*.128+u*7.71,pos+n*.128+u*24.884,.373,'firebrass',8,r2=.161)
    needle.rim(pos-u*9.636+n*.24,n,2.1,.582,'marina',22,7)
    h.barrel(c+n*10.41,c+n*16.76,3.641,'marina',23,lip=.362)
    h.fastener(c+n*16.617,n,2.165,'ochre')
    # Standalone coloured markers for the printing and the convex crystal.
    h.barrel(c+n*8.11,c+n*11.74,32.737,'glassrim',64)
    return [h,needle]

def right():
    reset()
    R.seed(762811)
    h=Metal('Right')
    trigger=Metal('Index',(46.,-41.,.68))
    q=palm(h,[(67.,-91.,101.,33.,31.),(51.,-79.,83.,41.,34.),(42.,-77.,65.,49.,37.),
        (38.,-78.,52.,57.,37.),(39.,-76.,25.,61.,34.),(41.,-71.,6.,58.,26.),(43.,-71.,-12.,46.,18.),
        (45.,-75.,-18.,31.,14.)],Y,.848)
    for a in [-1.23,.453,1.064,2.342]:q.seam(h,a,3,28,radius=1.02,shift=-.127)
    # Thick folded web at the back of the grip. The inner pad joins the
    # thumb continuously under the cocked hammer even in centred aim.
    base=palm(h,[(57.,-79.,86.,36.3,30.),(36.,-68.41,80.,39.,32.),
        (21.,-62.,75.,40.,34.),(6.,-56.,68.,36.1,31.7),(-8.,-56.,61.,34.7,30.),
        (-23.,-59.,50.,32.,29.),(-32.,-61.,36.,25.,24.4),(-34.,-62.,25.,21.4,22.)],Y,-.58)
    base.seam(h,1.07,0,None,'harness_dark','linenwax',1.128,.391,.085)
    base.seam(h,-1.172,0,None,'welt','braided',.77,.483,.17)
    phalanx(h,[(34.,-61.,82.),(13.,-52.,78.),(-9.,-44.48,69.),(-26.,-37.47,54.),
        (-38.16,-30.14,31.72),(-41.24,-27.671,15.2),(-41.91,-31.64,4.14),
        (-42.19,-34.889,-3.39),(-42.12,-37.014,-6.76)],18.612,Y,True,True,True)
    for i in range(3):
        y=-67.68-i*25.213
        z=.947+i*3.42
        phalanx(h,[(48.,y,z+19.),(50.,y-2.,z-11.),(40.731,y-2.18,z-33.),(21.,y,z-47.77),
            (-1.453,y,z-52.43),(-21.571,y+.721,z-45.785),(-30.,y+.164,z-35.),
            (-31.,y-.341,z-27.),(-31.317,y-.52,z-22.31)],13.376-.57*i,Y,accent=i==0,exposed=i==0,shift=i*.9)
    phalanx(trigger,[(46.,-43.,12.),(48.,-45.,-17.23),(43.,-40.13,-38.41),(31.,-37.3,-53.241),
        (18.311,-38.,-61.811),(4.531,-42.,-59.7),(-3.251,-43.,-54.16),(-6.516,-43.1,-48.),
        (-6.616,-43.,-43.9)],13.717,Y,accent=True,exposed=True,reverse=True)
    # Finger patches on the outside of the palm.
    for i in range(4):
        h.bead((59.07,-43.61-23.867*i,11.284),(10.231,12.213,26.341),'harness_dark',16,9,spin(X,.04*i))
    return [h,trigger]+gauntlet(0)


def support(h,digits,thumb):
    q=palm(h,[(-116.7,-86.11,14.,34.747,36.),(-96.,-81.,7.,41.817,37.34),
             (-78.724,-86.41,2.117,48.21,39.6),(-68.32,-95.,-10.,53.,37.84),
             (-60.,-98.,-32.,52.183,33.),(-52.181,-100.321,-46.,46.,26.),(-47.,-101.,-54.,37.,17.)],
             Y,-.441)
    q.seam(h,-.738,1,None,"harness_dark","linenwax",1.14,.381,-.10)
    q.seam(h,1.321,2,None,"welt","braided",.939,.433,.12)
    l=palm(h,[(-105.4,-81.,6.,31.,35.4),(-83.1,-73.,8.81,33.7,32.23),
        (-71.,-63.99,-.616,34.,29.413),(-62.1,-58.,-16.,30.182,27.),
        (-56.,-52.,-30.,21.712,22.632)],Y,.698)
    l.seam(h,-.63,2,None,"welt","braided",.842,.438,.116)
    phalanx(thumb,[(-77.01,-54.,-6.846),(-66.,-49.,-17.7),(-56.,-39.,-32.21),(-50.,-34.,-47.81),
        (-46.971,-31.,-66.6),(-43.11,-28.37,-81.74),(-40.313,-28.63,-89.616),(-39.44,-29.27,-94.767),
        (-38.31,-31.81,-96.89)],17.181,Y,True,True,True,True,.61)
    for i,o in enumerate(digits):
        y=-74.74-21.17*i
        z=-41.971+i*3.47
        phalanx(o,[(-66.611,y+3.99,z+23.18),(-58.172,y+1.277,z+1.324),(-46.33,y,z-15.31),
            (-26.81,y,z-22.72),(-3.731,y,z-24.76),(11.977,y,z-21.724),(26.767,y,z-14.14),
            (34.13,y,z-8.726),(36.,y,z-1.710)],12.8-.743*i,Y,exposed=i in [0,1],shift=i*.731)
    for j in range(3):
        points=cubic((-92.,-91.+j*3,34.),(-75.,-119.+j*4.,30.),(-64.,-139.+j*5.,-11.),(-51.,-131.+j*6.,-48.),16)
        h.trail(points,.611,"welt",5)
    return 1

def forestock(h,digits,thumb):
    q=palm(h,[(-99.,-108.,-215.,32.,29.),(-86.,-102.,-242.,39.,35.),
        (-68.,-96.,-270.,42.,34.283),(-51.,-88.,-292.,43.121,33.31),(-40.,-82.,-323.,43.684,36.933),
        (-35.,-77.,-355.,41.42,32.),(-31.,-77.,-390.,40.,31.713),(-25.,-78.,-423.,34.821,24.32),
        (-18.,-71.,-437.,28.41,18.31)],Y,.729)
    q.seam(h,-1.23,1,None,"harness_dark","linenwax",1.04,.511,.11)
    q.seam(h,-.657,2,None,"welt","braided",.912,.431,-.09)
    q.seam(h,1.371,2,None,"harness_dark","welt",1.183,.378,-.146)
    bet=palm(h,[(-81.,-89.,-251.,32.834,31.),(-73.,-79.,-273.,32.,31.),
        (-63.82,-72.147,-301.,31.741,27.),(-60.,-61.,-319.,22.433,23.)],Y,.131)
    bet.seam(h,-1.3,1,None,"welt","braided",.98,.451,-.13)
    for i,o in enumerate(digits):
        z=-418.1+i*27.173
        phalanx(o,[(-53.,-91.,z-.42),(-34.,-104.,z-2.61),(-14.,-107.,z-4.137),
            (11.,-97.631,z-5.623),(34.947,-81.139,z-6.62),(51.,-58.321,z-8.72),
            (53.,-36.431,z-8.23),(50.,-22.,z-10.12),(48.,-16.81,z-9.83)],
            14.218-.317*i,Z,exposed=i in [0,3],shift=i+.174)
    phalanx(thumb,[(-63.,-68.,-302.11),(-59.,-53.616,-316.674),(-56.623,-41.,-337.144),
        (-53.,-33.,-360.014),(-49.,-23.,-381.),(-45.,-18.32,-397.51),(-44.77,-16.31,-405.577),
        (-43.,-15.843,-410.13),(-42.28,-15.31,-413.21)],17.27,Y,True,True,True,True,1.32)
    return 2

def left(pistol=True):
    reset()
    R.seed(96064 if pistol else 86247)
    h=Metal('Left')
    if pistol:
        origins=[(-63.,-74.74-21.17*i,-34.31+i*3.47) for i in range(4)]
        centre=(-78.66,-57.,-12.14)
    else:
        origins=[(-38.14,-96.,-417.51+i*27.173) for i in range(4)]
        centre=(-59.,-58.,-316.71)
    digits=[Metal("Finger"+str(i),pt,h) for i,pt in enumerate(origins)]
    thumb=Metal("Thumb",centre,h)
    idx=(support if pistol else forestock)(h,digits,thumb)
    return [h,*digits,thumb]+gauntlet(idx)

def save(which,samples=42):
    key=['glove_r','glove_l','glove_long'][which]
    parts=right() if which==0 else left(which==1)
    if which==2:
        from grip_shapes import long_glove
        long_glove(parts)
    if which in [1,2]:
        from magazine_glove import new_grip
        new_grip(parts,which==2)
    finish(key,parts,.027,samples)

if __name__=="__main__":
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for i,k in enumerate(['right','left','long']):
        if k in args or not args:save(i)
